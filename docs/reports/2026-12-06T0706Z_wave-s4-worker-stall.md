# ThinkCentre · S4 · обнаружение зависшего обработчика очереди

Один проход по заданию S4: непривилегированная приёмка контрактов обработчика и панели на
Ubuntu 24.04 amd64 плюс изолированный живой прогон очереди ядра в новых сетевом, mount- и
PID-пространствах имён (root нужен только для лабораторного стенда, дерево кандидата
извлекается во временный каталог и удаляется). `PIN=PASS`: SHA-256 бандла совпал,
`bundle verify` прошёл, кандидат `0d0c59d5`, родитель `2678f300` (принятый S3) и известный
предок `ef0ef9da` подтверждены. **`DETECTOR=PASS`** — тихое зависание и рост глубины
обнаруживаются только после двух полных окон; пустая очередь, продвижение вердиктов, сброс
счётчика, пропажа данных и новый сокет сбрасывают наблюдение. **`RECOVERY=PASS`** — Engine,
Selective и Standalone подтверждают остановку своего обработчика перед повторным запуском,
задержка берётся из `zapret2.retry_seconds`; при неподтверждённом stop Engine не запускает
замену. **`JOURNAL=PASS`** — один `queue_stalled` с глубиной и длительностью проходит через
курсор версии 1, снимок здоровых счётчиков убирается. **`WEB=PASS`** — панель показывает
причину, глубину и длительность (13 из 13 тестов node). **`NATIVE=PASS`** — живой стенд:
глубина 5, зависание 20 058 мс, поколение 1 → остановка → поколение 2, доставка контрольной
дейтаграммы 1, `NFQUEUE_STALL_LAB_OK`. **`GATEWAY=PASS`** — снимок FIB и хэши
`/etc/xgw/config.toml` и `/etc/xgw/panel.json` до и после совпали (`GATEWAY_UNCHANGED`).
Первой ошибки нет; пропуски — 4 теста предпроверки, которым нужен root-овый фикстур.

| Поле | Значение |
| --- | --- |
| ID | `p1-wave-s4-worker-stall-2026-12-06-0d0c59d5` |
| SHA ТЗ (коммит публикации карточки) | `5e934af3b2f758f96cffaff9037e952482d520b6` |
| Кандидат | `0d0c59d5a5300b3135c26c4aceca171693736e43` |
| Родитель · принятый S3 | `2678f3003f63d8ed5390e080fb7bb6bcf9768ef0` |
| Отчёт S3 | `56088b23eb804cdc16949aa34c7ced711a9f8420` |
| Известный предок бандла | `ef0ef9da5ce458479697fcce419c212f8d4854b0` |
| Ветка бандла | `refs/heads/test/wave-s4-worker-stall-20261206` |
| SHA-256 бандла | `69d2ebfb3caca058fd4f9bb85de8ec08a8d92343efb4ccf3f56b8fb2e76eac1e` — **совпал** |
| ОС / архитектура | Ubuntu 24.04.5 LTS, amd64 (`x86_64`), ядро `7.0.0-44-generic`, Python 3.12.3 |
| Время UTC | 2026-12-06T06:54Z — 07:06Z |
| Режим | A/B — обычный пользователь; C — изолированные net/mount/PID-namespace, временный каталог под `/run` |
| Тестовый Python | venv-интерпретатор с pytest 9.1.1; node v24.22.3 |

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | бандл/кандидат/родитель/предок, `bundle verify` |
| `DETECTOR` | **PASS** | два контракта окна зависания + сброс наблюдения |
| `RECOVERY` | **PASS** | Engine/Selective/Standalone, подтверждённый stop, пауза, следующее поколение |
| `JOURNAL` | **PASS** | `queue_stalled` через курсор версии 1, без здорового снимка |
| `WEB` | **PASS** | 13/13 node-тестов |
| `NATIVE` | **PASS** | `NFQUEUE_STALL_LAB_OK` |
| `GATEWAY` | **PASS** | `GATEWAY_UNCHANGED` |

## A. Закрепление (`PIN`)

