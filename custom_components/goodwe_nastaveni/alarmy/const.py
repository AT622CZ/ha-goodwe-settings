"""Konstanty historie alarmů."""

from datetime import timedelta

DOMAIN = "goodwe_nastaveni"
STARA_DOMENA = "goodwe_alarmy"        # dřívější samostatná integrace; její jméno zůstalo i uloženým datům
GOODWE_DOMAIN = "goodwe"

TICK = timedelta(seconds=60)        # kontrola změny aktuální chyby (jen z paměti HA)
REFRESH = timedelta(hours=1)        # pravidelné čtení nejnovější stránky
RETRY = timedelta(minutes=5)        # opakování po neúspěchu
UNSUPPORTED_RETRY = timedelta(hours=24)

REG_PAGE = 47016                    # Error Log Read Page (jediný registr, do kterého se zapisuje, kromě ETC/BTC)
PAGES = 64                          # kruhová paměť 64 stránek po 8 záznamech
MAX_RECORDS = PAGES * 8

# ETC/BTC (50–100 kW): historie jako text, vybírá se číslem záznamu
ETC_MODELY = ("ETC", "BTC", "BTN")  # kód modelu v sériovém čísle
REG_ETC_CISLO = 55100               # od kterého záznamu číst (zapisuje se jen u ETC/BTC)
REG_ETC_STAV = 55101                # počet záznamů, číslo nejnovějšího
REG_ETC_TEXT = 55103                # 240 bajtů textu
ETC_PLNO = 1000                     # tolik záznamů měnič drží
ETC_PO_NULE = 65000                 # číslo, které v plné paměti předchází jedničce
HISTORY_ATTR = 200                  # kolik záznamů dát do atributu pro tabulku
POSLEDNICH = 5                      # kolik posledních alarmů má vlastní senzor

KAT_PORUCHA = "fault"
KAT_BATERIE = "battery"
KAT_SIT = "grid"
KAT_INFO = "info"
KATEGORIE = [KAT_PORUCHA, KAT_BATERIE, KAT_SIT, KAT_INFO]   # podle závažnosti
