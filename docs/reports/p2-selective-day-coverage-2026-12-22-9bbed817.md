# ThinkCentre · P2 · Полнота суточной записи Selective для T12

**Итог — PASS.** `PARENT` — **26/26 passed** (50 исключено `-k test_elapsed_and_reset_pair_alone`, 6,68 с): штатный `client.analyze` показывает 86 400 с и одну пару отметок сброса бюджета, не выдавая `day_record_complete`. `TARGET` — **76/76 passed** (13,36 с): те же 26 журналов отвергнуты как неполные с точными причинами, плюс два журнала штатного формата на виртуальных часах, четыре сценария истечения CDN, пять проверок границ и 13 проверок непригодных файлов. `REGRESSION` — **168/168 passed** (8,15 с) по семи модулям; `AUDIT=PASS ELAPSED_ONLY=26 TARGET=76 REGRESSION=168`. `PIN`, `TREE` (710/710, история 16/0 и 41/0), `TARGET_HEADS`, `IMAGE`, `PACKAGES`, `OFFLINE_GUEST`, `ENVIRONMENT`, `CLEANUP`, `SHUTDOWN` — PASS. `HOST_SUDO`, `PRIORITY_CHANGE`, `UNIT_QT_RERUN`, `HOST_READY`, `HOST_RELOAD`, `LIVE_MEDIA`, `APPLY` — `SKIPPED`; **`DAY_SELECTIVE=NOT_RUN`**. Реальные монитор, системный таймер, плеер, запросы, панель и рабочие журналы не использовались; `SYSTEMD_RELOAD_PENDING` остаётся за владельцем. `day_record_complete` относится только к полноте записи и не доказывает непрерывную доступность сервиса, воспроизведение или работу обычного VPN.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-selective-day-coverage-2026-12-22-9bbed817` |
| SHA ТЗ | `0293c8b2cd9ac9f79e09f60f1d2f6ea7c39cbf2a` |
| Кандидат | `9bbed8171543eea93450debc19a7aa0571e200e2` |
| Родитель | `914d1a65402b33434448bf882bbbb53b78ee0bd0` |
| Предыдущий отчёт и ТЗ | `53302f6d155d8b450d7d75ad7a36334e3e7bf644` (MD `4d0245203bb9403951cb59cad387d67a2a737c9eed8c6fee0adb1fc93773341c`, JSON `5817101a158eb1e87e4c2c75798079fb489d64e10a3c62bff7c6053c4bb8656d`) и `0fcb6b807b691557931ad272b5ff1fedf0b5b5a0` |
| Отчёт репетиции архивов | `3d82b624c58a83b994be010b698f3876e45f0f11` (MD `0039d8024bd1f126ca1e2d574528137de057e061a4f49efc075a00ed61bf2a0c`, JSON `0d135a87fa2d0aa4422fca7819e15bbd8a07e682da326e9e192f04a8179aacd8`) |
| Ветка и SHA-256 бандла | `refs/heads/codex/selective-day-coverage-20261222`; `2b2a3f365adf8ebea14467d51c2a1332e9374bb92ebb160de83b7e873887b637` — `bundle verify` OK, `list-heads` = кандидат |
| SHA-256 candidate.tar | `47921662da29ea98f9cbe64c05c2601b9347d550a500c26077f2281bd4bb4766`; изменены 2 файла: новый `docs/helpers/selective_day_evidence.py` `7da7475b…`, `tests/test_selective_day_evidence.py` `be704435…`; `src/` не менялся относительно принятого `2c511d82` |
| SHA-256 parent.tar | `4267e4e7b3b465507386f4724ee0312da142aedbffdf2b4da309a492a8479699` |
| SHA-256 `sources.sha256` | `170c7923ea0f78e7beb8d2bf0584bcd96efe62a97f0bfe5bcd0c497c8f5f58ea` |
| Принятый qcow2 / кеш Qt | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747`; `unit-qt-base.qcow2` `5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb`; `unit-qt-environment.txt` `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89`; запись `dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253` — не менялись |
| Три JUnit | `PARENT.xml` `86a20be107a4266ad8d478282d08f3e76482b40edaf078f3eacdd4a9fd5c53a4`; `TARGET.xml` `78fdd66e73708c59ec7b6f1c262a36511df0b47b0f395201ab2eb3d82b3ad305`; `REGRESSION.xml` `4d8f2fc96ad9e1f741610983c753120bad9a77de3d4fc1ee9bde80c9dbaa4bd4` |
| Новый последовательный журнал | `serial.log` `2a632ee5fbc9e873f50dd5c65e729f598401ee244ed7a680bad3cafe43564ba5` |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, x86_64, QEMU 8.2.2, Python 3.12.3; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, SQLite 3.45.1, pytest 8.4.2, PyQt6 6.6.1, Qt 6.4.2; `boot_id` до/после совпал (`BOOT_ID_SAME=1`), значение не публикуется |
| Окно VM | 14:54:16–14:55:46Z (1 мин 30 с; старт гостя 14:54:55Z); `POWEROFF_REQUEST` 14:55:41Z, QEMU вышел 14:55:46Z |

