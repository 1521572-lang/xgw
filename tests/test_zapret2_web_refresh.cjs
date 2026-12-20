"use strict";

const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const test = require("node:test");
const vm = require("node:vm");

const source = fs.readFileSync(path.join(__dirname, "../src/xgw/ui/zapret2.js"), "utf8");

function page({stubRender = true, modeControls = false} = {}) {
  const listeners = new Map();
  const button = {
    addEventListener: (event, callback) => listeners.set(event, callback),
  };
  const makeElement = () => ({
    events: {},
    addEventListener(event, callback) { this.events[event] = callback; },
    querySelector() { return this; },
    focus() {},
    reportValidity() { return true; },
    dataset: {},
    replaceChildren(...children) { this.children = children; },
    append(...children) { this.children = children; },
  });
  const elements = new Map();
  const element = id => {
    if (!elements.has(id)) elements.set(id, makeElement());
    return elements.get(id);
  };
  const modeButtons = {
    selective: {...makeElement(), dataset: {mode: "selective"}},
    standalone: {...makeElement(), dataset: {mode: "standalone"}},
    off: {...makeElement(), dataset: {mode: "off"}},
  };
  const confirmations = [];
  let accept = false;
  const document = {
    hidden: false,
    documentElement: {dataset: {}},
    getElementById: id => id === "retry-overview" ? button : element(id),
    createElement: makeElement,
    querySelectorAll: selector => modeControls && selector === "[data-mode]"
      ? Object.values(modeButtons) : [],
    addEventListener: (event, callback) => listeners.set(event, callback),
  };
  const requests = [];
  const timers = new Map();
  let nextTimer = 0;
  const context = vm.createContext({
    AbortController,
    document,
    window: {
      addEventListener: (event, callback) => listeners.set(event, callback),
      confirm(message) {
        confirmations.push(message);
        return accept;
      },
    },
    localStorage: {getItem: () => null},
    fetch: (url, options) => new Promise(resolve => {
      assert.equal(url, "/api/zapret2/overview");
      assert.equal(options.method ?? "GET", "GET");
      requests.push(status => resolve({
        status, ok: status === 200, json: async () => ({}),
      }));
    }),
    setTimeout: (callback, delay) => {
      timers.set(++nextTimer, {callback, delay});
      return nextTimer;
    },
    clearTimeout: id => timers.delete(id),
  });
  vm.runInContext(source, context);
  if (stubRender) vm.runInContext("render = () => { online = true; controls(); };", context);
  return {
    requests,
    button,
    element,
    modeButtons,
    confirmations,
    acceptModeChange() { accept = true; },
    evaluate: script => vm.runInContext(script, context),
    emit: event => listeners.get(event)(),
    visibility(hidden) {
      document.hidden = hidden;
      listeners.get("visibilitychange")();
    },
    delays: () => [...timers.values()].map(timer => timer.delay),
    runTimer(delay) {
      const [id, timer] = [...timers].find(([, timer]) => timer.delay === delay);
      timers.delete(id);
      timer.callback();
    },
  };
}

const settle = () => new Promise(resolve => setImmediate(resolve));

test("YouTube and VPN is the primary action, whole-gateway direct mode is collapsed", () => {
  const html = fs.readFileSync(path.join(__dirname, "../src/xgw/ui/zapret2.html"), "utf8");
  const advanced = html.match(/<details class="zm-advanced">[\s\S]*?<\/details>/);
  assert.ok(advanced);
  assert.match(advanced[0], /data-mode="standalone"/);
  assert.match(advanced[0], /id="import-flowseal"/);
  assert.doesNotMatch(html.replace(advanced[0], ""), /data-mode="standalone"/);
  assert.match(html.slice(0, advanced.index), /data-mode="selective"[\s\S]*data-mode="off"/);

  const browser = page({stubRender: false, modeControls: true});
  const {selective, standalone} = browser.modeButtons;
  browser.evaluate(`
    globalThis.sent = [];
    command = (action, body) => sent.push([action, body]);
    render({zapret2: {mode: "off", state: "off", config_key: "first", youtube_scope: true,
      blockers: {selective: [], standalone: ["Другой режим недоступен"]}}});
  `);
  assert.equal(selective.textContent, "YouTube через zapret2 + VPN");
  assert.match(selective.title, /сайт и видео YouTube.*домашнего IP.*VPN-серверы подписок/);
  assert.equal(browser.element("mode-blockers").textContent, "");
  assert.match(browser.element("standalone-blockers").textContent, /Другой режим/);
  assert.equal(standalone.disabled, true);
  assert.equal(selective.disabled, false);
  selective.events.click();
  assert.match(browser.confirmations[0], /новые соединения вернутся на VPN/);
  assert.doesNotMatch(browser.confirmations[0], /без VPN|приостановлены/);
  assert.equal(browser.evaluate("sent.length"), 0);
  browser.acceptModeChange();
  selective.events.click();
  assert.equal(browser.evaluate("JSON.stringify(sent)"),
    JSON.stringify([["mode", {mode: "selective", expected: "first"}]]));
  browser.evaluate(`
    window.confirm = () => { latest.config_key = "changed"; return true; };
  `);
  selective.events.click();
  assert.equal(browser.evaluate("sent.length"), 1);
});

