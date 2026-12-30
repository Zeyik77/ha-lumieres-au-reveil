/* Carte Lumières au réveil, servie par l'intégration reveil. */
const VERSION = "1.4.0";
const DOMAIN = "reveil";
const esc = (v) => String(v ?? "").replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`);
const de = (name) => (/^[aeiouyhàâéèêëîïôöùûü]/i.test(name) ? `d'${name}` : `de ${name}`);

// Bleu prêt, jaune allumé, gris en pause.
const TINTS = { pret: "#3f7fe0", allume: "#f2b632", pause: "#78909c" };

const clock = (iso) => { const d = new Date(iso); return `${d.getHours()} h ${String(d.getMinutes()).padStart(2, "0")}`; };
const hour = (raw) => raw.replace(/^0/, "").replace(":", " h ").replace(/ 00$/, "");
const day = (iso) => {
  const d = new Date(iso); const t = new Date();
  const n = Math.round((new Date(d.getFullYear(), d.getMonth(), d.getDate()) - new Date(t.getFullYear(), t.getMonth(), t.getDate())) / 864e5);
  return n === 0 ? "aujourd'hui" : n === -1 ? "hier" : d.toLocaleDateString("fr-FR", { weekday: "long", day: "numeric" });
};

/* ---------- dessins ---------- */
const line = (d) => `<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">${d}</svg>`;
const ALARM = line('<circle cx="12" cy="13" r="7.5"/><path d="M12 9v4l2.5 2M4 6l3-2.5M20 6l-3-2.5"/>');
const BULB = line('<path d="M9 17h6M10 20.5h4M12 3a6 6 0 0 0-3.5 10.9c.5.4.5 1 .5 3.1h6c0-2.1-.1-2.7.5-3.1A6 6 0 0 0 12 3z"/>');
const PLAY = line('<path d="M8 5.5v13l10.5-6.5z"/>');
const BACK = line('<path d="m14 6-6 6 6 6"/>');
const CROSS = line('<path d="m7 7 10 10M17 7 7 17"/>');
const PLUS = line('<path d="M12 5v14M5 12h14"/>');
const fold = (s) => s.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
const COPY = line('<rect x="8" y="8" width="12" height="12" rx="2"/><path d="M16 8V5a1 1 0 0 0-1-1H5a1 1 0 0 0-1 1v10a1 1 0 0 0 1 1h3"/>');
const CHEVRON = '<svg class="chev" viewBox="0 0 24 24" aria-hidden="true"><path d="m6 9 6 6 6-6" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>';

// Emblème de 120 x 64 : un réveil entouré de rayons quand les lumières sont allumées.
const [CX, CY] = [73, 32];
function scene(stage) {
  const rays = Array.from({ length: 16 }, (_, i) => {
    const a = i * Math.PI / 8;
    return `M${(19 * Math.cos(a)).toFixed(2)} ${(19 * Math.sin(a)).toFixed(2)}L${(23.5 * Math.cos(a)).toFixed(2)} ${(23.5 * Math.sin(a)).toFixed(2)}`;
  }).join("");
  return `<g class="${stage}"><circle class="halo" cx="${CX}" cy="${CY}" r="30"/><circle class="halo far" cx="${CX}" cy="${CY}" r="41"/>
  <g transform="translate(${CX} ${CY})">${stage === "allume" ? `<path class="ray" d="${rays}"/>` : '<circle class="track" r="21"/>'}
  <path class="legs" d="M-6.5 8.5-9 11.5M6.5 8.5 9 11.5M-11.5-7-7.5-11M11.5-7 7.5-11"/><circle class="face" r="10"/>${stage === "pause" ? '<path class="hand" d="M-2.5-3.5v7M2.5-3.5v7"/>' : '<path class="hand" d="M0-5.5V0l3.8 2.5"/>'}</g></g>`;
}

