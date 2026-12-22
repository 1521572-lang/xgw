# ThinkCentre · P2 · Одновременная проверка Selective и HTTPS через подписку

**Итог — PASS.** `PARENT` — **20/20 passed** (56 исключено `-k test_media_alone_does_not_check_ordinary_https`, 2,67 с): прежний анализатор подтверждает маршрут плеера отдельно (`SELECTIVE_CONFIRMED`) и не содержит `control_route`. `TARGET` — **76/76 passed** (3,98 с): те же 20 случаев отвергнуты совместной проверкой с точными причинами, плюс 4 положительных сценария, 21 проверка непригодных окон/файлов, 7 имитаций запроса и 4 проверки условий запуска. `REGRESSION` — **434/434 passed** (69,35 с) по двенадцати модулям; `AUDIT=PASS MEDIA_ONLY=20 TARGET=76 REGRESSION=434`. `PIN`, `TREE` (710/710, история 13/0 и 38/0), `TARGET_HEADS`, `IMAGE`, `PACKAGES`, `OFFLINE_GUEST`, `ENVIRONMENT`, `CLEANUP`, `SHUTDOWN` — PASS. `HOST_SUDO`, `PRIORITY_CHANGE`, `UNIT_QT_RERUN`, `HOST_READY`, `HOST_RELOAD`, `LIVE_MEDIA`, `APPLY` — `SKIPPED`; реальные sample/шлюз/плеер/curl/Xray/zapret2, сеть и приватные журналы не использовались; `SYSTEMD_RELOAD_PENDING` остаётся за владельцем. Успех на синтетических данных не закрывает полевой T04/T12.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-selective-split-control-2026-12-22-37651e04` |
| SHA ТЗ | `35add20e9934339744b0765e5b476b5e6334e3c9` |
| Кандидат | `37651e0405d4ff6e8918dd35946546333bcdc64e` |
| Родитель | `ebdc637a075587db0bcf46478e24a21bc155e346` |
| Предыдущий отчёт и ТЗ | `340c1d4f29f8b7e5b98e0579151ced643a381fdf` (MD `a16663e6be68582924054e3033d2580dc623a5790a64ce1af198a8c9c15b5fe8`, JSON `23a73c4a66b6f13dcfc86147ba2a35280d56cce35d0208b34cbd31f0efe8b39c`) и `b4e98bf99054f5c84313641976b1ecf06025d8e1` |
| Отчёт репетиции архивов | `3d82b624c58a83b994be010b698f3876e45f0f11` (MD `0039d8024bd1f126ca1e2d574528137de057e061a4f49efc075a00ed61bf2a0c`, JSON `0d135a87fa2d0aa4422fca7819e15bbd8a07e682da326e9e192f04a8179aacd8`) |
| Ветка и SHA-256 бандла | `refs/heads/codex/selective-split-control-20261222`; `40026874a679cfda3cf50a0433eebe4bb0afb3f2435a98d6a423f0dcec4001c6` — `bundle verify` OK, `list-heads` = кандидат |
| SHA-256 candidate.tar | `ce58f52a95a10987a757e68e1f30234f54f24ae6dd217b688b4ff992b0f7137b`; изменены 3 файла: `docs/helpers/selective_flow_evidence.py` `98e2b92e…`, новый `docs/helpers/selective_split_evidence.py` `e4ff7482…`, `tests/test_selective_split_evidence.py` `cda45cd6…`; `src/` не менялся относительно принятого `2c511d82` |
| SHA-256 parent.tar | `af8c52112ba787f628299a099595327f75c8ca3f9e9984b0aad9183f77fdb39a` |
| SHA-256 `sources.sha256` | `9b7d98b46843199b8d1b32fa1579f0fdf667ad1ed1ae85c168a1580ce5c675bd` |
| Принятый qcow2 / кеш Qt | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747`; `unit-qt-base.qcow2` `5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb`; `unit-qt-environment.txt` `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89`; запись `dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253` — не менялись |
| Три JUnit | `PARENT.xml` `e9a8599561d98f4e86e41d9c5f5c9f03ac7312dbe633b6ed2b4218bc6b3a0de7`; `TARGET.xml` `7fafd9f8605c0906c180f4e5032768635e81d16cee72106a94800daa9fb9d8be`; `REGRESSION.xml` `cd105ed98584ad1b008258bbcc8853b2ca5f50faa4a82b4d881aee294255ab6d` |
| Новый последовательный журнал | `serial.log` `5d169b16dcb239d3484a9c7c0ffa59b2a8dc954841780de9595bc6475d24ded9` |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, x86_64, QEMU 8.2.2, Python 3.12.3; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, SQLite 3.45.1, pytest 8.4.2, PyQt6 6.6.1, Qt 6.4.2; `boot_id` до/после совпал (`BOOT_ID_SAME=1`), значение не публикуется |
| Окно VM | 10:44:33–10:46:54Z (2 мин 21 с; старт гостя 10:45:16Z); `POWEROFF_REQUEST` 10:46:51Z, QEMU вышел 10:46:54Z |

