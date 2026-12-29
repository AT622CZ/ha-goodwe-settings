"""Celá integrace proti falešnému měniči."""
import asyncio
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

import pytest
from goodwe.exceptions import RequestFailedException, RequestRejectedException
from homeassistant.config_entries import ConfigEntryState
from homeassistant.setup import async_setup_component
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.goodwe_nastaveni.const import DOMAIN, VERZE
from custom_components.goodwe_nastaveni.dekoder import zakoduj, zapisovatelna
from custom_components.goodwe_nastaveni.katalog import BLOKY_205, BLOKY_745, vsechny
from custom_components.goodwe_nastaveni.pravidla import ZAKAZANE


class Inv:
    def __init__(self, sn, regs=None, odmita=(), mlci=()):
        self.serial_number, self.model_name, self.firmware = sn, "GW-TEST", "01"
        self.regs, self.odmita, self.mlci = regs or {}, set(odmita), set(mlci)
        self.dotazy, self.mrtvy, self.soubezne = [], False, 0
        self.zapisy, self.zapis_chyba, self.drzi, self.po_zapisu, self.ztrat_potvrzeni = [], None, set(), None, False

    def _read_command(self, reg, pocet):
        return reg, pocet

    def _write_command(self, reg, hodnota):
        return "zapis", reg, hodnota.to_bytes(2, "big")

    def _write_multi_command(self, reg, data):
        assert len(data) > 2
        return "zapis", reg, data

    async def _read_from_socket(self, cmd):
        self.soubezne += 1
        assert self.soubezne == 1
        if cmd[0] != "zapis":
            self.dotazy.append(cmd)
        await asyncio.sleep(0)
        self.soubezne -= 1
        if cmd[0] == "zapis":
            self.zapisy.append((cmd[1], [int.from_bytes(cmd[2][i:i + 2], "big") for i in range(0, len(cmd[2]), 2)]))
            if self.zapis_chyba:
                raise self.zapis_chyba
            for i, x in enumerate(self.zapisy[-1][1]):
                if cmd[1] + i not in self.drzi:
                    self.regs[cmd[1] + i] = x
            if self.po_zapisu:
                self.po_zapisu(cmd[1])
            if self.ztrat_potvrzeni:
                raise RequestFailedException("no response", 1)
            return None
        if self.mrtvy or cmd in self.mlci:
            raise RequestFailedException("no response", 1)
        if cmd in self.odmita:
            raise RequestRejectedException("ILLEGAL DATA ADDRESS")
        b = b"".join(self.regs.get(cmd[0] + i, 0).to_bytes(2, "big") for i in range(cmd[1]))
        return SimpleNamespace(response_data=lambda: b)


@pytest.fixture(autouse=True)
def _prostredi(enable_custom_integrations):
    m = "custom_components.goodwe_nastaveni"
    with patch(f"{m}.alarmy.hlidac.Hlidac.async_start"), patch(f"{m}.spravce.PAUZA", 0), patch(f"{m}.zapisy.OVERENI_PAUZA", 0), patch(f"{m}.zapisy.BMS_PAUZA", 0):
        yield


async def spust(hass, *menice):
    # hass_frontend v testech není, panel se jen zaznamená
    hass.config.components.update({"frontend", "panel_custom"})
    assert await async_setup_component(hass, "http", {})
    assert await async_setup_component(hass, "websocket_api", {})
    idcka = []
    for inv in menice:
        e = MockConfigEntry(domain="goodwe", unique_id=inv.serial_number, title=f"FVE {inv.serial_number[5:8]}")
        e.add_to_hass(hass)
        e.mock_state(hass, ConfigEntryState.LOADED)
        e.runtime_data = SimpleNamespace(inverter=inv)
        idcka.append(e.entry_id)
    e = MockConfigEntry(domain=DOMAIN)
    e.add_to_hass(hass)
    with patch("homeassistant.components.panel_custom.async_register_panel", AsyncMock()) as panel:
        assert await hass.config_entries.async_setup(e.entry_id)
    assert panel.await_args.kwargs["require_admin"] is True
    return e, idcka


async def ws(klient, typ, **kw):
    await klient.send_json_auto_id({"type": f"{DOMAIN}/{typ}", **kw})
    r = await klient.receive_json()
    return r["result"] if r["success"] else r["error"]["code"]


