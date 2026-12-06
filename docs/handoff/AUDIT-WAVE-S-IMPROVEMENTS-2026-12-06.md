# ТЗ на разработку и приёмку · Волна S по итогам ревизии декабрьского аудита (2026-12-06)

Документ задаёт полную инженерную спецификацию для моделей-разработчиков (Codex и др.) и моделей приёмки на ThinkCentre (DeepSeek Harness / Flash). Код и тесты в рамках подготовки этого ТЗ не менялись — исполнители реализуют задачи строго по контрактам и ограничениям ниже.

---

## 0. Базовая точка, ветки и жёсткие ограничения (чего делать нельзя)

### 0.1 Исходное дерево
* **Базовая ревизия кода:** кандидат `R-08-R2` (`62036bec9a551de3fde268e1abe6265bf30e3cfe`, родитель `7575f4259d4f722af06ba1ec64ec21830482f03f` — принятый `R-12`), поставленный в бандле `docs/handoff/artifacts/xgw-r08-panel-status-path.bundle` (SHA-256 `9214e574e4914073e5cc42597c9eb3e53a4595b8095feb1dd244766124ad056f`, ветка `docs/thinkcentre-updates` на `584a5a42`).
* **Проверка `af954b6a` (`codex/freepool-pin-persistence-20261202`):** повторный `cherry-pick` коммита `af954b6a` **не выполнять**. Сверка по дереву `62036bec` показала, что весь код и все тесты этого исправления уже включены в цепочку (`Daemon._pool_remember` в `src/xgw/daemon.py:4345,4616-4625`, транзакционный `Store.set_meta` в `src/xgw/store.py:159-166`, контракты `test_freepool_pin_persistence_*` в `tests/test_freepool_traffic.py:1969,2024` и `test_set_meta_rolls_back_after_blocked_commit` в `tests/test_store.py:16`).
* **Ветка `main` (`71ba93b1`):** без отдельной команды владельца не изменять. Все кандидаты волны S оформлять отдельными атомарными коммитами поверх принятого кончика цепочки (`62036bec` после прохождения приёмки `R-08-R2`).

### 0.2 Снятые и запрещённые направления (исправления ошибок стороннего досье v3)
При реализации волны S и последующих задач **строго запрещено** переносить из черновика внешнего аудита следующие ошибочные решения:
1. **Не убирать `Unsupported` для `encryption != "none"` и `mldsa65Verify` в `src/xgw/parsers/convert.py:141-143,212-213`.** Модуль `convert.py` переводит описание узла из Xray в `sing-box`. Возврат `None` из `to_singbox()` штатно оставляет сервер за ядром Xray; проброс Xray-специфичных `mlkem768x25519plus` или `mldsa65Verify` в конфиг `sing-box 1.14.7` сломает `sing-box check`.
2. **Не объединять серверы `sing-box` в общий `selector` для переключения через Clash API (отклонённое предложение `C5`).** В `src/xgw/generator/singbox.py:280-295` каждый вариант `(fingerprint, d/f/m)` уже имеет собственный локальный вход `sb-in-<fp>-<letter>`, а переключение серверов и профилей выполняется в Xray без смены поколения `sing-box`. Схлопывание узлов под один `selector` разрушит поузловой `burstObservatory`, входы `probe-*`, привязку устройств LAN и поузловой учёт трафика.
3. **Не добавлять `ProtectProc=invisible` в `packaging/xgw.service` (поправка к `A6`).** Демон работает от UID 0 без `CAP_SYS_PTRACE` (`CapabilityBoundingSet=CAP_NET_ADMIN CAP_NET_RAW CAP_SETUID CAP_SETGID`), но штатно читает `/proc/<pid>/stat` служб с другими UID (`xray`, `xgw-singbox`, `nfqws2` — см. `src/xgw/apply/singbox_process.py:24`, `src/xgw/xraycore/service.py:324`, `src/xgw/desync/worker.py`). Включение `hidepid=invisible` ослепит демон, а в systemd 255 (Ubuntu 24.04) дополнительно переоткроет `/run` на запись поверх `ProtectSystem=strict` (см. комментарий в `packaging/xgw-xray.service:38-42`).
4. **Не переводить опрос статистики на подпроцессы `xray api statsquery` и не заменять watchdog на `SubscribeRoutingStats` (поправка к `C1`).** Вся статистика и `observatory` уже читаются одним HTTP-запросом в памяти из `/debug/vars` (`src/xgw/xraycore/metrics.py:22-28`), а `SubscribeRoutingStats` передаёт контекст маршрутизации, не способный обнаружить «заморозку после 16 КБ» (`FROZEN`).