## Результаты по фазам

| Фаза / поле | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | SHA ТЗ, `task^` = `340c1d4f…`, `report^` = `343a750b…`, `report^^` = `b4e98bf9…`; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = кандидат; изменены 3 файла; `src` не менялся относительно принятого `2c511d82`; `tests/test_selective_split_evidence.py` `cda45cd6…`; отчёт `3d82b624…` в истории; `candidate.tar`, `parent.tar`, `unit-qt-environment.txt`, `sources.sha256`, образ и кеш сверены; `shutdown.py` сверен; оверлей создан из Qt-кеша |
| `TREE` | **PASS** | `TREE_RC=0`, `ok=true`; `release_inputs` 710/710, `added/removed/changed=[]`; от `2c511d82` — `candidate_only=13`, `target_only=0`; от `30bff0ad` — `candidate_only=38`, `target_only=0` |
| `TARGET_HEADS` | **MATCH** | `main` и `integration/proton-ui-20261211` — обе `30bff0adb238e87b833bdc267fc7cb5741235d5e` |
| `IMAGE` | **PASS** | принятый qcow2 и Qt-кеш сверены до/после; гость с `-nic none` (только `lo`), вход `readonly=on` и `ro,noatime`; `qemu-img check` — 0 ошибок (0,82 % allocated, 14,52 % fragmented, end offset 176 685 056) |
| `PACKAGES` | **PASS** | `noble_vm_baseline.sh --prepare-offline-guest`: `PACKAGES=PASS`, `RUNTIME=PASS`, `KERNEL_CVE/USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS` |
| `OFFLINE_GUEST` | **PASS** | `OFFLINE_GUEST=PASS`; сетевого адаптера в госте нет |
| `ENVIRONMENT` | **PASS** | `noble_qt_environment.sh` до/после совпал с `unit-qt-environment.txt` |
| `PARENT` | **PASS (граница прежнего критерия)** | RC=0, **20/20 passed**, 56 deselected, 0 failed/errors/skipped за 2,67 с; скопирован только новый тест; для всех 20 случаев прежний анализатор даёт `ok=true`, `flow_seek=SELECTIVE_CONFIRMED` и не содержит `control_route` |
| `TARGET` | **PASS** | RC=0, **76/76 passed**, 0 failed/errors/skipped за 3,98 с; 20 прежних случаев сохранены, из них 20 отвергнуты совместной проверкой (`test_control_rejects_false_split`), 4 положительных, 21 непригодное окно/файл, 7 запросов-имитаций, 4 условия запуска |
| `REGRESSION` | **PASS** | RC=0, **434/434 passed**, 0 failed/errors/skipped за 69,35 с: `test_selective_admission` 23, `test_selective_vpn_range` 9, `test_standalone_cdn_compare` 42, `test_youtube_telemetry` 43, `test_desync_route_evidence` 49, `test_media_range_proof` 33, `test_playback_seek_replay` 46, `test_selective_probe_watch` 56, `test_playback_seek_flow` 57, `test_selective_vpn_seek` 40, `test_desync_vpn_control` 15, `test_desync_lan_control` 21 |
| `AUDIT` | **PASS** | `AUDIT RC=0`, `AUDIT=PASS MEDIA_ONLY=20 TARGET=76 REGRESSION=434`; RC-строки ровно 0/0/0; попарно сверены 20 исходных случаев и 20 отказов совместной проверки, имена и состав групп; 0 отказов/ошибок/пропусков; внешних соединений и реального плеера не было |
| `CLEANUP` | **PASS** | `CLEANUP=PASS`, `WORKDIR_REMOVED=1`, `LEFTOVER_TMP_DIRS=0`, `LEFTOVER_PROCESSES=0`; процессы `Xvfb`, `xvfb-run`, `dbus-run-session`, `pytest`, `test_selective_split_evidence`, `selective_split_evidence`, `selective_vpn_seek`, `mpv`, `curl` — 0; `INPUTS_AFTER_RC=0`, `BOOT_ID_SAME=1`, `XGW_ABSENT=1`; `GUEST_CHECK_RC=0` |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (`POWEROFF_RC=0`), QEMU RC=0; `qemu-img check` — 0 ошибок; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, `qemu_exit=0`, `image_check_exit=0`, ошибок диска до/после 0/0 |
| `HOST_SUDO` | **SKIPPED** | на хосте `sudo` не выполнялся; привилегированные действия — только внутри гостя |
| `PRIORITY_CHANGE` | **SKIPPED** | приоритет и класс планирования QEMU не менялись (`nice=0`); `renice`/`chrt` не применялись |
| `UNIT_QT_RERUN` | **SKIPPED** | полный Unit и Qt, прежние маршруты, сборка, установка и откат не повторялись |
| `HOST_READY` | **SKIPPED** | проверка готовности рабочего шлюза не выполнялась; `SYSTEMD_RELOAD_PENDING` остаётся открытым |
| `HOST_RELOAD` | **SKIPPED** | команды systemd и обращения к рабочему шлюзу, панели, настройкам, трафику, снимкам и журналам на хосте не выполнялись |
| `LIVE_MEDIA` | **SKIPPED** | настоящие sample, шлюз, плеер, curl, Xray, zapret2, сеть и приватные журналы не использовались; проверены только синтетические записи и локальный вывод Python |
| `APPLY` | **SKIPPED** | сборка, переустановка, перезапуск, слияние, тег и выпуск не выполнялись; успешная проверка не даёт разрешения менять рабочий шлюз |