## Результаты по фазам

| Фаза / поле | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | SHA ТЗ, `task^` = `53302f6d…`, `report^` = `0eef6472…`, `report^^` = `0fcb6b80…`; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = кандидат; изменены 2 файла; `src` не менялся относительно принятого `2c511d82`; `tests/test_selective_day_evidence.py` `be704435…`; отчёт `3d82b624…` в истории; `candidate.tar`, `parent.tar`, `unit-qt-environment.txt`, `sources.sha256`, образ и кеш сверены; `shutdown.py` сверен; оверлей создан из Qt-кеша |
| `TREE` | **PASS** | `TREE_RC=0`, `ok=true`; `release_inputs` 710/710, `added/removed/changed=[]`; от `2c511d82` — `candidate_only=16`, `target_only=0`; от `30bff0ad` — `candidate_only=41`, `target_only=0` |
| `TARGET_HEADS` | **MATCH** | `main` и `integration/proton-ui-20261211` — обе `30bff0adb238e87b833bdc267fc7cb5741235d5e` |
| `IMAGE` | **PASS** | принятый qcow2 и Qt-кеш сверены до/после; гость с `-nic none` (только `lo`), вход `readonly=on` и `ro,noatime`; `qemu-img check` — 0 ошибок (0,73 % allocated, 13,75 % fragmented, end offset 158 400 512) |
| `PACKAGES` | **PASS** | `noble_vm_baseline.sh --prepare-offline-guest`: `PACKAGES=PASS`, `RUNTIME=PASS`, `KERNEL_CVE/USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS` |
| `OFFLINE_GUEST` | **PASS** | `OFFLINE_GUEST=PASS`; сетевого адаптера в госте нет |
| `ENVIRONMENT` | **PASS** | `noble_qt_environment.sh` до/после совпал с `unit-qt-environment.txt` |
| `PARENT` | **PASS (граница прежней проверки)** | RC=0, **26/26 passed**, 50 deselected, 0 failed/errors/skipped за 6,68 с; только новый модуль скопирован в дерево родителя; все 26 журналов дают `elapsed_seconds=86 400` и `utc_boundary_sample_pairs=1`, поля `day_record_complete` нет |
| `TARGET` | **PASS** | RC=0, **76/76 passed**, 0 failed/errors/skipped за 13,36 с; 26 прежних примеров отвергнуты как неполные, 50 новых: 26 отказов зачёта, 2 положительных журнала, 4 сценария истечения, 5 границ, 13 непригодных файлов |
| `REGRESSION` | **PASS** | RC=0, **168/168 passed**, 0 failed/errors/skipped за 8,15 с: `test_desync_monitor_budget` 23, `test_desync_monitor_expiry` 26, `test_desync_monitor_policy` 12, `test_desync_monitor_queue` 43, `test_desync_monitor_recovery` 36, `test_zapret2_panel` 22, `test_desync_jobs` 6 |
| `AUDIT` | **PASS** | `AUDIT RC=0`, `AUDIT=PASS ELAPSED_ONLY=26 TARGET=76 REGRESSION=168`; RC-строки ровно 0/0/0; 26 идентификаторов PARENT совпали с 26 отказами `test_partial_day_rejected`, родительское множество входит в TARGET; 0 ошибок/пропусков; внешних соединений и открытия панели не было |
| `CLEANUP` | **PASS** | `CLEANUP=PASS`, `WORKDIR_REMOVED=1`, `LEFTOVER_TMP_DIRS=0`, `LEFTOVER_PROCESSES=0`; процессы `Xvfb`, `xvfb-run`, `dbus-run-session`, `pytest`, `test_selective_day_evidence`, `selective_day_evidence`, `selective_vpn_seek`, `mpv`, `curl` — 0; `INPUTS_AFTER_RC=0`, `BOOT_ID_SAME=1`, `XGW_ABSENT=1`; `GUEST_CHECK_RC=0` |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (`POWEROFF_RC=0`), QEMU RC=0; `qemu-img check` — 0 ошибок; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, `qemu_exit=0`, `image_check_exit=0`, ошибок диска до/после 0/0 |
| `HOST_SUDO` | **SKIPPED** | на хосте `sudo` не выполнялся; привилегированные действия — только внутри гостя |
| `PRIORITY_CHANGE` | **SKIPPED** | приоритет и класс планирования QEMU не менялись (`nice=0`); `renice`/`chrt` не применялись |
| `UNIT_QT_RERUN` | **SKIPPED** | полный Unit и Qt, прежние маршруты, сборка, установка и откат не повторялись |
| `HOST_READY` | **SKIPPED** | проверка готовности рабочего шлюза не выполнялась; `SYSTEMD_RELOAD_PENDING` остаётся открытым |
| `HOST_RELOAD` | **SKIPPED** | команды systemd и обращения к рабочему шлюзу, панели, настройкам, трафику, снимкам и журналам на хосте не выполнялись |
| `LIVE_MEDIA` | **SKIPPED** | настоящие монитор, системный таймер, плеер, запросы, Xray, zapret2, curl, сеть и рабочие журналы не использовались; проверены только синтетические записи и локальный вывод Python |
| `APPLY` | **SKIPPED** | сборка, переустановка, перезапуск, слияние, тег и выпуск не выполнялись; успешная проверка не даёт разрешения менять рабочий шлюз |

