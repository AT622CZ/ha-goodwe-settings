import asyncio,struct,time
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch
import pytest
import custom_components.goodwe_nastaveni.alarmy.hlidac
from goodwe.et import ET
from goodwe.modbus import _modbus_checksum as crc
from homeassistant.config_entries import ConfigEntryState
from homeassistant.helpers.template import Template
from homeassistant.util import dt as dt_util
from homeassistant.util.yaml import load_yaml
from datetime import timedelta
from pytest_homeassistant_custom_component.common import MockConfigEntry, async_fire_time_changed

@pytest.fixture(autouse=True)
def _en(enable_custom_integrations, socket_enabled): yield

def g3(seq,t,reg,bit,sub=0,mode=3):
    z=struct.pack('>IHHHHH',t,1<<bit,sub,mode,reg,seq); return z+struct.pack('>H',sum(z))
def recs15():
    """158 smyšlených záznamů / synthetic records."""
    now=int(time.time()); t0=now-90*86400
    return [g3(i,t0+i*600,*[(32000,0),(32000,2,0x202),(32004,5),(32013,1)][i%4]) for i in range(1,158)]+[g3(158,now-7200,32000,2,0x202,0)]

class Fake(asyncio.DatagramProtocol):
    """Kruhová paměť 64x8; typ g3/etu."""
    def __init__(s,typ,recs): s.typ=typ;s.recs=list(recs);s.page=0;s.writes=[];s.reads=0;s.dead=False
    def connection_made(s,t): s.t=t
    def mem(s):
        m=[b'\xff'*16]*512
        for i,r in enumerate(s.recs): m[i%512]=r
        return m
    def reply(s,b,a): c=crc(b); s.t.sendto(b'\xaa\x55'+b+bytes([c&255,c>>8]),a)
    def datagram_received(s,d,a):
        if s.dead: return
        _,fc,reg,val=struct.unpack('>BBHH',d[:6])
        if fc==6:
            assert reg==47016, reg
            s.writes.append(val); s.page=val; return s.reply(d[:6],a)
        s.reads+=1
        n=len(s.recs); block=b''.join(s.mem()[s.page*8:s.page*8+8])
        if s.typ=='g3' and (reg,val)==(55252,65):
            idx=min(64,(n+7)//8) if n<=512 else ((n-1)%512)//8+1
            body=block+struct.pack('>H',idx)
        elif s.typ=='etu' and (reg,val)==(55000,67):
            body=b'\0'*4+block+struct.pack('>H',(n%512)//8)
        else: return s.reply(bytes([0xf7,0x83,2]),a)
        s.reply(bytes([0xf7,3,len(body)])+body,a)

def etu(i,t,code,typ=1,mode=1,temp=30): return struct.pack('>IIBBBbHH',t,code,typ,mode,0,temp,i,0)

async def setup(hass,typ,recs,title,sn):
    loop=asyncio.get_running_loop()
    tr,f=await loop.create_datagram_endpoint(lambda:Fake(typ,recs),local_addr=('127.0.0.1',0))
    inv=ET('127.0.0.1',8899,0,1,1)
    from goodwe.protocol import UdpInverterProtocol
    inv._protocol=UdpInverterProtocol('127.0.0.1',tr.get_extra_info('sockname')[1],0xf7,1,1)
    e=MockConfigEntry(domain='goodwe',title=title,unique_id=sn)
    e.add_to_hass(hass); e.mock_state(hass,ConfigEntryState.LOADED)
    e.runtime_data=SimpleNamespace(inverter=inv,coordinator=SimpleNamespace(data={'error_codes':0}))
    return f,e,tr

async def until(hass,fn):
    for _ in range(400):
        await hass.async_block_till_done()
        if fn(): return
        await REAL(0.02)
    raise AssertionError('timeout '+str([(s.entity_id,s.state,s.attributes.get('error')) for s in hass.states.async_all()]))
REAL=asyncio.sleep

def dashboard(hass):
    """Vykreslí markdown karty z docs/dashboard.yaml."""
    d=load_yaml(str(Path(__file__).parent.parent/'docs'/'dashboard.yaml'))
    return [Template(c['content'],hass).async_render(parse_result=False) for s in d['views'][0]['sections'] for c in s['cards'] if c['type']=='markdown']

async def test_all(hass):
    await hass.config.async_set_time_zone('Europe/Prague')
    now=int(time.time()); hass.config.language='cs'; hass.config.components.update({'frontend','panel_custom'})
    er=[etu(i,now-86400*40+i*3000,1<<9 if i%3 else 1<<25,temp=0 if i==426 else 30) for i in range(429)]
    er+= [etu(429,now-60,0x20020000),etu(430,now-50,1<<12,3)]
    r15=recs15(); cas15=time.strftime('%Y-%m-%d %H:%M:%S',time.gmtime(int.from_bytes(r15[-1][:4],'big')))
    a,ea,ta=await setup(hass,'etu',er,'GoodWe','SN10'); b,eb,tb=await setup(hass,'g3',r15,'GoodWe 15K','SN15')
    real=asyncio.sleep
    with patch('custom_components.goodwe_nastaveni.alarmy.hlidac.asyncio.sleep',lambda s:real(0)), patch('homeassistant.components.panel_custom.async_register_panel',AsyncMock()), patch('homeassistant.components.frontend.async_remove_panel'):
        r=await hass.config_entries.flow.async_init('goodwe_nastaveni',context={'source':'user'})
        r=await hass.config_entries.flow.async_configure(r['flow_id'],{})
        assert r['type']=='create_entry'
        ent=r['result']
        await until(hass,lambda:all(not h._zamek.locked() and h.nacteno for h in ent.runtime_data))
        for s in hass.states.async_all(): print(s.entity_id,s.state,{k:v for k,v in s.attributes.items() if k!='records'})
        h15=hass.states.get('sensor.goodwe_15k_alarmy_historie_alarmu'); assert h15.state=='158'
        assert h15.attributes['records'][0]['time']==cas15
        h10=hass.states.get('sensor.goodwe_alarmy_historie_alarmu'); assert h10.state=='431',h10.state
        assert h10.attributes['records'][0]['temperature']==30 and h15.attributes['records'][0]['temperature'] is None
        assert hass.states.get('event.goodwe_15k_alarmy_naposledy_ohlaseny_alarm').state=='unknown'
        st=lambda x: hass.states.get('sensor.'+x)
        from custom_components.goodwe_nastaveni.alarmy.entita import radek
        z10=ent.runtime_data[0].zaznamy
        for n in range(1,6):
            assert st(f'goodwe_alarmy_alarm_{n}').state==radek(z10[n-1],True) and st(f'goodwe_alarmy_alarm_{n}').attributes['code']==z10[n-1]['code']
        assert st('goodwe_alarmy_alarm_6') is None and st('goodwe_alarmy_alarm_2').name=='GoodWe alarmy Alarm 2'
        assert st('goodwe_alarmy_posledni_porucha').state.endswith('Porucha komunikace s baterií')
        assert st('goodwe_15k_alarmy_posledni_porucha').attributes['category']=='fault' and st('goodwe_15k_alarmy_alarm_1').attributes['category']=='grid'
        assert int(dt_util.parse_datetime(st('goodwe_alarmy_nacteno').state).timestamp())==int(ent.runtime_data[0].nacteno.timestamp())
        prehled,poruchy,vse=dashboard(hass); print(prehled,poruchy[:900],vse[:900],sep='\n=====\n')
        for t in (prehled,poruchy,vse): assert t.count('### ')==2 and '### GoodWe 15K alarmy' in t
        assert prehled.count('**Za 24 h:**')==2 and 'selhalo' not in prehled
        assert '⚡' not in poruchy and '🔴' in poruchy and '🔋' in poruchy
        radky=[x for x in vse.splitlines() if x.startswith('| ') and 'Čas' not in x]; assert len(radky)==100
        for t,s in ((poruchy,2),(vse,3)):   # sloupec teploty: 30, platná 0 a prázdno u řady bez teploty
            g15,g10=[[x.split('|')[1:-1][s].strip() for x in c.splitlines() if x.startswith('| ') and 'Čas' not in x] for c in t.split('### ')[1:]]
            assert set(g15)=={''} and set(g10)=={'30','0'} and g10.count('0')==1
        wb=len(b.writes); print('writes',len(a.writes),wb)
        # nový alarm + změna error_codes -> rychlé čtení
        b.recs+=[g3(159,now,32000,0),g3(160,now,32013,1),g3(161,now,32004,5)]
        eb.runtime_data.coordinator.data={'error_codes':5}
        async_fire_time_changed(hass,dt_util.utcnow()+timedelta(seconds=61)); await until(hass,lambda:hass.states.get('sensor.goodwe_15k_alarmy_historie_alarmu').state=='161')
        ev=hass.states.get('event.goodwe_15k_alarmy_naposledy_ohlaseny_alarm'); print(ev.attributes)
        assert ev.attributes['event_type']=='fault' and ev.attributes['count']==3
        assert hass.states.get('sensor.goodwe_15k_alarmy_historie_alarmu').state=='161'
        print('dalsich zapisu',b.writes[wb:]); assert len(b.writes)-wb<=2
        # přetočení paměti u desítky
        ua=len(a.recs); a.recs+=[etu(431+i,now+i,1<<9) for i in range(102)]
        n=len(a.writes); ent.runtime_data[0]._dalsi=dt_util.utcnow(); async_fire_time_changed(hass,dt_util.utcnow()+timedelta(seconds=130)); await until(hass,lambda:hass.states.get('sensor.goodwe_alarmy_historie_alarmu').state=='512')
        assert hass.states.get('sensor.goodwe_alarmy_historie_alarmu').state=='512'
        assert hass.states.get('event.goodwe_alarmy_naposledy_ohlaseny_alarm').attributes['count']==102
        assert len(ent.runtime_data[0]._surove)==512; print('pretoceni',a.writes[n:])
        o=ent.runtime_data[0]._surove; assert [int.from_bytes(z[12:14],'big') for z in o]==list(range(532,20,-1))
        # beze změny: žádná událost
        t0=hass.states.get('event.goodwe_alarmy_naposledy_ohlaseny_alarm').state
        ent.runtime_data[0].nacteno-=timedelta(hours=2); pred=ent.runtime_data[0].nacteno
        await hass.services.async_call('button','press',{'entity_id':'button.goodwe_alarmy_nacist_vse_znovu'},blocking=True)
        assert dt_util.parse_datetime(st('goodwe_alarmy_nacteno').state)>pred+timedelta(hours=1)
        assert hass.states.get('event.goodwe_alarmy_naposledy_ohlaseny_alarm').state==t0
        assert hass.states.get('sensor.goodwe_alarmy_historie_alarmu').state=='512'
        o=ent.runtime_data[0]._surove; assert [int.from_bytes(z[12:14],'big') for z in o]==list(range(532,20,-1))
        # reload: z uložených dat, bez nových událostí
        assert await hass.config_entries.async_reload(ent.entry_id)
        await until(hass,lambda:not any(h._zamek.locked() for h in ent.runtime_data))
        assert hass.states.get('sensor.goodwe_15k_alarmy_historie_alarmu').state=='161'
        # goodwe odpojené
        ea.mock_state(hass,ConfigEntryState.SETUP_RETRY); 
        with pytest.raises(Exception) as x: await hass.services.async_call('button','press',{'entity_id':'button.goodwe_alarmy_nacist_vse_znovu'},blocking=True)
        print('chyba:',x.value); assert hass.states.get('sensor.goodwe_alarmy_historie_alarmu').state=='512'
        assert 'Čtení selhalo' in dashboard(hass)[0]
        # měnič neodpovídá -> data zůstanou
        b.dead=True
        with pytest.raises(Exception) as x: await hass.services.async_call('button','press',{'entity_id':'button.goodwe_15k_alarmy_nacist_vse_znovu'},blocking=True)
        print('chyba:',x.value); assert hass.states.get('sensor.goodwe_15k_alarmy_historie_alarmu').state=='161'
        assert await hass.config_entries.async_unload(ent.entry_id)
    for i in(ea,eb): i.runtime_data.inverter._protocol._close_transport()
    ta.close();tb.close()


async def test_zalozka_v_panelu(hass, hass_ws_client, hass_read_only_access_token):
    recs = [etu(i, 1_790_000_000 + i * 60, 1 << 9) for i in range(3)]
    _, _, tr = await setup(hass, "etu", recs, "FVE", "9010KETU00000001")
    hass.config.components.update({"frontend", "panel_custom"})
    e = MockConfigEntry(domain="goodwe_nastaveni")
    e.add_to_hass(hass)
    with patch("homeassistant.components.panel_custom.async_register_panel", AsyncMock()):
        assert await hass.config_entries.async_setup(e.entry_id)
    h = hass.config_entries.async_entries("goodwe_nastaveni")[0].runtime_data[0]
    await until(hass, lambda: h.nacteno)
    k = await hass_ws_client(hass)

    async def ws(kl, **kw):
        await kl.send_json_auto_id({"type": "goodwe_nastaveni/alarms", **kw})
        r = await kl.receive_json()
        return r["result"] if r["success"] else r["error"]["code"]

    a = await ws(k, inverter=h.goodwe_id)
    assert len(a["records"]) == 3 and a["error"] is None and a["read"] and a["records"][0]["time"] > a["records"][1]["time"]
    assert "9010KETU" not in str(a)
    pred = h.nacteno
    assert (await ws(k, inverter=h.goodwe_id, read=True))["error"] is None and h.nacteno > pred
    assert await ws(k, inverter="x") == "no_alarms"
    assert await ws(await hass_ws_client(hass, hass_read_only_access_token), inverter=h.goodwe_id) == "unauthorized"
    tr.close()