async def test_cteni_a_zalohy(hass, hass_ws_client):
    inv = Inv("95000ETT00000001", {47509: 1, 47510: 6500}, odmita={(45593, 7)})
    e, (i,) = await spust(hass, inv)
    k = await hass_ws_client(hass)
    assert (await ws(k, "list"))["inverters"][0]["supported"] is True
    assert await ws(k, "data", inverter=i) is None
    assert await ws(k, "backup", inverter=i, name="x") == "not_read"
    assert not inv.dotazy                         # samo od sebe se nic nečte

    assert await ws(k, "read", inverter=i) is None
    assert inv.dotazy == BLOKY_745
    d = await ws(k, "data", inverter=i, language="cs")
    limit = next(x for g in d["groups"] for c in g["parts"] for x in c["items"] if x["adr"] == 47510)
    assert limit["text"] == "6500 W" and "45593" not in d["registers"]
    assert inv.serial_number not in str(d)

    z = (await ws(k, "backup", inverter=i, name="Před změnou"))["id"]
    inv.regs[47510] = 1000
    await ws(k, "read", inverter=i)
    assert (await ws(k, "data", backup=z))["registers"]["47510"] == 6500
    assert (await ws(k, "data", inverter=i))["registers"]["47510"] == 1000

    inv.mrtvy = True                              # výpadek nesmaže předchozí hodnoty
    assert await ws(k, "read", inverter=i) == "no_response"
    assert (await ws(k, "data", inverter=i))["registers"]["47510"] == 1000

    with patch("homeassistant.components.frontend.async_remove_panel"):
        assert await hass.config_entries.async_unload(e.entry_id)
    assert await ws(k, "list") == "not_loaded"
    with patch("homeassistant.components.panel_custom.async_register_panel", AsyncMock()):
        assert await hass.config_entries.async_setup(e.entry_id)
    assert (await ws(k, "list"))["backups"][0]["name"] == "Před změnou"
    assert await ws(k, "delete_backup", backup=z) is None
    assert await ws(k, "data", backup=z) == "not_found"


async def test_sablona_ze_souboru(hass, hass_ws_client):
    inv = Inv("95000ETT00000001", {47510: 6500})
    _, (i,) = await spust(hass, inv)
    k = await hass_ws_client(hass)
    await ws(k, "read", inverter=i)
    d = await ws(k, "data", inverter=i)
    pred = list(inv.dotazy)
    soubor = {c: d[c] for c in ("inverter", "model", "firmware", "time", "registers")}
    z = (await ws(k, "import", name="Vzor", data=soubor))["id"]
    t = await ws(k, "data", backup=z)
    assert t["name"] == "Vzor" and t["registers"] == d["registers"] and t["groups"] == d["groups"]
    assert (await ws(k, "list"))["backups"][0]["template"] is True
    assert inv.dotazy == pred                     # otevření souboru se měniče nedotkne

    for zmena in ({"registers": {}}, {"registers": []}, {"registers": {"x": 1}}, {"registers": {"47510": 70000}},
                  {"registers": {"47510": "1"}}, {"registers": {"47510": True}}, {"registers": {"99999": 1}},
                  {"registers": {str(40000 + n): 0 for n in range(5001)}}, {"time": "x"}, {"time": ""}):
        assert await ws(k, "import", name="x", data=soubor | zmena) == "bad_file", zmena
    assert await ws(k, "import", name="x", data={}) == "bad_file"
    assert len((await ws(k, "list"))["backups"]) == 1


async def test_mlcici_blok_se_zkusi_jen_jednou(hass, hass_ws_client):
    inv = Inv("9010KETU00000001", mlci={(45292, 2)})
    _, (i,) = await spust(hass, inv)
    k = await hass_ws_client(hass)
    await ws(k, "read", inverter=i)
    assert inv.dotazy.count((45292, 2)) == 2 and len(inv.dotazy) == len(BLOKY_205) + 3
    inv.dotazy.clear()
    await ws(k, "read", inverter=i)
    assert (45292, 2) not in inv.dotazy
    inv.firmware = "02"                           # nový firmware může umět víc
    await ws(k, "read", inverter=i)
    assert (45292, 2) in inv.dotazy