## Граница прежней проверки и 26 отказов зачёта

`PARENT` подтверждает: на 26 журналах штатный `client.analyze` видит ровно
86 400 с и одну пару отметок сброса бюджета, но не выносит решения о полноте
записи. `TARGET` для тех же 26 случаев (те же идентификаторы) возвращает
`day_record_complete=false` с причиной:

| Случаи | `issues` | Неподтверждённые секунды |
| --- | --- | ---: |
| `missing_minute` | `sampling_gap` | 120 |
| `ten_minutes` | `sampling_gap` | 600 |
| `duplicate`, `rewind` | `clock_not_increasing` | 60 |
| `api` | `api_error` | 120 |
| `new_key` | `different_revision` | 120 |
| `off`, `standalone`, `auto`, `unknown_engine` | `mode_mismatch` | — |
| `stale`, `mismatch` | `unconfirmed_policy` | — |
| `status_old`, `status_future` | `invalid_status_time` | — |
| `status_rewound` | `status_rewound` | — |
| `status_unknown` | `unknown_state` | — |
| `same_stamp` | `transition_without_new_status` | — |
| `bad_expiry` | `invalid_deadline` | — |
| `no_budget`, `wrong_balance` | `budget_unavailable` | — |
| `new_limit`, `counter_reset` | `budget_intervals_unconfirmed` | — |
| `midnight` | `utc_rollover_unconfirmed` | — |
| `initial_fallback`, `no_range`, `expired_start` | `start_unconfirmed` | — |

