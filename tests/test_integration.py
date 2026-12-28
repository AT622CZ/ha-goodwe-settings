"""Celá integrace proti falešnému měniči, který nedovolí nic zapsat."""
import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

import pytest
from goodwe.exceptions import RequestFailedException, RequestRejectedException
from homeassistant.config_entries import ConfigEntryState
from homeassistant.setup import async_setup_component
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.goodwe_nastaveni.const import DOMAIN
from custom_components.goodwe_nastaveni.katalog import BLOKY_205, BLOKY_745


class Inv:
    def __init__(self, sn, regs=None, odmita=(), mlci=()):
        self.serial_number, self.model_name, self.firmware = sn, "GW-TEST", "01"
        self.regs, self.odmita, self.mlci = regs or {}, set(odmita), set(mlci)
        self.dotazy, self.mrtvy, self.soubezne = [], False, 0

    def _read_command(self, reg, pocet):
        return reg, pocet

    async def _read_from_socket(self, cmd):
        self.soubezne += 1
        assert self.soubezne == 1
        self.dotazy.append(cmd)
        await asyncio.sleep(0)
        self.soubezne -= 1
        if self.mrtvy or cmd in self.mlci:
            raise RequestFailedException("no response", 1)
        if cmd in self.odmita:
            raise RequestRejectedException("ILLEGAL DATA ADDRESS")
        b = b"".join(self.regs.get(cmd[0] + i, 0).to_bytes(2, "big") for i in range(cmd[1]))
        return SimpleNamespace(response_data=lambda: b)


@pytest.fixture(autouse=True)
def _prostredi(enable_custom_integrations):
    with patch("custom_components.goodwe_nastaveni.spravce.PAUZA", 0):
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
                    ("import", {"name": "", "data": {}})):
        assert await ws(k, typ, **kw) == "unauthorized"


def test_nic_se_nezapisuje():
    from pathlib import Path
    kod = "".join(p.read_text() for p in Path("custom_components/goodwe_nastaveni").glob("*.py"))
    assert "write" not in kod.lower() and "_command(" in kod
