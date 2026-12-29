"""Senzory: poslední alarmy a porucha, počet za 24 h, celá historie, čas čtení."""

from __future__ import annotations

from collections import Counter

from homeassistant.components.sensor import (
    SensorDeviceClass, SensorEntity, SensorStateClass,
)
from homeassistant.const import EntityCategory

from .alarmy.const import HISTORY_ATTR, KATEGORIE, POSLEDNICH
from .alarmy.entita import AlarmEntita, popis, radek


async def async_setup_entry(hass, entry, async_add_entities) -> None:
    for h in entry.runtime_data:
        async_add_entities([
            PosledniAlarm(h),
            *(StarsiAlarm(h, n) for n in range(2, POSLEDNICH + 1)),
            PosledniPorucha(h),
            Alarmy24h(h),
            Historie(h),
            NaposledyNacteno(h),
        ])


class _AlarmSCasem(AlarmEntita, SensorEntity):
    """Stav = čas a název jednoho alarmu, podrobnosti v atributech."""

    def _zaznam(self) -> dict | None:
        raise NotImplementedError

    @property
    def available(self) -> bool:
        return self.hlidac.nacteno is not None

    @property
    def native_value(self) -> str:
        return radek(self._zaznam(), self.hlidac.cesky)

    @property
    def extra_state_attributes(self):
        z = self._zaznam()
        return popis(z) if z else None


class PosledniAlarm(_AlarmSCasem):
    """Nejnovější alarm (Alarm 1)."""

    _attr_translation_key = "last_alarm"
    _attr_icon = "mdi:alert-circle-outline"

    def __init__(self, hlidac) -> None:
        super().__init__(hlidac, "posledni_alarm")

    def _zaznam(self) -> dict | None:
        return self.hlidac.zaznamy[0] if self.hlidac.zaznamy else None

    @property
    def extra_state_attributes(self):
        if not (atributy := super().extra_state_attributes):
            return None
        porucha = self.hlidac.posledni_porucha()
        return {**atributy, "last_non_grid": popis(porucha) if porucha else None}


class StarsiAlarm(_AlarmSCasem):
    """Druhý, třetí… nejnovější alarm."""

    _attr_translation_key = "alarm_n"
    _attr_icon = "mdi:alert-circle-outline"

    def __init__(self, hlidac, poradi: int) -> None:
        super().__init__(hlidac, f"alarm_{poradi}")
        self._poradi = poradi
        self._attr_translation_placeholders = {"number": str(poradi)}

    def _zaznam(self) -> dict | None:
        z = self.hlidac.zaznamy
        return z[self._poradi - 1] if len(z) >= self._poradi else None


class PosledniPorucha(_AlarmSCasem):
    """Poslední alarm měniče nebo baterie, tedy ne od sítě."""

    _attr_translation_key = "last_fault"
    _attr_icon = "mdi:alert-octagon-outline"

    def __init__(self, hlidac) -> None:
        super().__init__(hlidac, "posledni_porucha")

    def _zaznam(self) -> dict | None:
        return self.hlidac.posledni_porucha()


class Alarmy24h(AlarmEntita, SensorEntity):
    _attr_translation_key = "alarms_24h"
    _attr_icon = "mdi:counter"
    _attr_state_class = SensorStateClass.MEASUREMENT

    def __init__(self, hlidac) -> None:
        super().__init__(hlidac, "alarmy_24h")

    @property
    def available(self) -> bool:
        return self.hlidac.nacteno is not None

    @property
    def native_value(self) -> int:
        return len(self.hlidac.za_24h())

    @property
    def extra_state_attributes(self):
        pocty = Counter(z["category"] for z in self.hlidac.za_24h())
        return {k: pocty.get(k, 0) for k in KATEGORIE}


class Historie(AlarmEntita, SensorEntity):
    """Stav = počet alarmů v paměti měniče, seznam je v atributu (neukládá se do databáze)."""

    _attr_translation_key = "history"
    _attr_icon = "mdi:history"
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _unrecorded_attributes = frozenset({"records", "last_read"})

    def __init__(self, hlidac) -> None:
        super().__init__(hlidac, "historie")

    @property
    def native_value(self):
        return len(self.hlidac.zaznamy) if self.hlidac.nacteno else None

    @property
    def extra_state_attributes(self):
        h = self.hlidac
        return {
            "last_read": h.nacteno.isoformat() if h.nacteno else None,
            "error": h.chyba,
            "format": h.format.klic if h.format else None,
            "records": [
                {
                    "time": z["time"].strftime("%Y-%m-%d %H:%M:%S"),
                    "end": z["end"].strftime("%Y-%m-%d %H:%M:%S") if z.get("end") else None,
                    "name": z["name"],
                    "category": z["category"],
                    "mode": z["mode"],
                    "code": z["code"],
                    "temperature": z.get("temperature"),
                }
                for z in h.zaznamy[:HISTORY_ATTR]
            ],
        }


class NaposledyNacteno(AlarmEntita, SensorEntity):
    """Čas posledního úspěšného čtení z měniče."""

    _attr_translation_key = "last_read"
    _attr_device_class = SensorDeviceClass.TIMESTAMP
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, hlidac) -> None:
        super().__init__(hlidac, "naposledy_nacteno")

    @property
    def native_value(self):
        return self.hlidac.nacteno
