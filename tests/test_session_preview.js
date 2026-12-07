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
  "clock-position": "bottom-left", "clock-size": "100", "clock-interval": "15",
  "saver-mode": "off", "saver-delay": "60",
})) nodes[id].value = value;
nodes.video.hidden = true;
const guest = element();
guest.dataset.account = "Gastvorschau";
const body = element();
const filesApp = Object.assign(element(), {dataset: {app: "files"}});
const systemApp = Object.assign(element(), {dataset: {app: "system"}});
const notesApp = Object.assign(element(), {dataset: {app: "notes"}, textContent: "Notizen"});
filesApp.textContent = "Dateien";
systemApp.textContent = "System";
const documents = Object.assign(element(), {dataset: {folder: "documents"}});
nodes.desktop.querySelectorAll = (selector) => selector === "[data-folder]"
  ? [documents] : [filesApp, systemApp];
nodes["start-menu"].querySelector = () => filesApp;
nodes["start-menu"].querySelectorAll = () => [filesApp, systemApp, notesApp];
nodes["notification-panel"].hidden = true;
nodes.settings.querySelector = () => nodes.settings;
nodes["file-list"].replaceChildren = function (...items) { this.children = items; };
const main = element();
const document = Object.assign(element(), {
  body,
  getElementById: (id) => nodes[id],
  createElement: element,
  querySelector: () => main,
  querySelectorAll: () => [guest],
});
let elapsed = 0;
let tick;
const reducedMotion = element();
class PreviewDate extends Date {
  static now() { return elapsed; }
}
const sandbox = {
  document, window: element(), matchMedia: () => reducedMotion,
  setInterval(callback) { tick = callback; },
  Date: PreviewDate, URLSearchParams, location: {search: process.argv.includes("--xfce") ? "?session=xfce" : "?render=rdp"},
  localStorage: {
    getItem() { return this.value; },
    setItem(key, value) { this.value = value; },
  },
};
vm.runInNewContext(fs.readFileSync(path.join(root, "session.js"), "utf8"), sandbox);

function screen(name) {
  assert.strictEqual(body.dataset.screen, name);
  for (const id of ["lock", "login", "accounts", "desktop", "saver"]) {
    assert.strictEqual(nodes[id].hidden, id !== name);
  }
}
if (process.argv.includes("--xfce")) {
  screen("desktop");
  assert.strictEqual(nodes.relock.hidden, true);
  assert.strictEqual(nodes["desktop-account"].textContent, "GOD Desktop (Xfce)");
  nodes["saver-mode"].value = "clock";
  nodes.settings.fire("input");
  nodes["preview-saver"].fire("click");
  screen("saver");
  document.fire("keydown", {key: "Enter", preventDefault() {}});
  screen("desktop");
  console.log("PASS: installed session opens the workspace and returns there from the saver");
  process.exit(0);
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
assert.strictEqual(nodes["desktop-account"].textContent, "Gastvorschau");
assert.strictEqual(body.dataset.taskbar, "simple");
nodes["taskbar-style"].value = "expanded";
nodes["taskbar-style"].fire("change");
assert.strictEqual(body.dataset.taskbar, "expanded");
assert.strictEqual(sandbox.localStorage.value, "expanded");
nodes["task-search"].fire("click");
nodes["app-search"].value = "notiz";
nodes["app-search"].fire("input");
assert.strictEqual(filesApp.hidden, true);
assert.strictEqual(notesApp.hidden, false);
nodes["task-notifications"].fire("click");
assert.strictEqual(nodes["notification-panel"].hidden, false);
assert.strictEqual(nodes["start-menu"].hidden, true);
assert.strictEqual(filesApp.hidden, false);
nodes["number-first"].valueAsNumber = 12;
nodes["number-second"].valueAsNumber = 3;
nodes.calculation.value = "divide";
nodes.calculate.fire("click");
assert.strictEqual(nodes.result.textContent, "4");
assert.strictEqual(nodes["task-clock"].textContent, nodes.clock.textContent);
nodes.start.fire("click");
assert.strictEqual(nodes.start.getAttribute("aria-expanded"), "true");
function clickDesktop(selector, target) {
  nodes.desktop.fire("click", {target: {closest: (value) => value === selector ? target : null}});
}
clickDesktop("[data-app]", systemApp);
assert.strictEqual(nodes["start-menu"].hidden, true);
assert.strictEqual(nodes["window-title"].textContent, "System");
assert.strictEqual(systemApp.getAttribute("aria-pressed"), "true");
nodes["minimize-window"].fire("click");
assert.strictEqual(nodes["desktop-window"].hidden, true);
clickDesktop("[data-app]", filesApp);
clickDesktop("[data-folder]", documents);
assert.strictEqual(nodes["folder-title"].textContent, "Dokumente");
assert.strictEqual(nodes["file-list"].children[0].textContent, "Willkommen.txt");
nodes["close-window"].fire("click");
assert.strictEqual(nodes["desktop-window"].hidden, true);
assert.strictEqual(nodes["folder-title"].textContent, "Persönlich");
nodes["desktop-display"].fire("click");
assert.strictEqual(nodes.settings.open, true);
nodes.settings.open = false;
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
assert.strictEqual(nodes["preview-saver"].disabled, true);
nodes["clock-position"].value = "top-right";
nodes.settings.fire("input");
assert.strictEqual(nodes["clock-block"].dataset.position, "top-right");
assert.strictEqual(nodes["clock-block"].hidden, false);
nodes["clock-position"].value = "wander";
nodes.settings.fire("input");
elapsed = 15000;
tick();
assert.strictEqual(nodes["clock-block"].dataset.position, "top-left");
nodes["clock-position"].value = "random";
nodes.settings.fire("input");
const lastPosition = nodes["clock-block"].dataset.position;
elapsed = 30000;
tick();
assert.notStrictEqual(nodes["clock-block"].dataset.position, lastPosition);
reducedMotion.matches = true;
const pausedPosition = nodes["clock-block"].dataset.position;
elapsed = 45000;
tick();
assert.strictEqual(nodes["clock-block"].dataset.position, pausedPosition);

nodes["saver-mode"].value = "clock";
nodes["saver-delay"].value = "15";
nodes.settings.fire("input");
elapsed = 59999;
tick();
screen("login");
elapsed = 60000;
tick();
screen("saver");
assert.strictEqual(nodes["clock-block"].hidden, false);
let prevented = false;
document.fire("keydown", {key: "Enter", preventDefault() { prevented = true; }});
assert(prevented);
screen("lock");
nodes["saver-mode"].value = "water-clock";
nodes.settings.fire("input");
nodes["preview-saver"].fire("click");
screen("saver");
assert.strictEqual(nodes["clock-block"].hidden, false);
assert.strictEqual(sandbox.backgroundVisible(), true);
document.fire("keydown", {key: "Enter", preventDefault() {}});
screen("lock");
nodes["saver-mode"].value = "black";
nodes.settings.fire("input");
document.fire("pointermove", {clientX: 10, clientY: 10});
nodes["preview-saver"].fire("click");
screen("saver");
assert.strictEqual(nodes["clock-block"].hidden, true);
document.fire("pointermove", {clientX: 12, clientY: 12});
screen("saver");
document.fire("pointermove", {clientX: 25, clientY: 10});
screen("lock");
assert(/form-action 'none'/.test(html));
assert(!/<form\b|type="password"|https?:\/\//i.test(html));
console.log("PASS: view transitions, guest choice, keyboard, touch, clock positions and motion, idle saver and wake, fallback and credential-free markup");
