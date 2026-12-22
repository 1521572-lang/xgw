# ThinkCentre · P2 · Подтверждение перемотки за край буфера по сохранённой записи

**Итог — PASS.** `PARENT` — **16/16 passed** (3,29 с; 30 исключено `-k legacy_consistency`), `TARGET` — **46/46 passed** (2,36 с), `REGRESSION` — **199/199 passed** (5,26 с) по шести модулям; `AUDIT=PASS LEGACY=16 TARGET=46 REGRESSION=199`. `PARENT`
подтвердил прежнюю проверку совпадения метрик даже при противоречивых
сведениях о перемотке (16 случаев: `ok=true`, `seek_observed=true`, нет
`differing_fields`, нет `seek_evidence`/`playback_verified`). `TARGET`
сохраняет 16 прежних случаев и добавляет 30: 16 журналов не подтверждают
перемотку в строгом режиме с точной причиной; три положительных окна
(120/300/900 с, буфер 6,5/6,5/600 с, смещение −2,75/+0,5/+2,75 с); четыре
случая, где перемотка не отменяет отказ воспроизведения/сводки; пять CLI и
два сценария записи с имитацией плеера. `PIN`, `TREE` (710/710, история 10/0
и 35/0), `TARGET_HEADS`, `IMAGE`, `PACKAGES`, `OFFLINE_GUEST`, `ENVIRONMENT`,
`CLEANUP`, `SHUTDOWN` — PASS. `HOST_SUDO`, `PRIORITY_CHANGE`,
`UNIT_QT_RERUN`, `HOST_READY`, `HOST_RELOAD`, `LIVE_MEDIA`, `APPLY` —
`SKIPPED`; реальные play/curl/mpv/Xray/zapret2, сеть и старые приватные
журналы не использовались; `SYSTEMD_RELOAD_PENDING` остаётся за владельцем.
Проверка не доказывает загрузку из сети или работу реального плеера.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-playback-seek-replay-2026-12-22-42cbfc98` |
| SHA ТЗ | `d08c9b9c89d4dc56aa23210286d24b50a1d470ab` |
| Кандидат | `42cbfc98efec95ec768d0e657dd3e4d2dd8191cb` |
| Родитель | `5f6d47028136415a9bcd0da5ca39dbe8f82cac4a` |
| Предыдущий отчёт и ТЗ | `0ecb165c1375f7270a72847633d7a0338af9370f` (MD `459249870929dfe9822ae51c745a3d334ec04fb3e7f344ffb6d0cff4db4ad68d`, JSON `d7e79ed45bad204ed3dc30b5fcaac3261e5b1f46db468f8ae8dc9a77a57b54a5`) и `f59a96b095c8e952aa0b1107ae179b724bb66b9a` |
| Отчёт репетиции архивов | `3d82b624c58a83b994be010b698f3876e45f0f11` (MD `0039d8024bd1f126ca1e2d574528137de057e061a4f49efc075a00ed61bf2a0c`, JSON `0d135a87fa2d0aa4422fca7819e15bbd8a07e682da326e9e192f04a8179aacd8`) |
| Ветка и SHA-256 бандла | `refs/heads/codex/playback-seek-replay-20261222`; `c37ae1819f6b95d78e852f339ee5f9caff75d6106e33c28cb88da90d96d6ce2e` — `bundle verify` OK, `list-heads` = кандидат |
| SHA-256 candidate.tar | `9714295a1a4522d6b2f9ad2056aa471f4a37c540a7f6bd0d22f3773bdd541664`; изменены 2 файла: `docs/helpers/headless_playback.py` `f1f290d8…`, `tests/test_playback_seek_replay.py` `dd7dbecf…`; `src/` не менялся относительно принятого `2c511d82` |
| SHA-256 parent.tar | `b4775ee1a542b54126de41649b5353ffe202cf52a635192ef0890b12053cdb8e` |
| SHA-256 `sources.sha256` | `6a9e4e809cab5346ac100fe45695cd0ed4b89945b5bc6a5e5004847c235479f9` |
| Принятый qcow2 / кеш Qt | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747`; `unit-qt-base.qcow2` `5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb`; `unit-qt-environment.txt` `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89`; запись `dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253` — не менялись |
| Три JUnit | `PARENT.xml` `5be252fd59e92675ceaac32d519e8cc999f2cc1bc0c6af709bd3967c69382b41`; `TARGET.xml` `ba3b193385660aca8d070ffa95d65246f5e4fbbb7983d159eb289213263af6a6`; `REGRESSION.xml` `3b902257e6195399b2e85c935d5af75b99d235acfea2d52e55ab489369e9fd44` |
| Новый последовательный журнал | `serial.log` `38d8fb1c7fac687bcffa6bb8d5f3738d1be7725fbaaec34bc9ab88c27b6d6308` |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, x86_64, QEMU 8.2.2, Python 3.12.3; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, SQLite 3.45.1, pytest 8.4.2, PyQt6 6.6.1, Qt 6.4.2; `boot_id` до/после совпал (`BOOT_ID_SAME=1`), значение не публикуется |
| Окно VM | 06:24:06–06:25:16Z (1 мин 10 с; старт гостя 06:24:43Z); `POWEROFF_REQUEST` 06:25:09Z, QEMU вышел 06:25:16Z |

