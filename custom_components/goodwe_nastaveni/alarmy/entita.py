"""Společný základ entit."""

from homeassistant.helpers.entity import Entity
from homeassistant.util import dt as dt_util

from .hlidac import Hlidac


class AlarmEntita(Entity):
    _attr_has_entity_name = True
    _attr_should_poll = False

    def __init__(self, hlidac: Hlidac, klic: str) -> None:
        self.hlidac = hlidac
        self._attr_unique_id = f"{hlidac.seriove}_{klic}"
        self._attr_device_info = hlidac.device_info

    async def async_added_to_hass(self) -> None:
        self.async_on_remove(self.hlidac.pridej_posluchace(self.async_write_ha_state))


def radek(z: dict | None, cesky: bool) -> str:
    """Čas a název alarmu jako stav senzoru."""
    if z is None:
        return "Žádný" if cesky else "None"
    cas = z["time"]
    if not cesky:
        text = cas.strftime("%Y-%m-%d %H:%M")
    else:
        rok = "" if cas.year == dt_util.now().year else f" {cas.year}"
        text = f"{cas.day}. {cas.month}.{rok} {cas:%H:%M}"
    return f"{text} {z['name']}"[:255]


def popis(z: dict) -> dict:
    """Záznam pro atributy."""
    d = {**z, "time": z["time"].isoformat()}
    if z.get("end"):
        d["end"] = z["end"].isoformat()
    return d
