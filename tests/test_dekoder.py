from collections import Counter
from datetime import datetime

import pytest

from custom_components.goodwe_nastaveni import akce as A
from custom_components.goodwe_nastaveni import dekoder as D
from custom_components.goodwe_nastaveni import katalog as K
from custom_components.goodwe_nastaveni import rozvrhy as R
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
    ([0x0600, 0x0800, 0xFC01, 500, 20, 1], "zapnuto · omezení špiček · 06:00–08:00 · Ne · 5000 W · SOC 20 % · led"),
    ([0x0600, 0x0800, 0xF97F, 500, 0, 0x0FFF], "zapnuto · nabíjení/vybíjení · 06:00–08:00 · každý den · 50,0 %"),
    ([0, 0x0A1E, 0xFA7F, 500, 0, 0x0003], "zapnuto · chytré nabíjení · od 10:30 · každý den · 50,0 % · led úno"),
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


H = {"on": True, "start": "06:00", "end": "08:00", "days": 0x3E, "power": -50, "soc": 90, "months": 0xFFF}


@pytest.mark.parametrize("typ,adr,novy,h,ocek", [
    ("ROZVRH2", 47547, True, {"kind": 6}, [0x0600, 0x0800, 0xF93E, 0xFE0C, 90, 0xFFF]),
    ("ROZVRH2", 47547, True, {"kind": 6, "on": False, "power": 12.5}, [0x0600, 0x0800, 0x063E, 125, 0, 0xFFF]),
    ("ROZVRH2", 47547, False, {"kind": 0}, [0x0600, 0x0800, 0xFF3E, 0xFFCE, 90, 0xFFF]),
    ("ROZVRH2", 47547, False, {"kind": 0, "power": 50}, [0x0600, 0x0800, 0xFF3E, 50, 100, 0xFFF]),
    ("ROZVRH1", 47515, False, {"kind": 0}, [0x0600, 0x0800, 0xFFCE, 0xFF3E]),
    ("ROZVRH2", 47589, True, {"kind": 3, "power": 5000}, [0x0600, 0x0800, 0xFC3E, 500, 90, 0xFFF]),
    ("ROZVRH2", 47834, True, {"kind": 5, "power": 50}, [0, 0x0600, 0xFA7F, 500, 0, 0xFFF]),
    ("ZAKAZ", 47749, True, {"kind": 255}, [0xFF3E, 0x0600, 0x0800]),
])
def test_rozvrh_tam_a_zpet(typ, adr, novy, h, ocek):
    assert R.sloz(typ, adr, novy, H | h) == ocek
    zpet = R.rozeber(typ, ocek)
    assert R.sloz(typ, adr, novy, zpet) == ocek


@pytest.mark.parametrize("h", [
    {"kind": 0}, {"kind": 3}, {"kind": True}, {"on": 1}, {"start": "24:00"}, {"start": "6:00"}, {"start": None}, {"end": "06:00"},
    {"days": 0}, {"days": 128}, {"days": 1.0}, {"months": 0}, {"months": 4096}, {"power": 101}, {"power": 0.05}, {"power": None},
    {"power": float("nan")}, {"soc": 101}, {"soc": None},
])
def test_rozvrh_spatne(h):
    assert R.sloz("ROZVRH2", 47547, True, H | {"kind": 6} | h) is None
    assert R.sloz("ROZVRH2", 47547, True, "x") is None and R.sloz("ROZVRH2", 47547, True, {}) is None


def test_prenos():
    p = {x.klic: x for x in K.vsechny()}
    assert D.prenes(p["47510"], [6500]) == [6500] and D.prenes(p["47510"], [40000 - 65536 & 0xFFFF]) == [40000]
    assert D.prenes(p["45400"], [9999]) is None and D.prenes(p["45251"], [7]) is None      # mimo rozsah
    for nesmi in ("45244", "47000", "47038", "45132", "47514", "45200"):
        assert D.prenes(p[nesmi], [0] * p[nesmi].pocet, False) is None
    stary, novy = [0x0600, 0x0800, 0xFF7F, 0xFFCE, 90, 0], [0x0600, 0x0800, 0xF97F, 0xFE0C, 90, 0xFFF]
    assert D.prenes(p["47547"], stary, True) == novy
    assert D.prenes(p["47547"], novy, False) == [0x0600, 0x0800, 0xFF7F, 0xFFCE, 90, 0xFFF]
    assert D.prenes(p["47547"], [0x3000, 0x3000, 0, 100, 100, 0], True) == [0, 0, 0x5500, 0, 0, 0]
    assert D.prenes(p["47547"], [0x0600, 0x0800, 0xFE7F, 0, 0, 0], True) is None           # spínání zátěže
    assert D.prenes(p["45443"], [3], False) == [3] and D.prenes(p["45443"], [3]) is None and D.prenes(p["45443"], [2]) is None
    assert D.prenes(p["45482"], [100]) == [100] and D.prenes(p["45482"], [5]) == [5] and D.prenes(p["45482"], [50]) is None


def test_rezim_podle_platformy():
    p = {x.klic: x for x in K.vsechny()}
    assert [D.zapisovatelna(p[a], n) for a in ("47000", "47038", "47605") for n in (True, False)] == [False, True, True, False, True, False]
    assert D._poznamka(p["47000"], False) is None and "ostrovní" in D._poznamka(p["47038"], False)[0]
    assert D._poznamka(p["47605"], True) is None and "záložní" in D._poznamka(p["47605"], False)[0]


def test_hodiny_na_registry():
    s = A.hodiny(datetime(2026, 12, 28, 19, 34, 35))
    assert s == [0x1A0C, 0x1C13, 0x2223] and A.na_vteriny(s) - A.na_vteriny([0x1A0C, 0x1C13, 0x221E]) == 5
    assert A.na_vteriny([0, 0x0FFF, 0]) is None


def test_casova_konstanta_a_ucinik():
    from custom_components.goodwe_nastaveni.dekoder import prenes, text
    from custom_components.goodwe_nastaveni.katalog import vsechny
    p = {x.adr: x for x in vsechny()}
    assert [text(p[45512], [n], 0) for n in (0, 683, 439, 4096, 14)] == ["nenastaveno", "1 s", "1,7 s", "0 s", "58 s"]
    assert prenes(p[45512], [439]) == [439] and prenes(p[45512], [0]) is None
    assert text(p[45540], [100], 1) == "1.00" and text(p[45482], [100], 1) == "off"
    assert prenes(p[45540], [5]) == [5] and prenes(p[45351], [9]) is None
