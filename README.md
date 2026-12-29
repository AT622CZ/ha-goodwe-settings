# GoodWe settings for Home Assistant

A sidebar panel that shows the complete settings of your GoodWe hybrid inverters: operating mode, schedules,
export limit, batteries, PV, backup, generator, grid protection, control curves, fault ride-through and communication.

**Writing is locked by default.** Until an administrator unlocks it in the panel, nothing is written to the inverter.

![Export limit](docs/screenshot-export.png)

## What it does

- Shows only the settings the inverter really has, with units, allowed ranges and register numbers.
- Compares two inverters, or an inverter with an older backup, and highlights the differences.
- Saves backups inside Home Assistant.
- Saves the settings to a JSON file (without the serial number) and opens it again as a template, also in another
  Home Assistant, to compare it with a different inverter. Opening a file changes nothing on the inverter.
- Marks the settings that the available GoodWe Modbus manuals do not describe, and can list only those.
- Shows what the inverter itself says it supports (newer platform), and warns about settings it does not support.
- Reads only when you press **Read from inverter**. It creates no entities.
- The panel is in Czech or English, by the language of your user. Only administrators can open it.

## Changing settings

- **Unlock writing** reads the inverter, saves a backup and allows changes to that inverter for 15 minutes. After a
  restart of Home Assistant writing is locked again.
- Every change shows the old and the new value and has to be confirmed. Grid protection, battery limits, the backup
  output and similar settings carry a warning.
- Just before writing the value is read again. If it changed meanwhile, nothing is written.
- After writing the value is read back. If the inverter kept its own value, the dialog says so and the setting stays marked.
- Every change is kept in the history and can be undone.
- **Schedules** are edited in a form: time, days, months, charge or discharge, power and target SOC. Peak shaving, smart
  charging and the prohibited hours of the generator have their own forms.
- **Work mode**: newer inverters have separate switches; on the older platform the panel does the whole sequence the
  vendor app does. The inverter clears its charging schedules on a mode change, undo puts them back.
- The inverter clock can be set from Home Assistant.
- **One-off commands**: reconnect to the grid, stop and start the inverter, start without grid, clear the overload history.
- RS485 speed, Modbus TCP switches and the battery activation code can only be viewed, a mistake there could cut the
  connection.

### Transfer from a template

Compare an inverter with a backup or a template file, tick the differences and transfer them. Every value goes through the
same checks as a manual change, is verified, and the whole transfer can be undone at once. What the inverter refuses is
listed. The country code, the work mode, forced off-grid operation, the battery type and communication settings are never
transferred.

### Battery selection

The battery is chosen by manufacturer and series. The panel writes the type, waits until the battery answers, and
then offers the limits that belong to the detected number of modules. The original battery can be restored.
The list (`baterie.json`) holds about 110 commercially available high-voltage series. Always check the limits against
the data of the battery manufacturer.

**You change the settings at your own risk.** Writing, undo and the battery type have been tested on a
15 kW ET G2; the battery limits and the work mode of the older platform only against a simulated inverter. Grid protection may
be changed only as your grid operator requires.

![Comparison](docs/screenshot-compare.png)

## Requirements

- Home Assistant 2026.2 or newer.
- The [GoodWe integration](https://github.com/mletenay/home-assistant-goodwe-inverter) set up and running. Its
  connection is reused, so the requests queue behind each other.

| Series | State |
|---|---|
| ET / EH / BT / BH (205 platform) | register blocks checked on a 10 kW ET |
| ET G2 and newer (745 platform) | register blocks checked on a 15 kW ET |
| Other series known to the GoodWe library as the ET family | should work, untested |
| ES / EM, DT / MS / XS | not supported |

Reading (0.2.1) has been checked on both of those inverters in a live Home Assistant.

## Installation

Copy `custom_components/goodwe_nastaveni` to your `custom_components` folder, restart Home Assistant and add
**GoodWe settings** in *Settings → Devices & services*.

## Notes

- The meaning of a few values is not certain. They are marked as raw or carry a note.
- Times of grid protection are stored in grid periods and are converted for 50 Hz.
- Parts that hold only zeros, such as rules for other countries, are hidden. A checkbox shows them.

## Development

    python3 -m venv .venv
    .venv/bin/pip install pytest-homeassistant-custom-component goodwe
    .venv/bin/pytest

This project is not affiliated with GoodWe.

## Česky

Panel v postranní liště s kompletním nastavením měničů GoodWe. Umí porovnat dva měniče nebo měnič se zálohou
a uložit zálohu. Nastavení uloží do souboru a otevře ho jako šablonu i pro jiný měnič. Zápis je zamčený,
dokud ho správce neodemkne; každá změna se potvrzuje, ověřuje zpětným přečtením a jde vrátit.
Umí i rozvrhy, pracovní režim, hodiny měniče a přenos vybraných rozdílů ze šablony do jiného měniče. Potřebuje běžící integraci GoodWe.
