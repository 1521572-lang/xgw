# ThinkCentre · S1 · политика перехваченных DNS-запросов

Один непривилегированный проход по заданию S1 (волна S): кандидат с политикой перехваченного
DNS прошёл закрепление и приёмку на Ubuntu 24.04 LTS с Xray 26.11.9. Проверка использовала
временный конфиг и loopback-резолвер, рабочие интерфейсы, правила и службы не задействованы.
`PIN=PASS`: SHA-256 бандла совпал, `bundle verify` прошёл, кандидат `3d0bb09d` и родитель
`07fe2c46` (принятый S2) сверены, обязательный предок `ef0ef9da` подтверждён. **`CONFIG=PASS`**
— булев `suppress_doh_discovery` читается с умолчанием `true`, неверный тип даёт предупреждение
и возврат к умолчанию. **`XRAY_CONFIG=PASS`** — `xray run -test` принял все шесть сочетаний
VPN, `pool_all`, Standalone и параметра обнаружения. **`DISCOVERY=PASS`** — для двух точных
имён обнаружения A/AAAA получают NXDOMAIN при включённом параметре, в том числе AAAA при
стратегии `UseIPv4`; при выключении действуют обычные правила семейства. **`NON_IP=PASS`** —
SVCB, HTTPS, TXT, MX, SRV и PTR получают REFUSED при обоих значениях параметра, а контрольный
UDP-сокет не получил исходных пакетов. **`REGRESSION=PASS`** — контракты конфигурации,
генератора, Tailscale и существующие проверки стратегии A/AAAA прошли. Приёмка:
**175 passed, 0 skipped, 0 failed за 24.0 с**. Первой ошибки нет.

| Поле | Значение |
| --- | --- |
| ID | `p1-wave-s1-xray-dns-2026-12-06-3d0bb09d` |
| SHA ТЗ (коммит публикации) | `ee375a131af989065bf26ba300afe8f9e637940b` |
| Кандидат | `3d0bb09d8d430eefe1e30a3014ec13e93a5c1974` |
| Родитель | `07fe2c46d3eff29f3665d6b38917d534c3a26127` (принятый S2) |
| Обязательный предок | `ef0ef9da5ce458479697fcce419c212f8d4854b0` |
| Ветка бандла | `refs/heads/test/wave-s1-xray-dns-20261206` |
| SHA-256 бандла | `6d5da9a4afcf417c571549308daa7cdcc20d00931e1f2fca00ccde7a140e9c6f` — **совпал** |
| ОС / архитектура | Ubuntu 24.04.5 LTS, amd64 (`x86_64`), ядро `7.0.0-44-generic`, Python 3.12.3 |
| Xray | 26.11.9 (`676eaf6`, go1.27.3 linux/amd64) |
| Время UTC | 2026-12-06T05:13Z — 05:25Z |
| Режим | непривилегированный; временный конфиг и loopback-резолвер, рабочие интерфейсы и службы не задействованы |
| Тестовый Python | venv-интерпретатор с pytest 9.1.1 |

| Фаза | Итог |
| --- | --- |
| `PIN` | **PASS** — бандл/кандидат/родитель/предок, `bundle verify` |
| `CONFIG` | **PASS** — умолчание `true`, откат и предупреждение при неверном типе |
| `XRAY_CONFIG` | **PASS** — шесть сочетаний режима и параметра приняты Xray 26.11.9 |
| `DISCOVERY` | **PASS** — NXDOMAIN для двух имён обнаружения, включая AAAA при `UseIPv4`; при выключении — обычные правила |
| `NON_IP` | **PASS** — REFUSED для SVCB/HTTPS/TXT/MX/SRV/PTR; исходные пакеты не пересылаются |
| `REGRESSION` | **PASS** — 175 тестов, пропусков нет |

## Подготовка (`PIN`)

| Проверка | Результат |
| --- | --- |
| `git fetch origin <TASK>` и `git show <TASK>:…/xgw-wave-s1-xray-dns.bundle` | **PASS** |
| SHA-256 бандла (`sha256sum -c`) | **совпал** (`6d5da9a4…`) |
| `git bundle verify` | **PASS** (содержит `refs/heads/test/wave-s1-xray-dns-20261206`, требует `ef0ef9da…`) |
| `fetch` из бандла и `rev-parse FETCH_HEAD` | **PASS** |
| Кандидат / родитель | `3d0bb09d…` / `07fe2c46…` — **совпали** |
| Обязательный предок `ef0ef9da` | `merge-base --is-ancestor` — **PASS** |
| Извлечение дерева (`git archive`) | **PASS** |

Кандидат — `fix: keep intercepted DNS requests within the configured resolver policy` (7 файлов,
+154/−8): `src/xgw/config.py`, `src/xgw/generator/builder.py`, `config.example.toml`, золотой
фикстур и три тестовых файла.

## Конфигурация (`CONFIG`)

| Проверка | Результат |
| --- | --- |
| Умолчание `suppress_doh_discovery` | `True` (`config.py`) |
| Пустой `[dns]` | значение `true`, предупреждений нет |
| Явно `true` / `false` | `true` / `false`, предупреждений нет |
| Неверный тип (`"false"` строкой) | **откат** к `true` + предупреждение `dns.suppress_doh_discovery` |

Проверено `test_suppress_doh_discovery_config` (4 набора); загрузка конфига не падает.

## Конфиг Xray (`XRAY_CONFIG`)

