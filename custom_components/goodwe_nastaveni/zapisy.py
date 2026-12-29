"""Zápis do měniče. Jediné místo v integraci, které něco zapisuje.

Pravidla: zápis musí být odemčený; mění se jen to, co se od zobrazení nezměnilo; po zápisu
se hodnota přečte zpět; každá změna je v historii ještě předtím, než do měniče odejde.
"""

from __future__ import annotations

import asyncio
import logging
import time
import uuid

from goodwe import InverterError
from goodwe.exceptions import RequestRejectedException

from homeassistant.util import dt as dt_util

from . import baterie as B
from .const import (
    BMS_PAUZA, BMS_POKUSY, MAX_HISTORIE, ODEMCENO_S, OVERENI_PAUZA, OVERENI_POKUSY,
)
from .dekoder import zakoduj
from .katalog import vsechny
from .pravidla import ZAKAZANE
from .spravce import Chyba, Spravce

_LOGGER = logging.getLogger(__name__)
_POLOZKY = {p.klic: p for p in vsechny()}
Zapis = tuple[int, list[int]]


class Zapisovac:
    def __init__(self, spravce: Spravce) -> None:
        self.s = spravce
        self._odemceno: dict[str, float] = {}      # jen v paměti, po restartu je zamčeno

    # --- zámek --------------------------------------------------------------

    def zbyva(self, entry_id: str) -> int:
        return max(0, round(self._odemceno.get(entry_id, 0) - time.monotonic()))

    async def async_odemkni(self, entry_id: str) -> None:
        """Přečte aktuální stav, uloží ho jako zálohu a na čas povolí zápis."""
        await self.s.async_cti(entry_id)
        await self.s.async_uloz_automaticky(entry_id)
        self._odemceno[entry_id] = time.monotonic() + ODEMCENO_S

    def zamkni(self, entry_id: str) -> None:
        self._odemceno.pop(entry_id, None)

    def _over_zamek(self, entry_id: str) -> None:
        if not self.zbyva(entry_id):
            raise Chyba("locked")

    # --- jedno nastavení ----------------------------------------------------

    async def async_nastav(self, entry_id: str, klic: str, hodnota: float, videno: list[int], kdo: str) -> dict:
        self._over_zamek(entry_id)
        p = _POLOZKY.get(klic)
        nove = zakoduj(p, hodnota) if p else None
        if nove is None:
            raise Chyba("bad_value")
        async with self.s.zamek(entry_id):
            self._over_zamek(entry_id)              # mezitím mohl vypršet
            inv = self.s.menic(entry_id)
            stare = await self._cti(entry_id, inv, p.adr, p.pocet)
            if stare != videno:
                raise Chyba("changed")
            if stare == nove:
                return {"result": "same"}
            z = await self._zaloz(entry_id, "setting", kdo, [(p.adr, stare)])
            return await self._proved(entry_id, inv, z, [(p.adr, nove)])

    async def async_vrat(self, entry_id: str, idzaznamu: str, kdo: str) -> dict:
        """Vrátí hodnoty, které platily před vybranou změnou."""
        self._over_zamek(entry_id)
        puvodni = self._zaznam(entry_id, idzaznamu)
        async with self.s.zamek(entry_id):
            self._over_zamek(entry_id)
            inv = self.s.menic(entry_id)
            ted = [(z["adr"], await self._cti(entry_id, inv, z["adr"], len(z["old"]))) for z in puvodni["changes"]]
            # Nevrací se nic, co mezitím změnil někdo jiný. Baterie se vrací vždy celá:
            # její meze si po změně typu může upravit i sám měnič.
            for z, (_, hodnota) in zip(puvodni["changes"], ted, strict=True):
                if puvodni["kind"] != "battery" and z["new"] is not None and hodnota not in (z["new"], z["old"]):
                    raise Chyba("changed")
            zmeny = [(z["adr"], z["old"]) for z, (_, h) in zip(puvodni["changes"], ted, strict=True) if h != z["old"]]
            if not zmeny:
                return {"result": "same"}
            zn = await self._zaloz(entry_id, "undo", kdo, [t for t in ted if t[0] in dict(zmeny)])
            return await self._proved(entry_id, inv, zn, zmeny)

    # --- výběr baterie ------------------------------------------------------

    def baterie(self, entry_id: str) -> dict:
        """Seznam pro panel; u řad s omezenou nabídkou označí výrobce, které výrobce měniče nenabízí."""
        inv = self.s.menic(entry_id)
        omezeno = any(t in inv.serial_number for t in B.JEN_VYBRANE)
        return {
            "inputs": [i for i, v in B.VSTUPY.items() if str(v.index) in self.s.registry(entry_id)],
            "makers": [{
                "name": v["name"], "offered": v["ett"] or not omezeno, "series": v["series"],
            } for v in self.s.seznam_baterii(inv)],
        }

    async def async_vyber_baterii(
        self, entry_id: str, vstup: int, vyrobce: int | None, cislo: int | None, kdo: str,
    ) -> dict:
        """První krok: zapíše typ a počká, jestli se baterie ozve. Bez výrobce = bez baterie."""
        self._over_zamek(entry_id)
        async with self.s.zamek(entry_id):
            self._over_zamek(entry_id)
            inv = self.s.menic(entry_id)
            if vstup not in B.VSTUPY or str(B.VSTUPY[vstup].index) not in self.s.registry(entry_id):
                raise Chyba("bad_value")
            v = B.VSTUPY[vstup]
            if vyrobce is None:
                r, index, protokol = None, B.BEZ_INDEX, B.BEZ_PROTOKOL
            else:
                r = B.rada(self.s.seznam_baterii(inv), vyrobce, -1 if cislo is None else cislo)
                if r is None:
                    raise Chyba("bad_value")
                index, protokol = r["index"], r["protocol"]
            # celý původní stav vstupu, ať jde vrátit i to, co si měnič při změně typu přepíše sám
            stare = [(a, await self._cti(entry_id, inv, a, n)) for a, n in (
                (v.protokol, 1), (v.index, 1), (v.kapacita, 1), (v.meze, 7), (B.NOUZOVE, 2))]
            z = await self._zaloz(entry_id, "battery", kdo, stare)
            z["battery"] = {"input": vstup, "index": index, "protocol": protokol, "series": r, "modules": None}
            vysledek = await self._proved(entry_id, inv, z, B.zapisy_typu(vstup, index, protokol))
            if vysledek["result"] != "ok" or r is None:
                return {**vysledek, "bms": None, "modules": None, "variants": []}
            moduly = await self._cekej_na_bms(inv, v)
            z["battery"]["modules"] = moduly
            await self.s.async_uloz_data()
            return {**vysledek, "bms": moduly is not None, "modules": moduly,
                    "variants": [[i, x] for i, x in enumerate(r["variants"]) if x[1] == moduly]}

    async def async_potvrd_baterii(self, entry_id: str, idzaznamu: str, varianta: int) -> dict:
        """Druhý krok: zapíše meze vybrané varianty."""
        self._over_zamek(entry_id)
        z = self._zaznam(entry_id, idzaznamu)
        b = z.get("battery")
        if not b or not b["series"] or z["result"] != "ok" or b["modules"] is None:
            raise Chyba("bad_value")
        varianty = b["series"]["variants"]
        if not 0 <= varianta < len(varianty) or varianty[varianta][1] != b["modules"]:
            raise Chyba("bad_value")
        async with self.s.zamek(entry_id):
            self._over_zamek(entry_id)
            inv = self.s.menic(entry_id)
            for adr, hodnota in B.zapisy_typu(b["input"], b["index"], b["protocol"]):
                if await self._cti(entry_id, inv, adr, 1) != hodnota:
                    raise Chyba("changed")
            return await self._proved(entry_id, inv, z, B.zapisy_mezi(b["input"], varianty[varianta]))

    async def _cekej_na_bms(self, inv, v: B.Vstup) -> int | None:
        for _ in range(BMS_POKUSY):
            await asyncio.sleep(BMS_PAUZA)
            try:
                b = await self.s.blok(inv, v.bms, B.BMS_POCET)
            except InverterError:
                continue
            if int.from_bytes(b[:2], "big") == 1:
                return int.from_bytes(b[14:16], "big")
        return None

    # --- společné -----------------------------------------------------------

    def _zaznam(self, entry_id: str, idzaznamu: str) -> dict:
        for z in self.s.historie(entry_id):
            if z["id"] == idzaznamu:
                return z
        raise Chyba("not_found")

    async def _cti(self, entry_id: str, inv, adr: int, pocet: int) -> list[int]:
        """Čerstvá hodnota; rovnou opraví i to, co ukazuje panel."""
        try:
            b = await self.s.blok(inv, adr, pocet)
        except RequestRejectedException as err:
            raise Chyba("not_writable") from err
        except InverterError as err:
            raise Chyba("no_response") from err
        regs = [int.from_bytes(b[2 * i:2 * i + 2], "big") for i in range(pocet)]
        self.s.oprav(entry_id, adr, regs)
        return regs

    async def _zaloz(self, entry_id: str, druh: str, kdo: str, stare: list[Zapis]) -> dict:
        z = {"id": uuid.uuid4().hex, "time": dt_util.utcnow().isoformat(), "kind": druh, "user": kdo,
             "result": "sent", "changes": [{"adr": a, "old": h, "new": None} for a, h in stare]}
        historie = self.s.historie(entry_id)
        historie.append(z)
        del historie[:-MAX_HISTORIE]
        return z

    async def _proved(self, entry_id: str, inv, z: dict, zapisy: list[Zapis]) -> dict:
        """Zapíše hodnoty po řadě a každou ověří; při první potíži skončí."""
        podle_adr = {x["adr"]: x for x in z["changes"]}
        for adr, nove in zapisy:
            z["result"] = "sent"
            podle_adr[adr]["new"] = nove
            await self.s.async_uloz_data()         # do historie dřív než do měniče
            z["result"] = vysledek = await self._zapis(entry_id, inv, adr, nove)
            _LOGGER.info("Zápis do měniče: registr %d, %s -> %s: %s", adr, podle_adr[adr]["old"], nove, vysledek)
            if vysledek != "ok":
                break
        await self.s.async_uloz_data()
        return {"result": z["result"], "id": z["id"]}

    async def _zapis(self, entry_id: str, inv, adr: int, nove: list[int]) -> str:
        if any(a in ZAKAZANE for a in range(adr, adr + len(nove))):
            raise Chyba("not_writable")
        if len(nove) == 1:
            prikaz = inv._write_command(adr, nove[0])  # noqa: SLF001
        else:
            prikaz = inv._write_multi_command(adr, b"".join(x.to_bytes(2, "big") for x in nove))  # noqa: SLF001
        odmitnuto = False
        try:
            await inv._read_from_socket(prikaz)  # noqa: SLF001
        except RequestRejectedException:
            odmitnuto = True
        except InverterError:
            pass                                   # potvrzení se mohlo ztratit, rozhodne přečtení
        precteno = None
        for _ in range(OVERENI_POKUSY):
            await asyncio.sleep(OVERENI_PAUZA)
            try:
                precteno = await self._cti(entry_id, inv, adr, len(nove))
            except Chyba:
                continue
            if precteno == nove:
                return "ok"
        if precteno is None:
            return "unknown"
        return "rejected" if odmitnuto else "not_accepted"

