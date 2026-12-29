"""Převod registrů na čitelné hodnoty podle katalogu. Bez závislosti na HA."""

from __future__ import annotations

import math
from collections.abc import Mapping

try:
    from .katalog import MIMO_MANUAL, SKUPINY, VELIKOST, Polozka, Podskupina
    from .pravidla import NEZAPISOVAT, neumi, varovani
except ImportError:   # samostatné spuštění mimo HA
    from katalog import MIMO_MANUAL, SKUPINY, VELIKOST, Polozka, Podskupina
    from pravidla import NEZAPISOVAT, neumi, varovani

DNY = (("Ne", "Po", "Út", "St", "Čt", "Pá", "So"), ("Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"))
MESICE = (
    ("led", "úno", "bře", "dub", "kvě", "čvn", "čvc", "srp", "zář", "říj", "lis", "pro"),
    ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"),
)
DRUHY = {
    0: ("nabíjení/vybíjení", "charge/discharge"), 1: ("spínání zátěže", "load switching"),
    2: ("chytré spínání zátěže", "smart load switching"), 3: ("omezení špiček", "peak shaving"),
    4: ("záloha", "backup"), 5: ("chytré nabíjení", "smart charging"), 6: ("nabíjení/vybíjení", "charge/discharge"),
}


def _slova(regs: Mapping[int, int], adr: int, pocet: int) -> list[int] | None:
    s = [regs.get(adr + i) for i in range(pocet)]
    return None if None in s else s


def surove(p: Polozka, regs: Mapping[int, int]) -> list[int] | None:
    """Registry položky; None, když je měnič nemá (nepřečteno nebo samé 0xFFFF)."""
    s = _slova(regs, p.adr, p.pocet)
    if s is None:
        return None
    if not p.typ.startswith("S") and all(x == 0xFFFF for x in s):
        return None
    return s


def cislo(p: Polozka, s: list[int]) -> int:
    n = 0
    for x in s:
        n = n << 16 | x
    if p.typ in ("S16", "S32") and n >> (16 * len(s) - 1):
        n -= 1 << 16 * len(s)
    return n


def _des(krok: float) -> int:
    return len(f"{krok:g}".split(".")[1]) if krok < 1 else 0


def _cislo_text(x: float, des: int, j: int) -> str:
    t = f"{x:.{des}f}"
    return t.replace(".", ",") if j == 0 else t


def _s_jednotkou(t: str, jed: str) -> str:
    return f"{t} {jed}" if jed else t


def _cas(r: int) -> str | None:
    h, m = r >> 8, r & 0xFF
    return f"{h:02d}:{m:02d}" if h < 24 and m < 60 else None


def _dny(maska: int, j: int) -> str:
    dn = [DNY[j][i] for i in (1, 2, 3, 4, 5, 6, 0) if maska >> i & 1]
    return ("každý den", "every day")[j] if len(dn) == 7 else " ".join(dn) or ("žádný den", "no day")[j]


def rozvrh(s: list[int], j: int) -> str:
    """4 registry (starší tvar) nebo 6 (novější: navíc nabití a měsíce)."""
    if len(s) == 4:
        od, do, vykon, dny = s
        soc = mesice = None
    else:
        od, do, dny, vykon, soc, mesice = s
    nenastaveno = ("nenastaveno", "not set")[j]
    b = dny >> 8
    if b == 0x55 or _cas(od) is None or _cas(do) is None or (od == do == 0 and not dny):
        return nenastaveno
    if len(s) == 4:
        druh, zapnuto = 0, b != 0
    else:
        zapnuto = b >= 0x80
        druh = 0xFF - b if zapnuto else b
    if druh not in DRUHY:
        return f"0x{' '.join(f'{x:04X}' for x in s)}"
    if vykon >= 0x8000:
        vykon -= 0x10000
    if druh == 3:
        v = f"{vykon * 10} W"
    elif druh in (1, 2):
        v = ""
    else:
        v = f"{_cislo_text(vykon / 10, 1, j)} %" if druh == 6 else f"{vykon} %"
    casti = [
        (("vypnuto", "off"), ("zapnuto", "on"))[zapnuto][j], DRUHY[druh][j], f"{_cas(od)}–{_cas(do)}",
        _dny(dny, j), v,
    ]
    if soc is not None and druh in (0, 4, 5, 6):
        casti.append(f"SOC {soc} %")
    if mesice and mesice & 0xFFF != 0xFFF:
        casti.append(" ".join(MESICE[j][i] for i in range(12) if mesice >> i & 1))
    return " · ".join(c for c in casti if c)


def zakaz(s: list[int], j: int) -> str:
    """Čas, kdy generátor nesmí běžet: [zapnuto a dny, od, do]."""
    dny, od, do = s
    b = dny >> 8
    if b == 0x55 or not any(s) or _cas(od) is None or _cas(do) is None:
        return ("nenastaveno", "not set")[j]
    return " · ".join((
        (("vypnuto", "off"), ("zapnuto", "on"))[b != 0][j], f"{_cas(od)}–{_cas(do)}", _dny(dny, j)))


def hodiny(s: list[int], j: int) -> str:
    """Hodiny měniče: [rok a měsíc, den a hodina, minuta a sekunda]."""
    r, m, d, h, mi, se = (x for reg in s for x in (reg >> 8, reg & 0xFF))
    if not (1 <= m <= 12 and 1 <= d <= 31 and h < 24 and mi < 60 and se < 60):
        return ("nenastaveno", "not set")[j]
    den = f"{d}. {m}. {2000 + r}" if j == 0 else f"{2000 + r}-{m:02d}-{d:02d}"
    return f"{den} {h:02d}:{mi:02d}:{se:02d}"


