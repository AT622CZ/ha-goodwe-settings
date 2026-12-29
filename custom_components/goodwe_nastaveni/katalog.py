"""Seznam nastavení měniče: kde leží, jak se čte a do jaké skupiny patří.

Jen popis dat, nic se tu nečte ani nezapisuje. Adresy a měřítka vycházejí
z Modbus manuálů GoodWe; co v nich není, vyjmenovává MIMO_MANUAL. Popisky jsou vlastní.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from goodwe import EMSMode
from goodwe.const import SAFETY_COUNTRIES

T = tuple[str, str]   # (česky, anglicky)

VELIKOST = {"U16": 1, "S16": 1, "U32": 2, "S32": 2, "HEX": 1, "BCD": 1, "BITY": 1, "PF": 1, "TAU": 1, "BIT": 1, "ROZVRH1": 4, "ROZVRH2": 6,
            "ZAKAZ": 3, "HODINY": 3}


@dataclass(frozen=True, slots=True)
class Polozka:
    adr: int
    nazev: T
    typ: str = "U16"
    krok: float = 1              # čím se násobí číslo z registru
    jed: str = ""
    volby: dict[int, T] | None = None
    roz: tuple[float, float] | None = None   # povolený rozsah v jednotkách `jed`
    pozn: T | None = None
    bit: int | None = None       # jen u typu BIT: který bit registru

    @property
    def pocet(self) -> int:
        return VELIKOST[self.typ]

    @property
    def klic(self) -> str:
        return str(self.adr) if self.bit is None else f"{self.adr}.{self.bit}"


@dataclass(frozen=True, slots=True)
class Podskupina:
    nazev: T
    polozky: list[Polozka]
    # Samé nuly znamenají, že měnič tuhle část nepoužívá (je jen pro jiné země nebo řady).
    nulova_nepouzita: bool = False
    # Starší podoba téhož; ukáže se, jen když měnič novější (od téhle adresy) nemá.
    nahrazuje: int | None = None
    pozn: T | None = None


@dataclass(frozen=True, slots=True)
class Skupina:
    klic: str
    ikona: str
    nazev: T
    casti: list[Podskupina] = field(default_factory=list)


P, C, S = Polozka, Podskupina, Skupina
VYP: dict[int, T] = {0: ("vypnuto", "off"), 1: ("zapnuto", "on")}
ANO: dict[int, T] = {0: ("ne", "no"), 1: ("ano", "yes")}


def zap(adr: int, cs: str, en: str, pozn: T | None = None) -> Polozka:
    return P(adr, (cs, en), volby=VYP, pozn=pozn)


def volt(adr: int, cs: str, en: str, od=60, do=300, pozn: T | None = None) -> Polozka:
    return P(adr, (cs, en), krok=0.1, jed="V", roz=(od, do), pozn=pozn)


def hz(adr: int, cs: str, en: str) -> Polozka:
    return P(adr, (cs, en), krok=0.01, jed="Hz", roz=(30, 80))


def per(adr: int, cs: str, en: str) -> Polozka:
    """Čas v periodách sítě; po 20 ms při 50 Hz."""
    return P(adr, (cs, en), krok=20, jed="ms", roz=(20, 1310700))


def sek(adr: int, cs: str, en: str, od=0, do=1200, krok=1.0) -> Polozka:
    return P(adr, (cs, en), krok=krok, jed="s", roz=(od, do))


def prom(adr: int, cs: str, en: str, od=-100, do=100, typ="S16") -> Polozka:
    """Promile výkonu, zobrazené v procentech."""
    return P(adr, (cs, en), typ, 0.1, "%", roz=(od, do))


def vn(adr: int, cs: str, en: str, od=0, do=140) -> Polozka:
    return P(adr, (cs, en), krok=0.1, jed="% Un", roz=(od, do))


def cosf(adr: int, cs: str, en: str, krok=0.01) -> Polozka:
    return P(adr, (cs, en), "S16", krok, "", roz=(-1, 1))


def w(adr: int, cs: str, en: str, typ="U16", roz=None, pozn=None) -> Polozka:
    return P(adr, (cs, en), typ, 1, "W", roz=roz, pozn=pozn)


def soc(adr: int, cs: str, en: str, krok=1.0, pozn=None) -> Polozka:
    return P(adr, (cs, en), krok=krok, jed="%", roz=(0, 100), pozn=pozn)


def tau(adr: int) -> Polozka:
    return P(adr, ("Časová konstanta", "Time constant"), "TAU", jed="s", roz=(0, 60))


def ms(adr: int, cs: str, en: str) -> Polozka:
    return P(adr, (cs, en), "U32", 1, "ms", roz=(10, 7200000))


def umi(adr: int, bit: int, cs: str, en: str) -> Polozka:
    """Jeden bit příznaků, kterými měnič hlásí, co umí."""
    return P(adr, (cs, en), "BIT", volby=ANO, bit=bit)


EMS_CS = {
    1: "automaticky", 2: "nabíjet z FV", 3: "vybíjet a FV", 4: "odebírat ze sítě", 5: "dodávat do sítě",
    6: "šetřit baterii", 7: "ostrovní režim", 8: "baterie v pohotovosti", 9: "nákup",
    10: "prodej", 11: "nabíjet baterii", 12: "vybíjet baterii", 255: "zastaveno",
}
EMS: dict[int, T] = {
    m.value: (EMS_CS.get(m.value, m.name), m.name.replace("_", " ").lower()) for m in EMSMode
} | {255: (EMS_CS[255], "stopped")}
PROBUZENI: dict[int, T] = {0: VYP[0], 15: VYP[1]}
ZEME: dict[int, T] = {k: (v, v) for k, v in SAFETY_COUNTRIES.items()}
ODEZVA: dict[int, T] = {
    0: VYP[0], 1: ("omezená rychlost změny", "gradient control"), 2: ("zpožděná odezva (PT1)", "PT1 behaviour"),
}
# Ze kterého výkonu se počítají procenta strmosti a rychlosti návratu.
ZAKLAD: dict[int, T] = {
    0: ("jmenovitý (Pn)", "rated (Pn)"), 1: ("Ps",) * 2, 2: ("Po",) * 2, 3: ("Pm",) * 2, 4: ("Pd",) * 2,
}
ZPUSOB_PF: dict[int, T] = {
    0: ("podle strmosti", "by slope"), 1: ("podle koncové frekvence", "by end frequency"),
    2: ("podle koncové a přechodové frekvence", "by end and transition frequency"),
}
TVAR_KRIVKY: dict[int, T] = {0: ("podle bodů", "by points"), 1: ("podle strmosti", "by slope")}
ELEKTROMERY: dict[int, T] = {
    0: ("jen 1, vestavěný", "meter 1 built-in only"), 1: ("jen 1, externí", "meter 1 external only"),
    2: ("1 vestavěný, 2 externí", "meter 1 built-in, meter 2 external"),
    3: ("1 externí, 2 externí", "meter 1 external, meter 2 external"),
}
PROBUZENI_POZN: T = (
    "probudí baterii vypnutou kvůli podpětí; jen pro lithiové baterie bez jističe, na svorkách je pak asi 60 V",
    "wakes a battery shut down by undervoltage; only for lithium batteries without a breaker, "
    "puts about 60 V on the battery port")
PO_VYPADKU: dict[int, T] = {
    2: ("jede dál podle posledního příkazu", "keep the last command"),
    3: ("zastaví", "stop"),
    10: ("vrátí se do vlastní spotřeby", "return to self-use"),
}
REZIM: dict[int, T] = {
    0: ("obecný (vlastní spotřeba)", "general (self-use)"), 1: ("ostrovní", "off-grid"),
    2: ("záložní", "backup"), 3: ("ekonomický", "eco"),
    4: ("omezení špiček", "peak shaving"), 5: ("vlastní spotřeba", "self-use"),
}

POZN_SPICKY = ("Novější měniče udrží nastavené jen jedno z těchto dvou míst, druhé samy vyprázdní.",
               "Newer inverters keep only one of these two slots set and clear the other one themselves.")
# jen u novější platformy, na starší se režim mění přímo tady
POZN_REZIM = ("tento měnič má místo toho samostatné přepínače níže: záložní režim, chytré nabíjení, ekonomický režim; "
              "když jsou vypnuté, jede na vlastní spotřebu",
              "this inverter has separate switches below instead: backup mode, smart charging, eco mode; "
              "with all of them off it runs in self-use")
# starší platforma: aplikace výrobce tam tyhle přepínače nepoužívá, režim je jen v 47000
POZN_STARSI: dict[int, T] = {
    47038: ("tento měnič ho nepoužívá, zapíná se volbou „ostrovní“ v pracovním režimu",
            "not used by this inverter, choose \"off-grid\" in the work mode instead"),
    47605: ("tento měnič ho nepoužívá, zapíná se volbou „záložní“ v pracovním režimu",
            "not used by this inverter, choose \"backup\" in the work mode instead"),
}
KAPACITA_POZN: T = ("není změřená; výběr baterie sem zapíše hodnotu ze seznamu, u obecného typu zadejte skutečnou",
                    "not measured; selecting a battery writes the listed value here, for a generic type enter the real one")
TRAFO_POZN: T = ("jen pro elektroměr GM330 s externími trafy, třeba 3000 A : 5 A = 600; u GM3000 nechte beze změny, přestal by měřit správně",
                 "only for the GM330 meter with external CTs, e.g. 3000 A : 5 A = 600; leave it unchanged with GM3000, it would stop metering correctly")
MODULY_POZN: T = ("při výběru baterie ho měnič dostane od baterie; ručně jen u obecného typu",
                  "reported by the battery when it is selected; enter it only for a generic type")
MEZ_POZN: T = ("patří k typu baterie, samostatnou změnu některé měniče nepřijmou",
               "belongs to the battery type, some inverters do not take a separate change")

SKUPINY: list[Skupina] = [
    S("provoz", "mdi:cog-play", ("Provozní režim", "Operating mode"), [
        C(("Režim", "Mode"), [
            P(47000, ("Pracovní režim", "Work mode"), volby=REZIM, pozn=POZN_REZIM),
            zap(47038, "Nucený ostrovní režim", "Forced off-grid mode",
                ("měnič se odpojí od sítě a jede jen z panelů a baterie",
                 "the inverter disconnects from the grid and runs only from PV and battery")),
            zap(47605, "Záložní režim", "Backup mode"),
            prom(47606, "Nejvyšší nabíjení ze sítě", "Maximum charging from grid", 0, 100, "U16"),
            zap(47870, "Záložní režim: dobíjet i ze sítě", "Backup mode: charge from grid too",
                ("když výkon z panelů na nabití nestačí", "when PV power is not enough to charge")),
            zap(47609, "Chytré nabíjení", "Smart charging"),
            zap(47612, "Ekonomický režim", "Eco mode"),
            zap(47613, "Přednostní prodej z FV", "Sell PV first"),
        ]),
        C(("Vzdálené řízení (EMS)", "Remote control (EMS)"), [
            P(47511, ("Režim EMS", "EMS mode"), volby=EMS),
            w(47512, "Výkon EMS", "EMS power", roz=(0, 30000)),
            P(42000, ("Režim EMS (nový registr)", "EMS mode (new register)"), volby=EMS),
            w(42001, "Výkon EMS (nový registr)", "EMS power (new register)", "U32", (0, 100000)),
            P(47505, ("Po ztrátě spojení s EMS", "When EMS connection is lost"), volby=PO_VYPADKU),
        ]),
        C(("Omezení špiček odběru", "Peak shaving"), [
            w(47542, "Odběr, od kterého pomáhá baterie", "Import threshold", "U32", (0, 100000)),
            soc(47544, "Rezerva baterie pro špičky", "Battery reserve for peaks"),
        ]),
        C(("Rozvrhy", "Schedules"), [
            P(47547 + 6 * i, (f"Rozvrh {i + 1}", f"Schedule {i + 1}"), "ROZVRH2") for i in range(7)
        ] + [
            P(47840 + 6 * i, (f"Rozvrh {i + 8}", f"Schedule {i + 8}"), "ROZVRH2") for i in range(5)
        ] + [
            P(47589, ("Omezení špiček nebo chytré nabíjení 1", "Peak shaving or smart charging 1"), "ROZVRH2", pozn=POZN_SPICKY),
            P(47834, ("Omezení špiček nebo chytré nabíjení 2", "Peak shaving or smart charging 2"), "ROZVRH2", pozn=POZN_SPICKY),
        ]),
        C(("Rozvrhy (starší tvar)", "Schedules (older format)"), [
            P(47515 + 4 * i, (f"Rozvrh {i + 1}", f"Schedule {i + 1}"), "ROZVRH1") for i in range(4)
        ], nahrazuje=47547),
    ]),
    S("dodavka", "mdi:transmission-tower-export", ("Dodávka do sítě", "Grid export"), [
        C(("Limit dodávky", "Export limit"), [
            zap(47509, "Omezení dodávky", "Export limit"),
            w(47510, "Limit dodávky", "Export limit value", "S16", (-30000, 30000)),
            zap(42003, "Omezení dodávky (nový registr)", "Export limit (new register)"),
            w(42004, "Limit dodávky (nový registr)", "Export limit value (new register)", "S32", (-50000, 50000)),
            zap(47599, "Tvrdý limit (odpojí měnič)", "Hard limit (trips the inverter)"),
        ]),
        C(("Limit po fázích", "Per-phase limit"), [
            zap(47534, "Omezení po fázích", "Per-phase limit"),
            w(47535, "Limit L1", "Limit L1", "S16", (-30000, 30000)),
            w(47536, "Limit L2", "Limit L2", "S16", (-30000, 30000)),
            w(47537, "Limit L3", "Limit L3", "S16", (-30000, 30000)),
        ]),
        C(("Limit podle času", "Time-based limit"), [
            P(49250, ("Řízení limitu", "Limit control mode"), volby={
                0: ("pevný limit", "fixed limit"), 1: ("podle času", "by time")}),
        ]),
        C(("Činný a jalový výkon", "Active and reactive power"), [
            prom(45484, "Nejvyšší činný výkon", "Maximum active power", 0, 110, "U16"),
            prom(45492, "Činný výkon L1", "Active power L1", 0, 100, "U16"),
            prom(45493, "Činný výkon L2", "Active power L2", 0, 100, "U16"),
            prom(45494, "Činný výkon L3", "Active power L3", 0, 100, "U16"),
            P(45482, ("Pevný účiník", "Fixed power factor"), "PF"),
            prom(45483, "Pevný jalový výkon", "Fixed reactive power", -60, 60),
            zap(45264, "Nesymetrický výkon fází", "Unbalanced phase output"),
            P(45263, ("Trvalé snížení výkonu (Německo)", "Permanent derating (Germany)"), jed="%", roz=(0, 100)),
        ]),
        C(("Pevný účiník a výkon (nový tvar)", "Fixed factor and power (new format)"), [
            zap(45539, "Pevný účiník", "Fixed power factor"),
            P(45540, ("Hodnota účiníku", "Power factor value"), "PF"),
            P(45541, ("Druh účiníku (surově)", "Power factor type (raw)")),
            zap(45542, "Pevný jalový výkon", "Fixed reactive power"),
            zap(45543, "Pevný činný výkon", "Fixed active power"),
        ], nulova_nepouzita=True),
        C(("Vyrovnání napětí fází", "Unbalance phase voltage"), [
            # Při nesymetrii sítě přelévá výkon na méně zatížené fáze.
            zap(45304, "Vyrovnání napětí fází", "Unbalance phase voltage"),
            volt(45305, "Prahové napětí", "Voltage threshold", 230, 300),
        ]),
    ]),
    S("baterie", "mdi:battery-charging", ("Baterie", "Battery"), [
        C(("Baterie 1", "Battery 1"), [
            P(47514, ("Protokol baterie", "Battery protocol"), "HEX"),
            P(47504, ("Číslo typu baterie", "Battery type index")),
            P(45350, ("Kapacita", "Capacity"), jed="Ah", roz=(25, 2000), pozn=KAPACITA_POZN),
            P(45351, ("Počet modulů", "Number of modules"), roz=(1, 30), pozn=MODULY_POZN),
            volt(45352, "Nejvyšší nabíjecí napětí", "Maximum charge voltage", 150, 600, MEZ_POZN),
            P(45353, ("Nejvyšší nabíjecí proud", "Maximum charge current"), krok=0.1, jed="A", roz=(0, 100)),
            volt(45354, "Nejnižší napětí", "Minimum voltage", 150, 600, MEZ_POZN),
            P(45355, ("Nejvyšší vybíjecí proud", "Maximum discharge current"), krok=0.1, jed="A", roz=(0, 100)),
            soc(45356, "Nejnižší nabití se sítí", "Minimum SOC on grid",
                pozn=("hloubka vybití = 100 − tato hodnota", "depth of discharge = 100 − this value")),
            volt(45357, "Nejnižší napětí v ostrovu", "Minimum voltage off grid", 150, 600),
            soc(45358, "Nejnižší nabití v ostrovu", "Minimum SOC off grid"),
            P(47615, ("Omezení proudu baterie", "Battery current factor"), jed="%", roz=(0, 100)),
            P(45359, ("Probouzení baterie", "Battery wake-up"), volby=PROBUZENI, pozn=PROBUZENI_POZN),
        ]),
        C(("Baterie 2", "Battery 2"), [
            zap(45374, "Druhá baterie", "Second battery"),
            P(47618, ("Protokol baterie", "Battery protocol"), "HEX"),
            P(47617, ("Číslo typu baterie", "Battery type index")),
            P(45375, ("Kapacita", "Capacity"), jed="Ah", roz=(25, 2000), pozn=KAPACITA_POZN),
            P(45376, ("Počet modulů", "Number of modules"), roz=(1, 30), pozn=MODULY_POZN),
            volt(45377, "Nejvyšší nabíjecí napětí", "Maximum charge voltage", 150, 600, MEZ_POZN),
            P(45378, ("Nejvyšší nabíjecí proud", "Maximum charge current"), krok=0.1, jed="A", roz=(0, 100)),
            volt(45379, "Nejnižší napětí", "Minimum voltage", 150, 600, MEZ_POZN),
            P(45380, ("Nejvyšší vybíjecí proud", "Maximum discharge current"), krok=0.1, jed="A", roz=(0, 100)),
            soc(45381, "Nejnižší nabití se sítí", "Minimum SOC on grid"),
            volt(45382, "Nejnižší napětí v ostrovu", "Minimum voltage off grid", 150, 600),
            soc(45383, "Nejnižší nabití v ostrovu", "Minimum SOC off grid"),
            P(45384, ("Probouzení baterie", "Battery wake-up"), volby=PROBUZENI, pozn=PROBUZENI_POZN),
        ]),
        C(("Společné", "Common"), [
            P(47500, ("Ochrana nabití (SOC)", "SOC protection"), volby={0: VYP[1], 1: VYP[0]}),
            zap(47602, "Držet hloubku vybití", "Hold depth of discharge"),
            soc(47760, "Nejvyšší nabití", "Maximum SOC"),
            soc(45287, "Obnova nabití po ostrovu", "Off-grid SOC recovery",
                pozn=("na tuto hodnotu se baterie dobije po ostrovním provozu",
                      "the battery is restored to this value after off-grid operation")),
            soc(47531, "Nouzové nabíjení: začít při", "Forced charging: start at", 0.1),
            soc(47532, "Nouzové nabíjení: skončit při", "Forced charging: stop at", 0.1),
            zap(45389, "Oddělené baterie", "Separate batteries"),
            zap(47743, "Paralelní zapojení jedné baterie", "Single battery in parallel"),
            P(47744, ("Zapojení baterií na sběrnici (surově)", "Battery busbar mode (raw)")),
            zap(47600, "Úsporný režim baterie", "Battery power save"),
            zap(46900, "Baterie povolená aktivačním kódem", "Battery enabled by activation code"),
        ]),
        C(("Vyhřívání baterie", "Battery heating"), [
            zap(47832, "Vyhřívání", "Heating"),
            P(47833, ("Režim vyhřívání", "Heating mode"), volby={
                0: ("nízký výkon", "low power"), 1: ("střední výkon", "medium power"),
                2: ("vysoký výkon", "high power")}),
        ]),
        C(("Rychlé nabití", "Fast charging"), [
            zap(47545, "Rychlé nabíjení", "Fast charging"),
            soc(47546, "Skončit při", "Stop at"),
            P(47603, ("Výkon rychlého nabíjení", "Fast charging power"), jed="%", roz=(0, 100)),
        ]),
    ]),
    S("fv", "mdi:solar-panel", ("Panely", "PV"), [
        C(("Panely", "PV"), [
            volt(45250, "Startovací napětí", "Start voltage", 180, 850),
            zap(45251, "Hledání výkonu při zastínění", "Shadow scan"),
            P(45291, ("Zapojení vstupů", "Input connection"), volby={
                0: ("každý vstup zvlášť", "independent inputs"), 1: ("vstupy po dvojicích", "inputs in pairs"),
                2: ("všechny vstupy společně", "all inputs together")}),
            zap(47039, "Rozšíření o další FV", "PV extension"),
        ]),
        C(("Ochrany", "Protection"), [
            P(45245, ("Mez izolačního odporu", "Insulation resistance limit"), jed="kΩ", roz=(0, 1000)),
            P(45275, ("Zkouška izolace po návratu sítě", "Insulation test when grid returns"),
              volby={0: ("provádí se", "performed"), 1: ("vynechá se", "skipped")}),
            P(45292, ("Hlídání svodového proudu", "Leakage current check"),
              volby={0: ("zapnuto", "on"), 1: ("vypnuto", "off")}),
            zap(45293, "Hlídání přepěťové ochrany", "Surge protector monitoring"),
            zap(45270, "Detekce oblouku (AFCI)", "Arc fault detection (AFCI)"),
            P(45279, ("Koeficient hlídání stejnosměrné složky", "DC component check factor"), roz=(1, 20)),
        ]),
    ]),
    S("zaloha", "mdi:home-battery", ("Záloha a ostrov", "Backup and off-grid"), [
        C(("Zálohovaný výstup", "Backup output"), [
            zap(45252, "Zálohovaný výstup", "Backup output"),
            zap(45253, "Automatický start v ostrovu", "Automatic off-grid start"),
            P(45254, ("Citlivost na poruchy sítě", "Grid disturbance sensitivity"), volby={
                0: ("vysoká", "high"), 1: ("nízká", "low"), 2: ("vypnuto", "off")}),
            zap(45255, "Rychlé odpojení", "Rapid shutdown"),
            P(45256, ("Prodleva startu zálohy", "Backup start delay"), krok=0.02, jed="s", roz=(0, 1310.7)),
            P(45257, ("Napětí zálohy", "Backup voltage"), volby={
                0: ("208 V",) * 2, 1: ("220 V",) * 2, 2: ("240 V",) * 2, 3: ("230 V",) * 2}),
            sek(45276, "Prodleva návratu na síť", "Delay before returning to grid", 10, 7200),
            P(45277, ("Mez podpětí v ostrovu", "Off-grid undervoltage limit"), jed="%", roz=(50, 90)),
            zap(45278, "V ostrovu nejdřív nabít baterii", "Off grid charge the battery first"),
            zap(45281, "Přednabití baterie", "Battery pre-charge"),
            P(45288, ("Relé ochranného vodiče", "PE relay"),
              volby={0: ("rozpojeno", "open"), 1: ("sepnuto", "closed")}),
            zap(45266, "Režim pro slabou síť", "Weak grid mode"),
        ]),
    ]),
    S("generator", "mdi:engine", ("Generátor a zátěž", "Generator and load"), [
        C(("Řízení zátěže", "Load control"), [
            P(47604, ("Použití kontaktu", "Contact usage"), volby={
                0: ("generátor", "generator"), 1: ("řízení zátěže", "load control")}),
            P(47595, ("Řízení zátěže", "Load control"), volby={
                0: ("vypnuto", "off"), 1: ("spínání ručně", "manual switching"),
                2: ("podle času", "by time"), 3: ("v ostrovu", "off-grid")}),
            P(47596, ("Stav spínače zátěže", "Load switch state"), volby=VYP),
            soc(47597, "Odpojit zátěž při nabití pod", "Disconnect load below SOC"),
            soc(47897, "Zapnout zátěž od nabití", "Connect load from SOC"),
            P(45309, ("Nejvyšší proud odběru ze sítě", "Maximum import current"), jed="A", roz=(0, 100),
              pozn=("podle hlavního jističe", "by the main circuit breaker")),
        ]),
        C(("Port generátoru", "Generator port"), [
            P(45300, ("Co je připojené", "Connected device"), volby={
                2: ("nic", "nothing"), 0: ("generátor (na síťovém výstupu)", "generator (on-grid port)"),
                3: ("střídač s panely (na zálohovaném výstupu)", "PV inverter (backup port)")}),
        ]),
        C(("Generátor", "Generator"), [
            P(47745, ("Způsob spouštění", "Start mode"), volby={
                0: ("automaticky", "automatic"), 1: ("spínačem", "by switch"),
                2: ("generátor není", "no generator"), 3: ("ručně", "manual")}),
            zap(47746, "Spínací kontakt generátoru", "Generator dry contact"),
            prom(47747, "Nejvyšší nabíjecí výkon", "Maximum charging power", 0, 100, "U16"),
            P(47749, ("Zakázaný čas 1", "Prohibited hours 1"), "ZAKAZ"),
            P(47752, ("Zakázaný čas 2", "Prohibited hours 2"), "ZAKAZ"),
            soc(47756, "Spustit při nabití", "Start at SOC"),
            soc(47757, "Zastavit při nabití", "Stop at SOC"),
            P(47758, ("Nejdelší běh", "Maximum run time"), krok=0.1, jed="h", roz=(0, 24)),
            P(47759, ("Jmenovitý výkon", "Rated power"), krok=0.01, jed="kW", roz=(0, 650)),
        ]),
        C(("Meze generátoru", "Generator limits"), [
            P(45593, ("Nejvyšší napětí", "Maximum voltage"), jed="V", roz=(80, 280)),
            P(45594, ("Nejnižší napětí", "Minimum voltage"), jed="V", roz=(80, 280)),
            P(45595, ("Nejvyšší frekvence", "Maximum frequency"), krok=0.01, jed="Hz", roz=(50, 65)),
            P(45596, ("Nejnižší frekvence", "Minimum frequency"), krok=0.01, jed="Hz", roz=(45, 60)),
            P(45597, ("Předehřev naprázdno", "Preheating without load"), jed="s", roz=(10, 300),
              pozn=("jak dlouho generátor běží, než se zatíží", "how long the generator runs before it is loaded")),
        ], nulova_nepouzita=True),
    ]),
    S("sit", "mdi:transmission-tower", ("Síť a ochrany", "Grid protection"), [
        C(("Země", "Country"), [
            P(45244, ("Bezpečnostní předpis", "Safety code"), volby=ZEME),
            P(45431, ("Ochrany sítě", "Grid protection"),
              pozn=("význam 0/1 se v podkladech výrobce liší", "vendor documents disagree on the meaning of 0/1")),
        ]),
        C(("Napětí", "Voltage"), [
            volt(45400, "Přepětí 1. stupeň", "Overvoltage stage 1"),
            per(45401, "Přepětí 1. stupeň, čas", "Overvoltage stage 1, time"),
            volt(45404, "Přepětí 2. stupeň", "Overvoltage stage 2"),
            per(45405, "Přepětí 2. stupeň, čas", "Overvoltage stage 2, time"),
            volt(45495, "Přepětí 3. stupeň", "Overvoltage stage 3"),
            per(45496, "Přepětí 3. stupeň, čas", "Overvoltage stage 3, time"),
            volt(45408, "Desetiminutový průměr napětí", "10-minute average voltage"),
            volt(45402, "Podpětí 1. stupeň", "Undervoltage stage 1"),
            per(45403, "Podpětí 1. stupeň, čas", "Undervoltage stage 1, time"),
            volt(45406, "Podpětí 2. stupeň", "Undervoltage stage 2"),
            per(45407, "Podpětí 2. stupeň, čas", "Undervoltage stage 2, time"),
            volt(45497, "Podpětí 3. stupeň", "Undervoltage stage 3", 0, 300),
            per(45498, "Podpětí 3. stupeň, čas", "Undervoltage stage 3, time"),
        ]),
        C(("Frekvence", "Frequency"), [
            hz(45409, "Nadfrekvence 1. stupeň", "Overfrequency stage 1"),
            per(45410, "Nadfrekvence 1. stupeň, čas", "Overfrequency stage 1, time"),
            hz(45413, "Nadfrekvence 2. stupeň", "Overfrequency stage 2"),
            per(45414, "Nadfrekvence 2. stupeň, čas", "Overfrequency stage 2, time"),
            hz(45411, "Podfrekvence 1. stupeň", "Underfrequency stage 1"),
            per(45412, "Podfrekvence 1. stupeň, čas", "Underfrequency stage 1, time"),
            hz(45415, "Podfrekvence 2. stupeň", "Underfrequency stage 2"),
            per(45416, "Podfrekvence 2. stupeň, čas", "Underfrequency stage 2, time"),
        ]),
        C(("Napětí, 4 stupně (nový tvar)", "Voltage, 4 stages (new format)"), [
            p for i in range(4) for p in (
                vn(45655 + 6 * i, f"Přepětí {i + 1}. stupeň", f"Overvoltage stage {i + 1}", 80, 140),
                ms(45656 + 6 * i, f"Přepětí {i + 1}. stupeň, čas", f"Overvoltage stage {i + 1}, time"),
                vn(45652 + 6 * i, f"Podpětí {i + 1}. stupeň", f"Undervoltage stage {i + 1}", 0, 100),
                ms(45653 + 6 * i, f"Podpětí {i + 1}. stupeň, čas", f"Undervoltage stage {i + 1}, time"),
            )
        ] + [
            vn(45692, "Desetiminutový průměr napětí", "10-minute average voltage", 80, 140),
            ms(45693, "Desetiminutový průměr, čas", "10-minute average, time"),
        ], nulova_nepouzita=True),
        C(("Frekvence, 4 stupně (nový tvar)", "Frequency, 4 stages (new format)"), [
            hz(45647, "Nadfrekvence 3. stupeň", "Overfrequency stage 3"),
            hz(45648, "Podfrekvence 3. stupeň", "Underfrequency stage 3"),
            hz(45649, "Nadfrekvence 4. stupeň", "Overfrequency stage 4"),
            hz(45650, "Podfrekvence 4. stupeň", "Underfrequency stage 4"),
        ] + [
            p for i in range(4) for p in (
                ms(45678 + 4 * i, f"Nadfrekvence {i + 1}. stupeň, čas", f"Overfrequency stage {i + 1}, time"),
                ms(45676 + 4 * i, f"Podfrekvence {i + 1}. stupeň, čas", f"Underfrequency stage {i + 1}, time"),
            )
        ], nulova_nepouzita=True),
        C(("Změna frekvence", "Frequency shift"), [
            P(45818, ("Rychlost změny frekvence", "Rate of change of frequency"), krok=0.01, jed="Hz/s", roz=(0, 1000)),
            P(45820, ("Čas ochrany", "Protection time"), jed="ms", roz=(10, 65000)),
        ], nulova_nepouzita=True),
    ]),
    S("pripojeni", "mdi:connection", ("Připojení k síti", "Grid connection"), [
        C(("První připojení", "First connection"), [
            volt(45417, "Nejvyšší napětí", "Maximum voltage"),
            volt(45418, "Nejnižší napětí", "Minimum voltage"),
            hz(45419, "Nejvyšší frekvence", "Maximum frequency"),
            hz(45420, "Nejnižší frekvence", "Minimum frequency"),
            sek(45421, "Doba sledování sítě", "Observation time", 1),
            P(45432, ("Pozvolný náběh výkonu", "Soft ramp-up"), volby=VYP),
            sek(45428, "Doba náběhu výkonu", "Power ramp time"),
            sek(45518, "Doba náběhu nabíjení", "Charging ramp time"),
        ]),
        C(("Opětovné připojení po poruše", "Reconnection after a fault"), [
            volt(45422, "Nejvyšší napětí", "Maximum voltage"),
            volt(45423, "Nejnižší napětí", "Minimum voltage"),
            hz(45424, "Nejvyšší frekvence", "Maximum frequency"),
            hz(45425, "Nejnižší frekvence", "Minimum frequency"),
            sek(45426, "Doba sledování sítě", "Observation time", 1),
            sek(45427, "Doba sledování frekvence", "Frequency observation time"),
            sek(45429, "Doba náběhu výkonu", "Power ramp time"),
            P(45430, ("Snižování výkonu", "Power reduction rate")),
        ]),
        C(("Napětí pro připojení (nový tvar)", "Connection voltage (new format)"), [
            vn(45715, "První připojení, nejvyšší", "First connection, maximum", 80, 140),
            vn(45714, "První připojení, nejnižší", "First connection, minimum", 15, 100),
            vn(45717, "Opětovné připojení, nejvyšší", "Reconnection, maximum", 80, 140),
            vn(45716, "Opětovné připojení, nejnižší", "Reconnection, minimum", 15, 100),
            zap(45800, "Pozvolný náběh", "Soft ramp"),
            zap(45801, "Pozvolný náběh po poruše", "Soft ramp after a fault"),
        ], nulova_nepouzita=True),
    ]),
    S("krivky", "mdi:chart-bell-curve-cumulative", ("Křivky regulace", "Control curves"), [
        C(("Výkon podle frekvence P(f)", "Power by frequency P(f)"), [
            P(45443, ("Křivka P(f)", "P(f) curve"), "BITY", volby={
                0: ("zapnuto", "on"), 1: ("s vypínací frekvencí", "with stop frequency")}),
            hz(45444, "Nadfrekvence: začátek", "Overfrequency: start"),
            hz(45446, "Nadfrekvence: konec", "Overfrequency: end"),
            P(45453, ("Nadfrekvence: strmost", "Overfrequency: slope"), "S16", 0.1, "%/Hz", roz=(-100, 100)),
            hz(45449, "Nadfrekvence: návrat pod", "Overfrequency: recovery below"),
            sek(45448, "Nadfrekvence: prodleva návratu", "Overfrequency: recovery delay"),
            sek(45451, "Nadfrekvence: doba návratu", "Overfrequency: recovery time"),
            P(45455, ("Nadfrekvence: rychlost návratu", "Overfrequency: recovery rate"), "S16", 0.1, "%/min",
              roz=(-100, 200)),
            hz(45445, "Podfrekvence: začátek", "Underfrequency: start"),
            hz(45447, "Podfrekvence: konec", "Underfrequency: end"),
            P(45454, ("Podfrekvence: strmost", "Underfrequency: slope"), "S16", 0.1, "%/Hz", roz=(-100, 100)),
            hz(45450, "Podfrekvence: návrat nad", "Underfrequency: recovery above"),
            sek(45515, "Podfrekvence: prodleva návratu", "Underfrequency: recovery delay"),
            sek(45516, "Podfrekvence: doba návratu", "Underfrequency: recovery time"),
            P(45517, ("Podfrekvence: rychlost návratu", "Underfrequency: recovery rate"), "S16", 0.1, "%/min",
              roz=(-100, 200)),
            hz(45520, "Ukončit nabíjení při frekvenci", "Stop charging at frequency"),
            hz(45521, "Ukončit vybíjení při frekvenci", "Stop discharging at frequency"),
            P(45452, ("Příznaky P(f) (surově)", "P(f) flags (raw)"), roz=(0, 65535),
              pozn=("význam jednotlivých bitů není popsaný", "the meaning of the bits is not documented")),
        ]),
        C(("Účiník podle výkonu cosφ(P)", "Power factor by power cosφ(P)"), [
            zap(45433, "Křivka cosφ(P)", "cosφ(P) curve"),
            prom(45434, "Bod A: výkon", "Point A: power"), cosf(45435, "Bod A: cosφ", "Point A: cosφ"),
            prom(45436, "Bod B: výkon", "Point B: power"), cosf(45437, "Bod B: cosφ", "Point B: cosφ"),
            prom(45438, "Bod C: výkon", "Point C: power"), cosf(45439, "Bod C: cosφ", "Point C: cosφ"),
            prom(45513, "Bod D: výkon", "Point D: power"), cosf(45514, "Bod D: cosφ", "Point D: cosφ"),
            volt(45440, "Zapnout od napětí", "Lock-in voltage"),
            volt(45441, "Vypnout pod napětím", "Lock-out voltage"),
            prom(45442, "Vypnout pod výkonem", "Lock-out power"),
            tau(45510),
        ]),
        C(("Jalový výkon podle napětí Q(U)", "Reactive power by voltage Q(U)"), [
            zap(45456, "Křivka Q(U)", "Q(U) curve"),
            prom(45457, "Zapnout od výkonu", "Lock-in power"),
            prom(45458, "Vypnout pod výkonem", "Lock-out power"),
            *[p for i in range(4) for p in (
                volt(45459 + 2 * i, f"Bod {i + 1}: napětí", f"Point {i + 1}: voltage"),
                prom(45460 + 2 * i, f"Bod {i + 1}: jalový výkon", f"Point {i + 1}: reactive power"))],
            P(45467, ("Nejnižší cosφ (surově)", "Minimum cosφ (raw)"), "S16"),
            tau(45468),
        ]),
        C(("Činný výkon podle napětí P(U)", "Active power by voltage P(U)"), [
            zap(45472, "Křivka P(U)", "P(U) curve"),
            sek(45473, "Doba změny výkonu", "Power change time"),
            *[p for i in range(4) for p in (
                volt(45474 + 2 * i, f"Bod {i + 1}: napětí", f"Point {i + 1}: voltage"),
                prom(45475 + 2 * i, f"Bod {i + 1}: výkon", f"Point {i + 1}: power"))],
            tau(45512),
        ]),
        C(("Všechny křivky", "All curves"), [
            P(45491, ("Hromadné vypnutí křivek", "Disable all curves"),
              volby={0: ("ne", "no"), 1: ("ano, křivky jsou vypnuté", "yes, curves are disabled")}),
        ]),
        C(("Jalový výkon podle činného Q(P)", "Reactive power by active power Q(P)"), [
            zap(45526, "Křivka Q(P)", "Q(P) curve"),
            *[p for i in range(6) for p in (
                prom(45527 + 2 * i, f"Bod {i + 1}: činný výkon", f"Point {i + 1}: active power"),
                prom(45528 + 2 * i, f"Bod {i + 1}: jalový výkon", f"Point {i + 1}: reactive power"))],
        ], nulova_nepouzita=True),
        C(("P(f) při nadfrekvenci (nový tvar)", "P(f) overfrequency (new format)"), [
            zap(45751, "Křivka", "Curve"),
            P(45752, ("Způsob", "Method"), volby=ZPUSOB_PF),
            P(45756, ("Strmost", "Slope"), krok=0.1, jed="%/Hz", roz=(0, 1000)),
            P(45755, ("Strmost: základ procent", "Slope: percent base"), volby=ZAKLAD),
            sek(45754, "Zpoždění odezvy", "Response delay", 0, 1000, 0.1),
            zap(45757, "Návratová frekvence", "Recovery frequency switch"),
            hz(45758, "Návrat pod", "Recovery below"),
            sek(45759, "Prodleva návratu", "Recovery delay", 0, 1000, 0.1),
            P(45761, ("Rychlost návratu", "Recovery rate"), krok=0.1, jed="%/min", roz=(0, 6500)),
            P(45765, ("Rychlost návratu: základ procent", "Recovery rate: percent base"), volby=ZAKLAD),
        ], nulova_nepouzita=True),
        C(("P(f) při podfrekvenci (nový tvar)", "P(f) underfrequency (new format)"), [
            zap(45776, "Křivka", "Curve"),
            P(45777, ("Způsob", "Method"), volby=ZPUSOB_PF),
            P(45780, ("Strmost", "Slope"), krok=0.1, jed="%/Hz", roz=(0, 1000)),
            P(45779, ("Strmost: základ procent", "Slope: percent base"), volby=ZAKLAD),
            sek(45778, "Zpoždění odezvy", "Response delay", 0, 1000, 0.1),
            zap(45781, "Návratová frekvence", "Recovery frequency switch"),
            hz(45782, "Návrat nad", "Recovery above"),
            sek(45783, "Prodleva návratu", "Recovery delay", 0, 1000, 0.1),
            P(45785, ("Rychlost návratu", "Recovery rate"), krok=0.1, jed="%/min", roz=(0, 6500)),
            P(45789, ("Rychlost návratu: základ procent", "Recovery rate: percent base"), volby=ZAKLAD),
        ], nulova_nepouzita=True),
        C(("Q(U), P(U) a cosφ (nový tvar)", "Q(U), P(U) and cosφ (new format)"), [
            P(45571, ("Q(U) zadání křivky", "Q(U) curve definition"), volby=TVAR_KRIVKY),
            P(45572, ("Q(U) strmost při přebuzení", "Q(U) overexcited slope"), "S16", 0.1, "Qmax/1 % Un", roz=(-200, 200)),
            P(45573, ("Q(U) strmost při podbuzení", "Q(U) underexcited slope"), "S16", 0.1, "Qmax/1 % Un", roz=(-200, 200)),
            vn(45574, "Q(U) pásmo necitlivosti", "Q(U) voltage dead band", 0, 10),
            sek(45695, "Q(U) časová konstanta", "Q(U) time constant", 0, 6000, 0.1),
            *[vn(45701 + i, f"Q(U) bod {i + 1}: napětí", f"Q(U) point {i + 1}: voltage") for i in range(4)],
            zap(45709, "Q(U) zapínat podle výkonu", "Q(U) power lock-in"),
            *[vn(45720 + i, f"P(U) bod {i + 1}: napětí", f"P(U) point {i + 1}: voltage") for i in range(4)],
            P(45724, ("P(U) způsob odezvy", "P(U) response mode"), volby=ODEZVA),
            P(45725, ("P(U) rychlost změny", "P(U) gradient"), krok=0.1, jed="% Pn/s", roz=(0, 6500)),
            sek(45696, "P(U) časová konstanta", "P(U) time constant", 0, 6000, 0.1),
            sek(45728, "P(U) zpoždění odezvy", "P(U) response delay", 0, 1000, 0.1),
            P(45620, ("cosφ(P) zadání křivky", "cosφ(P) curve definition"), volby=TVAR_KRIVKY),
            P(45622, ("Q(P) zadání křivky", "Q(P) curve definition"), volby=TVAR_KRIVKY),
            *[cosf(45737 + i, f"cosφ(P) bod {b}", f"cosφ(P) point {b}", 0.001) for i, b in enumerate("ABCD")],
            P(45741, ("cosφ(P) bod E: výkon", "cosφ(P) point E: power"), krok=0.1, jed="% Pn", roz=(0, 110)),
            cosf(45742, "cosφ(P) bod E", "cosφ(P) point E", 0.001),
            zap(45743, "cosφ(P) zapínat podle napětí", "cosφ(P) voltage lock-in"),
            vn(45733, "cosφ(P) zapnout od napětí", "cosφ(P) lock-in voltage"),
            vn(45734, "cosφ(P) vypnout pod napětím", "cosφ(P) lock-out voltage"),
            sek(45697, "cosφ(P) časová konstanta", "cosφ(P) time constant", 0, 6000, 0.1),
            P(45623, ("Strmost při přebuzení", "Overexcited slope"), "S16", 0.1, "Qmax/10 % Pn", roz=(-200, 200)),
            P(45624, ("Strmost při podbuzení", "Underexcited slope"), "S16", 0.1, "Qmax/10 % Pn", roz=(-200, 200)),
            sek(45698, "Q(P) časová konstanta", "Q(P) time constant", 0, 6000, 0.1),
        ], nulova_nepouzita=True),
    ]),
    S("frt", "mdi:sine-wave", ("Překlenutí poruch sítě", "Fault ride-through"), [
        C(("Pokles a nárůst napětí", "Voltage dip and swell"), [
            P(45499, ("Překlenutí poruch", "Ride-through"), volby={
                0: ("vypnuto", "off"), 1: ("jen poklesy (LVRT)", "dips only (LVRT)"),
                2: ("jen nárůsty (HVRT)", "swells only (HVRT)"), 3: ("poklesy i nárůsty", "dips and swells")}),
            volt(45500, "Pokles: horní bod, napětí", "Dip: upper point, voltage", 0, 230),
            per(45502, "Pokles: horní bod, čas", "Dip: upper point, time"),
            volt(45501, "Pokles: dolní bod, napětí", "Dip: lower point, voltage", 0, 230),
            per(45503, "Pokles: dolní bod, čas", "Dip: lower point, time"),
            volt(45504, "Pokles: mez režimu", "Dip: mode threshold", 0, 230),
            volt(45505, "Nárůst: dolní bod, napětí", "Swell: lower point, voltage", 230, 300),
            per(45507, "Nárůst: dolní bod, čas", "Swell: lower point, time"),
            volt(45506, "Nárůst: horní bod, napětí", "Swell: upper point, voltage", 230, 300),
            per(45508, "Nárůst: horní bod, čas", "Swell: upper point, time"),
            volt(45509, "Nárůst: mez režimu", "Swell: mode threshold", 230, 300),
        ]),
        C(("Pokles napětí (nový tvar)", "Voltage dip (new format)"), [
            zap(45838, "Překlenutí poklesu", "Dip ride-through"),
            vn(45839, "Začátek", "Enter"), vn(45840, "Konec", "Exit"),
            zap(45852, "Režim nulového proudu", "Zero current mode"),
            vn(45853, "Nulový proud pod", "Zero current below"),
            *[p for i in range(7) for p in (
                vn(45854 + 2 * i, f"Bod {i + 1}: napětí", f"Point {i + 1}: voltage", 0, 100),
                P(45855 + 2 * i, (f"Bod {i + 1}: čas", f"Point {i + 1}: time"), krok=10, jed="ms", roz=(0, 650000)))],
            P(45846, ("Strmost K1", "K1 slope"), krok=0.01, roz=(0, 10)),
        ], nulova_nepouzita=True),
        C(("Nárůst napětí (nový tvar)", "Voltage swell (new format)"), [
            zap(45871, "Překlenutí nárůstu", "Swell ride-through"),
            vn(45872, "Začátek", "Enter"), vn(45873, "Konec", "Exit"),
            zap(45885, "Režim nulového proudu", "Zero current mode"),
            vn(45886, "Nulový proud nad", "Zero current above", 100, 140),
            *[p for i in range(7) for p in (
                vn(45887 + 2 * i, f"Bod {i + 1}: napětí", f"Point {i + 1}: voltage", 100, 140),
                P(45888 + 2 * i, (f"Bod {i + 1}: čas", f"Point {i + 1}: time"), krok=10, jed="ms", roz=(0, 650000)))],
            P(45879, ("Strmost K2", "K2 slope"), krok=0.01, roz=(0, 10)),
        ], nulova_nepouzita=True),
        C(("Pokles napětí po bodech", "Voltage dip by points"), [
            p for i in range(7) for p in (
                P(45920 + 2 * i, (f"Bod {i + 1}: napětí", f"Point {i + 1}: voltage"), krok=0.1, jed="V", roz=(0, 300)),
                P(45921 + 2 * i, (f"Bod {i + 1}: čas", f"Point {i + 1}: time"), krok=20, jed="ms", roz=(0, 1200000)))
        ], nulova_nepouzita=True),
        C(("Výkon při poruše a po ní", "Power during and after a fault"), [
            P(45825, ("Přednost při poruše", "Priority during a fault"), volby={
                0: ("jalový výkon", "reactive power"), 1: ("činný výkon", "active power"),
                2: ("stálý proud", "constant current")}),
            P(45826, ("Návrat činného výkonu", "Active power recovery"), volby=ODEZVA),
            P(45827, ("Rychlost návratu činného výkonu", "Active power recovery rate"), krok=0.1, jed="% Pn/s", roz=(0, 6500)),
            P(45834, ("Časová konstanta činného výkonu", "Active power time constant"), "U32", 0.001, "s", roz=(0, 36000)),
            P(45828, ("Návrat jalového výkonu", "Reactive power recovery"), volby=ODEZVA),
            P(45829, ("Rychlost návratu jalového výkonu", "Reactive power recovery rate"), krok=0.1, jed="% Pn/s", roz=(0, 6500)),
            P(45836, ("Časová konstanta jalového výkonu", "Reactive power time constant"), "U32", 0.001, "s", roz=(0, 36000)),
        ], nulova_nepouzita=True),
    ]),
    S("mereni", "mdi:meter-electric", ("Měření a komunikace", "Metering and communication"), [
        C(("Elektroměr", "Meter"), [
            P(47456, ("Převod měřicích traf, elektroměr 1", "CT ratio, meter 1"), roz=(0, 3000), pozn=TRAFO_POZN),
            P(47479, ("Převod měřicích traf, elektroměr 2", "CT ratio, meter 2"), roz=(0, 3000), pozn=TRAFO_POZN),
            zap(47015, "Obrácený směr proudového trafa", "Reversed CT"),
            P(47464, ("Rozmístění elektroměrů", "Meter layout"), volby=ELEKTROMERY),
            P(50091, ("Rozmístění zjištěné měničem", "Layout detected by the inverter"), volby=ELEKTROMERY),
        ]),
        C(("Hodiny", "Clock"), [
            P(45200, ("Čas měniče při čtení", "Inverter time when read"), "HODINY"),
        ]),
        C(("Komunikace", "Communication"), [
            P(45132, ("Rychlost RS485", "RS485 baud rate"), "U32", jed="Bd", roz=(9600, 115200)),
            zap(47017, "Modbus TCP bez internetu", "Modbus TCP without internet"),
            zap(47040, "Modbus TCP přes Wi‑Fi", "Modbus TCP over Wi-Fi"),
            zap(47005, "Ukládání dat", "Data logging"),
            P(47006, ("Interval odesílání dat", "Data upload interval"), krok=5, jed="s", roz=(10, 1280)),
            zap(47010, "Dálkové vypnutí, DRED a RCR", "Remote shutdown, DRED and RCR"),
        ]),
        C(("Dálkové omezení výkonu (RCR, EnWG 14a)", "Remote power limiting (RCR, EnWG 14a)"), [
            P(47874, ("Zapojení vstupů", "Input wiring"), volby={
                0: ("4 vstupy RCR", "4 RCR inputs"), 1: ("3 vstupy RCR a EnWG 14a", "3 RCR inputs and EnWG 14a")}),
            P(47877, ("Limit dodávky na vstupu DI2", "Export limit on input DI2"), jed="%", roz=(0, 100)),
            P(47878, ("Limit dodávky na vstupu DI3", "Export limit on input DI3"), jed="%", roz=(0, 100)),
            w(47875, "Limit odběru na vstupu DI4", "Import limit on input DI4", "U32", (0, 4200),
              ("německé pravidlo EnWG 14a, platí pro nabíjení baterie ze sítě",
               "German rule EnWG 14a, applies to charging the battery from the grid")),
        ]),
    ]),
    S("podpora", "mdi:check-decagram-outline", ("Podpora funkcí", "Supported features"), [
        C(("Co měnič podle sebe umí", "What the inverter says it supports"), [
            umi(28550, 6, "Hledání výkonu při zastínění", "Shadow scan"),
            P(28009, ("Detekce oblouku (AFCI)", "Arc fault detection (AFCI)"), volby={0: ANO[1], 255: ANO[0]}),
            umi(28501, 0, "Ostrovní provoz", "Off-grid operation"),
            umi(28500, 7, "Mikrosíť", "Microgrid"),
            umi(28502, 0, "Funkce dobíjení baterie", "Battery recharge function"),
            umi(28500, 2, "Bateriové stojany (racky)", "Battery racks"),
            umi(28500, 12, "Společná sběrnice baterií", "Common battery busbar"),
            umi(28500, 8, "Dva elektroměry", "Two meters"),
            umi(28550, 0, "Kontrola proudových traf a vlastní test", "CT check and self-test"),
            umi(28501, 3, "Dálkové omezení DRED a RCR", "DRED and RCR"),
            umi(28501, 4, "Nové DRED a RCR", "New DRED and RCR"),
            umi(28501, 1, "Změna rychlosti RS485", "RS485 baud rate setting"),
            umi(28500, 14, "Paralelní provoz přes RS485", "Parallel operation over RS485"),
            umi(28550, 7, "Nastavení jmenovitého proudu (ESA)", "Rated current setting (ESA)"),
            umi(28550, 3, "Režim malého proudu", "Low current mode"),
            umi(28550, 4, "Kontrola ventilátorů", "Fan check"),
            umi(28500, 4, "Obnovení továrního nastavení", "Factory reset"),
            umi(28500, 6, "Aktualizace BMS", "BMS update"),
            umi(28500, 9, "Aktualizace displeje", "Display update"),
        ]),
    ]),
    S("nezname", "mdi:help-circle-outline", ("Neznámé", "Unknown"), [
        C(("Registry s neznámým významem (surově)", "Registers of unknown meaning (raw)"), [
            P(a, (f"Registr {a}", f"Register {a}")) for a in (45598, 47507, 47513, 47616, 47761, 49252)
        ]),
    ]),
]

# Položky, které v dostupných Modbus manuálech nejsou (rozsahy od–do, platí jen pro položky katalogu).
MIMO_MANUAL: frozenset[int] = frozenset(a for od, do in (
    (28009, 28550),
    (45270, 45270), (45287, 45287), (45300, 45309), (45359, 45359), (45384, 45384), (45597, 46900),
    (47010, 47010), (47456, 47504), (47507, 47507), (47513, 47513), (47617, 47617), (47745, 50091),
) for a in range(od, do + 1))

# Jak se paměť čte. Měnič odpovídá jen na bloky, které zná celé, proto jsou to
# bloky ověřené na skutečných měničích, ne libovolné rozsahy.
SPOLECNE: list[tuple[int, int]] = [
    (45132, 2), (45200, 3), (45244, 3), (45250, 8), (45263, 4), (45270, 1), (45275, 8), (45287, 1), (45288, 1), (45291, 1), (45292, 2),
    (45304, 2),
    (45350, 10), (45374, 10), (45384, 1), (45400, 27), (45417, 16), (45433, 66), (45499, 20), (45520, 2),
    (45526, 13), (45539, 20), (45571, 4), (46900, 1),
    (47000, 1), (47005, 3), (47010, 1), (47015, 1), (47017, 1), (47038, 3), (47500, 1), (47504, 11),
    (47513, 1), (47515, 16), (47531, 8), (47542, 5), (47616, 1),
]
# starší platforma (205): na neznámé registry mlčí, proto jen to, na co odpovídá
BLOKY_205 = SPOLECNE + [
    (47547, 12), (47559, 12), (47589, 6), (47595, 3), (47599, 1), (47602, 1), (47603, 1), (47604, 1), (47605, 1),
]
# novější platforma (745 a výš): neznámé registry hned odmítne
BLOKY_745 = SPOLECNE + [
    (42000, 3), (42003, 3), (45300, 1), (45309, 1), (45389, 1), (45593, 7), (45620, 5), (45647, 48), (45695, 1), (45696, 30),
    (45728, 1), (45733, 11),
    (45751, 15), (45776, 14), (45800, 2), (45818, 3), (45825, 5), (45834, 4), (45838, 3),
    (45846, 8), (45854, 14), (45871, 3), (45879, 8), (45887, 14), (45920, 14),
    (47456, 1), (47464, 1), (47479, 1), (47547, 48), (47595, 24), (47743, 1), (47744, 1), (47745, 18),
    (47832, 2), (47834, 6), (47840, 30), (47870, 1), (47874, 5), (47897, 1), (49250, 1), (49252, 1), (50091, 1),
]
# Co měnič umí. Mlčení tu není výpadek, čte se to po jednom a až nakonec.
BLOKY_PODPORA: list[tuple[int, int]] = [(28009, 1), (28500, 1), (28501, 1), (28502, 1), (28550, 1)]
BLOKY_745 += BLOKY_PODPORA


def vsechny() -> list[Polozka]:
    return [p for s in SKUPINY for c in s.casti for p in c.polozky]
