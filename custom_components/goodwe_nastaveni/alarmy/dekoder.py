"""Dekódování stránek historie alarmů (bez závislosti na HA)."""

from __future__ import annotations

from calendar import timegm
from dataclasses import dataclass
from datetime import datetime

from .const import KAT_BATERIE, KAT_INFO, KAT_PORUCHA, KAT_SIT
from .kody_etu import BMS_ALARM, BMS_VAROVANI, CHYBY, CHYBY_SIT, REZIMY, TYPY
from .priciny import PRICINY


NEZNAMY = ("Neznámý alarm", "Unknown alarm")


@dataclass(frozen=True)
class Format:
    """Kde a v jakém tvaru má daná řada měničů historii."""

    klic: str
    registr: int
    pocet: int
    zacatek: int      # bajt, na kterém začíná první záznam
    index: int        # bajt s číslem stránky
    index_posun: int  # co k němu přičíst, aby vyšla nejnovější stránka


# ET 15–30 kW a novější platforma; ověřeno odposlechem SolarGo
G3 = Format("g3", 55252, 65, 0, 128, -1)
# ET 5–10 kW (platforma 205); podle kódu SolarGo
ETU = Format("etu", 55000, 67, 4, 132, 0)
# ETC/BTC 50–100 kW; podle kódu SolarGo, na měniči nevyzkoušeno. Čte se jinak, viz radky_etc.
ETC = Format("etc", 55103, 120, 0, 0, 0)
FORMATY = {f.klic: f for f in (G3, ETU, ETC)}

# SolarGo čas jen opisuje, tvar tedy není jistý; bere se jen jednoznačný s rokem na začátku
ETC_CASY = ("%Y-%m-%d %H:%M:%S", "%Y/%m/%d %H:%M:%S", "%Y.%m.%d %H:%M:%S")


def stranka(fmt: Format, data: bytes) -> tuple[int, list[bytes]]:
    """Vrátí (nejnovější stránka, platné záznamy od nejnovějšího)."""
    if len(data) != fmt.pocet * 2:
        raise ValueError(f"Čekal jsem {fmt.pocet * 2} bajtů, přišlo {len(data)}")
    index = int.from_bytes(data[fmt.index : fmt.index + 2], "big") + fmt.index_posun
    zaznamy = []
    for i in reversed(range(8)):
        z = data[fmt.zacatek + i * 16 : fmt.zacatek + (i + 1) * 16]
        if z[:4] in (b"\xff" * 4, b"\0" * 4) or z[4:8] == b"\xff" * 4:
            continue
        if fmt is G3 and sum(z[:14]) & 0xFFFF != int.from_bytes(z[14:16], "big"):
            raise ValueError("Nesedí kontrolní součet záznamu")
        zaznamy.append(z)
    return index, zaznamy


def _etc_cas(datum: str, cas: str) -> int:
    for tvar in ETC_CASY:
        try:
            return timegm(datetime.strptime(f"{datum} {cas}", tvar).timetuple())
        except ValueError:
            continue
    raise ValueError(f"Neznámý tvar času v historii ETC: {datum} {cas}")


def radky_etc(data: bytes) -> list[bytes]:
    """Vrátí úplné řádky „číslo datum čas modul text“ v pořadí, jak je měnič poslal.

    Řádek useknutý koncem bloku nekončí na CR a přečte se až příště.
    """
    if len(data) != ETC.pocet * 2:
        raise ValueError(f"Čekal jsem {ETC.pocet * 2} bajtů, přišlo {len(data)}")
    radky = []
    for radek in data.split(b"\n"):
        casti = radek.split()
        if not radek.endswith(b"\r") or len(casti) < 5:
            continue
        if len(casti[0]) != 5 or not casti[0].isdigit():
            continue
        _etc_cas(casti[1].decode("ascii", "replace"), casti[2].decode("ascii", "replace"))
        radky.append(b" ".join(casti))
    return radky


def cislo_etc(z: bytes) -> int:
    return int(z[:5])