## Результаты по фазам

| Фаза / поле | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | SHA ТЗ, `task^` = `0ecb165c…`, `report^` = `d996c742…`, `report^^` = `f59a96b0…`; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = кандидат; изменены 2 файла; `src` не менялся относительно принятого `2c511d82`; `tests/test_playback_seek_replay.py` `dd7dbecf…`; отчёт `3d82b624…` в истории; `candidate.tar`, `parent.tar`, `unit-qt-environment.txt`, `sources.sha256`, образ и кеш сверены; оверлей создан из Qt-кеша |
| `TREE` | **PASS** | `TREE_RC=0`, `ok=true`; `release_inputs` 710/710, `added/removed/changed=[]`; от `2c511d82` — `candidate_only=10`, `target_only=0`; от `30bff0ad` — `candidate_only=35`, `target_only=0` |
| `TARGET_HEADS` | **MATCH** | `main` и `integration/proton-ui-20261211` — обе `30bff0adb238e87b833bdc267fc7cb5741235d5e` |
| `IMAGE` | **PASS** | принятый qcow2 и Qt-кеш сверены до/после; гость с `-nic none` (только `lo`), вход `readonly=on` и `ro,noatime`; `qemu-img check` — 0 ошибок (0,72 % allocated, 13,83 % fragmented, end offset 154 664 960) |
| `PACKAGES` | **PASS** | `noble_vm_baseline.sh --prepare-offline-guest`: `PACKAGES=PASS`, `RUNTIME=PASS`, `KERNEL_CVE/USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS` |
| `OFFLINE_GUEST` | **PASS** | `OFFLINE_GUEST=PASS`; сетевого адаптера в госте нет |
| `ENVIRONMENT` | **PASS** | `noble_qt_environment.sh` до/после совпал с `unit-qt-environment.txt` |
| `PARENT` | **PASS** | RC=0, **16/16 passed**, 30 deselected (`-k legacy_consistency`), 0 failed/errors/skipped за 3,29 с; только новый файл тестов скопирован в дерево родителя `5f6d4702`; все 16 противоречивых журналов по-прежнему дают `ok=true`, `seek_observed=true`, `differing_fields` пуст и не содержат `seek_evidence`/`playback_verified` |
| `TARGET` | **PASS** | RC=0, **46/46 passed**, 0 failed/errors/skipped за 2,36 с; 16 прежних случаев + 16 строгих отказов, 3 положительных окна, 4 отказа воспроизведения/сводки, 5 CLI и 2 сценария capture-to-replay |
| `REGRESSION` | **PASS** | RC=0, **199/199 passed**, 0 failed/errors/skipped за 5,26 с: `test_selective_admission` 23, `test_selective_vpn_range` 9, `test_standalone_cdn_compare` 42, `test_youtube_telemetry` 43, `test_desync_route_evidence` 49, `test_media_range_proof` 33 |
| `AUDIT` | **PASS** | `AUDIT RC=0`, `AUDIT=PASS LEGACY=16 TARGET=46 REGRESSION=199`; RC-строки ровно `PARENT RC=0`, `TARGET RC=0`, `REGRESSION RC=0`; имена и группы сверены по JUnit; 0 отказов, ошибок и пропусков; внешних соединений и запуска реального плеера не было |
| `CLEANUP` | **PASS** | `CLEANUP=PASS`, `WORKDIR_REMOVED=1`, `LEFTOVER_TMP_DIRS=0`, `LEFTOVER_PROCESSES=0`; процессы `Xvfb`, `xvfb-run`, `dbus-run-session`, `pytest`, `test_playback_seek_replay`, `mpv`, `curl` — 0; `INPUTS_AFTER_RC=0`, `BOOT_ID_SAME=1`, `XGW_ABSENT=1`; `GUEST_CHECK_RC=0` |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (`POWEROFF_RC=0`), QEMU RC=0; `qemu-img check` — 0 ошибок; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, `qemu_exit=0`, `image_check_exit=0`, ошибок диска до/после 0/0 |
| `HOST_SUDO` | **SKIPPED** | на хосте `sudo` не выполнялся; привилегированные действия — только внутри гостя |
| `PRIORITY_CHANGE` | **SKIPPED** | приоритет и класс планирования QEMU не менялись (`nice=0`); `renice`/`chrt` не применялись |
| `UNIT_QT_RERUN` | **SKIPPED** | полный Unit и Qt, прежние маршруты, сборка, установка и откат не повторялись |
| `HOST_READY` | **SKIPPED** | проверка готовности рабочего шлюза не выполнялась; `SYSTEMD_RELOAD_PENDING` остаётся открытым |
| `HOST_RELOAD` | **SKIPPED** | команды systemd и обращения к рабочему шлюзу, панели, настройкам, трафику, снимкам и журналам на хосте не выполнялись |
| `LIVE_MEDIA` | **SKIPPED** | реальные play/curl/mpv, сеть, старые приватные журналы, Xray, zapret2 и захват не использовались; проверены только синтетические записи и локальный вывод Python |
| `APPLY` | **SKIPPED** | сборка, переустановка, перезапуск, слияние, тег и выпуск не выполнялись; успешная проверка не даёт разрешения менять рабочий шлюз |

