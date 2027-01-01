"use strict";

const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const test = require("node:test");
const vm = require("node:vm");

const source = fs.readFileSync(path.join(__dirname, "../src/xgw/ui/app.js"), "utf8");
const startup = "  showTab(tab);\n  load();";

class Element {
  dataset = {};
  classList = {toggle() {}};
  style = {};
  attrs = {};
  children = [];
  events = {};
  textContent = "";

  addEventListener(event, callback) { this.events[event] = callback; }
  setAttribute(key, value) { this.attrs[key] = value; }
  removeAttribute(key) { delete this.attrs[key]; }
  toggleAttribute(key, force) {
    if (force) this.setAttribute(key, "");
    else this.removeAttribute(key);
  }
  append(...children) { this.children.push(...children); }
  replaceChildren(...children) { this.children = children; }
  contains(element) {
    return this === element || this.children.some(child => child.contains(element));
  }
  querySelectorAll() { return []; }
  focus() {}
  showModal() {}
  text() { return [this.textContent, ...this.children.map(child => child.text())].join(" "); }
}

function createTextNode(value) {
  const node = new Element();
  node.textContent = String(value);
  return node;
}

function page(storage = new Map(), clipboard, actionHelp = []) {
  const elements = new Map();
  const element = id => {
    if (!elements.has(id)) elements.set(id, new Element());
    return elements.get(id);
  };
  const periods = ["1", "7", "30"];
  for (const days of periods) element(days).dataset.days = days;
  element("tab-subs").parentElement = new Element();
  const documentEvents = new Map();
  const windowEvents = new Map();
  const document = {
    body: element("body"),
    getElementById: element,
    querySelectorAll: selector => {
      if (selector === ".action-help") return actionHelp;
      return selector === ".usage-period" ? periods.map(element) : [];
    },
    hasFocus: () => true,
    addEventListener: (event, callback) => documentEvents.set(event, callback),
    createElement: () => new Element(),
    createElementNS: () => new Element(),
    createTextNode,
  };
  let now = 0;
  let reloads = 0;
  let closed = 0;
  let channel;
  class BroadcastChannel {
    constructor() { channel = this; }
    postMessage() {}
  }
  const requests = [];
  const timers = new Map();
  const context = {
    AbortController, Node: Element, document, navigator: {clipboard},
    BroadcastChannel,
    window: {
      BroadcastChannel,
      addEventListener: (event, callback) => windowEvents.set(event, callback),
      close() {
        closed++;
        windowEvents.get("pagehide")();
      },
    },
    performance: {now: () => now},
    location: {reload: () => reloads++},
    localStorage: {
      getItem: key => storage.get(key),
      setItem: (key, value) => storage.set(key, value),
    },
    setTimeout(callback, delay) {
      const handle = Symbol();
      timers.set(handle, {callback, at: now + delay});
      return handle;
    },
    clearTimeout: handle => timers.delete(handle),
    fetch: (url, options) => new Promise((resolve, reject) => {
      const queuedAction = url === "/api/refresh" || url === "/api/scan";
      const directAction = ["/api/cores/rollback", "/api/add", "/api/subscription/edit",
        "/api/subscription/remove", "/api/link/remove"].includes(url);
      assert.equal(options.method ?? "GET", queuedAction || directAction ? "POST" : "GET");
      assert.equal(options.credentials, "same-origin");
      if (url !== "/api/state" && !directAction) assert.ok(options.signal);
      options.signal?.addEventListener("abort", () => reject(new Error("aborted")), {once: true});
      requests.push({url, options, respond(status, body) {
        resolve({status, ok: status === 200, json: async () => body});
      }});
    }),
  };
  assert.ok(source.includes(startup));
  vm.runInNewContext(source.replace(startup, `
    state = {};
    render = () => {
      wantPool(state);
      renderRequestWait(state, "scan");
      renderRequestWait(state, "refresh");
      renderRequestWait(state, "speed");
    };
    globalThis.poll = wantUsage;
    globalThis.initServerTabs = () => showTab(tab);
    globalThis.showPool = pool => { tab = "pool"; state = {free_pool: pool}; render(); };
    globalThis.drawPoolSnapshot = (snapshot, rows) => {
      tab = "pool";
      state = snapshot;
      poolList = {servers: rows};
      drawPool(state);
    };
    globalThis.showNotes = renderNotes;
    globalThis.showNetcheck = renderNetcheck;
    globalThis.showEvents = renderEvents;
    globalThis.showTailscale = renderTailscale;
    globalThis.showCores = snapshot => { state = snapshot; renderCores(snapshot); };
    globalThis.openSubscriptionEdit = editSubscription;
    globalThis.showSubscriptions = snapshot => { state = snapshot; renderSubs(snapshot); };
    globalThis.showLinks = snapshot => { state = snapshot; renderLinks(snapshot); };
    globalThis.poolReport = () => poolList;
    globalThis.currentState = () => state;
  `), context);
  return {
    requests, element, poll: context.poll, reloads: () => reloads,
    keyDown: event => documentEvents.get("keydown")(event),
    setActive: node => { document.activeElement = node; },
    initServerTabs: context.initServerTabs,
    showPool: context.showPool, poolReport: context.poolReport, showNotes: context.showNotes,
    drawPoolSnapshot: context.drawPoolSnapshot,
    currentState: context.currentState, showNetcheck: context.showNetcheck,
    showEvents: context.showEvents,
    showTailscale: context.showTailscale,
    showCores: context.showCores, openSubscriptionEdit: context.openSubscriptionEdit,
    showSubscriptions: context.showSubscriptions, showLinks: context.showLinks,
    select: days => element(days).events.click(),
    emit: event => windowEvents.get(event)(),
    hide() {
      document.hidden = true;
      documentEvents.get("visibilitychange")();
    },
    yieldToNewTab() {
      channel.onmessage({data: {at: Date.now() + 1000, id: 1}});
    },
    closed: () => closed,
    advance(milliseconds) {
      now += milliseconds;
      for (const [handle, timer] of timers) {
        if (timer.at > now) continue;
        timers.delete(handle);
        timer.callback();
      }
    },
  };
}

const settle = () => new Promise(resolve => setImmediate(resolve));
const submitDraft = browser => browser.element("add").events.submit({preventDefault() {}});
const typeDraft = (browser, value) => {
  const field = browser.element("add-text");
  field.value = value;
  field.events.input();
};
const report = (days, down = 9000) => ({
  days, since: "2026-12-01", devices: [], subscriptions: [],
  wan: {up: 3000, down}, gateway: {up: 3000, down},
});

