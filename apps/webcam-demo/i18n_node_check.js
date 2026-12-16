// Runs i18n.js outside the browser (Node) for test_i18n.py: reads a JSON list of strings on stdin and prints
// {lang: [translations]} for every interface language. Usage: node i18n_node_check.js < strings.json
"use strict";
const fs = require("fs"), path = require("path"), vm = require("vm");
const el = () => ({ setAttribute() {}, style: {}, appendChild() {}, addEventListener() {}, nodeType: 1, tagName: "DIV",
                    closest: () => null, hasAttribute: () => false });
for (const [k, v] of Object.entries({ navigator: { languages: ["tr"] }, localStorage: { getItem: () => null, setItem() {} } })) {
  Object.defineProperty(globalThis, k, { value: v, configurable: true, writable: true });   // Node has its own, read-only
}
Object.assign(globalThis, {
  window: globalThis,
  MutationObserver: class { observe() {} },
  NodeFilter: { SHOW_ELEMENT: 1, SHOW_TEXT: 4 },
  alert() {}, confirm() { return true; }, prompt() { return null; },
  document: { readyState: "complete", documentElement: {}, body: el(), title: "", querySelector: () => null,
              getElementById: () => null, createElement: el, createTreeWalker: () => ({ nextNode: () => null }),
              addEventListener() {} },
});
for (const f of ["i18n-strings.js", "i18n.js"]) vm.runInThisContext(fs.readFileSync(path.join(__dirname, f), "utf8"), { filename: f });
const input = JSON.parse(fs.readFileSync(0, "utf8"));
const out = {};
for (const lang of window.NRA_LANG.languages) {
  window.NRA_LANG.set(lang);
  out[lang] = input.map(s => window.NRA_LANG.translate(s));
}
process.stdout.write(JSON.stringify(out));
