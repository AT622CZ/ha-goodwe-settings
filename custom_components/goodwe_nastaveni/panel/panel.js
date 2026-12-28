// Panel GoodWe nastavení: jen zobrazuje, co mu pošle integrace.
const TXT = {
  cs: {
    title: "GoodWe nastavení", read: "Načíst z měniče", reading: "Načítám…", backup: "Uložit zálohu",
    download: "Uložit do souboru", open: "Otevřít ze souboru", templates: "Šablony ze souboru", del: "Smazat", search: "Hledat název nebo registr",
    show: "Zobrazit", compare: "Porovnat s", none: "ničím", current: "poslední načtení",
    unused: "I části, které měnič nepoužívá", diffs: "Jen rozdíly", inverters: "Měniče", backups: "Zálohy",
    register: "registr", range: "rozsah", never: "Z tohoto měniče se nastavení ještě nečetlo.",
    noInv: "V integraci GoodWe není žádný měnič.", nothing: "Nic neodpovídá.", readAt: "Načteno",
    askName: "Název zálohy", askDel: "Opravdu smazat", readonly: "Jen pro čtení, do měniče se nic nezapisuje.",
    missing: "nemá", noManual: "mimo manuál", onlyNoManual: "Jen mimo manuál", unusedTag: "nepoužívá se", count: "položek", same: "Žádné rozdíly.", diffCount: "rozdílů",
    err: {
      unavailable: "Integrace GoodWe teď s měničem nemluví.", unsupported: "Tuhle řadu měničů panel zatím neumí.",
      no_response: "Měnič neodpověděl. Zůstaly předchozí hodnoty.", not_read: "Nejdřív načtěte nastavení.",
      too_many: "Záloh je moc, nějakou smažte.", bad_file: "Tohle není soubor s nastavením z tohoto panelu.", not_found: "Položka už neexistuje.", not_loaded: "Integrace není spuštěná.",
    },
  },
  en: {
    title: "GoodWe settings", read: "Read from inverter", reading: "Reading…", backup: "Save backup",
    download: "Save to file", open: "Open from file", templates: "Templates from file", del: "Delete", search: "Search name or register",
    show: "Show", compare: "Compare with", none: "nothing", current: "last read",
    unused: "Include parts the inverter does not use", diffs: "Differences only", inverters: "Inverters", backups: "Backups",
    register: "register", range: "range", never: "The settings of this inverter have not been read yet.",
    noInv: "There is no inverter in the GoodWe integration.", nothing: "Nothing matches.", readAt: "Read",
    askName: "Backup name", askDel: "Really delete", readonly: "Read-only, nothing is written to the inverter.",
    missing: "not present", noManual: "not in the manual", onlyNoManual: "Only what the manual lacks", unusedTag: "not used", count: "items", same: "No differences.", diffCount: "differences",
    err: {
      unavailable: "The GoodWe integration is not talking to the inverter now.", unsupported: "This inverter series is not supported yet.",
      no_response: "The inverter did not answer. Previous values were kept.", not_read: "Read the settings first.",
      too_many: "Too many backups, delete some.", bad_file: "This is not a settings file from this panel.", not_found: "The item no longer exists.", not_loaded: "The integration is not running.",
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
    this.s = { list: null, src: null, cmp: "", a: null, b: null, group: "", q: "", unused: false, diffs: false, noman: false, busy: false, err: null };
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
    this.s.err = null;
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
      ...[[this.t.backups, false], [this.t.templates, true]].map(([label, tpl]) => {
        const z = l.backups.filter((b) => b.template === tpl);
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
        this._inverter ? h("button", { class: "hl", disabled: s.busy || !inv?.available || !inv?.supported, onclick: () => this._read() }, s.busy ? t.reading : t.read) : null,
        this._inverter ? h("button", { disabled: !s.a || s.busy, onclick: () => this._backup() }, t.backup)
          : h("button", { onclick: () => this._delete() }, t.del),
        h("button", { disabled: !s.a, onclick: () => this._download() }, t.download),
        h("button", { disabled: s.busy, onclick: () => this._open() }, t.open)),
      inv && !inv.supported ? h("p", { class: "info" }, t.err.unsupported) : inv && !inv.available ? h("p", { class: "info" }, t.err.unavailable) : null,
      s.a ? h("p", { class: "info" }, [s.a.model, s.a.firmware, `${t.readAt} ${this._time(s.a.time)}`, t.readonly].filter(Boolean).join(" · ")) : null,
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
          let I = index.get(i.adr);
          if (!I) { index.set(i.adr, I = { ...i }); P.items.push(I); }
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
    const val = (x) => h("div", { class: x ? "v" : "v no" }, x ? x.text : t.missing);
    const row = (i) => h("div", { class: `row${cmp ? " cmp" : ""}${cmp && differs(i) ? " diff" : ""}` },
      h("div", { class: "n" }, i.name, h("small", {}, [`${t.register} ${i.adr}`, i.range && `${t.range} ${i.range}`, !i.manual && t.noManual, i.note].filter(Boolean).join(" · "))),
      val(i.a), cmp ? val(i.b) : null);
    const head = () => cmp ? h("div", { class: "row cmp head" }, h("div"), h("div", { class: "v" }, s.a.name), h("div", { class: "v" }, s.b.name)) : null;
    const all = groups.flatMap((g) => g.parts.flatMap((p) => p.items));
    const sum = cmp ? h("p", { class: "info" }, all.some(differs) ? `${all.filter(differs).length} ${t.diffCount}` : t.same) : null;
    this._list_.replaceChildren(...[sum, nav,
      ...shown.flatMap((g) => g.parts.map((p) => h("section", {},
        h("h2", {}, searching ? `${g.name} – ${p.name}` : p.name, p.unused ? h("small", {}, t.unusedTag) : null), head(), p.items.map(row)))),
      groups.length || cmp ? null : h("p", { class: "info" }, t.nothing)].filter(Boolean));
  }
}

if (!customElements.get("goodwe-nastaveni-panel")) customElements.define("goodwe-nastaveni-panel", GoodweNastaveniPanel);