function androidPage() {
  const script = fs.readFileSync(path.join(__dirname, "../android/app/src/main/assets/app.js"), "utf8");
  const boot = "  start();\n  window.xgwLink();";
  assert.ok(script.includes(boot));
  const elements = new Map();
  const element = id => {
    if (!elements.has(id)) elements.set(id, new Element());
    return elements.get(id);
  };
  const context = {
    Node: Element, window: {},
    document: {
      getElementById: element,
      createElement: () => new Element(),
      createTextNode,
      addEventListener() {},
    },
  };
  vm.runInNewContext(script.replace(boot, `
    globalThis.showTailscale = renderTailscale;
    globalThis.showEvents = renderEvents;
  `), context);
  return {element, showTailscale: context.showTailscale, showEvents: context.showEvents};
}

test("Android renders the phone API's nullable Tailscale presence without a native bridge", () => {
  const {element, showTailscale} = androidPage();
  const peer = {name: "phone", ip: "100.64.1.9", direct: true};
  const card = {state: "running", peers: [peer], exit: {advertised: true}};
  for (const [online, label] of [[true, "в сети"], [false, "не в сети"], [null, "статус неизвестен"]]) {
    peer.online = online;
    showTailscale({tailscale: card});
    const rows = element("ts-peers");
    assert.equal(rows.children.length, 1);
    assert.ok(rows.text().includes(label));
    if (online === true) assert.doesNotMatch(rows.text(), /не в сети/);
    assert.match(rows.text(), /Правило без VPN/);
    assert.match(element("ts-exit-note").textContent, /одобрения неизвестен/);
  }
  card.peers = [];
  showTailscale({tailscale: card});
  assert.equal(element("ts-peers-block").hidden, true);
  assert.equal(element("ts-peers").children.length, 0);
});

for (const [platform, open] of [["Web", page], ["Android", androidPage]]) {
  test(`${platform} distinguishes a journal read error from an empty journal`, () => {
    const view = open();
    const events = view.element("events");
    view.showEvents({events: [], events_read_failed: true});
    assert.match(events.text(), /Не удалось прочитать журнал событий/);
    view.showEvents({events: []});
    assert.match(events.text(), /Событий пока нет/);
    view.showEvents({events: [{kind: "apply", detail: "событие после восстановления"}]});
    assert.match(events.text(), /событие после восстановления/);
  });
}

test("Tailscale presence stays separate from the configured exit rule", () => {
  const browser = page();
  const peer = {name: "phone", ip: "100.64.1.9", LastProtocol: "historical-marker"};
  const card = {state: "running", peers: [peer], exit: {advertised: true}};
  const render = () => browser.showTailscale({tailscale: card});
  render();
  assert.equal(browser.element("ts-chip").textContent, "статус неизвестен");
  assert.match(browser.element("ts-exit-note").textContent, /одобрения неизвестен/);
  const rows = browser.element("ts-peers");
  assert.match(rows.text(), /статус неизвестен/);
  card.self_online = true;
  peer.online = true;
  render();
  assert.equal(browser.element("ts-chip").textContent, "в сети");
  assert.match(rows.text(), /в сети/);
  assert.doesNotMatch(rows.text(), /не в сети|неизвестен/);
  peer.online = false;
  render();
  assert.match(rows.text(), /не в сети/);
  assert.match(rows.text(), /Правило VPN/);
  card.self_online = false;
  peer.online = null;
  peer.direct = true;
  render();
  assert.equal(browser.element("ts-chip").textContent, "нет связи");
  assert.match(rows.text(), /статус неизвестен/);
  assert.match(rows.text(), /Правило без VPN/);
  assert.doesNotMatch(rows.text(), /historical-marker/);
  assert.equal(browser.requests.length, 0);
});

test("the web form preserves a new draft while the previous add completes", async () => {
  const browser = page(new Map(), {readText: async () => " https://example.org/second "});
  const field = browser.element("add-text");
  typeDraft(browser, "https://example.org/first");
  const first = submitDraft(browser);
  assert.equal(browser.element("add-submit").dataset.busy, "1");
  assert.deepEqual(JSON.parse(browser.requests[0].options.body), {
    text: "https://example.org/first", allow_http: false,
  });

  await browser.element("paste").events.click();
  assert.equal(field.value, "https://example.org/second");
  browser.requests[0].respond(200, {ok: true, text: "Готово"});
  await settle();
  assert.equal(browser.requests[1].url, "/api/state");
  browser.requests[1].respond(200, {});
  await first;
  assert.equal(field.value, "https://example.org/second");
  assert.equal(browser.element("add-submit").dataset.busy, undefined);

  const second = submitDraft(browser);
  assert.deepEqual(JSON.parse(browser.requests[2].options.body), {
    text: "https://example.org/second", allow_http: false,
  });
  browser.requests[2].respond(200, {ok: true, text: "Готово"});
  await settle();
  browser.requests[3].respond(200, {});
  await second;
  assert.equal(field.value, "");
});

test("the HTTP subscription confirmation belongs to the draft that opened it", async () => {
  const browser = page();
  const dialog = browser.element("confirm-dialog");
  typeDraft(browser, "http://example.org/first");
  await submitDraft(browser);
  typeDraft(browser, "http://example.org/second");
  typeDraft(browser, "http://example.org/first");
  dialog.returnValue = "yes";
  dialog.events.close();
  assert.equal(browser.requests.length, 0);

  await submitDraft(browser);
  dialog.returnValue = "yes";
  dialog.events.close();
  assert.equal(browser.requests[0].url, "/api/add");
  assert.deepEqual(JSON.parse(browser.requests[0].options.body), {
    text: "http://example.org/first", allow_http: true,
  });
  browser.requests[0].respond(200, {ok: false, text: "Подписка не добавлена"});
  await settle();
  browser.requests[1].respond(200, {});
  await settle();
  assert.equal(browser.element("add-text").value, "http://example.org/first");

  await submitDraft(browser);
  dialog.events.close(); // закрытие клавишей Esc не задаёт новое значение
  assert.equal(browser.requests.length, 2);
});

test("a rejected subscription POST reloads for sign-in and keeps the draft until navigation", async () => {
  const browser = page();
  typeDraft(browser, "https://example.org/subscription");
  const result = submitDraft(browser);
  browser.requests[0].respond(401);
  await result;
  assert.equal(browser.reloads(), 1);
  assert.equal(browser.element("add-text").value, "https://example.org/subscription");
  assert.equal(browser.requests.length, 1);
});