def text(p: Polozka, s: list[int], j: int) -> str:
    """Hodnota pro člověka; j = 0 česky, 1 anglicky."""
    if p.typ.startswith("ROZVRH"):
        return rozvrh(s, j)
    if p.typ == "ZAKAZ":
        return zakaz(s, j)
    if p.typ == "HODINY":
        return hodiny(s, j)
    n = cislo(p, s)
    if p.typ == "HEX":
        return f"0x{n:04X}"
    if p.typ == "BIT":
        return p.volby[n >> p.bit & 1][j]
    if p.typ == "BITY":
        if not n & 1:
            return ("vypnuto", "off")[j]
        return ", ".join(v[j] for b, v in p.volby.items() if n >> b & 1)
    if p.typ == "PF":
        if n == 100:
            return ("vypnuto", "off")[j]
        if 1 <= n <= 20:
            return _cislo_text(-(100 - n) / 100, 2, j)
        return _cislo_text(n / 100, 2, j) if 80 <= n < 100 else str(n)
    if p.volby is not None:
        return p.volby[n][j] if n in p.volby else f"{('neznámá hodnota', 'unknown value')[j]} {n}"
    return _s_jednotkou(_cislo_text(n * p.krok, _des(p.krok), j), p.jed)


def rozsah(p: Polozka, j: int) -> str | None:
    if p.volby is not None or p.roz is None:
        return None
    a, b = (_cislo_text(x, 0 if x == int(x) else 1, j) for x in p.roz)
    return _s_jednotkou(f"{a} … {b}", p.jed)


_PODLE_ADR = [p for s in SKUPINY for c in s.casti for p in c.polozky if p.bit is None]


def uprava(p: Polozka, s: list[int], j: int) -> dict | None:
    """Čím se dá položka v panelu změnit; None = jen ke čtení."""
    if not zapisovatelna(p):
        return None
    n = cislo(p, s)
    if p.volby is not None:
        return {"options": [[k, v[j]] for k, v in p.volby.items()], "value": n, "warn": varovani(p.adr)}
    return {"value": round(n * p.krok, _des(p.krok)), "min": p.roz[0], "max": p.roz[1], "step": p.krok,
            "unit": p.jed, "warn": varovani(p.adr)}


def zapisovatelna(p: Polozka) -> bool:
    return (p.typ in ("U16", "S16", "U32", "S32") and p.adr >= 40000 and p.adr not in NEZAPISOVAT
            and (p.volby is not None or p.roz is not None))


def zakoduj(p: Polozka, hodnota: float) -> list[int] | None:
    """Hodnota z panelu na registry; None, když není povolená."""
    if not zapisovatelna(p) or isinstance(hodnota, bool) or not isinstance(hodnota, (int, float)):
        return None
    if not math.isfinite(hodnota):
        return None
    if p.volby is not None:
        if hodnota not in p.volby:
            return None
        n = int(hodnota)
    else:
        n = round(hodnota / p.krok)
        if abs(n * p.krok - hodnota) > 1e-6 or not p.roz[0] <= hodnota <= p.roz[1]:
            return None
    bitu = 16 * p.pocet
    od, do = (-(1 << bitu - 1), (1 << bitu - 1) - 1) if p.typ.startswith("S") else (0, (1 << bitu) - 1)
    if not od <= n <= do:
        return None
    n &= (1 << bitu) - 1
    return [n >> 16 * i & 0xFFFF for i in reversed(range(p.pocet))]


def _cast(c: Podskupina, regs: Mapping[int, int], j: int, popisy: Mapping[int, str]) -> dict | None:
    if c.nahrazuje is not None and c.nahrazuje in regs:
        return None
    polozky, nuly = [], True
    for p in c.polozky:
        s = surove(p, regs)
        if s is None:
            continue
        nuly = nuly and not any(s)
        t = text(p, s, j)
        polozky.append({
            "id": p.klic, "adr": p.adr, "name": p.nazev[j], "raw": s,
            "text": f"{popisy[p.adr]} ({t})" if p.adr in popisy else t,
            "range": rozsah(p, j), "note": p.pozn[j] if p.pozn else None,
            "manual": p.adr not in MIMO_MANUAL,
            # hodiny a schopnosti měniče nejsou nastavení, mezi rozdíly se nepočítají
            "live": p.typ == "HODINY" or p.adr < 40000,
            "edit": uprava(p, s, j), "unsupported": neumi(p.adr, regs),
        })
    if not polozky:
        return None
    return {"name": c.nazev[j], "unused": c.nulova_nepouzita and nuly, "items": polozky}


def zmena(adr: int, stare: list[int], nove: list[int], j: int) -> list[dict]:
    """Změna pro historii: po položkách jméno a hodnota před a po, jen co se opravdu změnilo."""
    radky = []
    for p in _PODLE_ADR:
        i = p.adr - adr
        if 0 <= i < len(stare) and stare[i:i + p.pocet] != nove[i:i + p.pocet]:
            radky.append({"adr": p.adr, "name": p.nazev[j], "old": text(p, stare[i:i + p.pocet], j),
                          "new": text(p, nove[i:i + p.pocet], j)})
    return radky


def prehled(regs: Mapping[int, int], cesky: bool, popisy: Mapping[int, str] | None = None) -> list[dict]:
    """Skupiny nastavení, které měnič má, s hotovými texty. `popisy` = slovní význam čísel navíc."""
    j = 0 if cesky else 1
    vysledek = []
    for s in SKUPINY:
        casti = [x for c in s.casti if (x := _cast(c, regs, j, popisy or {}))]
        if casti:
            vysledek.append({"key": s.klic, "icon": s.ikona, "name": s.nazev[j], "parts": casti})
    return vysledek


__all__ = ["VELIKOST", "prehled", "rozvrh", "text", "surove", "cislo", "rozsah"]
