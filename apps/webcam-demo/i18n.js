/* Arayüz dili (TR, EN, DE, FR, ES, ZH, AR, JA) — Interface language.
 *
 * The demo pages and their servers write Turkish text. This script translates that text where it appears in the
 * page (text nodes, a few attributes, document.title, confirm/alert), using the template catalog in i18n-strings.js
 * (window.NRA_I18N). The page code, the servers and NRA itself are unchanged: switching language changes only what
 * is displayed. Names the user typed are shown in curly quotes “…” and are never translated.
 *
 * Template syntax: Turkish text with placeholders. {n}, {n2}, … match a number; any other {name} matches any text,
 * which is translated again with the same catalog. A match may not start or end inside a word; where templates
 * overlap, the one with the most literal characters wins.
 */
(function () {
  "use strict";
  const LANGS = [["tr", "Türkçe"], ["en", "English"], ["de", "Deutsch"], ["fr", "Français"], ["es", "Español"],
                 ["zh", "中文"], ["ar", "العربية"], ["ja", "日本語"]];
  const CODES = LANGS.map(l => l[0]);
  const KEY = "nra-demo-lang";
  const ATTRS = ["placeholder", "title", "aria-label", "alt"];
  const SKIP = new Set(["SCRIPT", "STYLE", "TEXTAREA", "NOSCRIPT"]);
  const NUM = "(-?\\d+(?:[.,]\\d+)?)";
  const QUOTED = /“[^”]*”/g;

  function initialLang() {
    try { const s = localStorage.getItem(KEY); if (CODES.includes(s)) return s; } catch (e) { /* storage off */ }
    for (const l of navigator.languages || [navigator.language || ""]) {
      const c = String(l).slice(0, 2).toLowerCase();
      if (CODES.includes(c)) return c;
    }
    return "en";
  }
  let lang = initialLang();

  // ------------------------------------------------------------------ catalog
  const esc = s => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  function compile(e) {
    const names = [], ph = /\{([A-Za-z]\w*)\}/g;
    let re = "", last = 0, lit = 0, m;
    const parts = [];
    while ((m = ph.exec(e.tr))) { parts.push([e.tr.slice(last, m.index), m[1]]); last = m.index + m[0].length; }
    const tail = e.tr.slice(last);
    parts.forEach(([text, name], i) => {
      re += esc(text); lit += text.length; names.push(name);
      const isLast = i === parts.length - 1 && tail === "";
      re += name[0] === "n" ? NUM : isLast ? "(.+)" : "(.+?)";
    });
    re += esc(tail); lit += tail.length;
    return { re: new RegExp("(?<!\\p{L})" + re + "(?!\\p{L})", "gud"), whole: new RegExp("^" + re + "$", "u"), names, lit, e };
  }
  const TEMPLATES = [];
  for (const e of window.NRA_I18N || []) {
    if (!e || typeof e.tr !== "string" || !e.tr.trim()) continue;
    try { TEMPLATES.push(compile(e)); } catch (err) { console.warn("i18n: bad template", e.tr, err); }
  }
  TEMPLATES.sort((a, b) => b.lit - a.lit);
  // Labels the servers themselves put in quotes (“nesne 3”) are marked "label": true in the catalog; only those may
  // translate the inside of curly quotes, and only when they match the whole quoted text.
  const LABELS = TEMPLATES.filter(t => t.e.label);
  const WITH_QUOTES = TEMPLATES.filter(t => t.e.tr.includes("“"));
  function quotedLabel(q) {
    const inner = q.slice(1, -1);
    for (const t of LABELS) {
      const m = t.whole.exec(inner);
      if (m) { const rep = fill(t.e, t.names, m.slice(1), 3); if (rep !== null) return "“" + rep + "”"; }
    }
    return q;
  }

  // ------------------------------------------------------------------ translating a string
  function fill(t, names, groups, depth) {
    let out = t[lang];
    if (typeof out !== "string") return null;
    names.forEach((name, i) => {
      const v = groups[i] === undefined ? "" : groups[i];
      out = out.split("{" + name + "}").join(name[0] === "n" ? v : translateTokens(v, depth + 1));
    });
    return out;
  }
  function translateTokens(s, depth, list) {
    if (!s || depth > 4 || !/\p{L}/u.test(s)) return s;
    const found = [];
    for (const t of list || TEMPLATES) {
      if (t.e.exact) {                            // one-word entries ("ve", "Her") apply only to a text that is just that word
        const a = s.length - s.trimStart().length, rest = s.slice(a + t.e.tr.length);
        if (s.startsWith(t.e.tr, a) && /^\s*[:：]?\s*$/u.test(rest)) found.push({ start: a, end: a + t.e.tr.length, t, groups: [], spans: [] });
        continue;
      }
      t.re.lastIndex = 0;
      let m;
      while ((m = t.re.exec(s))) {
        if (m[0] === "") { t.re.lastIndex++; continue; }
        found.push({ start: m.index, end: m.index + m[0].length, t, groups: m.slice(1), spans: m.indices.slice(1) });
      }
    }
    if (!found.length) return s;
    // TEMPLATES is sorted, so found is in priority order. A match whose text placeholders wholly contain already chosen
    // matches replaces them (the placeholder translates that text again, "iç hata: {x}"); any other overlap loses.
    let chosen = [];
    for (const f of found) {
      const inside = c => (f.spans || []).some((sp, i) => sp && f.t.names[i][0] !== "n" && sp[0] <= c.start && c.end <= sp[1]);
      const clash = chosen.filter(c => !(f.end <= c.start || f.start >= c.end));
      if (clash.length && !clash.every(inside)) continue;
      if (clash.length && f.t.names.length === 0) continue;       // nothing to re-translate the inner text with
      chosen = chosen.filter(c => !clash.includes(c));
      chosen.push(f);
    }
    chosen.sort((a, b) => a.start - b.start);
    let out = "", pos = 0;
    for (const c of chosen) {
      const rep = fill(c.t.e, c.t.names, c.groups, depth);
      out += s.slice(pos, c.start) + (rep === null ? s.slice(c.start, c.end) : rep);
      pos = c.end;
    }
    return out + s.slice(pos);
  }
  const cache = new Map();
  function translate(s) {
    if (lang === "tr" || typeof s !== "string" || !/\p{L}/u.test(s)) return s;
    const k = lang + "\u0000" + s;
    if (cache.has(k)) return cache.get(k);
    // Fixed sentences that quote a button name (“Kamerayı aç”a bas) contain “…” in the template itself: apply those
    // first, then hide the remaining quoted text (names the user typed) from every other template.
    const pre = WITH_QUOTES.length && s.includes("“") ? translateTokens(s, 0, WITH_QUOTES) : s;
    const quoted = [];
    const safe = pre.replace(QUOTED, q => "\uE000" + (quoted.push(q) - 1) + "\uE001");
    const out = translateTokens(safe, 0).replace(/\uE000(\d+)\uE001/g, (_, i) => quotedLabel(quoted[+i]));
    if (cache.size > 5000) cache.clear();
    cache.set(k, out);
    return out;
  }

  // ------------------------------------------------------------------ the page
  const textSrc = new WeakMap();                  // text node → {src, out}
  const attrSrc = new WeakMap();                  // element → {attr: {src, out}}
  function skipped(el) { return !el || (el.closest && (el.closest("[data-i18n-skip]") || SKIP.has(el.tagName))); }
  function doText(node) {
    if (skipped(node.parentElement)) return;
    const cur = node.data, rec = textSrc.get(node);
    const src = rec && rec.out === cur ? rec.src : cur;
    const out = translate(src);
    textSrc.set(node, { src, out });
    if (out !== cur) node.data = out;
  }
  function doAttr(el, name) {
    if (!el.hasAttribute(name) || skipped(el)) return;
    const cur = el.getAttribute(name);
    let recs = attrSrc.get(el);
    if (!recs) { recs = {}; attrSrc.set(el, recs); }
    const rec = recs[name], src = rec && rec.out === cur ? rec.src : cur;
    const out = translate(src);
    recs[name] = { src, out };
    if (out !== cur) el.setAttribute(name, out);
  }
  function walk(root) {
    if (root.nodeType === 3) { doText(root); return; }
    if (root.nodeType !== 1 || skipped(root)) return;
    for (const a of ATTRS) doAttr(root, a);
    const it = document.createTreeWalker(root, NodeFilter.SHOW_ELEMENT | NodeFilter.SHOW_TEXT);
    for (let n = it.nextNode(); n; n = it.nextNode()) {
      if (n.nodeType === 3) doText(n); else if (!skipped(n)) for (const a of ATTRS) doAttr(n, a);
    }
  }
  let titleSrc = null, titleOut = null;
  function doTitle() {
    if (titleSrc === null || document.title !== titleOut) titleSrc = document.title;
    titleOut = translate(titleSrc);
    if (document.title !== titleOut) document.title = titleOut;
  }

  const observer = new MutationObserver(records => {
    for (const r of records) {
      if (r.type === "characterData") doText(r.target);
      else if (r.type === "attributes") doAttr(r.target, r.attributeName);
      else r.addedNodes.forEach(walk);
    }
  });

  for (const fn of ["alert", "confirm", "prompt"]) {
    const orig = window[fn];
    window[fn] = function (msg, ...rest) { return orig.call(window, translate(String(msg === undefined ? "" : msg)), ...rest); };
  }

  function applyDir() {
    document.documentElement.lang = lang;
    document.documentElement.dir = lang === "ar" ? "rtl" : "ltr";
  }
  function picker() {
    if (document.getElementById("langPick")) return;
    const sel = document.createElement("select");
    sel.id = "langPick"; sel.setAttribute("data-i18n-skip", "");
    sel.setAttribute("aria-label", "Language / Dil");
    sel.style.cssText = "font:inherit;font-size:13px;padding:4px 6px;border-radius:8px;border:1px solid var(--line, #ccc);" +
                        "background:var(--panel, #fff);color:var(--ink, #111);margin-inline-start:8px";
    for (const [code, name] of LANGS) { const o = document.createElement("option"); o.value = code; o.textContent = name; sel.appendChild(o); }
    sel.value = lang;
    sel.addEventListener("change", () => setLang(sel.value));
    const host = document.querySelector("header .header-row") || document.querySelector("header");
    if (host) host.appendChild(sel);
    else { sel.style.cssText += ";position:fixed;top:8px;inset-inline-end:8px;z-index:9997"; document.body.appendChild(sel); }
  }
  function setLang(code) {
    if (!CODES.includes(code)) return;
    lang = code;
    try { localStorage.setItem(KEY, code); } catch (e) { /* storage off */ }
    applyDir();
    walk(document.body);
    doTitle();
    const sel = document.getElementById("langPick");
    if (sel && sel.value !== code) sel.value = code;
  }

  applyDir();
  observer.observe(document.documentElement, { subtree: true, childList: true, characterData: true,
                                               attributes: true, attributeFilter: ATTRS });
  function start() { picker(); walk(document.body); doTitle(); }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start); else start();

  window.NRA_LANG = { get: () => lang, set: setLang, translate, languages: LANGS.map(l => l[0]) };
})();
