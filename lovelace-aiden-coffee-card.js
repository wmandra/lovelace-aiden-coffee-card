// aiden-coffee-card
// Status, brew progress, next scheduled brew and a start button for a Fellow
// Aiden coffee brewer, using the entities of the Fellow Aiden integration.
//
//   type: custom:aiden-coffee-card
//   entity_prefix: kitchen_aiden        # sensor.kitchen_aiden_brew_phase, ...
//   device_id: abc123                   # or pick the device (entities are found by name)
//                                       # (leave both out when there is one Aiden)
//   name: Aiden                         # optional heading
//   layout: full                        # full | compact | wide
//   only_when_active: false             # hide the card while the brewer is ready
//   control: true                       # show the start button
//   confirm: true                       # ask before starting a brew
//   show:                               # every item defaults to true
//     profile: true
//     basket: true
//     next_brew: true
//     instant_water: true
//     chips: true                       # heater, pump and lid while they matter
//     last_brew: true
//     firmware: true
//   next_brew_as_given: false           # read the clock time as given, ignoring its offset
//   width: 70%                          # px or a CSS length; default is the full width
//   height: 300                         # px or a CSS length, or auto; extra content is clipped
//   margin: 0 30% 0 0                   # px or CSS shorthand ("0 auto" centers a narrower card)
//   padding: 10px 16px 16px             # px or CSS shorthand; default 16px
//   labels:                             # text per state or phase
//     ready: Ready
//     bloom: Bloom
//   entities:                           # overrides, only when discovery misses one
//     brew_phase: sensor.my_phase
//   tap_action: { action: more-info }   # also hold_action, double_tap_action
//   conditions:                         # change any option while the screen matches
//     - condition: screen
//       max_width: 767                    # and/or min_width, media_query
//       options: { height: auto, show: { last_brew: false } }
//   colors:                             # CSS colors, or bare theme names (red, primary)
//     ready: ...  brewing: ...  attention: ...  cleaning: ...  offline: ...
//     icon: ...  accent: ...  secondary: ...
//
// Entity roles: brew_phase, brewing, cleaning, rinsing, brew_error,
// missing_water, cloud, heater, pump, lid, firmware, profile, basket,
// next_brew, instant_water, last_brew_time, last_brew_duration, schedule,
// start_button. A missing role is skipped.

const ROLES = {
  brew_phase: ["sensor", "_brew_phase"],
  brewing: ["binary_sensor", "_brewing"],
  cleaning: ["binary_sensor", "_cleaning"],
  rinsing: ["binary_sensor", "_rinsing"],
  brew_error: ["binary_sensor", "_brew_error"],
  missing_water: ["binary_sensor", "_missing_water"],
  cloud: ["binary_sensor", "_cloud_connection"],
  heater: ["binary_sensor", "_heater"],
  pump: ["binary_sensor", "_pump"],
  lid: ["binary_sensor", "_lid"],
  firmware: ["binary_sensor", "_firmware_update_available"],
  profile: ["sensor", "_current_profile"],
  basket: ["sensor", "_basket"],
  next_brew: ["sensor", "_next_scheduled_brew"],
  instant_water: ["sensor", "_instant_brew_water"],
  last_brew_time: ["sensor", "_last_brew_time"],
  last_brew_duration: ["sensor", "_last_brew_duration"],
  schedule: ["calendar", "_brew_schedule"],
  start_button: ["button", "_start_instant_brew"],
};

// The phases of one brew, in order. "brewing" and "paused" carry no position.
const STEPS = [
  "bloom",
  "pulse_1", "pulse_2", "pulse_3", "pulse_4", "pulse_5",
  "pulse_6", "pulse_7", "pulse_8", "pulse_9", "pulse_10",
  "drip_finish",
];

const DEFAULT_LABELS = {
  ready: "Ready",
  brewing: "Brewing",
  paused: "Paused",
  cleaning: "Cleaning",
  attention: "Needs attention",
  offline: "Offline",
  bloom: "Bloom",
  drip_finish: "Finishing",
};

const DEFAULT_SHOW = {
  profile: true,
  basket: true,
  next_brew: true,
  instant_water: true,
  chips: true,
  last_brew: true,
  firmware: true,
};

const DEFAULT_COLORS = {
  ready: "var(--success-color, #43a047)",
  brewing: "var(--warning-color, #ffa600)",
  attention: "var(--error-color, #db4437)",
  cleaning: "var(--info-color, #4285f4)",
  offline: "var(--disabled-text-color, #9e9e9e)",
  icon: "var(--state-icon-color, var(--primary-text-color))",
  accent: "var(--primary-color)",
  secondary: "var(--secondary-text-color)",
};

const BAD = ["unknown", "unavailable", "", "none"];

const esc = (s) =>
  String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

// Sizes and spacing: a number is pixels; a string is one to four CSS lengths
// (px, rem, em, %, vh, vw, dvh, svh, lvh, vmin, vmax, calc(...), var(...), and
// 0). `auto` is accepted where it makes sense, negative values only for margin.
const CSS_LENGTH = /^-?(?:\d+\.?\d*|\.\d+)(?:px|rem|em|%|vh|vw|dvh|svh|lvh|vmin|vmax)$/;

