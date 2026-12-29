"""Stav senzorů s časem a názvem alarmu."""
from homeassistant.util import dt as dt_util
from custom_components.goodwe_nastaveni.alarmy.entita import radek


def test_radek():
    ted = dt_util.now().replace(month=9, day=2, hour=8, minute=5)
    z = {"time": ted, "name": "Výpadek sítě"}
    assert radek(z, True) == "2. 9. 08:05 Výpadek sítě"
    assert radek({**z, "time": ted.replace(year=2023)}, True) == "2. 9. 2023 08:05 Výpadek sítě"
    assert radek({**z, "time": ted.replace(year=2023)}, False) == "2023-09-02 08:05 Výpadek sítě"
    assert radek(None, True) == "Žádný" and radek(None, False) == "None"
    assert len(radek({**z, "name": "x" * 400}, True)) == 255