test("escaping a reopened subscription editor does not reuse Save", async () => {
  const browser = page();
  const dialog = browser.element("edit-sub-dialog");
  const editor = browser.element("edit-sub-body");
  const subscription = {name: "fixture", http: true, allow_http: false};
  browser.openSubscriptionEdit(subscription);
  const [, agent, , headers, allowHttp] = editor.children[0].children;
  agent.value = " Fixture/1.0 ";
  headers.value = "X-Fixture: first:second\nunusable line";
  allowHttp.children[0].checked = true;
  dialog.returnValue = "save";
  const save = dialog.events.close();
  assert.equal(browser.requests[0].url, "/api/subscription/edit");
  assert.deepEqual(JSON.parse(browser.requests[0].options.body), {
    name: "fixture", user_agent: "Fixture/1.0", headers: {"X-Fixture": "first:second"},
    allow_http: true,
  });
  browser.requests[0].respond(200, {ok: true, text: "Готово"});
  await settle();
  browser.requests[1].respond(200, {});
  await save;

  browser.openSubscriptionEdit(subscription);
  editor.children[0].children[1].value = "Unsubmitted/1.0";
  const escape = dialog.events.close(); // Esc does not set returnValue
  assert.equal(browser.requests.length, 2);
  await escape;
});

for (const [scenario, activeAfterClose, reopens, expected] of [
  ["after native focus clears", "body", false, 1],
  ["while the closed editor still has focus", "editor", false, 1],
  ["when another control has focus", "add-text", false, 0],
  ["when the editor reopens", "body", true, 0],
]) {
  test("subscription dialog focus: " + scenario, async () => {
    const browser = page();
    const dialog = browser.element("edit-sub-dialog");
    const list = browser.element("subs");
    const selected = {name: "fixture", host: "before.example.test", managed: true};
    const update = sub => browser.showSubscriptions({subscriptions: [sub], links: []});
    const edit = () => list.children[0].children[1].children[0];
    update(selected);
    edit().events.click();
    const editor = browser.element("edit-sub-body");
    const field = editor.children[0].children[1];
    dialog.append(editor);
    browser.setActive(field);
    update({...selected, host: "after.example.test"});
    const replacement = edit();
    list.querySelectorAll = () => [replacement];
    replacement.getClientRects = () => [{}];
    let restored = 0;
    replacement.focus = () => { restored++; };
    await dialog.events.close();
    assert.equal(restored, 0);

    browser.setActive(activeAfterClose === "editor" ? field : browser.element(activeAfterClose));
    if (reopens) {
      edit().events.click();
      dialog.open = true;
    }
    browser.advance(0);
    assert.equal(restored, expected);
    assert.equal(browser.requests.length, 0);
  });
}

test("subscription dialog focus: missing trigger while the closed confirmation still has focus", () => {
  const browser = page();
  const dialog = browser.element("confirm-dialog");
  const list = browser.element("subs");
  const selected = {name: "fixture", managed: true};
  browser.showSubscriptions({subscriptions: [selected], links: []});
  list.children[0].children[1].children.at(-1).events.click();
  const cancel = new Element();
  dialog.append(cancel);
  browser.setActive(cancel);
  browser.showSubscriptions({subscriptions: [], links: []});
  const add = browser.element("add-text");
  let restored = 0;
  add.focus = () => { restored++; };
  dialog.returnValue = "cancel";
  dialog.events.close();

  browser.advance(0);
  assert.equal(restored, 1);
  assert.equal(browser.requests.length, 0);
});

test("removing the last subscription requires confirming the updated warning", async () => {
  const browser = page();
  const dialog = browser.element("confirm-dialog");
  const note = browser.element("confirm-text");
  const selected = {name: "fixture", managed: true};
  const open = () => browser.element("subs").children[0].children[1].children.at(-1).events.click();
  const confirm = () => {
    dialog.returnValue = "yes";
    dialog.events.close();
  };
  browser.showSubscriptions({subscriptions: [selected, {name: "other"}], links: []});
  open();
  assert.doesNotMatch(note.textContent, /единственная подписка/);
  browser.showSubscriptions({subscriptions: [selected], links: []});
  confirm();
  assert.equal(browser.requests.length, 0);
  assert.match(browser.element("toasts").text(), /Список подписок изменился/);

  open();
  assert.match(note.textContent, /единственная подписка/);
  confirm();
  assert.equal(browser.requests[0].url, "/api/subscription/remove");
  assert.deepEqual(JSON.parse(browser.requests[0].options.body), {name: "fixture"});
  browser.requests[0].respond(200, {ok: true, text: "Готово"});
  await settle();
  browser.requests[1].respond(200, {});
  await settle();
  assert.equal(browser.requests.length, 2);
});

test("the web panel rechecks a removable server link when its dialog closes", async () => {
  const browser = page();
  const dialog = browser.element("confirm-dialog");
  const link = {id: "0123456789ab", label: "Fixture", managed: true};
  const open = () => browser.element("links").children[0].children[1].events.click();
  const confirm = () => {
    dialog.returnValue = "yes";
    dialog.events.close();
  };
  browser.showLinks({links: [link]});
  open();
  browser.showLinks({links: [{...link, managed: false}]});
  confirm();
  assert.equal(browser.requests.length, 0);
  assert.match(browser.element("toasts").text(), /Список ссылок изменился/);

  browser.showLinks({links: [link]});
  open();
  confirm();
  assert.equal(browser.requests[0].url, "/api/link/remove");
  assert.deepEqual(JSON.parse(browser.requests[0].options.body), {id: link.id});
  browser.requests[0].respond(200, {ok: true, text: "Готово"});
  await settle();
  browser.requests[1].respond(200, {});
  await settle();
  assert.equal(browser.requests.length, 2);
});

test("rapid selection queues only the latest period and ignores the older report", async () => {
  const browser = page();
  browser.poll();
  browser.select("7");
  browser.select("30");
  browser.poll();
  assert.deepEqual(browser.requests.map(request => request.url), ["/api/traffic?days=1"]);
  assert.equal(browser.element("30").attrs["aria-pressed"], "true");
  browser.requests[0].respond(200, report(1, 2000));
  await settle();
  assert.equal(browser.element("usage-subs").children.length, 0);
  assert.deepEqual(browser.requests.map(request => request.url), [
    "/api/traffic?days=1", "/api/traffic?days=30",
  ]);
  browser.requests[1].respond(200, report(30));
  await settle();
  assert.match(browser.element("usage-text").textContent, /^За 30 дней/);
  assert.match(browser.element("usage-subs").text(), /Всего через провайдера \(WAN\).*↓ 9 КБ · ↑ 3 КБ/);
  browser.select("7");
  assert.equal(browser.element("usage-subs").children.length, 0);
  browser.requests[2].respond(200, report(30));
  await settle();
  assert.match(browser.element("usage-text").textContent, /неполный отчёт/);
  assert.equal(browser.element("usage-subs").children.length, 0);
});

