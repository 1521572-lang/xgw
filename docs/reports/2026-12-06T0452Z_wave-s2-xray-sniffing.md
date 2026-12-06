# ThinkCentre · S2 · маршрутизация по домену с сохранением адреса

Один непривилегированный проход по заданию S2 (волна S): кандидат с настройками
`sniffing_route_only` прошёл закрепление и приёмку на Ubuntu 24.04 LTS с Xray 26.11.9.
Проверка использовала временный конфиг и loopback, рабочие интерфейсы, правила и службы не
задействованы. `PIN=PASS`: SHA-256 бандла совпал, `bundle verify` прошёл, кандидат
`07fe2c46` и родитель `62036bec` сверены, обязательный предок `ef0ef9da` подтверждён.
**`CONFIG=PASS`** — `sniffing_route_only` включён по умолчанию, проверены пустой список
исключений, пользовательское исключение и возврат к умолчаниям при неверных типах и
недопустимых значениях. **`GENERATOR=PASS`** — параметры попадают в TUN и TPROXY обоих
семейств, локальные HTTP/SOCKS получают их в Standalone, пустой список исключений в JSON не
попадает. **`XRAY_CONFIG=PASS`** — Xray 26.11.9 принимает конфиг генератора. **`SNI_ROUTE=PASS`**
— Standalone HTTP-вход направил TLS ClientHello по правилу домена, и локальный получатель на
исходном IP (при том, что тестовый DNS указывал на другой IP) получил тот же ClientHello.
Прогон приёмки: **103 passed, 0 skipped, 0 failed за 5.25 с**. Первой ошибки нет.

| Поле | Значение |
| --- | --- |
| ID | `p1-wave-s2-xray-sniffing-2026-12-06-07fe2c46` |
| SHA ТЗ (коммит публикации) | `5335c1cb9ba5d2ba9c49b5d36934b8dfe234cbdf` |
| Кандидат | `07fe2c46d3eff29f3665d6b38917d534c3a26127` |
| Родитель | `62036bec9a551de3fde268e1abe6265bf30e3cfe` |
| Обязательный предок | `ef0ef9da5ce458479697fcce419c212f8d4854b0` |
| Ветка бандла | `refs/heads/test/wave-s2-xray-sniffing-20261206` |
| SHA-256 бандла | `af5179356da3223a76814e51136a7b2048c9bec52a0f05b1b1c107551e0af0a2` — **совпал** |
| ОС / архитектура | Ubuntu 24.04.5 LTS, amd64 (`x86_64`), ядро `7.0.0-44-generic`, Python 3.12.3 |
| Xray | 26.11.9 (`676eaf6`, go1.27.3 linux/amd64) |
| Время UTC | 2026-12-06T04:47Z — 04:52Z |
| Режим | непривилегированный; временный конфиг и loopback, рабочие интерфейсы и службы не задействованы |
| Тестовый Python | venv-интерпретатор с pytest 9.1.1 |

| Фаза | Итог |
| --- | --- |
| `PIN` | **PASS** — бандл/кандидат/родитель/предок, `bundle verify` |
| `CONFIG` | **PASS** — значение по умолчанию, пустой и пользовательский список, откат при неверных типах |
| `GENERATOR` | **PASS** — TUN и TPROXY обоих семейств, локальные HTTP/SOCKS в Standalone, пустой список не рендерится |
| `XRAY_CONFIG` | **PASS** — Xray 26.11.9 принимает конфиг (`validate_config`) |
| `SNI_ROUTE` | **PASS** — ClientHello ушёл по правилу домена и дошёл до исходного IP без подмены адреса |

## Подготовка (`PIN`)

| Проверка | Результат |
| --- | --- |
| `git fetch origin <TASK>` и `git show <TASK>:…/xgw-wave-s2-xray-sniffing.bundle` | **PASS** |
| SHA-256 бандла (`sha256sum -c`) | **совпал** (`af517935…`) |
| `git bundle verify` | **PASS** (бандл содержит `refs/heads/test/wave-s2-xray-sniffing-20261206`, требует `ef0ef9da…`) |
| `fetch` из бандла и `rev-parse FETCH_HEAD` | **PASS** |
| Кандидат / родитель | `07fe2c46…` / `62036bec…` — **совпали** |
| Обязательный предок `ef0ef9da` | `merge-base --is-ancestor` — **PASS** |
| Извлечение дерева (`git archive`) | **PASS** |

Кандидат — `fix: preserve destinations when classifying intercepted traffic` (7 файлов,
+130/−2): `src/xgw/config.py`, `src/xgw/generator/builder.py`, `config.example.toml`,
золотой фикстур и три тестовых файла.

## Конфигурация (`CONFIG`)

