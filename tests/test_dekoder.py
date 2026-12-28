from collections import Counter

import pytest

from custom_components.goodwe_nastaveni import katalog as K
from custom_components.goodwe_nastaveni.dekoder import prehled, rozvrh


def hodnoty(regs, cesky=True):
    return {i["adr"]: i for s in prehled(regs, cesky) for c in s["parts"] for i in c["items"]}


def test_katalog():
    assert max(Counter(p.adr for p in K.vsechny()).values()) == 1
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


def test_nepouzite_a_starsi_tvar():
    casti = lambda r: {c["name"]: c["unused"] for s in prehled(r, False) for c in s["parts"]}
    assert casti({45838: 0, 45852: 0}) == {"Voltage dip (new format)": True}
    assert casti({45838: 1, 45852: 0}) == {"Voltage dip (new format)": False}
    stare = {47515 + i: 0 for i in range(4)}
    assert list(casti(stare)) == ["Schedules (older format)"]
    assert list(casti(stare | {47547 + i: 0 for i in range(6)})) == ["Schedules"]
