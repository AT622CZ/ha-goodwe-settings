"""Jednorázové příkazy a změna pracovního režimu na starší platformě. Bez závislosti na HA."""

from __future__ import annotations

from dataclasses import dataclass

T = tuple[str, str]   # (česky, anglicky)


@dataclass(frozen=True, slots=True)
class Prikaz:
    """Zápis, který se zpátky nečte: měnič ho vykoná a registr nic nedrží."""

    nazev: T
    popis: T
    varovani: str | None
    adr: int
    hodnota: int


HODINY = "clock"
HODINY_ADR = 45200
HODINY_NAZEV: T = ("Nastavení hodin měniče", "Setting the inverter clock")
PRIKAZY: dict[str, Prikaz] = {
    "reconnect": Prikaz(
        ("Znovu připojit k síti", "Reconnect to the grid"),
        ("měnič znovu zkontroluje síť a připojí se, úplně se nevypne",
         "the inverter checks the grid again and reconnects, without shutting down"),
        "stop", 45220, 1),
    "stop": Prikaz(
        ("Zastavit měnič", "Stop the inverter"),
        ("přestane vyrábět i nabíjet, dokud se znovu nespustí", "stops producing and charging until it is started again"),
        "stop", 45219, 1),
    "start": Prikaz(
        ("Spustit měnič", "Start the inverter"), ("po zastavení", "after a stop"), None, 45218, 1),
    "cold_start": Prikaz(
        ("Start bez sítě", "Start without grid"),
        ("jednou rozjede ostrovní provoz z baterie, když není síť", "starts off-grid operation from the battery once, when there is no grid"),
        "backup", 45248, 4),
    "clear_overload": Prikaz(
        ("Smazat historii přetížení", "Clear overload history"),
        ("po opakovaném přetížení zálohy, aby se výstup zase zapnul",
         "after repeated overloads of the backup output, so that it can turn on again"),
        "backup", 45260, 2),
}

REZIM = 47000
_EMS = 47511                       # dva registry: režim a výkon
_VYMAZ = (47533, [1], False)       # smaže nabíjecí časy; zpátky se nečte
# Co může změna režimu přepsat, aby se to dalo vrátit.
REZIM_ZALOHA = [(47000, 1), (_EMS, 2), (45252, 1), *((47515 + 4 * i, 4) for i in range(4)),
                *((47547 + 6 * i, 6) for i in range(2)), (47589, 6)]


def zapisy_rezimu(rezim: int) -> list[tuple]:
    """Pořadí zápisů pro pracovní režim; False na konci = příkaz, zpátky se nečte."""
    if rezim == 1:
        return [(REZIM, [1]), (_EMS, [7, 0]), (45252, [1]), (45248, [4], False), _VYMAZ]
    zapisy = [(REZIM, [rezim]), (_EMS, [1, 0])]
    return zapisy if rezim == 3 else [*zapisy, _VYMAZ]


def hodiny(t) -> list[int]:
    """Čas na registry: [rok a měsíc, den a hodina, minuta a sekunda]."""
    return [(t.year - 2000) << 8 | t.month, t.day << 8 | t.hour, t.minute << 8 | t.second]


def na_vteriny(s: list[int]) -> int | None:
    """Vteřiny od začátku měsíce, na porovnání dvou blízkých časů."""
    d, h, m, v = s[1] >> 8, s[1] & 0xFF, s[2] >> 8, s[2] & 0xFF
    return ((d * 24 + h) * 60 + m) * 60 + v if h < 24 and m < 60 and v < 60 else None