test("returning to the first traffic period discards its pending response", async () => {
  const browser = page();
  browser.poll();
  browser.select("7");
  browser.select("1");
  assert.equal(browser.requests.length, 1);
  browser.requests[0].respond(200, report(1, 2000));
  await settle();
  assert.equal(browser.element("usage-subs").children.length, 0);
  assert.deepEqual(browser.requests.map(request => request.url), [
    "/api/traffic?days=1", "/api/traffic?days=1",
  ]);
  browser.requests[1].respond(200, report(1, 9000));
  await settle();
  assert.equal(browser.element("1").attrs["aria-pressed"], "true");
  assert.match(browser.element("usage-subs").text(), /↓ 9 КБ · ↑ 3 КБ/);
});

test("an HTTP 200 error preserves the same period and retries on a shorter interval", async () => {
  const storage = new Map([["xgw-usage-days", "7"]]);
  const browser = page(storage);
  browser.poll();
  browser.requests[0].respond(200, report(7));
  await settle();
  browser.advance(59999);
  browser.poll();
  assert.equal(browser.requests.length, 1);
  browser.advance(1);
  browser.poll();
  browser.requests[1].respond(200, {days: 7, error: "учёт трафика не прочитан"});
  await settle();
  assert.match(browser.element("usage-text").textContent, /^За 7 дней.*Последние полученные данные/);
  assert.match(browser.element("usage-subs").text(), /↓ 9 КБ · ↑ 3 КБ/);
  browser.advance(9999);
  browser.poll();
  assert.equal(browser.requests.length, 2);
  browser.advance(1);
  browser.poll();
  browser.requests[2].respond(200, report(7, 12000));
  await settle();
  assert.doesNotMatch(browser.element("usage-text").textContent, /Не получилось/);
  assert.match(browser.element("usage-subs").text(), /↓ 12 КБ · ↑ 3 КБ/);
  assert.ok(browser.requests.every(request => request.url === "/api/traffic?days=7"));

  browser.select("30");
  browser.requests[3].respond(401);
  await settle();
  assert.equal(browser.reloads(), 1);
  const reopened = page(storage);
  reopened.poll();
  assert.equal(reopened.element("30").attrs["aria-pressed"], "true");
  assert.equal(reopened.requests[0].url, "/api/traffic?days=30");
});

test("busy traffic reader retries the chosen period without replacing it", async () => {
  const browser = page(new Map([["xgw-usage-days", "30"]]));
  browser.poll();
  const error = "уже формируются другие отчёты о трафике";
  browser.requests[0].respond(200, {days: 30, error});
  await settle();
  assert.ok(browser.element("usage-text").textContent.includes(error));
  browser.advance(10000);
  browser.poll();
  assert.equal(browser.requests[1].url, "/api/traffic?days=30");
  browser.requests[1].respond(200, report(30, 12000));
  await settle();
  assert.ok(!browser.element("usage-text").textContent.includes(error));
  assert.match(browser.element("usage-subs").text(), /↓ 12 КБ · ↑ 3 КБ/);
});

test("incomplete traffic data keeps the last report and retries the selected period", async () => {
  const browser = page(new Map([["xgw-usage-days", "7"]]));
  browser.poll();
  browser.requests[0].respond(200, report(7));
  await settle();
  const invalid = [
    {...report(7), devices: {}},
    {...report(7), gateway: null},
    {...report(7), subscriptions: [{name: "main", up: 0, down: "broken"}]},
  ];
  browser.advance(60000);
  for (const [index, response] of invalid.entries()) {
    browser.poll();
    browser.requests[index + 1].respond(200, response);
    await settle();
    assert.match(browser.element("usage-text").textContent, /Последние полученные данные.*неполный отчёт/);
    assert.match(browser.element("usage-subs").text(), /↓ 9 КБ · ↑ 3 КБ/);
    browser.advance(10000);
  }
  browser.poll();
  browser.requests[4].respond(200, report(7, 12000));
  await settle();
  assert.match(browser.element("usage-subs").text(), /↓ 12 КБ · ↑ 3 КБ/);
  assert.doesNotMatch(browser.element("usage-text").textContent, /неполный отчёт/);
  assert.ok(browser.requests.every(request => request.url === "/api/traffic?days=7"));
});

test("timeout releases the outstanding request so the chosen period can load", async () => {
  const browser = page();
  browser.poll();
  browser.select("7");
  browser.advance(10000);
  await settle();
  assert.deepEqual(browser.requests.map(request => request.url), [
    "/api/traffic?days=1", "/api/traffic?days=7",
  ]);
  browser.requests[1].respond(200, report(7));
  await settle();
  assert.match(browser.element("usage-text").textContent, /^За 7 дней/);
});

for (const [action, message] of [
  ["scan", "Проверка запасных ждёт возврата VPN."],
  ["refresh", "Обновление подписок ждёт подключения к интернету."],
  ["speed", "Замер скорости ждёт подключения к интернету."],
]) {
  test(`the ${action} wait note follows current state and accepts older responses`, async () => {
    const browser = page();
    const note = browser.element(`${action}-wait`);
    const field = `${action}_wait`;
    for (const [response, expected] of [
      [{busy: {[action]: true}}, ""],
      [{busy: {[action]: true}, [field]: message}, message],
      [{busy: {[action]: true}, [field]: 1}, ""],
      [{busy: {[action]: false}, [field]: message}, ""],
    ]) {
      browser.emit("focus");
      browser.requests.at(-1).respond(200, response);
      await settle();
      assert.equal(note.textContent, expected);
      assert.equal(note.hidden, !expected);
    }
  });
}

test("the speed wait note covers a single queued server and clears after recovery", async () => {
  const browser = page();
  const note = browser.element("speed-wait");
  const message = "Замер скорости ждёт подключения к интернету.";
  for (const [response, expected] of [
    [{busy: {speed: false, speed_one: ["aaa"]}, speed_wait: message}, message],
    [{busy: {speed: false, speed_one: ["aaa"]}}, ""],
    [{busy: {speed: false, speed_one: []}, speed_wait: message}, ""],
  ]) {
    browser.emit("focus");
    browser.requests.at(-1).respond(200, response);
    await settle();
    assert.equal(note.textContent, expected);
    assert.equal(note.hidden, !expected);
  }
});

const poolState = (mode, region, computed_at) => ({mode, summary: {region, computed_at}});
const poolRows = (mode, region) => ({mode, region, servers: [{name: region}]});

