"""GoodWe nastavení – panel s kompletním nastavením měničů a historie jejich alarmů.

Doplněk k integraci GoodWe (mletenay). Používá její spojení s měničem, takže se
požadavky řadí za sebe. Nastavení mění jen to, co správce v panelu odemkne a potvrdí.
Alarmy viz složka alarmy.
"""

from __future__ import annotations

from pathlib import Path

from homeassistant.components import frontend, panel_custom
from homeassistant.components.http import StaticPathConfig
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.typing import ConfigType

from . import alarmy
from .const import DOMAIN, PANEL_URL, STATIC_URL, VERZE
from .spravce import Spravce
from .websocket import async_registruj
from .zapisy import Zapisovac

PLATFORMS = [Platform.SENSOR, Platform.EVENT, Platform.BUTTON]
CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    async_registruj(hass)
    await hass.http.async_register_static_paths(
        [StaticPathConfig(STATIC_URL, str(Path(__file__).parent / "panel"), False)]
    )
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    spravce = Spravce(hass)
    await spravce.async_nacti_ulozene()
    spravce.zapisy = Zapisovac(spravce)
    hass.data[DOMAIN] = spravce
    await panel_custom.async_register_panel(
        hass,
        frontend_url_path=PANEL_URL,
        webcomponent_name="goodwe-nastaveni-panel",
        sidebar_title="GoodWe nastavení" if hass.config.language == "cs" else "GoodWe settings",
        sidebar_icon="mdi:solar-power-variant",
        module_url=f"{STATIC_URL}/panel.js?v={VERZE}",
        require_admin=True,
    )
    entry.runtime_data = spravce.hlidaci = await alarmy.async_priprav(hass, entry)
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    for h in entry.runtime_data:
        h.async_start(entry)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    if not await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        return False
    frontend.async_remove_panel(hass, PANEL_URL)
    hass.data.pop(DOMAIN, None)
    return True
