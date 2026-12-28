"""Převod registrů na čitelné hodnoty podle katalogu. Bez závislosti na HA."""

from __future__ import annotations

from collections.abc import Mapping

try:
    from .katalog import MIMO_MANUAL, SKUPINY, VELIKOST, Polozka, Podskupina
except ImportError:   # samostatné spuštění mimo HA
    from katalog import MIMO_MANUAL, SKUPINY, VELIKOST, Polozka, Podskupina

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


def _cast(c: Podskupina, regs: Mapping[int, int], j: int) -> dict | None:
    if c.nahrazuje is not None and c.nahrazuje in regs:
        return None
    polozky, nuly = [], True
    for p in c.polozky:
        s = surove(p, regs)
        if s is None:
            continue
        nuly = nuly and not any(s)
        polozky.append({
            "adr": p.adr, "name": p.nazev[j], "text": text(p, s, j), "raw": s,
            "range": rozsah(p, j), "note": p.pozn[j] if p.pozn else None,
            "manual": p.adr not in MIMO_MANUAL, "live": p.typ == "HODINY",
        })
    if not polozky:
        return None
    return {"name": c.nazev[j], "unused": c.nulova_nepouzita and nuly, "items": polozky}


def prehled(regs: Mapping[int, int], cesky: bool) -> list[dict]:
    """Skupiny nastavení, které měnič má, s hotovými texty."""
    j = 0 if cesky else 1
    vysledek = []
    for s in SKUPINY:
        casti = [x for c in s.casti if (x := _cast(c, regs, j))]
        if casti:
            vysledek.append({"key": s.klic, "icon": s.ikona, "name": s.nazev[j], "parts": casti})
    return vysledek


__all__ = ["VELIKOST", "prehled", "rozvrh", "text", "surove", "cislo", "rozsah"]
