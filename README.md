# GoodWe settings for Home Assistant

A sidebar panel that shows the complete settings of your GoodWe hybrid inverters: operating mode, schedules,
export limit, batteries, PV, backup, generator, grid protection, control curves, fault ride-through and communication.

**Read-only.** This version never writes to the inverter.

![Export limit](docs/screenshot-export.png)

## What it does

- Shows only the settings the inverter really has, with units, allowed ranges and register numbers.
- Compares two inverters, or an inverter with an older backup, and highlights the differences.
- Saves backups inside Home Assistant.
- Saves the settings to a JSON file (without the serial number) and opens it again as a template, also in another
  Home Assistant, to compare it with a different inverter. Opening a file changes nothing on the inverter.
- Marks the settings that the available GoodWe Modbus manuals do not describe, and can list only those.
- Reads only when you press **Read from inverter**. It creates no entities.
- The panel is in Czech or English, by the language of your user. Only administrators can open it.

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

Reading has been checked on both of those inverters in a live Home Assistant.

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
a uložit zálohu. Nastavení uloží do souboru a otevře ho jako šablonu i pro jiný měnič. Jen čte, do měniče nic nezapisuje. Potřebuje běžící integraci GoodWe.