async def test_vypadek_znameho_bloku(hass, hass_ws_client):
    """Ztracená odpověď nesmí z nastavení vyřadit blok, který měnič zná."""
    novy, stary = Inv("95000ETT00000001", mlci={(45400, 27)}), Inv("9010KETU00000001")
    _, (i, j) = await spust(hass, novy, stary)
    k = await hass_ws_client(hass)
    assert await ws(k, "read", inverter=i) == "no_response"
    assert await ws(k, "data", inverter=i) is None
    novy.mlci.clear()
    assert await ws(k, "read", inverter=i) is None

    await ws(k, "read", inverter=j)
    stary.mlci = {(45400, 27)}
    assert await ws(k, "read", inverter=j) == "no_response"
    assert "45400" in (await ws(k, "data", inverter=j))["registers"]
    stary.mlci = set()
    assert await ws(k, "read", inverter=j) is None
    assert stary.dotazy[-len(BLOKY_205):] == BLOKY_205


async def test_soubezne_cteni_a_nepodporovany(hass, hass_ws_client):
    a, b = Inv("95000ETT00000001"), Inv("95000DTS00000001")
    _, (i, j) = await spust(hass, a, b)
    spr = hass.data[DOMAIN]
    await asyncio.gather(spr.async_cti(i), spr.async_cti(i))
    assert len(a.dotazy) == len(BLOKY_745)
    k = await hass_ws_client(hass)
    assert await ws(k, "read", inverter=j) == "unsupported" and not b.dotazy
    hass.config_entries.async_get_entry(i).mock_state(hass, ConfigEntryState.SETUP_RETRY)
    assert await ws(k, "read", inverter=i) == "unavailable"


async def test_jen_spravce(hass, hass_ws_client, hass_read_only_access_token):
    await spust(hass, Inv("95000ETT00000001"))
    k = await hass_ws_client(hass, hass_read_only_access_token)
    for typ, kw in (("list", {}), ("data", {"inverter": "x"}), ("read", {"inverter": "x"}),
                    ("backup", {"inverter": "x", "name": ""}), ("delete_backup", {"backup": "x"}),
                    ("import", {"name": "", "data": {}}), ("unlock", {"inverter": "x", "unlock": True}),
                    ("write", {"inverter": "x", "item": "47510", "value": 1, "seen": [0]}),
                    ("undo", {"inverter": "x", "change": "x"}), ("history", {"inverter": "x"}),
                    ("command", {"inverter": "x", "command": "stop"}), ("apply", {"inverter": "x", "backup": "x", "items": {}}),
                    ("battery_list", {"inverter": "x"}),
                    ("battery_select", {"inverter": "x", "input": 1, "maker": None, "series": None}),
                    ("battery_confirm", {"inverter": "x", "change": "x", "variant": 0})):
        assert await ws(k, typ, **kw) == "unauthorized"


def test_zapisuje_jen_jedno_misto():
    for p in Path("custom_components/goodwe_nastaveni").glob("*.py"):
        if p.name != "zapisy.py":
            assert "._write" not in p.read_text(), p


def test_zakazane_registry():
    from custom_components.goodwe_nastaveni import baterie as B
    adresy = {a for p in vsechny() if zapisovatelna(p) for a in range(p.adr, p.adr + p.pocet)}
    varianta = ["x", 5, 100, 500, 25, 400, 25, 90, 90, 0, 1]
    for i in B.VSTUPY:
        for a, h in B.zapisy_typu(i, 1, 1) + B.zapisy_mezi(i, varianta):
            adresy |= set(range(a, a + len(h)))
    from custom_components.goodwe_nastaveni import akce as A
    adresy |= {p.adr for p in A.PRIKAZY.values()} | {A.HODINY_ADR + i for i in range(3)}
    for r in range(6):
        adresy |= {z[0] + i for z in A.zapisy_rezimu(r) for i in range(len(z[1]))}
    assert not adresy & {45216, 45217, 45220 + 2, 45286}         # tovární nastavení, mazání dat
    assert 45320 in ZAKAZANE and not adresy & ZAKAZANE
    assert not adresy & {45132, 47017, 47040, 46900, 28550, 28009, 50091}
    assert {47509, 47510, 45251, 45356, 45400} <= adresy


@pytest.mark.parametrize("adr,hodnota,ocek", [
    (47510, -1, [0xFFFF]), (45482, 1, [100]), (45482, -0.95, [5]), (45482, 0.5, None), (45443, 1, [1]), (45443, 3, None), (45443, 2, None), (47510, 30001, None), (42004, 70000, None), (42004, -2, [0xFFFF, 0xFFFE]), (42004, 50000, [0, 50000]),
    (45400, 253.0, [2530]), (45400, 253.05, None), (45400, 59.9, None), (45401, 160, [8]), (45401, 170, None),
    (45256, 0.02, [1]), (45251, 1, [1]), (45251, 1.0, [1]), (45251, 2, None), (45251, True, None), (47500, 0, [0]),
    (45512, 1, [683]), (45512, 0, [4096]), (45512, 61, None), (45540, 1, [100]), (45540, -0.95, [5]), (45300, 2, [2]), (45300, 1, None),
    (45921, 180, [9]), (45921, 190, None), (47456, 3001, None),
    (45350, 50, [50]), (45350, 24, None), (45375, 2000, [2000]),
    (47514, 1, None), (45356, float("nan"), None), (45356, float("inf"), None), (47000, 0, None),
])
def test_zakoduj(adr, hodnota, ocek):
    assert zakoduj(next(p for p in vsechny() if p.adr == adr), hodnota) == ocek