function cssTokens(text) {
  const out = [];
  let depth = 0;
  let cur = "";
  for (const ch of text.trim()) {
    if (ch === "(") depth++;
    if (ch === ")") depth--;
    if (/\s/.test(ch) && depth === 0) {
      if (cur) out.push(cur);
      cur = "";
    } else {
      cur += ch;
    }
  }
  if (cur) out.push(cur);
  return out;
}

// Returns the CSS value for a size option, or null when it is not set. Throws
// a readable error for anything else.
function cssBox(value, name, { max = 1, auto = false, negative = false } = {}) {
  if (value === undefined || value === null || value === "") return null;
  const bad = () =>
    new Error(
      `aiden-coffee-card: '${name}' must be a number of pixels or ${max > 1 ? "one to four CSS lengths" : "a CSS length"} such as ${max > 1 ? '16, "0 auto" or "0 30% 0 0"' : '300, "70%" or "calc(100% - 20px)"'}.`
    );
  const tokens = typeof value === "number" ? [String(value)] : typeof value === "string" ? cssTokens(value) : [];
  if (!tokens.length || tokens.length > max) throw bad();
  const out = tokens.map((tok) => {
    if (/^-?(?:\d+\.?\d*|\.\d+)$/.test(tok)) {
      const n = Number(tok);
      if (n < 0 && !negative) throw bad();
      if (n === 0 && name === "width") throw bad();
      return n === 0 ? "0" : `${n}px`;
    }
    if (CSS_LENGTH.test(tok)) {
      if (tok.startsWith("-") && !negative) throw bad();
      return tok;
    }
    if (tok === "auto" && auto) return tok;
    if (/^(calc|var|min|max|clamp)\(.+\)$/.test(tok)) return tok;
    throw bad();
  });
  return out.join(" ");
}

// The card's config with its defaults, from the options as written. Throws a
// readable error for anything wrong.
function buildConfig(config) {
  if (config.layout && !["full", "compact", "wide"].includes(config.layout)) {
    throw new Error("aiden-coffee-card: 'layout' must be full, compact or wide.");
  }
  if (config.entities && typeof config.entities !== "object") {
    throw new Error("aiden-coffee-card: 'entities' must be a mapping of role to entity id.");
  }
  if (config.entities) {
    Object.keys(config.entities).forEach((k) => {
      if (!ROLES[k]) throw new Error(`aiden-coffee-card: unknown entity role '${k}'.`);
    });
  }
  cssBox(config.width, "width", { auto: true });
  cssBox(config.height, "height", { auto: true });
  cssBox(config.margin, "margin", { max: 4, auto: true, negative: true });
  cssBox(config.padding, "padding", { max: 4 });
  const { conditions: _c, ...own } = config;
  return {
    layout: "full",
    control: true,
    confirm: true,
    only_when_active: false,
    next_brew_as_given: false,
    ...own,
    show: { ...DEFAULT_SHOW, ...(config.show || {}) },
    labels: { ...DEFAULT_LABELS, ...(config.labels || {}) },
    colors: { ...DEFAULT_COLORS, ...(config.colors || {}) },
  };
}

// `conditions`: [{condition: screen, min_width / max_width / media_query, options: {...}}]
const MERGED_OPTIONS = ["show", "labels", "colors", "entities"];

function conditionLength(v, where, key) {
  if (typeof v === "number" && v >= 0) return `${v}px`;
  if (typeof v === "string" && /^\s*\d+(\.\d+)?\s*(px|em|rem)?\s*$/.test(v)) return /[a-z]/i.test(v) ? v.trim() : `${v.trim()}px`;
  throw new Error(`aiden-coffee-card: ${where}: '${key}' must be a number of pixels or a CSS length.`);
}

function normalizeConditions(raw) {
  if (raw === undefined || raw === null) return [];
  if (!Array.isArray(raw)) throw new Error("aiden-coffee-card: 'conditions' must be a list.");
  return raw.map((c, i) => {
    const where = `Condition ${i + 1}`;
    if (!c || typeof c !== "object" || Array.isArray(c) || c.condition !== "screen") {
      throw new Error(`aiden-coffee-card: ${where} needs 'condition: screen'.`);
    }
    const parts = [];
    for (const k of ["min_width", "max_width"]) {
      if (c[k] !== undefined && c[k] !== null) parts.push(`(${k.replace("_", "-")}: ${conditionLength(c[k], where, k)})`);
    }
    if (c.media_query) parts.push(String(c.media_query));
    if (!parts.length) throw new Error(`aiden-coffee-card: ${where} needs 'min_width', 'max_width' or 'media_query'.`);
    const o = c.options;
    if (!o || typeof o !== "object" || Array.isArray(o) || !Object.keys(o).length) {
      throw new Error(`aiden-coffee-card: ${where} needs 'options'.`);
    }
    for (const k of ["type", "conditions"]) {
      if (k in o) throw new Error(`aiden-coffee-card: ${where}: '${k}' cannot be set by a condition.`);
    }
    return { query: parts.join(" and "), options: o };
  });
}

