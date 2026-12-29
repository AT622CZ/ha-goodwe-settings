// Panel GoodWe nastavení: ukazuje, co mu pošle integrace, a posílá jí potvrzené změny.
const TXT = {
  cs: {
    title: "GoodWe nastavení", read: "Načíst z měniče", reading: "Načítám…", backup: "Uložit zálohu",
    download: "Uložit do souboru", open: "Otevřít ze souboru", templates: "Šablony ze souboru", del: "Smazat", search: "Hledat název nebo registr",
    show: "Zobrazit", compare: "Porovnat s", none: "ničím", current: "poslední načtení",
    unused: "I části, které měnič nepoužívá", diffs: "Jen rozdíly", inverters: "Měniče", backups: "Zálohy",
    register: "registr", range: "rozsah", never: "Z tohoto měniče se nastavení ještě nečetlo.",
    noInv: "V integraci GoodWe není žádný měnič.", nothing: "Nic neodpovídá.", readAt: "Načteno",
    askName: "Název zálohy", askDel: "Opravdu smazat", locked: "Zápis je zamčený, panel jen ukazuje hodnoty.",
    unlock: "Odemknout zápis", unlocking: "Čtu a zálohuji…", lock: "Zamknout", unlocked: "Zápis je odemčený ještě", min: "min",
    unlockAsk: "Přečte se celé nastavení, uloží se záloha a na 15 minut půjde měnit hodnoty. Každá změna se ještě potvrzuje zvlášť.",
    inverter: "Měnič", pick: "vyberte", change: "Změnit", now: "Teď", next: "Nově", cont: "Pokračovat", back: "Zpět", cancel: "Zrušit", close: "Zavřít", write: "Zapsat do měniče", writing: "Zapisuji a ověřuji…",
    failTitle: "Hodnota se nezměnila", nowIn: "V měniči je", refused: "poslední změnu měnič nepřijal", unsupported: "Měnič hlásí, že tuhle funkci neumí. Hodnotu možná přijme, ale nic neudělá.",
    unsupportedTag: "měnič hlásí, že to neumí", autoBackups: "Zálohy před zápisem", badNumber: "Zadejte číslo v povoleném rozsahu.",
    warn: {
      grid: "Ochrany a regulace sítě předepisuje provozovatel sítě. Špatná hodnota může měnič odpojit nebo porušit podmínky připojení.",
      country: "Změna země přepíše všechny ochrany sítě výchozími hodnotami předpisu a měnič se při ní může odpojit. Předpis určuje provozovatel sítě.",
      battery: "Špatné meze můžou baterii poškodit. Držte se údajů jejího výrobce.",
      backup: "Může se to dotknout zásuvek a spotřebičů na zálohovaném výstupu, i tím, že na chvíli zůstanou bez proudu.",
      ems: "Vzdálené řízení používají i automatizace. Můžou tuhle hodnotu hned zase přepsat.",
      load: "Spíná to kontakt měniče a s ním i to, co je na něj připojené.",
      mode: "Změna režimu vypne vzdálené řízení EMS a měnič při ní většinou smaže nastavené nabíjecí časy. Vrátit je jde z historie změn. Volba „ostrovní“ měnič odpojí od sítě.",
      island: "Měnič se odpojí od sítě, i když síť je. Bez nabité baterie zůstanou spotřebiče na zálohovaném výstupu bez proudu a nic se nedodává.",
      stop: "Měnič na chvíli přestane dodávat, nabíjet i vybíjet. Může se to dotknout i spotřebičů na zálohovaném výstupu.",
    },
    result: {
      ok: "Zapsáno a ověřeno.", same: "Měnič už tuhle hodnotu má, nic se nezapsalo.", rejected: "Měnič zápis odmítl, hodnota se nezměnila.",
      not_accepted: "Měnič zápis potvrdil, ale nechal si původní nebo jinou hodnotu.", unknown: "Po zápisu měnič neodpovídá, výsledek není jistý. Načtěte nastavení znovu.",
      sent: "Odesláno, výsledek není známý.", done: "Měnič příkaz přijal.", partial: "Část hodnot měnič nepřijal.",
    },
    history: "Historie změn", noHistory: "Zatím se nic neměnilo.", undo: "Vrátit", undoAsk: "Vrátit hodnoty, které platily před touto změnou?",
    kind: { setting: "změna", undo: "vrácení", battery: "výběr baterie", mode: "změna režimu", command: "příkaz", template: "přenos ze šablony" },
    commands: "Jednorázové příkazy", cmdLocked: "Pro příkazy odemkněte zápis.", run: "Provést", clockSet: "Nastavit podle Home Assistantu",
    clockAsk: "Zapíše do měniče aktuální čas z Home Assistantu.",
    transfer: "Přenést do měniče", pickAll: "Vybrat zobrazené", pickNone: "Zrušit výběr", picked: "vybráno", failed: "Nepřijato:",
    transferHint: "Zaškrtněte rozdíly, které se mají z pravého sloupce zapsat do měniče.", transferLocked: "Pro přenos rozdílů do měniče odemkněte zápis.",
    transferAsk: "Hodnoty se zapíšou jedna po druhé a každá se ověří. Jedna trvá asi dvě vteřiny.", transferNo: "nepřenáší se",
    sch: { kind: "Druh", on: "Zapnuto", start: "Od", end: "Do", days: "Dny", months: "Měsíce", power: "Výkon", soc: "Nabít do", socPeak: "Rezerva baterie",
      charge: "Nabíjet", discharge: "Vybíjet", dir: "Co dělat", limit: "Nejvyšší prodej do začátku", threshold: "Odběr, od kterého pomáhá baterie", del: "Smazat rozvrh", empty: "nenastaveno", bad: "Zkontrolujte časy (nesmí být stejné), dny, měsíce a výkon.",
      dayNames: ["Ne", "Po", "Út", "St", "Čt", "Pá", "So"], monthNames: ["1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "11", "12"] },
    bat: "Výběr baterie", batInput: "Baterie", batPick: "Vybrat baterii", maker: "Výrobce", series: "Řada", batNone: "Bez baterie",
    batLocked: "Pro výběr odemkněte zápis.", offered: "Pro tento měnič", notOffered: "Výrobce měniče pro tento typ nenabízí", unknownBat: "není v seznamu",
    batWarn: "Zapíše se typ baterie a měnič s ní na chvíli přeruší spojení. Vyberte přesně tu, která je připojená.",
    batWait: "Zapisuji typ a čekám, až se baterie ozve. Trvá to asi půl minuty…", batModel: "Model", modules: "modulů",
    batFound: "Baterie odpovídá, počet modulů:", batSilent: "Baterie se do půl minuty neozvala. Typ je zapsaný, meze ne. Zkontrolujte kabel a výběr, nebo vraťte původní baterii.",
    batNoVariant: "Baterie odpovídá, ale seznam pro tento počet modulů nemá hodnoty. Meze zůstaly beze změny.", batUndo: "Vrátit původní baterii",
    batCols: ["Kapacita", "Nabíjení", "Vybíjení", "Nejnižší nabití se sítí", "Nejnižší nabití v ostrovu"],
    tabs: { settings: "Nastavení", alarms: "Alarmy" }, alarmRead: "Načíst nové", alarmDay: "Za 24 hodin", alarmTotal: "v paměti měniče", alarmAll: "Vše", alarmNone: "Žádný alarm.",
    alarmEnd: "konec", alarmMode: "režim měniče:", alarmError: "Poslední čtení se nepovedlo:", cat: { fault: "Porucha", battery: "Baterie", grid: "Síť", info: "Informace" },
    missing: "nemá", noManual: "mimo manuál", onlyNoManual: "Jen mimo manuál", unusedTag: "nepoužívá se", count: "položek", same: "Žádné rozdíly.", diffCount: "rozdílů",
    err: {
      unavailable: "Integrace GoodWe teď s měničem nemluví.", unsupported: "Tuhle řadu měničů panel zatím neumí.",
      no_response: "Měnič neodpověděl. Zůstaly předchozí hodnoty.", not_read: "Nejdřív načtěte nastavení.",
      too_many: "Záloh je moc, nějakou smažte.", bad_file: "Tohle není soubor s nastavením z tohoto panelu.", locked: "Zápis je zamčený, odemkněte ho znovu.",
      old_panel: "Integrace se aktualizovala, otevřená je ale starší stránka. Zavři aplikaci úplně a otevři ji znovu.",
      changed: "Hodnota se mezitím v měniči změnila, nic se nezapsalo. Teď je vidět ta současná.", bad_value: "Tahle hodnota není povolená.", not_writable: "Tohle měnič zapsat neumí.", not_found: "Položka už neexistuje.", not_loaded: "Integrace není spuštěná.",
      no_alarms: "Alarmy tohoto měniče se nečtou. Po přidání měniče načti integraci znovu, samostatnou integraci alarmů vypni.",
    },
  },
  en: {
    title: "GoodWe settings", read: "Read from inverter", reading: "Reading…", backup: "Save backup",
    download: "Save to file", open: "Open from file", templates: "Templates from file", del: "Delete", search: "Search name or register",
    show: "Show", compare: "Compare with", none: "nothing", current: "last read",
    unused: "Include parts the inverter does not use", diffs: "Differences only", inverters: "Inverters", backups: "Backups",
    register: "register", range: "range", never: "The settings of this inverter have not been read yet.",
    noInv: "There is no inverter in the GoodWe integration.", nothing: "Nothing matches.", readAt: "Read",
    askName: "Backup name", askDel: "Really delete", locked: "Writing is locked, the panel only shows values.",
    unlock: "Unlock writing", unlocking: "Reading and backing up…", lock: "Lock", unlocked: "Writing is unlocked for another", min: "min",
    unlockAsk: "All settings will be read, a backup saved, and values can be changed for 15 minutes. Every change is still confirmed separately.",
    inverter: "Inverter", pick: "choose", change: "Change", now: "Now", next: "New", cont: "Continue", back: "Back", cancel: "Cancel", close: "Close", write: "Write to inverter", writing: "Writing and verifying…",
    failTitle: "The value did not change", nowIn: "The inverter has", refused: "the inverter did not take the last change", unsupported: "The inverter says it does not support this feature. It may accept the value but do nothing.",
    unsupportedTag: "not supported according to the inverter", autoBackups: "Backups before writing", badNumber: "Enter a number within the allowed range.",
    warn: {
      grid: "Grid protection and control are prescribed by the grid operator. A wrong value can disconnect the inverter or break the connection terms.",
      country: "Changing the country overwrites all grid protection with the defaults of that code and may disconnect the inverter. The grid operator decides which code applies.",
      battery: "Wrong limits can damage the battery. Follow the data of its manufacturer.",
      backup: "This can affect sockets and appliances on the backup output, including a short loss of power.",
      ems: "Automations use remote control too. They may overwrite this value right away.",
      load: "This switches a contact of the inverter and whatever is connected to it.",
      mode: "Changing the mode turns remote control (EMS) off and usually makes the inverter delete the charging schedules. They can be restored from the change history. The off-grid mode disconnects the inverter from the grid.",
      island: "The inverter disconnects from the grid even when the grid is present. Without a charged battery the backup output loses power and nothing is exported.",
      stop: "The inverter stops exporting, charging and discharging for a while. This can also affect appliances on the backup output.",
    },
    result: {
      ok: "Written and verified.", same: "The inverter already has this value, nothing was written.", rejected: "The inverter rejected the write, the value did not change.",
      not_accepted: "The inverter confirmed the write but kept the original or another value.", unknown: "The inverter does not answer after the write, the result is uncertain. Read the settings again.",
      sent: "Sent, result unknown.", done: "The inverter accepted the command.", partial: "The inverter did not take some of the values.",
    },
    history: "Change history", noHistory: "Nothing has been changed yet.", undo: "Undo", undoAsk: "Restore the values from before this change?",
    kind: { setting: "change", undo: "undo", battery: "battery selection", mode: "mode change", command: "command", template: "template transfer" },
    commands: "One-off commands", cmdLocked: "Unlock writing to run commands.", run: "Run", clockSet: "Set from Home Assistant",
    clockAsk: "Writes the current Home Assistant time to the inverter.",
    transfer: "Transfer to inverter", pickAll: "Select shown", pickNone: "Clear selection", picked: "selected", failed: "Not taken:",
    transferHint: "Tick the differences that should be written from the right column to the inverter.", transferLocked: "Unlock writing to transfer differences to the inverter.",
    transferAsk: "The values are written one by one and each is verified. One takes about two seconds.", transferNo: "not transferable",
    sch: { kind: "Kind", on: "Enabled", start: "From", end: "To", days: "Days", months: "Months", power: "Power", soc: "Charge up to", socPeak: "Battery reserve",
      charge: "Charge", discharge: "Discharge", dir: "Action", limit: "Maximum export until then", threshold: "Import threshold", del: "Delete schedule", empty: "not set", bad: "Check the times (they must differ), days, months and power.",
      dayNames: ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"], monthNames: ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"] },
    bat: "Battery selection", batInput: "Battery", batPick: "Select battery", maker: "Manufacturer", series: "Series", batNone: "No battery",
    batLocked: "Unlock writing to select.", offered: "For this inverter", notOffered: "Not offered by the vendor for this type", unknownBat: "not in the list",
    batWarn: "The battery type will be written and the inverter briefly loses contact with the battery. Select exactly the one that is connected.",
    batWait: "Writing the type and waiting for the battery to answer. This takes about half a minute…", batModel: "Model", modules: "modules",
    batFound: "The battery answers, number of modules:", batSilent: "The battery did not answer within half a minute. The type is written, the limits are not. Check the cable and the selection, or restore the original battery.",
    batNoVariant: "The battery answers, but the list has no values for this number of modules. The limits were left unchanged.", batUndo: "Restore original battery",
    batCols: ["Capacity", "Charging", "Discharging", "Minimum SOC on grid", "Minimum SOC off grid"],
    tabs: { settings: "Settings", alarms: "Alarms" }, alarmRead: "Read new", alarmDay: "Last 24 hours", alarmTotal: "in the inverter memory", alarmAll: "All", alarmNone: "No alarms.",
    alarmEnd: "ended", alarmMode: "inverter mode:", alarmError: "The last read failed:", cat: { fault: "Fault", battery: "Battery", grid: "Grid", info: "Information" },
    missing: "not present", noManual: "not in the manual", onlyNoManual: "Only what the manual lacks", unusedTag: "not used", count: "items", same: "No differences.", diffCount: "differences",
    err: {
      unavailable: "The GoodWe integration is not talking to the inverter now.", unsupported: "This inverter series is not supported yet.",
      no_response: "The inverter did not answer. Previous values were kept.", not_read: "Read the settings first.",
      too_many: "Too many backups, delete some.", bad_file: "This is not a settings file from this panel.", locked: "Writing is locked, unlock it again.",
      old_panel: "The integration was updated but this page is older. Close the app completely and open it again.",
      changed: "The value in the inverter changed meanwhile, nothing was written. The current one is shown now.", bad_value: "This value is not allowed.", not_writable: "The inverter cannot write this.", not_found: "The item no longer exists.", not_loaded: "The integration is not running.",
      no_alarms: "Alarms of this inverter are not being read. Reload the integration after adding an inverter and disable the separate alarms integration.",
    },
  },
};

const CSS = `
:host { display:block; min-height:100%; background:var(--primary-background-color); color:var(--primary-text-color);
  font-family:var(--ha-font-family-body, Roboto, sans-serif); }
header { display:flex; align-items:center; gap:8px; height:56px; padding:0 12px; position:sticky; top:0; z-index:2;
  background:var(--app-header-background-color, var(--primary-color)); color:var(--app-header-text-color, #fff); }
header h1 { font-size:20px; font-weight:400; margin:0; }
main { max-width:1100px; margin:0 auto; padding:16px; box-sizing:border-box; }
.bar { display:flex; flex-wrap:wrap; gap:12px; align-items:end; margin-bottom:12px; }
label.f { display:flex; flex-direction:column; gap:4px; font-size:12px; color:var(--secondary-text-color); flex:1 1 200px; min-width:0; }
select, input[type=search] { font:inherit; font-size:14px; padding:9px 10px; border-radius:8px; width:100%; box-sizing:border-box;
  border:1px solid var(--divider-color); background:var(--card-background-color); color:var(--primary-text-color); }
button { font:inherit; font-size:14px; padding:9px 14px; border-radius:8px; cursor:pointer; border:1px solid var(--divider-color);
  background:var(--card-background-color); color:var(--primary-text-color); }
button.hl { background:var(--primary-color); color:var(--text-primary-color, #fff); border-color:transparent; }
button:disabled { opacity:.5; cursor:default; }
:focus-visible { outline:2px solid var(--primary-color); outline-offset:2px; }
.chk { display:flex; gap:6px; align-items:center; font-size:14px; padding:8px 0; }
.info { color:var(--secondary-text-color); font-size:13px; margin:0 0 12px; }
.err { padding:10px 14px; border-radius:8px; margin-bottom:12px; border:1px solid var(--error-color); color:var(--error-color); }
nav { display:flex; flex-wrap:wrap; gap:6px; margin-bottom:16px; }
nav button { border-radius:18px; padding:6px 12px; display:flex; gap:6px; align-items:center; --mdc-icon-size:18px; }
nav button[aria-pressed=true] { background:var(--primary-color); color:var(--text-primary-color, #fff); border-color:transparent; }
section { background:var(--card-background-color); border-radius:12px; margin-bottom:16px; overflow:hidden;
  border:1px solid var(--divider-color); }
section h2 { font-size:15px; font-weight:500; margin:0; padding:12px 16px; border-bottom:1px solid var(--divider-color); }
section h2 small { font-weight:400; color:var(--secondary-text-color); margin-left:8px; }
.row { display:grid; grid-template-columns:minmax(0,1fr) minmax(0,1fr); gap:12px; padding:9px 16px; align-items:baseline; }
.row.cmp { grid-template-columns:minmax(0,1.2fr) minmax(0,1fr) minmax(0,1fr); }
.row + .row { border-top:1px solid var(--divider-color); }
.row.diff { background:color-mix(in srgb, var(--warning-color, #ffa600) 16%, transparent); }
.row.head { font-size:12px; color:var(--secondary-text-color); }
.n small { display:block; color:var(--secondary-text-color); font-size:12px; margin-top:2px; }
.v { text-align:right; font-variant-numeric:tabular-nums; overflow-wrap:anywhere; }
.v.no { color:var(--secondary-text-color); }
.lock { display:flex; flex-wrap:wrap; gap:8px 12px; align-items:center; padding:10px 14px; border-radius:12px; margin-bottom:12px;
  border:1px solid var(--divider-color); background:var(--card-background-color); font-size:14px; }
.lock.on { border-color:var(--warning-color, #ffa600); background:color-mix(in srgb, var(--warning-color, #ffa600) 14%, var(--card-background-color)); }
.lock span { flex:1 1 220px; }
.v button, .hist button { padding:4px 10px; font-size:13px; margin-left:10px; }
.done { padding:10px 14px; border-radius:8px; margin-bottom:12px; border:1px solid var(--success-color, #43a047); }
.tabs { display:flex; gap:4px; margin-bottom:16px; border-bottom:1px solid var(--divider-color); }
.tabs button { border:0; border-radius:0; background:none; padding:10px 16px; border-bottom:3px solid transparent; }
.tabs button[aria-selected=true] { border-bottom-color:var(--primary-color); font-weight:500; }
.alarm { display:grid; grid-template-columns:24px minmax(0,1fr); gap:12px; padding:10px 16px; font-size:14px; }
.alarm + .alarm { border-top:1px solid var(--divider-color); }
.alarm small { display:block; color:var(--secondary-text-color); font-size:12px; margin-top:2px; overflow-wrap:anywhere; }
.alarm ha-icon { color:var(--secondary-text-color); } .alarm.fault ha-icon { color:var(--error-color, #db4437); }
.alarm.battery ha-icon { color:var(--warning-color, #ffa600); }
.hist { display:flex; gap:12px; justify-content:space-between; align-items:center; padding:9px 16px; }
.hist + .hist { border-top:1px solid var(--divider-color); }
.hist div { min-width:0; overflow-wrap:anywhere; font-size:14px; }
.hist small { display:block; color:var(--secondary-text-color); font-size:12px; margin-bottom:2px; }
dialog { border:0; border-radius:16px; padding:20px; width:min(480px, calc(100vw - 32px)); box-sizing:border-box; max-height:calc(100vh - 32px); overflow:auto;
  background:var(--card-background-color); color:var(--primary-text-color); font-family:inherit; }
dialog::backdrop { background:rgba(0,0,0,.5); }
dialog h2 { font-size:18px; font-weight:500; margin:0 0 12px; }
dialog p { font-size:14px; line-height:1.45; margin:0 0 12px; }
dialog label.f { margin-bottom:12px; flex:none; }
dialog input[type=number] { font:inherit; font-size:16px; padding:9px 10px; border-radius:8px; width:100%; box-sizing:border-box;
  border:1px solid var(--divider-color); background:var(--card-background-color); color:var(--primary-text-color); }
dialog .warn { padding:10px 12px; border-radius:8px; background:color-mix(in srgb, var(--warning-color, #ffa600) 16%, transparent); }
dialog .fail { display:flex; gap:12px; align-items:flex-start; padding:14px; border-radius:10px; margin-bottom:14px; font-size:14px; line-height:1.45;
  border:2px solid var(--error-color, #db4437); background:color-mix(in srgb, var(--error-color, #db4437) 18%, transparent); }
dialog .fail b { font-size:16px; } dialog .fail ha-icon { color:var(--error-color, #db4437); flex:none; }
.n small.no { color:var(--error-color, #db4437); }
dialog .btns { display:flex; flex-wrap:wrap; gap:8px; justify-content:flex-end; margin-top:16px; }
dialog dl { display:grid; grid-template-columns:auto 1fr; gap:6px 14px; margin:0 0 12px; font-size:14px; }
dialog input[type=time] { font:inherit; font-size:16px; padding:8px 10px; border-radius:8px; width:100%; box-sizing:border-box;
  border:1px solid var(--divider-color); background:var(--card-background-color); color:var(--primary-text-color); }
dialog .two { display:grid; grid-template-columns:1fr 1fr; gap:0 12px; }
fieldset { border:0; padding:0; margin:0 0 12px; display:flex; flex-wrap:wrap; gap:6px; }
fieldset legend { font-size:12px; color:var(--secondary-text-color); margin-bottom:4px; padding:0; }
fieldset label { position:relative; }
fieldset input { position:absolute; opacity:0; inset:0; margin:0; width:100%; height:100%; cursor:pointer; }
fieldset span { display:block; min-width:20px; text-align:center; font-size:13px; padding:7px 8px; border-radius:8px; border:1px solid var(--divider-color); }
fieldset input:checked + span { background:var(--primary-color); color:var(--text-primary-color, #fff); border-color:transparent; }
fieldset input:focus-visible + span { outline:2px solid var(--primary-color); outline-offset:2px; }
.n label { display:flex; gap:8px; align-items:flex-start; } .n label input { margin:3px 0 0; flex:none; }
.pre { max-height:40vh; overflow:auto; font-size:13px; margin-bottom:12px; } .pre div { padding:3px 0; }
dialog dt { color:var(--secondary-text-color); } dialog dd { margin:0; text-align:right; overflow-wrap:anywhere; }
@media (max-width:600px) { main { padding:10px; } .row { padding:9px 12px; gap:8px; } }
`;

const h = (tag, props = {}, ...kids) => {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(props)) {
    if (v === undefined || v === null || v === false) continue;
    if (k.startsWith("on")) e.addEventListener(k.slice(2), v);
    else if (k === "value" || k === "checked" || k === "disabled") e[k] = v;
    else e.setAttribute(k, v);
  }
  e.append(...kids.flat().filter((x) => x !== null && x !== undefined && x !== false));
  return e;
};

