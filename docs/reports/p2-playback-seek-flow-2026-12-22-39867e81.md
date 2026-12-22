# ThinkCentre · P2 · Маршрут TCP-соединений плеера после перемотки

**Итог — PASS.** `PARENT` воспроизвёл **10** ожидаемых отказов
(`assert 1 == 0`, 10 failed, 47 deselected; 2,13 с); `TARGET` — **57/57**
passed (3,07 с); `REGRESSION` — **301/301** passed (7,14 с) по восьми
модулям; `AUDIT=PASS REPRODUCED=10 TARGET=57 REGRESSION=301`. В `TARGET`
десять исправленных случаев, пять проверок чтения сокетов, четыре
положительных варианта «маршрут + воспроизведение по одному чтению», 17
независимых вердиктов маршрута, 12 отказов при несогласованных данных, пять
проверок приватности/длительности, три неверных сочетания CLI и один
прежний диагностический режим. `PIN`, `TREE` (710/710, история 11/0 и 36/0),
`TARGET_HEADS`, `IMAGE`, `PACKAGES`, `OFFLINE_GUEST`, `ENVIRONMENT`,
`CLEANUP`, `SHUTDOWN` — PASS. `HOST_SUDO`, `PRIORITY_CHANGE`,
`UNIT_QT_RERUN`, `HOST_READY`, `HOST_RELOAD`, `LIVE_MEDIA`, `APPLY` —
`SKIPPED`; реальные play/curl/mpv/Xray/zapret2, сеть, старые приватные
журналы и рабочий шлюз не использовались; `SYSTEMD_RELOAD_PENDING` остаётся
за владельцем. Проверка относится к синтетическим записям и не подтверждает
реальный маршрут, загрузку или воспроизведение.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-playback-seek-flow-2026-12-22-39867e81` |
| SHA ТЗ | `b1c94216039bd633a3a94599992197eb3ea8395a` |
| Кандидат | `39867e81cf3c79dbec5654ba5a5016082a182664` |
| Родитель | `42cbfc98efec95ec768d0e657dd3e4d2dd8191cb` |
| Предыдущий отчёт и ТЗ | `a0ffb6b5b0fb3da8317f79f172dcb36aab457d4a` (MD `2b372e7f57b1ba215d2376109294c453941200ed12f009aa7141cb5d42734549`, JSON `4ceafe9e4e17bd41a9b2474529e01d920c1a4701f4255044528521d6cc5565ed`) и `d08c9b9c89d4dc56aa23210286d24b50a1d470ab` |
| Отчёт репетиции архивов | `3d82b624c58a83b994be010b698f3876e45f0f11` (MD `0039d8024bd1f126ca1e2d574528137de057e061a4f49efc075a00ed61bf2a0c`, JSON `0d135a87fa2d0aa4422fca7819e15bbd8a07e682da326e9e192f04a8179aacd8`) |
| Ветка и SHA-256 бандла | `refs/heads/codex/playback-seek-flow-20261222`; `d47a5925922d9b1e0ee597bf8109a7b244da29f0a0d66e4143557fa6f9c5cff8` — `bundle verify` OK, `list-heads` = кандидат |
| SHA-256 candidate.tar | `aab6a2f62202d684ab081a6deea4e13c23d759df4a1d62155d484e26e6bc7c37`; изменены 4 файла: `docs/helpers/headless_playback.py` `7215aeed…`, `docs/helpers/selective_flow_evidence.py` `e7beb287…`, `docs/helpers/selective_media_evidence.py` `814b7e1d…`, `tests/test_playback_seek_flow.py` `f394dd85…`; `src/` не менялся относительно принятого `2c511d82` |
| SHA-256 parent.tar | `9714295a1a4522d6b2f9ad2056aa471f4a37c540a7f6bd0d22f3773bdd541664` |
| SHA-256 `sources.sha256` | `859fa3617f021bdadd9beb19f47a1cbc1ef19e027bd22608dff3f5f78f2eba70` |
| Принятый qcow2 / кеш Qt | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747`; `unit-qt-base.qcow2` `5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb`; `unit-qt-environment.txt` `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89`; запись `dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253` — не менялись |
| Три JUnit | `PARENT.xml` `e32d37162010d2c64f94d285c5e16914ff439e49a91dc094ac0a66788a72e1e9`; `TARGET.xml` `cd87b58b73ac052ff05390157aefdca2242baa1dccdfae75cbf683acaef19f84`; `REGRESSION.xml` `f944242d1b387ec8f11163ff95aba12c81b8cd876d855a7fffa4d3fc2183c19b` |
| Новый последовательный журнал | `serial.log` `f817483380994c38d4c970756960171b809238a932ba60c258b9974a876b93ee` |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, x86_64, QEMU 8.2.2, Python 3.12.3; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, SQLite 3.45.1, pytest 8.4.2, PyQt6 6.6.1, Qt 6.4.2; `boot_id` до/после совпал (`BOOT_ID_SAME=1`), значение не публикуется |
| Окно VM | 09:54:07–09:55:23Z (1 мин 16 с; старт гостя 09:54:45Z); `POWEROFF_REQUEST` 09:55:17Z, QEMU вышел 09:55:23Z |

