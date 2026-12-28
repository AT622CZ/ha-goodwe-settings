"""Čtení nastavení z měničů a ukládání záloh. Do měniče se nic nezapisuje."""

from __future__ import annotations

import asyncio
import logging
import uuid

from goodwe import InverterError
from goodwe.exceptions import RequestRejectedException
from goodwe.model import ET_MODEL_TAGS, is_745_platform, is_753_platform

from homeassistant.config_entries import ConfigEntry, ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .const import DOMAIN, GOODWE_DOMAIN, MAX_REGISTRU, MAX_ZALOH, PAUZA, REG_KONTROLA, VERZE
from .katalog import BLOKY_205, BLOKY_745

_LOGGER = logging.getLogger(__name__)


class Chyba(Exception):
    """Srozumitelná chyba pro panel; `kod` se překládá v panelu."""

    def __init__(self, kod: str) -> None:
        super().__init__(kod)
        self.kod = kod


def bloky(inv) -> list[tuple[int, int]] | None:
    """Které bloky měniči poslat; None = tuhle řadu neumíme."""
    if is_745_platform(inv) or is_753_platform(inv):
        return BLOKY_745
    if any(t in inv.serial_number for t in ET_MODEL_TAGS):
        return BLOKY_205
    return None


def _firmware(inv) -> str:
    return str(getattr(inv, "firmware", "") or "")