const replyRow = (id, fields = {}) => ({
  id, name: id, source: "vpnbook", protocol: "vless", checked_at: 19999,
  verdict: "OK", delay_ms: 41, why: "", ...fields,
});
const replySnapshot = (servers = [], now = 20000, updated = now) => ({
  now, updated, free_pool: {mode: "observe", summary: {
    region: "EU", computed_at: 12, traffic: {servers, tag: "first", all: true},
  }},
});
const replyList = browser => browser.element("pool-groups").children[0].children;

test("FreePool replies sort across sources and do not grant admission or invent speeds", () => {
  const browser = page();
  const rows = [
    replyRow("current-id", {delay_ms: 4}),
    replyRow("other", {source: "vpngate", verdict: "SLOW", delay_ms: 13, why: "нет допуска"}),
    replyRow("fallback"),
  ];
  browser.drawPoolSnapshot(replySnapshot([
    {id: "current", tag: "first", alive: true, delay_ms: 81, mbps: 15},
    {id: "fall", tag: "second", alive: true, delay_ms: 0, mbps: 0},
  ]), rows);
  const [fast, fallback, current] = replyList(browser);
  assert.match(fast.text(), /other.*13 мс.*VPN Gate.*нет допуска/);
  assert.doesNotMatch(fast.text(), /Выбрать|бит\/с/);
  assert.match(fallback.text(), /fallback.*41 мс.*Выбрать/);
  assert.doesNotMatch(fallback.text(), /бит\/с/);
  assert.match(current.text(), /current-id.*15 Мбит\/с.*81 мс/);
  assert.equal(browser.element("pool-replies").attrs["aria-pressed"], "true");
  assert.equal(browser.requests.length, 0);
});

test("FreePool replies reject failed, unmeasured, malformed, old and future checks", () => {
  const browser = page();
  const invalid = [
    ...[0, -1, null, true, "7", Infinity, NaN].map(delay_ms => ({delay_ms})),
    ...[0, 9199, 20001, "19999", NaN].map(checked_at => ({checked_at})),
    ...["TIMEOUT", "REACHABLE", "UNTESTED", ""].map(verdict => ({verdict})),
  ];
  const rows = invalid.map((fields, i) => replyRow("bad-" + i, fields));
  rows.push(replyRow("offline"));
  const state = replySnapshot([{id: "offline", alive: false, delay_ms: 8}]);
  state.free_pool.pin = "offline";
  browser.drawPoolSnapshot(state, rows);
  assert.equal(browser.element("pool-replies").textContent, "Отвечают (0)");
  assert.match(browser.element("pool-groups").text(), /Свежих замеров.*Автовыбор/);
  assert.doesNotMatch(browser.element("pool-groups").text(), /bad-|Выбрать| мс/);
});

test("FreePool replies expire between polls without a new summary or clock minute", () => {
  const browser = page();
  const live = [{id: "live", alive: true, delay_ms: 21, tag: "first"}];
  const rows = [
    replyRow("edge", {checked_at: 9200}), replyRow("live", {checked_at: null, delay_ms: null}),
    replyRow("recent"),
  ];
  browser.drawPoolSnapshot(replySnapshot(live, 20000, 19910), rows);
  assert.equal(replyList(browser).length, 3);
  browser.drawPoolSnapshot(replySnapshot(live, 20001, 19910), rows);
  assert.equal(replyList(browser).length, 1);
  assert.match(replyList(browser)[0].text(), /recent/);
  browser.drawPoolSnapshot(replySnapshot(live, 20002, 20002), rows);
  assert.equal(replyList(browser).length, 2);
  assert.equal(browser.requests.length, 0);
});

test("FreePool replies leave unmeasured catalog entries out of the default DOM", () => {
  const browser = page();
  const rows = Array.from({length: 3200}, (_, i) =>
    replyRow("row-" + i, {checked_at: null, verdict: "", delay_ms: null}));
  rows[3199] = replyRow("measured");
  browser.drawPoolSnapshot(replySnapshot(), rows);
  assert.equal(replyList(browser).length, 1);
  assert.match(replyList(browser)[0].text(), /measured/);
  assert.equal(browser.element("pool-all").textContent, "Все (3200)");
  assert.equal(browser.element("pool-replies").textContent, "Отвечают (1)");
  assert.equal(browser.requests.length, 0);
});

test("FreePool tips reopen on keyboard entry after Escape dismissed a hovered neighbour", () => {
  const first = new Element(), second = new Element();
  const browser = page(undefined, undefined, [first, second]);
  const replies = browser.element("pool-replies"), all = browser.element("pool-all");
  first.append(replies);
  second.append(all);
  let focused = first;
  for (const wrapper of [first, second]) {
    wrapper.matches = selector => (selector.includes(":focus-within") && wrapper === focused)
      || (selector.includes(":hover") && wrapper === second);
  }
  browser.keyDown({key: "Escape", defaultPrevented: true});
  assert.equal(second.dataset.dismissed, undefined);
  browser.keyDown({key: "Escape"});
  assert.equal(first.dataset.dismissed, "");
  assert.equal(second.dataset.dismissed, "");

  focused = second;
  first.events.focusout();
  second.events.focusin({relatedTarget: replies});
  assert.equal(second.dataset.dismissed, undefined);
  assert.equal(first.dataset.dismissed, undefined);
  browser.keyDown({key: "Escape"});
  assert.equal(first.dataset.dismissed, undefined);
  second.events.focusin({relatedTarget: all});
  assert.equal(second.dataset.dismissed, "");
  focused = null;
  second.events.focusout();
  assert.equal(second.dataset.dismissed, "");
  second.events.focusin({relatedTarget: null});
  assert.equal(second.dataset.dismissed, undefined);
  assert.equal(browser.requests.length, 0);
});

