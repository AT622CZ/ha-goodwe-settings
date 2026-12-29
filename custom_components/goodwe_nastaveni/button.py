"""Tlačítko pro nové načtení celé historie."""

from homeassistant.components.button import ButtonEntity
from homeassistant.const import EntityCategory
from homeassistant.exceptions import HomeAssistantError

from .alarmy.entita import AlarmEntita


async def async_setup_entry(hass, entry, async_add_entities) -> None:
    async_add_entities(NacistHistorii(h) for h in entry.runtime_data)


class NacistHistorii(AlarmEntita, ButtonEntity):
    _attr_translation_key = "read_history"
    _attr_icon = "mdi:database-refresh"
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, hlidac) -> None:
        super().__init__(hlidac, "nacist_historii")

    async def async_press(self) -> None:
        await self.hlidac.async_obnov(vse=True)
        if self.hlidac.chyba:
            raise HomeAssistantError(self.hlidac.chyba)