---

## 1. Детальные спецификации первой волны (Wave S: задачи `S1`–`S4`)

Рекомендуется поставлять волну S **тремя независимыми кандидатами** (`S1+S2` — генератор и конфиг Xray; `S3` — парсеры VLESS/FinalMask; `S4` — сторож зависания очереди `NFQUEUE`), чтобы упростить бисекцию и изолированную приёмку на ThinkCentre.

---

### Задача S1 · Защита контура DNS и подавление DDR/Canary

#### 1.1 Диагноз в текущем коде
1. В `src/xgw/generator/builder.py:1056-1060` выход `dns-out` объявлен без секции `settings` и с меткой обхода перехвата:
   ```python
   {
       "tag": "dns-out",
       "protocol": "dns",
       "streamSettings": {"sockopt": {"mark": cfg.capture.mark_bypass}},
   }
   ```
   В `Xray-core` (`proxy/dns/dns.go`) внутренний DNS-сервер (`app/dns`) перехватывает только запросы `A` (Type 1) и `AAAA` (Type 28). Все прочие типы (`SVCB` Type 64, `HTTPS` Type 65, `TXT`, `MX`, `SRV`, `PTR`) при настройке по умолчанию (`nonIPQuery = "skip"`) **пересылаются сырым пакетом напрямую через сокет самого `dns-out` с меткой `mark_bypass` (мимо VPN!) на исходный IP назначения пакета**:
   * если клиент LAN получил по DHCP от `dnsmasq` адрес самого шлюза (`192.168.x.1:53`, где `dnsmasq` запущен с `port=0`), `dns-out` шлёт запрос в закрытый порт шлюза, вызывая задержки и таймауты на каждом запросе `HTTPS` Type 65 (iOS, macOS, Chrome);
   * если на клиенте прописан внешний DNS (`8.8.8.8:53` / `1.1.1.1:53`), его `A`/`AAAA`-запросы идут через VPN, а параллельный запрос **`HTTPS` Type 65 к тому же заблокированному домену уходит открытым UDP/53 с `mark_bypass` напрямую в WAN провайдера**, раскрывая имя домена для ТСПУ и возвращая заблокированный или отравленный ECH-ответ.
2. Одновременно при разрешении служебных имён **`_dns.resolver.arpa`** (RFC 9462, Discovery of Designated Resolvers) и **`use-application-dns.net`** (Mozilla Firefox DoH Canary) через `1.1.1.1`/`8.8.8.8` публичные резолверы возвращают положительный ответ / SVCB-запись своего DoH-сервера. В результате iOS 17+, Windows 11, macOS и браузеры автоматически уходят с порта 53 шлюза на прямой DoH к `1.1.1.1`, из-за чего:
   * домены из `routing.direct_domains` разрешаются через зарубежный выход и получают неверные зарубежные CDN IP;
   * в режимах `bypass_hosts` / `Selective` клиентский DoH к Cloudflare/Google упирается в блокировку DoH на ТСПУ.

#### 1.2 Требуемые изменения
1. **Конфигурация (`src/xgw/config.py`, `config.example.toml`):**
   * В `dataclass Dns` (`src/xgw/config.py:486-496`) добавить булево поле:
     ```python
     # Подавлять автопереход клиентов на внешний DoH (RFC 9462 _dns.resolver.arpa,
     # Firefox use-application-dns.net) и ответы SVCB/HTTPS (типы 64/65), чтобы
     # устройства LAN оставались в контуре раздельного DNS шлюза и не раскрывали SNI/ECH.
     suppress_doh_discovery: bool = True
     ```
   * Поддержать чтение, валидацию типа `bool` (некорректный тип → предупреждение и возврат к `True`, по общему паттерну `config.py`) и сериализацию/пример с русским комментарием в `config.example.toml`.