| Проверка | Результат |
| --- | --- |
| SHA карточки из ветки отчётов (`git log -1 -- <карточка>`) | `5e934af3…` |
| `git merge-base --is-ancestor <task> FETCH_HEAD` | **PASS** |
| SHA-256 бандла (`sha256sum --strict -c`) | **совпал** (`69d2ebfb…`) |
| `bundle verify` и `fetch` из бандла | **PASS** (содержит `refs/heads/test/wave-s4-worker-stall-20261206`) |
| Кандидат / родитель | `0d0c59d5…` / `2678f300…` — **совпали** |
| `switch --detach` кандидата | **PASS** |

Кандидат — `fix: detect stalled NFQUEUE workers and recover owned leases [skip ci]`
(10 файлов, +426/−12): `desync/worker.py`, `desync/event_socket.py`, `nfqws2.py`,
`zapret2.py`, `watch/zapret2_control.py`, `ui/zapret2.js`, лабораторный helper и три
тестовых файла.

## B. Контракты обработчика и панели

### `DETECTOR`

| Проверка | Результат |
| --- | --- |
| `test_stall_requires_two_full_intervals_with_still_pending_packets` (2 набора: ровная очередь и растущая глубина) | **PASS** — событие `queue_stalled` только после двух окон по 10 с, `stalled_ms=20 000`, глубина из последнего наблюдения |
| `test_stall_is_reset_by_drain_progress_counter_wrap_or_uncertain_owner` (7 вариантов прерывания: продвижение вердиктов, сброс счётчика, обёртка счётчика, неуверенный владелец, чужой сокет, пропажа данных) | **PASS** — наблюдение сбрасывается, зависание не фиксируется |
| `test_netlink_drops_do_not_count_as_queue_progress` | **PASS** — дропы netlink не считаются продвижением |
| Сброс при новом сокете/поколении | **PASS** (в контрактах слота и курсорной проекции) |

### `RECOVERY`

| Проверка | Результат |
| --- | --- |
| `test_engine_waits_for_confirmed_stop_and_cooldown[True]` | **PASS** — `stop` → слот освобождён → пауза `retry_seconds` → `start`, поколение +1 |
| `test_engine_waits_for_confirmed_stop_and_cooldown[False]` | **PASS** — неподтверждённый `stop`: причина `worker_stop_failed`, замена не запускается, lease остаётся прежним до подтверждения |
| `test_selected_controller_closes_route_and_recovers_stalled_worker[selective]` | **PASS** — маршрут закрыт (`gate`), `stop`, затем `start` нового поколения |
| `test_selected_controller_closes_route_and_recovers_stalled_worker[standalone]` | **PASS** — то же для Standalone |
| `test_standalone_tick_closes_direct_route_until_xray_and_worker_recover` | **PASS** |
| `test_nfqws2_survives_reload_and_closes_on_shutdown` | **PASS** |
| `test_zapret2_tick_uses_api_and_restores_vpn_after_worker_death` | **PASS** |

### `JOURNAL`

| Проверка | Результат |
| --- | --- |
| `test_stalled_queue_event_survives_cursor_projection_without_a_healthy_sample` | **PASS** — событие `queue_stalled` с `pending_packets=3` и `stalled_ms=20 000` проходит через курсор версии 1; `queue_counters` без здорового снимка = `null` |
| Поля события | **PASS** — ровно `EVENT_FIELDS + STALL_FIELDS`; неверный тип глубины переводит ответ в `unavailable` |
| Снимок здоровых счётчиков | **PASS** — убирается (не подменяет данные зависания) |

### `WEB`

`node --test tests/test_zapret2_web_refresh.cjs`: **13 pass, 0 fail, 0 skipped, 0 todo**,
509 мс, код 0. В том числе «stalled queue journal shows backlog and elapsed time»,
«queue loss fields preserve zero and clear absent or stale observations»,
«overview displays verified queue depth and clears it when evidence is unavailable» —
панель показывает причину, глубину и длительность и очищает устаревшие данные.

### Сводка B