Во всех 26 случаях `elapsed_seconds=86 400`, сумма секунд состояний,
переходов и неподтверждённых равна суткам. Так покрыты разрывы 120 и 600 с,
смена ревизии, ошибка API, возврат часов/счётчика, несогласованный бюджет,
неверная граница UTC и отсутствие исходного подтверждённого диапазона.

## Два положительных журнала (`selective/off` и `selective/auto`)

Формат реального монитора на виртуальных часах: **1 441 отсчёт**, одна
подтверждённая смена UTC, два дня бюджета. Состояния: **86 100 с active**
(86 400 − 300), **60 с fallback**, **60 с blocked**, **180 с переходов**,
**0 неподтверждённых секунд**. Причина fallback — `worker_down` (60 с);
`fallback_seconds_by_reason={"worker_down":60}`. `day_record_complete=true`,
`issues={}`, `playback_verified=false`, `ordinary_vpn_verified=false`.
Входные байты файла до и после анализа совпали; анализ не открывает сессию
панели и не делает запросов.

## Истечение CDN и границы окна

**Истечение CDN (4):** `fallback`, `blocked`, `no_reaction`, `private_reason`
— наблюдаемое пересечение срока ровно одно; подтверждённые реакции:
`fallback`→`{"fallback":1}`, `blocked`→`{"blocked":1}`, `no_reaction`→`{}`
(активных отсчётов после срока 721), `private_reason`→`{}` (причина
санирована в `unconfirmed`, 43 200 с fallback). Во всех четырёх
`day_record_complete=true`: наблюдаемое истечение CDN и реакция демона —
разные величины; запись полна и без реакции.

**Границы окна (5):** `short` (1 440 строк) — `active=DAY−60`, неполный;
`tail` (оборванная последняя строка) — 1 441 отсчёт,
`issues={"unfinished_line":1}`, неполный; `overshoot` — `elapsed=DAY+1`,
полный; `repeated` (повтор `observed_at` при разных `at`) — 1 440
подтверждённых проб, полный; `rollover` — одна смена UTC, полный.

**Непригодные файлы (13):** отсутствует, пустой, слишком большой (>16 МиБ),
слишком много строк, доступен другим (0644), каталог, символическая ссылка,
битый JSON, дублирующийся ключ, булево время, NaN, не объект, не-UTF-8 —
все возвращают ровно `{"day_record_complete":false,
"error":"invalid_or_unavailable_journal"}` с кодом 2; анализ не обращается к
панели.

**Приватность:** вывод не содержит имени/пути файла, приватных тегов, ключа
конфигурации, адресов, имени видеосервиса и `observed_at`; входные байты не
изменяются; `Client` подменён запрещающей заглушкой. Разбирается только
закрытый файл JSONL с минутным шагом, обычный файл с правами без групповых и
прочих битов, ограниченный 16 МиБ и числом строк; символические ссылки и
каталоги отвергаются.

## Артефакты и SHA-256

