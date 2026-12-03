# ThinkCentre · рабочая проба TLS для Selective

Рабочее окно после приёмки поставки телеметрии TLS: по одной попытке `selective` на профиль с
мониторингом панели до включения профиля и экспортом одной свежей попытки штатным помощником.
У `seqovl` рабочая проба страницы воспроизвела `TLS_TIMEOUT` с заполненными метриками ожидания
(`limit`, `pre_tls_ms`, `budget_ms`, `wait_ms`) и нулевыми TCP-счётчиками; у `hostfakesplit_md5`
страница прошла (`PAGE_PASS`), CDN вернул `204`. Исходное состояние возвращено.

| Поле | Значение |
| --- | --- |
| Задание | `P1-NFQUEUE-SELECTIVE-LIVE-TLS-THINKCENTRE-2026-12-03`, `187e9549e9a53c243e7cb89749f80279dcb9d7b5` |
| Кандидат | `4c1e3f6f7346ebc71e2c6926d27f0904531aa707` |
| Установленная база | `eff172623763099b25565eb1affedb802134ffea` |
| SHA-256 бандла | `df8438337c3d567eb35f892148f57110289ea4073ee2a26d3400dc0e0b766244` |
| ОС | Ubuntu 24.04.5 LTS, amd64 (`x86_64`), Python 3.12.3; `xgw 0.2.0` |
| Время UTC | 2026-12-03T10:47Z — 10:53Z (мониторинг A 10:49:08Z—10:50:39Z, B 10:50:41Z—10:52:14Z) |
| Согласие на окно | **да** (задание на выполнение получено) |

| Этап | Итог |
| --- | --- |
| `PIN` | **PASS** |
| `LIVE_BASE` | **PASS** (4/4) |
| `CONTRACTS` | **PASS** (5 passed) |
| `WINDOW` | **PASS** |
| `LIVE_SEQOVL` | **`TLS_TIMEOUT`**, `EVIDENCE=PASS` |
| `LIVE_CONTROL` | **`PAGE_PASS`** (страница `200`), CDN `204`, `EVIDENCE=PASS` |
| `EVIDENCE` | **PASS** для обеих попыток |
| `PROFILE_RESTORE` | **PASS** |
| `HOST_FIELDS` | **MATCH** |
| `COMPARE` / `DRAIN` / `LATENCY` | **NOT_RUN** |

## A. Закрепление и допуск

| Признак | Значение |
| --- | --- |
| SHA задания | карточка присутствует в закреплённой вершине, TASK совпал |
| SHA-256 бандла | совпал (`sha256sum -c` — `OK`), бандл из коммита задания |
| `git bundle verify` / импорт | `is okay`; `refs/heads/test/nfqueue-selective-live-tls-20261203` → `4c1e3f6f` |
| Кандидат / установленная база | `4c1e3f6f` / `eff17262` — совпали |
| Отличие от установленной базы | в `src`, `packaging`, `third_party`, `vpn_ui`, `config.example.toml` изменений нет |
| `LIVE_BASE` | 4/4: `zapret2.py`, `watch/zapret2_control.py`, `desync/client.py`, `watch/checks.py` побайтно совпали с установленным деревом |
| `CONTRACTS` | 5 passed за 3.49 с (`test_selective_tls_evidence.py`, `test_monitor_keeps_only_sanitized_tls_wait`, `test_transport_probe_details_are_private_and_revision_bound`) |

## B. Попытки в окне

Методика: для каждого профиля выставлен профиль, запущен монитор панели на 90 секунд с интервалом
15 секунд, затем включён `selective`; после появления свежего `Active`/`fallback` зафиксирован ключ
политики (проверено: режим `selective`, `configured_strategy == selected_strategy == профиль`,
`fresh`, `policy_matched`), дождались окончания монитора и экспортировали одну свежую попытку штатным
помощником (`docs.helpers.selective_tls_evidence`) с окном времени этой попытки.

