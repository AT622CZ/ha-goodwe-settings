"""Příkazy pro panel. Všechny jen pro správce."""

from __future__ import annotations

from functools import wraps

import voluptuous as vol

from homeassistant.components import websocket_api
from homeassistant.core import HomeAssistant, callback

from .const import DOMAIN
from .dekoder import prehled
from .spravce import Chyba, Spravce


def _prikaz(fn):
    """Předá správce a chyby pošle panelu jako kód."""

    @wraps(fn)
    async def obal(hass: HomeAssistant, connection, msg: dict) -> None:
        spravce: Spravce | None = hass.data.get(DOMAIN)
        if spravce is None:
            connection.send_error(msg["id"], "not_loaded", "not_loaded")
            return
        try:
            connection.send_result(msg["id"], await fn(spravce, msg))
        except Chyba as err:
            connection.send_error(msg["id"], err.kod, err.kod)

    return websocket_api.require_admin(websocket_api.async_response(obal))


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/list"})
@_prikaz
async def ws_list(spravce: Spravce, msg: dict) -> dict:
    return spravce.seznam()


@websocket_api.websocket_command({
    vol.Required("type"): f"{DOMAIN}/data",
    vol.Exclusive("inverter", "zdroj"): str,
    vol.Exclusive("backup", "zdroj"): str,
    vol.Optional("language", default="en"): str,
})
@_prikaz
async def ws_data(spravce: Spravce, msg: dict) -> dict | None:
    z = spravce.zaznam(msg.get("inverter"), msg.get("backup"))
    if z is None:
        return None
    return {
        "name": z.get("nazev") or z["menic"], "inverter": z["menic"], "model": z["model"],
        "firmware": z["firmware"], "time": z["cas"], "registers": z["registry"],
        "groups": prehled({int(a): h for a, h in z["registry"].items()}, msg["language"].startswith("cs")),
    }


@websocket_api.websocket_command({
    vol.Required("type"): f"{DOMAIN}/read", vol.Required("inverter"): str,
})
@_prikaz
async def ws_read(spravce: Spravce, msg: dict) -> None:
    await spravce.async_cti(msg["inverter"])


@websocket_api.websocket_command({
    vol.Required("type"): f"{DOMAIN}/backup", vol.Required("inverter"): str,
    vol.Required("name"): vol.All(str, vol.Length(max=100)),
})
@_prikaz
async def ws_backup(spravce: Spravce, msg: dict) -> dict:
    return {"id": await spravce.async_uloz(msg["inverter"], msg["name"])}


@websocket_api.websocket_command({
    vol.Required("type"): f"{DOMAIN}/import",
    vol.Required("name"): vol.All(str, vol.Length(max=100)), vol.Required("data"): dict,
})
@_prikaz
async def ws_import(spravce: Spravce, msg: dict) -> dict:
    return {"id": await spravce.async_otevri(msg["name"], msg["data"])}


@websocket_api.websocket_command({
    vol.Required("type"): f"{DOMAIN}/delete_backup", vol.Required("backup"): str,
})
@_prikaz
async def ws_delete(spravce: Spravce, msg: dict) -> None:
    await spravce.async_smaz(msg["backup"])


@callback
def async_registruj(hass: HomeAssistant) -> None:
    for c in (ws_list, ws_data, ws_read, ws_backup, ws_import, ws_delete):
        websocket_api.async_register_command(hass, c)