## Результаты по фазам

| Фаза / поле | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | SHA ТЗ, `task^` = `a0ffb6b5…`, `report^` = `751eb4ee…`, `report^^` = `d08c9b9c…`; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = кандидат; изменены 4 файла; `src` не менялся относительно принятого `2c511d82`; `tests/test_playback_seek_flow.py` `f394dd85…`; отчёт `3d82b624…` в истории; `candidate.tar`, `parent.tar`, `unit-qt-environment.txt`, `sources.sha256`, образ и кеш сверены; оверлей создан из Qt-кеша |
| `TREE` | **PASS** | `TREE_RC=0`, `ok=true`; `release_inputs` 710/710, `added/removed/changed=[]`; от `2c511d82` — `candidate_only=11`, `target_only=0`; от `30bff0ad` — `candidate_only=36`, `target_only=0` |
| `TARGET_HEADS` | **MATCH** | `main` и `integration/proton-ui-20261211` — обе `30bff0adb238e87b833bdc267fc7cb5741235d5e` |
| `IMAGE` | **PASS** | принятый qcow2 и Qt-кеш сверены до/после; гость с `-nic none` (только `lo`), вход `readonly=on` и `ro,noatime`; `qemu-img check` — 0 ошибок (0,41 % allocated, 15,36 % fragmented, end offset 88 014 848) |
| `PACKAGES` | **PASS** | `noble_vm_baseline.sh --prepare-offline-guest`: `PACKAGES=PASS`, `RUNTIME=PASS`, `KERNEL_CVE/USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS` |
| `OFFLINE_GUEST` | **PASS** | `OFFLINE_GUEST=PASS`; сетевого адаптера в госте нет |
| `ENVIRONMENT` | **PASS** | `noble_qt_environment.sh` до/после совпал с `unit-qt-environment.txt` |
| `PARENT` | **PASS (ожидаемое воспроизведение)** | RC=1, **10 failed, 0 passed**, 47 deselected (`-k test_reject_invalid_interval`), 0 errors/skipped за 2,13 с; все 10 — `assert 1 == 0` на `test_reject_invalid_interval`; в дерево родителя `42cbfc98` скопирован только новый файл тестов, помощники прежние |
| `TARGET` | **PASS** | RC=0, **57/57 passed**, 0 failed/errors/skipped за 3,07 с; 10 исправленных + 47 новых: чтение сокетов 5, совместное чтение 4, независимые вердикты 17, несогласованные данные 12, приватность/длительность 5, CLI 3, прежний диагностический режим 1 |
| `REGRESSION` | **PASS** | RC=0, **301/301 passed**, 0 failed/errors/skipped за 7,14 с: `test_selective_admission` 23, `test_selective_vpn_range` 9, `test_standalone_cdn_compare` 42, `test_youtube_telemetry` 43, `test_desync_route_evidence` 49, `test_media_range_proof` 33, `test_playback_seek_replay` 46, `test_selective_probe_watch` 56 |
| `AUDIT` | **PASS** | `AUDIT RC=0`, `AUDIT=PASS REPRODUCED=10 TARGET=57 REGRESSION=301`; RC-строки ровно `PARENT RC=1`, `TARGET RC=0`, `REGRESSION RC=0`; имена и причины отказов сверены по JUnit; 0 ошибок/пропусков; внешних соединений и запуска реального плеера не было |
| `CLEANUP` | **PASS** | `CLEANUP=PASS`, `WORKDIR_REMOVED=1`, `LEFTOVER_TMP_DIRS=0`, `LEFTOVER_PROCESSES=0`; процессы `Xvfb`, `xvfb-run`, `dbus-run-session`, `pytest`, `test_playback_seek_flow`, `mpv`, `curl` — 0; `INPUTS_AFTER_RC=0`, `BOOT_ID_SAME=1`, `XGW_ABSENT=1`; `GUEST_CHECK_RC=0` |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (`POWEROFF_RC=0`), QEMU RC=0; `qemu-img check` — 0 ошибок; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, `qemu_exit=0`, `image_check_exit=0`, ошибок диска до/после 0/0 |
| `HOST_SUDO` | **SKIPPED** | на хосте `sudo` не выполнялся; привилегированные действия — только внутри гостя |
| `PRIORITY_CHANGE` | **SKIPPED** | приоритет и класс планирования QEMU не менялись (`nice=0`); `renice`/`chrt` не применялись |
| `UNIT_QT_RERUN` | **SKIPPED** | полный Unit и Qt, прежние маршруты, сборка, установка и откат не повторялись |
| `HOST_READY` | **SKIPPED** | проверка готовности рабочего шлюза не выполнялась; `SYSTEMD_RELOAD_PENDING` остаётся открытым |
| `HOST_RELOAD` | **SKIPPED** | команды systemd и обращения к рабочему шлюзу, панели, настройкам, трафику, снимкам и журналам на хосте не выполнялись |
| `LIVE_MEDIA` | **SKIPPED** | реальные play/curl/mpv, сеть, старые приватные журналы, Xray, zapret2 и захват не использовались; проверены только синтетические записи и локальный вывод Python |
| `APPLY` | **SKIPPED** | сборка, переустановка, перезапуск, слияние, тег и выпуск не выполнялись; успешная проверка не даёт разрешения менять рабочий шлюз |