test("server tabs move focus separately from activation and restore the active tab stop", () => {
  const storage = new Map();
  const browser = page(storage);
  const subs = browser.element("tab-subs");
  const pool = browser.element("tab-pool");
  const tabs = subs.parentElement;
  const subsPanel = browser.element("servers-card");
  const poolPanel = browser.element("pool-card");
  tabs.contains = target => target === subs || target === pool;
  let focused = subs;
  for (const control of [subs, pool]) control.focus = () => { focused = control; };
  const press = (key, options = {}) => {
    let prevented = false;
    tabs.events.keydown({
      key, target: focused, preventDefault() { prevented = true; }, ...options,
    });
    return prevented;
  };
  browser.currentState().free_pool = poolState("observe", "EU", 42);
  browser.initServerTabs();

  assert.equal(press("End"), true);
  assert.equal(focused, pool);
  assert.deepEqual([subs.tabIndex, pool.tabIndex], [-1, 0]);
  assert.deepEqual([subs.attrs["aria-selected"], pool.attrs["aria-selected"]], ["true", "false"]);
  assert.deepEqual([subsPanel.hidden, poolPanel.hidden], [false, true]);
  assert.equal(storage.get("xgw-tab"), "subs");
  assert.equal(browser.requests.length, 0);

  assert.equal(press("ArrowRight"), true);
  assert.equal(focused, subs);
  assert.equal(press("ArrowLeft"), true);
  assert.equal(focused, pool);
  assert.equal(press("Home"), true);
  assert.equal(focused, subs);
  assert.equal(press("ArrowDown"), false);
  assert.equal(press("End", {ctrlKey: true}), false);
  assert.equal(focused, subs);

  press("End");
  tabs.events.focusout({relatedTarget: subsPanel});
  assert.deepEqual([subs.tabIndex, pool.tabIndex], [0, -1]);
  assert.equal(browser.requests.length, 0);

  pool.events.click();
  assert.equal(storage.get("xgw-tab"), "pool");
  assert.deepEqual([subs.attrs["aria-selected"], pool.attrs["aria-selected"]], ["false", "true"]);
  assert.deepEqual([subsPanel.hidden, poolPanel.hidden], [true, false]);
  assert.deepEqual([subs.tabIndex, pool.tabIndex], [-1, 0]);
  assert.deepEqual(browser.requests.map(request => request.url), ["/api/pool"]);
});

test("the budget note shows recorded traffic when the forecast is incomplete", () => {
  const ui = page();
  const note = ui.element("budget-note");
  ui.showNotes({budget: {all_mb: 10, members: 2, scan_actual_24h: {bytes: 1200, attempts: 1}}});
  assert.equal(note.hidden, false);
  assert.match(note.text(), /Журнал проверок за 24 ч/);
  assert.doesNotMatch(note.text(), /Проверки серверов расходуют|NaN|undefined/);

  ui.showNotes({budget: {all_mb: 10, month_gb: 0.3, probe_bytes: 1200, members: 2}});
  assert.equal(note.hidden, false);
  assert.match(note.text(), /10 МБ в сутки/);
  assert.doesNotMatch(note.text(), /Журнал проверок|NaN|undefined/);
});

test("network notes ignore damaged rows and keep known resolver and host outcomes", () => {
  const ui = page();
  const note = ui.element("network-note");
  ui.showNotes({
    probe_hosts: {hosts: [null, {host: "old.example"}, {host: "probe.example", errors: 2}]},
    resolvers: {results: [{entry: "unknown"}, null, {entry: "tls://192.0.2.1", ok: false}]},
  });
  assert.equal(note.hidden, false);
  assert.match(note.textContent, /old\.example; probe\.example — ошибок 2/);
  assert.match(note.textContent, /bootstrap-DNS: не отвечают 1 из 1 \(tls:\/\/192\.0\.2\.1\)/);
  assert.doesNotMatch(note.textContent, /активный|unknown/);

  ui.showNotes({probe_hosts: {hosts: {}}, resolvers: {results: "unavailable"}});
  assert.equal(note.hidden, true);
  assert.equal(note.textContent, "");
});

test("DNS conflict requires a negative answer and a positive TLS result in one snapshot", () => {
  const ui = page();
  const note = ui.element("network-note");
  const negative = {entry: "udp://192.0.2.1", ok: true, answer: "negative"};
  const positive = {entry: "https://192.0.2.2", ok: true, answer: "address"};
  ui.showNotes({resolvers: {results: [negative, positive]}});
  assert.equal(note.hidden, false);
  assert.match(note.textContent, /Ответы DNS расходятся/);
  assert.doesNotMatch(note.textContent, /не отвечают/);
  for (const other of [positive, {...negative, answer: "address"}, {...negative, answer: null}]) {
    ui.showNotes({resolvers: {results: [other, positive]}});
    assert.equal(note.hidden, true);
  }
});

test("a diagnostic read error is visible until the next successful snapshot", () => {
  const ui = page();
  const now = 1800000000;
  const note = ui.element("netcheck-when");
  ui.showNetcheck({now, netcheck: {running: false, read_failed: true}});
  assert.equal(note.textContent, "Не удалось прочитать сохранённую проверку сети.");

  ui.showNetcheck({now, netcheck: {running: true, read_failed: true}});
  assert.match(note.textContent, /^Проверяю сеть/);

  ui.showNetcheck({now, netcheck: {at: now - 60, checks: [
    {name: "DNS", level: "OK", text: "сохранённый результат"},
  ]}});
  assert.match(note.textContent, /^Проверено/);
  assert.match(ui.element("netcheck").text(), /Сохранённый результат/);
});

test("the network check shows a save failure with the last saved rows", () => {
  const ui = page();
  const now = 1800000000;
  const saved = {at: now - 60, took: 1, checks: [{name: "DNS", level: "OK", text: "прежний итог"}]};
  const note = ui.element("netcheck-when");
  ui.showNetcheck({now, netcheck: {...saved, save_failed: true}});
  assert.match(note.textContent, /Результат проверки сети не сохранён\. Повторите проверку\./);
  assert.match(note.textContent, /Проверено/);
  assert.match(ui.element("netcheck").text(), /Прежний итог/);

  ui.showNetcheck({now, netcheck: {...saved, running: true}});
  assert.match(note.textContent, /^Проверяю сеть/);
  ui.showNetcheck({now, netcheck: {...saved, save_failed: true, at: null, checks: []}});
  assert.doesNotMatch(note.textContent, /Проверено|Ещё не проверялась/);
  ui.showNetcheck({now, netcheck: saved});
  assert.doesNotMatch(note.textContent, /не сохранён/);
});

test("the core card shows the queue before the running stage and releases controls after completion", () => {
  const ui = page();
  const now = 1800000000;
  const rows = [{core: "xray", title: "Xray", installed: "26.3.27", latest: {version: "26.10.30"}}];
  const note = ui.element("cores-job");
  const check = ui.element("cores-check");
  for (const [status, message] of [
    [{active: true, queued: true, job: {state: "ok", text: "Прежний итог", finished: now - 60}},
      "Задание ждёт запуска службы"],
    [{active: true, queued: false, job: {state: "running", stage: "проверяю"}}, "Проверяю…"],
    [{active: true}, "Ядро сейчас обновляется — подождите…"],
    [{active: false, job: {state: "ok", text: "готово", finished: now}}, "Готово"],
  ]) {
    ui.showCores({now, cores: {rows, ...status}});
    const update = ui.element("cores").children[0].children[1].children[0];
    assert.equal(note.textContent, message);
    assert.equal(check.disabled, status.active);
    assert.equal(Object.hasOwn(update.attrs, "disabled"), status.active);
  }
});