| Попытка | Профиль | Состояние | Ключ политики | Строк в журнале | `EVIDENCE` |
| --- | --- | --- | --- | --- | --- |
| A | `seqovl` | `fallback`, `youtube_page_probe_failed` | подтверждён | 7 | **PASS** |
| B | `hostfakesplit_md5` | `active`, `youtube_transport_ok` | подтверждён | 7 | **PASS** |

### Попытка A (`seqovl`) — `TLS_TIMEOUT`

| Поле | Значение |
| --- | --- |
| Итог попытки | `TLS_TIMEOUT`, `attempts=1` |
| Фаза / вид | `tls` / `timeout` |
| Время пробы | 10 188 мс |
| HTTP / байты | `0` / `0` |
| `connect_http` | `0` — в этой строке нет записанного ответа CONNECT |
| `tls_wait.limit` | `handshake` |
| `tls_wait.pre_tls_ms` | `185` |
| `tls_wait.budget_ms` | `10 000` |
| `tls_wait.wait_ms` | `10 001` |
| `tls_wait.tcp_sent_bytes` | `517` |
| `tls_wait.tcp_received_bytes` | `0` (ноль числом, не пропуск) |
| CDN | `null` — при неуспешной странице проба штатно пропускается |

Вывода о причине задержки сверх записанных измерений не делается: проба показывает, что после
CONNECT отправлено 517 байт, ответа не получено, и ожидание handshake исчерпало бюджет 10 000 мс.

### Попытка B (`hostfakesplit_md5`) — `PAGE_PASS`

| Поле | Страница | CDN |
| --- | --- | --- |
| Итог | `ok`, `PAGE_PASS` | `ok` |
| HTTP / байты | `200` / `57 247` | `204` / `0` |
| Фаза / вид | `body` / `ok` | `body` / `ok` |
| Время | 336 мс | 213 мс |
| `connect_http` | `0` | `0` |

## Восстановление и службы

**`PROFILE_RESTORE=PASS`:** режим выключен (`mode=off`, `state=off`, `fresh`, `policy_matched`),
выбранный профиль возвращён в исходный `hostfakesplit_md5`, исходный список доменов восстановлен,
пробы очищены; ревизия конфигурации совпала с исходной. Панель — `200`, контрольный HTTPS к
странице — `200` (57 247 байт), шлюз `HEALTHY`, версия `xgw 0.2.0`.

**`HOST_FIELDS=MATCH`:** поля `LoadState`, `ActiveState`, `SubState`, `InvocationID`,
`ExecMainStartTimestampMonotonic`, `NRestarts` для `xgw.service`, `xgw-xray.service` и активных
`xgw-singbox*.service` до и после окна совпали.

## Первое расхождение

Расхождений по существу нет: закрепление, живая база, контракты, обе попытки и возврат состояния
прошли с первого раза. Операционное замечание: первый запуск экспорта доказательств был выполнен с
неполным `PYTHONPATH` (модуль `docs` не находился); журналы и ключи политик сохранены, экспорт
повторён с корректным путём — на результаты попыток это не повлияло.

## Остаток

- Причина `TLS_TIMEOUT` у `seqovl` ограничена записанными метриками: CONNECT прошёл, отправлено
  517 байт, ответа нет, ожидание handshake — 10 000 мс; отдельный разбор — следующее задание.
- `COMPARE`, `DRAIN`, `LATENCY`, сравнение пропускной способности и повторные серии — **NOT_RUN**.

## Итог

`PIN` — **PASS**, `LIVE_BASE` — **PASS** (4/4), `CONTRACTS` — **PASS** (5/5), `WINDOW` — **PASS**.
`LIVE_SEQOVL` — **`TLS_TIMEOUT`** (`EVIDENCE=PASS`: `limit=handshake`, `pre_tls_ms=185`,
`budget_ms=10 000`, `wait_ms=10 001`, TCP 517 отправлено / 0 получено, `connect_http=0`, CDN
пропущен). `LIVE_CONTROL` — **`PAGE_PASS`** (`EVIDENCE=PASS`: страница `200`/57 247 Б, CDN `204`).
`PROFILE_RESTORE` — **PASS**, `HOST_FIELDS` — **MATCH**. `COMPARE`, `DRAIN`, `LATENCY` — **NOT_RUN**.