## Воспроизведение дефекта и исправление

`PARENT` запускает новый тест поверх неизменённого родителя `42cbfc98` с
`-k test_reject_invalid_interval`: 10 случаев падают на `assert 1 == 0` —
неполные или перекрывающиеся замеры сокета, дубли и разрыв зачётной фазы
давали ложное подтверждение приёма 32 КиБ:
`missing_left`, `missing_right`, `backwards_first`, `backwards_last`,
`overlap`, `duplicate_first`, `duplicate_last`, `phase_gap`, `bool_time`,
`nonfinite_time`. 47 новых случаев при этом исключены.

`TARGET` — 57/57: десять случаев исправлены; проверка уникальной пары
замеров сокета (`valid`, `missing`, `overlap`, `duplicate`, `owner`) даёт
интервалы только для `valid`; чтение сокетов со стороны шлюза и общий
однократный разбор записи подтверждены.

## Маршрут и воспроизведение по одной записи

**Совместное чтение (4).** На одной и той же записи и одном чтении
(`read_log` вызывается ровно один раз и удаляет файл после чтения):

| Теги | Режим | Вердикт | `ok` | `seek_evidence` / `playback_verified` | код |
| --- | --- | --- | --- | --- | ---: |
| `proxy-private` (Xray) | `vpn` | `VPN_CONFIRMED` | true | `verified` / true | 0 |
| `proxy-bridge` (sing-box) | `vpn` | `VPN_CONFIRMED` | true | `verified` / true | 0 |
| Xray + sing-box | `vpn` | `VPN_CONFIRMED` | true | `verified` / true | 0 |
| `xgw-zapret2` (Selective) | `selective` | `SELECTIVE_CONFIRMED` | true | `verified` / true | 0 |