// `show`, `labels`, `colors` and `entities` merge into the card's own; every
// other option replaces it.
function mergeOptions(base, options) {
  const out = { ...base };
  for (const k of Object.keys(options)) {
    const v = options[k];
    out[k] =
      MERGED_OPTIONS.includes(k) && v && typeof v === "object" && !Array.isArray(v)
        ? { ...(base[k] || {}), ...v }
        : v;
  }
  return out;
}

function queryMatches(q) {
  try {
    return !!(window.matchMedia && window.matchMedia(q).matches);
  } catch (e) {
    return false;
  }
}

class AidenCoffeeCard extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._config = undefined;
    this._hass = undefined;
    this._ids = {};
    this._idsKey = "";
    this._snapshot = [];
    this._confirming = false;
    this._confirmTimer = undefined;
    this._lastIdx = -1;
  }

  setConfig(config) {
    if (!config || typeof config !== "object") {
      throw new Error("aiden-coffee-card: invalid configuration.");
    }
    const conds = normalizeConditions(config.conditions);
    buildConfig(config);
    // Every condition must give a valid card on its own.
    conds.forEach((c, i) => {
      try {
        buildConfig(mergeOptions(config, c.options));
      } catch (e) {
        throw new Error(`${e.message.replace(/\.$/, "")} (in condition ${i + 1}).`);
      }
    });
    this._raw = config;
    this._conds = conds;
    this._config = buildConfig(this._merged());
    this._sig = JSON.stringify(this._config);
    this._idsKey = "";
    this._snapshot = [];
    this._watch();
    this._build();
  }

  // The config now: the card's own, changed by every condition that holds, in order.
  _merged() {
    let out = this._raw;
    for (const c of this._conds || []) {
      if (queryMatches(c.query)) out = mergeOptions(out, c.options);
    }
    return out;
  }

  // The screen sizes in the conditions, followed live.
  _watch() {
    this._unwatch();
    if (!this.isConnected || !window.matchMedia || !(this._conds || []).length) return;
    this._mqls = [];
    this._onMql = () => this._reapply();
    for (const c of this._conds) {
      try {
        const m = window.matchMedia(c.query);
        m.addEventListener("change", this._onMql);
        this._mqls.push(m);
      } catch (e) {
        /* a bad query never matches */
      }
    }
  }

  _unwatch() {
    (this._mqls || []).forEach((m) => m.removeEventListener("change", this._onMql));
    this._mqls = [];
  }

  _reapply() {
    if (!this._raw) return;
    const next = buildConfig(this._merged());
    const sig = JSON.stringify(next);
    if (sig === this._sig) return;
    this._config = next;
    this._sig = sig;
    this._idsKey = "";
    this._snapshot = [];
    this._build();
  }

  connectedCallback() {
    this._watch();
    this._reapply();
  }

  disconnectedCallback() {
    this._unwatch();
  }

  set hass(hass) {
    this._hass = hass;
    if (!this._config) return;
    this._resolve();
    const now = this._watched().map((id) => hass.states[id]);
    const changed =
      now.length !== this._snapshot.length || now.some((s, i) => s !== this._snapshot[i]);
    if (changed) {
      this._snapshot = now;
      this._render();
    }
  }

  _compact() {
    return this._config.layout === "compact";
  }

  _wide() {
    return this._config.layout === "wide";
  }

  getCardSize() {
    return this._compact() ? 2 : this._wide() ? 3 : 5;
  }

  getGridOptions() {
    if (this._compact()) return { columns: 12, min_columns: 4, rows: 2, min_rows: 1 };
    if (this._wide()) return { columns: 12, min_columns: 4, rows: 3, min_rows: 2 };
    return { columns: 12, min_columns: 4, rows: 5, min_rows: 3 };
  }

  // ----- entity discovery -------------------------------------------------

  _resolve() {
    const hass = this._hass;
    // Resolve again when the entity registry object changes, and keep trying
    // while nothing has been found yet (states can arrive after the card).
    const ref = hass.entities;
    if (this._idsKey === "done" && this._entitiesRef === ref && Object.keys(this._ids).length) return;
    this._idsKey = "done";
    this._entitiesRef = ref;

    let prefix = this._config.entity_prefix;
    let deviceEntities;
    if (!prefix && this._config.device_id && hass.entities) {
      deviceEntities = Object.keys(hass.entities).filter(
        (id) => hass.entities[id].device_id === this._config.device_id
      );
    }
    if (!prefix && !deviceEntities && !(this._config.entities || {}).brew_phase) {
      const found = Object.keys(hass.states)
        .map((id) => /^sensor\.(.+)_brew_phase$/.exec(id))
        .filter(Boolean);
      if (found.length >= 1) prefix = found[0][1];
    }

    const ids = {};
    Object.entries(ROLES).forEach(([role, [domain, suffix]]) => {
      const given = (this._config.entities || {})[role];
      if (given) {
        ids[role] = given;
      } else if (prefix) {
        const id = `${domain}.${prefix}${suffix}`;
        if (hass.states[id]) ids[role] = id;
      } else if (deviceEntities) {
        const id = deviceEntities.find((e) => e.startsWith(`${domain}.`) && e.endsWith(suffix));
        if (id) ids[role] = id;
      }
    });
    this._ids = ids;
    this._snapshot = [];
  }

  _watched() {
    return Object.values(this._ids);
  }

  _st(role) {
    const id = this._ids[role];
    return id && this._hass ? this._hass.states[id] : undefined;
  }

  _on(role) {
    const s = this._st(role);
    return !!s && s.state === "on";
  }

  _val(role) {
    const s = this._st(role);
    return s && !BAD.includes(s.state) ? s.state : undefined;
  }

  // ----- state -----------------------------------------------------------

  _color(value) {
    const passthrough = ["transparent", "inherit", "currentcolor", "initial", "unset"];
    if (
      typeof value === "string" &&
      /^[a-z]+(-[a-z]+)*$/i.test(value) &&
      !passthrough.includes(value.toLowerCase())
    ) {
      return `var(--${value}-color)`;
    }
    return value;
  }

  _label(key) {
    const labels = this._config.labels;
    if (labels[key] !== undefined) return labels[key];
    const pulse = /^pulse_(\d+)$/.exec(key);
    if (pulse) return `Pulse ${pulse[1]}`;
    return key.replace(/_/g, " ").replace(/^\w/, (m) => m.toUpperCase());
  }

  _model() {
    const phaseState = this._st("brew_phase");
    const phase = phaseState ? phaseState.state : undefined;
    const cloud = this._st("cloud");
    const brewingState = this._st("brewing");
    const noData =
      (!phaseState || phaseState.state === "unavailable") &&
      (!brewingState || brewingState.state === "unavailable");
    const idx = STEPS.indexOf(phase);
    if (idx >= 0) this._lastIdx = idx;
    if (phase === "idle" || !phase || BAD.includes(phase)) {
      if (!this._on("brewing")) this._lastIdx = -1;
    }

    let kind = "ready";
    if (noData || (cloud && cloud.state === "off")) kind = "offline";
    else if (this._on("brew_error") || this._on("missing_water")) kind = "attention";
    else if (this._on("cleaning") || this._on("rinsing")) kind = "cleaning";
    else if (phase === "paused") kind = "paused";
    else if (this._on("brewing") || idx >= 0 || phase === "brewing") kind = "brewing";

    let progress = null; // 0..1, or null for none
    let phaseText = "";
    if (kind === "brewing" || kind === "paused") {
      const at = kind === "paused" ? this._lastIdx : idx;
      if (at >= 0) {
        progress = (at + 1) / STEPS.length;
        phaseText = `Step ${at + 1} of ${STEPS.length} · ${this._label(STEPS[at])}`;
      } else if (kind === "paused") {
        phaseText = this._label("paused");
      } else {
        phaseText = this._label("brewing");
      }
      if (kind === "paused" && at >= 0) phaseText += " (paused)";
    }
    return { kind, phase, progress, phaseText, indeterminate: progress === null && kind === "brewing" };
  }

  // ----- formatting ------------------------------------------------------

  _lang() {
    return (this._hass && this._hass.locale && this._hass.locale.language) || undefined;
  }

  _tz() {
    return (this._hass && this._hass.config && this._hass.config.time_zone) || undefined;
  }

  _dayParts(date, tz) {
    const f = new Intl.DateTimeFormat("en-CA", {
      timeZone: tz,
      year: "numeric",
      month: "2-digit",
      day: "2-digit",
    }).formatToParts(date);
    const g = (t) => Number(f.find((p) => p.type === t).value);
    return { y: g("year"), m: g("month"), d: g("day") };
  }

  _formatNext(iso) {
    const lang = this._lang();
    let parts;
    let clockDate;
    let tz = this._tz();
    const m = /^(\d{4})-(\d\d)-(\d\d)T(\d\d):(\d\d)/.exec(iso);
    if (this._config.next_brew_as_given && m) {
      parts = { y: +m[1], m: +m[2], d: +m[3] };
      clockDate = new Date(Date.UTC(+m[1], +m[2] - 1, +m[3], +m[4], +m[5]));
      tz = "UTC";
    } else {
      clockDate = new Date(iso);
      if (isNaN(clockDate.getTime())) return undefined;
      parts = this._dayParts(clockDate, tz);
    }
    const now = this._dayParts(new Date(), this._tz());
    const dn = (p) => Date.UTC(p.y, p.m - 1, p.d) / 86400000;
    const diff = Math.round(dn(parts) - dn(now));
    const time = new Intl.DateTimeFormat(lang, {
      timeZone: tz,
      hour: "numeric",
      minute: "2-digit",
    }).format(clockDate);
    let day;
    if (diff === 0) day = "Today";
    else if (diff === 1) day = "Tomorrow";
    else if (diff > 1 && diff < 7) {
      day = new Intl.DateTimeFormat(lang, { timeZone: tz, weekday: "short" }).format(clockDate);
    } else {
      day = new Intl.DateTimeFormat(lang, { timeZone: tz, month: "short", day: "numeric" }).format(
        clockDate
      );
    }
    return `${day} ${time}`;
  }

  _formatLast() {
    const when = this._val("last_brew_time");
    if (!when) return undefined;
    const d = new Date(when);
    if (isNaN(d.getTime())) return undefined;
    const lang = this._lang();
    const tz = this._tz();
    const now = this._dayParts(new Date(), tz);
    const then = this._dayParts(d, tz);
    const same = now.y === then.y && now.m === then.m && now.d === then.d;
    const time = new Intl.DateTimeFormat(lang, { timeZone: tz, hour: "numeric", minute: "2-digit" }).format(d);
    const day = same
      ? ""
      : new Intl.DateTimeFormat(lang, { timeZone: tz, month: "short", day: "numeric" }).format(d) + " ";
    let text = `Last brew ${day}${time}`;
    const dur = this._val("last_brew_duration");
    if (dur !== undefined && !isNaN(Number(dur))) {
      const secs = Math.round(Number(dur));
      text += ` · ${Math.floor(secs / 60)}:${String(secs % 60).padStart(2, "0")}`;
    }
    return text;
  }

  _water() {
    const s = this._st("instant_water");
    if (!s || BAD.includes(s.state) || isNaN(Number(s.state))) return undefined;
    const unit = s.attributes.unit_of_measurement || "";
    return `${Math.round(Number(s.state) * 10) / 10} ${unit}`.trim();
  }

  // ----- rendering -------------------------------------------------------

  _build() {
    const style = `
      :host { display: block; }
      ha-card { padding: 16px; box-sizing: border-box; height: 100%; }
      .head { display: flex; align-items: center; gap: 12px; cursor: pointer; outline: none; }
      .head:focus-visible { box-shadow: 0 0 0 2px var(--accent); border-radius: 8px; }
      .icon { --mdc-icon-size: 26px; color: var(--icon); flex: none; }
      .titles { min-width: 0; flex: 1; }
      .name { font-size: 16px; line-height: 1.3; color: var(--primary-text-color); }
      .sub { font-size: 12px; line-height: 1.3; color: var(--secondary); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
      .pill { flex: none; font-size: 12px; padding: 3px 10px; border-radius: 999px; color: var(--tone); background: color-mix(in srgb, var(--tone) 18%, transparent); }
      .box { margin-top: 12px; padding: 10px 12px; border-radius: 10px; background: var(--secondary-background-color); }
      .box.warn { box-shadow: inset 0 0 0 1px color-mix(in srgb, var(--attention) 55%, transparent); }
      .line { display: flex; justify-content: space-between; gap: 8px; font-size: 13px; padding: 2px 0; color: var(--primary-text-color); }
      .line .k { color: var(--secondary); }
      .big { font-size: 15px; color: var(--primary-text-color); }
      .bar { height: 6px; border-radius: 3px; background: var(--divider-color); margin-top: 8px; overflow: hidden; }
      .bar > span { display: block; height: 100%; width: var(--p, 0%); background: var(--brewing); border-radius: 3px; transition: width 0.4s; }
      .bar.indet > span { width: 35%; animation: slide 1.4s ease-in-out infinite; }
      @keyframes slide { 0% { margin-left: -35%; } 100% { margin-left: 100%; } }
      .chips { display: flex; gap: 8px; margin-top: 12px; flex-wrap: wrap; }
      .chip { font-size: 12px; padding: 4px 10px; border-radius: 999px; background: var(--secondary-background-color); color: var(--primary-text-color); }
      .chip.warn { color: var(--attention); }
      .act { margin-top: 12px; display: flex; gap: 8px; align-items: center; }
      .btn { flex: 1; text-align: center; font: inherit; font-size: 14px; padding: 9px 12px; border: 0; border-radius: 10px; cursor: pointer; background: var(--secondary-background-color); color: var(--primary-text-color); }
      .btn.go { background: var(--accent); color: var(--text-primary-color, #fff); }
      .note { font-size: 13px; color: var(--secondary); }
      .ask { font-size: 13px; color: var(--primary-text-color); flex: 1; }
      .compact { display: flex; align-items: center; gap: 12px; }
      .compact .btn { flex: none; padding: 6px 14px; }
      .wgrid { display: flex; flex-wrap: wrap; gap: 10px; margin-top: 12px; }
      .wgrid .box { margin-top: 0; min-width: 0; box-sizing: border-box; flex: 1 1 max(130px, calc((100% - (var(--n, 1) - 1) * 10px) / var(--n, 1))); }
      .wgrid .box.span { flex-basis: 100%; }
      .wgrid .big { overflow-wrap: anywhere; }
      .hidden { display: none; }
    `;
    this.shadowRoot.innerHTML = `<style>${style}</style><ha-card></ha-card>`;
    this._card = this.shadowRoot.querySelector("ha-card");
    this._applyLayout();
    this._applyColors();
    if (this._hass) {
      this._resolve();
      this._render();
    }
  }

  // Width, height, margin and padding of the card. With a height the card is
  // exactly that tall and anything that does not fit is clipped, not scrolled.
  _applyLayout() {
    const c = this._config;
    const st = this._card.style;
    const width = cssBox(c.width, "width", { auto: true });
    const height = cssBox(c.height, "height", { auto: true });
    const margin = cssBox(c.margin, "margin", { max: 4, auto: true, negative: true });
    const padding = cssBox(c.padding, "padding", { max: 4 });
    if (width) {
      st.width = width;
      st.maxWidth = "100%";
    }
    if (height) {
      st.height = height;
      if (height !== "auto") st.overflow = "hidden";
    }
    if (margin) st.margin = margin;
    if (padding) st.padding = padding;
  }

  _applyColors() {
    const c = this._config.colors;
    const card = this._card;
    ["ready", "brewing", "attention", "cleaning", "offline", "icon", "accent", "secondary"].forEach(
      (k) => card.style.setProperty(`--${k}`, this._color(c[k]))
    );
  }

  _render() {
    if (!this._card || !this._hass) return;
    const m = this._model();
    const cfg = this._config;
    const show = cfg.show;
    this.style.display = cfg.only_when_active && m.kind === "ready" ? "none" : "";
    this._card.style.setProperty("--tone", `var(--${m.kind})`);
    if (m.kind !== "ready" && this._confirming) this._clearConfirm();

    const name = cfg.name || "Aiden";
    const profile = show.profile ? this._val("profile") : undefined;
    const basket = show.basket ? this._val("basket") : undefined;
    const nextIso = show.next_brew ? this._val("next_brew") : undefined;
    const next = nextIso ? this._formatNext(nextIso) : undefined;
    const water = show.instant_water ? this._water() : undefined;
    const last = show.last_brew ? this._formatLast() : undefined;
    const canStart = cfg.control && !!this._ids.start_button && m.kind === "ready";
    const pill = this._label(m.kind);

    const attention = [];
    if (this._on("missing_water")) attention.push("Missing water");
    if (this._on("brew_error")) attention.push("Brew error");

    const chips = [];
    if (show.chips && m.kind !== "offline") {
      if (this._on("heater")) chips.push(["Heater on", false]);
      if (this._on("pump")) chips.push(["Pump running", false]);
      if (this._on("lid")) chips.push(["Lid open", true]);
    }
    if (show.firmware && this._on("firmware")) chips.push(["Update available", false]);

    const data = { name, pill, profile, basket, next, water, last, m, canStart, attention, chips };
    this._card.innerHTML = this._compact()
      ? this._htmlCompact({ name, pill, profile, next, m, canStart })
      : this._wide()
        ? this._htmlWide(data)
        : this._htmlFull(data);
    this._bind();
  }

  _barHtml(m) {
    if (m.progress === null && !m.indeterminate) return "";
    return `<div class="bar ${m.indeterminate ? "indet" : ""}" style="--p:${Math.round(
      (m.progress || 0) * 100
    )}%"><span></span></div>`;
  }

  _actionHtml(m, canStart) {
    if (this._confirming) {
      return `<div class="act"><span class="ask">Start an instant brew?</span>
        <button class="btn go" data-act="start" style="flex:none">Start</button>
        <button class="btn" data-act="cancel" style="flex:none">Cancel</button></div>`;
    }
    if (canStart) {
      return `<div class="act"><button class="btn go" data-act="${
        this._config.confirm ? "ask" : "start"
      }">Start instant brew</button></div>`;
    }
    if (!this._config.control) return "";
    const note = {
      attention: "Fix the issue to start a brew",
      brewing: "",
      paused: "",
      cleaning: "Cleaning in progress",
      offline: "Aiden is offline",
      ready: "",
    }[m.kind];
    return note ? `<div class="act"><span class="note">${esc(note)}</span></div>` : "";
  }

  _htmlFull(d) {
    const { name, pill, profile, basket, next, water, last, m, canStart, attention, chips } = d;
    const sub = basket ? esc(basket) : "";
    let body = "";
    if (attention.length) {
      body += `<div class="box warn">${attention
        .map((t) => `<div class="line"><span style="color:var(--attention)">${esc(t)}</span></div>`)
        .join("")}</div>`;
    }
    if (m.kind === "brewing" || m.kind === "paused") {
      body += `<div class="box">${
        profile ? `<div class="big">${esc(profile)}</div>` : ""
      }${this._barHtml(m)}<div class="sub" style="margin-top:6px">${esc(m.phaseText)}</div></div>`;
    } else if (profile) {
      body += `<div class="box"><div class="sub">Profile</div><div class="big">${esc(profile)}</div>${
        last ? `<div class="sub" style="margin-top:6px">${esc(last)}</div>` : ""
      }</div>`;
    } else if (last) {
      body += `<div class="box"><div class="sub">${esc(last)}</div></div>`;
    }
    const lines = [];
    if (next) lines.push(`<div class="line"><span class="k">Next scheduled brew</span><span>${esc(next)}</span></div>`);
    if (water) lines.push(`<div class="line"><span class="k">Instant brew water</span><span>${esc(water)}</span></div>`);
    if (lines.length) body += `<div class="box sched">${lines.join("")}</div>`;
    if (chips.length) {
      body += `<div class="chips">${chips
        .map(([t, w]) => `<span class="chip ${w ? "warn" : ""}">${esc(t)}</span>`)
        .join("")}</div>`;
    }
    body += this._actionHtml(m, canStart);
    return `<div class="head" tabindex="0" role="button">
      <ha-icon class="icon" icon="mdi:coffee-maker"></ha-icon>
      <div class="titles"><div class="name">${esc(name)}</div>${sub ? `<div class="sub">${sub}</div>` : ""}</div>
      <span class="pill">${esc(pill)}</span></div>${body}`;
  }

  // Wide layout: the same items as the full layout, each still switched by its
  // show option, laid out as a row of boxes that wraps by the card's own width.
  _htmlWide(d) {
    const { name, pill, profile, basket, next, water, last, m, canStart, attention, chips } = d;
    const sub = basket ? esc(basket) : "";
    const working = m.kind === "brewing" || m.kind === "paused";
    const cell = (label, value, cls = "") =>
      `<div class="box ${cls}"><div class="sub">${esc(label)}</div><div class="big">${esc(value)}</div></div>`;
    let body = "";
    if (attention.length) {
      body += `<div class="box warn">${attention
        .map((t) => `<div class="line"><span style="color:var(--attention)">${esc(t)}</span></div>`)
        .join("")}</div>`;
    }
    const cells = [];
    if (working) {
      cells.push(`<div class="box span">${
        profile ? `<div class="big">${esc(profile)}</div>` : ""
      }${this._barHtml(m)}<div class="sub" style="margin-top:6px">${esc(m.phaseText)}</div></div>`);
    } else if (profile) {
      cells.push(cell("Profile", profile));
    }
    if (next) cells.push(cell("Next brew", next));
    if (water) cells.push(cell("Instant brew water", water));
    if (last) cells.push(cell("Last brew", last.replace(/^Last brew\s*/, "")));
    const n = cells.length - (working ? 1 : 0);
    if (cells.length) body += `<div class="wgrid" style="--n:${Math.max(1, n)}">${cells.join("")}</div>`;
    if (chips.length) {
      body += `<div class="chips">${chips
        .map(([t, w]) => `<span class="chip ${w ? "warn" : ""}">${esc(t)}</span>`)
        .join("")}</div>`;
    }
    body += this._actionHtml(m, canStart);
    return `<div class="head" tabindex="0" role="button">
      <ha-icon class="icon" icon="mdi:coffee-maker"></ha-icon>
      <div class="titles"><div class="name">${esc(name)}</div>${sub ? `<div class="sub">${sub}</div>` : ""}</div>
      <span class="pill">${esc(pill)}</span></div>${body}`;
  }

  _htmlCompact(d) {
    const { name, pill, profile, next, m, canStart } = d;
    let sub = "";
    if (m.kind === "brewing" || m.kind === "paused") sub = m.phaseText;
    else if (this._on("missing_water")) sub = "Missing water";
    else if (this._on("brew_error")) sub = "Brew error";
    else sub = [profile, next ? `next ${next}` : ""].filter(Boolean).join(" · ");
    const btn = canStart
      ? `<button class="btn go" data-act="${this._config.confirm ? "ask" : "start"}">Start</button>`
      : "";
    const confirmRow = this._confirming
      ? `<div class="act"><span class="ask">Start an instant brew?</span>
         <button class="btn go" data-act="start" style="flex:none">Start</button>
         <button class="btn" data-act="cancel" style="flex:none">Cancel</button></div>`
      : "";
    return `<div class="compact"><div class="head" tabindex="0" role="button" style="flex:1;min-width:0">
      <ha-icon class="icon" icon="mdi:coffee-maker"></ha-icon>
      <div class="titles"><div class="name">${esc(name)}</div><div class="sub">${esc(sub)}</div></div>
      <span class="pill">${esc(pill)}</span></div>${this._confirming ? "" : btn}</div>${this._barHtml(m)}${confirmRow}`;
  }

  // ----- interaction -----------------------------------------------------

  _clearConfirm() {
    this._confirming = false;
    clearTimeout(this._confirmTimer);
  }

  _bind() {
    const root = this._card;
    root.querySelectorAll("[data-act]").forEach((b) => {
      b.addEventListener("click", (ev) => {
        ev.stopPropagation();
        const act = b.getAttribute("data-act");
        if (act === "ask") {
          this._confirming = true;
          clearTimeout(this._confirmTimer);
          this._confirmTimer = setTimeout(() => {
            this._clearConfirm();
            this._render();
          }, 8000);
          this._render();
        } else if (act === "cancel") {
          this._clearConfirm();
          this._render();
        } else if (act === "start") {
          this._clearConfirm();
          const id = this._ids.start_button;
          if (id && this._hass) this._hass.callService("button", "press", { entity_id: id });
          this._render();
        }
      });
    });
    const head = root.querySelector(".head");
    if (head) this._bindActions(head);
  }

  _actionFor(kind) {
    const map = { tap: "tap_action", hold: "hold_action", double: "double_tap_action" };
    const cfg = this._config[map[kind]];
    if (cfg && cfg.action) return cfg;
    return kind === "tap" ? { action: "more-info" } : { action: "none" };
  }

  _bindActions(el) {
    let holdTimer;
    let held = false;
    let clickTimer;
    let lastClick = 0;
    const hasDouble = () => this._actionFor("double").action !== "none";
    el.addEventListener("pointerdown", () => {
      held = false;
      if (this._actionFor("hold").action === "none") return;
      holdTimer = setTimeout(() => {
        held = true;
        this._run("hold");
      }, 500);
    });
    const cancel = () => clearTimeout(holdTimer);
    el.addEventListener("pointerup", cancel);
    el.addEventListener("pointerleave", cancel);
    el.addEventListener("pointercancel", cancel);
    el.addEventListener("click", () => {
      if (held) {
        held = false;
        return;
      }
      if (!hasDouble()) {
        this._run("tap");
        return;
      }
      const now = Date.now();
      if (now - lastClick < 250) {
        clearTimeout(clickTimer);
        lastClick = 0;
        this._run("double");
        return;
      }
      lastClick = now;
      clickTimer = setTimeout(() => this._run("tap"), 250);
    });
    el.addEventListener("keydown", (ev) => {
      if (ev.key === "Enter" || ev.key === " ") {
        ev.preventDefault();
        this._run("tap");
      }
    });
  }

  _run(kind) {
    const cfg = this._actionFor(kind);
    const fire = (type, detail) =>
      this.dispatchEvent(new CustomEvent(type, { detail, bubbles: true, composed: true }));
    const target = this._ids.brew_phase || this._ids.brewing || Object.values(this._ids)[0];
    switch (cfg.action) {
      case "more-info":
        if (cfg.entity || target) fire("hass-more-info", { entityId: cfg.entity || target });
        break;
      case "navigate":
        if (cfg.navigation_path) {
          window.history.pushState(null, "", cfg.navigation_path);
          fire("location-changed", { replace: !!cfg.navigation_replace });
        }
        break;
      case "url":
        if (cfg.url_path) window.open(cfg.url_path, cfg.new_tab === false ? "_self" : "_blank");
        break;
      case "toggle":
        if (cfg.entity) this._hass?.callService("homeassistant", "toggle", { entity_id: cfg.entity });
        break;
      case "perform-action":
      case "call-service": {
        const full = cfg.perform_action || cfg.service;
        if (full && full.includes(".")) {
          const [domain, service] = full.split(".", 2);
          this._hass?.callService(domain, service, cfg.data || cfg.service_data || {}, cfg.target);
        }
        break;
      }
      default:
        break;
    }
  }

  // ----- editor ----------------------------------------------------------

  static getConfigForm() {
    const bool = (name) => ({ name, selector: { boolean: {} } });
    const ent = (name) => ({ name, selector: { entity: {} } });
    return {
      schema: [
        { name: "name", selector: { text: {} } },
        { name: "entity_prefix", selector: { text: {} } },
        { name: "device_id", selector: { device: {} } },
        {
          name: "layout",
          selector: {
            select: {
              mode: "box",
              options: [
                { value: "full", label: "Full" },
                { value: "compact", label: "Compact" },
                { value: "wide", label: "Wide" },
              ],
            },
          },
        },
        {
          type: "expandable",
          name: "behavior",
          title: "Behavior",
          icon: "mdi:tune-variant",
          flatten: true,
          schema: [bool("control"), bool("confirm"), bool("only_when_active"), bool("next_brew_as_given")],
        },
        {
          type: "expandable",
          name: "show",
          title: "Show",
          schema: [
            bool("profile"),
            bool("basket"),
            bool("next_brew"),
            bool("instant_water"),
            bool("chips"),
            bool("last_brew"),
            bool("firmware"),
          ],
        },
        {
          type: "expandable",
          name: "entities",
          title: "Entity overrides",
          schema: Object.keys(ROLES).map(ent),
        },
        {
          type: "expandable",
          name: "appearance",
          title: "Size and spacing",
          flatten: true,
          schema: [
            { name: "width", selector: { text: {} } },
            { name: "height", selector: { text: {} } },
            { name: "margin", selector: { text: {} } },
            { name: "padding", selector: { text: {} } },
          ],
        },
        {
          type: "expandable",
          name: "conditions_panel",
          title: "Conditions",
          icon: "mdi:responsive",
          flatten: true,
          schema: [{ name: "conditions", selector: { object: {} } }],
        },
        {
          type: "expandable",
          name: "interactions",
          title: "Interactions",
          icon: "mdi:gesture-tap",
          flatten: true,
          schema: [
            { name: "tap_action", selector: { ui_action: {} } },
            { name: "hold_action", selector: { ui_action: {} } },
            { name: "double_tap_action", selector: { ui_action: {} } },
          ],
        },
      ],
      computeLabel: (schema) =>
        schema.name.replace(/_/g, " ").replace(/^\w/, (m) => m.toUpperCase()),
    };
  }

  static getStubConfig() {
    return {};
  }
}

if (!customElements.get("aiden-coffee-card")) {
  customElements.define("aiden-coffee-card", AidenCoffeeCard);
}

window.customCards = window.customCards || [];
window.customCards.push({
  type: "aiden-coffee-card",
  name: "Aiden Coffee Card",
  description: "Status, brew progress, next scheduled brew and a start button for a Fellow Aiden brewer.",
  preview: true,
});
