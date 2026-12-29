"""Rozvrhy a zakázané časy: co se dá v panelu nastavit a jak se to uloží. Bez závislosti na HA.

Přepínač rozvrhu (horní byte) nese i druh: vypnuto = číslo druhu, zapnuto = 0xFF minus číslo druhu.
"""

from __future__ import annotations

from dataclasses import dataclass

VSECHNY_DNY, VSECHNY_MESICE = 0x7F, 0x0FFF
SPICKY = (47589, 47834)      # tahle místa patří omezení špiček nebo chytrému nabíjení, ne nabíjení podle času
ZAKAZ = 255                  # vlastní označení zakázaného času generátoru, v měniči není


@dataclass(frozen=True, slots=True)
class Druh:
    nazev: tuple[str, str]
    pole: tuple[str, ...]            # co se u něj zadává
    vykon: tuple[float, float, float, str] | None = None   # od, do, krok, jednotka
    nasobek: float = 1               # kolik jednotek je jedna v registru


_VSE = ("start", "end", "days", "power", "soc", "months")
_NABIJENI = ("nabíjení nebo vybíjení", "charge or discharge")
DRUHY = {
    0: Druh(_NABIJENI, _VSE, (-100, 100, 1, "%")),
    3: Druh(("omezení špiček odběru", "peak shaving"), _VSE, (0, 100000, 10, "W"), 10),
    5: Druh(("chytré nabíjení", "smart charging"), ("start", "power", "months"), (0, 100, 0.1, "%"), 0.1),
    6: Druh(_NABIJENI, _VSE, (-100, 100, 0.1, "%"), 0.1),
    ZAKAZ: Druh(("zakázaný čas", "prohibited hours"), ("start", "end", "days")),
}


def druhy(typ: str, adr: int, novy: bool) -> tuple[int, ...]:
    """Co se do daného místa smí uložit; `novy` = novější platforma."""
    if typ == "ZAKAZ":
        return (ZAKAZ,)
    if typ == "ROZVRH1":
        return (0,)
    if adr in SPICKY:
        return (3, 5) if novy else (3,)
    return (6,) if novy else (0,)


def _cas(r: int) -> str | None:
    h, m = r >> 8, r & 0xFF
    return f"{h:02d}:{m:02d}" if h < 24 and m < 60 else None


def _na_cas(t) -> int | None:
    if not isinstance(t, str) or len(t) != 5 or t[2] != ":" or not (t[:2] + t[3:]).isascii() or not (t[:2] + t[3:]).isdigit():
        return None
    h, m = int(t[:2]), int(t[3:])
    return h << 8 | m if h < 24 and m < 60 else None


def nenastaveny(typ: str, novy: bool) -> list[int]:
    """Prázdné místo."""
    if typ == "ZAKAZ":
        return [0x5500, 0, 0]
    if typ == "ROZVRH1":
        return [0x3000, 0x3000, 100, 0]
    return [0, 0, 0x5500, 0, 0, 0] if novy else [0x3000, 0x3000, 0, 100, 100, 0]


def rozeber(typ: str, s: list[int]) -> dict | None:
    """Registry na hodnoty pro panel; None = nenastaveno nebo nesrozumitelné."""
    if typ == "ZAKAZ":
        prepinac, od, do = s
        vykon = soc = mesice = 0
    elif typ == "ROZVRH1":
        od, do, vykon, prepinac = s
        soc = mesice = 0
    else:
        od, do, prepinac, vykon, soc, mesice = s
    b = prepinac >> 8
    if b == 0x55 or _cas(od) is None or _cas(do) is None or not (od or do or prepinac):
        return None
    if typ == "ROZVRH2":
        zapnuto = b >= 0x80
        druh = 0xFF - b if zapnuto else b
    else:
        zapnuto, druh = b != 0, ZAKAZ if typ == "ZAKAZ" else 0
    if druh not in DRUHY or (typ != "ZAKAZ" and druh == ZAKAZ):
        return None
    if vykon >= 0x8000 and druh != 3:
        vykon -= 0x10000
    if druh == 5:              # uložený je jen začátek, a to na místě konce
        od, do = do, 0
    return {
        "kind": druh, "on": zapnuto, "start": _cas(od), "end": _cas(do), "days": prepinac & VSECHNY_DNY,
        "power": round(vykon * DRUHY[druh].nasobek, 1), "soc": soc, "months": mesice & VSECHNY_MESICE,
    }