const CSS = `
:host{display:block;--moon:#f2b632;
--line:var(--divider-color,#8883);--soft:color-mix(in srgb,var(--primary-text-color,#222) 7%,transparent);--ink:var(--primary-text-color,#222);--mut:var(--secondary-text-color,#666);--card:var(--card-background-color,#fff);--tint:#ff9800}
*{box-sizing:border-box}ha-card{--accent:var(--tint);overflow:hidden;color:var(--ink);font-size:14px;line-height:1.4}
button{font:inherit;color:inherit;cursor:pointer;border:0;background:none;padding:0}button:disabled{cursor:default;opacity:.55}
:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.hero{--pale:color-mix(in srgb,var(--tint) 62%,var(--ink));position:relative;display:flex;align-items:center;min-height:64px;padding:8px 112px 8px 16px;overflow:hidden;background:radial-gradient(circle at calc(100% - 47px) 50%,color-mix(in srgb,var(--tint) 50%,var(--card)),color-mix(in srgb,var(--tint) 15%,var(--card)) 75%)}
.hero svg{position:absolute;right:0;top:50%;width:120px;height:64px;margin-top:-32px;overflow:visible}.head{min-width:0}
.big{font-size:18px;line-height:1.25;font-weight:600;overflow-wrap:break-word}.sub{font-size:13px;color:color-mix(in srgb,var(--ink) 80%,transparent);overflow-wrap:anywhere}
.bar{height:4px;background:var(--tint);overflow:hidden}
.gear svg{width:22px;height:22px}
.body{padding:14px 16px 16px;display:grid;gap:14px}
.cta{display:flex;align-items:center;justify-content:center;gap:9px;width:100%;min-height:48px;border-radius:14px;font-weight:600;font-size:16px;background:color-mix(in srgb,#2196f3 22%,transparent)}.cta svg{width:22px;height:22px}.cta.now{min-height:56px;background:#ff9800;color:#1c1c1c}
.ghost{min-height:44px;padding:6px 14px;border-radius:12px;background:var(--soft)}.row{display:flex;gap:8px;flex-wrap:wrap}.row>*{flex:1}
.warn{border-radius:12px;padding:10px 12px;background:color-mix(in srgb,var(--moon) 20%,transparent);display:grid;gap:10px}
.sum{display:flex;align-items:center;gap:10px;width:100%;min-height:44px;text-align:left}.sum b{flex:1;font-weight:600}.sum>svg{width:22px;height:22px;flex:none;color:var(--mut)}.sum.on>svg:first-child{color:var(--accent)}[aria-expanded=true]>.chev{transform:rotate(180deg)}
.chips{display:flex;flex-wrap:wrap;gap:8px}.chip{display:flex;align-items:center;gap:6px;min-height:34px;padding:5px 12px 5px 8px;border-radius:999px;background:var(--soft);font-size:13px;overflow-wrap:anywhere}.chip svg{width:18px;height:18px;flex:none;color:var(--mut)}.chip.on{background:color-mix(in srgb,var(--moon) 24%,transparent);font-weight:600}.chip.on svg{color:var(--moon)}.chip.mute{border:1px dashed var(--mut);background:none}
.ops{display:grid;gap:8px;border-top:1px solid var(--line);padding-top:6px;margin-bottom:-6px}.note{color:var(--mut);font-size:13px;margin:0}
dl{margin:0;display:grid;grid-template-columns:auto minmax(0,1fr);gap:8px 16px}dt{color:var(--mut)}dd{margin:0;text-align:right;overflow-wrap:anywhere}
.link{min-height:44px;padding:0;text-decoration:underline;text-underline-offset:3px;text-align:left}
.halo{fill:none;stroke:var(--ink);stroke-opacity:.12}.far{stroke-opacity:.07}.track{fill:none;stroke:var(--pale);stroke-opacity:.45;stroke-width:4}.ray,.legs,.hand{fill:none;stroke:var(--pale);stroke-width:2.4;stroke-linecap:round;stroke-linejoin:round}.hand{stroke:#fff;stroke-width:2}.allume .hand{stroke:#1c1c1c}
.face{fill:var(--tint);stroke:var(--pale);stroke-width:1.4}.pause .face{fill:color-mix(in srgb,var(--tint) 60%,transparent)}
.top{display:flex;align-items:center;gap:4px;min-height:48px;padding:0 16px 0 6px;border-bottom:1px solid var(--line)}.top button{display:flex;align-items:center;gap:6px;min-height:44px;padding:0 10px 0 6px;font-size:16px;font-weight:600}.top svg{width:22px;height:22px;color:var(--mut)}
.set{display:grid;gap:6px}.set h3{margin:0 0 0 14px;font-size:13px;font-weight:500;color:var(--mut)}.set+.set{margin-top:4px}
.box{border-radius:14px;background:var(--soft);overflow:hidden}.box>*{display:flex;align-items:center;gap:10px;width:100%;min-height:50px;margin:0;padding:4px 14px;text-align:left;position:relative}.box>*+*::before{content:"";position:absolute;top:0;left:14px;right:0;height:1px;background:var(--line)}
.box .t{flex:1;min-width:0;overflow-wrap:anywhere}.box>button>svg,.box .x svg{width:20px;height:20px;flex:none;color:var(--mut)}.box .x{display:grid;place-items:center;width:44px;height:44px;margin-right:-12px;flex:none}.box .plus{font-weight:600}.box .plus svg{color:var(--ink)}
.tog{cursor:pointer}.tog input{-webkit-appearance:none;appearance:none;flex:none;position:relative;width:46px;height:28px;margin:0;border-radius:14px;background:color-mix(in srgb,var(--ink) 22%,transparent);cursor:pointer;transition:background .2s}.tog input::after{content:"";position:absolute;top:3px;left:3px;width:22px;height:22px;border-radius:50%;background:#fff;box-shadow:0 1px 3px #0006;transition:transform .2s}.tog input:checked{background:#3f7fe0}.tog input:checked::after{transform:translateX(18px)}
.field{-webkit-appearance:none;appearance:none;min-width:0;border:0;border-radius:10px;background:var(--soft);color:var(--ink);font:inherit;font-size:16px;color-scheme:light dark}.field[type=time]{flex:0 0 auto;width:auto;min-width:76px;height:40px;padding:0 10px;text-align:center;font-variant-numeric:tabular-nums}.field[type=time]::-webkit-calendar-picker-indicator{display:none}.field[type=time]::-webkit-date-and-time-value{text-align:center}.field[type=search]{width:100%;height:44px;padding:0 12px}
.box .found{display:block;padding:0 14px}.box .how{display:grid;gap:12px;padding:10px 14px 14px}.how ol{margin:0;padding-left:20px;display:grid;gap:6px;font-size:13px;color:var(--mut)}.how ol b{color:var(--ink);font-weight:600}.how .copy{min-height:44px}
.found{max-height:264px;overflow-y:auto;overscroll-behavior:contain}.add{display:flex;align-items:center;gap:12px;width:100%;min-height:48px;text-align:left}.add span{flex:1;min-width:0;overflow-wrap:anywhere}.add small{display:block;font-size:12px;color:var(--mut)}.add svg{width:22px;height:22px;flex:none;color:var(--mut)}
.lamps{display:grid;margin-top:-4px}.lamp{display:grid;grid-template-columns:18px minmax(0,1fr) minmax(80px,36%) 46px;align-items:center;gap:0 10px;min-height:44px}.lamp b{font-weight:400;overflow-wrap:anywhere}.lamp svg{width:18px;height:18px;color:var(--mut)}.lamp.on svg{color:var(--moon)}
.lamp output{text-align:right;font-size:13px;font-variant-numeric:tabular-nums;color:var(--mut);white-space:nowrap}.lamp small{grid-column:3/-1;text-align:right;font-size:13px;color:var(--mut)}
.lamp input{-webkit-appearance:none;appearance:none;width:100%;height:44px;margin:0;background:none;cursor:pointer;touch-action:pan-y}
.lamp input::-webkit-slider-runnable-track{height:4px;border-radius:2px;background:linear-gradient(90deg,var(--moon) var(--p),var(--line) var(--p))}.lamp input::-webkit-slider-thumb{-webkit-appearance:none;width:18px;height:18px;margin-top:-7px;border-radius:50%;background:#fff;box-shadow:0 1px 4px #0007}
.lamp input::-moz-range-track{height:4px;border-radius:2px;background:linear-gradient(90deg,var(--moon) var(--p),var(--line) var(--p))}.lamp input::-moz-range-thumb{width:18px;height:18px;border:0;border-radius:50%;background:#fff;box-shadow:0 1px 4px #0007}
.foot{display:flex;align-items:center;gap:4px}.foot .sum{flex:1;min-width:0}.foot .gear{flex:none;display:grid;place-items:center;width:44px;height:44px;margin-right:-11px;color:var(--mut)}
.people{display:grid;gap:4px}.man{display:flex;align-items:center;gap:12px;min-height:48px}.man>svg{width:22px;height:22px;flex:none;color:var(--accent)}.man.no>svg{color:var(--mut)}.man>div{flex:1;min-width:0}.man b{font-weight:600}.man p{margin:0;font-size:13px;color:var(--mut)}
.man .hour{font-size:20px;font-weight:600;font-variant-numeric:tabular-nums;white-space:nowrap}.man.no .hour{font-size:14px;font-weight:400;color:var(--mut)}
.steps{display:grid;gap:10px;border-top:1px solid var(--line);padding-top:12px}.steps h3{margin:0;font-size:15px;font-weight:600}.copy{display:flex;align-items:center;gap:10px;width:100%;min-height:48px;padding:8px 12px;border-radius:12px;background:var(--soft);text-align:left}
.copy div{flex:1;min-width:0}.copy code{display:block;overflow-wrap:break-word!important;font-size:12px;color:var(--mut);overflow-wrap:anywhere}.copy svg{width:20px;height:20px;flex:none;color:var(--mut)}
`;