2. **Генератор конфига Xray (`src/xgw/generator/builder.py`):**
   * **Обязательная предварительная сверка с бинарником `Xray 26.11.9`:** перед фиксацией формата `dns-out.settings` проверить на установленном `xray 26.11.9` (`xray run -test -c ...`), какой синтаксис принят без ошибок (и не отвергается ядром): `blockTypes: [64, 65]` / `nonIPQuery: "reject"` либо новый `rules` в `proxy/dns`.
   * **Защита не-IP запросов в `dns-out` (`builder.py:1056-1060` и `1310-1314` для `Standalone`):**
     * При `cfg.dns.suppress_doh_discovery = True` запросы типов `64` (`SVCB`) и `65` (`HTTPS`) должны получать немедленный отказ (`NXDOMAIN` / `REFUSED` / пустой ответ без ожидания таймаута), **не выходя в сеть**.
     * Для остальных не-IP запросов (`MX`, `TXT`, `SRV`, `PTR`), если `nonIPQuery` не равен полному `"reject"`/`"drop"`, исключить отправку пакета с `mark_bypass` на `lan_ip:53` или открытым текстом мимо VPN:
       * либо использовать `nonIPQuery: "reject"` по умолчанию (если в XGW не требуется проброс сырых `MX`/`TXT`/`SRV` через перехваченный порт 53 — проверить, не ломает ли это `tailscaled` или тесты стенда!),
       * либо, если требуется пропуск `SRV`/`TXT` (например, для локальных/корпоративных служб), явно задавать `settings.address` / `port` и **убирать `sockopt.mark = mark_bypass` у `dns-out` в режиме VPN**, чтобы пересылаемые `dns-out` запросы шли через таблицу маршрутизации самого Xray (в туннель), а в режиме `Standalone` (`builder.py:1310-1314`) — через `direct` с `mark_bypass`. Выбор между двумя вариантами зафиксировать в докстринге и подтвердить на `xray 26.11.9`.
   * **Подавление Canary и DDR для `A`/`AAAA` запросов:**
     * Mozilla Firefox отключает встроенный DoH **только** при получении ошибки разрешения (`NXDOMAIN` / `SERVFAIL`), а ответ `NOERROR` с `0.0.0.0` трактует как разрешение включить DoH!
     * Поэтому при `cfg.dns.suppress_doh_discovery = True` для доменов `domain:_dns.resolver.arpa` и `domain:use-application-dns.net` нельзя подставлять `0.0.0.0` в `dns.hosts`. Необходимо настроить секцию `dns` / `routing` Xray 26.11.9 так, чтобы `app/dns` возвращал `NXDOMAIN` / отказ (проверить реальным UDP DNS-запросом к Xray 26.11.9 через loopback inbound: код ответа `RCODE` должен быть `NXDOMAIN` (`3`) или `REFUSED` (`5`), а **не** `NOERROR` с `A 0.0.0.0`).
     * При `cfg.dns.suppress_doh_discovery = False` дополнительная блокировка не добавляется, но защита от петли/утечки `mark_bypass` на `dns-out` сохраняется!

#### 1.3 Инварианты и проверка приёмки S1
* `tests/test_config.py`: чтение `dns.suppress_doh_discovery` (`true`/`false`/битый тип → предупреждение + `True`).
* `tests/test_builder.py`:
  * проверка сгенерированного JSON при `suppress_doh_discovery=True` и `False`, в обычном режиме, `pool_all=True` и `standalone=True`;
  * отсутствие `0.0.0.0` для `use-application-dns.net` в `dns.hosts`.
* Live-контракт с `Xray 26.11.9` (в группе тестов, пропускаемых только при отсутствии бинарника `xray`, аналогично `tests/test_convert_live.py`):
  1. `xray run -test` проходит на всех вариантах конфига;
  2. реальный DNS-запрос `A use-application-dns.net`, `SVCB _dns.resolver.arpa` (Type 64) и `HTTPS example.com` (Type 65) к локальному порту Xray возвращает `RCODE != 0` (или мгновенный отказ < 100 мс без таймаута и без пакетов на внешнем сокете с `mark_bypass`).

---

### Задача S2 · Безопасный сниффинг на входах перехвата

#### 2.1 Диагноз в текущем коде
В `src/xgw/generator/builder.py:1087` задано:
```python
sniffing = {"enabled": True, "destOverride": ["http", "tls", "quic"]}
```
Без `"routeOnly": True` Xray перезаписывает целевой IP перехваченного соединения на домен из SNI/Host. Поскольку XGW не использует `FakeDNS`, клиент уже разрешил домен в корректный IP. Перезапись IP на имя заставляет выходной прокси-сервер заново разрешать домен (лишний RTT, срыв гео-привязки CDN) и ломает чувствительные постоянные соединения (Apple Push `courier.push.apple.com`, Google FCM `mtalk.google.com`, приложения с жёсткой привязкой IP/сертификата).

#### 2.2 Требуемые изменения
1. **Конфигурация (`src/xgw/config.py`, `config.example.toml`):**
   * Добавить константу умолчаний:
     ```python
     DEFAULT_SNIFFING_EXCLUDE = (
         "courier.push.apple.com",
         "push.apple.com",
         "mtalk.google.com",
     )
     ```
   * В `dataclass Capture` (`src/xgw/config.py:104-126`) добавить поля:
     ```python
     sniffing_route_only: bool = True
     sniffing_exclude_domains: list[str] = field(
         default_factory=lambda: list(DEFAULT_SNIFFING_EXCLUDE)
     )
     ```
   * Валидировать `sniffing_route_only` как `bool` и элементы `sniffing_exclude_domains` как непустые строки без управляющих символов. Отразить в `config.example.toml`.