| Проверка | Результат |
| --- | --- |
| Умолчание `sniffing_route_only` | `True` (`config.py`) |
| Умолчание `sniffing_exclude_domains` | три домена push-уведомлений (Apple ×2, Google) |
| Пустой список исключений + `route_only=false` | **принято** (`routeOnly=False`, список `[]`) |
| Пользовательское исключение `["full:example.test"]` | **принято**, попадает в список как есть |
| Неверный тип (`"false"`, `[false]`) | **откат** к умолчаниям + предупреждение |
| Пустая/пробельная строка, управляющий символ в домене | **откат** к умолчаниям + предупреждение |

Все параметры проверены тестом `test_capture_sniffing_settings` (5 наборов); предупреждения
проверяются по префиксу `capture.sniffing_`, типы и значения не роняют загрузку конфига.

## Генератор (`GENERATOR`)

| Проверка | Результат |
| --- | --- |
| `tproxy-in` | `sniffing.enabled=true`, `destOverride=["http","tls","quic"]`, `routeOnly=true`, `domainsExcluded` = список из конфига |
| `tproxy-in6` (семейство IPv6) | наследует те же поля сниффинга, что и `tproxy-in` (проверено сравнением словарей) |
| `tun-in` | `sniffing` совпадает со `tproxy-in`, `routeOnly=true`, `domainsExcluded` = список конфига |
| Локальные `http-in` / `socks-in` в Standalone | получают `sniffing` с `destOverride` и `routeOnly` из конфига (`routeOnly=false` при переопределении) |
| Пустой список исключений | ключ `domainsExcluded` **не рендерится** (словарь содержит только `enabled`/`destOverride`/`routeOnly`) |
| Золотой конфиг | `tests/fixtures/golden/full_config.json` дополнен `routeOnly: true`; `test_full_config_golden` — **PASS** |

## Конфиг Xray (`XRAY_CONFIG`)

`test_installed_version_and_validation`: `binary.installed_version(XRAY_BIN)` для
`/opt/xgw/xray/xray` вернул версию не ниже `MIN_VERSION`, а
`validate.validate_config(_live_config(cfg), Path(XRAY_BIN))` вернул `True` — ядро 26.11.9
приняло сгенерированный конфиг. **PASS**.

## Маршрутизация по SNI (`SNI_ROUTE`)

Сценарий `test_standalone_sniffing_routes_by_sni_preserving_original_ip`:

| Шаг | Результат |
| --- | --- |
| Standalone-сборка, вход `http-in` с тестового конфига | **PASS** |
| Тестовый DNS: домен `route-only.test` → **другой** адрес `127.0.0.2` | **PASS** |
| Правило маршрутизации `full:route-only.test` → outbound `matched` (`freedom`, `UseIP`) | **PASS** |
| Клиентский TLS ClientHello (SNI = домен) снят через `ssl.MemoryBIO` | **PASS** |
| `CONNECT 127.0.0.1:<порт>` через локальный HTTP-вход | **`200`** |
| Локальный получатель на **исходном** `127.0.0.1` принял соединение | **PASS** |
| Полученные байты равны отправленному ClientHello | **PASS** — адрес сохранён, несмотря на иной ответ DNS |

Ядро Xray запускалось на временном конфиге с эфемерным портом и было снято в `finally`;
системных изменений нет.

## Первая ошибка и границы

| Поле | Значение |
| --- | --- |
| Первая ошибка | **нет** (103 passed, 0 failed, 0 skipped) |
| `XRAY_CONFIG` / `SNI_ROUTE` | **PASS**, резервный сценарий `BLOCKED` не потребовался: Xray 26.11.9 доступен |
| Рецептура авто-запуска | карточка просит зарегистрировать на ThinkCentre рецептуру проверки SNI через локальный Xray; в этом одноразовом проходе рецептура не регистрировалась (вне рамок приёмки), отмечено как ограничение |
| Состояние шлюза | на момент прогона перехват уже был включён (состояние HEALTHY, конфиг `$HOME`-независимый `/etc/xgw/config.toml`); прогон ничего в нём не менял — контрольная сумма конфигурации до и после совпала |
| Границы | только непривилегированные тесты, временный конфиг и loopback; полный JUnit сохранён на ThinkCentre, в отчёт не публикуется; временное дерево (~99 МБ) удалено |

## Итог

Карточка `5335c1cb…`, кандидат `07fe2c46…` (родитель `62036bec…`, предок `ef0ef9da…`, бандл
`af517935…`) закреплены, **`PIN=PASS`**. **`CONFIG=PASS`** (`sniffing_route_only` по умолчанию,
пустой/пользовательский список исключений, откат при неверных типах), **`GENERATOR=PASS`**
(TUN и TPROXY обоих семейств, локальные HTTP/SOCKS в Standalone, пустой список не попадает в
JSON), **`XRAY_CONFIG=PASS`** (Xray 26.11.9 принял конфиг), **`SNI_ROUTE=PASS`** (ClientHello
ушёл по правилу домена и дошёл до исходного IP, хотя DNS указывал на другой адрес).
Приёмка: **103 passed за 5.25 с**, пропусков нет. Первой ошибки нет; рабочие интерфейсы,
правила и службы не изменялись.
