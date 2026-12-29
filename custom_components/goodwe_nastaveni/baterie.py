"""Seznam baterií a co se při výběru baterie zapisuje. Bez závislosti na HA.

Měnič si pamatuje číslo typu a protokol baterie a vedle toho číselné meze (kapacita,
napětí, proudy, nejnižší nabití). Seznam v baterie.json říká, co k sobě patří.
"""

from __future__ import annotations

import json
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

BEZ_INDEX, BEZ_PROTOKOL = 510, 511
BMS_POCET = 8
# Řady, kterým výrobce nabízí jen část seznamu novější platformy.
JEN_VYBRANE = ("ETT", "HTA", "BTT", "EBR", "ETB", "REB")


@dataclass(frozen=True, slots=True)
class Vstup:
    """Kde má který bateriový vstup svoje registry."""

    protokol: int
    index: int
    kapacita: int
    meze: int                # 7 registrů za sebou
    bms: int                 # 8 registrů: první = BMS odpovídá, poslední = počet modulů


VSTUPY = {
    1: Vstup(47514, 47504, 45350, 45352, 37002),
    2: Vstup(47618, 47617, 45375, 45377, 39000),
}
NOUZOVE = 47531              # nouzové nabíjení od, do; společné pro oba vstupy


def nacti() -> dict[str, list[dict]]:
    """Seznam z baterie.json: platforma -> výrobci -> řady -> varianty.

    Sloupce varianty: název, počet modulů, Ah, nabíjecí V a A, vybíjecí V a A,
    hloubka vybití se sítí a v ostrovu, nouzové nabíjení od a do.
    """
    return json.loads((Path(__file__).parent / "baterie.json").read_text(encoding="utf-8"))


def rada(seznam: list[dict], vyrobce: int, cislo: int) -> dict | None:
    if not 0 <= vyrobce < len(seznam) or not 0 <= cislo < len(seznam[vyrobce]["series"]):
        return None
    return seznam[vyrobce]["series"][cislo]


def zapisy_typu(vstup: int, index: int, protokol: int) -> list[tuple[int, list[int]]]:
    """První krok: komu má měnič rozumět."""
    v = VSTUPY[vstup]
    return [(v.protokol, [protokol]), (v.index, [index])]


def zapisy_mezi(vstup: int, varianta: list) -> list[tuple[int, list[int]]]:
    """Druhý krok: číselné meze podle vybrané varianty."""
    v = VSTUPY[vstup]
    _, _, ah, nab_v, nab_a, vyb_v, vyb_a, dod_sit, dod_ostrov, od, do = varianta
    d = lambda x: round(x * 10)   # noqa: E731
    return [
        (v.kapacita, [ah]),
        (v.meze, [d(nab_v), d(nab_a), d(vyb_v), d(vyb_a), round(100 - dod_sit), d(vyb_v), round(100 - dod_ostrov)]),
        (NOUZOVE, [d(od), d(do)]),
    ]


def popis(seznam: list[dict], regs: Mapping[int, int], vstup: int, cesky: bool) -> str | None:
    """Jméno baterie, kterou má měnič nastavenou; None, když ji seznam nezná."""
    v = VSTUPY[vstup]
    index, protokol = regs.get(v.index), regs.get(v.protokol)
    if index in (None, 0xFFFF):
        return None
    if index == BEZ_INDEX and protokol == BEZ_PROTOKOL:
        return "bez baterie" if cesky else "no battery"
    moduly = regs.get(v.kapacita + 1)
    nalezene = [(vyr["name"], r) for vyr in seznam for r in vyr["series"] if r["index"] == index]
    if not nalezene:
        return None
    # stejné číslo může mít víc řad, přednost má ta se stejným protokolem
    vyr, r = next((x for x in nalezene if x[1]["protocol"] == protokol), nalezene[0])
    modely = [x[0] for x in r["variants"] if x[1] == moduly]
    return " · ".join([vyr, r["name"], *modely[:1]])


def popisy(seznam: list[dict], regs: Mapping[int, int], cesky: bool) -> dict[int, str]:
    return {VSTUPY[i].index: t for i in VSTUPY if (t := popis(seznam, regs, i, cesky))}