test("the core rollback confirmation submits the version shown when it opened", async () => {
  const ui = page();
  const now = 1800000000;
  const row = {core: "xray", title: "Xray", installed: "26.3.27", previous: "26.3.20"};
  ui.showCores({now, cores: {rows: [row]}});
  ui.element("cores").children[0].children[1].children[0].events.click();
  assert.match(ui.element("confirm-title").textContent, /26\.3\.20/);
  ui.showCores({now, cores: {rows: [{...row, previous: "26.3.24"}]}});
  const dialog = ui.element("confirm-dialog");
  dialog.returnValue = "yes";
  dialog.events.close();

  assert.equal(ui.requests.length, 1);
  const request = ui.requests[0];
  assert.equal(request.url, "/api/cores/rollback");
  assert.deepEqual(JSON.parse(request.options.body), {core: "xray", version: "26.3.20"});
  request.respond(200, {ok: false, text: "прежняя версия ядра изменилась"});
  await settle();
  assert.match(ui.element("toasts").text(), /Прежняя версия ядра изменилась/);
  assert.deepEqual(ui.requests.map(request => request.url), ["/api/cores/rollback", "/api/state"]);
  ui.requests[1].respond(200, {});
  await settle();
});

test("the core release check refreshes the controls when only the busy flag changes", () => {
  const ui = page();
  const now = 1800000000;
  const cores = {checked: now - 60, error: "Нет ответа", rows: [
    {core: "xray", title: "Xray", installed: "26.3.27", previous: "26.3.20",
      latest: {version: "26.10.30"}},
  ]};
  const check = ui.element("cores-check");
  const note = ui.element("cores-checked");
  const actions = () => ui.element("cores").children[0].children[1].children;
  ui.showCores({now, cores});
  assert.equal(check.disabled, false);
  assert.match(note.textContent, /Нет ответа/);
  actions()[0].events.click();
  assert.match(ui.element("confirm-title").textContent, /26\.10\.30/);

  ui.showCores({now, cores, busy: {cores: true}});
  assert.equal(note.textContent, "Проверяю выпуски на GitHub…");
  assert.equal(check.disabled, true);
  assert.equal(check.dataset.busy, "1");
  assert.ok(actions().every(button => Object.hasOwn(button.attrs, "disabled")));
  const dialog = ui.element("confirm-dialog");
  dialog.returnValue = "yes";
  dialog.events.close();
  assert.deepEqual(ui.requests, []);
  assert.match(ui.element("toasts").text(), /Дождитесь окончания операции/);

  ui.showCores({now, cores, busy: {cores: false}});
  assert.equal(check.disabled, false);
  assert.equal(check.dataset.busy, undefined);
  assert.ok(actions().every(button => !Object.hasOwn(button.attrs, "disabled")));
  assert.match(note.textContent, /Нет ответа/);
});

test("saved diagnostics stay readable with missing timing and damaged rows", () => {
  const ui = page();
  const now = 1800000000;
  const check = {name: "DNS", level: "OK", text: "прежний итог"};
  const note = ui.element("netcheck-when");
  ui.showNetcheck({now, netcheck: {checks: [null, {level: "__proto__", name: "extra", text: "bad"}, check]}});
  assert.equal(note.textContent, "Время сохранённой проверки неизвестно.");
  assert.match(ui.element("netcheck").text(), /Прежний итог/);
  assert.equal(ui.element("netcheck").children.length, 1);
  ui.showNetcheck({now, netcheck: {at: now, took: "unknown", checks: {length: 1}}});
  assert.match(note.textContent, /^Проверено/);
  assert.doesNotMatch(note.textContent, / за /);
  assert.equal(ui.element("netcheck").children.length, 0);
});

test("the active probe stays identifiable after masking and legacy ambiguity is hidden", () => {
  const ui = page();
  const note = ui.element("network-note");
  const current = "https://probe.example/…";
  const first = {host: "probe.example", url: current, errors: 2};
  const second = {host: "probe.example", url: current};

  ui.showNotes({probe_hosts: {current, hosts: [{...first, active: false}, {...second, active: true}]}});
  assert.equal(note.textContent, "Проверочные хосты: probe.example — ошибок 2; probe.example (активный).");

  ui.showNotes({probe_hosts: {current, hosts: [first, second]}});
  assert.equal(note.textContent, "Проверочные хосты: probe.example — ошибок 2; probe.example.");

  const other = {host: "other.example", url: "https://other.example/…"};
  ui.showNotes({probe_hosts: {current, hosts: [first, other]}});
  assert.equal(note.textContent, "Проверочные хосты: probe.example (активный) — ошибок 2; other.example.");
});

test("the server list follows region and mode even when the summary timestamp repeats", async () => {
  const browser = page();
  browser.showPool(poolState("observe", "EU", 42));
  browser.showPool(poolState("on", "US", 42));
  assert.equal(browser.requests.length, 1);
  browser.requests[0].respond(200, poolRows("observe", "EU"));
  await settle();
  assert.equal(browser.poolReport(), null);
  assert.equal(browser.requests.length, 2);

  browser.requests[1].respond(200, poolRows("on", "US"));
  await settle();
  assert.equal(browser.poolReport().servers[0].name, "US");
  browser.showPool(poolState("on", "EU", 42));
  assert.equal(browser.poolReport(), null);
  assert.equal(browser.requests.length, 3);

  browser.requests[2].respond(200, poolRows("on", "US"));
  await settle();
  assert.equal(browser.poolReport(), null);
  browser.showPool(poolState("on", "EU", 42));
  assert.equal(browser.requests.length, 4);
  browser.showPool({mode: "off"});
  browser.requests[3].respond(200, poolRows("on", "EU"));
  await settle();
  assert.equal(browser.poolReport(), null);
  assert.ok(browser.requests.every(request => request.url === "/api/pool"));
});

test("a list without a summary timestamp retries after a timeout", async () => {
  const browser = page();
  const notice = browser.element("pool-empty");
  const oldSummary = poolState("observe", "EU");
  browser.showPool(oldSummary);
  assert.equal(notice.textContent, "Загружаю список серверов…");
  browser.advance(10000);
  await settle();
  assert.equal(notice.textContent, "Не удалось загрузить список. Панель повторит запрос.");
  browser.showPool(oldSummary);
  assert.equal(browser.requests.length, 2);
  browser.requests[1].respond(200, poolRows("observe", "EU"));
  await settle();
  browser.showPool(oldSummary);
  assert.equal(browser.poolReport().region, "EU");
  assert.equal(browser.requests.length, 2);
  assert.equal(notice.hidden, true);
});