## Совместная проверка: 20 отказов на тех же данных

`PARENT` подтверждает границу прежнего критерия: все 20 синтетических случаев
дают `SELECTIVE_CONFIRMED` по одному плееру. Для тех же 20 случаев
`test_control_rejects_false_split` в `TARGET` даёт `ok=false`; при этом
`playback.flow_seek` остаётся `SELECTIVE_CONFIRMED`. Причины:

| Случаи | `reason` | Смысл |
| --- | --- | --- |
| `pool` | `subscription_unconfirmed` | выход пула; `control_route.outbound_role=pool` |
| `direct` | `subscription_unconfirmed` | прямой выход |
| `same` | `subscription_unconfirmed` | тег zapret2 вместо выхода подписки |
| `unknown` | `subscription_unconfirmed` | неизвестный тег |
| `duplicate` | `subscription_unconfirmed` | неоднозначная запись (два совпадающих события) |
| `wrong_socket`, `wrong_inbound`, `wrong_host`, `wrong_pid`, `wrong_boot` | `subscription_unconfirmed` | не совпал сокет, вход, имя, PID или boot |
| `out_of_time` | `subscription_unconfirmed` | событие вне времени запроса |
| `limit` | `subscription_unconfirmed` | короткий журнал достиг 512 строк; `control_route.state=journal_limit` |
| `partial` | `https_unconfirmed` | ответ не 200 (206) |
| `cutoff` | `https_unconfirmed` | ровно 128 КиБ без завершения |
| `failed` | `https_unconfirmed` | HTTPS не завершён |
| `outside` | `media_overlap_unconfirmed` | запрос разнесён по времени с окном роста счётчиков |
| `thin_overlap` | `media_overlap_unconfirmed` | пересечение только на один байт |
| `idle_tag` | `subscription_counters_unconfirmed` | счётчики нужного тега не выросли (рост только на другом выходе) |
| `no_tag_stats` | `subscription_counters_unconfirmed` | нет статистики нужного тега |
| `idle_media` | `selective_counters_unconfirmed` | не вырос счётчик zapret2 |