В каждом положительном случае `flow_seek` совпал с ожидаемым, `groups`
содержит по одной записи на тег, `unmatched` пуст, приватные значения и
локальный путь не попали в вывод.

**Независимость вердикта маршрута (17 случаев, все code=2, `ok=false`):**

| Случай | `flow_seek` | Примечание |
| --- | --- | --- |
| `mixed` (Xray + Selective в VPN) | `UNEXPECTED_ROUTE` | смешанный маршрут |
| `direct` | `UNEXPECTED_ROUTE` | прямой маршрут |
| `partial` (удалено событие) | `PARTIAL` | `unmatched={"no_access_record":1}` |
| `rule` | `RULE_MISMATCH` | правило не соответствует режиму |
| `fallback` (Selective) | `UNEXPECTED_ROUTE` | — |
| `ambiguous`, `empty`, `wrong_port`, `too_late` | `INCONCLUSIVE` | — |
| `wrong_epoch`, `rotation` | `INCONCLUSIVE` | смена эпохи/конфигурации |
| `limit` (обрыв журнала на лимите) | `INCONCLUSIVE` | — |
| `too_little` (минус 1 байт) | `INCONCLUSIVE` | недостаточный прирост |
| `before_only`, `after_only` | `INCONCLUSIVE` | данных до перемотки/за снимком нет |
| `missing_seek` | `INCONCLUSIVE` | `reason=seek_unconfirmed` |
| `stopped` | `VPN_CONFIRMED` | `playback_verified=false`; отдельное подтверждение маршрута при общем отказе допустимо |

`playback_verified=true` во всех случаях, кроме `stopped`. Неизвестная
перемотка (`missing_seek`) исключает положительный вывод о маршруте.

**Несогласованные данные (12):** `wide`, `clock`, `player_clock`,
`capture`, `offset`, `reset`, `duplicate`, `overlap`, `peer`, `bad_list`,
`first_rule`, `last_rule` — все code=2, `flow_seek=INCONCLUSIVE`;
`reason=invalid_rule` для `first_rule`/`last_rule`, иначе `capture_window`.
Двойное чтение файла, раскрытие адресов/текста журнала и успешный код CLI
при общем отказе не допускаются.

**Приватность и длительность (5):** режим файлов `0644` у четырёх входов
(индексы 0–3) и окно 120 с при требуемых 300 — code=2, результат ровно
`{"state":"inconclusive","reason":"invalid_evidence"}`. Вывод не содержит приватных значений, адресов, портов, идентификаторов,
cookie/логинов и локального пути.

**CLI (3 + 1):** `--seek-summary` без новых флагов, `--expect-route vpn` без
сводки и `--observe-applied-change` с `vpn` — `SystemExit` с кодом 2. Прежний
диагностический вызов без новых ключей и с пустым журналом — code=0,
`state=inconclusive`, поля `flow_seek` нет.

## Артефакты и SHA-256

