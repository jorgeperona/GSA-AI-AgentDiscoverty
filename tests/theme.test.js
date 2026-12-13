const assert = require("node:assert/strict");
const { readFileSync } = require("node:fs");
const { runInNewContext } = require("node:vm");
const test = require("node:test");

const source = readFileSync("theme.js", "utf8");

function setup({ stored = null, dark = false, blocked = false } = {}) {
  const callbacks = {};
  const preference = {
    matches: dark,
    addEventListener: (_, callback) => { callbacks.systemChange = callback; },
  };
  const toggle = {
    hidden: true,
    setAttribute: (_, value) => { toggle.pressed = value; },
    addEventListener: (_, callback) => { callbacks.click = callback; },
  };
  const document = {
    documentElement: { dataset: {} },
    getElementById: () => toggle,
    addEventListener: (_, callback) => { callbacks.ready = callback; },
  };
  const localStorage = {
    getItem: () => { if (blocked) throw new Error("storage blocked"); return stored; },
    setItem: (_, value) => { if (blocked) throw new Error("storage blocked"); stored = value; },
  };
  runInNewContext(source, { document, localStorage, window: { matchMedia: () => preference } });
  callbacks.ready();
  return { callbacks, document, preference, toggle, getStored: () => stored };
}

test("follows system preference until the user chooses a theme", () => {
  const page = setup();
  assert.equal(page.document.documentElement.dataset.theme, "light");
  page.preference.matches = true;
  page.callbacks.systemChange();
  assert.equal(page.toggle.pressed, "true");
  page.callbacks.click();
  assert.equal(page.document.documentElement.dataset.theme, "light");
  assert.equal(page.getStored(), "light");
  page.callbacks.systemChange();
  assert.equal(page.document.documentElement.dataset.theme, "light");
});

test("restores a saved theme and works if storage is blocked", () => {
  assert.equal(setup({ stored: "dark" }).toggle.pressed, "true");
  const page = setup({ blocked: true });
  page.callbacks.click();
  assert.equal(page.document.documentElement.dataset.theme, "dark");
});