Скрипт карточки собрал конфиг в трёх режимах и проверил его `xray run -test` через
`validate_config`:

| Режим | `suppress=True` | `suppress=False` |
| --- | --- | --- |
| `vpn` (`zapret2.mode=off`, без пула) | **PASS** | **PASS** |
| `pool_all` (`zapret2.mode=off`, весь дом через пул) | **PASS** | **PASS** |
| `standalone` | **PASS** | **PASS** |

Все шесть сочетаний приняты Xray 26.11.9 (`validate_config` → `True`).

## Политика обнаружения (`DISCOVERY`)

| Проверка | Результат |
| --- | --- |
| Имена обнаружения | `_dns.resolver.arpa`, `use-application-dns.net` (точное совпадение) |
| `dns.hosts` при включённом параметре | оба имени → `#3` (NXDOMAIN) |
| Правило `dns-out` при включённом параметре | `return` `rCode=3`, `qType=1,28`, `domain=full:<имя>` — **до** выбора семейства |
| `use-application-dns.net` A, `suppress=True` | **NXDOMAIN (3)** |
| `use-application-dns.net` A, `suppress=False` | **обычный ответ (0)** |
| `_dns.resolver.arpa` AAAA при стратегии `UseIPv4`, `suppress=True` | **NXDOMAIN (3)** — несмотря на выключенный AAAA |
| `_dns.resolver.arpa` AAAA при `suppress=False` | **обычные правила семейства (0)** |
| Комбинации в прогоне | `suppress∈{True,False}` × `strategy∈{UseIP,UseIPv4}` — 4 случая, все **PASS** |

Проверка шла на реальном локальном Xray через loopback-вход `dns-in` и временный конфиг.

## Неадресные запросы (`NON_IP`)

В `dns-out` правила: `hijack` для A/AAAA и `return rCode=5` (REFUSED) для остальных типов —
исходный пакет не пересылается напрямую. Проверено на локальном Xray:

| Тип запроса | Код | Результат |
| --- | --- | --- |
| SVCB (64) | `generic.example.test` | **REFUSED (5)** |
| HTTPS (65) | `generic.example.test` | **REFUSED (5)** |
| TXT (16) | `generic.example.test` | **REFUSED (5)** |
| MX (15) | `generic.example.test` | **REFUSED (5)** |
| SRV (33) | `generic.example.test` | **REFUSED (5)** |
| PTR (12) | `17.2.0.192.in-addr.arpa` | **REFUSED (5)** |
| Контрольный UDP-сокет «вышестоящего» резолвера | — | **исходных пакетов не получил** (`BlockingIOError`) |

Все шесть типов дали REFUSED при `suppress=True` и `suppress=False` (4 прогона:
`strategy∈{UseIP,UseIPv4}` × `suppress∈{True,False}`).

## Регрессия (`REGRESSION`)

| Набор | Тестов | Итог |
| --- | --- | --- |
| `tests/test_config.py` | 63 | **PASS** |
| `tests/test_generator.py` (включая `test_intercepted_dns_refuses_raw_forwarding_and_controls_discovery`) | 43 | **PASS** |
| `tests/test_tailscale.py` | 31 | **PASS** |
| `tests/test_tailscale_t2.py` | 27 | **PASS** |
| `tests/test_api_integration.py` (4 NON_IP + 6 стратегий A/AAAA) | 10 | **PASS** |
| `tests/test_apply_live.py::test_installed_version_and_validation` | 1 | **PASS** |
| **Итого** | **175** | **175 passed, 0 skipped, 0 failed, 24.0 с** |

## Первая ошибка и границы

| Поле | Значение |
| --- | --- |
| Первая ошибка | **нет** (175 passed, 0 failed, 0 skipped) |
| Зависимые фазы | `BLOCKED` не потребовался: Xray 26.11.9 доступен, все шесть сочетаний приняты |
| Рецептура авто-запуска | карточка просит зарегистрировать на ThinkCentre рецептуру проверки политики DNS с локальным Xray; в этом одноразовом проходе рецептура не регистрировалась (вне рамок приёмки), отмечено как ограничение |
| Состояние шлюза | на момент прогона перехват уже был включён (HEALTHY); прогон ничего в нём не менял — контрольная сумма `/etc/xgw/config.toml` до и после совпала |
| Границы | только непривилегированные проверки, временный конфиг и loopback; полный JUnit сохранён на ThinkCentre, в отчёт не публикуется; временное дерево удалено |

## Итог

Карточка `ee375a13…`, кандидат `3d0bb09d…` (родитель `07fe2c46…` — принятый S2, предок
`ef0ef9da…`, бандл `6d5da9a4…`) закреплены, **`PIN=PASS`**. **`CONFIG=PASS`** (умолчание
`true`, откат при неверном типе), **`XRAY_CONFIG=PASS`** (шесть сочетаний VPN/`pool_all`/
Standalone и параметра обнаружения приняты Xray 26.11.9), **`DISCOVERY=PASS`** (NXDOMAIN для
двух имён, включая AAAA при `UseIPv4`; при выключении — обычные правила), **`NON_IP=PASS`**
(REFUSED для SVCB/HTTPS/TXT/MX/SRV/PTR, исходные пакеты не уходят), **`REGRESSION=PASS`**
(175 тестов, пропусков нет). Первой ошибки нет; рабочие интерфейсы, правила и службы не
изменялись.