| Артефакт | Результат | SHA-256 |
| --- | --- | --- |
| `PARENT.xml` | 26/26 passed, 50 deselected | `86a20be107a4266ad8d478282d08f3e76482b40edaf078f3eacdd4a9fd5c53a4` |
| `TARGET.xml` | 76/76 passed | `78fdd66e73708c59ec7b6f1c262a36511df0b47b0f395201ab2eb3d82b3ad305` |
| `REGRESSION.xml` | 168/168 passed | `4d8f2fc96ad9e1f741610983c753120bad9a77de3d4fc1ee9bde80c9dbaa4bd4` |
| `PARENT.log` / `TARGET.log` / `REGRESSION.log` | — | `f5e7dd3244e8758b9e047422381fc1d45612831d528322b21898f07944202e7f` / `1057b95dd3f24ce3a9b8ac5772bc90c2b6066907e7a75a61c8c0f55611616c25` / `e43c041ed2cf504d8d871475e9172bd475af2c45a0ba4b67cc4e9cc1696d53af` |
| `AUDIT.log` | `AUDIT=PASS ELAPSED_ONLY=26 TARGET=76 REGRESSION=168` | `f6ca689f13c388da42910a3158dc111b32d66928c5e733dbfb94fce55c0c6be3` |
| `rc.log` / `JUNIT-AUDIT.log` | оба PASS | `ad7c321fdd0ff2f9abe7d12e4413c42a1250b22babe6fd1865450f7bde031562` / `887b34ce5b824e4d7e1172935483bb158e97171c717550e8b3c6321b4860309c` |
| `card-BC.log` / `cleanup.log` | — | `e5cf7afebd4ffb8c920d9dfbb9bf6f12df2407fc9425c8253f4ef2c6a5134e92` / `016cf338b449e6f536ba20b8cacb29a63ae5fd3c790de46d09b4f53f56415d61` |
| `serial.log` / `IMAGE-CHECK.log` / `SHUTDOWN.json` | — | `2a632ee5fbc9e873f50dd5c65e729f598401ee244ed7a680bad3cafe43564ba5` / `ebdf7627d641f60ba0b782b8729019a70ad343c9289c5d91c50ea5a4fcc993dc` / `b766c513806e94a79166ff09fd5bb16eddfc043523c8cfabaeea5578ae61b305` |
| `TREE.json` | — | `b703daf088235f318be2c0e51e7cad9f5f445a0da0540b89a1b01a02cfe13254` |
| `candidate.tar` / `parent.tar` | — | `47921662…` / `4267e4e7…` |

## Изоляция, сохранность и выключение

Гость запущен с `-nic none` (только `lo`), входной диск — `readonly=on` и
`ro,noatime`; внешних обращений не было. Проверены только синтетические
записи и локальный вывод Python; настоящие монитор, системный таймер, плеер,
запросы, панель, Xray, zapret2, сеть и рабочие журналы не использовались.
Входные суммы сверены после (`INPUTS_AFTER_RC=0`); принятый qcow2, Qt-кеш,
архивы и сохранённые XML не изменились; `boot_id` до/после совпал (значение
не публикуется). Временный рабочий каталог, диски, seed, оверлей и pin-каталог
удалены; процессов и временных каталогов нет; XGW не установлен. JUnit, логи
групп, `AUDIT.log`, JSON, журналы и исходные материалы сохранены локально. На
хосте `sudo`, `renice`/`chrt`, команды systemd и обращения к рабочему шлюзу не
выполнялись. Пути, URL, IP, настройки, приватные строки и сырые XML в отчёт не
включены.

## Вывод

**Итог — PASS.** `PARENT` 26/26 (86 400 с и одна пара сброса бюджета, без
вердикта о полноте), `TARGET` 76/76 (26 отказов зачёта, 2 положительных,
4 истечения, 5 границ, 13 файлов), `REGRESSION` 168/168 по семи модулям;
`AUDIT=PASS ELAPSED_ONLY=26 TARGET=76 REGRESSION=168`.
`DAY_SELECTIVE=NOT_RUN`. Подтверждены: `selective/off` и `selective/auto` —
1 441 отсчёт, 86 100 с active, 60 с fallback, 60 с blocked, 180 с переходов,
0 неподтверждённых секунд, одна смена UTC; отказы при разрывах 120/600 с,
смене ревизии, ошибке API, возврате часов/счётчика, несогласованном бюджете,
неверной границе UTC и отсутствии исходного диапазона; различие наблюдаемого
истечения CDN и реакции демона (`no_reaction` и санированная причина);
оборванная последняя строка; сохранность входных байтов, отсутствие секретов
и обращений к панели. `PIN`, `TREE` (710/710, история 16/0 и 41/0), `IMAGE`,
`CLEANUP`, `SHUTDOWN` — PASS. `HOST_SUDO`, `PRIORITY_CHANGE`,
`UNIT_QT_RERUN`, `HOST_READY`, `HOST_RELOAD`, `LIVE_MEDIA`, `APPLY` —
SKIPPED; `SYSTEMD_RELOAD_PENDING` остаётся за владельцем. `day_record_complete`
не доказывает доступность сервиса, воспроизведение или обычный VPN; реальные
полевые этапы T04/T12 остаются открытыми.