2. **Генератор (`src/xgw/generator/builder.py:1087,1304-1309`):**
   * Формировать словарь `sniffing` для входов перехвата (`tun-in`, `tproxy-in`, `tproxy-in6`):
     ```python
     sniffing: dict = {
         "enabled": True,
         "destOverride": ["http", "tls", "quic"],
         "routeOnly": cfg.capture.sniffing_route_only,
     }
     if cfg.capture.sniffing_exclude_domains:
         sniffing["domainsExcluded"] = list(cfg.capture.sniffing_exclude_domains)
     ```
   * **Особое внимание к блоку `if standalone:` (`builder.py:1304-1309`):** в режиме `Standalone` `sniffing` также навешивается на `http-in` и `socks-in` (чтобы правила `domain` для `zapret2.SELECTED` срабатывали при локальных прокси-пробах по IP!). Убедиться, что при `routeOnly: True` в `Xray 26.11.9` маршрутизация `routing.rules` по `domain` (включая `direct_domains`, `proxy_domains`, `TS_CONTROL` при `pool_all`, `_media_rule` и `zapret2` в `Standalone`) **продолжает сопоставлять извлечённый сниффингом домен** (по спецификации Xray `routeOnly: true` сохраняет сопоставление домена в `routing.rules`, отменяя только подмену целевого адреса на выходе — обязательно подтвердить это тестом!).

#### 2.3 Инварианты и проверка приёмки S2
* `tests/test_config.py`: умолчания, переопределение пустым списком `sniffing_exclude_domains = []` (поле `domainsExcluded` не пишется), откат при неверном типе.
* `tests/test_builder.py`: наличие `"routeOnly": True` и `"domainsExcluded"` в `tun-in`, `tproxy-in`, `tproxy-in6` и в `Standalone`; невключение `sniffing` на `socks-in`/`http-in` в обычном VPN-режиме (сохранить прежнее поведение `builder.py:1123-1138`).
* Интеграционный/live-тест с `Xray 26.11.9`: HTTPS-запрос к IP-адресу с TLS SNI из списка маршрутизации при `routeOnly: True` попадает в ожидаемый outbound по правилу `domain`, но исходящий outbound получает исходный целевой IP (без повторного DNS-запроса).

---

### Задача S3 · Параметры pqv и fm в парсере VLESS

#### 3.1 Диагноз в текущем коде
1. В `src/xgw/parsers/vless.py:11-15` множество `KNOWN` не содержит `"pqv"` и `"fm"`, поэтому при разборе современных ссылок `vless://` выдаётся ложное предупреждение `"неизвестный параметр vless: ..."`.
2. В `src/xgw/parsers/common.py:255-268` ветка `elif security == "reality":` переносит `sni`, `fp`, `pbk`, `sid`, `spx`, но **теряет `pqv`** (`realitySettings.mldsa65Verify` — постквантовая подпись сертификата REALITY на ML-DSA-65). Параметр **`fm`** (URL-encoded JSON объекта `streamSettings.finalmask`) также игнорируется.
3. В `src/xgw/parsers/convert.py:118-129` функция `_xray_to_singbox` не проверяет `stream.get("finalmask")`! Если из JSON-подписки или `vless://` пришёл узел с `finalmask` (например, `header-custom` или серверная обфускация), `to_singbox` молча отбросит `finalmask` и сгенерирует нерабочий профиль `sing-box`.
4. В `src/xgw/generator/fragment.py:87-93` функция `_leg_eligible` считает узел с уже заданным `streamSettings.finalmask` пригодным для обёртки через `sockopt.dialerProxy = "fragment"` / `"fragment-split"`, что приведёт к двойной фрагментации или поломке `header-custom`.

#### 3.2 Требуемые изменения
1. **`src/xgw/parsers/vless.py`:**
   * Добавить `"pqv"` и `"fm"` в множество `KNOWN` (`строки 11-15`).
