"""Příkazy pro panel. Všechny jen pro správce."""

from __future__ import annotations

from functools import wraps

import voluptuous as vol

from homeassistant.components import websocket_api
from homeassistant.core import HomeAssistant, callback

from .alarmy.entita import popis
from .akce import HODINY, HODINY_NAZEV, PRIKAZY
from .const import DOMAIN
from .dekoder import prehled, zmena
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
            connection.send_result(msg["id"], await fn(spravce, {**msg, "kdo": connection.user.name or "?"}))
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
    cesky, regs = msg["language"].startswith("cs"), {int(a): h for a, h in z["registry"].items()}
    skupiny = prehled(regs, cesky, spravce.popisy_baterii(regs, cesky))
    nepresly = spravce.nepresly(msg["inverter"]) if "inverter" in msg else ()
    for p in (p for s in skupiny for c in s["parts"] for p in c["items"]):
        p["refused"] = p["adr"] in nepresly
    return {
        "name": z.get("nazev") or z["menic"], "inverter": z["menic"], "model": z["model"],
        "firmware": z["firmware"], "time": z["cas"], "registers": z["registry"],
        "groups": skupiny,
        "commands": [
            {"id": k, "name": p.nazev[not cesky], "note": p.popis[not cesky], "warn": p.varovani}
            for k, p in PRIKAZY.items()
        ] if "inverter" in msg else [],
        "unlocked": spravce.zapisy.zbyva(msg["inverter"]) if "inverter" in msg else 0,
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


@websocket_api.websocket_command({
    vol.Required("type"): f"{DOMAIN}/unlock", vol.Required("inverter"): str, vol.Required("unlock"): bool,
})
@_prikaz
async def ws_unlock(spravce: Spravce, msg: dict) -> None:
    if msg["unlock"]:
        await spravce.zapisy.async_odemkni(msg["inverter"])
    else:
        spravce.zapisy.zamkni(msg["inverter"])


@websocket_api.websocket_command({
    vol.Required("type"): f"{DOMAIN}/write", vol.Required("inverter"): str, vol.Required("item"): str,
    vol.Required("value"): vol.Any(int, float, dict, None), vol.Required("seen"): [int],
})
@_prikaz
async def ws_write(spravce: Spravce, msg: dict) -> dict:
    return await spravce.zapisy.async_nastav(msg["inverter"], msg["item"], msg["value"], msg["seen"], msg["kdo"])


@websocket_api.websocket_command({
    vol.Required("type"): f"{DOMAIN}/history", vol.Required("inverter"): str,
    vol.Optional("language", default="en"): str,
})
@_prikaz
async def ws_history(spravce: Spravce, msg: dict) -> list[dict]:
    j = 0 if msg["language"].startswith("cs") else 1
    prikazy = {k: p.nazev[j] for k, p in PRIKAZY.items()} | {HODINY: HODINY_NAZEV[j]}
    return [
        {k: z[k] for k in ("id", "time", "kind", "user", "result")} | {"command": prikazy.get(z.get("command")), "changes": [
            r for x in z["changes"] if x["new"] is not None for r in zmena(x["adr"], x["old"], x["new"], j)
        ]} for z in reversed(spravce.historie(msg["inverter"]))
    ]


@websocket_api.websocket_command({
    vol.Required("type"): f"{DOMAIN}/undo", vol.Required("inverter"): str, vol.Required("change"): str,
})
@_prikaz
async def ws_undo(spravce: Spravce, msg: dict) -> dict:
    return await spravce.zapisy.async_vrat(msg["inverter"], msg["change"], msg["kdo"])


@websocket_api.websocket_command({
    vol.Required("type"): f"{DOMAIN}/command", vol.Required("inverter"): str, vol.Required("command"): str,
})
@_prikaz
async def ws_command(spravce: Spravce, msg: dict) -> dict:
    return await spravce.zapisy.async_prikaz(msg["inverter"], msg["command"], msg["kdo"])


@websocket_api.websocket_command({
    vol.Required("type"): f"{DOMAIN}/apply", vol.Required("inverter"): str, vol.Required("backup"): str,
    vol.Required("items"): {str: [int]},
})
@_prikaz
async def ws_apply(spravce: Spravce, msg: dict) -> dict:
    return await spravce.zapisy.async_prenes(msg["inverter"], msg["backup"], msg["items"], msg["kdo"])


@websocket_api.websocket_command({
    vol.Required("type"): f"{DOMAIN}/battery_list", vol.Required("inverter"): str,
})
@_prikaz
async def ws_battery_list(spravce: Spravce, msg: dict) -> dict:
    return spravce.zapisy.baterie(msg["inverter"])


@websocket_api.websocket_command({
    vol.Required("type"): f"{DOMAIN}/battery_select", vol.Required("inverter"): str, vol.Required("input"): int,
    vol.Required("maker"): vol.Any(int, None), vol.Required("series"): vol.Any(int, None),
})
@_prikaz
async def ws_battery_select(spravce: Spravce, msg: dict) -> dict:
    return await spravce.zapisy.async_vyber_baterii(
        msg["inverter"], msg["input"], msg["maker"], msg["series"], msg["kdo"])


@websocket_api.websocket_command({
    vol.Required("type"): f"{DOMAIN}/battery_confirm", vol.Required("inverter"): str,
    vol.Required("change"): str, vol.Required("variant"): int,
})
@_prikaz
async def ws_battery_confirm(spravce: Spravce, msg: dict) -> dict:
    return await spravce.zapisy.async_potvrd_baterii(msg["inverter"], msg["change"], msg["variant"])


@websocket_api.websocket_command({
    vol.Required("type"): f"{DOMAIN}/alarms", vol.Required("inverter"): str, vol.Optional("read", default=False): bool,
})
@_prikaz
async def ws_alarms(spravce: Spravce, msg: dict) -> dict:
    """Historie alarmů z paměti HA; read=True se nejdřív zeptá měniče na nové."""
    h = next((h for h in spravce.hlidaci if h.goodwe_id == msg["inverter"]), None)
    if h is None:
        raise Chyba("no_alarms")
    if msg["read"]:
        await h.async_obnov()
    return {
        "read": h.nacteno.isoformat() if h.nacteno else None, "error": h.chyba, "day": len(h.za_24h()),
        "records": [popis(z) for z in h.zaznamy],
    }


@callback
def async_registruj(hass: HomeAssistant) -> None:
    for c in (
        ws_list, ws_data, ws_read, ws_backup, ws_import, ws_delete, ws_unlock, ws_write, ws_history, ws_undo,
        ws_command, ws_apply, ws_alarms,
        ws_battery_list, ws_battery_select, ws_battery_confirm,
    ):
        websocket_api.async_register_command(hass, c)