test("mixed and legacy domain sets keep a generic label and respect selective blockers", () => {
  const browser = page({stubRender: false, modeControls: true});
  const {selective, standalone} = browser.modeButtons;
  browser.evaluate(`
    render({zapret2: {mode: "selective", state: "fallback", config_key: "second",
      youtube_scope: false, blockers: {selective: ["Нужна проверка CDN"], standalone: []}}});
  `);
  assert.equal(selective.textContent, "Домены через zapret2 + VPN");
  assert.equal(browser.element("mode").textContent, selective.textContent);
  assert.doesNotMatch(selective.title, /YouTube/);
  assert.match(browser.element("mode-blockers").textContent, /проверка CDN/);
  assert.equal(standalone.disabled, false);
  assert.equal(selective.disabled, true);
  selective.events.click();
  assert.equal(browser.confirmations.length, 0);
  browser.evaluate(`
    delete latest.youtube_scope;
    latest.blockers.selective = [];
    latest.mode = "standalone";
    controls();
  `);
  assert.equal(selective.textContent, "Домены через zapret2 + VPN");
  assert.match(selective.title, /нужен настроенный сервер/);
  browser.evaluate('latest.job = {state: "running"}; controls();');
  assert.ok(selective.disabled && standalone.disabled);
  browser.evaluate('delete latest.job; unavailable("offline");');
  assert.ok(selective.disabled && standalone.disabled);
});

test("gateway-wide mode changes require confirmation and retain the policy revision", () => {
  const browser = page({modeControls: true});
  const {standalone, off} = browser.modeButtons;
  browser.evaluate(`
    globalThis.sent = [];
    command = (action, body) => sent.push([action, body]);
    online = true;
    latest = {mode: "off", config_key: "before", can_off: true, blockers: {standalone: []}};
    controls();
  `);
  standalone.events.click();
  assert.match(browser.confirmations[0], /весь шлюз.*без VPN/);
  assert.equal(browser.evaluate("sent.length"), 0);
  browser.acceptModeChange();
  standalone.events.click();
  assert.equal(browser.evaluate("JSON.stringify(sent.pop())"),
    JSON.stringify(["mode", {mode: "standalone", expected: "before"}]));

  browser.evaluate('latest.mode = "standalone"; latest.config_key = "direct"; controls();');
  assert.equal(off.textContent, "Запросить возврат к VPN");
  off.events.click();
  assert.match(browser.confirmations.at(-1), /нужен настроенный сервер/);
  assert.equal(browser.evaluate("JSON.stringify(sent.pop())"),
    JSON.stringify(["mode", {mode: "off", expected: "direct"}]));
  browser.evaluate('latest.mode = "off"; latest.gateway_route = "vpn_restoring"; controls();');
  assert.equal(off.disabled, true);
});

test("home panel hides VPN indications until the gateway route is confirmed", () => {
  const app = fs.readFileSync(path.join(__dirname, "../src/xgw/ui/app.js"), "utf8");
  const start = "  showTab(tab);\n  load();";
  assert.ok(app.includes(start));
  const elements = new Map();
  const element = id => {
    if (!elements.has(id)) elements.set(id, {
      dataset: {}, addEventListener() {}, setAttribute() {},
      parentElement: {addEventListener() {}},
    });
    return elements.get(id);
  };
  const context = {
    document: {getElementById: element, querySelectorAll: () => [], addEventListener() {}},
    window: {addEventListener() {}}, navigator: {},
  };
  vm.runInNewContext(app.replace(start, "  globalThis.showRoute = renderHero;"), context);
  const state = {
    updated: 1, capture: {mode: "on", loaded: true, lifecycle: "connected", local: true},
    zapret2: {gateway_route: "standalone"}, power: {can_off: true},
    xray: {ok: true}, members: [{selected: true, tag: "proxy", name: "test"}],
  };
  context.showRoute(state, false);
  assert.equal(element("power-title").textContent, "Шлюз работает без VPN");
  assert.equal(element("lifecycle").hidden, true);
  assert.equal(element("current").hidden, true);
  assert.equal(element("power").disabled, true);
  context.showRoute(state, true);
  assert.equal(element("power-title").textContent, "Режим без VPN не подтверждён");
  state.zapret2.gateway_route = "vpn_restoring";
  context.showRoute(state, false);
  assert.equal(element("power-title").textContent, "Возврат к VPN");
  state.zapret2.gateway_route = null;
  state.capture.lifecycle = "connecting";
  context.showRoute(state, false);
  assert.equal(element("power-title").textContent, "VPN не подтверждён");
  state.capture.lifecycle = "connected";
  context.showRoute(state, false);
  assert.equal(element("power-title").textContent, "VPN включён");
  assert.equal(element("current").hidden, false);
});