def rozdel_kruh(zaznamy: list[bytes]) -> tuple[list[bytes], list[bytes]]:
    """Rozdělí stránku (od nejnovějšího) na aktuální a zbytek z minulého kola paměti.

    Ve stránce jdou záznamy podle času; kde čas výrazně klesne, začíná staré kolo.
    """
    cas = lambda z: int.from_bytes(z[:4], "big")  # noqa: E731
    poradi = zaznamy[::-1]
    for i in range(1, len(poradi)):
        if cas(poradi[i]) < cas(poradi[i - 1]) - 3600:
            return poradi[:i][::-1], poradi[i:][::-1]
    return zaznamy, []


def _bity(maska: int) -> list[int]:
    return [b for b in range(32) if maska >> b & 1]


def dekoduj(fmt: Format, z: bytes, kody_g3: dict[str, list[str]], cesky: bool) -> dict:
    """Převede 16 bajtů záznamu na slovník. Čas je unixový v místním čase měniče."""
    if fmt is G3:
        return _dekoduj_g3(z, kody_g3, 0 if cesky else 1)
    if fmt is ETC:
        return _dekoduj_etc(z)
    return _dekoduj_etu(z, 0 if cesky else 1)


def _dekoduj_etc(z: bytes) -> dict:
    """Název posílá měnič sám; význam modulů není známý, proto vše jako porucha."""
    cislo, datum, cas, modul, text = z.decode("utf-8", "replace").split(" ", 4)
    return {
        "time": _etc_cas(datum, cas),
        "name": text,
        "cause": "",
        "code": modul,
        "category": KAT_PORUCHA,
        "mode": "",
        "sequence": int(cislo),
    }


def _dekoduj_g3(z: bytes, kody: dict[str, list[str]], j: int) -> dict:
    slovo = lambda i: int.from_bytes(z[i : i + 2], "big")  # noqa: E731
    skupina, sub = slovo(10) - 32000, slovo(6)
    nazvy, priciny, klice = [], [], []
    for bit in _bity(slovo(4)):
        zaklad = f"{skupina}-{bit}"
        klic = f"{zaklad}-{sub:04X}" if sub else zaklad
        text = kody.get(klic) or kody.get(zaklad)
        klice.append(klic)
        nazvy.append(text[j] if text else f"{NEZNAMY[j]} {klic}")
        if zaklad in PRICINY:
            priciny.append(PRICINY[zaklad][j])
    if skupina in (0, 1):
        kat = KAT_SIT
    elif skupina in (9, 10, 11, 14):
        kat = KAT_BATERIE
    elif skupina == 13 and slovo(4) == 1 << 6:   # málo slunce
        kat = KAT_INFO
    else:
        kat = KAT_PORUCHA
    return {
        "time": int.from_bytes(z[:4], "big"),
        "name": ", ".join(nazvy) or f"{NEZNAMY[j]} {z.hex()}",
        "cause": " ".join(priciny),
        "code": ", ".join(f"E-G3-{k}" for k in klice),
        "category": kat,
        "mode": REZIMY[slovo(8)][j] if slovo(8) in REZIMY else str(slovo(8)),
        "sequence": slovo(12),
    }


def _dekoduj_etu(z: bytes, j: int) -> dict:
    maska = int.from_bytes(z[4:8], "big")
    typ, rezim, teplota = z[8], z[9], int.from_bytes(z[11:12], "big", signed=True)
    bity = _bity(maska)
    if typ == 1:
        tabulka = CHYBY
        kat = KAT_SIT if bity and set(bity) <= CHYBY_SIT else KAT_PORUCHA
    elif typ in (3, 4):
        tabulka = BMS_ALARM if typ == 3 else BMS_VAROVANI
        kat = KAT_BATERIE
    else:
        tabulka, kat = {}, KAT_PORUCHA
    druh = TYPY[typ][j] if typ in TYPY else f"type {typ}"
    nazvy = [
        tabulka[b][j] if b in tabulka else f"{NEZNAMY[j]} ({druh}, bit {b})" for b in bity
    ]
    return {
        "time": int.from_bytes(z[:4], "big"),
        "name": ", ".join(nazvy) or f"{NEZNAMY[j]} ({druh})",
        "cause": "",
        "code": f"{druh} 0x{maska:08X}",
        "category": kat,
        "mode": REZIMY[rezim][j] if rezim in REZIMY else str(rezim),
        "sequence": int.from_bytes(z[12:14], "big"),
        "temperature": teplota,
    }