async def test_zapis_a_vraceni(hass, hass_ws_client):
    inv = Inv("95000ETT00000001", {47510: 6500, 28550: 0x0888})
    _, (i,) = await spust(hass, inv)
    k = await hass_ws_client(hass)

    async def zapis(polozka, hodnota, videno):
        return await ws(k, "write", inverter=i, item=polozka, value=hodnota, seen=videno)

    assert await zapis("47510", 5000, [6500]) == "locked"
    assert await ws(k, "unlock", inverter=i, unlock=True) is None
    zalohy = (await ws(k, "list"))["backups"]
    assert len(zalohy) == 1 and zalohy[0]["auto"] and not inv.zapisy
    d = await ws(k, "data", inverter=i)
    assert 0 < d["unlocked"] <= 900
    polozky = {x["id"]: x for g in d["groups"] for c in g["parts"] for x in c["items"]}
    assert polozky["45251"]["unsupported"] and polozky["28550.6"]["text"] == "no" and polozky["28550.7"]["text"] == "yes"
    assert polozky["47510"]["edit"]["max"] == 30000 and polozky["47514"]["edit"] is None

    assert await zapis("47510", 5000, [6400]) == "changed"
    assert await zapis("47510", 99999, [6500]) == "bad_value"
    assert await zapis("45320", 1, [0]) == "bad_value" and await zapis("47000", 1, [0]) == "bad_value"
    assert await zapis("47510", 6500, [6500]) == {"result": "same"}
    assert not inv.zapisy

    assert (await zapis("47510", 5000, [6500]))["result"] == "ok"
    assert inv.zapisy == [(47510, [5000])]
    assert (await ws(k, "data", inverter=i))["registers"]["47510"] == 5000
    assert (await ws(k, "data", backup=zalohy[0]["id"]))["registers"]["47510"] == 6500    # záloha se nemění
    h = await ws(k, "history", inverter=i, language="cs")
    assert h[0]["result"] == "ok" and h[0]["changes"] == [
        {"adr": 47510, "name": "Limit dodávky", "old": "6500 W", "new": "5000 W"}]

    inv.regs[47510] = 4000                         # mezitím to změnil někdo jiný
    assert await ws(k, "undo", inverter=i, change=h[0]["id"]) == "changed"
    inv.regs[47510] = 5000
    assert (await ws(k, "undo", inverter=i, change=h[0]["id"]))["result"] == "ok"
    assert inv.regs[47510] == 6500
    assert await ws(k, "undo", inverter=i, change=h[0]["id"]) == {"result": "same"}

    assert (await zapis("42004", -2, [0, 0]))["result"] == "ok" and inv.zapisy[-1] == (42004, [0xFFFF, 0xFFFE])
    await ws(k, "unlock", inverter=i, unlock=False)
    pocet = len(inv.zapisy)
    assert await zapis("47510", 5000, [6500]) == "locked" and len(inv.zapisy) == pocet


async def test_zapis_potize(hass, hass_ws_client):
    inv = Inv("95000ETT00000001", {47510: 6500})
    _, (i,) = await spust(hass, inv)
    k = await hass_ws_client(hass)
    await ws(k, "unlock", inverter=i, unlock=True)

    async def zapis(hodnota):
        return await ws(k, "write", inverter=i, item="47510", value=hodnota, seen=[inv.regs[47510]])

    inv.zapis_chyba = RequestRejectedException("ILLEGAL DATA VALUE")
    assert (await zapis(1))["result"] == "rejected"
    inv.zapis_chyba = None
    inv.drzi = {47510}
    assert (await zapis(1))["result"] == "not_accepted"
    def nepresla(d):
        return next(x["refused"] for g in d["groups"] for c in g["parts"] for x in c["items"] if x["adr"] == 47510)
    assert nepresla(await ws(k, "data", inverter=i))
    inv.drzi = set()
    inv.ztrat_potvrzeni = True                     # zapsalo se, jen se ztratila odpověď
    assert (await zapis(1))["result"] == "ok"
    assert not nepresla(await ws(k, "data", inverter=i))
    inv.ztrat_potvrzeni = False
    inv.po_zapisu = lambda _: setattr(inv, "mrtvy", True)
    assert (await zapis(2))["result"] == "unknown"
    assert await zapis(3) == "no_response"
    assert [z["result"] for z in await ws(k, "history", inverter=i)] == ["unknown", "ok", "not_accepted", "rejected"]
    inv.mrtvy = False
    hass.data[DOMAIN].zapisy._odemceno[i] = 0      # vypršelo
    assert await zapis(3) == "locked"


