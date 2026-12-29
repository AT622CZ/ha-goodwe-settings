"""ETC/BTC: historie jako text, výběr registrem 55100."""
import asyncio
from types import SimpleNamespace
from unittest.mock import patch

import pytest
from homeassistant.config_entries import ConfigEntryState
from pytest_homeassistant_custom_component.common import MockConfigEntry

import custom_components.goodwe_nastaveni.alarmy.hlidac as H
from custom_components.goodwe_nastaveni.alarmy.dekoder import radky_etc

REAL = asyncio.sleep


def radek(n, cas="2026-05-01 10:%02d:%02d"):
    return f"{n:05d} {cas % (n // 60 % 60, n % 60) if '%' in cas else cas} DSP Bus over volt {n}\r\n".encode()


class Inv:
    """Paměť s čísly záznamů od nejnovějšího; zapsat se smí jen 55100."""

    def __init__(self, sn, cisla, celkem=None, cas=None, zpozdeni=False):
        self.serial_number, self.cisla, self.cas = sn, cisla, cas
        self.celkem = len(cisla) if celkem is None else celkem
        self.od, self.zapisy, self.zpozdeni, self.stary = 0, [], zpozdeni, None

    def _text(self):
        i = self.cisla.index(self.od) if self.od in self.cisla else len(self.cisla)
        a = (self.cas,) if self.cas else ()
        return b"".join(radek(n, *a) for n in self.cisla[i:i + 8])[:240].ljust(240, b"\0")

    async def write_setting(self, co, hodnota):
        assert co == "modbus-55100"
        self.stary = self._text() if self.zpozdeni else None
        self.zapisy.append(hodnota)
        self.od = hodnota

    def _read_command(self, reg, pocet):
        return reg, pocet

    async def _read_from_socket(self, cmd):
        if cmd == (55101, 2):
            b = self.celkem.to_bytes(2, "big") + (self.cisla[0] if self.cisla else 0).to_bytes(2, "big")
        else:
            assert cmd == (55103, 120)
            b, self.stary = self.stary or self._text(), None
        return SimpleNamespace(response_data=lambda: b)


def hlidac(hass, inv):
    e = MockConfigEntry(domain="goodwe", unique_id="SN")
    e.add_to_hass(hass)
    e.mock_state(hass, ConfigEntryState.LOADED)
    e.runtime_data = SimpleNamespace(inverter=inv, coordinator=SimpleNamespace(data={}))
    return H.Hlidac(hass, e.entry_id, "SN", "ETC", {}, True)


@pytest.fixture(autouse=True)
def _bez_cekani():
    with patch("custom_components.goodwe_nastaveni.alarmy.hlidac.asyncio.sleep", lambda s: REAL(0)):
        yield


@pytest.mark.parametrize("zpozdeni", [False, True])
async def test_cteni_a_nove(hass, zpozdeni):
    inv = Inv("950K0ETC0001", list(range(43, 0, -1)), zpozdeni=zpozdeni)
    h, davky = hlidac(hass, inv), []
    h.pridej_na_nove(davky.append)
    await h.async_obnov()
    assert h.chyba is None and h.format.klic == "etc"
    assert [z["sequence"] for z in h.zaznamy] == list(range(43, 0, -1))
    z = h.zaznamy[0]
    assert (z["name"], z["code"], z["category"]) == ("Bus over volt 43", "DSP", "fault")
    assert z["time"].strftime("%Y-%m-%d %H:%M:%S") == "2026-05-01 10:00:43"
    assert not davky and 0 not in inv.zapisy

    n = len(inv.zapisy)
    inv.cisla = [45, 44] + inv.cisla
    inv.celkem = 45
    await h.async_obnov()
    assert len(inv.zapisy) == n + 1 and [z["sequence"] for z in davky[0]] == [45, 44]
    assert [z["sequence"] for z in h.zaznamy] == list(range(45, 0, -1))

    # uložená data se načtou zpět
    g = H.Hlidac(hass, h.goodwe_id, "SN", "ETC", {}, True)
    await g.async_nacti_ulozene()
    assert g.zaznamy == h.zaznamy


async def test_pretoceni(hass):
    cisla = list(range(20, 0, -1)) + list(range(65000, 64020, -1))
    h = hlidac(hass, inv := Inv("9BTC1", cisla))
    await h.async_obnov()
    assert h.chyba is None and 65000 in inv.zapisy
    assert [z["sequence"] for z in h.zaznamy] == cisla[:512]


async def test_prazdna_a_necitelna(hass):
    h = hlidac(hass, inv := Inv("9BTN1", []))
    await h.async_obnov()
    assert h.chyba is None and not h.zaznamy and not inv.zapisy
    h = hlidac(hass, Inv("9ETC1", [2, 1], cas="01/05/26 10:00:00"))
    await h.async_obnov()
    assert "01/05/26" in h.chyba and h.nacteno is None
    h = hlidac(hass, Inv("9ETC1", [], celkem=5))
    await h.async_obnov()
    assert "Nečitelná" in h.chyba


def test_useknuty_radek():
    data = (radek(3) + radek(2))[:-3].ljust(240, b"\0")
    assert [z[:5] for z in radky_etc(data)] == [b"00003"]