## Строгий режим: отказы и положительные случаи

`_record` строит цель как `max(485.25, cached + 5)`; первая растущая позиция
720p от 5,25 с и последний кадр окна задают границы. Строгий `replay` требует
подтверждения перемотки не менее 480 с с выходом за край буфера и полного
окна `require_seek_window` секунд после неё; цель — в пределах 3 с от
фактической позиции; позиция растёт и находится вне буфера; первый кадр окна
и сводка должны совпасть с восстановленными по журналу.

| Случай (`PARENT`/`TARGET`) | Причина в строгом режиме |
| --- | --- |
| `empty`, `wrong_from`, `wrong_cache`, `wrong_target`, `wrong_landing`, `missing_summary` | `seek_mismatch` |
| `bad_summary` | `summary_mismatch` |
| `no_origin` (нет исходного измерения) | `request_missing` |
| `unknown_cache` | `cache_unknown` |
| `duplicate`, `bad_flag` | `invalid_phase` |
| `early` (раннее достижение цели) | `earlier_landing` |
| `reordered` | `invalid_timeline` |
| `not_advancing` | `landing_unconfirmed` |
| `landing_limit` (смещение +3 с) | `landing_unconfirmed` |
| `in_cache` (неверный конец буфера) | `landing_unconfirmed` |

Во всех 16 случаях `ok=false`, `playback_verified=true`, причина точная. В
`PARENT` те же данные без нового флага дают `ok=true` и не содержат полей
строгого вердикта — прежняя проверка совпадения метрик сохранена.

**Положительные окна (3):** `(120 с, буфер 6,5 с, смещение −2,75 с)`,
`(300, 6,5, +0,5)` и `(900, 600, +2,75)` — все `ok=true`,
`seek_evidence=verified`, `cache_buffer_below_5s=true`; цели 485,25 с и
605 с, отклонение меньше 3 с; позиция растёт вне буфера.

**Отказ воспроизведения/сводки (4):** `stalled` (пауза кэша), `failed`,
`stopped` (`mpv_or_seek_error`) и `changed` (уменьшено число сэмплов):
`seek_evidence=verified`, но `ok=false`, `playback_verified=false` —
подтверждённая перемотка не отменяет отказ воспроизведения или сводки.

**CLI (5):** `pass` — RC=0; `window` (окно 120 при требовании 300),
`missing` (нет события), `private` (файл доступен другим, режим 0644) и
`marker` (вместо события строка) — RC=2. Во всех случаях приватная строка и
локальный путь не попали в stdout/stderr, входные файлы не изменились;
`shutil.which`, `subprocess.Popen`, `socket.socket` и `read_format` заменены
на запрещающие заглушки — внешних процессов и сети нет.

**Capture-to-replay без плеера (2):** буфер 6,5 с → цель 485,25 с; буфер
600 с → цель 605 с; плеер только имитируется, команды ровно `loadfile` и
`seek <target> absolute+exact`, в зачётной фазе **136 измерений** и
**120 секунд** принятого времени; `replay` с `require_seek_window=120` даёт
`ok=true` и `seek_evidence=verified`.

## Артефакты и SHA-256