SEZNAM = {"205": [], "745": [
    {"name": "Alfa", "ett": True, "series": [
        {"name": "Věž", "index": 448, "protocol": 292, "variants": [
            ["T5", 5, 50, 288, 25, 210, 25, 90, 80, 0, 1], ["T6", 6, 50, 345.6, 25, 252, 25, 90, 80, 0, 1]]}]},
    {"name": "Beta", "ett": False, "series": [
        {"name": "B", "index": 448, "protocol": 261, "variants": [["B6", 6, 50, 340, 25, 250, 25, 90, 90, 0, 1]]}]},
]}


async def test_vyber_baterie(hass, hass_ws_client):
    puvodni = {47514: 511, 47504: 510, 45350: 32, 45351: 6, 45352: 500, 45353: 2764, 45354: 500, 45355: 500, 45356: 10,
               45357: 2764, 45358: 10, 47531: 0, 47532: 10, 47617: 448, 47618: 261, 45376: 6}
    inv = Inv("95000ETT00000001", dict(puvodni))
    with patch("custom_components.goodwe_nastaveni.baterie.nacti", return_value=SEZNAM):
        _, (i,) = await spust(hass, inv)
    k = await hass_ws_client(hass)
    vyber = {"inverter": i, "input": 1, "maker": 0, "series": 0}
    assert await ws(k, "battery_select", **vyber) == "locked"
    await ws(k, "unlock", inverter=i, unlock=True)
    b = await ws(k, "battery_list", inverter=i)
    assert b["inputs"] == [1, 2] and [m["offered"] for m in b["makers"]] == [True, False]
    texty = {x["adr"]: x["text"] for g in (await ws(k, "data", inverter=i))["groups"] for c in g["parts"] for x in c["items"]}
    assert texty[47504] == "no battery (510)" and texty[47617] == "Beta · B · B6 (448)"
    for spatne in ({"input": 3}, {"maker": 5}, {"maker": -1}, {"series": 1}, {"series": None}):
        assert await ws(k, "battery_select", **vyber | spatne) == "bad_value"
    assert not inv.zapisy

    r = await ws(k, "battery_select", **vyber)      # baterie se neozve
    assert r["result"] == "ok" and r["bms"] is False and inv.zapisy == [(47514, [292]), (47504, [448])]
    assert await ws(k, "battery_confirm", inverter=i, change=r["id"], variant=1) == "bad_value"

    def prepis(adr):                                # měnič si při změně typu upraví meze sám
        if adr == 47504:
            inv.regs.update({45353: 1, 37002: 1, 37009: 6})
    assert (await ws(k, "undo", inverter=i, change=r["id"]))["result"] == "ok"
    assert {a: inv.regs[a] for a in puvodni} == puvodni
    inv.po_zapisu, inv.zapisy = prepis, []
    r = await ws(k, "battery_select", **vyber)
    assert r["bms"] and r["modules"] == 6 and [v[0] for v in r["variants"]] == [1]
    assert await ws(k, "battery_confirm", inverter=i, change=r["id"], variant=0) == "bad_value"
    assert (await ws(k, "battery_confirm", inverter=i, change=r["id"], variant=1))["result"] == "ok"
    assert inv.zapisy[2:] == [(45350, [50]), (45352, [3456, 250, 2520, 250, 10, 2520, 20]), (47531, [0, 10])]
    h = await ws(k, "history", inverter=i, language="cs")
    assert h[0]["kind"] == "battery" and [c["adr"] for c in h[0]["changes"]] == [47514, 47504, 45350, 45352, 45353, 45354, 45355, 45357, 45358]
    inv.po_zapisu = None
    assert (await ws(k, "undo", inverter=i, change=r["id"]))["result"] == "ok"
    assert {a: inv.regs[a] for a in puvodni} == puvodni

    inv.zapisy = []
    r = await ws(k, "battery_select", inverter=i, input=2, maker=None, series=None)
    assert r["result"] == "ok" and inv.zapisy == [(47618, [511]), (47617, [510])]