test("CDN probe text shows range only for explicit positive evidence", () => {
  const browser = page();
  const text = input => browser.evaluate("probeText(" + JSON.stringify(input) + ', "Нет данных")');
  const media = {ok: true, phase: "body", http: 206, bytes: 65536};
  assert.match(text({...media, range_verified: true}), /Точный диапазон/);
  assert.doesNotMatch(text(media), /Точный диапазон/);
  assert.doesNotMatch(text({...media, range_verified: false}), /Точный диапазон/);
  assert.doesNotMatch(text({ok: true, http: 204, bytes: 0}), /Точный диапазон/);
});

test("ALT9 form only writes changed exclusions while the backend allows editing", () => {
  const browser = page();
  browser.evaluate(`
    online = true;
    latest = {mode: "off", can_edit: true, can_edit_flowseal_exclusions: true,
      selected_strategy: "flowseal_alt9", config_key: "initial",
      strategies: ["multisplit"], domains: ["domain:youtube.com", "domain:googlevideo.com"],
      flowseal_exclude_domains: ["saved.youtube.com"], check_seconds: 180, retry_seconds: 300,
      daily_probe_mb: 256};
    command = (action, body) => { sent = {action, body}; };
    openSettings();
  `);
  const field = browser.element("setting-flowseal-exclusions");
  const form = browser.element("settings-form");
  const submit = () => {
    form.events.submit({preventDefault() {}, currentTarget: form});
    return JSON.parse(browser.evaluate("JSON.stringify(sent)"));
  };
  assert.equal(browser.element("flowseal-exclusion-settings").hidden, false);
  assert.equal(field.value, "saved.youtube.com");
  assert.equal(submit().body.settings.flowseal_exclude_domains, undefined);
  field.value = "  NEW.GOOGLEVIDEO.COM\r\n\n";
  const update = submit();
  assert.deepEqual(update.body.settings.flowseal_exclude_domains, ["new.googlevideo.com"]);
  assert.equal(update.body.expected, "initial");
  browser.evaluate(`latest.can_edit_flowseal_exclusions = false; controls();`);
  assert.equal(field.readOnly, true);
  assert.match(browser.element("flowseal-exclusion-hint").textContent, /Только чтение/);
  assert.equal(submit().body.settings.flowseal_exclude_domains, undefined);
  browser.evaluate(`latest.can_edit_flowseal_exclusions = true; controls();`);
  field.value = "";
  assert.deepEqual(submit().body.settings.flowseal_exclude_domains, []);
  browser.evaluate(`delete latest.flowseal_exclude_domains; openSettings();`);
  assert.equal(browser.element("flowseal-exclusion-settings").hidden, true);
  assert.equal(submit().body.settings.flowseal_exclude_domains, undefined);
});

test("queue loss fields preserve zero and clear absent or stale observations", () => {
  const browser = page();
  browser.evaluate(
    "renderCounters({queue_dropped: 7, queue_overflow: 7, queue_netlink_dropped: 0})",
  );
  assert.equal(browser.element("queue-dropped").textContent, "7");
  assert.equal(browser.element("queue-overflow").textContent, "7");
  assert.equal(browser.element("queue-netlink-dropped").textContent, "0");
  browser.evaluate("unavailable('offline')");
  for (const name of ["queue-dropped", "queue-overflow", "queue-netlink-dropped"]) {
    assert.equal(browser.element(name).textContent, "Нет данных");
  }
  browser.evaluate("renderCounters({queue_dropped: 0})"); // legacy backend
  assert.equal(browser.element("queue-dropped").textContent, "0");
  assert.equal(browser.element("queue-overflow").textContent, "Нет данных");
});