| Артефакт | Результат | SHA-256 |
| --- | --- | --- |
| `PARENT.xml` | 10 failed, 0 passed (ожидаемо), 47 deselected | `e32d37162010d2c64f94d285c5e16914ff439e49a91dc094ac0a66788a72e1e9` |
| `TARGET.xml` | 57/57 passed | `cd87b58b73ac052ff05390157aefdca2242baa1dccdfae75cbf683acaef19f84` |
| `REGRESSION.xml` | 301/301 passed | `f944242d1b387ec8f11163ff95aba12c81b8cd876d855a7fffa4d3fc2183c19b` |
| `PARENT.log` / `TARGET.log` / `REGRESSION.log` | — | `f18181120e6f88349adee5efc0d1e9826908f4a4a9ebd282f4116b2e2767bf54` / `f9aaea16981c2fb37db33fda59c6c16cbee8636f1553314e7f635e3fff4a4954` / `d25d20607da5fe54cbd89571bdef09437fd61e321b5a63240726bba1ea1177f0` |
| `AUDIT.log` | `AUDIT=PASS REPRODUCED=10 TARGET=57 REGRESSION=301` | `e8df37c6187cd5509bc7c793badaede70d831dcfa450b3dcc7c53f0f9af45a5e` |
| `rc.log` / `JUNIT-AUDIT.log` | оба PASS | `e7856603aafee49be30f3dd49f5597aa7391d5bd40b08939a337e33456a54840` / `0620f1a76ddbb73d4c76a6498e13eba5ad4859375a0fad2c85770b2e50f9a465` |
| `card-BC.log` / `cleanup.log` | — | `b50208fbbd19b91b042791f8432abd1385a1f5520dc410b7b0ef34bdb38e4f5d` / `fffe7d359ecdd9e606dd58750ab8e464077d55f422b843b3cb805679a726414b` |
| `serial.log` / `IMAGE-CHECK.log` / `SHUTDOWN.json` | — | `f817483380994c38d4c970756960171b809238a932ba60c258b9974a876b93ee` / `0c03c17b2ca3b54111b0f074d97fc1bf45d73be5370fd09e4011d2a327480477` / `b766c513806e94a79166ff09fd5bb16eddfc043523c8cfabaeea5578ae61b305` |
| `TREE.json` | — | `460400aaa09fe62e037de7f33df10babd8795d5051ed26de6145c525f4ac892b` |
| `candidate.tar` / `parent.tar` | — | `aab6a2f6…` / `9714295a…` |

## Изоляция, сохранность и выключение

Гость запущен с `-nic none` (только `lo`), входной диск — `readonly=on` и
`ro,noatime`; внешних обращений не было. Тесты работали только с
синтетическими записями, локальными файлами и stdin; реальные play/curl/mpv,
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

**Итог — PASS.** `PARENT` — 10 ожидаемых отказов `assert 1 == 0` (47
исключено, 2,13 с), `TARGET` — 57/57 (3,07 с), `REGRESSION` — 301/301 по
восьми модулям (7,14 с); `AUDIT=PASS REPRODUCED=10 TARGET=57 REGRESSION=301`.
Подтверждены: Xray, sing-box и их сочетание дают `VPN_CONFIRMED`, Selective —
`SELECTIVE_CONFIRMED`; смешанный/прямой/fallback — `UNEXPECTED_ROUTE`,
частичное совпадение — `PARTIAL`, несоответствие правила — `RULE_MISMATCH`;
смена эпохи, обрыв журнала, недостаточный прирост, данные до перемотки или за
снимком — `INCONCLUSIVE`; при остановленном воспроизведении маршрут может
быть подтверждён отдельно; неизвестная перемотка исключает положительный
вывод; двойного чтения, утечки адресов/текста и успешного CLI при общем
отказе нет. `PIN`, `TREE` (710/710, история 11/0 и 36/0), `IMAGE`, `CLEANUP`,
`SHUTDOWN` — PASS. `HOST_SUDO`, `PRIORITY_CHANGE`, `UNIT_QT_RERUN`,
`HOST_READY`, `HOST_RELOAD`, `LIVE_MEDIA`, `APPLY` — SKIPPED;
`SYSTEMD_RELOAD_PENDING` остаётся за владельцем. Проверка не подтверждает
реальный маршрут, загрузку или воспроизведение.
