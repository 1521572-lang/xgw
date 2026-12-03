# ThinkCentre · P2-OBS-14 · фаза отказа HTTPS-пробы на seqovl

Рабочее окно по карточке: закрепление нового клиента с отдельным числовым статусом CONNECT,
локальный контракт, сохранение тех же проб, что и в прошлом окне, и по одной попытке `selective` на
профиль с записью наблюдения **до** включения профиля. Профиль `seqovl` воспроизводимо уходит в
`fallback` с причиной `youtube_page_probe_failed`; проба страницы падает на фазе TLS с таймаутом
10.087 с и без зарегистрированного ответа CONNECT. Профиль `hostfakesplit_md5` допускается
(`youtube_transport_ok`), проба страницы успешна (`200`, 57 247 байт, фаза body), но короткий контроль
пути в этом прогоне дал положительную дельту правила и нулевую дельту `packet_ids` — `PATH_B=NO_HITS`.
Исходное состояние возвращено. Длинные серии, `COMPARE`, `DRAIN`, `LATENCY` — `NOT_RUN`.

| Поле | Значение |
| --- | --- |
| Задание | `P1-NFQUEUE-SELECTIVE-PROBE-EVIDENCE-THINKCENTRE-2026-12-03`, `42a5355de56b5d63b6077d988bd90e1f13b3f0d9` |
| Кандидат | `5e11c733a13b788520c475d18fb8224d51c496ff` |
| Родитель | `29b3a5f223474be995aad90dc5e554e20623b728` |
| SHA-256 бандла | `f96c45398dd1819c0d41602162dabe736ad7ff9daaf0c6b583177471ac8939da` |
| ОС | Ubuntu 24.04.5 LTS, amd64 (`x86_64`), Python 3.12.3 |
| Время UTC | 2026-12-03T09:27Z — 09:33Z |
| Согласие на окно | **да** (запуск согласован владельцем) |

| Этап | Итог |
| --- | --- |
| `PIN` | **PASS** |
| `LIVE_BASE` | **PASS** (4/4 файла совпали с рабочей установкой) |
| `CONTRACT` | **PASS** (1/1) |
| `WINDOW` | **PASS** |
| `SELECTIVE_READY` | **PASS** (пробы приняты) |
| Попытка A (`seqovl`): состояние | `fallback`, `youtube_page_probe_failed` |
| Попытка A: `EVIDENCE` | **PASS** (свежая проба текущего переключения) |
| `PATH_A` | **SKIPPED** (fallback) |
| Попытка B (`hostfakesplit_md5`): состояние | `active`, `youtube_transport_ok` |
| Попытка B: `EVIDENCE` | **PASS** |
| `PATH_B` | **NO_HITS** (Δ правила +160, Δ `packet_ids` 0) |
| `COMPARE` / `DRAIN` / `LATENCY` | **NOT_RUN** |
| `PROFILE_RESTORE` | **PASS** |
| `HOST_FIELDS` | **MATCH** |

## Закрепление, живая база и контракт

| Признак | Значение |
| --- | --- |
| SHA задания | карточка присутствует в закреплённой вершине, TASK совпал |
| SHA-256 бандла | совпал (`sha256sum -c` — `OK`), бандл из коммита задания |
| `git bundle verify` / импорт | `is okay`; `refs/heads/test/nfqueue-selective-probe-evidence-20261203` → `5e11c733` |
| Кандидат / родитель | `5e11c733` / `29b3a5f2` — совпали |
| `LIVE_BASE` | 4/4 файла родителя (`desync/client.py`, `desync/monitor_queue.py`, `desync/worker.py`, `watch/zapret2_control.py`) совпали с рабочей установкой |
| `CONTRACT` | `tests/test_desync_jobs.py::test_monitor_whitelist_excludes_private_payload` — `1 passed` за 2.69 с |

## Окно и пробы

Для обеих попыток использован один и тот же набор доменов (поддерживаемый предустановленный список),
одни и те же настройки и пробы, что и в предыдущем окне: страница YouTube Terms и CDN
`redirector.googlevideo.com/generate_204`. Сохранение пары прошло штатно, persistent-проба принята,
блокировка `selective` снята (`SELECTIVE_READY=PASS`).

Наблюдение запускалось **до** включения профиля (`monitor --seconds 120 --interval 15`), затем
включался `selective`; для каждой попытки зафиксированы переходы состояния.

| Попытка | Переходы состояния | Итог |
| --- | --- | --- |
| A (`seqovl`) | `pending/policy_changed` → `preparing/probe_inbound` → `preparing/nfqueue` → `fallback/youtube_page_probe_failed` | fallback |
| B (`hostfakesplit_md5`) | `pending/policy_changed` → `preparing/probe_inbound` → `preparing/nfqueue` → `active/youtube_transport_ok` | active |

## Пробы из приватного JSONL

Использованы только свежие пробы, относящиеся к переключению текущего профиля (`fresh=true`,
`policy_matched=true`, время начала позже момента переключения).