async def test_priznaky_smi_mlcet(hass, hass_ws_client):
    inv = Inv("95000ETT00000001", mlci={(28009, 1)}, odmita={(28500, 1)})
    _, (i,) = await spust(hass, inv)
    k = await hass_ws_client(hass)
    assert await ws(k, "read", inverter=i) is None
    r = (await ws(k, "data", inverter=i))["registers"]
    assert "28009" not in r and "28500" not in r and "28550" in r


async def test_automaticke_zalohy(hass, hass_ws_client):
    _, (i,) = await spust(hass, Inv("95000ETT00000001"))
    k = await hass_ws_client(hass)
    for _ in range(7):
        await ws(k, "unlock", inverter=i, unlock=True)
    assert len((await ws(k, "list"))["backups"]) == 5


def test_seznam_baterii():
    from custom_components.goodwe_nastaveni import baterie as B
    seznam = B.nacti()
    assert set(seznam) == {"205", "745"}
    for vyr in (v for s in seznam.values() for v in s):
        assert vyr["name"] and isinstance(vyr["ett"], bool)
        assert len({r["name"] for r in vyr["series"]}) == len(vyr["series"])
        for r in vyr["series"]:
            assert 0 < r["index"] < 1000 and r["index"] != B.BEZ_INDEX
            assert r["protocol"] not in (288, 262, B.BEZ_PROTOKOL) and r["variants"]
            for v in r["variants"]:
                nazev, moduly, ah, nab_v, nab_a, vyb_v, vyb_a, *procenta = v
                assert nazev and type(moduly) is int and type(ah) is int and moduly > 0 and ah > 0
                assert 40 <= vyb_v <= nab_v <= 1500 and nab_a > 0 and vyb_a > 0
                assert len(procenta) == 4 and all(0 <= x <= 100 for x in procenta)
                for _, h in B.zapisy_mezi(1, v):
                    assert all(type(x) is int and 0 <= x <= 0xFFFF for x in h)


async def test_rozvrh_a_prikazy(hass, hass_ws_client):
    inv = Inv("95000ETT00000001", {47549: 0x5500})
    _, (i,) = await spust(hass, inv)
    k = await hass_ws_client(hass)
    assert await ws(k, "command", inverter=i, command="reconnect") == "locked"
    await ws(k, "unlock", inverter=i, unlock=True)
    d = await ws(k, "data", inverter=i)
    polozky = {x["id"]: x for g in d["groups"] for c in g["parts"] for x in c["items"]}
    assert polozky["47547"]["edit"]["schedule"]["empty"] and polozky["45200"]["edit"] == {"command": "clock"}
    assert polozky["47000"]["edit"] is None                      # nová platforma má samostatné přepínače
    h = {"kind": 6, "on": True, "start": "01:00", "end": "05:00", "days": 127, "power": -80, "soc": 100, "months": 4095}
    prazdny = [0, 0, 0x5500, 0, 0, 0]
    plny = [0x0100, 0x0500, 0xF97F, 0xFCE0, 100, 0xFFF]
    zapis = {"inverter": i, "item": "47547"}
    assert await ws(k, "write", **zapis, value=h | {"kind": 0}, seen=prazdny) == "bad_value"
    assert (await ws(k, "write", **zapis, value=h, seen=prazdny))["result"] == "ok"
    assert inv.zapisy == [(47547, plny)]
    assert (await ws(k, "write", **zapis, value=None, seen=plny))["result"] == "ok" and inv.zapisy[-1] == (47547, prazdny)

    inv.zapisy = []
    assert await ws(k, "command", inverter=i, command="factory") == "bad_value"
    assert (await ws(k, "command", inverter=i, command="reconnect"))["result"] == "done"
    assert inv.zapisy == [(45220, [1])]
    inv.zapis_chyba = RequestRejectedException("ILLEGAL DATA ADDRESS")
    assert (await ws(k, "command", inverter=i, command="cold_start"))["result"] == "rejected"
    assert (await ws(k, "command", inverter=i, command="clock"))["result"] == "rejected"
    inv.zapis_chyba = None
    assert (await ws(k, "command", inverter=i, command="clock"))["result"] == "ok"
    h = await ws(k, "history", inverter=i, language="cs")
    assert [(z["kind"], z["command"]) for z in h[:4]] == [
        ("command", "Nastavení hodin měniče"), ("command", "Nastavení hodin měniče"), ("command", "Start bez sítě"), ("command", "Znovu připojit k síti")]
    assert await ws(k, "undo", inverter=i, change=h[0]["id"]) == {"result": "same"}


