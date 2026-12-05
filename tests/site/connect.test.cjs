const assert = require("node:assert/strict");
const { readFileSync } = require("node:fs");
const { resolve } = require("node:path");
const { test } = require("node:test");
const { runInNewContext } = require("node:vm");

const ROOT = resolve(__dirname, "../..");
const SCRIPT = readFileSync(resolve(ROOT, "site/static/site.js"), "utf8");
const TEMPLATE = readFileSync(resolve(ROOT, "site/templates/_connect.html"), "utf8");
const PANELS = [...TEMPLATE.matchAll(/<div class="connect-panel" id="([a-z-]+)">\s*<h\{\{ h \}\} class="connect-name">([^<]+)<\/h/g)]
  .map((match) => ({ id: match[1], name: match[2] }));
const LABELS = [...TEMPLATE.matchAll(/data-label="([^"]+)"/g)].map((match) => match[1]);
const COMMAND = "claude mcp add --transport http loremfile https://mcp.loremfile.dev/mcp";

class Element {
  constructor(tag, className = "") {
    this.tagName = tag.toUpperCase();
    this.className = className;
    this.id = "";
    this.children = [];
    this.dataset = {};
    this.listeners = {};
    this.attributes = {};
    this.hidden = false;
    this.text = "";
  }
  get textContent() { return this.text + this.children.map((child) => child.textContent).join(""); }
  set textContent(value) { this.text = String(value); this.children = []; }
  appendChild(child) { this.children.push(child); return child; }
  insertBefore(child, before) {
    const at = this.children.indexOf(before);
    assert.notEqual(at, -1, "insertBefore names a child");
    this.children.splice(at, 0, child);
    return child;
  }
  setAttribute(name, value) { this.attributes[name] = String(value); }
  getAttribute(name) { return this.attributes[name] ?? null; }
  addEventListener(name, listener) { this.listeners[name] = listener; }
  focus() { this.owner.focused = this; }
  matches(selector) {
    const [tag, name] = selector.split(".");
    return (!tag || this.tagName === tag.toUpperCase()) && (!name || this.className.split(" ").includes(name));
  }
  querySelectorAll(selector) {
    const all = (node) => node.children.flatMap((child) => [child, ...all(child)]);
    return all(this).filter((node) => node.matches(selector));
  }
  querySelector(selector) { return this.querySelectorAll(selector)[0] ?? null; }
  fire(name, fields = {}) {
    assert.equal(typeof this.listeners[name], "function", `${this.tagName} handles ${name}`);
    const event = { type: name, defaultPrevented: false, preventDefault() { this.defaultPrevented = true; }, ...fields };
    this.listeners[name](event);
    return event;
  }
}

const settled = () => new Promise((done) => setImmediate(done));

function browser({ panels = PANELS, clipboard } = {}) {
  const state = { focused: null };
  const make = (tag, className) => Object.assign(new Element(tag, className), { owner: state });
  const root = make("main");
  const block = root.appendChild(make("div", "connect"));
  const heading = block.appendChild(make("h2"));
  heading.id = "connect-heading";
  heading.textContent = "Connect your agent";
  for (const { id, name } of panels) {
    const panel = block.appendChild(make("div", "connect-panel"));
    panel.id = id;
    panel.appendChild(make("h3", "connect-name")).textContent = name;
    const code = panel.appendChild(make("pre")).appendChild(make("code"));
    code.textContent = id === "connect-claude-code" ? COMMAND : id;
    const button = panel.appendChild(make("button", "copy"));
    button.hidden = true;
    button.dataset.copy = code.textContent;
    if (id === "connect-claude-code") { button.dataset.label = "the Claude Code command"; }
  }
  block.appendChild(make("p")).textContent = "The remote server is best effort.";
  const status = make("p");
  const document = {
    getElementById: (id) => id === "copy-status" ? status : null,
    querySelector: (selector) => root.querySelector(selector),
    querySelectorAll: (selector) => root.querySelectorAll(selector),
    createElement: (tag) => make(tag),
    createTextNode: (text) => { const node = make("#text"); node.textContent = text; return node; },
  };
  runInNewContext(SCRIPT, { document, navigator: clipboard ? { clipboard } : {}, window: {} });
  const list = block.children.find((node) => node.getAttribute("role") === "tablist");
  return {
    state, block, status, list,
    tabs: () => (list ? list.children : []),
    panels: () => block.querySelectorAll(".connect-panel"),
    selected: () => (list ? list.children : []).filter((tab) => tab.getAttribute("aria-selected") === "true").map((tab) => tab.textContent),
    visible: () => block.querySelectorAll(".connect-panel").filter((panel) => !panel.hidden).map((panel) => panel.id),
  };
}