class Spravce:
    """Poslední načtené hodnoty měničů a uložené zálohy.

    Uložená podoba: {"cteni": {unique_id: záznam}, "zalohy": {id: záznam}, "mlci": {unique_id: {...}}}
    """

    def __init__(self, hass: HomeAssistant) -> None:
        self.hass = hass
        self._store: Store = Store(hass, 1, DOMAIN)
        self._zamky: dict[str, asyncio.Lock] = {}
        self.data: dict = {"cteni": {}, "zalohy": {}, "mlci": {}}

    async def async_nacti_ulozene(self) -> None:
        if d := await self._store.async_load():
            self.data.update(d)

    # --- měniče -------------------------------------------------------------

    def _entry(self, entry_id: str) -> ConfigEntry:
        e = self.hass.config_entries.async_get_entry(entry_id)
        if e is None or e.domain != GOODWE_DOMAIN:
            raise Chyba("not_found")
        return e

    @staticmethod
    def _klic(e: ConfigEntry) -> str:
        return e.unique_id or e.entry_id

    @staticmethod
    def _menic(e: ConfigEntry):
        if e.state is not ConfigEntryState.LOADED:
            return None
        return getattr(getattr(e, "runtime_data", None), "inverter", None)

    def seznam(self) -> dict:
        menice = []
        for e in self.hass.config_entries.async_entries(GOODWE_DOMAIN):
            if e.disabled_by:
                continue
            inv, c = self._menic(e), self.data["cteni"].get(self._klic(e))
            menice.append({
                "id": e.entry_id, "name": e.title, "available": inv is not None,
                "supported": inv is None or bloky(inv) is not None,
                "model": getattr(inv, "model_name", None) or (c or {}).get("model"),
                "firmware": (_firmware(inv) if inv else "") or (c or {}).get("firmware"),
                "read": (c or {}).get("cas"),
            })
        zalohy = [
            {"id": k, "name": z["nazev"], "inverter": z["menic"], "time": z["cas"],
             "template": z.get("sablona", False)}
            for k, z in self.data["zalohy"].items()
        ]
        return {"inverters": menice, "backups": sorted(zalohy, key=lambda z: z["time"], reverse=True)}

    async def async_cti(self, entry_id: str) -> None:
        """Přečte celé nastavení; při výpadku nechá předchozí hodnoty."""
        e = self._entry(entry_id)
        klic = self._klic(e)
        zamek = self._zamky.setdefault(klic, asyncio.Lock())
        if zamek.locked():     # už se čte, jen se počká na výsledek
            async with zamek:
                return
        async with zamek:
            inv = self._menic(e)
            if inv is None:
                raise Chyba("unavailable")
            plan = bloky(inv)
            if plan is None:
                raise Chyba("unsupported")
            fw = _firmware(inv)
            m = self.data["mlci"].get(klic)
            plati = m and m["firmware"] == fw and m.get("verze") == VERZE
            mlci = {tuple(b) for b in m["bloky"]} if plati else set()
            minule = self.data["cteni"].get(klic, {}).get("registry", {})
            regs: dict[str, int] = {}
            for adr, pocet in plan:
                if (adr, pocet) in mlci:
                    continue
                try:
                    b = await self._blok_nebo_ticho(inv, adr, pocet)
                except RequestRejectedException:
                    continue
                if b is None:
                    _LOGGER.debug("%s: blok %d/%d bez odpovědi", e.title, adr, pocet)
                    # Mlčet na neznámý registr umí jen starší platforma. Jinak, nebo když blok
                    # minule odpověděl, je to výpadek a neúplné nastavení se nesmí uložit.
                    if plan is not BLOKY_205 or str(adr) in minule:
                        raise Chyba("no_response")
                    mlci.add((adr, pocet))
                    self.data["mlci"][klic] = {
                        "firmware": fw, "verze": VERZE, "bloky": sorted(map(list, mlci))}
                    await self._store.async_save(self.data)
                    continue
                for i in range(pocet):
                    regs[str(adr + i)] = int.from_bytes(b[2 * i:2 * i + 2], "big")
                await asyncio.sleep(PAUZA)
            if not regs:
                raise Chyba("no_response")
            self.data["cteni"][klic] = {
                "menic": e.title, "model": getattr(inv, "model_name", None), "firmware": fw,
                "cas": dt_util.utcnow().isoformat(), "registry": regs,
            }
            await self._store.async_save(self.data)

    async def _blok_nebo_ticho(self, inv, adr: int, pocet: int) -> bytes | None:
        """None, když měnič na blok mlčí i napodruhé, ale jinak odpovídá."""
        for _ in range(2):
            try:
                return await self._blok(inv, adr, pocet)
            except RequestRejectedException:
                raise
            except InverterError:
                try:
                    await self._blok(inv, REG_KONTROLA, 1)
                except RequestRejectedException:
                    raise Chyba("no_response") from None
                except InverterError as err:
                    raise Chyba("no_response") from err
        return None

    @staticmethod
    async def _blok(inv, adr: int, pocet: int) -> bytes:
        odpoved = await inv._read_from_socket(inv._read_command(adr, pocet))  # noqa: SLF001
        b = odpoved.response_data()
        if len(b) < 2 * pocet:
            raise RequestRejectedException("short response")
        return b

    # --- zálohy -------------------------------------------------------------

    def zaznam(self, inverter: str | None, backup: str | None) -> dict | None:
        """Uložené hodnoty měniče nebo zálohy; None, když se měnič ještě nečetl."""
        if backup:
            if backup not in self.data["zalohy"]:
                raise Chyba("not_found")
            return self.data["zalohy"][backup]
        return self.data["cteni"].get(self._klic(self._entry(inverter or "")))

    async def async_uloz(self, entry_id: str, nazev: str) -> str:
        z = self.zaznam(entry_id, None)
        if z is None:
            raise Chyba("not_read")
        if len(self.data["zalohy"]) >= MAX_ZALOH:
            raise Chyba("too_many")
        klic = uuid.uuid4().hex
        self.data["zalohy"][klic] = {**z, "nazev": nazev.strip() or z["menic"]}
        await self._store.async_save(self.data)
        return klic

    async def async_otevri(self, nazev: str, data: dict) -> str:
        """Uloží nastavení ze staženého souboru jako šablonu. Do měniče se nic neposílá."""
        try:
            regs = {str(int(a)): h for a, h in data["registers"].items()}
            ok = 0 < len(regs) <= MAX_REGISTRU and all(
                40000 <= int(a) < 60000 and type(h) is int and 0 <= h <= 0xFFFF for a, h in regs.items())
            cas = dt_util.parse_datetime(str(data["time"]))
        except (KeyError, TypeError, ValueError, AttributeError) as err:
            raise Chyba("bad_file") from err
        if not ok or cas is None:
            raise Chyba("bad_file")
        if len(self.data["zalohy"]) >= MAX_ZALOH:
            raise Chyba("too_many")

        def t(klic: str) -> str:
            h = data.get(klic)
            return h[:100] if isinstance(h, str) else ""

        klic = uuid.uuid4().hex
        self.data["zalohy"][klic] = {
            "menic": t("inverter"), "model": t("model") or None, "firmware": t("firmware"),
            "cas": dt_util.as_utc(cas).isoformat(), "registry": regs,
            "nazev": nazev.strip() or t("inverter") or t("model") or "?", "sablona": True,
        }
        await self._store.async_save(self.data)
        return klic

    async def async_smaz(self, backup: str) -> None:
        if self.data["zalohy"].pop(backup, None) is None:
            raise Chyba("not_found")
        await self._store.async_save(self.data)
