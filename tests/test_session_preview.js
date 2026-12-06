/* SOURCE BUILD · State and safety tests with a simulated DOM and no GPU. */
"use strict";

const assert = require("assert");
const fs = require("fs");
const path = require("path");
const vm = require("vm");
const {URLSearchParams} = require("url");
const root = path.join(__dirname, "../desktop/session-preview");
const html = fs.readFileSync(path.join(root, "index.html"), "utf8");

function element() {
  const handlers = {};
  const attributes = {};
  return {
    dataset: {}, style: {setProperty() {}}, files: [], value: "", hidden: false,
    focus() { this.focused = true; },
    setAttribute(name, value) { attributes[name] = value; },
    getAttribute(name) { return attributes[name]; },
    removeAttribute(name) { delete attributes[name]; },
    addEventListener(name, handler) { handlers[name] = handler; },
    fire(name, event) { handlers[name](event); },
    getContext() { return null; },
    pause() {},
    play() { return Promise.resolve(); },
  };
}
const nodes = {};
for (const match of html.match(/id="[^"]+"/g)) nodes[match.slice(4, -1)] = element();
for (const [id, value] of Object.entries({
  quality: "medium", locale: "de-DE", blur: "16", density: "52",
  "clock-position": "bottom", "clock-size": "100",
})) nodes[id].value = value;
nodes.video.hidden = true;
const guest = element();
guest.dataset.account = "Gastvorschau";
const body = element();
const main = element();
const document = Object.assign(element(), {
  body,
  getElementById: (id) => nodes[id],
  querySelector: () => main,
  querySelectorAll: () => [guest],
});
const sandbox = {
  document, window: element(), matchMedia: element, setInterval() {},
  URLSearchParams, location: {search: "?render=rdp"},
};
vm.runInNewContext(fs.readFileSync(path.join(root, "session.js"), "utf8"), sandbox);

function screen(name) {
  assert.strictEqual(body.dataset.screen, name);
  for (const id of ["lock", "login", "accounts", "desktop"]) {
    assert.strictEqual(nodes[id].hidden, id !== name);
  }
}
screen("lock");
assert.strictEqual(nodes.quality.value, "low");
assert(/^\d{2}:\d{2}$/.test(nodes.clock.textContent));
assert.strictEqual(nodes.water.style.visibility, "hidden");
document.fire("keydown", {key: "Enter", target: {closest: () => false}});
screen("login");
assert(nodes.demo.focused);
nodes.switch.fire("click");
screen("accounts");
guest.fire("click");
screen("login");
assert.strictEqual(nodes.account.textContent, "Gastvorschau");
nodes.demo.fire("click");
screen("desktop");
nodes.relock.fire("click");
screen("lock");
main.fire("touchstart", {changedTouches: [{clientY: 120}]});
main.fire("touchend", {changedTouches: [{clientY: 30}], target: {closest: () => true}});
screen("login");
nodes.zone.value = "Invalid/Test";
nodes.settings.fire("input");
assert.strictEqual(nodes.zone.getAttribute("aria-invalid"), "true");
nodes.defaults.fire("click");
assert.strictEqual(nodes.quality.value, "low");
assert.strictEqual(nodes.zone.getAttribute("aria-invalid"), undefined);
assert(/form-action 'none'/.test(html));
assert(!/<form\b|type="password"|https?:\/\//i.test(html));
console.log("PASS: view transitions, guest choice, keyboard, touch, clock, fallback and credential-free markup");