class GoodweNastaveniPanel extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this.s = { list: null, src: null, cmp: "", a: null, b: null, group: "", q: "", unused: false, diffs: false, noman: false, busy: false, err: null, done: null, until: 0, hist: null, bats: null, sel: new Set(), tab: "settings", al: null, alInv: null, alCat: "" };
  }

  set hass(hass) {
    const first = !this._hass;
    this._hass = hass;
    if (this._menu) this._menu.hass = hass;
    if (first) this._start();
  }

  set narrow(v) { this._narrow = v; if (this._menu) this._menu.narrow = v; }

  get lang() { return (this._hass?.locale?.language || this._hass?.language || "en").startsWith("cs") ? "cs" : "en"; }
  get t() { return TXT[this.lang]; }

  _ws(type, data = {}) { return this._hass.callWS({ type: `goodwe_nastaveni/${type}`, ...data }); }

  async _do(fn) {
    this.s.err = null; this.s.done = null;
    try { await fn(); } catch (e) { this.s.err = this.t.err[e?.code] || e?.message || String(e); }
    this._render();
  }

  _start() {
    this._shell();
    this._do(async () => {
      await this._list();
      const i = this.s.list.inverters[0];
      if (i) this.s.src = `inverter:${i.id}`;
      await this._load();
    });
  }

  async _list() {
    this.s.list = await this._ws("list");
    // po aktualizaci drží aplikace v paměti starý panel, ten by nerozuměl novým hodnotám
    const mine = new URL(import.meta.url).searchParams.get("v"), now = this.s.list.version;
    if (!mine || !now || mine === now) return;
    if (sessionStorage.getItem("goodwe-panel") !== now) {
      sessionStorage.setItem("goodwe-panel", now);
      location.reload();
    }
    throw { code: "old_panel" };
  }

  _fetch(key) {
    if (!key) return null;
    const [kind, id] = key.split(":");
    return this._ws("data", { [kind]: id, language: this.lang });
  }

  async _load() {
    // výběr se mohl mezitím změnit, platí jen poslední
    const n = (this._n = (this._n || 0) + 1);
    const [a, b] = await Promise.all([this._fetch(this.s.src), this._fetch(this.s.cmp)]);
    if (n !== this._n) return;
    this.s.a = a; this.s.b = b; this.s.sel = new Set();
    this._setLock(a?.unlocked || 0);
    this.s.hist = this.s.hist && this._inverter ? await this._ws("history", { inverter: this._inverter, language: this.lang }) : null;
    this.s.bats = null;
    if (this._inverter && a) {
      try { this.s.bats = await this._ws("battery_list", { inverter: this._inverter }); } catch { /* měnič teď neběží, stačí čtení */ }
    }
  }

  // --- zápis ---------------------------------------------------------------

  get _open_() { return !!this._inverter && this.s.until > Date.now(); }

  _setLock(sec) {
    clearInterval(this._tick);
    this.s.until = sec ? Date.now() + sec * 1000 : 0;
    // odpočet přepisuje jen číslo, ať nezmizí rozepsané hledání ani otevřený dialog
    if (sec) this._tick = setInterval(() => {
      if (this._open_) { if (this._left) this._left.textContent = this._minutes(); } else { this._setLock(0); this._render(); }
    }, 5000);
  }

  _minutes() { return `${Math.max(1, Math.ceil((this.s.until - Date.now()) / 60000))} ${this.t.min}`; }

  disconnectedCallback() { clearInterval(this._tick); clearInterval(this._alTick); }
  connectedCallback() {
    if (this._hass && this.s.list) this._list().catch((e) => { if (e?.code === "old_panel") this._do(() => { throw e; }); });
    if (this._hass && this.s.tab === "alarms") this._alarmTab();
    if (this._hass && this.s.until) this._setLock(Math.max(0, (this.s.until - Date.now()) / 1000));
  }

  _dialog(title) {
    const d = h("dialog", { "aria-label": title });
    d.addEventListener("close", () => d.remove());
    d.addEventListener("cancel", (e) => { if (d.busy) e.preventDefault(); });
    d.fill = (...kids) => d.replaceChildren(h("h2", {}, title), ...kids.flat(3).filter(Boolean));
    this.shadowRoot.append(d);
    d.showModal();
    return d;
  }

  _btns(...b) { return h("div", { class: "btns" }, b.filter(Boolean)); }

  _error(e) { return this.t.err[e?.code] || e?.message || String(e); }

  async _refresh(done) { await this._list(); await this._load(); this.s.done = done || null; }

  _unlock() {
    const t = this.t, d = this._dialog(t.unlock), inverter = this._inverter;
    d.fill(h("p", {}, t.unlockAsk), this._btns(
      h("button", { onclick: () => d.close() }, t.cancel),
      h("button", { class: "hl", onclick: () => {
        d.close();
        this.s.busy = "unlock"; this._render();
        this._do(async () => {
          try { await this._ws("unlock", { inverter, unlock: true }); } finally { this.s.busy = false; }
          await this._refresh();
        });
      } }, t.unlock)));
  }

  _lock() { this._do(async () => { await this._ws("unlock", { inverter: this._inverter, unlock: false }); await this._refresh(); }); }

  // odešle zápis z dialogu; úspěch okno zavře, neúspěch v něm zůstane vidět
  async _send(d, name, type, data, after) {
    const t = this.t;
    d.busy = true;
    d.fill(h("p", {}, t.writing));
    let msg, bad = false, failed = [];
    try {
      const r = await this._ws(type, { inverter: this._inverter, ...data });
      msg = t.result[r.result]; bad = !["ok", "same", "done"].includes(r.result); failed = r.failed || [];
    } catch (x) { msg = this._error(x); bad = true; }
    await this._finish(d, name ? `${name}: ${msg}` : msg, bad && msg, data.item, failed);
    if (!bad && after) after(name ? `${name}: ${msg}` : msg);
  }

  async _finish(d, done, bad, item, failed = []) {
    await this._do(() => this._refresh(bad ? null : done));
    d.busy = false;
    if (!bad) { d.close(); return; }
    const t = this.t, now = item && this._items().find((i) => i.id === item);
    d.fill(h("div", { class: "fail", role: "alert" }, h("ha-icon", { icon: "mdi:close-circle" }), h("div", {}, h("b", {}, t.failTitle), h("div", {}, bad))),
      now?.a ? h("dl", {}, h("dt", {}, t.nowIn), h("dd", {}, h("b", {}, now.a.text))) : null,
      failed.length ? [h("p", {}, t.failed), h("div", { class: "pre", tabindex: "0" }, failed.map((a) => h("div", {}, this._nameOf(a))))] : null,
      this._btns(h("button", { class: "hl", onclick: () => d.close() }, t.close)));
  }

  _nameOf(adr) { return this.s.a.groups.flatMap((g) => g.parts.flatMap((p) => p.items)).find((i) => i.adr === adr)?.name || String(adr); }

  // potvrzovací okno, případně s varováním
  _confirm(d, body, warn, label, back, go) {
    const t = this.t;
    d.fill(body, warn ? h("p", { class: "warn" }, t.warn[warn]) : null,
      this._btns(h("button", { onclick: back || (() => d.close()) }, back ? t.back : t.cancel), h("button", { class: "hl", onclick: go }, label)));
  }

  _change(item) {
    if (item.edit.command) this._command({ id: item.edit.command, name: item.name, note: this.t.clockAsk, warn: null });
    else if (item.edit.schedule) this._schedule(item);
    else this._edit(item);
  }

  _command(c) {
    const d = this._dialog(c.name);
    this._confirm(d, h("p", {}, c.note), c.warn, this.t.run, null, () => this._send(d, c.name, "command", { command: c.id }));
  }

  _cmdView() {
    const t = this.t, c = this.s.a.commands || [];
    return c.length ? h("section", {}, h("h2", {}, t.commands, this._open_ ? null : h("small", {}, t.cmdLocked)), c.map((x) => h("div", { class: "row" },
      h("div", { class: "n" }, x.name, h("small", {}, x.note)),
      h("div", { class: "v" }, this._open_ ? h("button", { "aria-label": `${t.run}: ${x.name}`, onclick: () => this._command(x) }, t.run) : null)))) : null;
  }

  _schedule(item) {
    const t = this.t, T = t.sch, e = item.edit, S = e.schedule, d = this._dialog(item.name), name = this.s.a.inverter;
    const v = S.value || { kind: S.kinds[0].id, on: true, start: "00:00", end: "06:00", days: 127, power: null, soc: 100, months: 4095 };
    const field = (label, input) => h("label", { class: "f" }, label, input);
    const num = (value, min, max, step) => h("input", { type: "number", inputmode: "decimal", min, max, step, value: value ?? "" });
    const bits = (legend, names, order, mask) => {
      const boxes = order.map((i) => [i, h("input", { type: "checkbox", checked: !!(mask >> i & 1) })]);
      const el = h("fieldset", {}, h("legend", {}, legend), boxes.map(([i, b]) => h("label", {}, b, h("span", {}, names[i]))));
      return { el, get: () => boxes.reduce((m, [i, b]) => m | (b.checked ? 1 << i : 0), 0) };
    };
    const kind = h("select", { onchange: () => form() }, S.kinds.map((k) => h("option", { value: k.id }, k.name)));
    kind.value = v.kind;
    const on = h("input", { type: "checkbox", checked: v.on }), start = h("input", { type: "time", value: v.start }), end = h("input", { type: "time", value: v.end });
    const days = bits(T.days, T.dayNames, [1, 2, 3, 4, 5, 6, 0], v.days), months = bits(T.months, T.monthNames, [...Array(12).keys()], v.months || 4095);
    const dir = h("select", { onchange: () => form() }, h("option", { value: "-1" }, T.charge), h("option", { value: "1" }, T.discharge));
    dir.value = v.power > 0 && S.kinds[0].signed ? "1" : "-1";
    const soc = num(v.soc, 0, 100, 1), err = h("p", { role: "alert" });
    let power = num(v.power === null ? null : Math.abs(v.power), 0, 100, 1), K;
    const form = () => {
      K = S.kinds.find((k) => k.id === Number(kind.value));
      const has = (f) => K.fields.includes(f), peak = K.id === 3;
      if (K.power) power = num(power.value, K.signed ? K.power[2] : K.power[0], K.power[1], K.power[2]);
      d.fill(
        h("dl", {}, h("dt", {}, t.now), h("dd", {}, item.text), h("dt", {}, t.register), h("dd", {}, String(item.adr))),
        item.note ? h("p", {}, item.note) : null,
        S.kinds.length > 1 ? field(T.kind, kind) : null,
        h("label", { class: "chk" }, on, T.on),
        h("div", { class: "two" }, field(T.start, start), has("end") ? field(T.end, end) : null),
        has("days") ? days.el : null,
        K.power ? h("div", { class: "two" }, K.signed ? field(T.dir, dir) : null,
          field(`${peak ? T.threshold : K.signed ? T.power : T.limit} (${K.power[3]})`, power)) : null,
        has("soc") && (peak || dir.value === "-1") ? field(`${peak ? T.socPeak : T.soc} (%)`, soc) : null,
        has("months") ? months.el : null, err,
        this._btns(S.empty ? null : h("button", { onclick: () => second(null) }, T.del), h("button", { onclick: () => d.close() }, t.cancel),
          h("button", { class: "hl", onclick: () => {
            const has = (f) => K.fields.includes(f), x = { kind: K.id, on: on.checked, start: start.value.slice(0, 5) };
            if (has("end")) x.end = end.value.slice(0, 5);
            if (has("days")) x.days = days.get();
            if (has("months")) x.months = months.get();
            if (has("soc")) x.soc = Number(soc.value);
            if (K.power) x.power = Number(power.value) * (K.signed ? Number(dir.value) : 1);
            const bad = !x.start || (has("end") && (!x.end || x.end === x.start)) || (has("days") && !x.days) || (has("months") && !x.months)
              || (K.power && (power.value === "" || !power.checkValidity())) || (has("soc") && (soc.value === "" || !soc.checkValidity()));
            if (bad) { err.textContent = T.bad; return; }
            err.textContent = "";
            second(x);
          } }, t.cont)));
    };
    const say = (x) => {
      if (!x) return T.empty;
      const has = (f) => K.fields.includes(f), list = (names, order, m) => order.filter((i) => m >> i & 1).map((i) => names[i]).join(" ");
      return [x.on ? null : `${T.on}: ${this.lang === "cs" ? "ne" : "no"}`, S.kinds.length > 1 ? K.name : null, has("end") ? `${x.start}–${x.end}` : `${T.start} ${x.start}`,
        has("days") && x.days !== 127 ? list(T.dayNames, [1, 2, 3, 4, 5, 6, 0], x.days) : null,
        K.signed ? `${x.power < 0 ? T.charge : T.discharge} ${Math.abs(x.power).toLocaleString(this.lang)} %` : K.power ? `${x.power.toLocaleString(this.lang)} ${K.power[3]}` : null,
        has("soc") && (!K.signed || x.power < 0) ? `SOC ${x.soc} %` : null,
        has("months") && x.months !== 4095 ? `${T.months} ${list(T.monthNames, [...Array(12).keys()], x.months)}` : null].filter(Boolean).join(" · ");
    };
    const second = (x) => this._confirm(d,
      h("dl", {}, h("dt", {}, t.inverter), h("dd", {}, name), h("dt", {}, t.now), h("dd", {}, item.text), h("dt", {}, t.next), h("dd", {}, h("b", {}, say(x)))),
      e.warn, t.write, form, () => this._send(d, item.name, "write", { item: item.id, value: x, seen: item.raw }));
    form();
  }

  // --- přenos ze šablony ---------------------------------------------------

  _canTransfer(i) {
    return !!i.a?.edit && !!i.b?.transfer && !i.a.unsupported && !i.live && i.a.text !== i.b.text && !["country", "mode", "island"].includes(i.a.edit.warn);
  }

  _transfer() {
    const t = this.t, d = this._dialog(t.transfer), items = this._items().filter((i) => this.s.sel.has(i.id) && this._canTransfer(i));
    const warn = [...new Set(items.map((i) => i.a.edit.warn).filter(Boolean))];
    const go = h("button", { class: "hl", onclick: () => this._send(d, t.transfer, "apply",
      { backup: this.s.cmp.slice(7), items: Object.fromEntries(items.map((i) => [i.id, i.a.raw])) }) }, `${t.write} (${items.length})`);
    d.fill(h("dl", {}, h("dt", {}, t.inverter), h("dd", {}, this.s.a.inverter)), h("p", {}, t.transferAsk),
      h("div", { class: "pre", tabindex: "0" }, items.map((i) => h("div", {}, `${i.name}: ${i.a.text} → `, h("b", {}, i.b.text)))),
      warn.map((w) => h("p", { class: "warn" }, t.warn[w])),
      this._btns(h("button", { onclick: () => d.close() }, t.cancel), go));
  }

  _items() { return this._merged().flatMap((g) => g.parts.flatMap((p) => p.items)); }

  _edit(item) {
    const t = this.t, e = item.edit, name = this.s.a.inverter, d = this._dialog(item.name);
    const known = !e.options || e.options.some(([k]) => k === e.value);
    const input = e.options
      ? h("select", {}, known ? null : h("option", { value: "" }, "–"), e.options.map(([k, n]) => h("option", { value: k }, n)))
      : h("input", { type: "number", inputmode: "decimal", min: e.min, max: e.max, step: e.step });
    input.value = known ? e.value : "";
    const err = h("p", { role: "alert" });
    const read = () => (input.value === "" ? null : Number(input.value));
    const shown = (v) => e.options ? e.options.find(([k]) => k === v)?.[1] : `${v.toLocaleString(this.lang, { maximumFractionDigits: 3 })} ${e.unit}`.trim();
    const first = () => d.fill(
      h("dl", {}, h("dt", {}, t.now), h("dd", {}, item.text), h("dt", {}, t.register), h("dd", {}, String(item.adr)),
        ...(item.range ? [h("dt", {}, t.range), h("dd", {}, item.range)] : [])),
      h("label", { class: "f" }, e.unit ? `${t.next} (${e.unit})` : t.next, input),
      item.note ? h("p", {}, item.note) : null, err,
      this._btns(h("button", { onclick: () => d.close() }, t.cancel), h("button", { class: "hl", onclick: () => {
        const v = read();
        if (v === null || !input.checkValidity()) { err.textContent = t.badNumber; return; }
        err.textContent = "";
        second(v);
      } }, t.cont)));
    const second = (v) => this._confirm(d, [
      h("dl", {}, h("dt", {}, t.inverter), h("dd", {}, name), h("dt", {}, t.now), h("dd", {}, item.text), h("dt", {}, t.next), h("dd", {}, h("b", {}, shown(v)))),
      item.unsupported ? h("p", { class: "warn" }, t.unsupported) : null,
    ], e.warn, t.write, first, () => this._send(d, item.name, "write", { item: item.id, value: v, seen: item.raw },
      (msg) => { if (e.warn === "country" || e.warn === "mode") this._read(msg); }));      // měnič přepsal i další nastavení
    first();
  }

  _history() {
    if (this.s.hist) { this.s.hist = null; this._render(); return; }
    this._do(async () => { this.s.hist = await this._ws("history", { inverter: this._inverter, language: this.lang }); });
  }

  _undo(id, before) {
    const d = this._dialog(this.t.undo);
    this._confirm(d, [h("p", {}, this.t.undoAsk), before], null, this.t.undo, null, () => this._send(d, null, "undo", { change: id }));
  }

  _histView() {
    const t = this.t, list = (z) => z.command ? [h("div", {}, z.command)] : z.changes.map((c) => h("div", {}, `${c.name}: ${c.old} → ${c.new}`));
    return h("section", {}, h("h2", {}, t.history), this.s.hist.length ? this.s.hist.map((z) => h("div", { class: "hist" },
      h("div", {}, h("small", {}, [this._time(z.time), z.user, t.kind[z.kind], t.result[z.result]].join(" · ")), list(z)),
      this._open_ && z.changes.length ? h("button", { onclick: () => this._undo(z.id, h("div", {}, list(z))) }, t.undo) : null))
      : h("p", { class: "info", style: "padding:12px 16px 0" }, t.noHistory));
  }

  // --- výběr baterie -------------------------------------------------------

  _batView() {
    const t = this.t, b = this.s.bats, items = this.s.a.groups.flatMap((g) => g.parts.flatMap((p) => p.items));
    if (!b) return null;
    return h("section", {}, h("h2", {}, t.bat, this._open_ ? null : h("small", {}, t.batLocked)), b.inputs.map((n) => {
      const i = items.find((x) => x.adr === (n === 1 ? 47504 : 47617));
      return h("div", { class: "row" }, h("div", { class: "n" }, `${t.batInput} ${n}`),
        h("div", { class: "v" }, /\(/.test(i?.text || "") ? i.text.replace(/ \(\d+\)$/, "") : `${i?.text ?? ""} – ${t.unknownBat}`,
          this._open_ ? h("button", { onclick: () => this._battery(n) }, t.batPick) : null));
    }));
  }

  _battery(input) {
    const t = this.t, makers = this.s.bats.makers, inverter = this._inverter, d = this._dialog(`${t.batPick} ${input}`);
    const group = (label, offered) => {
      const m = makers.map((x, i) => [x, i]).filter(([x]) => x.offered === offered);
      return m.length ? h("optgroup", { label }, m.map(([x, i]) => h("option", { value: i }, x.name))) : null;
    };
    const maker = h("select", { onchange: () => fill() }, h("option", { value: "" }, `– ${t.pick} –`), h("option", { value: "none" }, t.batNone), group(t.offered, true), group(t.notOffered, false));
    const series = h("select"), box = h("label", { class: "f" }, t.series, series);
    const fill = () => {
      const m = makers[maker.value];
      box.style.display = m ? "" : "none";
      series.replaceChildren(...(!m ? [] : m.series.map((r, i) => h("option", { value: i }, r.name))));
      fillGo();
    };
    const fillGo = () => { go.disabled = maker.value === ""; };
    const finish = (msg, bad) => this._finish(d, msg, bad && msg);
    const undo = (id) => h("button", { onclick: async () => {
      d.busy = true;
      d.fill(h("p", {}, t.writing));
      try { const r = await this._ws("undo", { inverter, change: id }); finish(t.result[r.result], r.result !== "ok" && r.result !== "same"); }
      catch (x) { finish(this._error(x), true); }
    } }, t.batUndo);
    const go = h("button", { class: "hl", disabled: true, onclick: async () => {
      const none = maker.value === "none";
      d.busy = true;
      d.fill(h("p", {}, none ? t.writing : t.batWait));
      let r;
      try {
        r = await this._ws("battery_select", { inverter, input, maker: none ? null : Number(maker.value), series: none ? null : Number(series.value) });
      } catch (x) { finish(this._error(x), true); return; }
      d.busy = false;
      const close = h("button", { onclick: () => finish(null) }, t.close);
      if (r.result !== "ok") d.fill(h("p", { class: "warn" }, t.result[r.result]), this._btns(undo(r.id), close));
      else if (none) finish(t.result.ok);
      else if (!r.bms) d.fill(h("p", { class: "warn" }, t.batSilent), this._btns(undo(r.id), close));
      else if (!r.variants.length) d.fill(h("p", { class: "warn" }, `${t.batNoVariant} (${r.modules} ${t.modules})`), this._btns(undo(r.id), close));
      else variants(r);
    } }, t.write);
    const variants = (r) => {
      const info = h("dl"), pick = h("select", { onchange: () => show() }, r.variants.map(([i, v], n) => h("option", { value: n }, v[0])));
      const show = () => {
        const v = r.variants[pick.value][1], f = (x) => x.toLocaleString(this.lang);
        const vals = [`${f(v[2])} Ah`, `${f(v[3])} V, ${f(v[4])} A`, `${f(v[5])} V, ${f(v[6])} A`, `${f(100 - v[7])} %`, `${f(100 - v[8])} %`];
        info.replaceChildren(...t.batCols.flatMap((c, i) => [h("dt", {}, c), h("dd", {}, vals[i])]));
      };
      show();
      d.fill(h("p", {}, `${t.batFound} ${r.modules}`), h("label", { class: "f" }, t.batModel, pick), info, this._btns(undo(r.id), h("button", { class: "hl", onclick: async () => {
        d.busy = true;
        const variant = r.variants[pick.value][0];
        d.fill(h("p", {}, t.writing));
        try {
          const x = await this._ws("battery_confirm", { inverter, change: r.id, variant });
          finish(t.result[x.result], x.result !== "ok");
        } catch (x) { finish(this._error(x), true); }
      } }, t.write)));
    };
    fill();
    d.fill(h("dl", {}, h("dt", {}, t.inverter), h("dd", {}, this.s.a.inverter)), h("label", { class: "f" }, t.maker, maker), box,
      h("p", { class: "warn" }, t.batWarn),
      this._btns(h("button", { onclick: () => d.close() }, t.cancel), go));
  }

  // --- alarmy --------------------------------------------------------------

  _tab(tab) {
    if (tab === this.s.tab) return;
    clearInterval(this._alTick);
    this.s.tab = tab; this.s.err = null; this.s.done = null;
    if (tab === "alarms") {
      this.s.alInv = this._inverter || this.s.alInv || this.s.list.inverters[0]?.id || null;
      this._alarmTab();
    }
    this._render();
  }

  // otevřená záložka se sama obnovuje z paměti HA, měniče se neptá
  _alarmTab() {
    clearInterval(this._alTick);
    this._alTick = setInterval(() => { if (!this.s.busy) this._alarms(false, true); }, 60000);
    this._alarms(false);
  }

  async _alarms(read, quiet) {
    const inverter = this.s.alInv;
    if (!inverter) return;
    try {
      const al = await this._ws("alarms", { inverter, read });
      if (inverter !== this.s.alInv) return;
      if (quiet && JSON.stringify(al) === JSON.stringify(this.s.al)) return;
      this.s.al = al; this.s.err = null;
    } catch (e) {
      if (quiet || inverter !== this.s.alInv) return;
      this.s.al = null; this.s.err = this._error(e);
    }
    if (this.s.tab === "alarms") this._render();
  }

  _tabs() {
    return h("div", { class: "tabs", role: "tablist" }, Object.entries(this.t.tabs).map(([k, n]) =>
      h("button", { role: "tab", "aria-selected": String(k === this.s.tab), onclick: () => this._tab(k) }, n)));
  }

  _alarmView(err) {
    const t = this.t, s = this.s, a = s.al, icons = { fault: "mdi:alert-octagon", battery: "mdi:battery-alert", grid: "mdi:transmission-tower", info: "mdi:information-outline" };
    const pick = h("select", { onchange: (e) => { s.alInv = e.target.value; s.al = null; s.alCat = ""; this._render(); this._alarms(false); } },
      s.list.inverters.map((i) => h("option", { value: i.id }, i.name)));
    pick.value = s.alInv || "";
    const cats = Object.keys(t.cat).map((c) => [c, a ? a.records.filter((z) => z.category === c).length : 0]).filter(([, n]) => n);
    if (s.alCat && !cats.some(([c]) => c === s.alCat)) s.alCat = "";
    const chip = (c, n) => h("button", { "aria-pressed": String(c === s.alCat), onclick: () => { s.alCat = c; this._render(); } }, n);
    this._top.replaceChildren(...[this._tabs(), err,
      h("div", { class: "bar" }, h("label", { class: "f" }, t.inverter, pick),
        h("button", { class: "hl", disabled: !!s.busy || !a, onclick: async () => {
          s.busy = "alarms"; this._render();
          await this._alarms(true);
          s.busy = false; this._render();
        } }, s.busy === "alarms" ? t.reading : t.alarmRead)),
      a ? h("p", { class: "info" }, [`${t.alarmDay}: ${a.day}`, `${a.records.length} ${t.alarmTotal}`, a.read && `${t.readAt} ${this._time(a.read)}`].filter(Boolean).join(" · ")) : null,
      a?.error ? h("div", { class: "err", role: "alert" }, `${t.alarmError} ${a.error}`) : null,
      cats.length > 1 ? h("nav", {}, chip("", t.alarmAll), cats.map(([c, n]) => chip(c, `${t.cat[c]} (${n})`))) : null,
    ].filter(Boolean));
    const list = a ? a.records.filter((z) => !s.alCat || z.category === s.alCat) : [];
    this._list_.replaceChildren(...(!a ? [] : list.length ? [h("section", {}, list.map((z) => h("div", { class: `alarm ${z.category}` },
      h("ha-icon", { icon: icons[z.category], title: t.cat[z.category] }),
      h("div", {}, z.name, h("small", {}, [this._time(z.time), z.end && `${t.alarmEnd} ${this._time(z.end)}`, t.cat[z.category], z.mode && `${t.alarmMode} ${z.mode}`, z.temperature !== undefined && `${z.temperature} °C`, z.code].filter(Boolean).join(" · ")),
        z.cause ? h("small", {}, z.cause) : null))))] : [h("p", { class: "info" }, t.alarmNone)]));
  }

  get _inverter() { return this.s.src?.startsWith("inverter:") ? this.s.src.slice(9) : null; }

  _read(done) {
    const id = this._inverter;
    this.s.busy = true;
    this._render();
    this._do(async () => {
      try { await this._ws("read", { inverter: id }); } finally { this.s.busy = false; }
      await this._refresh(done);
    });
  }

  _backup() {
    const name = window.prompt(this.t.askName, `${this.s.a.inverter} ${new Date().toLocaleDateString(this.lang)}`);
    if (name === null) return;
    this._do(async () => { await this._ws("backup", { inverter: this._inverter, name: name.slice(0, 100) }); await this._list(); });
  }

  _delete() {
    if (!window.confirm(`${this.t.askDel} „${this.s.a.name}“?`)) return;
    const id = this.s.src.slice(7);
    this._do(async () => {
      await this._ws("delete_backup", { backup: id });
      await this._list();
      if (this.s.cmp === `backup:${id}`) this.s.cmp = "";
      const i = this.s.list.inverters[0];
      this.s.src = i ? `inverter:${i.id}` : null;
      await this._load();
    });
  }

  _download() {
    const a = this.s.a;
    const out = {
      format: "goodwe-settings", version: 1, name: a.name,
      inverter: a.inverter, model: a.model, firmware: a.firmware, time: a.time,
      settings: Object.fromEntries(a.groups.map((g) => [g.name, g.parts.flatMap((p) =>
        p.items.map((i) => ({ register: i.adr, part: p.name, name: i.name, value: i.text, raw: i.raw })))])),
      registers: a.registers,
    };
    const url = URL.createObjectURL(new Blob([JSON.stringify(out, null, 2)], { type: "application/json" }));
    const l = h("a", { href: url, download: `goodwe-${a.name}-${a.time.slice(0, 10)}.json`.replace(/[^\p{L}\p{N}.-]+/gu, "_") });
    l.click();
    setTimeout(() => URL.revokeObjectURL(url), 10000);
  }

  _open() {
    const f = h("input", { type: "file", accept: ".json,application/json" });
    f.addEventListener("change", () => {
      const file = f.files[0];
      if (!file) return;
      this._do(async () => {
        let d = null;
        try { if (file.size < 2e6) d = JSON.parse(await file.text()); } catch { /* ohlásí se níž */ }
        if (!d?.registers) throw { code: "bad_file" };
        const data = Object.fromEntries(["inverter", "model", "firmware", "time", "registers"].map((k) => [k, d[k] ?? ""]));
        const { id } = await this._ws("import", { name: String(d.name || file.name.replace(/\.json$/i, "")).slice(0, 100), data });
        await this._list();
        // u měniče se šablona rovnou porovná, jinak se jen ukáže
        if (this._inverter && this.s.a) this.s.cmp = `backup:${id}`; else this.s.src = `backup:${id}`;
        await this._load();
      });
    });
    f.click();
  }

  _time(iso) { return new Date(iso).toLocaleString(this.lang, { dateStyle: "medium", timeStyle: "short" }); }

  _shell() {
    this._menu = document.createElement("ha-menu-button");
    this._menu.hass = this._hass;
    this._menu.narrow = this._narrow;
    this._main = h("main");
    this.shadowRoot.replaceChildren(h("style", {}, CSS), h("header", {}, this._menu, h("h1", {}, this.t.title)), this._main);
    // vyhledávání zůstává stát, aby při psaní neztrácelo kurzor
    this._q = h("input", { type: "search", oninput: (e) => { this.s.q = e.target.value; this._body(); } });
    this._top = h("div"); this._list_ = h("div");
    this._main.append(this._top, this._list_);
  }

  _select(label, value, onpick, empty) {
    const l = this.s.list, opt = (v, n) => h("option", { value: v }, n);
    const sel = h("select", { onchange: (e) => onpick(e.target.value) },
      empty ? opt("", empty) : null,
      h("optgroup", { label: this.t.inverters }, l.inverters.map((i) => opt(`inverter:${i.id}`, `${i.name} – ${this.t.current}`))),
      ...[[this.t.backups, (b) => !b.template && !b.auto], [this.t.templates, (b) => b.template], [this.t.autoBackups, (b) => b.auto]].map(([label, ok]) => {
        const z = l.backups.filter(ok);
        return z.length ? h("optgroup", { label }, z.map((b) => opt(`backup:${b.id}`, `${b.name} (${this._time(b.time)})`))) : null;
      }));
    sel.value = value || "";
    return h("label", { class: "f" }, label, sel);
  }

  _check(label, key) {
    return h("label", { class: "chk" }, h("input", { type: "checkbox", checked: this.s[key],
      onchange: (e) => { this.s[key] = e.target.checked; this._body(); } }), label);
  }

  _render() {
    const t = this.t, s = this.s;
    const err = s.err ? h("div", { class: "err", role: "alert" }, s.err) : null;
    if (!s.list) { this._top.replaceChildren(...[err].filter(Boolean)); return; }
    if (!s.list.inverters.length && !s.list.backups.length) {
      this._top.replaceChildren(h("p", { class: "info" }, t.noInv)); this._list_.replaceChildren(); return;
    }
    if (s.tab === "alarms") { this._alarmView(err); return; }
    const pick = (key) => (v) => { s[key] = v; if (key === "cmp" && !v) s.diffs = false; this._do(() => this._load()); };
    const inv = s.list.inverters.find((i) => i.id === this._inverter);
    this._top.replaceChildren(...[
      this._tabs(), err,
      h("div", { class: "bar" }, this._select(t.show, s.src, pick("src")), this._select(t.compare, s.cmp, pick("cmp"), t.none)),
      h("div", { class: "bar" },
        this._inverter ? h("button", { class: "hl", disabled: !!s.busy || !inv?.available || !inv?.supported, onclick: () => this._read() }, s.busy === true ? t.reading : t.read) : null,
        this._inverter ? h("button", { disabled: !s.a || !!s.busy, onclick: () => this._backup() }, t.backup)
          : h("button", { onclick: () => this._delete() }, t.del),
        h("button", { disabled: !s.a, onclick: () => this._download() }, t.download),
        h("button", { disabled: !!s.busy, onclick: () => this._open() }, t.open)),
      inv && !inv.supported ? h("p", { class: "info" }, t.err.unsupported) : inv && !inv.available ? h("p", { class: "info" }, t.err.unavailable) : null,
      s.a ? h("p", { class: "info" }, [s.a.model, s.a.firmware, `${t.readAt} ${this._time(s.a.time)}`].filter(Boolean).join(" · ")) : null,
      this._inverter && inv?.supported && inv.available ? h("div", { class: this._open_ ? "lock on" : "lock" },
        h("ha-icon", { icon: this._open_ ? "mdi:lock-open-variant" : "mdi:lock" }),
        h("span", {}, ...(this._open_ ? [`${t.unlocked} `, this._left = h("b", {}, this._minutes())] : [t.locked])),
        h("button", { disabled: !!s.busy, onclick: () => this._history() }, t.history),
        this._open_ ? h("button", { onclick: () => this._lock() }, t.lock)
          : h("button", { disabled: !!s.busy, onclick: () => this._unlock() }, s.busy === "unlock" ? t.unlocking : t.unlock)) : null,
      s.done ? h("div", { class: "done", role: "status" }, s.done) : null,
      s.hist ? this._histView() : null,
      h("div", { class: "bar" }, h("label", { class: "f" }, t.search, this._q), this._check(t.unused, "unused"), this._check(t.onlyNoManual, "noman"), s.cmp ? this._check(t.diffs, "diffs") : null),
    ].filter(Boolean));
    this._body();
  }

  // sloučí skupiny obou zdrojů, ať je vidět i to, co má jen jeden
  _merged() {
    const { a, b } = this.s, groups = [], index = new Map();
    const add = (src, side) => src?.groups.forEach((g) => {
      let G = groups.find((x) => x.key === g.key);
      if (!G) groups.push(G = { key: g.key, icon: g.icon, name: g.name, parts: [] });
      g.parts.forEach((p) => {
        let P = G.parts.find((x) => x.name === p.name);
        if (!P) G.parts.push(P = { name: p.name, unused: true, items: [] });
        P.unused = P.unused && p.unused;
        p.items.forEach((i) => {
          let I = index.get(i.id);
          if (!I) { index.set(i.id, I = { ...i }); P.items.push(I); }
          I[side] = i;
        });
      });
    });
    add(a, "a"); add(b, "b");
    return groups;
  }

  _body() {
    const t = this.t, s = this.s, cmp = !!s.b;
    if (!s.a) { this._list_.replaceChildren(h("p", { class: "info" }, this._inverter ? t.never : "")); return; }
    const norm = (x) => x.toLocaleLowerCase().normalize("NFD").replace(/\p{M}/gu, "");
    const q = norm(s.q.trim()), differs = (i) => !i.live && i.a?.text !== i.b?.text;
    const groups = this._merged().map((g) => ({ ...g, parts: g.parts.filter((p) => s.unused || !p.unused).map((p) => ({
      ...p, items: p.items.filter((i) => (!q || norm(`${g.name} ${p.name} ${i.name} ${i.adr} ${i.a?.text ?? ""}`).includes(q))
        && (!(cmp && s.diffs) || differs(i)) && (!s.noman || !i.manual)),
    })).filter((p) => p.items.length) })).filter((g) => g.parts.length);
    if (!groups.some((g) => g.key === s.group)) s.group = "";
    const searching = !!q || s.noman || (cmp && s.diffs);
    const shown = searching ? groups : groups.filter((g) => g.key === (s.group || groups[0]?.key));
    const nav = searching ? null : h("nav", {}, groups.map((g) => h("button", {
      "aria-pressed": String(g.key === (s.group || groups[0].key)), onclick: () => { s.group = g.key; this._body(); },
    }, h("ha-icon", { icon: g.icon }), g.name)));
    // přenos jde jen do odemčeného měniče a jen z uložené zálohy nebo šablony
    const could = cmp && !!this._inverter && s.cmp.startsWith("backup:"), sel = could && this._open_;
    const bar = h("div", { class: "lock" });
    const tools = () => {
      const seen = shown.flatMap((g) => g.parts.flatMap((p) => p.items)).filter((i) => this._canTransfer(i) && !["ems", "load"].includes(i.a.edit.warn));
      bar.replaceChildren(...(sel ? [h("span", {}, `${t.transferHint} ${s.sel.size ? `(${t.picked} ${s.sel.size})` : ""}`),
        s.sel.size ? h("button", { onclick: () => { s.sel.clear(); this._body(); } }, t.pickNone)
          : h("button", { disabled: !seen.length, onclick: () => { seen.forEach((i) => s.sel.add(i.id)); this._body(); } }, t.pickAll),
        h("button", { class: "hl", disabled: !s.sel.size, onclick: () => this._transfer() }, t.transfer)] : [h("span", {}, t.transferLocked)]));
    };
    const val = (x, edit) => h("div", { class: x ? "v" : "v no" }, x ? x.text : t.missing,
      edit && x?.edit && this._open_ ? h("button", { "aria-label": `${t.change}: ${x.name}`, onclick: () => this._change(x) }, x.edit.command ? t.clockSet : t.change) : null);
    const row = (i) => h("div", { class: `row${cmp ? " cmp" : ""}${cmp && differs(i) ? " diff" : ""}` },
      h("div", { class: "n" }, sel && this._canTransfer(i) ? h("label", {}, h("input", { type: "checkbox", checked: s.sel.has(i.id),
        onchange: (e) => { if (e.target.checked) s.sel.add(i.id); else s.sel.delete(i.id); tools(); } }), i.name) : i.name, h("small", {}, [`${t.register} ${i.adr}`, i.range && `${t.range} ${i.range}`, !i.manual && t.noManual, sel && differs(i) && !this._canTransfer(i) && t.transferNo, i.a?.unsupported && t.unsupportedTag, i.note].filter(Boolean).join(" · ")),
        i.a?.refused ? h("small", { class: "no" }, t.refused) : null),
      val(i.a, true), cmp ? val(i.b) : null);
    const head = () => cmp ? h("div", { class: "row cmp head" }, h("div"), h("div", { class: "v" }, s.a.name), h("div", { class: "v" }, s.b.name)) : null;
    const all = groups.flatMap((g) => g.parts.flatMap((p) => p.items));
    const sum = cmp ? h("p", { class: "info" }, all.some(differs) ? `${all.filter(differs).length} ${t.diffCount}` : t.same) : null;
    if (could) tools();
    const cmds = !searching && this._inverter && !cmp && shown[0]?.key === "provoz" ? this._cmdView() : null;
    const bat = !searching && this._inverter && shown[0]?.key === "baterie" ? this._batView() : null;
    this._list_.replaceChildren(...[sum, could ? bar : null, nav, bat,
      ...shown.flatMap((g) => g.parts.map((p) => h("section", {},
        h("h2", {}, searching ? `${g.name} – ${p.name}` : p.name, p.unused ? h("small", {}, t.unusedTag) : null), head(), p.items.map(row)))), cmds,
      groups.length || cmp ? null : h("p", { class: "info" }, t.nothing)].filter(Boolean));
  }
}

if (!customElements.get("goodwe-nastaveni-panel")) customElements.define("goodwe-nastaveni-panel", GoodweNastaveniPanel);
