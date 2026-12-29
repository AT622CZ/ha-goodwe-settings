
import custom_components.goodwe_nastaveni.alarmy.hlidac as H
from tests.test_alarmy import etu
from custom_components.goodwe_nastaveni.alarmy.entita import popis
async def test_nuly(hass):
    h=H.Hlidac(hass,'x','S','G',{},False); h.format=H.ETU
    h._nastav([etu(9,5000,1<<12,3),etu(8,4000,0),etu(7,3500,0,3),etu(6,3000,0x28020200),etu(5,2000,0x28020200),etu(4,1500,0),etu(3,1000,1<<25)])
    z=h.zaznamy; print([popis(x) for x in z])
    assert [x['sequence'] for x in z]==[9,6,5,3]
    assert [x['end'] and int(x['end'].replace(tzinfo=H.UTC).timestamp()) for x in z]==[None,4000,None,1500]
    assert z[1]['category']=='grid' and z[3]['category']=='fault'
