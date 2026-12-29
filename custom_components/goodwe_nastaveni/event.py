"""Událost při nových alarmech (jedna pro celou dávku)."""

from __future__ import annotations

from homeassistant.components.event import EventEntity
from homeassistant.core import callback

from .alarmy.const import KATEGORIE
from .alarmy.entita import AlarmEntita, popis


async def async_setup_entry(hass, entry, async_add_entities) -> None:
    async_add_entities(NovyAlarm(h) for h in entry.runtime_data)


class NovyAlarm(AlarmEntita, EventEntity):
    _attr_translation_key = "new_alarm"
    _attr_icon = "mdi:alert"
    _attr_event_types = KATEGORIE

    def __init__(self, hlidac) -> None:
        super().__init__(hlidac, "novy_alarm")

    async def async_added_to_hass(self) -> None:
        self.async_on_remove(self.hlidac.pridej_na_nove(self._nove))

    @callback
    def _nove(self, zaznamy: list[dict]) -> None:
        """Typ události = nejzávažnější kategorie v dávce."""
        typ = min((z["category"] for z in zaznamy), key=KATEGORIE.index)
        hlavni = [z for z in zaznamy if z["category"] == typ]
        nazvy = list(dict.fromkeys(z["name"] for z in reversed(hlavni)))
        self._trigger_event(
            typ,
            {
                "text": ", ".join(nazvy)[:500],
                "count": len(zaznamy),
                "inverter": self.hlidac.nazev,
                "records": [popis(z) for z in zaznamy[:20]],
            },
        )
        self.async_write_ha_state()