2. **`src/xgw/parsers/common.py` (`build_stream`, `строки 144-273`):**
   * В ветке `elif security == "reality":` (`строки 255-268`):
     ```python
     if single(query, "pqv"):
         reality["mldsa65Verify"] = single(query, "pqv")
     ```
   * После настройки транспорта и `security` (перед `return stream, ...`) обработать параметр `fm`:
     ```python
     fm = single(query, "fm")
     if fm:
         try:
             parsed_fm = json.loads(fm)
         except json.JSONDecodeError:
             parsed_fm = None
         if isinstance(parsed_fm, dict) and parsed_fm:
             stream["finalmask"] = parsed_fm
         else:
             warnings.append("finalmask: параметр fm не JSON-объект — пропущен")
     ```
   * Проверить также `src/xgw/parsers/trojan.py` и `src/xgw/parsers/vmess.py`: если `trojan.py` использует общий `build_stream` и свой список `KNOWN`, синхронно добавить `"pqv"` / `"fm"` в `KNOWN` `trojan.py` (сверить по коду `src/xgw/parsers/trojan.py`).
3. **`src/xgw/parsers/convert.py` (`_xray_to_singbox`, `строки 118-129`):**
   * Добавить явный отказ перевода в `sing-box` при наличии непустого `finalmask`:
     ```python
     if stream.get("finalmask"):
         raise Unsupported("finalmask")
     ```
   * Существующие проверки `encryption not in ("", "none")` (`строка 142`) и `reality_in.get("mldsa65Verify")` (`строка 212`) **обязательно сохранить**: оба случая должны возвращать `to_singbox(...) is None` (узел остаётся только у Xray).
4. **`src/xgw/generator/fragment.py` (`_leg_eligible`, `строки 87-93`):**
   * Если `stream.get("finalmask")` истинно (непустой словарь), возвращать `False` как для основного канала, так и для `downloadSettings` XHTTP, чтобы лестница `xray:fragment` / `xray:split` не перезаписывала `dialerProxy` поверх собственного `finalmask` узла.
5. **Маскирование секретов (`src/xgw/masking.py`):**
   * Сверить `masking.collect_secrets(config)`: если в `finalmask` встречаются пользовательские строки/пароли (например, поля `"password"`, `"key"`, `"secret"` или строковые пакеты `header-custom` в логах проверки `xray run -test`), убедиться, что вывод ошибок `xray` не раскрывает сырые URI/секреты узла.

#### 3.3 Инварианты и проверка приёмки S3
* `tests/test_parsers.py` / `tests/test_convert.py` / `tests/test_fragment.py`:
  1. Ссылка `vless://...&security=reality&pbk=...&pqv=TEST_MLDSA_KEY` разбирается без `warnings`, `outbound["streamSettings"]["realitySettings"]["mldsa65Verify"] == "TEST_MLDSA_KEY"`, при этом `raw.singbox is None`.
  2. Ссылка `vless://...&fm=%7B%22tcp%22%3A%5B%7B%22type%22%3A%22fragment%22%7D%5D%7D` разбирается без `warnings`, заполняет `streamSettings.finalmask`, `raw.singbox is None`, `fragment.eligible(raw.outbound) is False`.
  3. Битый `fm=not-json`, `fm=[]` и `fm=%7B%7D` не роняют разбор всей подписки, добавляют ровно одно предупреждение в `warnings` и не пишут `finalmask`.
  4. JSON-подписка (`xray_json.py`) с `finalmask` также получает `singbox=None` и `fragment.eligible(...) is False`.
* Live-проверка с `Xray 26.11.9`: `xray run -test` принимает сгенерированный outbound с `finalmask.tcp` (`type: "fragment"`, `packets: "tlshello"`) и с корректно закодированным ключом `mldsa65Verify` (сгенерированным `xray mldsa65`).

---

### Задача S4 · Детектор зависания живого воркера NFQUEUE

#### 4.1 Диагноз в коде и ядре Linux (`net/netfilter/nfnetlink_queue.c` + `nfqws.c`)
1. В вендорном коде `third_party/zapret2/nfq2/nfqws.c:408` процесс `nfqws2` при старте безусловно выставляет `NFQA_CFG_F_FAIL_OPEN` и `NETLINK_NO_ENOBUFS`. Поэтому переполнение очереди (`queue_total >= Q_MAXLEN`, где `Q_MAXLEN = 1024`) приводит к `NF_ACCEPT` и росту `queue_dropped`, но **до заполнения 1024 пакетов счётчики `queue_dropped` (`overflow`) и `queue_user_dropped` (`netlink`) остаются равными нулю**.
2. В `src/xgw/net/nft.py:1174-1175` в очередь направляются только начальные пакеты соединений (`ct original packets 1-8` для TCP и `1-4` для UDP). Если процесс `nfqws2` жив (`systemctl is-active` даёт `"active"` и сокет привязан к очереди), но завис (например, заблокирован в Lua-колбэке или перестал читать netlink-сокет), первые 1024 пакета новых соединений накапливаются в `queue_total` (`pending_packets`) и висят без вердикта десятки минут при `overflow == 0` и `netlink == 0`.
3. Важная тонкость `nfqnl_seq_show` в ядре Linux: колонка 8 (`id_sequence`, в коде XGW — `packet_ids`) увеличивается **в момент постановки пакета в очередь ядром** (`entry->id = ++queue->id_sequence`), а **не** в момент вынесения вердикта воркером! Следовательно, если воркер завис, а новые соединения продолжают поступать, растут одновременно и `pending_packets`, и `packet_ids`!