async def test_dvojice_spicky_a_chytre_nabijeni(hass, hass_ws_client):
    """Měnič drží jen jedno z obou míst a druhé po zápisu sám vyprázdní."""
    smeti = [65535, 0, 768, 0, 0, 0]
    inv = Inv("95000ETT00000001", {47589: 65535, 47591: 768, 47836: 0x5500})
    _, (i,) = await spust(hass, inv)
    k = await hass_ws_client(hass)
    await ws(k, "unlock", inverter=i, unlock=True)

    def druhe(adr):
        if adr in (47589, 47834) and inv.regs[adr + 2] != 0x5500:
            inv.regs[{47589: 47834, 47834: 47589}[adr] + 2] = 0x5500

    inv.po_zapisu = druhe

    def misto(adr):
        return [inv.regs.get(adr + n, 0) for n in range(6)]

    async def zmen(adr, h):
        return await ws(k, "write", inverter=i, item=str(adr), value=h, seen=misto(adr))

    async def posledni():
        return (await ws(k, "history", inverter=i))[0]

    spolecne = {"on": True, "start": "01:00", "end": "05:00", "days": 127, "soc": 50, "months": 4095}
    assert (await zmen(47589, spolecne | {"kind": 3, "power": 5000}))["result"] == "ok"
    spicky = misto(47589)
    assert [c["adr"] for c in (await posledni())["changes"]] == [47589]
    assert (await zmen(47834, spolecne | {"kind": 5, "power": 50}))["result"] == "ok"
    z = await posledni()
    assert {c["adr"] for c in z["changes"]} == {47589, 47834} and misto(47589)[2] == 0x5500
    chytre = misto(47834)

    assert (await ws(k, "undo", inverter=i, change=z["id"]))["result"] == "ok"      # vrátí obě místa
    assert misto(47589) == spicky and misto(47834)[2] == 0x5500
    z = await posledni()
    assert (await ws(k, "undo", inverter=i, change=z["id"]))["result"] == "ok"      # a vrácení jde vrátit taky
    assert misto(47834) == chytre and misto(47589)[2] == 0x5500

    inv.zapisy = []                                # prázdné jako prázdné, nic se nepíše
    s = hass.data[DOMAIN]
    s.data["zalohy"]["v"] = {"menic": "", "model": None, "firmware": "", "cas": "2026-01-01T00:00:00+00:00", "nazev": "v",
                             "registry": {str(a + n): x for a, m in ((47589, spicky), (47834, smeti)) for n, x in enumerate(m)}}
    r = await ws(k, "apply", inverter=i, backup="v", items={"47589": misto(47589)})
    assert r["result"] == "ok" and misto(47589) == spicky and misto(47834)[2] == 0x5500
    assert {c["adr"] for c in (await posledni())["changes"]} == {47589, 47834}


async def test_starsi_platforma_ma_ctyri_rozvrhy(hass, hass_ws_client):
    novy, stary, mlci = Inv("95000ETT00000001"), Inv("9010KETU00000001"), Inv("9010KETU00000002", mlci={(47559, 12)})
    _, idcka = await spust(hass, novy, stary, mlci)
    k = await hass_ws_client(hass)
    assert (await ws(k, "list"))["version"] == VERZE
    pocty, pozn = [], []
    for i in idcka:
        await ws(k, "read", inverter=i)
        d = await ws(k, "data", inverter=i)
        p = {x["adr"]: x for g in d["groups"] for c in g["parts"] for x in c["items"]}
        pocty.append(sum(a in p for a in range(47547, 47589, 6)))
        pozn.append(bool(p[47000]["note"]))
    assert pocty == [7, 4, 2] and pozn == [True, False, False]


