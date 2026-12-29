"""Historie alarmů z paměti měničů.

Zapisuje se jen výběr stránky historie: registr 47016, u ETC/BTC 55100, stejně jako v SolarGo.
Běží sama a na zámku panelu nezávisí.
"""

from __future__ import annotations

import json
import logging
from pathlib import Path

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import device_registry as dr, entity_registry as er

from .const import DOMAIN, GOODWE_DOMAIN, STARA_DOMENA
from .hlidac import Hlidac

_LOGGER = logging.getLogger(__name__)


def _nacti_kody() -> dict[str, list[str]]:
    return json.loads((Path(__file__).parent / "g3_codes.json").read_text("utf-8"))


async def async_priprav(hass: HomeAssistant, entry: ConfigEntry) -> list[Hlidac]:
    """Hlídači všech měničů; prázdné, dokud běží samostatná integrace alarmů."""
    stare = hass.config_entries.async_entries(STARA_DOMENA)
    if any(not e.disabled_by for e in stare):
        # obě by si na měniči přepínaly stránku historie a psaly do stejného souboru
        _LOGGER.warning(
            "The alarm history is now part of this integration. Disable the separate GoodWe alarms integration "
            "and reload this one, its entities will be taken over. Then you can delete it")
        return []
    for e in stare:
        _prevezmi(hass, e, entry)
    kody = await hass.async_add_executor_job(_nacti_kody)
    cesky = hass.config.language == "cs"
    hlidaci = [
        Hlidac(hass, ge.entry_id, ge.unique_id or ge.entry_id, ge.title, kody, cesky)
        for ge in hass.config_entries.async_entries(GOODWE_DOMAIN)
        if not ge.disabled_by
    ]
    for h in hlidaci:
        await h.async_nacti_ulozene()
    return hlidaci


@callback
def _prevezmi(hass: HomeAssistant, stara: ConfigEntry, nova: ConfigEntry) -> None:
    """Převede zařízení a entity vypnuté samostatné integrace; názvy, ID i historie zůstanou."""
    zarizeni, entity = dr.async_get(hass), er.async_get(hass)
    moje = dr.async_entries_for_config_entry(zarizeni, stara.entry_id)
    for d in moje:
        zarizeni.async_update_device(
            d.id, add_config_entry_id=nova.entry_id, disabled_by=None,
            new_identifiers={(DOMAIN, i[1]) if i[0] == STARA_DOMENA else i for i in d.identifiers})
    for e in er.async_entries_for_config_entry(entity, stara.entry_id):
        entity.async_update_entity_platform(e.entity_id, DOMAIN, new_config_entry_id=nova.entry_id)
    for d in moje:
        zarizeni.async_update_device(d.id, remove_config_entry_id=stara.entry_id)