const TOOTH = "M10.6 2h2.8l.5 2.6 1.9.8 2.2-1.5 2 2-1.5 2.2.8 1.9 2.7.5v2.8l-2.7.5-.8 1.9 1.5 2.2-2 2-2.2-1.5-1.9.8-.5 2.8h-2.8l-.5-2.7-1.9-.8-2.2 1.5-2-2 1.5-2.2-.8-1.9L2 13.4v-2.8l2.7-.5.8-1.9L4 6l2-2 2.2 1.5 1.9-.8z";
const GEAR = `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="${TOOTH}" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/><circle cx="12" cy="12" r="3.2" fill="none" stroke="currentColor" stroke-width="1.8"/></svg>`;

class ReveilCard extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._tab = "reveil";
    this._html = {};
    this._wait = {}; // réglages envoyés, pas encore confirmés par Home Assistant
    this._query = "";
  }

  static getStubConfig() { return {}; }

  static getConfigForm() {
    return {
      schema: [{ name: "compact", selector: { boolean: {} } }],
      computeLabel: () => "Version compacte (sans la liste des lumières)",
    };
  }

  setConfig(config) { this._config = config; this._html = {}; if (this._hass) this._render(); }
  getCardSize() { return this._config?.compact ? 3 : 5; }
  getGridOptions() { return { columns: 12, min_columns: 6 }; }

  connectedCallback() {
    if (this._bound) return;
    this._bound = true;
    const root = this.shadowRoot;
    root.addEventListener("click", (e) => this._click(e));
    root.addEventListener("input", (e) => {
      if (e.target.dataset.level) this._slide(e.target);
      else if (e.target.id === "query") { this._query = e.target.value; this._find(); }
    });
    root.addEventListener("change", (e) => {
      const { id, dataset, checked } = e.target;
      if (dataset.level) this._drop(e.target);
      else if (dataset.person) this._set("persons", checked ? [...this._value("persons"), dataset.person] : this._value("persons").filter((p) => p !== dataset.person));
      else if (dataset.flag) this._set(dataset.flag, checked);
      else if ("active" in dataset) this._set("active", checked);
    });
    // La roulette d'heure de l'iPhone se fermerait si la carte se redessinait : on envoie en la quittant.
    root.addEventListener("focusin", (e) => { if (e.target.dataset.time) this._drag = true; });
    root.addEventListener("focusout", (e) => {
      const { time } = e.target.dataset;
      if (!time) return;
      this._drag = false;
      this._html.body = null;
      if (e.target.value && e.target.value !== this._value(time)) this._set(time, e.target.value);
      else setTimeout(() => this._render(), 300);
    });
  }

  _value(key) {
    if (key in this._wait) return this._wait[key];
    const a = this._state.attributes;
    return key === "lights" ? a.lights.map((l) => l.id) : key === "persons" ? a.people.map((p) => p.id) : a[key];
  }

  // Affiche le choix tout de suite ; il est rendu à Home Assistant dès que celui-ci l'a repris.
  async _set(key, value) {
    this._wait[key] = value;
    this._render();
    const done = key === "active"
      ? await this._call("switch", value ? "turn_on" : "turn_off", { entity_id: this._entity("switch", "switch.reveil_actif") })
      : await this._call(DOMAIN, "configure", { [key]: value });
    setTimeout(() => {
      if (this._wait[key] !== value) return;
      delete this._wait[key];
      this._html.body = null;
      this._render();
    }, done ? 1000 : 0);
  }

  // Lumières à ajouter ; les prises et interrupteurs n'apparaissent qu'en cherchant.
  _find() {
    const box = this.shadowRoot.getElementById("found");
    if (!box) return;
    const { states, entities = {}, devices = {}, areas = {} } = this._hass;
    const chosen = this._value("lights");
    const own = entities[this._state.entity_id]?.device_id;
    const words = fold(this._query).split(/\s+/).filter(Boolean);
    const list = Object.values(states).filter((s) => {
      const e = entities[s.entity_id];
      return (s.entity_id.startsWith("light.") || (words.length && s.entity_id.startsWith("switch.") && s.entity_id !== "switch.reveil_actif"))
        && !chosen.includes(s.entity_id) && !e?.hidden && !e?.entity_category && !(own && e?.device_id === own);
    }).map((s) => {
      const e = entities[s.entity_id];
      return { id: s.entity_id, name: s.attributes.friendly_name || s.entity_id, area: areas[e?.area_id ?? devices[e?.device_id]?.area_id]?.name ?? "" };
    }).filter((l) => words.every((w) => fold(`${l.name} ${l.area} ${l.id}`).includes(w)))
      .sort((x, y) => x.area.localeCompare(y.area, "fr") || x.name.localeCompare(y.name, "fr"));
    box.innerHTML = list.slice(0, 60).map((l) => `<button class="add" data-do="add" data-arg="${esc(l.id)}"><span>${esc(l.name)}<small>${esc(l.area || l.id)}</small></span>${PLUS}</button>`).join("")
      || `<p class="note">${words.length ? "Rien trouvé." : "Aucune autre lumière. Cherche un nom pour voir aussi les prises et interrupteurs."}</p>`;
  }

  // Pendant le geste, seul l'affichage suit ; la valeur part quand le doigt se lève.
  _slide(input) {
    this._drag = true;
    input.style.setProperty("--p", `${(input.value - 5) / 0.95}%`);
    input.closest(".lamp").querySelector("output").textContent = `${input.value} %`;
  }

  async _drop(input) {
    const key = `level:${input.dataset.level}`;
    const value = Number(input.value);
    this._drag = false;
    this._wait[key] = value;
    const done = await this._call(DOMAIN, "configure", { levels: { [input.dataset.level]: value } });
    setTimeout(() => {
      if (this._wait[key] !== value) return;
      delete this._wait[key];
      this._html.body = null;
      this._render();
    }, done ? 1000 : 0);
  }

  set hass(hass) {
    const before = this._state;
    this._hass = hass;
    const known = hass.states["sensor.reveil_etat"];
    this._state = known?.attributes.integration === DOMAIN ? known
      : Object.values(hass.states).find((s) => s.entity_id.startsWith("sensor.") && s.attributes.integration === DOMAIN);
    if (before !== this._state || !this._html.head) this._render();
  }

  _toast(message) { this.dispatchEvent(new CustomEvent("hass-notification", { bubbles: true, composed: true, detail: { message } })); }

  async _call(domain, service, data = {}) {
    try {
      await this._hass.callService(domain, service, data, undefined, false); // l'erreur est affichée ici
      return true;
    } catch (err) {
      this._toast((err?.message || "Action refusée").replace(/^Validation error: /, ""));
      return false;
    }
  }

  // navigator.clipboard n'existe pas quand HA est ouvert en http.
  async _copy(text) {
    let done = false;
    try { await navigator.clipboard.writeText(text); done = true; } catch {
      const area = document.createElement("textarea");
      area.value = text;
      area.readOnly = true;
      area.style.cssText = "position:fixed;top:0;opacity:0;font-size:16px";
      document.body.append(area);
      area.select();
      area.setSelectionRange(0, text.length);
      done = document.execCommand("copy");
      area.remove();
    }
    this._toast(done ? "Texte copié" : "Copie impossible : sélectionne le texte à la main");
  }

  // Une entité peut avoir été renommée : on la retrouve par son appareil.
  _entity(domain, known) {
    if (this._hass.states[known]) return known;
    const all = this._hass.entities ?? {};
    const device = all[this._state.entity_id]?.device_id;
    return Object.values(all).find((e) => device && e.device_id === device && e.entity_id.startsWith(`${domain}.`))?.entity_id ?? known;
  }

  async _click(e) {
    const b = e.target.closest("[data-do]");
    if (!b || b.disabled) return;
    const { do: act, arg } = b.dataset;
    if (act === "tab") { this._tab = arg; this._pick = this._help = false; }
    else if (act === "help") this._help = !this._help;
    else if (act === "pick") { this._pick = !this._pick; this._query = ""; }
    else if (act === "add") { this._pick = true; return this._set("lights", [...this._value("lights"), arg]); }
    else if (act === "remove") return this._set("lights", this._value("lights").filter((l) => l !== arg));
    else if (act === "all") this._all = !this._all;
    else if (act === "copy") return this._copy(arg);
    else if (act === "active") await this._call("switch", arg, { entity_id: this._entity("switch", "switch.reveil_actif") });
    else await this._call(DOMAIN, act);
    this._render();
  }

  _put(id, html) {
    if (this._html[id] === html) return;
    this._html[id] = html;
    this.shadowRoot.getElementById(id).innerHTML = html;
  }

  _render() {
    if (!this._config || !this._hass || this._drag) return;
    const root = this.shadowRoot;
    if (!root.getElementById("body")) {
      root.innerHTML = `<style>${CSS}</style><ha-card><div class="hero"><div class="head" id="head" role="status"></div><svg viewBox="0 0 120 64" aria-hidden="true" id="scene"></svg></div><div id="bar"></div><div id="tabs"></div><div class="body" id="body"></div></ha-card>`;
      this._html = {};
    }
    const st = this._state;
    if (!st?.attributes.people) {
      this._put("scene", scene("pause"));
      this._put("head", '<div class="big">Lumières au réveil</div>');
      this._put("bar", ""); this._put("tabs", "");
      return this._put("body", `<p class="note">${st ? "L'intégration démarre…" : "Ajoute d'abord l'intégration « Lumières au réveil » dans Paramètres → Appareils et services."}</p>`);
    }
    const a = st.attributes;
    const stage = st.state in TINTS ? st.state : "pret";
    root.querySelector("ha-card").style.setProperty("--tint", TINTS[stage]);
    this._put("scene", scene(stage));
    this._put("head", this._head(stage, a));
    this._put("bar", `<div class="bar"></div>`);
    const settings = this._tab === "reglages";
    this._put("tabs", settings ? `<div class="top"><button data-do="tab" data-arg="reveil" aria-label="Retour">${BACK}Réglages</button></div>` : "");
    const top = root.getElementById("found")?.scrollTop;
    this._put("body", settings ? this._reglages() : this._people(a, stage) + (stage === "pause" ? '<button class="ghost" data-do="active" data-arg="turn_on">Reprendre</button>' : "") + this._lights(a));
    const found = root.getElementById("found");
    if (found && !found.childElementCount) {
      root.getElementById("query").value = this._query;
      this._find();
      found.scrollTop = top ?? 0;
    }
  }

  _head(stage, a) {
    const text = (title, sub) => `<div class="big">${title}</div>${sub ? `<div class="sub">${sub}</div>` : ""}`;
    const n = a.lights.length;
    if (stage === "pause") return text("En pause", "Les réveils n'allument rien");
    if (!n) return text("Aucune lumière choisie", "Touche la roue crantée");
    if (stage === "pret") return text("Prêt", `${n} lumière${n > 1 ? "s" : ""}, de ${hour(a.start)} à ${hour(a.end)}`);
    const by = a.people.find((p) => p.result === "allume" && day(p.at) === "aujourd'hui");
    return text("Lumières allumées", by ? `À ${clock(by.at)}, réveil ${esc(de(by.name))}` : "");
  }

  _people(a, stage) {
    const results = { allume: "A allumé les lumières", deja: "Rien à faire : lumières déjà allumées", absent: "Rien allumé : hors de la maison", jour: "Rien allumé : il faisait déjà jour", vide: "Rien allumé : aucune lumière choisie", pause: "Rien allumé : en pause", heure: "Rien allumé : hors de la plage horaire" };
    return `<div class="people">${a.people.map((p) => `<div class="man${p.result === "allume" && stage !== "pause" ? "" : " no"}">${ALARM}<div><b>${esc(p.name)}</b><p>${p.at ? results[p.result] ?? "" : "L'iPhone n'a encore rien envoyé"}</p></div>${p.at ? `<span class="hour">${day(p.at) === "aujourd'hui" ? "" : `${day(p.at)}, `}${clock(p.at)}</span>` : ""}</div>`).join("") || '<p class="note">Choisis qui a un réveil dans les réglages.</p>'}</div>`;
  }

  _lights(a) {
    const n = a.lights.filter((l) => l.on).length;
    const total = `${a.lights.length || "Aucune"} lumière${a.lights.length > 1 ? "s" : ""}`;
    const title = `${BULB}<b>${n ? `${n} allumée${n > 1 ? "s" : ""} sur ${a.lights.length}` : total}</b>`;
    const lamp = (l) => {
      const level = this._wait[`level:${l.id}`] ?? l.level;
      const right = l.silent ? "<small>Ne répond pas</small>" : level === null ? "<small>Sans variation</small>"
        : `<input type="range" data-level="${esc(l.id)}" aria-label="Luminosité, ${esc(l.name)}" min="5" max="100" step="5" value="${level}" style="--p:${Math.max(0, (level - 5) / 0.95)}%"><output>${level} %</output>`;
      return `<div class="lamp${l.on ? " on" : ""}">${BULB}<b>${esc(l.name)}</b>${right}</div>`;
    };
    const folded = this._config.compact || !a.lights.length;
    const shown = folded ? [] : this._all ? a.lights : a.lights.filter((l) => l.silent);
    return `<div class="ops"><div class="foot">${folded ? `<div class="sum${n ? " on" : ""}">${title}</div>` : `<button class="sum${n ? " on" : ""}" data-do="all" aria-expanded="${!!this._all}">${title}${CHEVRON}</button>`}<button class="gear" data-do="tab" data-arg="reglages" aria-label="Réglages">${GEAR}</button></div>${shown.length ? `<div class="lamps">${shown.map(lamp).join("")}</div>` : ""}</div>`;
  }

  // Mode d'emploi, replié : il ne sert qu'une fois par téléphone.
  _iphone(persons, name) {
    if (!persons.length) return "";
    const copies = persons.map((id) => {
      const code = esc(JSON.stringify({ person: id }));
      return `<button class="copy" data-do="copy" data-arg="${code}"><div><b>Copier le texte ${esc(de(name(id)))}</b><code>${code}</code></div>${COPY}</button>`;
    }).join("");
    const how = `<div class="how"><ol><li>App <b>Raccourcis</b>, Automatisation, nouvelle automatisation <b>Alarme</b>.</li><li>Coche <b>Sonne</b> et <b>Exécuter immédiatement</b>.</li><li>Ajoute l'action Home Assistant <b>Perform action</b> et choisis <b>reveil.wake</b>.</li><li>Colle le texte de la personne dans <b>Action data</b>.</li></ol>${copies}</div>`;
    return `<div class="set"><h3>iPhone</h3><div class="box"><button data-do="help" aria-expanded="${!!this._help}"><span class="t">Relier un iPhone</span>${CHEVRON}</button>${this._help ? how : ""}</div></div>`;
  }

  _reglages() {
    const { states } = this._hass;
    const name = (id) => states[id]?.attributes.friendly_name || id;
    const lights = this._value("lights");
    const persons = this._value("persons");
    const everyone = [...new Set([...Object.keys(states).filter((id) => id.startsWith("person.") && !/mqtt/i.test(`${id} ${name(id)}`)), ...persons])].sort((x, y) => name(x).localeCompare(name(y), "fr"));
    const toggle = (data, on, label) => `<label class="tog"><span class="t">${label}</span><input type="checkbox" role="switch" ${data}${on ? " checked" : ""}></label>`;
    const time = (key, label) => `<input class="field" type="time" aria-label="${label}" data-time="${key}" value="${this._value(key)}">`;
    const section = (title, rows) => `<div class="set"><h3>${title}</h3><div class="box">${rows}</div></div>`;
    const picking = this._pick || !lights.length;
    const active = this._wait.active ?? this._state.state !== "pause";
    return `<div class="set"><div class="box">${toggle("data-active", active, "Allumer au réveil")}<button data-do="test"><span class="t">Essayer maintenant</span>${PLAY}</button></div></div>`
      + section("Lumières", lights.map((id) => `<div><span class="t">${esc(name(id))}</span><button class="x" data-do="remove" data-arg="${esc(id)}" aria-label="Retirer ${esc(name(id))}">${CROSS}</button></div>`).join("")
        + (picking ? '<div><input class="field" id="query" type="search" placeholder="Chercher une lumière" aria-label="Chercher une lumière" autocomplete="off"></div><div class="found" id="found"></div>' : "")
        + (lights.length ? `<button class="plus" data-do="pick">${picking ? "" : PLUS}<span class="t">${picking ? "Terminé" : "Ajouter une lumière"}</span></button>` : ""))
      + section("Réveils", (everyone.map((id) => toggle(`data-person="${esc(id)}"`, persons.includes(id), esc(name(id)))).join("") || '<p class="note">Aucune personne dans Home Assistant.</p>')
        + `<div><span class="t">Plage horaire</span>${time("start", "Début de la plage")}<span>à</span>${time("end", "Fin de la plage")}</div>`)
      + section("Allumer seulement", toggle('data-flag="skip_daylight"', this._value("skip_daylight"), "S'il fait encore nuit") + toggle('data-flag="skip_away"', this._value("skip_away"), "Si la personne est à la maison"))
      + this._iphone(persons, name);
  }
}

if (!customElements.get("reveil-card")) {
  customElements.define("reveil-card", ReveilCard);
  window.customCards = window.customCards || [];
  window.customCards.push({ type: "reveil-card", name: "Lumières au réveil", description: "Allume les lumières quand le réveil de l'iPhone sonne", preview: true });
  console.info(`reveil-card ${VERSION}`);
}