#### 4.2 Точная математическая модель зависания очереди
Пусть на одном и том же netlink-сокете владельца (`previous.socket == owner.socket`) без переполнения 32-битных счётчиков получены два снимка в моменты монотонного времени $m_1 < m_2$:
* $P_i = \text{pending\_packets}_i$ (колонка 3 `queue_total`);
* $U_i = \text{netlink}_i$ (колонка 7 `queue_user_dropped` — пакеты, получившие `id_sequence`, но не доставленные в сокет);
* $S_i = \text{packet\_ids}_i$ (колонка 8 `id_sequence`).

По закону сохранения элементов очереди в `nfnetlink_queue.c`:
$$\Delta \text{enqueued} = (S_2 - S_1) - (U_2 - U_1)$$
$$\Delta \text{verdicted} = P_1 + \Delta \text{enqueued} - P_2$$

Величина $\Delta \text{verdicted}$ равна **точному числу пакетов, которым `nfqws2` вынес вердикт за интервал $[m_1, m_2]$**:
* если воркер завис и новых пакетов нет ($P_1 = 3, P_2 = 3, \Delta S = 0, \Delta U = 0$) → $\Delta \text{verdicted} = 0$;
* если воркер завис и пришло ещё 5 пакетов ($P_1 = 3, P_2 = 8, \Delta S = 5, \Delta U = 0$) → $\Delta \text{verdicted} = 3 + 5 - 8 = 0$;
* если воркер работает под нагрузкой ($P_1 = 3, P_2 = 4, \Delta S = 100, \Delta U = 0$) → $\Delta \text{verdicted} = 99 > 0$.

Поскольку `nfqnl_seq_show` в ядре печатает поля под RCU без спинлока очереди, между чтением колонок 3 и 8 возможен сдвиг на 1 пакет в полёте ($\Delta \text{verdicted} \in \{-1, 0\}$). Чтобы полностью исключить ложные срабатывания:
1. Интервал между базовым и текущим замером должен быть не меньше `STALL_MIN_SECONDS = 10.0` по `time.monotonic()`. (Если `alive()` вызывается чаще — например, раз в 1 с из панели или в `wait_ready`, — не сбрасывать накопленную базу сравнения до истечения `STALL_MIN_SECONDS`, пока `P > 0`!)
2. Зависанием интервала считается одновременное выполнение условий:
   * `P_1 is not None and P_2 is not None and P_1 > 0 and P_2 > 0`;
   * `S_2 >= S_1 and U_2 >= U_1` (нет wrap-around `uint32`; при wrap-around серия начинается заново без ложного флага);
   * `verdicted = P_1 + (S_2 - S_1) - (U_2 - U_1) - P_2 <= 0`.
3. Подтверждённое зависание воркера фиксируется при **`STALL_STRIKES = 2` последовательных зависших интервалах** (суммарно не менее `20 с` при `pending_packets > 0` и нуле обработанных пакетов). Любой замер с `P_2 == 0` или `verdicted > 0` немедленно сбрасывает счётчик `stall_strikes = 0` и обновляет опорную точку.

#### 4.3 Требуемые изменения и ловушка перезапуска юнита
1. **`src/xgw/desync/worker.py` (`WorkerSlot`):**
   * Добавить отслеживание опорной точки стагнации (`_stall_anchor: tuple[float, QueueOwner] | None`, `_stall_strikes: int = 0`, `_stalled: bool = False`), сбрасываемое в `reserve()`, `release()` и при смене `owner.socket`.
   * При достижении `_stall_strikes >= STALL_STRIKES`:
     * перевести `_stalled = True`, `_verified = False`;
     * записать одно событие `self._event("queue_stalled", lease, pending_packets=P_2, stalled_ms=...)` (повторные вызовы `observe_owner` для того же зависшего `lease` не должны спамить событиями в кольцевой буфер `_events`!);
     * возвращать `False` из `observe_owner(...)`.
   * **Проверить совместимость проекций журнала (`worker.py:194-223`, `current_queue_counters`):**
     Сейчас `current_queue_counters` проверяет `last.get("phase") not in ("owner_verified", "queue_drops")`. При переходе в `"queue_stalled"` воркер больше не считается здоровым владельцем (`_verified = False`), поэтому возврат `None` из `current_queue_counters` логичен и безопасен — но необходимо проверить все читатели `events` в `src/xgw/watch/panel.py`, `src/xgw/desync/` и UI-карточке `zapret2`, чтобы фаза `"queue_stalled"` корректно отображалась как причина неработоспособности очереди и не нарушала схему `schema.py`!