test("overview displays verified queue depth and clears it when evidence is unavailable", () => {
  const markup = fs.readFileSync(path.join(__dirname, "../src/xgw/ui/zapret2.html"), "utf8");
  assert.match(markup, /id="queue-pending-packets"/);
  const browser = page({stubRender: false});
  const card = {state: "active", fresh: true, policy_matched: true};
  const depth = browser.element("queue-pending-packets");
  const show = patch => browser.evaluate("render(" + JSON.stringify({
    zapret2: {...card, counters: {queue_pending_packets: 0}, ...patch},
  }) + ")");
  show({});
  assert.equal(depth.textContent, "0");
  show({counters: {queue_pending_packets: 4}});
  assert.equal(depth.textContent, "4");
  for (const patch of [
    {state: "off"}, {fresh: false}, {policy_matched: false},
    {counters: {queue_dropped: 0}}, {counters: {queue_pending_packets: true}},
  ]) {
    show(patch);
    assert.equal(depth.textContent, "Нет данных");
  }
  show({});
  browser.evaluate("unavailable('offline')");
  assert.equal(depth.textContent, "Нет данных");
});

test("queue drop journal spells out the two deltas and their generation", () => {
  const browser = page();
  browser.evaluate(`renderJournal({available: true, epoch: "trial", omitted: 0, events: [{
    phase: "queue_drops", at: 1000, unit: "xgw-nfqws2.service", generation: 12,
    queue: 201, overflow_delta: 3, netlink_delta: 0
  }]})`);
  const [item] = browser.element("event-list").children;
  const description = item.children[1].textContent;
  assert.match(description, /поколение 12/);
  assert.match(description, /переполнение \+3/);
  assert.match(description, /доставка netlink \+0/);
});

test("worker fault journal distinguishes an IP list failure", () => {
  const browser = page();
  browser.evaluate(`renderJournal({available: true, epoch: "trial", omitted: 0, events: [{
    phase: "worker_fault", at: 1000, unit: "xgw-nfqws2.service", generation: 9,
    queue: 201, reason: "ipset_reload_failed"
  }]})`);
  const [item] = browser.element("event-list").children;
  assert.match(item.children[1].textContent, /поколение 9.*Ошибка загрузки списка IP-адресов/);
});

test("stalled queue journal shows backlog and elapsed time", () => {
  const browser = page();
  browser.evaluate(`renderJournal({available: true, epoch: "trial", omitted: 0, events: [{
    phase: "queue_stalled", at: 1000, unit: "xgw-nfqws2.service", generation: 9,
    queue: 201, pending_packets: 4, stalled_ms: 20000
  }]})`);
  const [item] = browser.element("event-list").children;
  assert.match(item.children[1].textContent, /Обработка очереди остановилась.*ожидают: 4.*мс/);
});

test("online bypasses backoff and coalesces with an in-flight GET", async () => {
  const browser = page();
  browser.requests[0](503);
  await settle();
  assert.deepEqual(browser.delays(), [8000]);
  browser.emit("online");
  assert.equal(browser.requests.length, 2);
  assert.deepEqual(browser.delays(), [5000]);

  browser.emit("online");
  browser.emit("online");
  assert.equal(browser.requests.length, 2);
  browser.requests[1](503);
  await settle();
  assert.deepEqual(browser.delays(), [0]);
  browser.runTimer(0);
  browser.requests[2](200);
  await settle();
  assert.equal(browser.requests.length, 3);
  assert.deepEqual(browser.delays(), [4000]);
});

test("online leaves a hidden or unauthenticated page idle", async () => {
  const browser = page();
  browser.requests[0](503);
  await settle();
  browser.visibility(true);
  browser.emit("online");
  assert.equal(browser.requests.length, 1);
  assert.deepEqual(browser.delays(), []);

  browser.visibility(false);
  assert.equal(browser.requests.length, 2);
  browser.requests[1](401);
  await settle();
  browser.emit("online");
  assert.equal(browser.requests.length, 2);
  assert.deepEqual(browser.delays(), []);
});

test("retry is offered after a read failure and never starts overlapping requests", async () => {
  const browser = page();
  assert.equal(browser.button.hidden, true);
  browser.requests[0](503);
  await settle();
  assert.equal(browser.button.hidden, false);
  assert.equal(browser.button.disabled, false);
  assert.deepEqual(browser.delays(), [8000]);
  browser.emit("click");
  browser.emit("click");
  assert.equal(browser.button.disabled, true);
  assert.equal(browser.requests.length, 2);
  browser.requests[1](200);
  await settle();
  assert.equal(browser.button.hidden, true);
  assert.deepEqual(browser.delays(), [4000]);
});

test("expired login hides retry and stops polling", async () => {
  const browser = page();
  browser.requests[0](503);
  await settle();
  browser.emit("click");
  browser.requests[1](401);
  await settle();
  assert.equal(browser.button.hidden, true);
  browser.emit("click");
  assert.equal(browser.requests.length, 2);
  assert.deepEqual(browser.delays(), []);
});