def sloz(typ: str, adr: int, novy: bool, h: dict | None) -> list[int] | None:
    """Hodnoty z panelu na registry; None = nepovolené. Hodnota None místo smaže."""
    if h is None:
        return nenastaveny(typ, novy)
    if not isinstance(h, dict) or type(h.get("on")) is not bool:
        return None
    druh = h.get("kind")
    if type(druh) is not int or druh not in druhy(typ, adr, novy):
        return None
    d = DRUHY[druh]

    def cele(klic: str, od: int, do: int) -> int | None:
        x = h.get(klic)
        return x if type(x) is int and od <= x <= do else None

    od = _na_cas(h.get("start"))
    do = _na_cas(h.get("end")) if "end" in d.pole else 0
    dny = cele("days", 1, VSECHNY_DNY) if "days" in d.pole else VSECHNY_DNY
    if od is None or do is None or dny is None or ("end" in d.pole and od == do):
        return None
    if typ == "ZAKAZ":
        return [(0xFF00 if h["on"] else 0) | dny, od, do]
    vykon = h.get("power")
    if type(vykon) not in (int, float) or not d.vykon[0] <= vykon <= d.vykon[1]:
        return None
    n = round(vykon / d.nasobek)
    if abs(n * d.nasobek - vykon) > 1e-6:
        return None
    prepinac = (0xFF - druh if h["on"] else druh) << 8 | dny
    if typ == "ROZVRH1":
        return [od, do, n & 0xFFFF, prepinac]
    mesice = cele("months", 0 if druh in (0, 3) else 1, VSECHNY_MESICE)
    if mesice is None:
        return None
    if druh == 5:
        return [0, od, prepinac, n, 0, mesice]
    if druh != 3 and n > 0:    # při vybíjení se cílové nabití nepoužívá
        soc = 100 if druh == 0 else 0
    else:
        soc = cele("soc", 0, 100)
    return None if soc is None else [od, do, prepinac, n & 0xFFFF, soc, mesice]


def pro_platformu(h: dict, novy: bool) -> dict:
    """Nabíjení podle času má na každé platformě jiné číslo druhu, význam je stejný."""
    if h["kind"] not in (0, 6):
        return h
    return {**h, "kind": 6, "months": h["months"] or VSECHNY_MESICE} if novy else {**h, "kind": 0}


def druhe_misto(adr: int, novy: bool) -> int | None:
    """Novější měnič drží nastavené jen jedno místo ze SPICKY; po zápisu do něj druhé sám vyprázdní."""
    return SPICKY[1 - SPICKY.index(adr)] if novy and adr in SPICKY else None


def stejne(adr: int, a: list[int], b: list[int]) -> bool:
    """Totéž nastavení; prázdné místo ze SPICKY má víc podob."""
    return a == b or (adr in SPICKY and len(a) == len(b) == 6
                      and rozeber("ROZVRH2", a) is None and rozeber("ROZVRH2", b) is None)


def prazdne_napred(zapisy: list[tuple]) -> list[tuple]:
    """Vyprázdnění místa ze SPICKY musí přijít před nastavením druhého."""
    return sorted(zapisy, key=lambda z: z[0] in SPICKY and rozeber("ROZVRH2", z[1]) is not None)


def uprava(typ: str, adr: int, novy: bool, s: list[int], j: int) -> dict:
    """Popis pro dialog v panelu."""
    nabidka = druhy(typ, adr, novy)
    h = rozeber(typ, s)
    return {
        "value": h if h and h["kind"] in nabidka else None,
        "empty": h is None,
        "kinds": [{
            "id": i, "name": DRUHY[i].nazev[j],
            "fields": [p for p in DRUHY[i].pole if typ != "ROZVRH1" or p not in ("soc", "months")],
            "power": DRUHY[i].vykon,
            # záporný výkon nabíjí
            "signed": i in (0, 6),
        } for i in nabidka],
    }
