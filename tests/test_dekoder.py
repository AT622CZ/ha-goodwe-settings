from collections import Counter

import pytest

from custom_components.goodwe_nastaveni import katalog as K
from custom_components.goodwe_nastaveni.dekoder import prehled, rozvrh


def hodnoty(regs, cesky=True):
    return {i["adr"]: i for s in prehled(regs, cesky) for c in s["parts"] for i in c["items"]}


def test_katalog():
    assert max(Counter(p.klic for p in K.vsechny()).values()) == 1
    for bl in (K.BLOKY_205, K.BLOKY_745):
        assert all(0 < c <= 125 for _, c in bl)
    v745 = {r for a, c in K.BLOKY_745 for r in range(a, a + c)}
    for p in K.vsechny():
        assert all(len(t) == 2 and all(t) for t in (p.nazev, *(p.volby or {}).values()))
        assert set(range(p.adr, p.adr + p.pocet)) <= v745, p


def test_hodnoty():
    h = hodnoty({
        47509: 1, 47510: 6500, 42004: 0, 42005: 6500, 45400: 2700, 45401: 8, 45409: 5250, 45439: 90,
        45514: 65446, 45466: 65036, 45482: 100, 47500: 0, 45256: 1500, 45443: 3, 47514: 0x123, 47000: 77,
        45132: 0, 45133: 9600, 45374: 65535,
    })
    assert {a: i["text"] for a, i in h.items()} == {
        47509: "zapnuto", 47510: "6500 W", 42004: "6500 W", 45400: "270,0 V", 45401: "160 ms", 45409: "52,50 Hz",
        45439: "0,90", 45514: "-0,90", 45466: "-50,0 %", 45482: "vypnuto", 47500: "zapnuto", 45256: "30,00 s",
        45443: "zapnuto, s vypínací frekvencí", 47514: "0x0123", 47000: "neznámá hodnota 77", 45132: "9600 Bd",
    }
    assert h[45400]["range"] == "60 … 300 V"
    assert h[45401]["range"] == "20 … 1310700 ms" and h[45256]["range"] == "0 … 1310,7 s"
    assert hodnoty({45400: 2700}, False)[45400]["text"] == "270.0 V"


@pytest.mark.parametrize("s,ocek", [
    ([0, 0x173B, 1, 127], "vypnuto · nabíjení/vybíjení · 00:00–23:59 · každý den · 1 %"),
    ([0x0600, 0x0800, 0xFFCE, 0xFF3E], "zapnuto · nabíjení/vybíjení · 06:00–08:00 · Po Út St Čt Pá · -50 %"),
    ([0x0600, 0x0800, 0xF97F, 0xFE0C, 100, 0], "zapnuto · nabíjení/vybíjení · 06:00–08:00 · každý den · -50,0 % · SOC 100 %"),
    ([0x0600, 0x0800, 0xFC01, 500, 20, 1], "zapnuto · omezení špiček · 06:00–08:00 · Ne · 5000 W · led"),
    ([12288, 12288, 0, 100, 100, 0], "nenastaveno"),
    ([0, 0, 0x5500, 0, 0, 0], "nenastaveno"),
])
def test_rozvrh(s, ocek):
    assert rozvrh(s, 0) == ocek


def test_nove_polozky():
    h = hodnoty({
        45287: 40, 47760: 100, 45359: 15, 47832: 1, 47833: 2, 45309: 100, 47746: 1, 47745: 3,
        47749: 0xFF3E, 47750: 0x1600, 47751: 0x0600, 47752: 0x5500, 47753: 0, 47754: 0,
        45920: 1800, 45921: 140, 45854: 850, 45855: 15, 45834: 0, 45835: 2500, 45846: 200,
        47874: 1, 47875: 0, 47876: 4200, 47877: 60, 47878: 30, 45572: 65436, 45725: 1000,
        **{47840 + i: x for i, x in enumerate([0x0600, 0x0800, 0xF97F, 0xFE0C, 100, 0])},
    })
    assert {a: i["text"] for a, i in h.items()} == {
        45287: "40 %", 47760: "100 %", 45359: "zapnuto", 47832: "zapnuto", 47833: "vysoký výkon", 45309: "100 A",
        47746: "zapnuto", 47745: "ručně", 47749: "zapnuto · 22:00–06:00 · Po Út St Čt Pá", 47752: "nenastaveno",
        45920: "180,0 V", 45921: "2800 ms", 45854: "85,0 % Un", 45855: "150 ms", 45834: "2,500 s", 45846: "2,00",
        47874: "3 vstupy RCR a EnWG 14a", 47875: "4200 W", 47877: "60 %", 47878: "30 %",
        45572: "-10,0 Qmax/1 % Un", 45725: "100,0 % Pn/s",
        47840: "zapnuto · nabíjení/vybíjení · 06:00–08:00 · každý den · -50,0 % · SOC 100 %",
    }


def test_vyznam_a_manual():
    h = hodnoty({
        45200: 0x1A0C, 45201: 0x1C13, 45202: 0x2223, 47464: 1, 50091: 3, 47479: 0, 47870: 1, 45752: 1, 45755: 0,
        45765: 4, 45571: 1, 45885: 1, 45886: 1200, 47513: 1, 45400: 2700, 45756: 400,
    })
    assert {a: i["text"] for a, i in h.items()} == {
        45200: "28. 12. 2026 19:34:35", 47464: "jen 1, externí", 50091: "1 externí, 2 externí", 47479: "0",
        47870: "zapnuto", 45752: "podle koncové frekvence", 45755: "jmenovitý (Pn)", 45765: "Pd",
        45571: "podle strmosti", 45885: "zapnuto", 45886: "120,0 % Un", 47513: "1", 45400: "270,0 V",
        45756: "40,0 %/Hz",
    }
    assert h[45200]["live"] and not h[45400]["live"]
    assert h[45400]["manual"] and h[45200]["manual"] and not h[47870]["manual"] and not h[45756]["manual"]
    assert hodnoty({45200: 0, 45201: 0, 45202: 0})[45200]["text"] == "nenastaveno"
    assert hodnoty({45200: 0x1A0C, 45201: 0x1C13, 45202: 0x2223}, False)[45200]["text"] == "2026-12-28 19:34:35"


def test_nepouzite_a_starsi_tvar():
    casti = lambda r: {c["name"]: c["unused"] for s in prehled(r, False) for c in s["parts"]}
    assert casti({45838: 0, 45852: 0}) == {"Voltage dip (new format)": True}
    assert casti({45838: 1, 45852: 0}) == {"Voltage dip (new format)": False}
    stare = {47515 + i: 0 for i in range(4)}
    assert list(casti(stare)) == ["Schedules (older format)"]
    assert list(casti(stare | {47547 + i: 0 for i in range(6)})) == ["Schedules"]
