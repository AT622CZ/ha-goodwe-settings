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
    understand: "Rozumím a chci pokračovat", unsupported: "Měnič hlásí, že tuhle funkci neumí. Hodnotu možná přijme, ale nic neudělá.",
    unsupportedTag: "měnič hlásí, že to neumí", autoBackups: "Zálohy před zápisem", badNumber: "Zadejte číslo v povoleném rozsahu.",
    warn: {
      grid: "Ochrany a regulace sítě předepisuje provozovatel sítě. Špatná hodnota může měnič odpojit nebo porušit podmínky připojení.",
      country: "Změna země přepíše všechny ochrany sítě výchozími hodnotami předpisu a měnič se při ní může odpojit. Předpis určuje provozovatel sítě.",
      battery: "Špatné meze můžou baterii poškodit. Držte se údajů jejího výrobce.",
      backup: "Může se to dotknout zásuvek a spotřebičů na zálohovaném výstupu, i tím, že na chvíli zůstanou bez proudu.",
      ems: "Vzdálené řízení používají i automatizace. Můžou tuhle hodnotu hned zase přepsat.",
      load: "Spíná to kontakt měniče a s ním i to, co je na něj připojené.",
    },
    result: {
      ok: "Zapsáno a ověřeno.", same: "Měnič už tuhle hodnotu má, nic se nezapsalo.", rejected: "Měnič zápis odmítl, hodnota se nezměnila.",
      not_accepted: "Měnič zápis přijal, ale po přečtení má jinou hodnotu.", unknown: "Po zápisu měnič neodpovídá, výsledek není jistý. Načtěte nastavení znovu.",
      sent: "Odesláno, výsledek není známý.",
    },
    history: "Historie změn", noHistory: "Zatím se nic neměnilo.", undo: "Vrátit", undoAsk: "Vrátit hodnoty, které platily před touto změnou?",
    kind: { setting: "změna", undo: "vrácení", battery: "výběr baterie" },
    bat: "Výběr baterie", batInput: "Baterie", batPick: "Vybrat baterii", maker: "Výrobce", series: "Řada", batNone: "Bez baterie",
    batNoList: "Seznam baterií ještě není načtený. Otevřete soubor se seznamem tlačítkem „Otevřít ze souboru“.", batLoaded: "Seznam baterií načten, řad:",
    batLocked: "Pro výběr odemkněte zápis.", offered: "Pro tento měnič", notOffered: "Výrobce měniče pro tento typ nenabízí", unknownBat: "není v seznamu",
    batWarn: "Zapíše se typ baterie a měnič s ní na chvíli přeruší spojení. Vyberte přesně tu, která je připojená.",
    batWait: "Zapisuji typ a čekám, až se baterie ozve. Trvá to asi půl minuty…", batModel: "Model", modules: "modulů",
    batFound: "Baterie odpovídá, počet modulů:", batSilent: "Baterie se do půl minuty neozvala. Typ je zapsaný, meze ne. Zkontrolujte kabel a výběr, nebo vraťte původní baterii.",
    batNoVariant: "Baterie odpovídá, ale seznam pro tento počet modulů nemá hodnoty. Meze zůstaly beze změny.", batUndo: "Vrátit původní baterii",
    batCols: ["Kapacita", "Nabíjení", "Vybíjení", "Nejnižší nabití se sítí", "Nejnižší nabití v ostrovu"],
    missing: "nemá", noManual: "mimo manuál", onlyNoManual: "Jen mimo manuál", unusedTag: "nepoužívá se", count: "položek", same: "Žádné rozdíly.", diffCount: "rozdílů",
    err: {
      unavailable: "Integrace GoodWe teď s měničem nemluví.", unsupported: "Tuhle řadu měničů panel zatím neumí.",
      no_response: "Měnič neodpověděl. Zůstaly předchozí hodnoty.", not_read: "Nejdřív načtěte nastavení.",
      too_many: "Záloh je moc, nějakou smažte.", bad_file: "Tohle není soubor s nastavením z tohoto panelu ani seznam baterií.", locked: "Zápis je zamčený, odemkněte ho znovu.",
      changed: "Hodnota se mezitím v měniči změnila, nic se nezapsalo. Teď je vidět ta současná.", bad_value: "Tahle hodnota není povolená.", not_writable: "Tohle měnič zapsat neumí.", not_found: "Položka už neexistuje.", not_loaded: "Integrace není spuštěná.",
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
    understand: "I understand and want to continue", unsupported: "The inverter says it does not support this feature. It may accept the value but do nothing.",
    unsupportedTag: "not supported according to the inverter", autoBackups: "Backups before writing", badNumber: "Enter a number within the allowed range.",
    warn: {
      grid: "Grid protection and control are prescribed by the grid operator. A wrong value can disconnect the inverter or break the connection terms.",
      country: "Changing the country overwrites all grid protection with the defaults of that code and may disconnect the inverter. The grid operator decides which code applies.",
      battery: "Wrong limits can damage the battery. Follow the data of its manufacturer.",
      backup: "This can affect sockets and appliances on the backup output, including a short loss of power.",
      ems: "Automations use remote control too. They may overwrite this value right away.",
      load: "This switches a contact of the inverter and whatever is connected to it.",
    },
    result: {
      ok: "Written and verified.", same: "The inverter already has this value, nothing was written.", rejected: "The inverter rejected the write, the value did not change.",
      not_accepted: "The inverter accepted the write but reads back a different value.", unknown: "The inverter does not answer after the write, the result is uncertain. Read the settings again.",
      sent: "Sent, result unknown.",
    },
    history: "Change history", noHistory: "Nothing has been changed yet.", undo: "Undo", undoAsk: "Restore the values from before this change?",
    kind: { setting: "change", undo: "undo", battery: "battery selection" },
    bat: "Battery selection", batInput: "Battery", batPick: "Select battery", maker: "Manufacturer", series: "Series", batNone: "No battery",
    batNoList: "The battery list is not loaded yet. Open the list file with “Open from file”.", batLoaded: "Battery list loaded, series:",
    batLocked: "Unlock writing to select.", offered: "For this inverter", notOffered: "Not offered by the vendor for this type", unknownBat: "not in the list",
    batWarn: "The battery type will be written and the inverter briefly loses contact with the battery. Select exactly the one that is connected.",
    batWait: "Writing the type and waiting for the battery to answer. This takes about half a minute…", batModel: "Model", modules: "modules",
    batFound: "The battery answers, number of modules:", batSilent: "The battery did not answer within half a minute. The type is written, the limits are not. Check the cable and the selection, or restore the original battery.",
    batNoVariant: "The battery answers, but the list has no values for this number of modules. The limits were left unchanged.", batUndo: "Restore original battery",
    batCols: ["Capacity", "Charging", "Discharging", "Minimum SOC on grid", "Minimum SOC off grid"],
    missing: "not present", noManual: "not in the manual", onlyNoManual: "Only what the manual lacks", unusedTag: "not used", count: "items", same: "No differences.", diffCount: "differences",
    err: {
      unavailable: "The GoodWe integration is not talking to the inverter now.", unsupported: "This inverter series is not supported yet.",
      no_response: "The inverter did not answer. Previous values were kept.", not_read: "Read the settings first.",
      too_many: "Too many backups, delete some.", bad_file: "This is neither a settings file from this panel nor a battery list.", locked: "Writing is locked, unlock it again.",
      changed: "The value in the inverter changed meanwhile, nothing was written. The current one is shown now.", bad_value: "This value is not allowed.", not_writable: "The inverter cannot write this.", not_found: "The item no longer exists.", not_loaded: "The integration is not running.",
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
dialog .btns { display:flex; flex-wrap:wrap; gap:8px; justify-content:flex-end; margin-top:16px; }
dialog dl { display:grid; grid-template-columns:auto 1fr; gap:6px 14px; margin:0 0 12px; font-size:14px; }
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
    this.s = { list: null, src: null, cmp: "", a: null, b: null, group: "", q: "", unused: false, diffs: false, noman: false, busy: false, err: null, done: null, until: 0, hist: null, bats: null };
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

  async _list() { this.s.list = await this._ws("list"); }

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
    this.s.a = a; this.s.b = b;
    this._setLock(a?.unlocked || 0);
    this.s.hist = this.s.hist && this._inverter ? await this._ws("history", { inverter: this._inverter, language: this.lang }) : null;
    this.s.bats = null;
    if (this._inverter && a && this.s.list.battery_list) {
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

  disconnectedCallback() { clearInterval(this._tick); }
  connectedCallback() { if (this._hass && this.s.until) this._setLock(Math.max(0, (this.s.until - Date.now()) / 1000)); }

  _dialog(title) {
    const d = h("dialog", { "aria-label": title });
    d.addEventListener("close", () => d.remove());
    d.addEventListener("cancel", (e) => { if (d.busy) e.preventDefault(); });
    d.fill = (...kids) => d.replaceChildren(h("h2", {}, title), ...kids.flat().filter(Boolean));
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

  _edit(item) {
    const t = this.t, e = item.edit, inverter = this._inverter, name = this.s.a.inverter, d = this._dialog(item.name);
    const known = !e.options || e.options.some(([k]) => k === e.value);
    const input = e.options
      ? h("select", {}, known ? null : h("option", { value: "" }, "–"), e.options.map(([k, n]) => h("option", { value: k }, n)))
      : h("input", { type: "number", inputmode: "decimal", min: e.min, max: e.max, step: e.step });
    input.value = known ? e.value : "";
    const err = h("p", { role: "alert" });
    const agree = h("input", { type: "checkbox" });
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
    const second = (v) => {
      const go = h("button", { class: "hl", disabled: !!e.warn, onclick: async () => {
        d.busy = true;
        d.fill(h("p", {}, t.writing));
        let msg, bad = false;
        try {
          const r = await this._ws("write", { inverter, item: item.id, value: v, seen: item.raw });
          msg = t.result[r.result]; bad = r.result !== "ok" && r.result !== "same";
        } catch (x) { msg = this._error(x); bad = true; }
        d.busy = false;
        d.close();
        await this._do(() => this._refresh(bad ? null : `${item.name}: ${msg}`));
        if (bad) { this.s.err = `${item.name}: ${msg}`; this._render(); }
        else if (e.warn === "country") this._read();       // předpis přepsal i ostatní ochrany
      } }, t.write);
      agree.checked = false;
      agree.onchange = () => { go.disabled = !agree.checked; };
      d.fill(
        h("dl", {}, h("dt", {}, t.inverter), h("dd", {}, name), h("dt", {}, t.now), h("dd", {}, item.text), h("dt", {}, t.next), h("dd", {}, h("b", {}, shown(v)))),
        item.unsupported ? h("p", { class: "warn" }, t.unsupported) : null,
        e.warn ? [h("p", { class: "warn" }, t.warn[e.warn]), h("label", { class: "chk" }, agree, t.understand)] : null,
        this._btns(h("button", { onclick: first }, t.back), go));
    };
    first();
  }

  _history() {
    if (this.s.hist) { this.s.hist = null; this._render(); return; }
    this._do(async () => { this.s.hist = await this._ws("history", { inverter: this._inverter, language: this.lang }); });
  }

  _undo(id, before) {
    const t = this.t, inverter = this._inverter, d = this._dialog(t.undo);
    d.fill(h("p", {}, t.undoAsk), before, this._btns(h("button", { onclick: () => d.close() }, t.cancel), h("button", { class: "hl", onclick: async () => {
      d.busy = true;
      d.fill(h("p", {}, t.writing));
      let msg, bad = false;
      try { const r = await this._ws("undo", { inverter, change: id }); msg = t.result[r.result]; bad = r.result !== "ok" && r.result !== "same"; }
      catch (x) { msg = this._error(x); bad = true; }
      d.busy = false;
      d.close();
      await this._do(() => this._refresh(bad ? null : msg));
      if (bad) { this.s.err = msg; this._render(); }
    } }, t.undo)));
  }

  _histView() {
    const t = this.t, list = (z) => z.changes.map((c) => h("div", {}, `${c.name}: ${c.old} → ${c.new}`));
    return h("section", {}, h("h2", {}, t.history), this.s.hist.length ? this.s.hist.map((z) => h("div", { class: "hist" },
      h("div", {}, h("small", {}, [this._time(z.time), z.user, t.kind[z.kind], t.result[z.result]].join(" · ")), list(z)),
      this._open_ && z.changes.length ? h("button", { onclick: () => this._undo(z.id, h("div", {}, list(z))) }, t.undo) : null))
      : h("p", { class: "info", style: "padding:12px 16px 0" }, t.noHistory));
  }

  // --- výběr baterie -------------------------------------------------------

  _batView() {
    const t = this.t, b = this.s.bats, items = this.s.a.groups.flatMap((g) => g.parts.flatMap((p) => p.items));
    if (!this.s.list.battery_list) return h("section", {}, h("h2", {}, t.bat), h("div", { class: "row", style: "grid-template-columns:1fr" }, t.batNoList));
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
    const agree = h("input", { type: "checkbox", onchange: () => fillGo() });
    const fillGo = () => { go.disabled = !agree.checked || maker.value === ""; };
    const finish = async (msg, bad) => {
      d.busy = false;
      d.close();
      await this._do(() => this._refresh(bad ? null : msg));
      if (bad) { this.s.err = msg; this._render(); }
    };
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
      h("p", { class: "warn" }, t.batWarn), h("label", { class: "chk" }, agree, t.understand),
      this._btns(h("button", { onclick: () => d.close() }, t.cancel), go));
  }

  get _inverter() { return this.s.src?.startsWith("inverter:") ? this.s.src.slice(9) : null; }

  _read() {
    const id = this._inverter;
    this.s.busy = true;
    this._render();
    this._do(async () => {
      try { await this._ws("read", { inverter: id }); } finally { this.s.busy = false; }
      await this._list();
      await this._load();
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
        if (d?.format === "goodwe-batteries") {
          const r = await this._ws("battery_import", { data: { lists: d.lists } });
          await this._refresh(`${this.t.batLoaded} ${r.series}`);
          return;
        }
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
    const pick = (key) => (v) => { s[key] = v; if (key === "cmp" && !v) s.diffs = false; this._do(() => this._load()); };
    const inv = s.list.inverters.find((i) => i.id === this._inverter);
    this._top.replaceChildren(...[
      err,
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
    const val = (x, edit) => h("div", { class: x ? "v" : "v no" }, x ? x.text : t.missing,
      edit && x?.edit && this._open_ ? h("button", { "aria-label": `${t.change}: ${x.name}`, onclick: () => this._edit(x) }, t.change) : null);
    const row = (i) => h("div", { class: `row${cmp ? " cmp" : ""}${cmp && differs(i) ? " diff" : ""}` },
      h("div", { class: "n" }, i.name, h("small", {}, [`${t.register} ${i.adr}`, i.range && `${t.range} ${i.range}`, !i.manual && t.noManual, i.a?.unsupported && t.unsupportedTag, i.note].filter(Boolean).join(" · "))),
      val(i.a, true), cmp ? val(i.b) : null);
    const head = () => cmp ? h("div", { class: "row cmp head" }, h("div"), h("div", { class: "v" }, s.a.name), h("div", { class: "v" }, s.b.name)) : null;
    const all = groups.flatMap((g) => g.parts.flatMap((p) => p.items));
    const sum = cmp ? h("p", { class: "info" }, all.some(differs) ? `${all.filter(differs).length} ${t.diffCount}` : t.same) : null;
    const bat = !searching && this._inverter && shown[0]?.key === "baterie" ? this._batView() : null;
    this._list_.replaceChildren(...[sum, nav, bat,
      ...shown.flatMap((g) => g.parts.map((p) => h("section", {},
        h("h2", {}, searching ? `${g.name} – ${p.name}` : p.name, p.unused ? h("small", {}, t.unusedTag) : null), head(), p.items.map(row)))),
      groups.length || cmp ? null : h("p", { class: "info" }, t.nothing)].filter(Boolean));
  }
}

if (!customElements.get("goodwe-nastaveni-panel")) customElements.define("goodwe-nastaveni-panel", GoodweNastaveniPanel);
