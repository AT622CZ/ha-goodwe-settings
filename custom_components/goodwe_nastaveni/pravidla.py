"""Co se do měniče nesmí nebo nemá zapisovat a před čím varovat. Bez závislosti na HA."""

from __future__ import annotations

from collections.abc import Mapping

try:
    from .katalog import SKUPINY
except ImportError:   # samostatné spuštění mimo HA
    from katalog import SKUPINY

# Položky katalogu, které se po jedné neměnit nedají nebo nesmí.
NEZAPISOVAT: frozenset[int] = frozenset({
    45132, 47017, 47040,   # změna by mohla přerušit spojení s měničem
    46900,                 # povolení baterie aktivačním kódem
    50091,                 # zjistil si měnič sám
})
# Pojistka na nejnižší úrovni: sem se nezapíše ani omylem. 45320 maže alarmy.
ZAKAZANE: frozenset[int] = frozenset({45320})

# Ze šablony se nepřenášejí: předpis přepíše všechny ochrany, režim je víc zápisů, ostrov odpojí síť
# a počet modulů i převod traf patří k zařízení připojenému na místě.
NEPRENASET: frozenset[int] = frozenset({45244, 47000, 47038, 45351, 45376, 47456, 47479})

_SKUPINA_VAROVANI = {"sit": "grid", "pripojeni": "grid", "krivky": "grid", "frt": "grid", "baterie": "battery"}
_VAROVANI: dict[int, str] = {
    p.adr: v for s in SKUPINY if (v := _SKUPINA_VAROVANI.get(s.klic)) for c in s.casti for p in c.polozky
} | {
    45244: "country", 47000: "mode", 47038: "island",
    45252: "backup", 45253: "backup", 45255: "backup", 45257: "backup", 45288: "backup", 45300: "backup",
    47511: "ems", 47512: "ems", 42000: "ems", 42001: "ems", 47505: "ems",
    47595: "load", 47596: "load", 47604: "load", 47746: "load",
}

# nastavení: (registr příznaků, bit), kterým měnič hlásí, že ho umí
_PODPORA: dict[int, tuple[int, int]] = {45251: (28550, 6), 47744: (28500, 12)}


def varovani(adr: int) -> str | None:
    return _VAROVANI.get(adr)


def nova_platforma(regs: Mapping[int, int]) -> bool:
    """Novější platforma má místo jednoho režimu samostatné přepínače (47605, 47612…)."""
    return 47612 in regs


def neumi(adr: int, regs: Mapping[int, int]) -> bool:
    """True, jen když měnič sám hlásí, že tuhle funkci nemá."""
    if adr == 45270:
        return regs.get(28009, 0) != 0
    if adr not in _PODPORA:
        return False
    reg, bit = _PODPORA[adr]
    return reg in regs and not regs[reg] >> bit & 1