| Поле | A (`seqovl`) | B (`hostfakesplit_md5`) |
| --- | --- | --- |
| Состояние / причина | `fallback` / `youtube_page_probe_failed` | `active` / `youtube_transport_ok` |
| Время начала пробы страницы | 2026-12-03T09:27:09Z | 2026-12-03T09:29:34Z |
| `phase` / `kind` | `tls` / `timeout` | `body` / `ok` |
| `connect_http` | `0` (ответ CONNECT не зарегистрирован) | `0` (ответ CONNECT не зарегистрирован) |
| `http` | `0` | `200` |
| Байты | `0` | `57 247` |
| `elapsed_ms` | `10 087` | `562` |
| CDN-проба запускалась | нет | да |
| `EVIDENCE` | **PASS** | **PASS** |

Отдельно подтверждено, что клиент сохраняет числовой статус CONNECT отдельно от HTTP-ответа сайта:
в обеих попытках `connect_http=0`, при этом у B обычный HTTP-ответ `200` и полное тело, а у A обрыв
раньше — на фазе TLS с таймаутом.

## Короткий контроль пути

Для A (`fallback`) контроль пропущен — `PATH_A=SKIPPED`. Для B (устойчивый `active`) сняты фон и
короткая серия:

| Признак B | Значение |
| --- | --- |
| Фон: Δ правила / Δ `packet_ids` | 0 / 0 |
| Контроль: Δ счётчика правила NFQUEUE | **+160** |
| Контроль: Δ `packet_ids` | **0** |
| Поколение в пределах контроля | то же (series/epoch) |
| Короткая серия | страница `200`/57 247 Б ×3, CDN `204` ×2, прямое `.ru` `302` ×3, ошибок 0 |
| `PATH_B` | **NO_HITS** (положительна только дельта правила) |

Замечание: в прошлом окне у этого же профиля обе дельты были положительны (`PATH=PASS`); в этом
прогоне при том же профиле и поколении `packet_ids` не вырос, поэтому по строгому критерию карточки
зафиксировано `NO_HITS`.

## Восстановление и службы

**`PROFILE_RESTORE=PASS`:** режим выключен (`mode=off`, `state=off`, `fresh`, `policy_matched`),
выбранный профиль возвращён в исходный `hostfakesplit_md5`, исходный список доменов восстановлен,
пробы очищены; ревизия конфигурации совпала с исходной. Панель — `200`, контрольный HTTPS
к странице — `200` (57 247 байт). Шлюз `HEALTHY`.

**`HOST_FIELDS=MATCH`:** поля `LoadState`, `ActiveState`, `SubState`, `InvocationID`,
`ExecMainStartTimestampMonotonic`, `NRestarts` для `xgw.service`, `xgw-xray.service` и активных
`xgw-singbox*.service` до и после окна совпали.

## Первое расхождение

Расхождений в закреплении, живой базе, контракте и записи проб нет. Целевое расхождение
воспроизведено: `seqovl` при `selective` падает на страничной HTTPS-пробе (`phase=tls`,
`kind=timeout`, ~10.1 с, `connect_http=0`). Дополнительно в этом прогоне контроль пути у
`hostfakesplit_md5` дал `NO_HITS` (Δ правила +160 при Δ `packet_ids` 0) — отличается от прошлого
окна, где обе дельты были положительны; причина в рамках одного прогона не установлена.

## Остаток

- Использовать собранную пробу A (`phase=tls`, ~10 с, без CONNECT-ответа) для разбора причины отказа
  `seqovl` на страничной пробе; повторять допуск в следующем окне.
- Для B: повторить короткий контроль пути с более длинной серией/другим прямым назначением, чтобы
  получить положительные дельты обоих счётчиков (в прошлом окне это удалось).
- Длинные парные серии, `COMPARE`, `DRAIN`, `LATENCY` — после подтверждения пути для обоих профилей.

## Итог

`PIN` — **PASS**, `LIVE_BASE` — **PASS** (4/4), `CONTRACT` — **PASS** (1/1), `WINDOW` — **PASS**
(окно согласовано), `SELECTIVE_READY` — **PASS**. Попытка A (`seqovl`): `fallback`
`youtube_page_probe_failed`, `EVIDENCE=PASS` (проба: TLS/таймаут 10.1 с, `connect_http=0`, байт 0,
CDN не запускалась), `PATH_A=SKIPPED`. Попытка B (`hostfakesplit_md5`): `active`
`youtube_transport_ok`, `EVIDENCE=PASS` (проба: body/ok, `connect_http=0`, `http=200`, 57 247 байт,
CDN запускалась), `PATH_B=NO_HITS` (Δ правила +160, Δ `packet_ids` 0). `COMPARE`/`DRAIN`/`LATENCY` —
**NOT_RUN**. `PROFILE_RESTORE` — **PASS**, `HOST_FIELDS` — **MATCH**.