| Проверка | Значение |
| --- | --- |
| `CONTRACTS_EXIT` | **0** |
| JUnit | `tests=293`, `failures=0`, `errors=0`, `skipped=4`, время **24.7 с** |
| Подтесты | **32 subtests passed** |
| Пропуски | 4 × `test_preflight_validates_real_file_ownership_and_mode` — «requires an isolated root-owned preflight fixture»; изолированный root-овый сценарий выполнен в C |
| `WEB_EXIT` | **0** |

## C. Изолированная очередь ядра (`NATIVE`)

Стенд: временный каталог `/run/xgw-worker-diag.<rand>` (root), в него распакован `src/xgw`
кандидата; дочерний обработчик и UDP loopback подняты в новых сетевом, mount- и PID-
пространствах имён (`unshare --net --mount --pid --fork --kill-child=KILL --mount-proc`);
пауза применена к дочернему процессу внутри стенда; каталог удалён по `trap`. `/run` смонтирован
`noexec`, но исполняемых файлов оттуда не запускается — Python читает исходники, этого
достаточно. `libnetfilter_queue.so.1` доступна.

| Показатель | Значение |
| --- | --- |
| Случай «зависание» | поколение **1**, глубина **5** пакетов, длительность **20 058 мс** |
| Случай «восстановление» | поколение **2**, глубина **0**, доставлено **1** контрольная дейтаграмма на прежней очереди |
| Смена поколений | **1 → 2** (замена процесса подтверждена) |
| Итоговый маркер | **`NFQUEUE_STALL_LAB_OK`** |
| `NATIVE_EXIT` | **0** |
| `native.err` | пуст |

## `GATEWAY`

| Проверка | Результат |
| --- | --- |
| Снимок FIB (`fib.before` / `fib.after`) | **идентичны** (`cmp`) |
| Хэши `/etc/xgw/config.toml`, `/etc/xgw/panel.json` до/после | **совпали** (`sha256sum --check --status`) |
| Маркер | **`GATEWAY_UNCHANGED`** |
| Состояние шлюза | HEALTHY, перехват включён (как до прогона); прогон его не менял |

## Первая ошибка и границы

| Поле | Значение |
| --- | --- |
| Первая ошибка | **нет** — контракты, панель, живой стенд и сравнение шлюза успешны |
| Пропуски | 4 контракта предпроверки с root-овым фикстуром; закрыты изолированным прогоном C |
| `BLOCKED` | не применялось: namespaces, `sudo -n` и `libnetfilter_queue.so.1` доступны |
| Границы | измерение основано на наблюдаемых полях ядра; при fail-open часть ошибок доставки не видна в счётчике netlink, поэтому отчёт ограничен проверенными сценариями; полный JUnit и снимки шлюза оставлены в закрытом каталоге ThinkCentre; временное дерево и лабораторный каталог удалены |

## Итог

Карточка `5e934af3…`, кандидат `0d0c59d5…` (родитель `2678f300…`, отчёт S3 `56088b23…`,
предок `ef0ef9da…`, бандл `69d2ebfb…`) закреплены, **`PIN=PASS`**. **`DETECTOR=PASS`** —
два полных окна с ненулевой глубиной ловят тихое зависание и рост очереди, а продвижение
вердиктов, сброс счётчика, пропажа данных и новый сокет сбрасывают наблюдение.
**`RECOVERY=PASS`** — Engine, Selective и Standalone подтверждают остановку перед повторным
запуском, пауза из `zapret2.retry_seconds`, при неподтверждённом stop замены нет.
**`JOURNAL=PASS`** — один `queue_stalled` с глубиной и длительностью через курсор версии 1,
здоровый снимок убран. **`WEB=PASS`** — 13/13, панель показывает причину, глубину и
длительность. **`NATIVE=PASS`** — живой стенд: глубина 5, 20 058 мс, поколения 1→2,
контрольная дейтаграмма доставлена, `NFQUEUE_STALL_LAB_OK`. **`GATEWAY=PASS`** —
снимки FIB и настроек шлюза совпали. Пропусков в приёмке нет (4 контракта предпроверки
закрыты живым стендом C), первой ошибки нет; рабочие интерфейсы, правила и службы не изменялись.