Для `pool` дополнительно зафиксирован `outbound_role=pool`; FreePool, прямой
выход, один и тот же тег zapret2, неизвестный тег, дубль и неверные
идентификаторы не подтверждают маршрут подписки. Пересечение считается по
интервалам; точное время отдельных пакетов по этим данным неизвестно.

## Положительные сценарии и непригодные окна

**Положительные (4):** `native` (основная подписка, Xray), `bridge` (мост
sing-box), `spare` (запасная подписка, Xray) и `background` (фоновые записи
журнала при верном окне). Во всех: `ok=true`, `https_complete=true`,
`media_overlap=true`, `playback.flow_seek=SELECTIVE_CONFIRMED`,
`control_route.outbound_role=subscription`, `counters_increased=true`, группа
`sing-box` только для моста, иначе `xray`. Все подходящие потоки плеера в
раннем интервале сопоставлены с zapret2; для одного сокета плеера требуется
не менее 32 КиБ прироста в замерах, пересекающих время запроса.

**Непригодные окна/файлы (21, все `ok=false` с непустой причиной):**
`untrusted_host`, `port` (нечисловой порт), `address` (не локальный адрес),
`clock` (сдвиг часов на 2 с), `epoch` (смена эпохи), `revision` (смена
конфигурации), `rule` (правило zapret2), `order` (переставленные снимки),
`wide` (широкое окно), `long_control` (слишком длинный контроль),
`stopped` (воспроизведение остановлено), `no_seek` (нет подтверждения
перемотки), `media_vpn` (медиа не через zapret2), `reset` (сброс счётчика),
`journal_limit` (общий журнал достиг 5000 строк), `large` (лишние 4 КиБ в
файле контроля) и пять случаев прав `0644` (`public-before`,
`public-control-before`, `public-control-after`, `public-after`,
`public-control`). Для `no_seek`, `stopped`, `media_vpn` и `journal_limit`
причина — `playback_or_route_unconfirmed`.

## Имитации запроса и защита вывода

**Запрос (7):** `valid` — код 0; `failed`, `empty` (0 байт), `limit`
(128 КиБ), `redirect` (302), `two` (два подключения), `none` (ни одного) —
код 2. Вызван ровно один запрос к локальному прокси-порту; опции:
`max_total=8`, `max_bytes=131072`, `keep_body=0`. Файл результата создаётся с
режимом без групповых/прочих битов; тело ответа в отчёт не попадает; в
выводе нет локального адреса и порта подключения.

**Условия запуска (4):** без явного `--live` — `SystemExit` с кодом 2;
порт 0; существующий файл; символическая ссылка — код 2, существующий файл
не изменён, запрос не выполнялся.

**Приватность:** в выводе проверки отсутствуют локальные адреса и порт,
имя контрольного хоста, теги пула/запасного/прокси, идентификатор загрузки,
временный путь, cookie/идентификаторы и тело ответа. Реальные
`http_get_via_proxy` и сетевые операции заменены запрещающими заглушками;
запрос берётся из записанного синтетического события.

## Артефакты и SHA-256