2. **Критическая ловушка перезапуска в `src/xgw/nfqws2.py` и `src/xgw/zapret2.py` (проверить обязательно!):**
   * Когда процесс `nfqws2` умер сам, `systemctl is-active` возвращает `"inactive"`/`"failed"`, `alive()` возвращает `False`, и последующий `start()` проходит `worker.require_stopped(...)`.
   * **Но при `queue_stalled` процесс `nfqws2` всё ещё `"active"` в systemd и держит `self.lease` и номер очереди!** Если контроллер в `daemon.py` / `nfqws2.py` / `zapret2.py` / `watch/standalone.py`, получив `alive() == False`, вызовет `start()` без предварительного `stop()`, то:
     * `zapret2.Runtime.start()` (`src/xgw/zapret2.py:514`) упадёт с `ValueError("worker_unit_busy")` на `worker.require_stopped(self.runner, UNIT)` и `queue_busy` (в отличие от `nfqws2.Runtime.start()`, где в строках 429–430 есть `if self.lease is not None: self.stop()`, в `zapret2.Runtime.start()` такого вызова **нет**!);
     * даже в `nfqws2.py` нужно проверить вызывающий код контроллера (`_nfq_step` в `src/xgw/daemon.py:2855` и контроллер `Controller` в `src/xgw/zapret2.py:557+`), чтобы при `alive(queue) is False` при существующем `lease` гарантированно выполнялся чистый `stop()` (убивающий зависший транзиентный юнит и освобождающий очередь и `lease`) перед повторным `start()`, с ограничением частоты перезапусков (backoff / cooldown), чтобы перманентно зависающий профиль не перезапускался в бесконечном цикле на каждом шаге!

#### 4.4 Инварианты и проверка приёмки S4
* `tests/test_desync_worker.py`:
  1. Поколение без пакетов (`pending_packets = 0`, `packet_ids` не растёт часами) → **никогда не считается зависшим** (`observe_owner` остаётся `True`).
  2. Нагруженный живой воркер (`pending_packets = 5` → `pending_packets = 8`, но `packet_ids` вырос на `100`, `verdicted = 97 > 0`) → **не считается зависшим**.
  3. Частые опросы с интервалом `1 с` при `pending_packets = 4` не вызывают преждевременного срабатывания за `2 с` и не сбрасывают окно `STALL_MIN_SECONDS`: срабатывание происходит строго после двух полных окон `>= STALL_MIN_SECONDS` с `verdicted <= 0`.
  4. Тихое зависание (`P=3 -> 3 -> 3`, `ΔS=0`) и зависание под притоком новых пакетов (`P=3 -> 8 -> 14`, `ΔS=5, 6`, `verdicted=0`) оба переводят слот в `queue_stalled` ровно с одним событием в журнале.
  5. Переполнение 32-битного `packet_ids` (`COUNTER_MAX -> 10`) сбрасывает серию без ложного `queue_stalled`.
* `tests/test_nfqws2.py` и `tests/test_zapret2.py`:
  * полный цикл восстановления при `queue_stalled` на живом (`is-active == "active"`) юните в обоих контроллерах (`Engine` и `Selective`/`Standalone`): зависший юнит останавливается через `systemctl stop`, `lease` освобождается, новый экземпляр успешно стартует без `worker_unit_busy` и `worker_handoff_pending`.
* Нативный лабораторный тест на ThinkCentre (в `unshare --net` без затрагивания рабочего шлюза, по образцу `WORKER-QUEUE-DIAGNOSTICS-2026-11-23.md`): отправка `SIGSTOP` тестовому процессу на очереди в изолированном netns + подача тестовых пакетов в очередь → детектор фиксирует `queue_stalled` → контроллер останавливает остановленный `SIGSTOP`-процесс и поднимает новое поколение `generation + 1`.

---

## 2. Подготовленная очередь второй волны M1–M4