test("the template has the six panels in order, and labels for its copy buttons", () => {
  assert.deepEqual(PANELS.map((panel) => panel.name), ["Claude Code", "Codex", "Cursor", "VS Code", "Claude app", "Any other agent"]);
  for (const label of ["the Claude Code command", "the Codex command", "the server URL", "the setup line", "the check prompt"]) {
    assert.ok(LABELS.includes(label), `control: the template labels ${label}`);
  }
});

test("the headings become a tab row with Claude Code selected", () => {
  const app = browser();
  assert.ok(app.list, "a tablist is added");
  assert.equal(app.list.getAttribute("aria-labelledby"), "connect-heading");
  assert.equal(app.block.children.indexOf(app.list), 1, "after the heading, before the first panel");
  assert.deepEqual(app.tabs().map((tab) => tab.textContent), PANELS.map((panel) => panel.name));
  assert.deepEqual(app.selected(), ["Claude Code"]);
  assert.deepEqual(app.visible(), ["connect-claude-code"]);
  app.tabs().forEach((tab, i) => {
    const panel = app.panels()[i];
    assert.equal(tab.tagName, "BUTTON");
    assert.equal(tab.getAttribute("role"), "tab");
    assert.equal(tab.getAttribute("aria-controls"), panel.id);
    assert.equal(tab.id, `${panel.id}-tab`);
    assert.equal(tab.tabIndex, i === 0 ? 0 : -1);
    assert.equal(panel.getAttribute("role"), "tabpanel");
    assert.equal(panel.getAttribute("aria-labelledby"), tab.id);
    assert.equal(panel.querySelector(".connect-name").hidden, true, "the tab names the panel");
  });
});

test("a click selects its panel and hides the others", () => {
  const app = browser();
  app.tabs()[2].fire("click");
  assert.deepEqual(app.selected(), ["Cursor"]);
  assert.deepEqual(app.visible(), ["connect-cursor"]);
  assert.deepEqual(app.tabs().map((tab) => tab.tabIndex), [-1, -1, 0, -1, -1, -1]);
});

test("arrow keys, Home and End move the selection and the focus, and wrap", () => {
  const app = browser();
  const press = (at, key) => app.tabs()[at].fire("keydown", { key });
  assert.equal(press(0, "ArrowLeft").defaultPrevented, true);
  assert.deepEqual(app.selected(), ["Any other agent"]);
  assert.equal(app.state.focused, app.tabs()[5]);
  press(5, "ArrowRight");
  assert.deepEqual(app.selected(), ["Claude Code"]);
  press(0, "ArrowRight");
  assert.deepEqual(app.selected(), ["Codex"]);
  assert.deepEqual(app.visible(), ["connect-codex"]);
  press(1, "End");
  assert.deepEqual(app.selected(), ["Any other agent"]);
  press(5, "Home");
  assert.deepEqual(app.selected(), ["Claude Code"]);
  assert.equal(app.state.focused, app.tabs()[0]);
  const other = press(0, "a");
  assert.equal(other.defaultPrevented, false);
  assert.deepEqual(app.selected(), ["Claude Code"]);
});

test("a block without panels is left alone", () => {
  const app = browser({ panels: [] });
  assert.equal(app.list, undefined);
  assert.equal(app.block.children.length, 2);
});

test("the copy status names what was copied, and falls back to the text without a label", async () => {
  const written = [];
  const app = browser({ clipboard: { writeText: async (text) => { written.push(text); } } });
  const [labelled, plain] = app.block.querySelectorAll("button.copy");
  assert.equal(labelled.hidden, false, "the copy button shows when the clipboard exists");
  labelled.fire("click");
  await settled();
  assert.deepEqual(written, [COMMAND]);
  assert.equal(app.status.textContent, "Copied the Claude Code command");
  plain.fire("click");
  await settled();
  assert.equal(app.status.textContent, `Copied ${plain.dataset.copy}`);
});