| Артефакт | Результат | SHA-256 |
| --- | --- | --- |
| `PARENT.xml` | 20/20 passed, 56 deselected | `e9a8599561d98f4e86e41d9c5f5c9f03ac7312dbe633b6ed2b4218bc6b3a0de7` |
| `TARGET.xml` | 76/76 passed | `7fafd9f8605c0906c180f4e5032768635e81d16cee72106a94800daa9fb9d8be` |
| `REGRESSION.xml` | 434/434 passed | `cd105ed98584ad1b008258bbcc8853b2ca5f50faa4a82b4d881aee294255ab6d` |
| `PARENT.log` / `TARGET.log` / `REGRESSION.log` | — | `87ec6870d5127b5aca1c9780400e6897ed6d7b25d28e19424ce833d86ef86d10` / `0ec57aa7a6d5d342309cecd87556dd3fef6756dd434e1e3ed3ca856c833d4064` / `642c24be8910ae4a15d3f570b88b00bf58802f2a74ad1339f63d2cfd81c45e4d` |
| `AUDIT.log` | `AUDIT=PASS MEDIA_ONLY=20 TARGET=76 REGRESSION=434` | `674e0b551d0649d283f667b6e46b998a93928c2a7dab62bfb98d88d924d579fb` |
| `rc.log` / `JUNIT-AUDIT.log` | оба PASS | `3f25e3c4e54d5d3d8136a516eb32d75705ac50a321f4a511cd74146f066c00c1` / `6fb81d4b871c3d523cb1e996315c75b4025cbeef26f035e510448040e01ec96d` |
| `card-BC.log` / `cleanup.log` | — | `d3a69c2a4079c41c279b9a5ec6b5b4f4d83b8fd1f69b667babce5cffdaeef7e8` / `51d5b6aa84f23197f2e26e5813f8c9c9af3bbc38427385f280dc7fefd0256951` |
| `serial.log` / `IMAGE-CHECK.log` / `SHUTDOWN.json` | — | `5d169b16dcb239d3484a9c7c0ffa59b2a8dc954841780de9595bc6475d24ded9` / `4e650b77eac2d7def605990342a231eb992f003d0a17231a7c131049a4dba52f` / `b766c513806e94a79166ff09fd5bb16eddfc043523c8cfabaeea5578ae61b305` |
| `TREE.json` | — | `5dc395746d656037a10599b054450ba94f17a8c89fe0e077887bbfdb7c0d2ff8` |
| `candidate.tar` / `parent.tar` | — | `ce58f52a…` / `af8c5211…` |

## Изоляция, сохранность и выключение

Гость запущен с `-nic none` (только `lo`), входной диск — `readonly=on` и
`ro,noatime`; внешних обращений не было. Проверены только синтетические
записи и локальный вывод Python; настоящие sample, шлюз, плеер, curl, Xray,
zapret2, сеть и приватные журналы не использовались. Входные суммы сверены
после (`INPUTS_AFTER_RC=0`); принятый qcow2, Qt-кеш, архивы и сохранённые XML
не изменились; `boot_id` до/после совпал (значение не публикуется). Временный
рабочий каталог, диски, seed, оверлей и pin-каталог удалены; процессов и
временных каталогов нет; XGW не установлен. JUnit, логи групп, `AUDIT.log`,
JSON, журналы и исходные материалы сохранены локально. На хосте `sudo`,
`renice`/`chrt`, команды systemd и обращения к рабочему шлюзу не выполнялись.
Пути, URL, IP, настройки, приватные строки и сырые XML в отчёт не включены.

## Вывод

**Итог — PASS.** `PARENT` 20/20 (граница прежнего критерия: отдельное
подтверждение плеера), `TARGET` 76/76 (20 отказов совместной проверки на тех же
данных + 4 положительных, 21 непригодное окно/файл, 7 имитаций запроса, 4
условия запуска), `REGRESSION` 434/434 по двенадцати модулям;
`AUDIT=PASS MEDIA_ONLY=20 TARGET=76 REGRESSION=434`. Подтверждены:
положительные исходы для основной и запасной подписки, моста sing-box и
фоновых записей; отказы для FreePool, прямого выхода, того же тега zapret2,
неизвестного тега, дубля, неверных идентификаторов, разнесённых запросов,
пересечения на один байт, роста счётчиков только на другом выходе, 512 строк
короткого журнала и 5000 строк общего, смены конфигурации, недостаточных прав
и подменённого запроса без утечки адресов/порта/тегов/тела. `PIN`, `TREE`
(710/710, история 13/0 и 38/0), `IMAGE`, `CLEANUP`, `SHUTDOWN` — PASS.
`HOST_SUDO`, `PRIORITY_CHANGE`, `UNIT_QT_RERUN`, `HOST_READY`, `HOST_RELOAD`,
`LIVE_MEDIA`, `APPLY` — SKIPPED; `SYSTEMD_RELOAD_PENDING` остаётся за
владельцем. Успех на синтетических данных не закрывает полевой T04/T12.