| Артефакт | Результат | SHA-256 |
| --- | --- | --- |
| `PARENT.xml` | 16/16 passed, 30 deselected | `5be252fd59e92675ceaac32d519e8cc999f2cc1bc0c6af709bd3967c69382b41` |
| `TARGET.xml` | 46/46 passed | `ba3b193385660aca8d070ffa95d65246f5e4fbbb7983d159eb289213263af6a6` |
| `REGRESSION.xml` | 199/199 passed | `3b902257e6195399b2e85c935d5af75b99d235acfea2d52e55ab489369e9fd44` |
| `PARENT.log` / `TARGET.log` / `REGRESSION.log` | — | `562e12a82b81999ae8776510071859b66d4a89c0401b1df11b38f6833d15b1fc` / `41618e7fcf58a8dd7cd74a2348fa7e428a0a326cf97472363bd63fb66d55ae13` / `db6eb0ba40f062886d5b26ebf47e9d2f6db736708b102af421792cf587f85e80` |
| `AUDIT.log` | `AUDIT=PASS LEGACY=16 TARGET=46 REGRESSION=199` | `746907b10eb8c0f0e50bd567755dc1b14564c57d2e680f341ffc3c84e9272c91` |
| `rc.log` / `JUNIT-AUDIT.log` | оба PASS | `a4f5a9f58f8f24fb2a9b06c05a4c4fa8d65b959b9edb8f3d27069a8de7e7c1dd` / `3287792deae20544e3fb6d3e089df1e481e88c73940f3d0b50480417f21edfaf` |
| `card-BC.log` / `cleanup.log` | — | `4c305709fcc74eb2dd125430c90ba8419a7902db9284edcf1d6465e0ce615ee3` / `b83ff2e6c1cf91691e6de348bdf8a9766b71b24deb422438109fb28658ed9c8b` |
| `serial.log` / `IMAGE-CHECK.log` / `SHUTDOWN.json` | — | `38d8fb1c7fac687bcffa6bb8d5f3738d1be7725fbaaec34bc9ab88c27b6d6308` / `2a10211bfb280958ef7ad66d76121ccf18b5d9e2abf5eceff8aa20a123d0abc1` / `b766c513806e94a79166ff09fd5bb16eddfc043523c8cfabaeea5578ae61b305` |
| `TREE.json` | — | `dc846a7575138e404a98bb5a8fb0673a4016b54882b894a77f09ee984825ce81` |
| `candidate.tar` / `parent.tar` | — | `9714295a…` / `b4775ee1…` |

## Изоляция, сохранность и выключение

Гость запущен с `-nic none` (только `lo`), входной диск — `readonly=on` и
`ro,noatime`; внешних обращений не было. Тесты работали только с
синтетическими записями и локальным выводом Python; реальные play/curl/mpv,
сеть, старые приватные журналы, Xray, zapret2 и захват не использовались.
Входные суммы сверены после (`INPUTS_AFTER_RC=0`); принятый qcow2, Qt-кеш,
архивы и сохранённые XML не изменились; `boot_id` до/после совпал (значение
не публикуется). Временный рабочий каталог, диски, seed, оверлей и pin-каталог
удалены; процессов и временных каталогов нет; XGW не установлен. JUnit, логи
групп, `AUDIT.log`, JSON, журналы и исходные материалы сохранены локально. На
хосте `sudo`, `renice`/`chrt`, команды systemd и обращения к рабочему шлюзу не
выполнялись. Пути, URL, IP, настройки, приватные строки и сырые XML в отчёт не
включены.

## Вывод

**Итог — PASS.** `PARENT` 16/16 (30 deselected, 3,29 с), `TARGET` 46/46
(2,36 с), `REGRESSION` 199/199 (5,26 с); `AUDIT=PASS LEGACY=16 TARGET=46
REGRESSION=199`. Строгий режим подтверждён: 16 отказов с точными причинами
(включая смещение +3 с, раннее достижение цели, отсутствие исходного
измерения и неверный конец буфера), три положительных окна, четыре отказа
воспроизведения/сводки, пять CLI с RC=2 для неверного окна/отсутствующего
события/доступного файла/подставленной строки и без утечки приватных данных,
два сценария capture-to-replay (цели 485,25 и 605 с, 136 измерений,
120 секунд). `PIN`, `TREE` (710/710, история 10/0 и 35/0), `IMAGE`,
`CLEANUP`, `SHUTDOWN` — PASS. `HOST_SUDO`, `PRIORITY_CHANGE`,
`UNIT_QT_RERUN`, `HOST_READY`, `HOST_RELOAD`, `LIVE_MEDIA`, `APPLY` —
SKIPPED; `SYSTEMD_RELOAD_PENDING` остаётся за владельцем. Проверка не
доказывает загрузку из сети или работу реального плеера.
