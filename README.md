# GoodWe settings and alarms for Home Assistant

A sidebar panel that shows the complete settings of your GoodWe hybrid inverters: operating mode, schedules,
export limit, batteries, PV, backup, generator, grid protection, control curves, fault ride-through and communication.

It also reads the [alarm history](#alarm-history) stored in the inverter memory.

**Changing settings is locked by default** until an administrator unlocks it in the panel. The only thing written on
its own is the page number of the alarm history, the same way the vendor app does it.

![Export limit](docs/screenshot-export.png)

## What it does

- Shows only the settings the inverter really has, with units, allowed ranges and register numbers.
- Compares two inverters, or an inverter with an older backup, and highlights the differences.
- Saves backups inside Home Assistant.
- Saves the settings to a JSON file (without the serial number) and opens it again as a template, also in another
  Home Assistant, to compare it with a different inverter. Opening a file changes nothing on the inverter.
- Marks the settings that the available GoodWe Modbus manuals do not describe, and can list only those.
- Shows what the inverter itself says it supports (newer platform), and warns about settings it does not support.
- Reads the settings only when you press **Read from inverter**. They create no entities.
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
- **One-off commands**: reconnect to the grid, start without grid, clear the overload history.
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

## Alarm history

The list the vendor app shows on its *Alarm* tab, read locally and without the cloud. Alarm names are in English or
Czech, by the language of Home Assistant. Each inverter gets a device with these entities:

| Entity | Meaning |
|---|---|
| `sensor` Alarm 1 | the last alarm, time and name; attributes `time`, `end`, `cause`, `code`, `category`, `temperature` (°C, 5–10 kW only), `last_non_grid` |
| `sensor` Alarm 2 … Alarm 5 | the four alarms before it; same attributes except `last_non_grid` |
| `sensor` Last fault | the last alarm that did not come from the grid (inverter or battery), time and name |
| `sensor` Alarms in 24 h | count; attributes `fault`, `battery`, `grid`, `info` |
| `sensor` Alarm history | number of alarms in memory; attribute `records` holds the newest 200 |
| `sensor` Last read | when the history was last read successfully |
| `event` Last reported alarm | when a new alarm last arrived; type `fault` / `battery` / `grid` / `info`; attributes `text`, `count`, `inverter`, `records` |
| `button` Reload history | reads the whole memory again |

A new alarm is picked up within about a minute when the current error code changes,
otherwise within an hour.

A new alarm is picked up within about a minute when the current error code changes, otherwise within an hour.
*Last reported alarm* stays *Unknown* until a new alarm arrives, so old ones do not trigger automations.
After adding another inverter, reload this integration.

[docs/dashboard.yaml](docs/dashboard.yaml) is a ready dashboard for all inverters (labels in Czech, nothing to adjust).

![Alarm dashboard](docs/alarms-dashboard.png)

Example automation:

```yaml
alias: GoodWe – hlášení poruchy
triggers:
  - trigger: state
    entity_id: event.goodwe_alarmy_naposledy_ohlaseny_alarm   # upravte / adjust
    not_from: unavailable
    not_to: [unavailable, unknown]
conditions:
  - condition: template
    value_template: "{{ trigger.to_state.attributes.event_type in ['fault', 'battery'] }}"
actions:
  - action: notify.notify
    data:
      title: "{{ trigger.to_state.attributes.inverter }}"
      message: "{{ trigger.to_state.attributes.text }}"
```

**Coming from the separate [GoodWe alarms](https://github.com/AT622CZ/ha-goodwe-alarms) integration:** do not run both.
Disable it in *Settings → Devices & services*, reload this one, and it takes over the devices and entities with their
IDs and history. Then delete the old one. In your own templates change `integration_entities('goodwe_alarmy')` to
`integration_entities('goodwe_nastaveni')`.

### Protocol notes (alarm history)

| | ET 15–30 kW platform | ET 5–10 kW platform |
|---|---|---|
| page select (function 06) | 47016 | 47016 |
| read block | 55252, 65 registers | 55000, 67 registers |
| records start at byte | 0 | 4 |
| page counter | last register, newest page = value − 1 | last register, newest page = value |

There are up to 64 pages of 8 records, 16 bytes each. The time is a Unix timestamp holding inverter **local** time.

* 15–30 kW record: time (4 bytes), bit mask (2), subcode (2), mode (2), fault register 32000+ (2), sequence (2), checksum = sum of the first 14 bytes (2).
* 5–10 kW record: time (4), 32-bit mask (4), type (1: 1 error, 2 warning, 3 BMS alarm, 4 BMS warning), mode (1), AFCI code (1), temperature (1), sequence (2), unknown (2). A zero mask means the error has cleared.
* The 5–10 kW block has to be read whole; single register reads return the page counter.
* ETC/BTC 50–100 kW (**untested**, derived from how SolarGo reads it): 55101 record count, 55102 newest record number,
  write the wanted record number to 55100, then read 240 bytes of text from 55103, lines `number date time module message`.
  Names are shown as the inverter sends them and every alarm has the category `fault`.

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

HACS: ⋮ → Custom repositories → `https://github.com/AT622CZ/ha-goodwe-settings`, type *Integration*. Or copy
`custom_components/goodwe_nastaveni` to your `custom_components` folder, restart Home Assistant and add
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

K tomu čte historii alarmů z paměti měničů do entit (dřív samostatná integrace GoodWe alarms). Kdo ji má, ať ji v HA
vypne a tuhle integraci znovu načte: entity převezme i s historií. Potom jde stará odebrat.
