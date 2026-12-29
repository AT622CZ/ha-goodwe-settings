"""Stručné příčiny vybraných alarmů: skupina-bit -> (česky, anglicky)."""

PRICINY = {
    "0-0": ("Vypadla síť nebo je odpojený AC přívod.", "Grid is down or the AC supply is disconnected."),
    "4-4": (
        "Výrobce příčinu neuvádí; podle pořadí kódů jde nejspíš o autotest síťového relé.",
        "Not documented by the vendor; judging by the code order probably the grid relay self-test.",
    ),
    "4-5": (
        "Slepené nebo zkratované síťové relé, jeho snímání, případně AC zapojení.",
        "Stuck or shorted grid relay, its sensing circuit, or AC wiring.",
    ),
    "6-0": (
        "Vysoké napětí FV nebo chyba měření meziobvodu.",
        "PV voltage too high or a DC bus measurement fault.",
    ),
    "9-2": ("Napětí baterie je nad rozsahem měniče.", "Battery voltage is above the inverter range."),
    "13-1": ("Skok sítě nebo zátěže; při opakování výkonová část fáze L1.", "Grid or load transient; if it repeats, suspect the L1 power stage."),
    "13-2": ("Skok sítě nebo zátěže; při opakování výkonová část fáze L2.", "Grid or load transient; if it repeats, suspect the L2 power stage."),
    "13-3": ("Skok sítě nebo zátěže; při opakování výkonová část fáze L3.", "Grid or load transient; if it repeats, suspect the L3 power stage."),
}
