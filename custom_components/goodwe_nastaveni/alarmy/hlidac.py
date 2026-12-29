"""Čtení a hlídání historie alarmů jednoho měniče."""

from __future__ import annotations

import asyncio
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
import logging

from goodwe import InverterError
from goodwe.exceptions import RequestRejectedException

from homeassistant.config_entries import ConfigEntry, ConfigEntryState
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.event import async_track_time_interval
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .const import (
    DOMAIN, ETC_MODELY, ETC_PLNO, ETC_PO_NULE, KAT_INFO, KAT_SIT, MAX_RECORDS, PAGES, REFRESH,
    REG_ETC_CISLO, REG_ETC_STAV, REG_PAGE, RETRY, STARA_DOMENA, TICK, UNSUPPORTED_RETRY,
)
from .dekoder import (
    ETC, ETU, FORMATY, G3, Format, cislo_etc, dekoduj, radky_etc, rozdel_kruh, stranka,
)

_LOGGER = logging.getLogger(__name__)


class Nedostupny(Exception):
    """GoodWe integrace teď s měničem nemluví."""


class Hlidac:
    """Drží historii jednoho měniče a pozná nové záznamy."""

    def __init__(self, hass: HomeAssistant, goodwe_id: str, seriove: str, nazev: str, kody: dict, cesky: bool) -> None:
        self.hass = hass
        self.goodwe_id = goodwe_id
        self.seriove = seriove
        self.nazev = nazev
        self._kody = kody
        self.cesky = cesky
        self._store: Store = Store(hass, 1, f"{STARA_DOMENA}.{seriove}")
        self._zamek = asyncio.Lock()
        self._posluchaci: list[Callable[[], None]] = []
        self._na_nove: list[Callable[[list[dict]], None]] = []
        self._surove: list[bytes] = []         # od nejnovějšího
        self.zaznamy: list[dict] = []          # dekódované, bez zpráv o konci
        self.format: Format | None = None
        self.nacteno: datetime | None = None   # poslední úspěšné čtení
        self.chyba: str | None = None
        self._dalsi = dt_util.utcnow()
        self._posledni_chyba: object = None
        self.device_info = DeviceInfo(
            identifiers={(DOMAIN, seriove)},
            name=f"{nazev} alarmy" if cesky else f"{nazev} alarms",
            manufacturer="GoodWe",
            serial_number=seriove,
        )

    # --- uložená data -------------------------------------------------------

    async def async_nacti_ulozene(self) -> None:
        if data := await self._store.async_load():
            data = {"records": data.get("zaznamy", []), "last_read": data.get("nacteno"), **data}
            self.format = FORMATY.get(data.get("format"))
            if self.format:
                self._nastav([bytes.fromhex(x) for x in data["records"]])
                if data.get("last_read"):
                    self.nacteno = dt_util.parse_datetime(data["last_read"])

    def _nastav(self, surove: list[bytes]) -> None:
        self._surove = surove[:MAX_RECORDS]
        self.zaznamy = self._zpracuj(self._surove)

    def _zpracuj(self, surove: list[bytes]) -> list[dict]:
        """Dekóduje záznamy (od nejnovějšího) a vynechá zprávy s kódem 0.

        Kód 0 znamená, že chyba daného typu skončila; SolarGo ho nezobrazuje.
        Použije se jen jako čas konce předchozí chyby.
        """
        vysledek: list[dict] = []
        konec: dict[int, datetime | None] = {}
        for z in surove:
            d = self._dekoduj(z)
            typ = z[8] if self.format is ETU else None
            if self.format is ETU and z[4:8] == bytes(4):
                konec[typ] = d["time"]
                continue
            if self.format is ETU:
                d["end"] = konec.pop(typ, None)
            vysledek.append(d)
        return vysledek

    def _dekoduj(self, z: bytes) -> dict:
        d = dekoduj(self.format, z, self._kody, self.cesky)
        # měnič ukládá místní čas, jako by to bylo UTC
        d["time"] = datetime.fromtimestamp(d["time"], UTC).replace(
            tzinfo=dt_util.get_default_time_zone()
        )
        return d

    # --- posluchači ---------------------------------------------------------

    @callback
    def pridej_posluchace(self, cb: Callable[[], None]) -> Callable[[], None]:
        self._posluchaci.append(cb)
        return lambda: self._posluchaci.remove(cb)

    @callback
    def pridej_na_nove(self, cb: Callable[[list[dict]], None]) -> Callable[[], None]:
        self._na_nove.append(cb)
        return lambda: self._na_nove.remove(cb)

    @callback
    def _oznam(self) -> None:
        for cb in list(self._posluchaci):
            cb()

    # --- plánování ----------------------------------------------------------

    @callback
    def async_start(self, entry: ConfigEntry) -> None:
        async def tik(_now=None) -> None:
            chyba = self._aktualni_chyba()
            if chyba is not None and chyba != self._posledni_chyba:
                if self._posledni_chyba is not None:
                    self._dalsi = dt_util.utcnow()
                self._posledni_chyba = chyba
            if dt_util.utcnow() >= self._dalsi and not self._zamek.locked():
                await self.async_obnov()
            else:
                self._oznam()   # přepočet „za 24 h“

        entry.async_on_unload(
            async_track_time_interval(self.hass, tik, TICK, cancel_on_shutdown=True)
        )
        entry.async_create_background_task(self.hass, tik(), f"{DOMAIN} {self.nazev}")

    def _goodwe(self):
        ge = self.hass.config_entries.async_get_entry(self.goodwe_id)
        if ge is None or ge.state is not ConfigEntryState.LOADED:
            raise Nedostupny("GoodWe integration is not connected to the inverter")
        return ge.runtime_data

    def _aktualni_chyba(self):
        try:
            return (self._goodwe().coordinator.data or {}).get("error_codes")
        except (Nedostupny, AttributeError):
            return None

    # --- čtení --------------------------------------------------------------

    async def async_obnov(self, vse: bool = False) -> None:
        """Dočte nové záznamy; vse=True načte celou paměť znovu."""
        async with self._zamek:
            try:
                prvni = not self._surove and self.nacteno is None
                nove = await self._precti([] if vse else self._surove)
            except RequestRejectedException as ex:
                self.chyba = f"Alarm history not supported by the inverter ({ex})"
                self._dalsi = dt_util.utcnow() + UNSUPPORTED_RETRY
                _LOGGER.warning("%s: %s", self.nazev, self.chyba)
            except (InverterError, Nedostupny, ValueError, AttributeError) as ex:
                self.chyba = str(ex) or type(ex).__name__
                self._dalsi = dt_util.utcnow() + RETRY
                _LOGGER.debug("%s: reading alarm history failed: %s", self.nazev, self.chyba)
            else:
                zname = set(self._surove)
                pribylo = [z for z in nove if z not in zname]
                self._nastav(nove if vse else nove + self._surove)
                self.chyba = None
                self.nacteno = dt_util.utcnow()
                self._dalsi = self.nacteno + REFRESH
                await self._store.async_save(
                    {
                        "format": self.format.klic,
                        "last_read": self.nacteno.isoformat(),
                        "records": [z.hex() for z in self._surove],
                    }
                )
                dekodovane = self._zpracuj(pribylo)
                if dekodovane and not prvni:
                    for cb in list(self._na_nove):
                        cb(dekodovane)
        self._oznam()

    async def _registry(self, registr: int, pocet: int) -> bytes:
        inverter = self._goodwe().inverter
        odpoved = await inverter._read_from_socket(  # noqa: SLF001
            inverter._read_command(registr, pocet)  # noqa: SLF001
        )
        return odpoved.response_data()

    async def _blok(self, fmt: Format) -> tuple[int, list[bytes]]:
        """Přečte právě vybranou stránku; při poškozených datech to zkusí znovu."""
        for pokus in range(3):
            data = await self._registry(fmt.registr, fmt.pocet)
            try:
                return stranka(fmt, data)
            except ValueError:
                if pokus == 2:
                    raise
                await asyncio.sleep(0.5)
        raise AssertionError

    async def _zjisti_format(self) -> tuple[Format, int]:
        if self.format:
            return self.format, (await self._blok(self.format))[0]
        try:
            index, _ = await self._blok(G3)
            self.format = G3
        except RequestRejectedException:
            index, _ = await self._blok(ETU)
            self.format = ETU
        return self.format, index

    async def _precti(self, zname_list: list[bytes]) -> list[bytes]:
        """Jde od nejnovější stránky dozadu, dokud nenarazí na známý záznam."""
        if self._je_etc():
            self.format = ETC
            return await self._precti_etc(zname_list)
        fmt, index = await self._zjisti_format()
        zname = set(zname_list)
        nove: list[bytes] = []
        videne: set[bytes] = set()
        stare: list[bytes] = []
        index = min(max(index, 0), PAGES - 1)
        for krok in range(PAGES):
            cislo = (index - krok) % PAGES
            try:
                await self._goodwe().inverter.write_setting(f"modbus-{REG_PAGE}", cislo)
                await asyncio.sleep(0.2)
                _, zaznamy = await self._blok(fmt)
            except RequestRejectedException:
                if krok == 0:
                    raise
                break
            if krok and zaznamy and all(z in videne for z in zaznamy):
                # měnič ještě vydal předchozí stránku
                await asyncio.sleep(0.8)
                _, zaznamy = await self._blok(fmt)
            if krok == 0:
                # po přetočení paměti jsou za nejnovějším záznamem ještě ty nejstarší
                zaznamy, stare = rozdel_kruh(zaznamy)
            pridat = [z for z in zaznamy if z not in videne and z not in zname]
            nove += pridat
            videne.update(zaznamy)
            # nejnovější stránka může být ještě prázdná, teprve další prázdná je konec
            if (not zaznamy and krok) or (zaznamy and not pridat):
                break
            if any(z in zname for z in zaznamy):
                break
            await asyncio.sleep(0.2)
        return nove + [z for z in stare if z not in zname]

    def _je_etc(self) -> bool:
        sn = getattr(self._goodwe().inverter, "serial_number", None) or self.seriove
        return any(kod in sn for kod in ETC_MODELY)

    async def _precti_etc(self, zname_list: list[bytes]) -> list[bytes]:
        """ETC/BTC: text od zadaného čísla záznamu ke starším, několik řádků najednou."""
        stav = await self._registry(REG_ETC_STAV, 2)
        if len(stav) != 4:
            raise ValueError(f"Čekal jsem 4 bajty, přišlo {len(stav)}")
        celkem, cislo = int.from_bytes(stav[:2], "big"), int.from_bytes(stav[2:], "big")
        zname = set(zname_list)
        nove: list[bytes] = []
        videne: set[bytes] = set()
        if not celkem:
            return nove
        while len(videne) < min(celkem, MAX_RECORDS):
            await self._goodwe().inverter.write_setting(f"modbus-{REG_ETC_CISLO}", cislo)
            await asyncio.sleep(0.2)
            data = await self._registry(ETC.registr, ETC.pocet)
            radky = radky_etc(data)
            if not radky or cislo_etc(radky[0]) != cislo:
                # měnič ještě vydal předchozí text
                await asyncio.sleep(0.8)
                data = await self._registry(ETC.registr, ETC.pocet)
                radky = radky_etc(data)
            if not radky and not videne and celkem > 1:
                raise ValueError(f"Nečitelná historie ETC: {data[:80]!r}")
            pridat = [z for z in radky if z not in videne]
            if not pridat:
                break
            videne.update(pridat)
            nove += [z for z in pridat if z not in zname]
            if any(z in zname for z in pridat):
                break
            cislo = cislo_etc(pridat[-1]) - 1
            if cislo <= 0:
                if celkem < ETC_PLNO:
                    break
                cislo = ETC_PO_NULE
            await asyncio.sleep(0.2)
        return nove

    # --- souhrny pro entity -------------------------------------------------

    def posledni_porucha(self) -> dict | None:
        """Nejnovější alarm, který nebyl od sítě ani informační."""
        return next((z for z in self.zaznamy if z["category"] not in (KAT_SIT, KAT_INFO)), None)

    def za_24h(self) -> list[dict]:
        od = dt_util.now() - timedelta(hours=24)
        return [z for z in self.zaznamy if z["time"] >= od]