test("a pool read failure keeps the last list and retries the same summary", async () => {
  const browser = page();
  const notice = browser.element("pool-empty");
  browser.showPool(poolState("observe", "EU", 41));
  browser.requests[0].respond(200, {
    ...poolRows("observe", "EU"), servers: [{name: "previous"}],
  });
  await settle();
  const summary = poolState("observe", "EU", 42);
  browser.showPool(summary);
  browser.requests[1].respond(503);
  await settle();
  assert.equal(browser.poolReport().servers[0].name, "previous");
  assert.equal(notice.textContent, "Не удалось обновить список. Показаны предыдущие данные.");
  browser.showPool(summary);
  assert.equal(browser.requests.length, 3);
  browser.requests[2].respond(200, poolRows("observe", "EU"));
  await settle();
  assert.equal(browser.poolReport().servers[0].name, "EU");
  assert.equal(notice.hidden, true);
});

test("the pool status clears an obsolete error and distinguishes an empty catalog", async () => {
  const browser = page();
  const notice = browser.element("pool-empty");
  browser.showPool(poolState("observe", "EU", 41));
  browser.requests[0].respond(503);
  await settle();
  assert.equal(notice.textContent, "Не удалось загрузить список. Панель повторит запрос.");

  browser.showPool(poolState("observe", "US", 42));
  assert.equal(notice.textContent, "Загружаю список серверов…");
  browser.requests[1].respond(200, {...poolRows("observe", "US"), servers: []});
  await settle();
  assert.equal(notice.hidden, false);
  assert.match(notice.textContent, /^Источники ещё не дали серверов/);

  browser.showPool({mode: "off"});
  assert.equal(notice.hidden, true);
});

test("the yielding tab stays quiet while old requests finish", async () => {
  const browser = page();
  browser.emit("focus");
  browser.element("refresh").events.click();
  assert.deepEqual(browser.requests.map(request => request.url), ["/api/state", "/api/refresh"]);
  assert.equal(browser.requests[0].options.headers["X-XGW-Focus"], "1");
  assert.equal(browser.requests[1].options.method, "POST");
  browser.yieldToNewTab();
  assert.equal(browser.closed(), 1);
  browser.hide();
  browser.emit("focus");
  browser.element("refresh").events.click();
  assert.equal(browser.requests.length, 2);
  browser.requests[0].respond(401);
  browser.requests[1].respond(401);
  await settle();
  assert.equal(browser.reloads(), 0);
  assert.equal(browser.requests.length, 2);
});

test("the active tab keeps sending hide and close signals and prompts for expired login", async () => {
  const browser = page();
  browser.emit("focus");
  browser.requests[0].respond(401);
  await settle();
  assert.equal(browser.reloads(), 1);
  browser.hide();
  browser.emit("pagehide");
  const signals = browser.requests.slice(1);
  assert.deepEqual(
    signals.map(request => request.options.headers["X-XGW-Focus"]), ["hidden", "closed"],
  );
  assert.ok(signals.every(request => request.url === "/api/state" && request.options.keepalive));
});

test("a focus read replaces the pending body and keeps a single poll timer", async () => {
  const browser = page();
  let finishOldBody;
  const oldBody = new Promise(resolve => { finishOldBody = resolve; });
  browser.emit("focus");
  browser.requests[0].respond(200, oldBody);
  await settle();

  browser.emit("focus");
  assert.equal(browser.requests[0].options.signal.aborted, true);
  browser.requests[1].respond(200, {version: "fresh"});
  await settle();
  finishOldBody({version: "stale"});
  await settle();
  assert.equal(browser.currentState().version, "fresh");
  assert.equal(browser.element("banner").hidden, true);

  browser.advance(2999);
  assert.equal(browser.requests.length, 2);
  browser.advance(1);
  assert.equal(browser.requests.length, 3);
});

test("a stalled state read times out, preserves the last state and retries", async () => {
  const browser = page();
  browser.emit("focus");
  browser.requests[0].respond(200, {version: "saved"});
  await settle();

  browser.advance(3000);
  const stalled = browser.requests[1];
  browser.advance(9999);
  assert.equal(stalled.options.signal.aborted, false);
  browser.advance(1);
  await settle();
  assert.equal(stalled.options.signal.aborted, true);
  assert.match(browser.element("banner").textContent, /Нет связи с демоном XGW/);
  assert.equal(browser.element("banner").hidden, false);
  assert.equal(browser.currentState().version, "saved");

  browser.advance(3000);
  assert.equal(browser.requests.length, 3);
  browser.requests[2].respond(200, {version: "restored"});
  await settle();
  assert.equal(browser.currentState().version, "restored");
  assert.equal(browser.element("banner").hidden, true);
});

test("a completed action starts a new state read while the previous one is pending", async () => {
  const browser = page();
  browser.emit("focus");
  const action = browser.element("refresh").events.click();
  browser.requests[1].respond(200, {ok: true, text: "Обновлено"});
  await settle();

  assert.deepEqual(browser.requests.map(request => request.url), [
    "/api/state", "/api/refresh", "/api/state",
  ]);
  assert.equal(browser.requests[0].options.signal.aborted, true);
  browser.requests[2].respond(200, {version: "after action"});
  assert.equal(await action, true);
  assert.equal(browser.currentState().version, "after action");
});

for (const name of ["refresh", "scan"]) {
  test(`a stalled ${name} checks state without resending the command`, async () => {
    const browser = page();
    const click = browser.element(name).events.click;
    const action = click();
    assert.equal(await click(), false);

    browser.advance(14999);
    assert.equal(browser.requests.length, 1);
    assert.equal(browser.requests[0].options.signal.aborted, false);
    browser.advance(1);
    await settle();
    assert.equal(browser.requests[0].options.signal.aborted, true);
    assert.match(browser.element("toasts").text(), /Результат команды неизвестен/);
    assert.deepEqual(browser.requests.map(request => request.url), [`/api/${name}`, "/api/state"]);
    browser.requests[1].respond(200, {busy: {[name]: true}});
    assert.equal(await action, false);
    assert.equal(browser.currentState().busy[name], true);

    browser.advance(3000);
    assert.equal(browser.requests[2].url, "/api/state");
    browser.requests[2].respond(200, {busy: {[name]: false}});
    await settle();
    const later = click();
    browser.requests[3].respond(200, {ok: true, text: "Запрос принят"});
    await settle();
    browser.requests[4].respond(200, {busy: {[name]: false}});
    assert.equal(await later, true);
    assert.deepEqual(browser.requests.map(request => request.url), [
      `/api/${name}`, "/api/state", "/api/state", `/api/${name}`, "/api/state",
    ]);
  });
}
