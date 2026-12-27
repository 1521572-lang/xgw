// Панель XGW. Всё, что приходит от шлюза (имена серверов из подписок, имена
// устройств, тексты событий), вставляется только как текст — через textContent.
(() => {
  "use strict";

  const POLL_MS = 3000;
  const STALE_S = 90;
  const MANUAL = "manual";
  const $ = (id) => document.getElementById(id);

  const STATES = {
    HEALTHY: ["ok", "Серверы в порядке"],
    DEGRADED: ["warn", "Часть серверов недоступна"],
    ALL_DEAD: ["bad", "Все серверы недоступны"],
    WAN_DOWN: ["bad", "Нет связи с провайдером"],
    XRAY_DOWN: ["bad", "Xray не отвечает"],
    LEAK: ["bad", "Выход в домашнюю страну"],
    // Серверы тут ни при чём: не отвечает сам файл, которым шлюз их проверяет.
    PROBE_TARGET_UNREACHABLE: ["warn", "Адрес проверки недоступен"],
    // Серверы в работе не отвечают, трафик несёт резервный (лимитированный) сервер.
    RESERVE: ["warn", "Работает резервный сервер"],
  };
  const VERDICTS = {
    OK: ["ok", "в порядке"],
    SLOW: ["warn", "медленный"],
    FROZEN: ["bad", "замораживается"],
    BODY_RESET: ["bad", "обрывается"],
    STALL_BEFORE_BODY: ["bad", "не отвечает"],
    CONNECT_FAIL: ["bad", "недоступен"],
    TIMEOUT: ["bad", "тайм-аут"],
  };
  const SKIPS = {
    label: "группа «Мобильный интернет» отключена для VPN",
    filter: "не используется: отсеян фильтром имён из config.toml",
    junk: "не используется: служебная запись подписки",
    ipv6: "не используется: адрес IPv6",
    dns: "не используется: имя сервера не находится в DNS — шлюз проверит его снова через несколько часов или по кнопке «Обновить»",
    core: "не используется: сервер умеет только sing-box (hysteria2, TUIC, AnyTLS…), а он выключен, не установлен или ещё не заведён — установить: sudo xgw update-singbox",
  };
  const KINDS = {
    capture: "перехват", lifecycle: "перехват", lan: "сеть устройств", apply: "конфиг", config: "конфиг", generate: "сборка",
    rotation: "замена", rollback: "откат", pin: "выбор сервера", panel: "панель",
    subscription: "подписка", xray: "Xray", budget: "трафик проверок", leak: "утечка",
    probe: "адрес проверки", priority: "серверы в работе", reserve: "резервный сервер",
    main: "основной сервер", fragment: "дробление ClientHello", profile: "профиль обхода",
    singbox: "sing-box", core: "ядро сервера", dns: "bootstrap-DNS", tailscale: "Tailscale",
    guard: "контроль скорости", cores: "обновление ядер", netcheck: "проверка сети",
    freepool: "бесплатные серверы", youtube: "YouTube",
    HEALTHY: "в порядке", DEGRADED: "часть недоступна", ALL_DEAD: "все недоступны",
    WAN_DOWN: "нет провайдера", XRAY_DOWN: "Xray", LEAK: "домашний выход",
    PROBE_TARGET_UNREACHABLE: "адрес проверки", RESERVE: "резервный сервер",
  };
  const ICONS = {
    remove: ["M6 6l12 12", "M18 6L6 18"],
    edit: ["M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7", "M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"],
    record: ["M12 6a6 6 0 1 0 0 12a6 6 0 1 0 0-12z"],
    stop: ["M7 7h10v10H7z"],
    download: ["M12 3v12", "M7 10l5 5 5-5", "M5 21h14"],
    remeasure: ["M21 12a9 9 0 1 1-2.64-6.36", "M21 3v6h-6"],
  };
  const RECORD_SECONDS = 300; // запись трафика устройства — 5 минут, остановить можно раньше

  let state = null;
  let subsRepliesOnly = true;
  let acting = false;
  let timer = 0;
  let stateRequest = null;
  let gone = false; // панель открыли в другой вкладке — эта больше ничего не делает
  const drawn = {};
  const groups = new Map(); // источник → его раскрывающийся блок; живёт между перерисовками
  const poolGroups = new Map(); // то же у бесплатных серверов

  // Вкладка «Подписки» или «Бесплатные серверы»: выбор помнит этот браузер (если даст).
  const TAB_KEY = "xgw-tab";
  const SERVER_TABS = ["subs", "pool"];
  let tab = "subs";
  try {
    if (localStorage.getItem(TAB_KEY) === "pool") tab = "pool";
  } catch (error) { /* хранилище браузера недоступно — открывается «Подписки» */ }
  // Строки бесплатных серверов (/api/pool): их сотни, поэтому не в /api/state, а отдельно —
  // пока открыта вкладка и когда демон пересчитал сводку пула (summary.computed_at).
  let poolList = null;
  let poolAt = null;
  let poolLoading = false;
  let poolErrorKey = null;
  let poolRepliesOnly = true;
  // Расход трафика (/api/traffic, usage.py) — тоже отдельно: раз в минуту и при смене периода.
  const USAGE_KEY = "xgw-usage-days";
  const USAGE_REFRESH_MS = 60000;
  const USAGE_RETRY_MS = 10000;
  const READ_TIMEOUT_MS = 10000;
  const QUEUE_RESPONSE_TIMEOUT_MS = 15000;
  let usageDays = "1";
  try {
    const saved = localStorage.getItem(USAGE_KEY);
    if (["1", "7", "30"].includes(saved)) usageDays = saved;
  } catch (error) { /* хранилище браузера недоступно — «Сегодня» */ }
  let usage = null;
  let usageAt = null;
  let usageError = "";
  let usageLoading = false;
  let usageSelectionVersion = 0;

  // --- мелочи ---------------------------------------------------------------

  // Эмодзи в именах серверов (флажки 🇯🇵 — пары «региональных символов», 🌐 🛜 📶 🚀 и другие) без
  // шрифта с эмодзи браузер рисует битыми (отчёты вкладки пула и m2b2fix, 30.10); страна у
  // сервера видна меткой, множитель («x10») — текстом. Убираются только при показе — вместе с
  // хвостами эмодзи (вариант, тон кожи, склейка, кейкап, теги подрегиона) и пробелами вокруг:
  // между словами остаётся один пробел, у края и у кавычек — ничего. Данные и действия — с
  // именами как есть. В своих текстах панели и шлюза эмодзи нет.
  const EMOJI = "[\\p{Extended_Pictographic}\\u{1F1E6}-\\u{1F1FF}\\u{1F3FB}-\\u{1F3FF}\\u{FE0E}\\u{FE0F}\\u{200D}\\u{20E3}\\u{E0020}-\\u{E007F}]+";
  const EMOJI_AROUND = new RegExp(`\\s*${EMOJI}\\s*`, "gu");
  // Разделитель вокруг убранного эмодзи остаётся один: «Хельсинки | 🇫🇮 | [BL]» → «Хельсинки |
  // [BL]», а не «| |» (отчёт m2b2fix2); с краёв имени — без разделителя.
  const SEP_REPEAT = /([|•·\/–—-])(?:\s+\1)+/g;
  const SEP_EDGES = /^[\s|•·\/–—-]+|[\s|•·\/–—-]+$/g;
  function plain(text) {
    const value = String(text);
    const bare = value.replace(EMOJI_AROUND, (found, at, all) => {
      const before = all[at - 1] || "";
      const after = all[at + found.length] || "";
      return before && after && !"«(„\"[".includes(before) && !"»)\"],.:;".includes(after) ? " " : "";
    });
    if (bare === value) return value;
    const tidy = bare.replace(SEP_REPEAT, "$1").replace(SEP_EDGES, "");
    return tidy.trim() ? tidy : value; // имя из одних эмодзи — как есть, иначе строка пуста
  }

  function el(tag, props, ...children) {
    const node = document.createElement(tag);
    for (const [key, value] of Object.entries(props || {})) {
      if (value === null || value === undefined || value === false) continue;
      if (key === "class") node.className = value;
      else if (key === "text") node.textContent = plain(value);
      else if (key.startsWith("on")) node.addEventListener(key.slice(2), value);
      else if (key === "title" || key === "aria-label" || key === "label") node.setAttribute(key, plain(value));
      else node.setAttribute(key, value === true ? "" : String(value));
    }
    for (const child of children) {
      if (child === null || child === undefined || child === false) continue;
      node.append(child instanceof Node ? child : document.createTextNode(plain(child)));
    }
    return node;
  }

  function icon(name) {
    const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    svg.setAttribute("viewBox", "0 0 24 24");
    svg.setAttribute("aria-hidden", "true");
    for (const d of ICONS[name]) {
      const path = document.createElementNS("http://www.w3.org/2000/svg", "path");
      path.setAttribute("d", d);
      svg.append(path);
    }
    return svg;
  }

  function iconButton(name, label, onclick) {
    const button = el("button", { class: "icon-btn", type: "button", title: label, "aria-label": label, onclick });
    button.append(icon(name));
    return button;
  }

  // Один ли это сервер: роль в теге меняется (запасной стал участником: spare-nl-8763 →
  // proxy-nl-8763), а страна и начало отпечатка — нет (pin.py).
  function sameServer(a, b) {
    const rest = (tag) => String(tag || "").split("-").slice(1).join("-");
    return Boolean(a && b) && rest(a) !== "" && rest(a) === rest(b);
  }

  // Перерисовывает блок, только если его данные изменились: иначе раскрытые
  // списки и фокус сбрасывались бы каждые три секунды.
  function draw(key, data, render) {
    const text = JSON.stringify(data);
    if (drawn[key] === text) return;
    drawn[key] = text;
    render();
  }

  function fill(list, items, empty) {
    list.replaceChildren(...(items.length ? items : empty ? [el("li", { class: "empty", text: empty })] : []));
  }

  function focusedListItem(list) {
    const active = document.activeElement;
    return active && list.contains(active) ? active : null;
  }

  function restoreListFocus(list, previous, fallback, closedDialog) {
    if (!previous || !fallback) return;
    const active = document.activeElement;
    if (!active) return;
    if (active !== previous && active !== document.body && !closedDialog?.contains(active)) return;
    const action = previous.dataset.listAction;
    let target = list.contains(previous) ? previous : null;
    if (action) {
      const matches = [...list.querySelectorAll("[data-list-action]")]
        .filter((control) => control.dataset.listAction === action);
      target = matches.length === 1 ? matches[0] : null;
    }
    const visible = target && !target.disabled && target.getClientRects().length;
    (visible ? target : fallback).focus({ preventScroll: true });
  }

  function setBusy(node, busy) {
    if (busy) node.dataset.busy = "1";
    else delete node.dataset.busy;
  }

  const two = (n) => String(n).padStart(2, "0");
  const capital = (text) => (text ? text.charAt(0).toUpperCase() + text.slice(1) : "");
  const sourceName = (source) => (source === MANUAL ? "Отдельные ссылки" : source || "Без подписки");

  function clock(ts) {
    if (!ts) return "—";
    const d = new Date(ts * 1000);
    return `${two(d.getHours())}:${two(d.getMinutes())}`;
  }

  function day(ts) {
    const d = new Date(ts * 1000);
    return `${two(d.getDate())}.${two(d.getMonth() + 1)}`;
  }

  function stamp(ts, now) {
    if (!ts) return "—";
    return new Date(ts * 1000).toDateString() === new Date(now * 1000).toDateString()
      ? clock(ts) : `${day(ts)} ${clock(ts)}`;
  }

  function ago(ts, now) {
    const minutes = Math.max(0, Math.floor((now - ts) / 60));
    if (minutes < 1) return "только что";
    if (minutes < 60) return `${minutes} мин назад`;
    if (minutes < 48 * 60) return `${Math.floor(minutes / 60)} ч назад`;
    return `${Math.floor(minutes / 1440)} дн назад`;
  }

  function gigabytes(bytes) {
    const value = bytes / 1e9;
    return value >= 100 ? value.toFixed(0) : value.toFixed(1).replace(".", ",");
  }

  function toast(text, notes, bad) {
    const node = el("div", { class: bad ? "toast bad" : "toast", role: bad ? "alert" : "status" }, capital(text));
    for (const note of notes || []) node.append(el("span", { class: "muted", text: note }));
    $("toasts").append(node);
    setTimeout(() => node.remove(), bad ? 9000 : 5000);
  }

  // --- обмен со шлюзом ------------------------------------------------------

  async function load() {
    if (gone) return;
    clearTimeout(timer);
    // Возврат фокуса и действие могут запросить состояние до конца прежнего чтения.
    const request = new AbortController();
    stateRequest?.abort();
    stateRequest = request;
    const timeout = setTimeout(() => request.abort(), READ_TIMEOUT_MS);
    try {
      // Фокус — для ярлыка и значка в трее: вкладку в фокусе они выводят вперёд, а не
      // открывают новую (tray.open_panel).
      const response = await fetch("/api/state", {
        cache: "no-store", credentials: "same-origin", signal: request.signal,
        headers: { "X-XGW-Focus": document.hasFocus() ? "1" : "0" },
      });
      if (gone || stateRequest !== request) return;
      if (response.status === 401) {
        location.reload();
        return;
      }
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const current = await response.json();
      if (gone || stateRequest !== request) return;
      state = current;
      $("banner").hidden = true;
      render();
    } catch (error) {
      if (gone || stateRequest !== request) return;
      $("banner").textContent =
        "Нет связи с демоном XGW — пробую снова. Если так продолжается: sudo systemctl status xgw";
      $("banner").hidden = false;
    } finally {
      clearTimeout(timeout);
      if (stateRequest === request) {
        stateRequest = null;
        if (!gone && !document.hidden) timer = setTimeout(load, POLL_MS);
      }
    }
  }

  async function act(name, body, busyNode) {
    if (gone || acting) return false;
    acting = true;
    if (busyNode) busyNode.dataset.busy = "1";
    // Эти команды только ставят задачу в очередь демона. Прерванное ожидание ответа
    // не отменяет задачу, поэтому повторять POST автоматически нельзя.
    const request = name === "refresh" || name === "scan" ? new AbortController() : null;
    const timeout = request ? setTimeout(() => request.abort(), QUEUE_RESPONSE_TIMEOUT_MS) : 0;
    let ok = false;
    try {
      const response = await fetch(`/api/${name}`, {
        method: "POST",
        credentials: "same-origin", signal: request?.signal,
        headers: { "Content-Type": "application/json", "X-XGW-Panel": "1" },
        body: JSON.stringify(body || {}),
      });
      if (gone) return false;
      if (response.status === 401) {
        location.reload();
        return false;
      }
      if (!response.ok) throw new Error((await response.text()).trim() || `HTTP ${response.status}`);
      const result = await response.json();
      if (gone) return false;
      ok = Boolean(result.ok);
      toast(result.text, result.notes, !ok);
    } catch (error) {
      if (gone) return false;
      const text = request?.signal.aborted
        ? "Панель не ответила вовремя. Результат команды неизвестен. Перечитываю состояние."
        : `Не получилось: ${error.message}`;
      toast(text, [], true);
    } finally {
      clearTimeout(timeout);
      acting = false;
      if (busyNode) delete busyNode.dataset.busy;
    }
    await load();
    return ok;
  }

  const setServers = (fingerprints, mode) => act("servers", { fingerprints, mode });
  // Приоритет сервера: в работе — серверы самого высокого уровня, на котором есть живые.
  const LEVELS = [["high", "Высокий"], ["medium", "Средний"], ["low", "Низкий"]];
  const LEVEL_NAMES = { high: "высокий", medium: "средний", low: "низкий" };
  const setDevice = (mac, bypass) => act("device", { mac, bypass });

  // --- отрисовка ------------------------------------------------------------

  function render() {
    const s = state;
    const stale = !s.updated || s.now - s.updated > STALE_S;
    renderChip(s, stale);
    renderHero(s, stale);
    draw("servers", [s.servers, s.mobile_servers, s.mobile_lists, s.sources, s.pin, s.subscriptions.length, s.links.length, s.state, s.reserve, s.stranded, s.class_warning, s.whitelist, s.sticky, (s.busy || {}).speed_one, Math.floor(s.now / 60)], () => renderServers(s));
    draw("main", [s.main, s.sticky, s.pin, s.members.length, (s.budget || {}).speed_mb], () => renderMain(s));
    draw("guard", [s.guard, Math.floor(s.now / 60)], () => renderGuard(s));
    draw("removed", s.removed, () => renderRemoved(s));
    draw("subs", [s.subscriptions, s.hidden_subscriptions, s.links.length, Math.floor(s.now / 60)], () => renderSubs(s));
    draw("links", s.links, () => renderLinks(s));
    // Идущая запись трафика: строки перерисовываются, только когда она началась или кончилась,
    // а время и размер меняются в метке — иначе кнопка «Остановить» уплывала бы из-под мыши.
    const recording = (s.records || {}).active;
    // Выбор сервера устройства — из включённых: строки перерисовываются, когда их набор меняется.
    const routable = deviceServers(s)
      .map((row) => [row.fingerprint, row.name, row.multiplier || 0]);
    // Метка «бесплатные серверы» в строках устройств — по режиму пула и тому, закрыт ли он.
    const flow = poolFlow(s);
    const poolKey = [(s.free_pool || {}).mode, flow ? flow.closed : null, flow ? flow.server : ""];
    draw("devices", [s.devices, s.lan, (s.records || {}).files, recording ? recording.name : "", routable, (s.kernel_direct || {}).reason, poolKey], () => renderDevices(s));
    draw("direct", s.kernel_direct, () => renderDirect(s));
    const recTag = $("devices").querySelector(".tag.rec");
    if (recTag && recording) recTag.textContent = recordText(recording, s.now);
    renderEvents(s);
    draw("tailscale", s.tailscale, () => renderTailscale(s));
    draw("phones", [s.phones, Math.floor(s.now / 60)], () => renderPhones(s));
    renderCores(s);
    draw("netcheck", [s.netcheck, Math.floor(s.now / 60)], () => renderNetcheck(s));
    wantPool(s);
    drawPool(s);
    wantUsage();
    setBusy($("netcheck-run"), Boolean((s.netcheck || {}).running));
    draw("notes", [s.nodes, s.budget, s.probe_target, s.subscriptions.map((sub) => sub.name), s.probe_hosts, s.resolvers, s.tailscale_via_vpn, Math.floor(s.now / 60)], () => renderNotes(s));
    setBusy($("refresh"), s.busy.refresh);
    setBusy($("scan"), s.busy.scan);
    renderRequestWait(s, "scan");
    renderRequestWait(s, "refresh");
    setBusy($("speed"), s.busy.speed);
    renderRequestWait(s, "speed");
    // Прогресс замеров: «Замер скорости 12 из 74» — пока идёт заход.
    const progress = s.speed_progress || {};
    $("speed").textContent = s.busy.speed && progress.total
      ? `Замер скорости ${progress.done || 0} из ${progress.total}` : "Замерить скорость";
    $("scan").hidden = !s.spares.length;
    $("refresh").hidden = !s.subscriptions.length;
    $("first-source").hidden = Boolean(s.subscriptions.length || s.links.length || poolHouse(s));
    // Пока серверов нет, первое дело — добавить подписку: её блок идёт выше.
    document.body.dataset.empty = s.servers.length ? "0" : "1";
    const tailnet = Boolean(s.tailscale && s.tailscale.serve && s.tailscale.serve.on);
    $("foot").textContent = `XGW ${s.version}` + (s.xray.version ? ` · Xray ${s.xray.version}` : "")
      + (tailnet ? " · панель открывается на этой машине и с устройств tailnet"
        : " · панель открывается только на этой машине");
  }

  const decimal = (value, digits = 1) => Number(value).toFixed(digits).replace(".", ",");
  const size = (bytes) => (bytes >= 1e6 ? `${decimal(bytes / 1e6)} МБ` : `${decimal(bytes / 1e3)} КБ`);

  function renderRequestWait(s, request) {
    const reason = s[`${request}_wait`];
    const single = s.busy?.speed_one;
    const busy = s.busy?.[request] || (request === "speed" && Array.isArray(single) && single.length);
    const text = busy && typeof reason === "string" ? reason : "";
    const id = `${request}-wait`;
    draw(id, text, () => {
      const note = $(id);
      note.textContent = text;
      note.hidden = !text;
    });
  }

  // Сводка разбора подписок, предупреждение о недоступном адресе проверки и расход
  // трафика на проверки серверов — в сутки и в месяц.
  function renderNotes(s) {
    const nodes = s.nodes || {};
    const summary = $("nodes-note");
    summary.hidden = !(nodes.members || nodes.spares);
    if (!summary.hidden) {
      let text = `Узлов: ${nodes.members || 0} активных, ${nodes.spares || 0} запасных `
        + `(отброшено ${nodes.dropped || 0} недоступных/служебных, схлопнуто ${nodes.duplicates || 0} дублей)`;
      if (nodes.excluded) text += ` · отключено вами: ${nodes.excluded}`;
      summary.textContent = text;
    }

    // Проверочные хосты (ТЗ R3), bootstrap-DNS (R4a), Tailscale через VPN (R4b).
    const net = $("network-note");
    const netLines = [];
    const hosts = Array.isArray(s.probe_hosts?.hosts)
      ? s.probe_hosts.hosts.filter((host) => typeof host?.host === "string")
      : [];
    if (hosts.length > 1) {
      const current = s.probe_hosts.current;
      const matching = hosts.some((host) => typeof host.active === "boolean")
        ? hosts.filter((host) => host.active === true)
        : hosts.filter((host) => current && host.url === current);
      const active = matching.length === 1 ? matching[0] : null;
      netLines.push("Проверочные хосты: " + hosts.map((host) => host.host
        + (host === active ? " (активный)" : "")
        + (host.errors ? ` — ошибок ${host.errors}` : "")
        + (host.paused_until && host.paused_until > s.now ? `, пропускается до ${clock(host.paused_until)}` : "")).join("; ") + ".");
    }
    const resolvers = Array.isArray(s.resolvers?.results)
      ? s.resolvers.results.filter((item) => typeof item?.entry === "string" && typeof item.ok === "boolean")
      : [];
    const dead = resolvers.filter((item) => !item.ok);
    if (resolvers.some((item) => item.ok && item.answer === "negative")
        && resolvers.some((item) => item.ok && item.answer === "address" && /^(https|tls):\/\//.test(item.entry))) {
      netLines.push("Ответы DNS расходятся. По DoH/DoT получен адрес, другой резолвер вернул NXDOMAIN или пустой ответ.");
    }
    if (dead.length) {
      netLines.push(`bootstrap-DNS: не отвечают ${dead.length} из ${resolvers.length} (${dead.map((item) => item.entry).join(", ")}) — резолвер пробует их последними.`);
    }
    if (s.tailscale_via_vpn) {
      netLines.push("Tailscale временно идёт через VPN: серверы DERP напрямую не отвечают; когда ответят, он вернётся напрямую сам.");
    }
    net.hidden = !netLines.length;
    net.textContent = netLines.join(" ");

    const probe = $("probe-note");
    probe.hidden = !s.probe_target;
    probe.textContent = s.probe_target
      ? `${s.probe_target}. Серверы не меняются, пока адрес не ответит; задайте в config.toml другой probe.url.`
      : "";

    const budget = s.budget || {};
    const note = $("budget-note");
    const forecast = budget.all_mb && Number.isFinite(budget.month_gb)
      && Number.isFinite(budget.probe_bytes) && (budget.members || budget.spares);
    note.hidden = !(forecast || budget.scan_actual_24h?.attempts);
    if (note.hidden) return;
    const perDay = budget.all_mb >= 1000 ? `${decimal(budget.all_mb / 1000, 2)} ГБ` : `${Math.round(budget.all_mb)} МБ`;
    const parts = [`проба ${decimal(budget.probe_bytes / 1000)} КБ × ${budget.members ?? 0} в работе каждые ${budget.interval_s ?? 30} с`];
    if (budget.spares) parts.push(`${budget.spares} запасных раз в ${budget.scan_minutes ?? 60} мин`);
    if (budget.speed_mb) parts.push(`замер скорости — до ${Math.round(budget.speed_mb)} МБ в сутки`);
    if (budget.cheap) parts.push(`из них ${budget.cheap} лимитированных — коротким запросом`);
    const lead = el("span", {}, "Проверки серверов расходуют около ", el("b", { text: `${perDay} в сутки` }),
      " и ", el("b", { text: `${decimal(budget.month_gb)} ГБ в месяц` }), ` (${parts.join(", ")}).`);
    const lines = forecast ? [lead] : [];
    const actual = budget.scan_actual_24h;
    if (actual) {
      const purposes = { scan: "сканы", speed: "замеры скорости", e2e: "сквозная" };
      const kinds = Object.entries(actual.by_purpose || {}).sort()
        .map(([key, value]) => `${purposes[key] || key} ${size(value.bytes)}`).join(", ");
      lines.push(el("span", { text: ` Журнал проверок за 24 ч: ${size(actual.bytes)} тела, попыток ${actual.attempts}${kinds ? ` (${kinds})` : ""}.` }));
      for (const [name, bytes] of Object.entries(actual.quota_bytes || {})) {
        lines.push(el("span", { text: ` По множителям проверок «${name}» — ${size(bytes)} квоты.` }));
      }
    }
    for (const [name, share] of Object.entries(budget.quota_share || {})) {
      // Доля квоты — с множителями серверов: проба через x10 тратит вдесятеро больше.
      const exact = decimal(share);
      const daily = budget.quota_mb?.[name];
      const amount = daily == null ? "" : `${decimal(daily)} МБ квоты/сут, `;
      lines.push(el("span", { text: ` Прогноз для «${name}» — ${amount}${exact} % полной квоты за 30 дней.` }));
    }
    for (const warning of budget.warnings || []) lines.push(el("span", { text: " " + warning }));
    note.classList.toggle("over", Boolean(budget.over));
    if (budget.over) {
      lines.push(el("span", { text: ` Это больше лимита ${budget.limit_mb} МБ в сутки (без сквозной проверки — ${Math.round(budget.total_mb)} МБ): `
        + "уменьшите число серверов в работе (filters.max_members) или увеличьте интервал (probe.interval)." }));
    }
    note.replaceChildren(...lines);
  }

  // Весь дом через бесплатные серверы (free_pool.mode = on, веха М2б.2): подписка — только
  // несущий канал шлюза, трафик устройств — через пул.
  const poolHouse = (s) => (s.free_pool || {}).mode === "on";
  const poolFlow = (s) => ((s.free_pool || {}).summary || {}).traffic || null;
  const poolRegionExpired = (flow) => flow?.closed_reason === "region_evidence_expired";
  const poolExpiryText = "срок подтверждения страны выхода истёк";

  function gatewayRoute(s, stale) {
    const route = s.zapret2?.gateway_route;
    if (route === "vpn_restoring") {
      return ["warn", "Возврат к VPN", "Ожидается подтверждение маршрута через VPN."];
    }
    if (route === "standalone" && !stale) {
      return ["warn", "Шлюз работает без VPN",
        "Выбранные домены обслуживает zapret2. Остальной трафик идёт напрямую."];
    }
    if (route === "standalone_pending" || route === "standalone") {
      return ["warn", "Режим без VPN не подтверждён", "Ожидается свежий статус маршрута шлюза."];
    }
    return null;
  }

  function health(s, stale) {
    if (s.updated && stale) return ["bad", "Демон XGW не отвечает"];
    if (s.watchdog_failed_at != null) return ["warn", "Сбой шага watchdog"];
    if (!s.updated) return ["off", "Запускается…"];
    const route = gatewayRoute(s, stale);
    if (route) return route;
    if (poolHouse(s)) {
      // Здоровье — по пулу: серверы подписки несут только каналы шлюза.
      if (["WAN_DOWN", "XRAY_DOWN", "LEAK"].includes(s.state)) return STATES[s.state];
      if (s.capture.mode === "on" && s.capture.lan_problem) return ["bad", "Нет интернета в сети"];
      const flow = poolFlow(s);
      if (!flow) return ["warn", "Бесплатные серверы подключаются"];
      if (flow.closed) {
        return ["bad", poolRegionExpired(flow) ? "Истёк срок подтверждения" : "Бесплатных серверов нет"];
      }
      return ["ok", "Через бесплатные серверы"];
    }
    if (!s.members.length) return ["off", "Серверов нет"];
    // Серверы в порядке ещё не значит, что у устройств сети есть интернет.
    if (s.capture.mode === "on" && s.capture.lan_problem) return ["bad", "Нет интернета в сети"];
    return STATES[s.state] || ["off", s.state || "Нет данных"];
  }

  function renderChip(s, stale) {
    const [tone, text] = health(s, stale);
    $("chip").dataset.tone = tone;
    $("chip").textContent = text;
    // Во «всём доме через пул» метка — переключатель: «поменять «через бесплатные серверы» нет
    // возможности» (замечание заказчика в отчёте М2б.2).
    const house = !stale && !gatewayRoute(s, stale) && poolHouse(s);
    $("chip").disabled = !house;
    $("chip").title = house ? "Нажмите, чтобы вернуть режим подписок" : "";
  }

  function scopeText(capture) {
    // Контейнеры Docker — только когда Docker на машине есть и их перехват включён.
    const docker = Boolean(capture.containers && capture.docker);
    if (capture.lan && capture.local) {
      const machine = docker ? "Эта машина, контейнеры Docker" : "Эта машина";
      return `${machine} и сеть ${capture.lan_if} выходят через VPN`;
    }
    if (capture.lan) {
      return docker
        ? `Сеть ${capture.lan_if} и контейнеры Docker выходят через VPN`
        : `Сеть ${capture.lan_if} выходит через VPN`;
    }
    return docker ? "Эта машина и контейнеры Docker выходят через VPN" : "Эта машина выходит через VPN";
  }

  // Жизненный цикл перехвата (daemon.Lifecycle): тон строки и слово после «Перехват:».
  const LIFECYCLE = {
    connected: ["ok", "работает", "трафик идёт через VPN"],
    connecting: ["warn", "подключается", "трафик ждёт, мимо VPN ничего не уходит"],
    blocked: ["bad", "заблокирован", "мимо VPN ничего не уходит"],
    open: ["warn", "временно напрямую", "трафик идёт мимо VPN"],
    off: ["off", "снят", "трафик идёт напрямую"],
  };

  function renderLifecycle(s, stale) {
    const line = $("lifecycle");
    const known = LIFECYCLE[s.capture.lifecycle];
    // Строку пишет демон: не отвечает он — она устарела.
    line.hidden = !known || stale;
    if (!known) return;
    const [tone, word, tail] = known;
    const reason = s.capture.lifecycle_reason;
    let text = `Перехват: ${word} — ${reason || tail}`;
    if (reason && s.capture.lifecycle === "blocked") text += `; ${tail}`;
    line.dataset.tone = tone;
    line.textContent = text;
  }

  function renderHero(s, stale) {
    $("brand-note").textContent = "шлюз";
    const mode = s.capture.mode;
    const on = mode === "on";
    const [tone] = health(s, stale);
    const power = $("power");
    const route = gatewayRoute(s, stale);
    let title = "VPN выключен";
    let sub = "Трафик идёт напрямую, мимо VPN";
    let heroTone = "off";
    if (route) {
      [heroTone, title, sub] = route;
    } else if (on) {
      title = "VPN включён";
      sub = scopeText(s.capture);
      // Пока хотя бы один сервер жив, VPN работает — кнопка остаётся зелёной;
      // о недоступных серверах говорит отметка в шапке.
      heroTone = tone === "bad" ? "bad" : "ok";
      if (s.capture.inbound_missing) {
        // Перехват включён, но Xray ещё не перезапущен с нужными настройками: правила
        // не загружены, иначе трафик ушёл бы в никуда.
        title = "VPN включается";
        sub = s.capture.blocked
          ? "Xray перезапускается с новыми настройками — до этого интернет закрыт, мимо VPN ничего не уходит"
          : "Xray перезапускается с новыми настройками — до этого трафик идёт напрямую";
        heroTone = "warn";
      } else if (s.capture.lan_problem) {
        heroTone = "bad";
        sub = `Устройства сети без интернета: ${s.capture.lan_problem}`;
      } else if (stale || s.capture.loaded !== true || s.capture.blocked || !s.xray.ok
                 || (!s.members.length && !poolFlow(s)?.server)
                 || ["connecting", "blocked", "off", "open"].includes(s.capture.lifecycle)) {
        title = "VPN не подтверждён";
        sub = s.capture.lifecycle_reason || (s.capture.blocked
          ? "Трафик заблокирован до готовности маршрута."
          : "Ожидается подтверждение перехвата и сервера VPN.");
        heroTone = "warn";
      } else if (poolHouse(s) && (poolFlow(s) || {}).closed) {
        const reason = poolRegionExpired(poolFlow(s))
          ? "Истёк срок подтверждения страны выхода" : "Бесплатных серверов нет";
        sub = `${reason} — зарубежные сайты закрыты, российские открываются напрямую`;
      } else if (poolHouse(s) && tone !== "bad") {
        sub = scopeText(s.capture).replace("через VPN", "через бесплатные серверы");
      } else if (tone === "bad") {
        title = "VPN не подтверждён";
        sub = s.action || "Нет связи через VPN.";
      }
    } else if (mode === "open") {
      title = "VPN временно снят";
      sub = "Xray недоступен — трафик идёт напрямую, пока он не вернётся";
      heroTone = "warn";
    } else if (mode === "none") {
      title = "Перехват не настроен";
      sub = "XGW только управляет Xray: в config.toml перехват выключен";
    }
    $("hero").dataset.tone = heroTone;
    renderLifecycle(s, stale || Boolean(route));
    $("power-title").textContent = title;
    $("power-sub").textContent = sub;
    const pressed = !route && (on || mode === "open");
    power.setAttribute("aria-pressed", String(pressed));
    power.disabled = acting || Boolean(route) || !(pressed ? s.power.can_off : s.power.can_on);
    $("power-label").textContent = pressed ? "Выключить VPN" : "Включить VPN";
    power.title = pressed ? "Выключить VPN" : "Включить VPN";
    const why = !route && !pressed && !s.power.can_on ? s.power.why : "";
    $("power-why").hidden = !why;
    $("power-why").textContent = capital(why);

    $("gateway-mode").hidden = !route;
    if (route) {
      $("current").hidden = true;
      $("house-note").hidden = true;
      return;
    }
    renderHouse(s);
    if (poolHouse(s)) {
      // Весь дом через пул: «сейчас через» — закреплённый сервер пула; выбор сервера подписки
      // («Автовыбор») касается только несущего канала.
      const flow = poolFlow(s);
      const server = on && !s.capture.inbound_missing && flow && !flow.closed && flow.server;
      $("current").hidden = !server;
      if (server) {
        $("current-label").textContent = "Бесплатный сервер";
        $("current-name").textContent = plain(server) + (flow.country ? ` (${flow.country})` : "")
          + (positive(flow.mbps) ? ` · ${mbps(flow.mbps)}` : "")
          + (positive(flow.delay_ms) ? ` · ${flow.delay_ms} мс` : "");
        $("current-name").title = plain(server);
      }
      $("unpin").hidden = true;
      return;
    }

    // Без перехвата трафик машины идёт напрямую — «сейчас через» было бы неправдой.
    // Выбранный вручную не отвечает (pin.down) — трафик ведёт автовыбор, его и показываем.
    const chosen = s.pin && !s.pin.down
      ? [...s.members, ...(s.servers || [])].find((server) => sameServer(server.tag, s.pin.tag))
      : null;
    const current = chosen || (on && !s.capture.inbound_missing
      && (s.members.find((member) => member.selected) || s.members.find((member) => member.main)));
    $("current").hidden = !current;
    if (current) {
      const main = !chosen && s.main && s.main.tag === current.tag;
      $("current-label").textContent = chosen
        ? (s.pin.until ? `Выбран вручную до ${stamp(s.pin.until, s.now)}` : "Выбран вручную")
        : main ? "Основной сервер" : "Сейчас через";
      const shown = hasRtt(current) ? current.rtt_ms : current.delay_ms;
      const delay = shown !== null && shown !== undefined ? ` · ${shown} мс` : "";
      const speed = current.speed_mbps !== null && current.speed_mbps !== undefined ? ` · ${mbps(current.speed_mbps)}` : "";
      $("current-name").textContent = plain(current.name || current.tag) + speed + delay;
      $("current-name").title = plain(current.name || current.tag);
    }
    $("unpin").hidden = !s.pin;
  }

  // Напоминание в главной карточке, что весь дом идёт через пул, и кнопка возврата (М2б.2).
  function renderHouse(s) {
    const house = poolHouse(s);
    $("house-note").hidden = !house;
    if (!house) return;
    const closed = Boolean((poolFlow(s) || {}).closed);
    $("house-note").classList.toggle("bad", closed);
    $("house-text").textContent = closed
      ? "Весь дом идёт через бесплатные серверы, а их сейчас нет: зарубежные сайты закрыты у всех. Подписка их откроет."
      : "Весь дом идёт через бесплатные серверы; подписка — только несущий канал (списки бесплатных серверов, подписки, обновления).";
  }

  // --- серверы по подпискам -------------------------------------------------

  const hasDelay = (server) => server.delay_ms !== null && server.delay_ms !== undefined;
  const delayTone = (ms) => (ms < 250 ? "ok" : ms < 700 ? "warn" : "bad");
  const hasRtt = (server) => server.rtt_ms !== null && server.rtt_ms !== undefined;
  const rttTone = (ms) => (ms < 120 ? "ok" : ms < 300 ? "warn" : "bad");
  // Сетевая задержка (RTT) — короткий запрос в уже открытом соединении; время пробы целиком
  // (рукопожатия и файл) — в подсказке. Без RTT — как раньше, время пробы.
  function delayBadge(server, s, extra) {
    const probe = hasDelay(server) ? `проба целиком — ${server.delay_ms} мс` : "";
    if (hasRtt(server)) {
      const when = server.rtt_ts ? ` по замеру ${stamp(server.rtt_ts, s.now)}` : "";
      return el("span", {
        class: `delay ${rttTone(server.rtt_ms)}`, text: `${server.rtt_ms} мс`,
        title: [`Сетевая задержка (RTT)${when}`, probe, extra].filter(Boolean).join("; "),
      });
    }
    return el("span", {
      class: `delay ${delayTone(server.delay_ms)}`, text: `${server.delay_ms} мс`,
      title: [probe ? "Время пробы целиком" : "", extra].filter(Boolean).join("; "),
    });
  }

  function serverValue(server, s) {
    if (server.status === "member") {
      if (server.alive === false) return el("span", { class: "delay bad", text: "нет ответа" });
      if (!hasDelay(server) && !hasRtt(server)) {
        return el("span", { class: "delay none", text: server.alive ? "жив" : "проверяется" });
      }
      return delayBadge(server, s, "");
    }
    if (server.status === "spare") {
      const [tone, text] = VERDICTS[server.verdict] || ["none", server.verdict || "не проверялся"];
      // Задержка запасного — по его последней проверке (ядро его не пробует): после замера
      // по кнопке она свежая, как и скорость.
      if (hasDelay(server) || hasRtt(server)) {
        return delayBadge(server, s, `${capital(text)} — по проверке ${stamp(server.scanned, s.now)}`);
      }
      return el("span", { class: `delay ${tone}`, text });
    }
    return el("span", { class: "delay none", text: "—" });
  }

  // Скорость: 85 Мбит/с; ниже 10 — с одним знаком после запятой.
  function mbps(value) {
    if (value > 0 && value < 0.1) return `${Math.round(value * 1000)} кбит/с`;
    return value >= 10 ? `${Math.round(value)} Мбит/с` : `${decimal(value)} Мбит/с`;
  }
  const hasSpeed = (server) => server.speed_mbps !== null && server.speed_mbps !== undefined;

  // Скорость по последнему замеру — рядом с задержкой; у запасных тоже (меньшей загрузкой).
  // Замер при занятом канале бледнее: чужая загрузка могла занизить цифру.
  function speedValue(server, s) {
    if (!hasSpeed(server) || (server.status !== "member" && server.status !== "spare")) return null;
    const busy = Boolean(server.speed_busy);
    // Сумма (0.1.18): сам замер и трафик клиентов через этот сервер за время замера.
    const parts = server.speed_bg_mbps
      ? ` (замер ${mbps(server.speed_test_mbps)} + трафик клиентов ${mbps(server.speed_bg_mbps)})` : "";
    return el("span", {
      class: `speed${busy ? " old" : ""}`, text: mbps(server.speed_mbps),
      title: `Скорость по замеру ${stamp(server.speed_ts, s.now)}${parts}`
        + (busy ? " — канал был занят, цифра может быть занижена" : ""),
    });
  }

  // Иконка у скорости (пожелание заказчика 24.10.2026): замер только этого сервера, без общего
  // замера всех. Крутится, пока сервер ждёт замера или замеряется. У x100 замеров нет вовсе.
  // Не зависит от основного сервера и плановых замеров (05.11.2026: при выключенных иконка
  // пропадала): ручной замер — просьба человека, его выполняет и демон без них.
  const probeTag = (tag) => `probe-${String(tag || "").split("-").slice(1).join("-")}`;
  function speedTool(server, s) {
    if (server.status !== "member" && server.status !== "spare") return null;
    if ((server.multiplier || 0) >= 100) return null;
    const asked = (s.busy && s.busy.speed_one) || [];
    const busy = Boolean(server.speed_queued)
      || [server.tag, server.fingerprint, probeTag(server.tag)].some((key) => asked.includes(key));
    const button = iconButton("remeasure", `Замерить скорость «${server.name}»`,
      (event) => act("speed/one", { tag: server.tag }, event.currentTarget));
    button.classList.add("speed-btn");
    button.dataset.listAction = serverAction(server, "speed");
    button.title = busy ? "Скорость этого сервера замеряется…" : "Замерить скорость только этого сервера";
    if (busy) {
      button.dataset.busy = "1";
      button.disabled = true;
    }
    return button;
  }

  // Когда цифры скорости нет — почему (issue #1: пустое место ничего не объясняло).
  const speedNote = (server, s) => {
    if (hasSpeed(server)) return ` · замер скорости ${stamp(server.speed_ts, s.now)}`;
    // Участник не отвечает — это и так сказано в той же строке.
    if (server.status === "member" && server.alive === false && !server.speed_error) return "";
    return server.speed_note ? ` · ${server.speed_note}` : "";
  };

  // Пока трафик ведёт сервер, выбранный вручную, основной — только запасной план.
  const mainShown = (server, s) => Boolean(server.main) && !(s.pin && !s.pin.down);

  // 0.1.18: выученный обход блокировки («обход: xray+frag после STALL_BEFORE_BODY»), отметка
  // «нестабилен по ТСПУ» и скорость по реальному трафику через сервер («из трафика»).
  // 0.2.0: рейтинг сервера (скорость, задержка, стабильность, стоимость и приоритет вместе).
  function extraNote(server, s) {
    let text = "";
    if (typeof server.score === "number") {
      text += ` · рейтинг ${server.score.toFixed(2).replace(".", ",")}`;
    }
    const esc = server.escalation;
    if (esc) {
      // Дата — с какого времени сервер на обходе (отчёт f6b: без «с» её принимали за
      // время последней проверки).
      text += ` · обход${esc.ts ? ` с ${stamp(esc.ts, s.now)}` : ""}: ${esc.label}`
        + (esc.verdict ? ` (после ${esc.verdict})` : "");
    }
    if (server.unstable_until && server.unstable_until > s.now) {
      text += ` · нестабилен по ТСПУ: шлюз сам его в работу не ставит до ${stamp(server.unstable_until, s.now)}`;
    }
    if (server.closed_ts) {
      // Анти-ТСПУ 2.0: адрес закрыт целиком — обход (дробление, другое ядро) его не оживит.
      text += ` · адрес закрыт: напрямую не открывается (проверено ${stamp(server.closed_ts, s.now)}), обход не поможет`;
    }
    if (server.speed_passive_mbps !== null && server.speed_passive_mbps !== undefined
        && server.speed_passive_mbps >= 1) {
      text += ` · из трафика ${mbps(server.speed_passive_mbps)}`;
    }
    return text;
  }

  function serverNote(server, s) {
    if (server.status === "member") {
      const dead = server.alive === false && server.dead_since
        ? ` · не отвечает ${ago(server.dead_since, s.now).replace(" назад", "")}` : "";
      return `${mainShown(server, s) ? "основной" : "в работе"}${speedNote(server, s)}${dead}`
        + extraNote(server, s);
    }
    if (server.status === "spare") {
      const role = server.reserve
        ? "резервный: через него пойдёт трафик, если серверы в работе перестанут отвечать"
        : "запасной";
      return role + (server.scanned ? ` · проверен ${stamp(server.scanned, s.now)}` : "")
        + speedNote(server, s) + extraNote(server, s);
    }
    if (server.status === "disabled") {
      return server.pending ? "отключён — шлюз сейчас уберёт его из работы" : "отключён: шлюз к нему не обращается";
    }
    if (server.status === "skipped") return SKIPS[server.skip] || "не используется";
    return "включён — шлюз сейчас возьмёт его в работу";
  }

  // Пока шлюз не сопоставил сервер с подпиской, у него нет полного отпечатка —
  // отключить или убрать такой сервер нельзя (это длится до первого опроса подписок).
  const editable = (server) => !server.mobileLocked && server.fingerprint.length === 8;
  const serverAction = (server, action) =>
    JSON.stringify([server.source, server.fingerprint || server.tag, action]);

  // Ядро, которое ведёт сервер, и профиль обхода (generator/profiles.py): «Xray» — обычное
  // соединение, остальное — то, до чего сервер довела блокировка провайдера.
  const PROFILES = {
    "xray:default": ["Xray", ""],
    "xray:fragment": ["Xray · дробление", "Первая запись TLS уходит к серверу частями (дробление ClientHello), и фильтр провайдера не видит в ней имя сайта. Шлюз включает дробление сам, если без него сервер не отвечает."],
    "xray:split": ["Xray · нарезка", "Первые пакеты соединения уходят к серверу TCP-сегментами случайной длины: фильтр провайдера, который собирает ClientHello из частей, его не собирает. Шлюз переводит сервер сюда сам, если без этого он не отвечает."],
    "xray:finalmask": ["Xray · FinalMask", "Обработка начала TLS-соединения средствами FinalMask в Xray."],
    "singbox:default": ["sing-box", "Сервер ведёт второе ядро — sing-box: оно умеет протоколы, которых нет в Xray (hysteria2, TUIC, AnyTLS, WireGuard), и по-своему устанавливает TLS. Сервер, который умеют оба ядра, шлюз переводит сюда сам, если на Xray он не отвечал."],
    "singbox:tls_fragment": ["sing-box · дробление", "Сервер ведёт sing-box, а начало TLS режется на части (дробление TCP и записей TLS). Шлюз перевёл сервер сюда сам, когда на Xray он «замерзал»."],
    "singbox:mux_padded": ["sing-box · mux", "Сервер ведёт sing-box с мультиплексированием и паддингом: меняются размеры пакетов и тайминги внутри туннеля. Шлюз перевёл сервер сюда сам, когда он «замерзал» на прежних профилях."],
  };
  function coreBadge(server) {
    const profile = server.profile || (server.fragment ? "xray:fragment" : "");
    if (!profile || !PROFILES[profile]) return null;
    const [text, hint] = PROFILES[profile];
    const heavy = profile !== "xray:default";
    return el("span", {
      class: `tag ${profile.startsWith("singbox") ? "on" : ""}`, text,
      title: hint || "Сервер ведёт Xray, соединение обычное",
      ...(heavy ? {} : { "data-plain": "1" }),
    });
  }

  // Подписи короткие: длинная («Только sing-box») задавала ширину списка, и в строке сервера
  // не хватало места. Что значит выбор — в подсказке.
  const CORE_CHOICES = [["auto", "Авто"], ["xray", "Xray"], ["sing-box", "sing-box"]];

  function coreNode(server) {
    // Переключать есть что, только если сервер умеет оба ядра.
    if (server.status === "skipped" || !editable(server) || (server.capability || "dual") !== "dual") return null;
    const pin = server.core_pin || "auto";
    const node = el("select", {
      "data-list-action": serverAction(server, "core"),
      class: "prio", "aria-label": `Ядро ${server.name}`,
      title: "Ядро сервера: «Авто» — шлюз выбирает сам (Xray, а при блокировке — sing-box); «Xray» или «sing-box» — только это ядро",
      onchange: () => act("core", { fingerprint: server.fingerprint, core: node.value }, node)
        .then((ok) => { if (!ok) node.value = pin; }),
    }, ...CORE_CHOICES.map(([value, text]) => el("option", { value, text })));
    node.value = pin;
    return node;
  }

  function priorityNode(server) {
    if (server.status === "skipped" || !editable(server)) return null;
    const level = server.priority || "medium";
    const node = el("select", {
      "data-list-action": serverAction(server, "priority"),
      class: `prio ${level}`, "aria-label": `Приоритет ${server.name}`,
      title: "Приоритет: шлюз берёт серверы самого высокого уровня, на котором есть живые",
      onchange: () => act("priority", { fingerprints: [server.fingerprint], level: node.value }, node)
        .then((ok) => { if (!ok) node.value = level; }),
    }, ...LEVELS.map(([value, text]) => el("option", { value, text })));
    node.value = level;
    return node;
  }

  function switchNode(server) {
    if (server.status === "skipped" || !editable(server)) return null;
    const on = server.status !== "disabled";
    const label = `${on ? "Отключить" : "Включить"} ${server.name}`;
    return el("button", {
      class: "switch", type: "button", role: "switch", "aria-checked": String(on),
      "data-list-action": serverAction(server, on ? "disable" : "enable"),
      "aria-label": label, title: on ? "Отключить: шлюз перестанет к нему обращаться" : "Включить",
      onclick: () => setServers([server.fingerprint], on ? "disabled" : "enabled"),
    });
  }

  // Ручной выбор, как в клиентах VPN: весь трафик через этот сервер, пока не нажмёте
  // «Автовыбор». Выбрать можно и запасной; перестанет отвечать — шлюз временно уведёт
  // трафик на автовыбор и вернётся к нему, когда он ответит.
  function chooseNode(server, pinned) {
    if (pinned || server.responding !== true) return null;
    return el("button", {
      class: "btn small-btn choose", type: "button", text: "Выбрать",
      "data-list-action": serverAction(server, "pin"),
      title: `Весь трафик — через «${server.name}», пока не нажмёте «Автовыбор»`,
      "aria-label": `Выбрать ${server.name}`,
      onclick: (event) => act("pin", { tag: server.tag, ttl: "forever" }, event.currentTarget),
    });
  }

  function serverRow(server, s) {
    const pinned = s.pin && sameServer(s.pin.tag, server.tag);
    const main = mainShown(server, s);
    const tone = server.status === "member"
      ? (server.alive === true ? "ok" : server.alive === false ? "bad" : "")
      : server.status === "spare" ? ((VERDICTS[server.verdict] || [""])[0]) : "";
    const title = el("div", { class: "row-title" }, el("span", { text: server.name, title: server.name }));
    if (pinned) {
      title.append(el("span", s.pin.down
        ? { class: "tag warn", text: "выбран · не отвечает", title: "Выбран вручную, но не отвечает: пока трафик ведёт автовыбор" }
        : { class: "tag on", text: "выбран вручную", title: "Весь трафик идёт через этот сервер, пока не нажмёте «Автовыбор»" }));
    } else if (main) {
      title.append(el("span", {
        class: "tag on", text: "основной",
        title: "Весь трафик идёт через этот сервер; другие серверы в работе наготове и подхватят трафик, если он перестанет отвечать",
      }));
    } else if (server.selected) title.append(el("span", { class: "tag on", text: "выбран" }));
    if (server.reserve) {
      title.append(el("span", {
        class: `tag ${s.state === "RESERVE" ? "warn" : ""}`, text: "резервный",
        title: "Резервный выход: через него трафик идёт, только когда все серверы в работе не отвечают. Шлюз проверяет его редко и коротким запросом — он тратит квоту подписки.",
      }));
    }
    const badge = coreBadge(server);
    if (badge) title.append(badge);
    if (server.multiplier !== undefined) {
      title.append(el("span", {
        class: "tag", text: multiplierText(server.multiplier),
        title: "Множитель расхода: столько трафика подписки уходит на каждый байт через этот сервер",
      }));
    }
    const classes = ["server"];
    if (server.selected || pinned || main) classes.push("selected");
    if (server.status === "disabled" || server.status === "skipped") classes.push("off");
    let remove = null;
    if (editable(server)) {
      remove = iconButton("remove", `Убрать ${server.name} из списка`, () => confirmRemove(
        `Убрать сервер «${server.name}» из списка?`,
        "Шлюз перестанет к нему обращаться, и при обновлении подписки он не вернётся. Вернуть можно в разделе «Убранные» внизу списка.",
        () => setServers([server.fingerprint], "removed")));
      remove.dataset.listAction = serverAction(server, "remove");
    }
    // Две строки (app.css, «.server»): имя с метками, скорость и задержка, под ними —
    // состояние и кнопки. В одной строке с кнопками имени места не оставалось.
    return el("li", { class: classes.join(" ") },
      el("span", { class: `dot ${tone}` }),
      title,
      el("div", { class: "values" }, speedTool(server, s), speedValue(server, s), serverValue(server, s)),
      el("div", { class: "row-sub", text: serverNote(server, s) }),
      el("div", { class: "row-tools" },
        chooseNode(server, pinned),
        coreNode(server),
        priorityNode(server),
        switchNode(server),
        remove));
  }

  function groupNode(source) {
    let node = groups.get(source);
    if (!node) {
      const all = (mode, pick) => () => {
        const chosen = (node.servers || []).filter(pick).filter(editable).map((server) => server.fingerprint);
        if (chosen.length) setServers(chosen, mode);
      };
      node = el("details", { class: "group", open: true },
        el("summary", {}, el("span", { class: "group-name" }), el("span", { class: "group-count muted small" })),
        el("div", { class: "group-tools" },
          el("button", { class: "btn ghost", type: "button", text: "Включить все", onclick: all("enabled", (server) => server.status === "disabled") }),
          el("button", { class: "btn ghost", type: "button", text: "Отключить все", onclick: all("disabled", (server) => ["member", "spare", "waiting"].includes(server.status)) })),
        el("ul", { class: "list servers" }));
      groups.set(source, node);
    }
    return node;
  }

  function multiplierText(value) {
    return `x${String(Math.round(value * 100) / 100).replace(".", ",")}`;
  }

  function renderReserve(s) {
    const note = $("reserve-note");
    const reserve = s.reserve;
    note.hidden = !(reserve && s.state === "RESERVE");
    if (note.hidden) {
      note.textContent = "";
      return;
    }
    const price = reserve.cost ? ` (${multiplierText(reserve.cost)})` : "";
    note.textContent = `Серверы в работе не отвечают — трафик идёт через резервный сервер «${plain(reserve.name)}»${price}. `
      + (reserve.cost ? "Он тратит квоту подписки; " : "")
      + "шлюз ищет живые серверы среди запасных и вернётся к серверам в работе, как только они ответят.";
  }

  // Контроль скорости (ТЗ R6–R7): идёт поиск замены придушенному или пауза после глобальной
  // просадки канала.
  function renderGuard(s) {
    const guard = s.guard || {};
    const note = $("guard-note");
    let text = "";
    if (guard.episode) {
      text = `Сервер «${guard.episode.name}» придушен (${mbps(guard.episode.mbps || 0)}): ищу замену — `
        + `замерено ${guard.episode.tried || 0} из ${guard.episode.total || 0} кандидатов, по одному.`;
    } else if (guard.cooldown_until && guard.cooldown_until > s.now) {
      text = "Глобальная просадка канала: ни один кандидат не был заметно быстрее — шлюз остаётся "
        + `на прежнем сервере, новые поиски — после ${clock(guard.cooldown_until)}.`;
    }
    note.hidden = !text;
    note.textContent = plain(text);
  }

  // Основной сервер: весь трафик через самый быстрый из серверов в работе.
  function renderMain(s) {
    const box = $("main-box");
    box.hidden = !s.members.length;
    if (box.hidden) return;
    const sticky = s.sticky || {};
    const on = Boolean(sticky.on);
    $("sticky").setAttribute("aria-checked", String(on));
    const measuring = Boolean(sticky.unlimited_hours || sticky.limited_hours);
    $("speed").hidden = !measuring;
    const pinned = Boolean(s.pin && !s.pin.down);
    let text;
    if (!on) {
      text = "Выключено: шлюз сам выбирает сервер с наименьшей задержкой и может менять его каждые полминуты.";
    } else if (pinned) {
      text = "Пока сервер выбран вручную, основной сервер не выбирается — шлюз выберет его, когда выбор снимут.";
    } else if (s.main) {
      const speed = s.main.mbps !== null && s.main.mbps !== undefined ? ` — ${mbps(s.main.mbps)}` : "";
      const basis = s.main.basis === "speed" ? "" : " (скорость ещё не замерена — выбран по задержке)";
      text = `Весь трафик идёт через «${s.main.name || s.main.tag}»${speed}${basis}. `
        + "Шлюз меняет его, если он перестанет отвечать (на сервер той же страны, если такой есть) "
        + "или если другой сервер — и запасной тоже — окажется заметно быстрее.";
    } else {
      text = "Весь трафик пойдёт через самый быстрый сервер в работе — шлюз выберет его, как только серверы ответят.";
    }
    if (measuring) {
      const every = (hours) => (hours ? `раз в ${hours} ч` : "не замеряются");
      // 0.1.18: фоном — редко; основной — по своему трафику, при падении или «придушивании» —
      // поиск замены среди кандидатов (решение заказчика 24.10.2026).
      const spareEvery = sticky.spare_hours ? every(Math.max(sticky.spare_hours, sticky.unlimited_hours || 0)) : every(sticky.unlimited_hours);
      text += `${!on ? " Скорость серверов всё равно замеряется фоном редко:" : pinned ? " Замеры скорости идут и при ручном выборе:" : " Скорость замеряется фоном редко:"} серверы в работе — ${every(sticky.unlimited_hours)} (лимитированные — ${sticky.limited_hours === sticky.unlimited_hours ? "" : every(sticky.limited_hours) + ", "}меньшей загрузкой), запасные — ${spareEvery}, x100 — не замеряются; до ${s.budget && s.budget.speed_mb ? Math.round(s.budget.speed_mb) : 0} МБ в сутки.`
        + (on && sticky.guard ? " Скорость основного шлюз видит по его трафику, а если он упадёт или его «придушат», замерит кандидатов и перейдёт на быстрый. Скорость любого сервера можно обновить кнопкой у его строки." : "");
    }
    $("main-note").textContent = plain(text);
  }

  function renderServers(s) {
    const list = $("groups");
    const previous = focusedListItem(list);
    renderReserve(s);
    const replies = s.servers.filter((row) => row.responding === true);
    const visible = subsRepliesOnly ? replies : s.servers;
    const mobile = s.mobile_servers || [];
    const allowed = s.mobile_lists === true;
    $("mobile-box").hidden = !allowed && !mobile.length;
    $("mobile-count").textContent = mobile.length + (allowed ? " · разрешены для VPN" : " · отключены для VPN");
    $("mobile-toggle").textContent = allowed ? "Запретить для VPN" : "Разрешить для VPN";
    fill($("mobile-servers"), mobile.map((server) => {
      const origin = (server.sources || [server.source]).map(sourceName).join(", ");
      const name = [origin, server.name].filter(Boolean).join(" · ");
      return serverRow(allowed ? { ...server, name } : {
        name, fingerprint: server.fingerprint, source: server.source,
        status: server.status === "disabled" ? "disabled" : "skipped",
        skip: "label", mobileLocked: true, responding: false,
      }, s);
    }), "В мобильной группе пока нет серверов.");
    $("subs-replies").textContent = `Отвечают (${replies.length})`;
    $("subs-all").textContent = `Все (${s.servers.length})`;
    $("subs-replies").setAttribute("aria-pressed", String(subsRepliesOnly));
    $("subs-all").setAttribute("aria-pressed", String(!subsRepliesOnly));
    $("members-count").textContent = String(replies.length);
    const ranked = s.servers.some((server) => (server.priority || "medium") !== "medium");
    // С 0.2.0 приоритет — вес в рейтинге, а не фильтр (issue #2).
    $("tier-note").hidden = !ranked;
    $("tier-note").textContent = ranked
      ? "Приоритет — вес в рейтинге сервера: «высокий» ×1,45, «низкий» ×0,65. В работе — лучшие по рейтингу из всех подписок; сервер уровня ниже встаёт в работу, если он заметно быстрее или если лучших не хватает."
      : "";
    // Тексты пишет шлюз: мёртвого заменить некем; лимитированные в работе из-за приоритета.
    $("stranded-note").hidden = !s.stranded;
    $("stranded-note").textContent = capital(s.stranded || "");
    $("class-note").hidden = !s.class_warning;
    $("class-note").textContent = capital(s.class_warning || "");
    // Белые списки (анти-ТСПУ 2.0): шлюз сам ничего не меняет — сервер включает заказчик.
    const wl = s.whitelist;
    $("whitelist-note").hidden = !wl;
    if (wl) {
      const offer = wl.offer;
      $("whitelist-text").textContent = `Похоже, провайдер включил белые списки (с ${stamp(wl.since, s.now)}): российские адреса открываются напрямую, а зарубежные — нет. Шлюз сам ничего не меняет.`
        + (offer ? ` Сервер для белых списков «${offer.name}» тратит квоту в ${offer.multiplier} раз быстрее${offer.answered ? "" : "; он пока не проверен"}.` : " Серверов для белых списков (x100) в подписках нет.");
      const button = $("whitelist-pin");
      // Уже выбран вручную — кнопка не нужна (вернуть автовыбор — кнопкой «Автовыбор»).
      button.hidden = !offer || Boolean(s.pin && sameServer(offer.tag, s.pin.tag));
      if (offer) {
        button.textContent = plain(`Включить «${offer.name}»`);
        button.onclick = (event) => act("pin", { tag: offer.tag, ttl: "forever" }, event.currentTarget);
      }
    }
    const sources = [...s.sources];
    for (const server of s.servers) if (!sources.includes(server.source)) sources.push(server.source);
    const nodes = [];
    for (const source of sources) {
      const servers = visible.filter((server) => server.source === source);
      if (subsRepliesOnly && !servers.length) continue;
      const node = groupNode(source);
      node.servers = servers;
      const on = servers.filter((server) => ["member", "spare", "waiting"].includes(server.status)).length;
      const off = servers.filter((server) => server.status === "disabled").length;
      node.querySelector(".group-name").textContent = sourceName(source);
      node.querySelector(".group-count").textContent = servers.length
        ? `отвечают ${servers.filter((row) => row.responding === true).length}` : "серверов нет";
      const [enableAll, disableAll] = node.querySelectorAll(".group-tools .btn");
      enableAll.hidden = !off;
      disableAll.hidden = on < 2;
      node.querySelector(".group-tools").hidden = subsRepliesOnly || (!off && on < 2);
      fill(node.querySelector("ul"), servers.map((server) => serverRow(server, s)),
        "Серверы этой подписки ещё не получены.");
      nodes.push(node);
    }
    for (const source of [...groups.keys()]) if (!sources.includes(source)) groups.delete(source);
    list.replaceChildren(...nodes);
    restoreListFocus(list, previous, tab === "subs" && $("tab-subs"));
    const hasSources = s.subscriptions.length || s.links.length;
    $("servers-empty").hidden = nodes.length > 0;
    $("servers-empty").textContent = !s.servers.length && mobile.length
      ? "Обычных серверов нет. Мобильные показаны отдельно."
      : subsRepliesOnly && s.servers.length
      ? "Нет свежих ответов. Проверьте запасные или откройте «Все»."
      : hasSources
      ? "Серверы ещё не получены. Обычно это занимает до минуты; если не появятся — смотрите события ниже."
      : "Серверов пока нет. Добавьте подписку — вставьте её адрес в поле «Подписки».";
    $("pin-note").hidden = !s.pin;
    const pinRow = s.pin ? [...s.servers, ...(allowed ? mobile : [])]
      .find((server) => sameServer(server.tag, s.pin.tag)) : null;
    const pinName = s.pin ? plain((pinRow && pinRow.name) || s.pin.name || s.pin.tag) : "";
    $("pin-note").textContent = !s.pin ? ""
      : s.pin.down
        ? `Выбранный вручную «${pinName}» не отвечает — трафик идёт через серверы, выбранные автоматически. Когда он снова ответит, шлюз вернётся к нему.`
        : `Выбран вручную «${pinName}»${s.pin.until ? ` до ${stamp(s.pin.until, s.now)}` : ""}: весь трафик идёт через него. «Автовыбор» вверху вернёт выбор шлюзу.`;
  }

  function renderRemoved(s) {
    const list = $("removed");
    const previous = focusedListItem(list);
    $("removed-box").hidden = !s.removed.length;
    $("removed-count").textContent = String(s.removed.length);
    fill(list, s.removed.map((server) => el("li", { class: "off" },
      el("div", { class: "row-main" },
        el("div", { class: "row-title" }, el("span", { text: server.name, title: server.name })),
        el("div", { class: "row-sub", text: sourceName(server.source) })),
      el("button", {
        class: "btn ghost", type: "button", text: "Вернуть",
        "data-list-action": serverAction(server, "restore"),
        onclick: () => setServers([server.fingerprint], "enabled"),
      }))));
    restoreListFocus(list, previous, tab === "subs" && $("tab-subs"));
  }

  // --- подписки, устройства, события ----------------------------------------

  function quotaNode(quota, now) {
    if (!quota) return null;
    const used = (quota.upload || 0) + (quota.download || 0);
    const total = quota.total || 0;
    let text = total
      ? `Израсходовано ${gigabytes(used)} ГБ из ${gigabytes(total)} ГБ, осталось ${gigabytes(Math.max(0, total - used))} ГБ`
      : `Безлимитная · израсходовано ${gigabytes(used)} ГБ`;
    if (quota.expire) text += ` · до ${day(quota.expire)}.${new Date(quota.expire * 1000).getFullYear()}`;
    const box = el("div", {}, el("div", { class: "row-sub", text }));
    if (total > 0) {
      const share = Math.min(1, used / total);
      const bar = el("div", { class: `quota ${share > 0.95 ? "bad" : share > 0.8 ? "warn" : ""}` }, el("span"));
      bar.firstChild.style.width = `${Math.round(share * 100)}%`;
      box.append(bar);
    }
    if (quota.expire && quota.expire < now) box.append(el("div", { class: "row-error", text: "Срок подписки истёк" }));
    return box;
  }

  function renderSubs(s) {
    const list = $("subs");
    const previous = focusedListItem(list);
    const rows = s.subscriptions.map((sub) => {
      const title = el("div", { class: "row-title" }, el("span", { text: sub.name, title: sub.name }));
      if (!sub.secure) title.append(el("span", { class: "tag warn", text: "http, без шифрования" }));
      if (!sub.managed) title.append(el("span", { class: "tag", text: "из config.toml" }));
      const fetched = sub.fetched ? `обновлена ${ago(sub.fetched, s.now)}` : "ещё не получена";
      const main = el("div", { class: "row-main" }, title,
        el("div", { class: "row-sub", text: `${sub.host} · серверов: ${sub.servers} · ${fetched}` }));
      if (sub.error) main.append(el("div", { class: "row-error", text: `Не обновилась: ${sub.error}` }));
      // Подписка без заголовка о трафике — безлимитная: её серверы квоту не тратят.
      const quota = sub.quota ? quotaNode(sub.quota, s.now)
        : sub.fetched ? el("div", { class: "row-sub", text: "Безлимитная: лимит трафика подписка не сообщает" }) : null;
      if (quota) main.append(quota);
      const actions = el("div", { class: "row-actions" });
      if (sub.managed) {
        const edit = iconButton("edit", `Изменить подписку ${sub.name}`, () => editSubscription(sub, edit));
        edit.dataset.listAction = JSON.stringify(["edit", sub.name]);
        actions.append(edit);
      }
      // Убрать можно и подписку из config.toml (п. 337): файл цел, вернуть — в списке убранных.
      const remove = iconButton("remove", `Убрать подписку ${sub.name}`, () => removeSubscription(sub, remove));
      remove.dataset.listAction = JSON.stringify(["remove", sub.name]);
      actions.append(remove);
      return el("li", {}, main, actions);
    });
    for (const gone of s.hidden_subscriptions || []) {
      rows.push(el("li", {},
        el("div", { class: "row-main" },
          el("div", { class: "row-title" }, el("span", { text: gone.name, title: gone.name }),
            el("span", { class: "tag", text: "убрана · из config.toml" })),
          el("div", { class: "row-sub", text: gone.host })),
        el("button", {
          class: "btn ghost", type: "button", text: "Вернуть",
          "data-list-action": JSON.stringify(["restore", gone.name]),
          onclick: () => act("subscription/restore", { name: gone.name }),
        })));
    }
    fill(list, rows, s.links.length ? "" : "Подписок пока нет. Вставьте адрес подписки в поле выше и нажмите «Добавить».");
    restoreListFocus(list, previous, $("add-text"));
  }

  function removeSubscription(sub, button) {
    const onlySource = state.subscriptions.length === 1 && !state.links.length;
    confirmRemove(`Убрать подписку «${sub.name}»?`,
      "Её серверы пропадут из списка при следующем обновлении." +
        (sub.managed ? "" : " Запись в config.toml останется: вернуть подписку можно здесь же, в списке убранных.") +
        (onlySource ? " Это единственная подписка: без неё у шлюза не останется серверов." : ""), () => {
        if (gone) return;
        const current = state.subscriptions.find(item => item.name === sub.name);
        const nowOnlySource = state.subscriptions.length === 1 && !state.links.length;
        if (!current || current.managed !== sub.managed || (!onlySource && nowOnlySource)) {
          toast("Список подписок изменился. Откройте подтверждение снова.", [], true);
          return;
        }
        act("subscription/remove", { name: sub.name });
      }, "Убрать", "danger", { list: $("subs"), button });
  }

  function editSubscription(sub, button) {
    const uaId = "edit-sub-ua";
    const headersId = "edit-sub-headers";
    const ua = el("input", {
      id: uaId,
      type: "text",
      spellcheck: false,
      autocomplete: "off",
      value: sub.user_agent || "",
      placeholder: "User-Agent (пусто — по умолчанию xgw/0.1)",
    });
    const headers = el("textarea", {
      id: headersId,
      rows: 3,
      spellcheck: false,
      autocomplete: "off",
      placeholder: "Дополнительные заголовки, по одному в строке: Name: Value",
    });
    try {
      headers.value = Object.entries(sub.headers || {}).map(([k, v]) => `${k}: ${v}`).join("\n");
    } catch (error) {
      headers.value = "";
    }
    const allowHttp = el("input", { type: "checkbox" });
    allowHttp.checked = sub.allow_http === true;
    const body = el("div", { class: "edit-sub" },
      el("label", { for: uaId, text: "User-Agent" }),
      ua,
      el("label", { for: headersId, text: "Заголовки" }),
      headers
    );
    if (sub.http) body.append(el("label", {}, allowHttp, " Разрешить HTTP для этой подписки"));
    $("edit-sub-title").textContent = `Изменить подписку «${sub.name}»`;
    $("edit-sub-body").replaceChildren(body);
    const save = async () => {
      const headerObj = {};
      for (const line of headers.value.split("\n")) {
        const idx = line.indexOf(":");
        if (idx > 0) {
          const key = line.slice(0, idx).trim();
          const val = line.slice(idx + 1).trim();
          if (key) headerObj[key] = val;
        }
      }
      return act("subscription/edit", {
        name: sub.name,
        user_agent: ua.value.trim(),
        headers: headerObj,
        ...(sub.http ? { allow_http: allowHttp.checked } : {}),
      });
    };
    editSub = { save, origin: button ? { list: $("subs"), button } : null };
    const dialog = $("edit-sub-dialog");
    dialog.returnValue = "";
    dialog.showModal();
  }

  function renderLinks(s) {
    const list = $("links");
    const previous = focusedListItem(list);
    fill(list, s.links.map((link) => {
      const title = el("div", { class: "row-title" }, el("span", { text: link.label, title: link.label }));
      if (!link.managed) title.append(el("span", { class: "tag", text: "из config.toml" }));
      let remove = null;
      if (link.managed) {
        remove = iconButton("remove", "Убрать ссылку сервера", () => confirmRemove(
          "Убрать ссылку сервера?", link.label, () => {
            if (gone) return;
            if (state.links.some(item => item.id === link.id && item.managed)) {
              act("link/remove", { id: link.id });
            } else {
              toast("Список ссылок изменился. Откройте подтверждение снова.", [], true);
            }
          }, "Убрать", "danger", { list, button: remove }));
        remove.dataset.listAction = JSON.stringify(["remove", link.id]);
      }
      return el("li", {},
        el("div", { class: "row-main" }, title, el("div", { class: "row-sub", text: "отдельная ссылка сервера" })),
        remove);
    }));
    restoreListFocus(list, previous, $("add-text"));
  }

  function deviceServers(s) {
    const mobile = s.mobile_lists === true ? (s.mobile_servers || []) : [];
    const ordinary = s.servers.filter((row) => ["member", "spare", "waiting"].includes(row.status));
    return [...ordinary, ...mobile.filter((row) => row.responding === true)];
  }

  function renderDevices(s) {
    const devices = $("devices");
    const files = $("records");
    const activeDeviceControl = focusedListItem(devices);
    const activeRecordControl = focusedListItem(files);
    $("devices-card").hidden = !s.lan.interface;
    $("devices-count").textContent = s.devices.length ? String(s.devices.length) : "";
    $("devices-note").textContent = s.lan.gateway ? `сеть ${s.lan.interface}, шлюз ${s.lan.gateway}` : "";
    const records = s.records || { files: [] };
    // Свой сервер устройства (Ф4): из включённых серверов; лимитированные — с пометкой.
    const choices = deviceServers(s)
      .map((row) => ({
        fingerprint: row.fingerprint,
        label: (row.mobile ? "Мобильный интернет · " : "")
          + (row.multiplier ? `${row.name} · лимит ×${row.multiplier}` : row.name),
      }));
    const direct = s.kernel_direct || {};
    // Бесплатный пул (М2б.1): выбор есть, пока наблюдение включено (пул проверяет серверы).
    const freePool = s.free_pool || { mode: "off" };
    const pool = {
      on: freePool.mode !== "off", all: freePool.mode === "on",
      flow: (freePool.summary || {}).traffic || null,
    };
    fill(devices, s.devices.map((device) => deviceRow(device, records.active, s.now, choices, direct, pool)),
    "Устройств пока нет: адреса выдаются, когда устройство подключается к Wi-Fi роутера.");
    $("records-block").hidden = !records.files.length;
    fill(files, records.files.map(recordRow));
    const fallback = s.lan.interface ? $("devices-title") : $("usage-title");
    restoreListFocus(devices, activeDeviceControl, fallback);
    restoreListFocus(files, activeRecordControl, fallback);
  }

  // Российские адреса ядром мимо Xray (Ф6) у этого компьютера и контейнеров: переключатель и
  // пояснение под ним. У устройств сети — свой выбор в их строках (directSelect).
  function renderDirect(s) {
    const direct = s.kernel_direct || {};
    $("kernel-direct").setAttribute("aria-checked", String(Boolean(direct.on)));
    let text = "Выключено: российские сайты этого компьютера идут напрямую через Xray. Включите — и "
      + "ядро будет пропускать их само, мимо Xray: меньше нагрузка, соединения не рвутся при его "
      + "перезапуске. У устройств сети — свой выбор в их строках.";
    if (direct.reason) text = `${direct.on ? "Включено, но не действует" : "Включить нельзя"}: ${direct.reason}.`;
    else if (direct.on && !direct.networks) text = "Включено, но сетей нет: geoip.dat не прочитан — российские сайты идут через Xray.";
    else if (direct.on) text = `Включено: ${direct.networks} российских сетей — напрямую ядром, мимо Xray. DNS — по-прежнему через Xray. У устройств сети — свой выбор в их строках.`;
    $("direct-note").textContent = text;
  }

  // Российские адреса устройства — мимо Xray (Ф6, пожелание заказчика из отчёта 25.10.2026:
  // у каждого устройства свой выбор). «Через Xray» — как у всех.
  function directSelect(device, direct) {
    const name = device.name || device.mac;
    const select = el("select", { class: "prio route", "aria-label": `Российские адреса устройства ${name}`,
      title: "Российские сайты этого устройства: через Xray (его выход «напрямую») или ядром шлюза, мимо Xray — меньше нагрузка, соединения не рвутся при перезапуске Xray" });
    select.dataset.listAction = JSON.stringify(["direct", device.mac]);
    select.append(el("option", { value: "", text: "Российские: через Xray" }));
    select.append(el("option", { value: "on", text: "Российские: мимо Xray" }));
    const before = device.kernel ? "on" : "";
    select.value = before;
    if (direct.reason && !device.kernel) {
      select.disabled = true;
      select.title = `Мимо Xray нельзя: ${direct.reason}`;
    }
    select.addEventListener("change", () => {
      act("device/direct", { mac: device.mac, on: select.value === "on" }, select)
        .then((ok) => { if (!ok) select.value = before; });
    });
    return select;
  }

  const megabytes = (bytes) => (bytes >= 1048576
    ? `${(bytes / 1048576).toFixed(1).replace(".", ",")} МБ` : `${Math.max(1, Math.round(bytes / 1024))} КБ`);
  const minsec = (seconds) => `${Math.floor(seconds / 60)}:${two(Math.floor(seconds % 60))}`;
  const recordText = (active, now) =>
    `запись ${minsec(Math.max(0, now - active.started))} · ${megabytes(active.bytes)}`;

  // Запись трафика устройства (record.py): файл .pcap для Wireshark.
  function recordTool(device, active, now) {
    const name = device.name || device.mac;
    if (active && active.mac === device.mac) {
      const stop = iconButton("stop", `Остановить запись трафика «${name}»`, () => act("record/stop", {}));
      stop.dataset.listAction = JSON.stringify(["stop", device.mac]);
      return stop;
    }
    const button = iconButton("record", `Записать трафик «${name}»`, () => confirmRemove(
      `Записать трафик «${name}»?`,
      `Шлюз ${RECORD_SECONDS / 60} минут пишет все пакеты этого устройства в сети дома в файл для Wireshark (не больше 100 МБ). В файле видно, куда и сколько устройство отправляет; содержимое сайтов обычно зашифровано (HTTPS). Файл хранится на шлюзе — последние три записи; остановить можно раньше.`,
      () => act("record/start", { mac: device.mac, seconds: RECORD_SECONDS }), "Записать"));
    button.dataset.listAction = JSON.stringify(["record", device.mac]);
    button.classList.add("rec-btn");
    if (active) {
      button.disabled = true;
      button.title = `Идёт запись трафика «${active.label}»`;
    }
    return button;
  }

  function recordRow(file) {
    const when = new Date(file.ended * 1000);
    const link = el("a", { class: "icon-btn", href: `/records/${encodeURIComponent(file.name)}`,
      download: `xgw-${file.name}`, title: "Скачать запись (.pcap)", "aria-label": "Скачать запись",
      "data-list-action": JSON.stringify(["download", file.name]) });
    link.append(icon("download"));
    const remove = iconButton("remove", "Удалить запись", () => confirmRemove(
      "Удалить запись трафика?", `${file.label || file.mac}, ${when.toLocaleString("ru-RU")}`,
      () => act("record/remove", { name: file.name })));
    remove.dataset.listAction = JSON.stringify(["remove", file.name]);
    return el("li", {},
      el("div", { class: "row-main" },
        el("div", { class: "row-title" }, el("span", { text: file.label || file.mac })),
        el("div", { class: "row-sub", text: `${when.toLocaleString("ru-RU")} · ${megabytes(file.bytes)} · пакетов ${file.packets}${file.why ? ` · ${file.why}` : ""}` })),
      el("div", { class: "row-tools" }, link, remove));
  }

  // Переключатель — «VPN для этого устройства»: включён по умолчанию. Устройство,
  // которое пущено мимо VPN в config.toml, панель не меняет — у него только метка.
  // Свой сервер устройства (Ф4): «Авто» — как у всех, через основной сервер. «Бесплатные
  // серверы» — через бесплатный пул (М2б.1): пул пуст — у устройства закрыто, не подписка.
  const HOUSE_TEXT = "Все устройства, эта машина и Docker пойдут через бесплатные серверы, запросы DNS — тоже; российские домены (.ru, .su, .рф) — напрямую, как сейчас. Владельцы бесплатных серверов неизвестны и видят, к каким сайтам вы ходите: содержимое сайтов с https защищено, без https — нет. Если допущенных серверов не станет, зарубежные сайты закроются у всех — подписку вернёт кнопка «Вернуть режим подписок». Подписка остаётся несущим каналом (списки бесплатных серверов, подписки, обновления); свои серверы устройств в этом режиме не действуют. Xray может перезапуститься — интернет пропадёт на несколько секунд.";
  const POOL_ROUTE_TEXT = "Владельцы бесплатных серверов неизвестны и видят, к каким сайтам идёт устройство: содержимое сайтов с https защищено, без https — нет. Российские домены (.ru, .su, .рф) — напрямую, как у всех. Пока бесплатных серверов нет, зарубежные сайты у устройства закрыты: через подписку оно не пойдёт. Вернуть — «Сервер: авто».";

  function routeSelect(device, choices, pool) {
    const name = device.name || device.mac;
    const select = el("select", { class: "prio route", "aria-label": `Сервер для устройства ${name}`,
      title: "Через какой сервер идёт это устройство. Недоступен — временно через основной" });
    select.dataset.listAction = JSON.stringify(["route", device.mac]);
    select.append(el("option", { value: "", text: "Сервер: авто" }));
    if (pool.on || device.route === "pool") {
      select.append(el("option", { value: "pool", text: "Бесплатные серверы" }));
    }
    let known = !device.route || device.route === "pool";
    for (const choice of choices) {
      known = known || choice.fingerprint === device.route;
      select.append(el("option", { value: choice.fingerprint, text: choice.label }));
    }
    if (!known) select.append(el("option", { value: device.route, text: "выбранный сервер выключен" }));
    select.value = device.route || "";
    if (pool.all) {
      // Весь дом через пул (М2б.2): свой сервер устройства не действует.
      select.disabled = true;
      select.title = "Весь дом идёт через бесплатные серверы — выбор сервера устройства вступит в силу, когда вернут режим подписок";
    }
    select.addEventListener("change", () => {
      const before = device.route || "";
      const wanted = select.value;
      const send = () => act("device/route", { mac: device.mac, server: wanted }, select)
        .then((ok) => { select.value = ok ? wanted : before; });
      if (wanted === "pool") {
        select.value = before;
        confirmRemove(`Пустить «${name}» через бесплатные серверы?`, POOL_ROUTE_TEXT, send,
          "Через бесплатные", "primary");
        return;
      }
      send();
    });
    return select;
  }

  // Метка устройства через бесплатный пул: закрыто — пул выключен, серверов нет или все молчат.
  function poolTag(pool) {
    const closed = !pool.on || Boolean(pool.flow && pool.flow.closed);
    const back = pool.all ? "Вернуть подписку — «Вернуть режим подписок»" : "Вернуть на подписку — «Сервер: авто»";
    return closed
      ? { cls: "tag warn", text: "бесплатные серверы · закрыто",
          title: `Бесплатных серверов сейчас нет (или наблюдение выключено): зарубежные сайты у устройства закрыты, пока они не появятся. ${back}` }
      : { cls: "tag on", text: "бесплатные серверы",
          title: pool.flow && pool.flow.server ? `Сейчас через «${pool.flow.server}»${pool.flow.country ? ` (${pool.flow.country})` : ""}` : "" };
  }

  function deviceRow(device, active, now, choices, direct, pool) {
    const title = el("div", { class: "row-title" }, el("span", { text: device.name || "без имени" }));
    if (device.offline) title.append(el("span", { class: "tag", text: "не в сети" }));
    if (active && active.mac === device.mac) {
      title.append(el("span", { class: "tag rec", text: recordText(active, now) }));
    }
    const name = device.name || device.mac;
    const locked = device.bypass && !device.managed;
    let control = null;
    if (device.managed || !device.bypass) {
      const vpn = !device.bypass;
      control = el("button", {
        class: "switch", type: "button", role: "switch", "aria-checked": String(vpn),
        "aria-label": `VPN для устройства ${name}`,
        "data-list-action": JSON.stringify(["vpn", device.mac]),
        title: vpn ? "Пустить это устройство мимо VPN" : "Вернуть это устройство в VPN",
        onclick: () => {
          if (!vpn) return setDevice(device.mac, false);
          confirmRemove(
            `Пустить «${name}» мимо VPN?`,
            "Его трафик пойдёт напрямую, без шифрования и защиты от утечек, и не остановится, даже если Xray перестанет работать. Адрес устройства закрепится за ним.",
            () => setDevice(device.mac, true), "Пустить мимо VPN");
        },
      });
    }
    return el("li", {},
      el("div", { class: "row-main" }, title,
        el("div", { class: "row-sub mono", text: `${device.ip} · ${device.mac}` }),
        device.bypass ? null
          : el("div", { class: "picks" }, routeSelect(device, choices, pool), directSelect(device, direct))),
      !device.bypass && (device.route === "pool" || pool.all)
        ? el("span", { class: poolTag(pool).cls, text: poolTag(pool).text, title: poolTag(pool).title })
        : el("span", {
          class: device.bypass ? "tag warn" : "tag on",
          text: device.bypass ? (locked ? "мимо VPN · config.toml" : "мимо VPN")
            : (device.route ? (device.route_down ? "свой сервер молчит · через основной"
              : "свой сервер") : "через VPN"),
          title: locked ? "Задано в network.bypass_hosts: поменять можно только в config.toml"
            : (device.route_down ? "Свой сервер устройства не отвечает проверкам шлюза — пока он молчит, устройство идёт через основной; вернётся само" : ""),
        }),
      el("div", { class: "row-tools" }, recordTool(device, active, now), control));
  }

  // Tailscale: вход в tailnet, SSH, панель по tailnet и маршрут. Каждый переключатель —
  // одна команда tailscale на шлюзе, и только по нажатию.
  const TS_TEXT = {
    absent: "Tailscale не установлен. XGW работает и без него; чтобы заходить на шлюз с телефона и ноутбука, установите Tailscale по инструкции tailscale.com/download/linux — карточка оживёт сама.",
    stopped: "Tailscale установлен, но служба tailscaled не запущена: sudo systemctl enable --now tailscaled",
    unknown: "tailscaled работает, но не ответил — проверю снова.",
    login: "Шлюз ещё не в tailnet. Нажмите «Войти в Tailscale», откройте ссылку (или QR-код камерой телефона) и войдите в свою учётную запись Tailscale.",
    running: "Tailscale запущен. Статус связи неизвестен.",
  };

  const httpsLink = (url) => (typeof url === "string" && url.startsWith("https://") ? url : "");

  function drawQr(svg, rows) {
    const NS = "http://www.w3.org/2000/svg";
    const size = rows.length + 8; // рамка в четыре модуля — так требует стандарт
    svg.setAttribute("viewBox", `0 0 ${size} ${size}`);
    let d = "";
    rows.forEach((row, y) => {
      for (let x = 0; x < row.length; x++) if (row[x] === "1") d += `M${x + 4} ${y + 4}h1v1h-1z`;
    });
    const path = document.createElementNS(NS, "path");
    path.setAttribute("d", d);
    path.setAttribute("shape-rendering", "crispEdges");
    svg.replaceChildren(path);
  }

  function renderTailscale(s) {
    const t = s.tailscale || { state: "absent" };
    const running = t.state === "running";
    $("ts-text").textContent = TS_TEXT[t.state] || `Tailscale: состояние ${t.backend || "неизвестно"}.`;
    const chip = $("ts-chip");
    chip.hidden = !["running", "login"].includes(t.state);
    chip.className = "tag";
    chip.textContent = running ? "статус неизвестен" : "нужен вход";
    if (!running) chip.className = "tag warn";
    if (running && typeof t.self_online === "boolean") {
      chip.className = t.self_online ? "tag on" : "tag warn";
      chip.textContent = t.self_online ? "в сети" : "нет связи";
      $("ts-text").textContent = t.self_online
        ? "Есть связь с сервером управления Tailscale."
        : "Нет связи с сервером управления Tailscale.";
    }
    $("ts-addr").hidden = !running || !(t.name || t.address);
    $("ts-addr").textContent = [t.name, t.address].filter(Boolean).join(" · ");

    $("ts-login").hidden = t.state !== "login";
    const auth = httpsLink(t.auth_url);
    $("ts-login-text").textContent = auth
      ? "Ссылка входа готова: откройте её здесь или наведите камеру телефона на QR-код."
      : t.login_pending ? "Жду ссылку входа от Tailscale…" : "";
    $("ts-login-text").hidden = !$("ts-login-text").textContent;
    $("ts-login-btn").hidden = Boolean(auth);
    setBusy($("ts-login-btn"), Boolean(t.login_pending && !auth));
    $("ts-auth").hidden = !auth;
    if (auth) $("ts-auth").href = auth;
    else $("ts-auth").removeAttribute("href");
    // У <svg> нет свойства hidden — только атрибут.
    const qrShown = Boolean(auth && t.auth_qr && t.auth_qr.length);
    $("ts-qr").toggleAttribute("hidden", !qrShown);
    if (qrShown) drawQr($("ts-qr"), t.auth_qr);

    $("ts-ssh-row").hidden = !running;
    $("ts-ssh").setAttribute("aria-checked", String(t.ssh === true));
    $("ts-ssh").disabled = t.ssh === null || t.ssh === undefined;
    $("ts-ssh-note").textContent = t.ssh === true
      ? `Вход — по учётной записи tailnet: ssh ПОЛЬЗОВАТЕЛЬ@${(t.name || "шлюз").split(".")[0]}. Кто и под каким пользователем — правила в консоли tailnet.`
      : t.ssh === false
        ? "Порт SSH в интернет не открывается: войти можно только с устройств вашего tailnet."
        : "Состояние SSH неизвестно: Tailscale не ответил.";

    const serve = t.serve || {};
    $("ts-serve-row").hidden = !running;
    $("ts-serve").setAttribute("aria-checked", String(Boolean(serve.on)));
    const url = httpsLink(serve.url);
    let note;
    if (!serve.on) note = "Панель откроется с устройств tailnet по https и порту 8443 — из интернета этот адрес недоступен.";
    else if (serve.pending) note = "Осталось разрешить HTTPS в tailnet: нажмите кнопку и подтвердите в консоли Tailscale.";
    else if (serve.live === false) note = "Tailscale сейчас не ведёт порт 8443 на панель — выключите и включите переключатель.";
    else note = "Открывается только на устройствах с включённым Tailscale.";
    $("ts-serve-note").textContent = note;
    $("ts-serve-url").hidden = !(serve.on && url && !serve.pending);
    $("ts-serve-url").textContent = url;
    if (url) $("ts-serve-url").href = url;
    const enable = httpsLink(serve.enable_url);
    $("ts-enable").hidden = !(serve.pending && enable);
    if (enable) $("ts-enable").href = enable;

    const funnel = t.funnel || {};
    $("ts-funnel-row").hidden = !running;
    $("ts-funnel").setAttribute("aria-checked", String(Boolean(funnel.on)));
    $("ts-funnel-note").textContent = !funnel.on
      ? "Адрес шлюза для приложения XGW на телефоне — из любой сети, без Tailscale на телефоне. Включается и кнопкой «Привязать телефон»."
      : funnel.pending ? "Осталось разрешить Funnel в tailnet: нажмите кнопку и подтвердите в консоли Tailscale."
        : funnel.live === false ? "Tailscale сейчас не ведёт адрес на шлюз — выключите и включите переключатель."
          : "Адрес открыт в интернет, но войти можно только с привязанного телефона (карточка «Телефоны»).";
    const funnelEnable = httpsLink(funnel.enable_url);
    $("ts-funnel-enable").hidden = !(funnel.pending && funnelEnable);
    if (funnelEnable) $("ts-funnel-enable").href = funnelEnable;

    const exit = t.exit || {};
    $("ts-exit-row").hidden = !running;
    $("ts-exit").setAttribute("aria-checked", String(exit.advertised === true));
    $("ts-exit").disabled = exit.advertised === null || exit.advertised === undefined;
    $("ts-exit-note").textContent = exit.advertised !== true
      ? "Телефон и ноутбук с Tailscale смогут выходить в интернет через шлюз и его VPN — без второго VPN на телефоне: Android держит один VPN, и это будет Tailscale."
      : exit.approved === false
        ? "Осталось одобрить один раз в консоли Tailscale: Machines → шлюз → Edit route settings → Use as exit node."
        : exit.approved === true
          ? "Выберите шлюз в Tailscale → Exit node. Для выхода в интернет действует правило устройства."
          : "Шлюз объявлен выходным узлом. Статус одобрения неизвестен.";
    const peers = t.peers || [];
    $("ts-peers-block").hidden = !running || !peers.length;
    fill($("ts-peers"), peers.map(peerRow));

    $("ts-route-row").hidden = t.state === "absent";
    $("ts-route").value = t.route === "vpn" ? "vpn" : "direct";
    $("ts-route-note").textContent = t.route === "vpn"
      ? "Через VPN, пока Xray отвечает; когда не отвечает или VPN заблокирован — напрямую, чтобы шлюз остался доступен."
      : "Напрямую, мимо VPN: так работают прямые соединения. Провайдер видит, что это Tailscale, но не содержимое.";

    const cgnat = t.cgnat || [];
    $("ts-k5").hidden = !cgnat.length || t.netfilter_off === true;
    $("ts-k5-text").textContent = `Провайдер выдаёт адреса из 100.64.0.0/10 (${cgnat.join(", ")}): фаервол Tailscale отбрасывает их пакеты, и сеть провайдера у шлюза может пропасть.`;
    $("ts-k6").hidden = t.override_dns !== true;
  }

  // Устройство tailnet: через шлюз — через Xray или напрямую (выходной узел).
  function peerRow(peer) {
    const title = el("div", { class: "row-title" }, el("span", { text: peer.name || peer.ip }));
    const presence = peer.online === true ? "в сети" : peer.online === false ? "не в сети" : "статус неизвестен";
    title.append(el("span", { class: "tag", text: presence, title: "Связь устройства с сервером управления Tailscale" }));
    const vpn = !peer.direct;
    const control = el("button", {
      class: "switch", type: "button", role: "switch", "aria-checked": String(vpn),
      "aria-label": `Через VPN для устройства tailnet ${peer.name || peer.ip}`,
      title: vpn ? "Выпускать это устройство напрямую, мимо VPN" : "Вернуть это устройство в VPN",
      onclick: () => {
        const body = { ip: peer.ip, name: peer.name, direct: vpn };
        if (!vpn) return act("tailscale/direct", body);
        confirmRemove(`Выпускать «${peer.name || peer.ip}» напрямую?`,
          "Когда это устройство выходит в интернет через шлюз, его трафик пойдёт мимо Xray, без защиты VPN.",
          () => act("tailscale/direct", body), "Напрямую");
      },
    });
    return el("li", {},
      el("div", { class: "row-main" }, title,
        el("div", { class: "row-sub mono", text: [peer.ip, peer.os].filter(Boolean).join(" · ") })),
      el("span", { class: peer.direct ? "tag warn" : "tag", text: peer.direct ? "Правило без VPN" : "Правило VPN" }),
      el("div", { class: "row-tools" }, control));
  }

  // Телефоны с приложением XGW: «Привязать телефон» → QR-код → камера приложения.
  let qrWasShown = false; // QR был на экране — привязку стоит показать сообщением

  function renderPhones(s) {
    const p = s.phones || { list: [], pairing: {} };
    const list = p.list || [];
    const pairing = p.pairing || {};
    $("phones-count").textContent = list.length ? String(list.length) : "";
    $("phones-text").textContent = p.available === false
      ? "API приложения не запущен — подробности в журнале XGW."
      : list.length
        ? "Приложение XGW на этих телефонах управляет шлюзом из любой сети и берёт у него серверы для VPN телефона."
        : "Поставьте на телефон приложение XGW, нажмите «Привязать телефон» и наведите камеру приложения на QR-код. Больше ничего вводить не нужно.";
    const qrShown = Boolean(pairing.qr && pairing.qr.length);
    const waiting = Boolean(p.waiting);
    $("phones-pair").hidden = !(qrShown || waiting);
    $("phones-qr").toggleAttribute("hidden", !qrShown);
    if (qrShown) drawQr($("phones-qr"), pairing.qr);
    $("phones-pair-text").textContent = waiting
      ? "Осталось разрешить Funnel в tailnet: нажмите кнопку и подтвердите в консоли Tailscale — QR-код появится сам."
      : "Откройте приложение XGW на телефоне и наведите камеру на этот код.";
    $("phones-until").textContent = qrShown && pairing.until ? `Код действует до ${clock(pairing.until)} и подходит один раз.` : "";
    const enable = httpsLink(p.enable_url);
    $("phones-enable").hidden = !(waiting && enable);
    if (enable) $("phones-enable").href = enable;
    $("phones-add").hidden = qrShown || waiting || p.available === false;
    if (pairing.paired && qrWasShown && !qrShown) toast(`Телефон «${pairing.paired}» привязан`, []);
    qrWasShown = qrShown;
    fill($("phones"), list.map((phone) => el("li", {},
      el("div", { class: "row-main" },
        el("div", { class: "row-title" }, el("span", { text: phone.name })),
        el("div", { class: "row-sub", text: `привязан ${stamp(phone.paired, s.now)}`
          + (phone.seen ? ` · на связи ${ago(phone.seen, s.now)}` : " · ещё не заходил") })),
      el("div", { class: "row-actions" },
        iconButton("edit", `Переименовать ${phone.name}`, () => {
          const name = window.prompt("Имя телефона", phone.name);
          if (name && name.trim() && name.trim() !== phone.name) act("phones/rename", { id: phone.id, name: name.trim() });
        }),
        iconButton("remove", `Отвязать ${phone.name}`, () => confirmRemove(
          `Отвязать «${phone.name}»?`,
          "Приложение на этом телефоне больше не сможет управлять шлюзом и получать серверы. VPN телефона продолжит работать на последних полученных серверах.",
          () => act("phones/revoke", { id: phone.id }), "Отвязать"))))),
    "");
  }

  // Ядра Xray и sing-box: новый выпуск на GitHub ставится кнопкой, шлюз проверяет его и при
  // сбое сам возвращает прежний; прежний лежит рядом — для кнопки «Вернуть …».
  function renderCores(s) {
    const checking = Boolean(s.busy?.cores);
    draw("cores", [s.cores, checking, Math.floor(s.now / 60)], () => renderCoreCard(s, checking));
    setBusy($("cores-check"), checking);
  }

  function renderCoreCard(s, checking) {
    const c = s.cores || { rows: [] };
    const rows = c.rows || [];
    $("cores-card").hidden = !rows.length;
    const job = c.job || null;
    const running = Boolean(c.active);
    // «sing-box» пишется со строчной и в начале фразы.
    const sentence = (value) => (value.startsWith("sing-box") ? value : capital(value));
    let text = "";
    let bad = false;
    if (running && c.queued) {
      text = "Задание ждёт запуска службы";
    } else if (running) {
      text = job && job.state === "running" && job.stage ? sentence(job.stage) + "…" : "Ядро сейчас обновляется — подождите…";
    } else if (job && job.finished && s.now - job.finished < 86400) {
      text = sentence(job.text || "");
      bad = job.state === "failed";
    }
    $("cores-job").textContent = text;
    $("cores-job").hidden = !text;
    $("cores-job").className = bad ? "note bad" : "note";
    $("cores-job").setAttribute("role", bad ? "alert" : "status");
    const blocked = running || checking;
    fill($("cores"), rows.map((row) => coreRow(row, s, blocked)), "");
    const checked = c.checked
      ? `Выпуски на GitHub проверены ${stamp(c.checked, s.now)}` + (c.error ? ` — не всё удалось: ${c.error}` : "") + ". Шлюз проверяет их раз в сутки."
      : "Выпуски на GitHub ещё не проверялись — шлюз проверяет их раз в сутки.";
    $("cores-checked").textContent = checking ? "Проверяю выпуски на GitHub…" : checked;
    $("cores-check").disabled = blocked;
  }

  function coreChange(name, body) {
    if (state?.cores?.active || state?.busy?.cores) {
      toast("Дождитесь окончания операции с ядрами и повторите команду", [], true);
      return;
    }
    return act(name, body);
  }

  function coreRow(row, s, blocked) {
    const title = el("div", { class: "row-title" }, el("span", { text: row.title }));
    if (row.withdrawn) title.append(el("span", { class: "tag rec", text: "убрана с GitHub" }));
    if (row.watch_until) title.append(el("span", { class: "tag warn", text: `наблюдение до ${stamp(row.watch_until, s.now)}` }));
    const origin = !row.installed ? "не установлен"
      : row.accepted ? `${row.installed} · обновлён из панели и проверен шлюзом`
        : row.installed === row.baseline ? `${row.installed} · проверен разработчиком XGW`
          : `${row.installed} · XGW проверен на ${row.baseline}`;
    const main = el("div", { class: "row-main" }, title, el("div", { class: "row-sub", text: origin }));
    const latest = row.latest;
    if (latest) {
      const published = Date.parse(latest.published || "");
      main.append(el("div", { class: "row-sub", text: `На GitHub есть ${latest.version}`
        + (latest.prerelease ? " (предварительный выпуск)" : "")
        + (Number.isFinite(published) ? ` от ${day(published / 1000)}` : "") }));
    }
    if (row.withdrawn) main.append(el("div", { class: "row-error", text: "Разработчики убрали эту версию с GitHub — так бывает, когда в ней находят опасную ошибку. Обновите ядро." }));
    const rejected = row.rejected;
    if (rejected && rejected.version && rejected.version !== row.installed) {
      main.append(el("div", { class: "row-error", text: rejected.kind === "rollback"
        ? `${rejected.version} убран: ${rejected.reason}`
        : `${rejected.version} не прошёл проверку на этом шлюзе: ${rejected.reason}` }));
    }
    if (row.watch_until && row.previous) {
      main.append(el("div", { class: "row-sub", text: `Если ядро перестанет отвечать, шлюз сам вернёт ${row.previous}.` }));
    }
    const tools = el("div", { class: "row-actions" });
    if (latest) {
      const again = rejected && rejected.version === latest.version && rejected.kind !== "rollback";
      tools.append(el("button", {
        class: "btn primary small-btn", type: "button", disabled: blocked,
        text: again ? "Попробовать снова" : `Обновить до ${latest.version}`,
        onclick: () => confirmRemove(
          `Обновить ${row.title} до ${latest.version}?`,
          `Шлюз скачает ${row.title} ${latest.version} с GitHub, сверит SHA-256 и проверит его на рабочем конфиге. На несколько секунд соединения оборвутся. Если новое ядро не запустится или запрос в интернет через серверы не пройдёт, шлюз сам вернёт ${row.installed}. Ещё сутки он следит за ядром.`,
          () => coreChange("cores/update", { core: row.core, version: latest.version }), "Обновить", "primary"),
      }));
    }
    if (row.previous) {
      tools.append(el("button", {
        class: "btn ghost small-btn", type: "button", disabled: blocked,
        text: `Вернуть ${row.previous}`,
        onclick: () => confirmRemove(
          `Вернуть ${row.title} ${row.previous}?`,
          `Шлюз поставит прежнюю версию ${row.previous} вместо ${row.installed} и перезапустит ядро — на несколько секунд соединения оборвутся.`,
          () => coreChange("cores/rollback", { core: row.core, version: row.previous }), "Вернуть", "primary"),
      }));
    }
    return el("li", { class: "core-row", "data-core": row.core }, main, tools);
  }

  // Проверка сети (кнопка «Проверить сеть»): размер пакетов до сервера, UDP напрямую и через
  // VPN, утечки DNS и IPv6, чужие правила фаервола. Демон сам её не запускает.
  const CHECK_LEVELS = { OK: ["on", "в порядке"], WARN: ["warn", "внимание"], FAIL: ["rec", "ошибка"] };

  // Бесплатный пул (docs/FREEPOOL-PLAN.md, веха М1): наблюдение — трафик идёт через подписку.
  const POOL_SOURCES = {
    vpngate: "VPN Gate", vpnbook: "VPNBook",
    igareck: "GitHub igareck (проверены в России)", mahdibland: "GitHub mahdibland",
  };
  const POOL_STATUS = {
    SUCCESS: "ок", PARTIAL: "частично", UNAVAILABLE: "недоступен", RATE_LIMITED: "просит реже",
    SCHEMA_CHANGED: "формат изменился", DISABLED: "выключен",
    RESOURCE_LIMIT: "слишком большой ответ",
  };

  // Устройства через бесплатные серверы (М2б.1) — строка над списком серверов пула.
  function poolFlowText(flow, devices) {
    if (!flow) return "";
    const names = flow.all ? "весь дом" : (flow.devices || []).map((ip) => {
      const found = (devices || []).find((device) => device.ip === ip);
      return found && found.name ? found.name : ip;
    }).join(", ");
    if (flow.closed) {
      const back = flow.all ? "Вернуть подписку — «Вернуть режим подписок»." : "Вернуть на подписку — «Сервер: авто» в списке устройств.";
      const reason = poolRegionExpired(flow) ? poolExpiryText
        : flow.members ? "все серверы пула молчат" : "допущенных серверов нет";
      return `Через бесплатные серверы: ${names} — закрыто: ${reason}. ${back}`;
    }
    const rate = positive(flow.mbps) ? `, ${mbps(flow.mbps)}` : "";
    const delay = positive(flow.delay_ms) ? `, задержка ${flow.delay_ms} мс` : "";
    return `Через бесплатные серверы: ${names} — сервер «${flow.server || "?"}»${flow.country ? ` (${flow.country})` : ""}${rate}${delay}. Живых ${flow.alive || 0} из ${flow.members || 0}.`;
  }

  function poolSelection(s) {
    const { mode, summary } = s?.free_pool || {};
    if (!mode || mode === "off" || !summary) return null;
    const region = summary.region || "";
    return { mode, region, key: JSON.stringify([mode, region, summary.computed_at || 0]) };
  }

  function poolMatches(data, selection) {
    return data?.mode === selection.mode && (!selection.region || data.region === selection.region);
  }

  function renderPoolStatus(selection) {
    let text = "";
    if (selection) {
      if (poolErrorKey === selection.key) {
        text = poolList
          ? "Не удалось обновить список. Показаны предыдущие данные."
          : "Не удалось загрузить список. Панель повторит запрос.";
      } else if (!poolList) {
        text = "Загружаю список серверов…";
      } else if (!poolList.servers.length) {
        text = "Источники ещё не дали серверов: их списки шлюз получает через подписку при опросе.";
      }
    }
    const status = $("pool-empty");
    status.hidden = !text;
    if (status.textContent !== text) status.textContent = text;
  }

  // Строки серверов пула — только пока открыта вкладка; заново — при смене сводки или режима.
  function wantPool(s) {
    const selection = poolSelection(s);
    if (!selection || (poolList && !poolMatches(poolList, selection))) {
      poolList = null;
      poolAt = null;
    }
    if (poolErrorKey !== selection?.key) poolErrorKey = null;
    renderPoolStatus(selection);
    if (!selection || gone || document.hidden || tab !== "pool" || poolLoading
        || selection.key === poolAt) return;
    loadPool(selection);
  }

  async function loadPool(selection) {
    poolLoading = true;
    const request = new AbortController();
    const timeout = setTimeout(() => request.abort(), READ_TIMEOUT_MS);
    let data;
    try {
      const response = await fetch("/api/pool", {
        cache: "no-store", credentials: "same-origin", signal: request.signal,
      });
      if (response.status === 401) {
        if (!gone) location.reload();
        return;
      }
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      data = await response.json();
    } catch {
      // Повторить при следующем опросе состояния или сразу после смены сводки.
    } finally {
      clearTimeout(timeout);
      poolLoading = false;
    }
    const current = poolSelection(state);
    if (gone || !current) return;
    if (selection.key !== current.key) {
      wantPool(state);
      return;
    }
    if (!poolMatches(data, current) || !Array.isArray(data.servers)) {
      poolErrorKey = current.key;
      renderPoolStatus(current);
      return;
    }
    poolErrorKey = null;
    poolList = data;
    poolAt = current.key;
    render();
  }

  function setTabStop(name) {
    for (const key of SERVER_TABS) $(`tab-${key}`).tabIndex = key === name ? 0 : -1;
  }

  function showTab(name) {
    tab = name;
    try {
      localStorage.setItem(TAB_KEY, name);
    } catch (error) { /* не запомнилось — в следующий раз откроется «Подписки» */ }
    for (const key of SERVER_TABS) {
      $(`tab-${key}`).setAttribute("aria-selected", String(key === name));
    }
    setTabStop(name);
    $("servers-card").hidden = name !== "subs";
    $("pool-card").hidden = name !== "pool";
    if (state) render();
  }

  const POOL_PROTOCOLS = {
    vless: "VLESS", vmess: "VMess", trojan: "Trojan", shadowsocks: "Shadowsocks",
    hysteria2: "Hysteria2", tuic: "TUIC", anytls: "AnyTLS", sstp: "SSTP",
  };
  const POOL_BACKENDS = {
    xray: "Сервер ведёт Xray",
    "sing-box": "Протокол умеет только второе ядро — sing-box",
    sstp: "Туннель SSTP (VPN Gate): шлюз подключается к нему в изолированной службе",
  };
  // Итог проверки шлюза: как у запасных серверов подписки, плюс свои у туннелей SSTP.
  const POOL_VERDICTS = {
    ...VERDICTS,
    REACHABLE: ["warn", "адрес открыт"],
    CLOSED: ["bad", "адрес закрыт"],
    UNTESTED: ["none", "не проверить"],
  };
  function poolVerdict(row) {
    if (!row.verdict) return ["none", "не проверялся"];
    return POOL_VERDICTS[row.verdict] || ["bad", row.backend === "sstp" ? "отказ туннеля" : "отказ"];
  }
  const poolWorks = (row) => row.verdict === "OK" || row.verdict === "SLOW";
  const POOL_FRESH_S = 3 * 3600; // freepool.traffic.FRESH, как в каталоге Qt
  const positive = (value) => Number.isFinite(value) && value > 0;
  const recent = (at, now, limit) => positive(at) && positive(now) && at <= now && now - at <= limit;

  function poolItem(row, flow) {
    const live = flow?.servers?.find((item) => item.id && row.id?.startsWith(item.id)) || null;
    return { row, live, current: Boolean(live?.tag && !flow.closed && live.tag === flow.tag) };
  }

  // Ответ на пробу не меняет допуск, ручной выбор и маршруты. Не сортируем
  // и не строим DOM для тысяч непроверенных строк, пока не запрошены «Все».
  function poolReplies(s, rows) {
    const flow = poolFlow(s);
    const fresh = recent(s.updated, s.now, STALE_S);
    const replies = [];
    for (const row of rows) {
      const measured = poolWorks(row) && positive(row.delay_ms) && recent(row.checked_at, s.now, POOL_FRESH_S);
      if (!measured && !flow?.servers?.length) continue;
      const item = poolItem(row, flow);
      if (item.live && item.live.alive !== true) continue;
      if (fresh && positive(item.live?.delay_ms)) {
        replies.push({ ...item, reply: item.live.delay_ms });
      } else if (measured) {
        replies.push({ row, live: fresh ? item.live : null, current: fresh && item.current, reply: row.delay_ms });
      }
    }
    return replies;
  }

  function drawPool(s) {
    const rows = tab === "pool" && poolList ? poolList.servers : [];
    const replies = poolReplies(s, rows);
    // Срок пробы может закончиться между обновлениями одной и той же сводки.
    const key = [s.free_pool, poolAt, tab, poolRepliesOnly, Math.floor(s.now / 60),
      replies.map((item) => [item.row.id, item.reply, Boolean(item.live)])];
    draw("pool", key, () => renderPool(s, replies));
  }

  // Порядок строк: через какой идут устройства, остальные в работе, допущенные, рабочие,
  // прочие проверенные; внутри — по задержке, затем свежие проверки первыми.
  function poolRank(item) {
    if (item.current) return 0;
    if (item.live) return 1;
    if (!item.row.why) return 2;
    if (poolWorks(item.row)) return 3;
    return item.row.checked_at ? 4 : 5;
  }
  const poolOrder = (a, b) => poolRank(a) - poolRank(b)
    || (a.row.delay_ms ?? 1e9) - (b.row.delay_ms ?? 1e9)
    || (b.row.checked_at || 0) - (a.row.checked_at || 0);

  function poolValue(item, s) {
    const { row, live } = item;
    if (live) {
      if (!live.alive) {
        return el("span", { class: "delay bad", text: "нет ответа", title: "Сервер в работе у устройств, но пробы ядра Xray не проходит" });
      }
      if (positive(live.delay_ms)) {
        return el("span", { class: `delay ${delayTone(live.delay_ms)}`, text: `${live.delay_ms} мс`, title: "Задержка по пробам ядра Xray: сервер в работе у устройств" });
      }
      if (!item.reply) return el("span", { class: "delay none", text: "жив" });
    }
    const [tone, text] = poolVerdict(row);
    if (positive(row.delay_ms)) {
      return el("span", {
        class: `delay ${delayTone(row.delay_ms)}`, text: `${row.delay_ms} мс`,
        title: `Время пробы целиком при проверке ${stamp(row.checked_at, s.now)}: ${text}`,
      });
    }
    return el("span", { class: `delay ${tone}`, text });
  }

  // Скорость сервера в работе у устройств — по замеру шлюза, как у серверов подписки; замер при
  // занятом канале бледнее.
  function poolSpeed(item, s) {
    const live = item.live;
    if (!positive(live?.mbps)) return null;
    const busy = Boolean(live.speed_busy);
    return el("span", {
      class: `speed${busy ? " old" : ""}`, text: mbps(live.mbps),
      title: `Скорость по замеру ${stamp(live.speed_at, s.now)}`
        + (busy ? " — канал был занят, цифра может быть занижена" : ""),
    });
  }

  function poolNote(item, s) {
    const row = item.row;
    const failed = Boolean(row.checked_at) && !poolWorks(row);
    const parts = [];
    if (item.reply) parts.push(POOL_SOURCES[row.source] || row.source);
    if (item.current) parts.push("через него сейчас идут устройства");
    else if (item.live) parts.push("в работе у устройств: подхватит трафик, если текущий перестанет отвечать");
    else if (!row.why) parts.push("допущен к трафику устройств");
    else if (!failed) parts.push(row.why);
    if (row.checked_at) {
      let checked = `проверен ${stamp(row.checked_at, s.now)}`;
      if (failed) {
        const code = POOL_VERDICTS[row.verdict] ? "" : ` (${row.verdict})`;
        checked += ` — ${poolVerdict(row)[1]}${code}${row.error ? `: ${row.error}` : ""}`;
      }
      parts.push(checked);
      if (row.tunnel_up) parts.push(`туннель поднялся${row.connect_s ? ` за ${decimal(row.connect_s)} с` : ""}`);
      parts.push(row.next_at > s.now ? `перепроверка не раньше ${stamp(row.next_at, s.now)}` : "ждёт перепроверки");
    }
    return parts.join(" · ");
  }

  function poolRow(item, s) {
    const { row, live } = item;
    const title = el("div", { class: "row-title" }, el("span", { text: row.name, title: row.name }));
    const pinned = row.id === ((s.free_pool || {}).pin || "");
    if (pinned) {
      title.append(el("span", (poolFlow(s) || {}).manual === "down"
        ? { class: "tag warn", text: "выбран · не отвечает", title: "Выбран вручную, но молчит или ещё не в балансировщике: пока трафик ведёт выбранный шлюзом" }
        : { class: "tag on", text: "выбран вручную", title: "Трафик бесплатного пула идёт через этот сервер, пока он отвечает" }));
    }
    if (item.current) {
      title.append(el("span", { class: "tag on", text: "сейчас через", title: "Устройства, пущенные через бесплатные серверы, идут через этот сервер" }));
    } else if (live) {
      title.append(el("span", { class: "tag on", text: "в работе", title: "В балансировщике бесплатных серверов для устройств" }));
    } else if (!row.why) {
      title.append(el("span", { class: "tag", text: "допущен", title: "Подходит для трафика устройств: свежая проверка шлюза прошла, выход — в регионе пула" }));
    }
    const protocol = POOL_PROTOCOLS[row.protocol] || row.protocol;
    title.append(el("span", {
      class: "tag", text: row.backend === "sing-box" ? `${protocol} · sing-box` : protocol,
      title: POOL_BACKENDS[row.backend] || "",
    }));
    if (row.country) {
      title.append(el("span", {
        class: "tag", text: row.egress ? row.country : `${row.country} по каталогу`,
        title: row.egress ? "Страна выхода — по проверке шлюза" : "Страна по каталогу источника: выход шлюз ещё не проверил",
      }));
    }
    const verdictTone = poolVerdict(row)[0];
    const tone = live ? (live.alive ? "ok" : "bad") : verdictTone === "none" ? "" : verdictTone;
    const classes = ["server"];
    if (item.current || pinned) classes.push("selected");
    if (!row.checked_at && !item.reply) classes.push("off");
    return el("li", { class: classes.join(" ") },
      el("span", { class: `dot ${tone}` }),
      title,
      el("div", { class: "values" }, poolSpeed(item, s), poolValue(item, s)),
      el("div", { class: "row-sub", text: poolNote(item, s) }),
      el("div", { class: "row-tools" }, poolChoose(row, s, pinned)));
  }

  // Ручной выбор сервера пула (п. 272), как «Выбрать» у серверов подписок: трафик пула — через
  // него, пока он отвечает; молчит — через выбранный шлюзом. Выбрать можно только допущенный.
  function poolChoose(row, s, pinned) {
    const flow = poolFlow(s);
    if (pinned) {
      return el("button", {
        class: "btn small-btn choose", type: "button", text: "Автовыбор",
        "data-list-action": JSON.stringify([row.id, "unpin"]),
        title: "Сервер бесплатного пула снова выбирает шлюз",
        onclick: (event) => act("freepool/pin", { id: "" }, event.currentTarget),
      });
    }
    if (row.why || !flow) return null;
    return el("button", {
      class: "btn small-btn choose", type: "button", text: "Выбрать",
      "data-list-action": JSON.stringify([row.id, "pin"]),
      title: `Трафик бесплатного пула — через «${row.name}», пока он отвечает`,
      "aria-label": `Выбрать ${row.name}`,
      onclick: (event) => act("freepool/pin", { id: row.id }, event.currentTarget),
    });
  }

  // Блок источника живёт между перерисовками — раскрытые списки не схлопываются.
  function poolGroupNode(source) {
    let node = poolGroups.get(source);
    if (!node) {
      node = el("details", { class: "group", open: true },
        el("summary", {}, el("span", { class: "group-name" }), el("span", { class: "tag" }),
          el("span", { class: "group-count muted small" })),
        el("div", { class: "row-sub group-note" }));
      node.list = el("ul", { class: "list servers" });
      node.deadList = el("ul", { class: "list servers" });
      node.dead = el("details", { class: "pool-more" }, el("summary"), node.deadList);
      node.moreList = el("ul", { class: "list servers" });
      node.more = el("details", { class: "pool-more" }, el("summary"), node.moreList);
      node.append(node.list, node.dead, node.more);
      poolGroups.set(source, node);
    }
    return node;
  }

  function renderPoolGroups(s, sum, replies) {
    const list = $("pool-groups");
    const previous = focusedListItem(list);
    $("pool-filter").hidden = !sum || !poolList;
    if (!sum || !poolList) {
      poolGroups.clear();
      list.replaceChildren();
      restoreListFocus(list, previous, tab === "pool" && $("tab-pool"));
      return;
    }
    const rows = poolList.servers;
    $("pool-replies").textContent = `Отвечают (${replies.length})`;
    $("pool-all").textContent = `Все (${rows.length})`;
    $("pool-replies").setAttribute("aria-pressed", String(poolRepliesOnly));
    $("pool-all").setAttribute("aria-pressed", String(!poolRepliesOnly));
    if (poolRepliesOnly) {
      poolGroups.clear();
      const servers = el("ul", { class: "list servers" });
      replies.sort((a, b) => a.reply - b.reply || (b.row.checked_at || 0) - (a.row.checked_at || 0));
      fill(servers, replies.map((item) => poolRow(item, s)), rows.length
        ? "Свежих замеров задержки пока нет. Полный каталог доступен по кнопке «Все»." : "");
      list.replaceChildren(servers);
      const pin = s.free_pool.pin;
      if (pin && !replies.some((item) => item.row.id === pin)) {
        list.append(el("div", { class: "note" }, "Для выбранного вручную сервера нет свежего замера. ",
          poolChoose({ id: pin }, s, true)));
      }
      restoreListFocus(list, previous, $("tab-pool"));
      return;
    }
    // В полном каталоге сохраняем группы источников и их раскрытие при опросе.
    const flow = sum.traffic || null;
    const known = sum.sources || [];
    const sources = known.map((src) => src.id);
    for (const row of rows) if (!sources.includes(row.source)) sources.push(row.source);
    const nodes = [];
    for (const source of sources) {
      const src = known.find((item) => item.id === source) || {};
      const items = rows.filter((row) => row.source === source)
        .map((row) => poolItem(row, flow)).sort(poolOrder);
      const checked = items.filter((item) => item.row.checked_at);
      const waiting = items.filter((item) => !item.row.checked_at);
      // Не прошедшие проверку — свёрнуты (отзыв заказчика к вкладке, 30.10: сотни «тайм-аутов»
      // вокруг одного живого); на виду — в работе, допущенные и рабочие (poolRank до 3).
      const shown = checked.filter((item) => poolRank(item) <= 3);
      const dead = checked.filter((item) => poolRank(item) > 3);
      const node = poolGroupNode(source);
      node.querySelector(".group-name").textContent = POOL_SOURCES[source] || source;
      const tag = node.querySelector("summary > .tag");
      tag.hidden = !src.status || src.status === "—"; // «—» — источник ещё не опрашивался
      // Цвета — как у «Проверки сети» (CHECK_LEVELS): классов tag.ok и tag.bad в app.css нет.
      tag.className = `tag ${src.status === "SUCCESS" ? "on" : src.status === "PARTIAL" ? "warn" : "rec"}`;
      tag.textContent = POOL_STATUS[src.status] || src.status || "";
      node.querySelector(".group-count").textContent = items.length
        ? `допущено ${items.filter((item) => !item.row.why).length} · проверено ${checked.length} из ${items.length}`
        : "серверов нет";
      node.querySelector(".group-note").textContent = (src.retrieved_at ? `Список от ${stamp(src.retrieved_at, s.now)}` : "Списка ещё нет")
        + (src.stale ? " · список устарел" : "") + (src.detail ? ` · ${src.detail}` : "");
      fill(node.list, shown.map((item) => poolRow(item, s)),
        !items.length ? "" : checked.length ? "Рабочих серверов у этого источника сейчас нет." : "Проверенных серверов этого источника пока нет.");
      node.dead.hidden = !dead.length;
      node.dead.querySelector("summary").textContent = `Не прошли проверку — ${dead.length}: шлюз перепроверит их позже`;
      fill(node.deadList, dead.map((item) => poolRow(item, s)));
      node.more.hidden = !waiting.length;
      node.more.querySelector("summary").textContent = `Ещё не проверялись — ${waiting.length}: шлюз проверяет их по очереди`;
      fill(node.moreList, waiting.map((item) => poolRow(item, s)));
      nodes.push(node);
    }
    for (const source of [...poolGroups.keys()]) if (!sources.includes(source)) poolGroups.delete(source);
    list.replaceChildren(...nodes);
    restoreListFocus(list, previous, tab === "pool" && $("tab-pool"));
  }

  function renderPool(s, replies) {
    const pool = s.free_pool || { mode: "off" };
    const on = pool.mode !== "off";
    const sum = on ? pool.summary || null : null;
    const house = pool.mode === "on";
    // Наблюдение: «Весь дом через бесплатные» и «Выключить»; весь дом — «Вернуть режим
    // подписок» (наблюдение продолжается); выключен — «Включить наблюдение».
    $("pool-toggle").hidden = house;
    $("pool-toggle").textContent = on ? "Выключить" : "Включить наблюдение";
    $("pool-house").hidden = !on;
    $("pool-house").textContent = house ? "Вернуть режим подписок" : "Весь дом через бесплатные";
    $("pool-house").className = house ? "btn ghost" : "btn primary";
    $("pool-refresh").hidden = !on;
    $("carrier-note").hidden = !house;
    $("carrier-note").textContent = house
      ? "Весь дом идёт через бесплатные серверы: серверы подписки несут только каналы шлюза — списки бесплатных серверов, подписки, обновления. Плановых замеров их скорости в этом режиме нет. Трафик устройств — на вкладке «Бесплатные серверы»."
      : "";
    $("pool-count").textContent = sum && sum.found ? String(sum.found) : "";
    const flow = sum ? sum.traffic || null : null;
    $("pool-flow").hidden = !flow;
    $("pool-flow").textContent = plain(poolFlowText(flow, s.devices));
    if (!sum) {
      $("pool-text").textContent = on
        ? "Наблюдение включено: первый опрос источников — в ближайшую минуту."
        : "Альтернативный режим: бесплатные серверы (списки GitHub, VPN Gate, VPNBook) вместо подписки. Наблюдение собирает их списки через подписку и проверяет серверы, а трафик идёт как прежде — через подписку. Включите его — и здесь появятся серверы по источникам: страна, протокол, итог проверки шлюза и задержка, как у серверов подписок.";
      renderPoolGroups(s, null);
      return;
    }
    const regionsText = Object.entries(sum.by_region || {}).map(([name, count]) => `${name} ${count}`).join(", ");
    const failures = Object.entries(sum.tunnel_failures || {}).map(([code, count]) => `${code} ${count}`).join(", ");
    // Туннели — серверы SSTP VPN Gate (веха М2в; до неё — OpenVPN).
    const tunnels = sum.tunnel_backend
      ? `SSTP (VPN Gate) — ${sum.sstp || 0} (туннелем не проверить: ${sum.tunnel_backend}; адрес открыт — ${sum.reachable_tunnel || 0}, закрыт — ${sum.closed})`
      : `SSTP (VPN Gate) — ${sum.sstp || 0}, туннелем за сутки: попыток ${sum.tunnel_attempts || 0}, поднялось ${sum.tunnels_up || 0}${failures ? ` (отказы: ${failures})` : ""}, подключений за час ${sum.handshakes_hour || 0}${sum.handshakes_free_at ? `; суточный предел ${sum.handshakes_day_limit} подключений занят — новые проверки туннелем после ${day(sum.handshakes_free_at)} ${clock(sum.handshakes_free_at)}` : ""}`;
    $("pool-text").textContent = `${house ? "Весь дом через бесплатные серверы" : "Наблюдение"} (регион ${sum.region}): найдено ${sum.found}: из списков GitHub — ${sum.lists || 0}, ключей Outline — ${sum.outline ?? sum.supported_now}, ${tunnels}. Проверено ${sum.checked}, пригодно ${sum.ready}${regionsText ? ` (${regionsText})` : ""}. Трафик проверок за сутки — ${sum.spent_mb} из ${sum.budget_mb} МБ; серверы списков GitHub — ${sum.lists_spent_mb || 0} МБ, без предела.`;
    if (tab === "pool") renderPoolGroups(s, sum, replies);
  }

  // --- расход трафика (usage.py) ----------------------------------------------

  function wantUsage(force = false) {
    if (gone || document.hidden || usageLoading) return;
    const interval = usageError ? USAGE_RETRY_MS : USAGE_REFRESH_MS;
    if (!force && usageAt !== null && performance.now() - usageAt < interval) return;
    if (usageAt === null) renderUsage();
    loadUsage(usageDays, usageSelectionVersion);
  }

  function usageAmount(value) {
    return Number.isFinite(value) && value >= 0;
  }

  function usageCounters(item) {
    return usageAmount(item?.up) && usageAmount(item?.down) && Number.isFinite(item.up + item.down);
  }

  function validUsageReport(data, days) {
    if (data?.days !== Number(days) || typeof data.since !== "string"
        || !Array.isArray(data.devices) || !Array.isArray(data.subscriptions)) return false;
    const subscriptions = data.subscriptions.every((item) => {
      if (!usageCounters(item)) return false;
      const quota = item.quota;
      if (quota == null) return true;
      const expiry = quota.expire;
      return usageAmount(item.billed) && usageAmount(quota.used) && usageAmount(quota.total)
        && (expiry == null || (usageAmount(expiry) && Number.isFinite(new Date(expiry * 1000).getTime())));
    });
    return data.devices.every(usageCounters) && subscriptions
      && [data.pool, data.direct].every((item) => item == null || usageCounters(item))
      && (data.wan == null || (usageCounters(data.wan) && usageCounters(data.gateway)));
  }

  async function loadUsage(days, selectionVersion) {
    usageLoading = true;
    const request = new AbortController();
    const timeout = setTimeout(() => request.abort(), READ_TIMEOUT_MS);
    let data;
    let error = "";
    try {
      const response = await fetch(`/api/traffic?days=${days}`, {
        cache: "no-store", credentials: "same-origin", signal: request.signal,
      });
      if (response.status === 401) {
        if (!gone) location.reload();
        return;
      }
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      data = await response.json();
      if (typeof data?.error === "string" && data.error) {
        error = data.error;
      } else if (!validUsageReport(data, days)) {
        error = "панель вернула неполный отчёт";
      }
    } catch {
      error = "не удалось получить отчёт";
    } finally {
      clearTimeout(timeout);
      usageLoading = false;
    }
    if (gone) return;
    if (selectionVersion !== usageSelectionVersion) {
      wantUsage();
      return;
    }
    usageAt = performance.now();
    usageError = error;
    if (!error) usage = data;
    renderUsage();
  }

  // Байты по-русски, как в `xgw traffic`: 850 КБ, 12,4 МБ, 3,1 ГБ.
  function bytes(value) {
    if (value < 1e6) return `${Math.max(0, Math.round(value / 1e3))} КБ`;
    const [number, unit] = value < 1e9 ? [value / 1e6, "МБ"] : [value / 1e9, "ГБ"];
    return `${number >= 100 ? Math.round(number) : decimal(number)} ${unit}`;
  }

  // Строка расхода: имя, метка, «↓ получено · ↑ отправлено» и полоса — доля от самой большой
  // строки списка.
  function usageRow(name, tag, item, max, extra = "") {
    const total = item.up + item.down;
    const bar = el("span", {});
    bar.style.width = `${max ? Math.max(1, Math.round((total / max) * 100)) : 0}%`;
    const title = el("div", { class: "row-title" }, el("span", { text: name, title: name }));
    if (tag) title.append(el("span", { class: "tag", text: tag }));
    return el("li", {}, el("div", { class: "row-main" }, title,
      el("div", { class: "row-sub", text: `↓ ${bytes(item.down)} · ↑ ${bytes(item.up)}${extra}` }),
      el("span", { class: "usage-bar" }, bar)));
  }

  function renderUsage() {
    for (const node of document.querySelectorAll(".usage-period")) {
      node.setAttribute("aria-pressed", String(node.dataset.days === usageDays));
    }
    if (!usage) {
      $("usage-text").textContent = usageError ? `Не получилось: ${usageError}.` : "Загружаю отчёт…";
      $("usage-devices").replaceChildren();
      $("usage-subs").replaceChildren();
      return;
    }
    const period = usage.days === 1 ? "Сегодня" : `За ${usage.days} дней, с ${usage.since.split("-").reverse().join(".")}`;
    const failed = usageError ? ` Последние полученные данные. Не получилось: ${usageError}.` : "";
    $("usage-text").textContent = `${period}: ↓ получено, ↑ отправлено. Устройства — по счётчикам шлюза: всё, что устройство получило и отправило, через VPN и напрямую. Подписки — трафик через их серверы; «учтено подпиской» — с множителями серверов (x10 — вдесятеро), как считает провайдер.${failed}`;
    const devices = usage.devices || [];
    const deviceMax = Math.max(0, ...devices.map((item) => item.up + item.down));
    fill($("usage-devices"), devices.map((item) => usageRow(item.name || "Без имени", item.ip, item, deviceMax)),
      "Данных пока нет: шлюз записывает расход раз в минуту.");
    const rows = (usage.subscriptions || []).map((item) => [sourceName(item.name), "подписка", item, item.quota
      ? ` · учтено подпиской ≈ ${bytes(item.billed)} · по данным подписки ${bytes(item.quota.used)} из ${bytes(item.quota.total)}${item.quota.expire ? `, до ${day(item.quota.expire)}` : ""}`
      : ""]);
    const pool = usage.pool || { up: 0, down: 0 };
    if (pool.up || pool.down) rows.push(["Бесплатные серверы", "", pool, ""]);
    rows.push(["Напрямую (мимо VPN)", "", usage.direct || { up: 0, down: 0 }, ""]);
    if (usage.wan) {
      rows.push(["Всего через провайдера (WAN)", "", usage.wan, " · вместе со служебным трафиком VPN"]);
      rows.push(["Шлюз и служебное", "", usage.gateway, " · WAN минус устройства: сам шлюз, проверки серверов, обновления"]);
    }
    const subMax = Math.max(0, ...rows.map(([, , item]) => item.up + item.down));
    fill($("usage-subs"), rows.map(([name, tag, item, extra]) => usageRow(name, tag, item, subMax, extra)), "Данных пока нет.");
  }

  function renderNetcheck(s) {
    const n = s.netcheck || {};
    const checks = Array.isArray(n.checks) ? n.checks.filter((check) =>
      typeof check?.name === "string" && check.name.trim() && typeof check.text === "string"
      && typeof check.level === "string" && Object.hasOwn(CHECK_LEVELS, check.level)) : [];
    fill($("netcheck"), checks.map((check) => {
      const [kind, label] = CHECK_LEVELS[check.level];
      const main = el("div", { class: "row-main" },
        el("div", { class: "row-title" }, el("span", { text: check.name }), el("span", { class: `tag ${kind}`, text: label })),
        // «ufw …», «nftables.service …» — имена программ пишутся со строчной и в начале фразы.
        el("div", { class: "row-sub", text: /^[a-z]/.test(check.text) ? check.text : capital(check.text) }));
      if (typeof check.advice === "string" && check.advice) {
        main.append(el("div", { class: "row-sub", text: "→ " + check.advice }));
      }
      return el("li", { class: "check-row", "data-level": check.level }, main);
    }), "");
    let text;
    if (n.running) text = "Проверяю сеть — это займёт до 15 секунд…";
    else {
      const duration = Number.isFinite(n.took) && n.took >= 0
        ? ` за ${Math.max(1, Math.round(n.took))} с` : "";
      const saved = Number.isFinite(n.at) && n.at > 0 && Number.isFinite(new Date(n.at * 1000).getTime())
        ? `Проверено ${stamp(n.at, s.now)}${duration}.`
        : checks.length ? "Время сохранённой проверки неизвестно." : "";
      const messages = [];
      if (n.save_failed === true) messages.push("Результат проверки сети не сохранён. Повторите проверку.");
      if (n.read_failed === true) messages.push("Не удалось прочитать сохранённую проверку сети.");
      if (saved) messages.push(saved);
      text = messages.join(" ") || "Ещё не проверялась. Проверка займёт до 15 секунд: размер пакетов до сервера, пропускает ли провайдер UDP, идёт ли UDP через сервер, не уходят ли DNS и IPv6 мимо VPN, чужие правила фаервола.";
    }
    $("netcheck-when").textContent = text;
  }

  function renderEvents(s) {
    draw("events", [s.events, s.events_read_failed], () => {
      const empty = s.events_read_failed === true ? "Не удалось прочитать журнал событий." : "Событий пока нет.";
      fill($("events"), (s.events || []).map((event) => el("li", {},
        el("time", { text: stamp(event.ts, s.now) }),
        el("div", { class: "row-main" },
          el("span", { class: "tag", text: KINDS[event.kind] || event.kind }), " ", event.detail))),
      empty);
    });
  }

  // --- окна -----------------------------------------------------------------

  let confirmed = null;
  let editSub = null;

  function restoreSourceDialogFocus(dialog, origin) {
    if (!origin) return;
    // После закрытия браузер может ещё удерживать фокус внутри этого диалога.
    setTimeout(() => {
      if (!dialog.open) restoreListFocus(origin.list, origin.button, $("add-text"), dialog);
    }, 0);
  }

  function confirmRemove(title, text, action, yes = "Убрать", tone = "danger", origin = null) {
    $("confirm-title").textContent = plain(title);
    $("confirm-text").textContent = plain(text);
    $("confirm-yes").textContent = yes;
    $("confirm-yes").className = `btn ${tone === "primary" ? "primary" : "danger"}`;
    confirmed = { action, origin };
    const dialog = $("confirm-dialog");
    dialog.returnValue = "";
    dialog.showModal();
  }

  // --- события страницы -----------------------------------------------------

  $("confirm-dialog").addEventListener("close", () => {
    const dialog = $("confirm-dialog");
    const { action, origin } = confirmed || {};
    confirmed = null;
    restoreSourceDialogFocus(dialog, origin);
    if (dialog.returnValue === "yes") action?.();
  });

  $("edit-sub-dialog").addEventListener("close", async () => {
    const dialog = $("edit-sub-dialog");
    const { save, origin } = editSub || {};
    editSub = null;
    restoreSourceDialogFocus(dialog, origin);
    if (dialog.returnValue === "save") {
      await save?.();
    }
  });

  $("power").addEventListener("click", () => {
    if (!state) return;
    const pressed = $("power").getAttribute("aria-pressed") === "true";
    act("power", { on: !pressed }, $("power"));
  });

  $("ts-login-btn").addEventListener("click", () => act("tailscale/login", {}, $("ts-login-btn")));
  $("ts-exit").addEventListener("click", () => {
    const on = $("ts-exit").getAttribute("aria-checked") !== "true";
    if (on) act("tailscale/exit", { on }, $("ts-exit"));
    else confirmRemove(
      "Шлюз больше не выходной узел?",
      "Устройства tailnet, что выходят в интернет через шлюз, останутся без интернета, пока на них не выберут другой выходной узел или не выключат его.",
      () => act("tailscale/exit", { on: false }, $("ts-exit")), "Выключить");
  });
  $("ts-ssh").addEventListener("click", () => {
    const on = $("ts-ssh").getAttribute("aria-checked") !== "true";
    if (on) act("tailscale/ssh", { on }, $("ts-ssh"));
    else confirmRemove(
      "Выключить SSH через Tailscale?",
      "Открытые сеансы Tailscale SSH оборвутся, новые не откроются. OpenSSH, если он стоит на шлюзе, не затрагивается.",
      () => act("tailscale/ssh", { on: false }, $("ts-ssh")), "Выключить");
  });
  $("ts-serve").addEventListener("click", () => {
    const on = $("ts-serve").getAttribute("aria-checked") !== "true";
    if (on) act("tailscale/serve", { on }, $("ts-serve"));
    else confirmRemove(
      "Выключить панель по tailnet?",
      location.hostname.endsWith(".ts.net")
        ? "Вы открыли панель по tailnet: эта страница перестанет открываться. На самом шлюзе панель останется."
        : "С устройств tailnet панель перестанет открываться. На самом шлюзе она останется.",
      () => act("tailscale/serve", { on: false }, $("ts-serve")), "Выключить");
  });
  $("ts-funnel").addEventListener("click", () => {
    const on = $("ts-funnel").getAttribute("aria-checked") !== "true";
    if (on) act("tailscale/funnel", { on }, $("ts-funnel"));
    else confirmRemove(
      "Выключить адрес для приложения?",
      "Приложение XGW на телефоне не сможет управлять шлюзом и обновлять серверы, пока адрес не включить снова. VPN телефона продолжит работать.",
      () => act("tailscale/funnel", { on: false }, $("ts-funnel")), "Выключить");
  });
  $("phones-add").addEventListener("click", () => act("phones/pair", {}, $("phones-add")));
  $("cores-check").addEventListener("click", () => act("cores/check", {}, $("cores-check")));
  $("netcheck-run").addEventListener("click", () => act("netcheck", {}, $("netcheck-run")));
  for (const id of ["subs-replies", "subs-all"]) {
    $(id).addEventListener("click", () => {
      subsRepliesOnly = id === "subs-replies";
      if (state) renderServers(state);
    });
  }
  for (const id of ["pool-replies", "pool-all"]) {
    $(id).addEventListener("click", () => {
      poolRepliesOnly = id === "pool-replies";
      if (state) drawPool(state);
    });
  }
  $("pool-toggle").addEventListener("click", () => act("freepool/mode", {
    mode: ((state || {}).free_pool || {}).mode === "off" ? "observe" : "off" }, $("pool-toggle")));
  // Весь дом через пул (М2б.2) — с подтверждением; возврат в режим подписок — сразу.
  $("pool-house").addEventListener("click", () => {
    if (((state || {}).free_pool || {}).mode === "on") {
      act("freepool/mode", { mode: "observe" }, $("pool-house"));
      return;
    }
    confirmRemove("Пустить весь дом через бесплатные серверы?", HOUSE_TEXT,
      () => act("freepool/mode", { mode: "on" }, $("pool-house")), "Весь дом через бесплатные", "primary");
  });
  $("house-back").addEventListener("click", () => act("freepool/mode", { mode: "observe" }, $("house-back")));
  // Метка вверху — с подтверждением: по метке состояния нажимают и случайно.
  $("chip").addEventListener("click", () => {
    if (!state || !poolHouse(state)) return;
    confirmRemove("Вернуть режим подписок?",
      "Трафик всего дома снова пойдёт через серверы подписки; наблюдение за бесплатными серверами продолжится.",
      () => act("freepool/mode", { mode: "observe" }, $("chip")), "Вернуть режим подписок", "primary");
  });
  $("pool-refresh").addEventListener("click", () => act("freepool/refresh", {}, $("pool-refresh")));
  for (const node of document.querySelectorAll(".usage-period")) {
    node.addEventListener("click", () => {
      if (usageDays !== node.dataset.days) {
        usageDays = node.dataset.days;
        usageSelectionVersion += 1;
        usage = null;
        usageAt = null;
        usageError = "";
        renderUsage();
      }
      try {
        localStorage.setItem(USAGE_KEY, usageDays);
      } catch (error) { /* не запомнилось — в следующий раз «Сегодня» */ }
      if (state) wantUsage(true);
    });
  }
  for (const key of SERVER_TABS) $(`tab-${key}`).addEventListener("click", () => showTab(key));
  const serverTabList = $("tab-subs").parentElement;
  serverTabList.addEventListener("keydown", (event) => {
    if (event.altKey || event.ctrlKey || event.metaKey || event.defaultPrevented) return;
    const current = SERVER_TABS.findIndex((key) => $(`tab-${key}`) === event.target);
    if (current < 0) return;
    const last = SERVER_TABS.length - 1;
    let next;
    switch (event.key) {
      case "ArrowLeft": next = current === 0 ? last : current - 1; break;
      case "ArrowRight": next = current === last ? 0 : current + 1; break;
      case "Home": next = 0; break;
      case "End": next = last; break;
      default: return;
    }
    event.preventDefault();
    const key = SERVER_TABS[next];
    setTabStop(key);
    $(`tab-${key}`).focus();
  });
  serverTabList.addEventListener("focusout", (event) => {
    if (!serverTabList.contains(event.relatedTarget)) setTabStop(tab);
  });
  $("phones-cancel").addEventListener("click", () => act("phones/cancel", {}, $("phones-cancel")));
  $("ts-route").addEventListener("change", () => {
    const before = state && state.tailscale ? state.tailscale.route : "direct";
    act("tailscale/route", { route: $("ts-route").value }, $("ts-route"))
      .then((ok) => { if (!ok) $("ts-route").value = before; });
  });
  $("ts-k5-fix").addEventListener("click", () => confirmRemove(
    "Выключить фаервол Tailscale?",
    "Tailscale перестанет ставить свои правила (ts-input и другие) — фаервол шлюза держит XGW. Это нужно, когда провайдер выдаёт адреса из 100.64.0.0/10.",
    () => act("tailscale/fix", { name: "netfilter" }, $("ts-k5-fix")), "Выключить"));
  $("ts-k6-fix").addEventListener("click", () => confirmRemove(
    "Не принимать DNS из tailnet?",
    "DNS-запросы шлюза снова пойдут через VPN. Имена MagicDNS (*.ts.net) на самом шлюзе перестанут разрешаться; на других устройствах всё останется.",
    () => act("tailscale/fix", { name: "dns" }, $("ts-k6-fix")), "Не принимать"));

  const actionHelp = document.querySelectorAll(".action-help");
  for (const wrapper of actionHelp) {
    wrapper.addEventListener("focusin", (event) => {
      // Escape мог закрыть подсказку под мышью, пока фокус был на другой кнопке.
      if (!wrapper.contains(event.relatedTarget)) delete wrapper.dataset.dismissed;
    });
    wrapper.addEventListener("pointerleave", () => {
      if (!wrapper.matches(":focus-within")) delete wrapper.dataset.dismissed;
    });
    wrapper.addEventListener("focusout", () => {
      if (!wrapper.matches(":hover")) delete wrapper.dataset.dismissed;
    });
  }
  document.addEventListener("keydown", (event) => {
    if (event.key !== "Escape" || event.defaultPrevented) return;
    for (const wrapper of actionHelp) {
      if (wrapper.matches(":hover, :focus-within")) wrapper.dataset.dismissed = "";
    }
  });
  $("unpin").addEventListener("click", () => act("unpin", {}, $("unpin")));
  $("refresh").addEventListener("click", () => act("refresh", {}));
  $("scan").addEventListener("click", () => act("scan", {}));
  $("speed").addEventListener("click", () => act("speed", {}));
  $("kernel-direct").addEventListener("click", () => {
    const on = $("kernel-direct").getAttribute("aria-checked") !== "true";
    act("direct", { on }, $("kernel-direct"));
  });
  $("mobile-toggle").addEventListener("click", () => {
    if (!state || acting) return;
    const on = state.mobile_lists !== true;
    const send = () => {
      if (state && state.mobile_lists !== on) {
        act("mobile-lists", { on, confirmed: on }, $("mobile-toggle"));
      }
    };
    if (!on) send();
    else confirmRemove("Разрешить группу «Мобильный интернет» для VPN?",
      "Шлюз сможет автоматически выбирать эти серверы из всех подписок. Они могут быстрее расходовать квоту. Отключённые и убранные серверы останутся исключены.",
      send, "Разрешить", "primary", $("mobile-toggle"));
  });
  $("sticky").addEventListener("click", () => {
    const on = $("sticky").getAttribute("aria-checked") !== "true";
    act("sticky", { on }, $("sticky"));
  });

  const addText = $("add-text");
  let addDraftRevision = 0;
  addText.addEventListener("input", () => { addDraftRevision += 1; });
  $("add").addEventListener("submit", async (event) => {
    event.preventDefault();
    const draft = addText.value;
    const text = draft.trim();
    if (!text) {
      addText.focus();
      return;
    }
    const revision = addDraftRevision;
    const isCurrentDraft = () => !gone && addDraftRevision === revision && addText.value === draft;
    const add = async (allow_http = false) => {
      if (!isCurrentDraft()) return;
      if (await act("add", { text, allow_http }, $("add-submit")) && isCurrentDraft()) {
        addText.value = "";
      }
    };
    if (/^http:\/\//i.test(text) && text.split(/\r?\n/).filter((line) => line.trim()).length === 1) {
      confirmRemove("Разрешить HTTP для этой подписки?",
        "HTTP передаёт адрес и данные подписки без шифрования.", () => add(true), "Разрешить HTTP");
      return;
    }
    await add();
  });

  if (navigator.clipboard && navigator.clipboard.readText) {
    $("paste").hidden = false;
    $("paste").addEventListener("click", async () => {
      try {
        addText.value = (await navigator.clipboard.readText()).trim();
        addDraftRevision += 1;
        addText.focus();
      } catch (error) {
        toast("Браузер не дал прочитать буфер — вставьте адрес сочетанием Ctrl+V", [], true);
      }
    });
  }

  // Шлюзу: вкладка скрылась (окно свёрнуто, открыта другая вкладка) или закрылась. По этому
  // ярлык решает: вывести вперёд свёрнутое окно или сразу открыть новую вкладку.
  function tell(how) {
    // Уступившая вкладка больше не сообщает о своём закрытии от имени текущей.
    if (gone) return;
    fetch("/api/state", {
      cache: "no-store", credentials: "same-origin", keepalive: true,
      headers: { "X-XGW-Focus": how },
    }).catch(() => {});
  }

  document.addEventListener("visibilitychange", () => {
    if (document.hidden) {
      clearTimeout(timer);
      tell("hidden");
    } else if (!gone) load();
  });
  window.addEventListener("pagehide", () => tell("closed"));
  // Окно вывели вперёд (ярлык, значок в трее) — данные сразу свежие, и шлюз узнаёт о фокусе.
  window.addEventListener("focus", () => {
    if (!gone && !document.hidden) load();
  });

  // --- одна вкладка панели ----------------------------------------------------
  // Вкладку на экране ярлык «XGW» и значок в трее выводят вперёд (KWin), а когда её не
  // видно — открывают панель через xdg-open, и браузер даёт новую вкладку. Новая (она уже
  // впереди и со свежими данными) закрывает прежние, и вкладка XGW всегда одна: вывести
  // вперёд скрытую вкладку браузер не даёт. Закрыть себя страница может, только если в
  // истории вкладки одна запись (так её и открывают ярлык и значок); иначе она гаснет и
  // просит закрыть её вручную. Из двух открытых разом остаётся новейшая.

  function leave() {
    gone = true;
    clearTimeout(timer);
    stateRequest?.abort();
    window.close();
    setTimeout(() => { // закрыть не дали
      // Не «XGW …» в начале: окно с таким заголовком ярлык выводил бы вперёд (tray.KWIN_SCRIPT).
      document.title = "Панель XGW открыта в другой вкладке";
      document.body.className = "login";
      document.body.replaceChildren(el("main", { class: "card login-card" },
        el("img", { src: "/icon.svg", alt: "", width: 56, height: 56 }),
        el("h1", { text: "Панель открыта в другой вкладке" }),
        el("p", { class: "muted", text: "Её открыли заново — ярлыком «XGW», значком в трее или по ссылке. Эту вкладку можно закрыть." })));
    }, 300);
  }

  if ("BroadcastChannel" in window) {
    const channel = new BroadcastChannel("xgw-panel");
    const me = { at: Date.now(), id: Math.random() };
    channel.onmessage = (event) => {
      const other = event.data || {};
      if (gone || typeof other.at !== "number") return;
      if (other.at > me.at || (other.at === me.at && other.id > me.id)) leave();
    };
    channel.postMessage(me);
    window.addEventListener("pageshow", (event) => { // вернули из кэша «назад»
      if (!event.persisted || gone) return;
      me.at = Date.now();
      channel.postMessage(me);
    });
  }

  showTab(tab);
  load();
})();