async def test_rezim_starsi_platformy(hass, hass_ws_client):
    casy = {47515: 0x0100, 47516: 0x0500, 47517: 0xFFCE, 47518: 0xFF7F}
    inv = Inv("9010KETU00000001", {47000: 3, 47511: 4, 47512: 3000, 45252: 0, **casy})
    _, (i,) = await spust(hass, inv)
    k = await hass_ws_client(hass)
    await ws(k, "unlock", inverter=i, unlock=True)
    pred = dict(inv.regs)

    def smaz(adr):                                 # 47533 smaže nabíjecí časy a sám se vrátí na nulu
        if adr == 47533:
            inv.regs.update({47515: 0x3000, 47516: 0x3000, 47517: 100, 47518: 0, 47533: 0})
    inv.po_zapisu = smaz

    async def rezim(n):
        return await ws(k, "write", inverter=i, item="47000", value=n, seen=[inv.regs[47000]])

    assert await rezim(5) == "bad_value"
    assert (await rezim(0))["result"] == "ok"
    assert inv.zapisy == [(47000, [0]), (47511, [1, 0]), (47533, [1])]
    h = await ws(k, "history", inverter=i, language="cs")
    assert h[0]["kind"] == "mode" and [c["adr"] for c in h[0]["changes"]] == [47000, 47511, 47512, 47515]
    assert (await ws(k, "undo", inverter=i, change=h[0]["id"]))["result"] == "ok"
    assert {a: inv.regs[a] for a in pred} == pred
    inv.zapisy = []
    assert (await rezim(1))["result"] == "ok"
    assert inv.zapisy == [(47000, [1]), (47511, [7, 0]), (45252, [1]), (45248, [4]), (47533, [1])]
    inv.zapisy = []
    assert (await rezim(3))["result"] == "ok" and inv.zapisy == [(47000, [3]), (47511, [1, 0])]


async def test_prenos_sablony(hass, hass_ws_client):
    vzor = {47510: 5000, 45400: 2650, 45402: 1950, 45251: 1, 45244: 32, 47511: 1}
    a, b = Inv("95000ETT00000001", dict(vzor)), Inv("95000ETT00000002", {47510: 6500, 28550: 0})
    _, (i, j) = await spust(hass, a, b)
    k = await hass_ws_client(hass)
    await ws(k, "read", inverter=i)
    z = (await ws(k, "backup", inverter=i, name="Vzor"))["id"]
    kam = {"inverter": j, "backup": z}
    assert await ws(k, "apply", **kam, items={"47510": [6500]}) == "locked"
    await ws(k, "unlock", inverter=j, unlock=True)
    for spatne in ({}, {"45244": [0]}, {"45251": [0]}, {"1": [0]}, {"47510": [6500], "x": [1]}):
        assert await ws(k, "apply", **kam, items=spatne) == "bad_value", spatne
    assert await ws(k, "apply", **kam, items={"47510": [6500], "45400": [1]}) == "changed" and not b.zapisy
    assert await ws(k, "apply", inverter=j, backup="x", items={"47510": [6500]}) == "not_found"

    vyber = {"47510": [6500], "45400": [0], "45402": [0], "47509": [0]}
    odmitnout = [45402]

    async def jednou(cmd, puvodni=b._read_from_socket):       # jedna mez projde až napodruhé
        if cmd[0] == "zapis" and cmd[1] in odmitnout:
            odmitnout.remove(cmd[1])
            raise RequestRejectedException("ILLEGAL DATA VALUE")
        return await puvodni(cmd)
    b._read_from_socket = jednou
    r = await ws(k, "apply", **kam, items=vyber)
    assert r["result"] == "ok" and r["failed"] == []
    assert b.zapisy == [(47510, [5000]), (45400, [2650]), (45402, [1950])]       # stejné se nezapisuje
    assert await ws(k, "apply", **kam, items={"47510": [5000]}) == {"result": "same", "failed": []}
    h = await ws(k, "history", inverter=j)
    assert h[0]["kind"] == "template" and len(h[0]["changes"]) == 3
    assert (await ws(k, "undo", inverter=j, change=h[0]["id"]))["result"] == "ok"
    assert b.regs[47510] == 6500 and b.regs[45400] == b.regs[45402] == 0

    b.drzi = {45402}                               # jedna hodnota neprojde, ostatní ano
    r = await ws(k, "apply", **kam, items=vyber)
    assert r["result"] == "partial" and r["failed"] == [45402] and b.regs[47510] == 5000
    h = await ws(k, "history", inverter=j)
    assert h[0]["result"] == "partial" and [c["adr"] for c in h[0]["changes"]] == [47510, 45400]
    b.drzi = set()
    b.po_zapisu = lambda _: setattr(b, "mrtvy", True)
    b.regs[47510] = 6500
    assert (await ws(k, "apply", **kam, items=vyber | {"45400": [2650]}))["result"] == "unknown"