Задачи ниже требуют стендовых замеров на ThinkCentre и берутся в работу **после** приёмки `R-08-R2` и волны S (`S1`–`S4`):

| Код | Модули | Содержание задачи | Критерий приёмки |
|---|---|---|---|
| **M1 (D4)** · UDP GRO Forwarding | `src/xgw/diag.py`, `src/xgw/nfqws2.py` (`Offload`) | На Ubuntu 24.04 (ядро 6.8+) проверять в `xgw diag` флаги `rx-udp-gro-forwarding` (должен быть `on`) и `rx-gro-list` (`off`) на интерфейсах маршрутизации (рекомендация Tailscale KB 1320 для Exit Node и QUIC/UDP-туннелей). Опциональное автоприменение координировать с журналом `Offload` в `nfqws2.py`, чтобы не конфликтовать с отключением GRO для `disorder-badseq`. | Контракты `test_diag.py` и `test_nfqws2.py`; замер CPU и скорости UDP/Tailscale/Hysteria2 до и после на стенде. |
| **M2 (D5)** · Hysteria 2 `hop_interval_max` и `gecko` | `src/xgw/parsers/hysteria2.py`, `src/xgw/parsers/sblink.py` | Поддержать в `hysteria2://` параметры `hop-interval` / `hop_interval` и `hop-interval-max` / `hop_interval_max` (`sing-box 1.14.0+`), при наличии `server_ports` (`mport`) задавать по умолчанию рандомизированный интервал (например, `hop_interval = "10s"`, `hop_interval_max = "30s"`) вместо статических 30 с; поддержать `obfs=gecko` наряду с `salamander`. | Юнит-тесты парсера + проверка `sing-box check` на установленном `sing-box 1.14.7`. |
| **M3 (D3 ч.2)** · Ступень `finalmask` и `XHTTP xmux` | `src/xgw/generator/profiles.py`, `src/xgw/generator/fragment.py`, `src/xgw/config.py` | Добавить управляемый профиль `xray:finalmask` (`streamSettings.finalmask.tcp` с `fragment` / `tlshello`) как ступень обхода в userspace Xray, не требующую отключения аппаратных оффлоадов `GRO/GSO/TSO` на сетевой карте WAN; добавить опциональные диапазонные настройки `extra.xmux` (`maxConcurrency`, `cMaxReuseTimes`, `hMaxRequestTimes`, `hMaxReusableSecs`) для выходов `XHTTP`. | `xray run -test` на `26.11.9`, сохранение существующих ступеней лестницы, сравнение нагрузки CPU на WAN. |
| **M4 (D8 + B5)** · Буферы QUIC, туннельный bootstrap-DNS и SQM | `src/xgw/net/sysctl.py`, `src/xgw/diag.py`, `src/xgw/watch/resolvers.py`, `src/xgw/daemon.py` | Проверять и при необходимости поднимать `net.core.rmem_max` / `wmem_max` (≥ 8 МиБ для `quic-go` в `sing-box`); при живом VPN периодически освежать кэш адресов подписок и серверов через туннель и развести в диагностике состояния `DNS_BLOCKED` и `WAN_DOWN`; оценить опциональный `tc qdisc cake diffserv4 nat` на WAN. | Стендовые контракты `sysctl`/`resolvers`, проверка холодного и тёплого старта при заблокированном внешнем DoH. |

---

## 3. Требования к оформлению кандидатов и отчётов

1. **Изоляция изменений:** каждый кандидат оформляется отдельным коммитом (и при передаче на ThinkCentre — git-бандлом с зафиксированным SHA-256 в карточке приёмки `docs/handoff/`).
2. **Стиль и зависимости:** строго Python ≥ 3.11 stdlib-only (без новых внешних пакетов), `ruff check` по правилам `pyproject.toml` (длина строки ≤ 100), сохранение `packaging/release-files.txt` в актуальном состоянии при добавлении новых модулей (`tests/test_build_release.py` обязан проходить).
3. **Независимость тестов от окружения (`R-15`):** новые фикстуры прав доступа обязаны явно выставлять или параметризовать `umask`, чтобы проходить как в `tests/run_unit_ci.sh` (`umask 077`), так и при прямом вызове `pytest -q` (`umask 002` / `022`), а пути временных AF_UNIX сокетов — укладываться в лимит 107 байт.
4. **Защита рабочего шлюза на приёмке:** все проверки кандидатов на ThinkCentre выполнять в изолированном префиксе / `unshare --net` со снятием контрольных сумм `/etc/xgw/config.toml`, `/etc/xgw/panel.json` и снимка FIB (`audit_host_observe.py snapshot`) до и после прогона.
