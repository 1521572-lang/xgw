# ThinkCentre · P2 · Проверка возврата на подписку VPN

**Итог — PASS.** `PARENT` воспроизвёл **10 ложных успехов** — все 10 упали
на `assert 0 == 2` (21 исключено, 22,33 с); `TARGET` — **31/31 passed**
(30,02 с); `REGRESSION` — **518/518 passed** (136,13 с) по 15 модулям;
`AUDIT=PASS REPRODUCED=10 TARGET=31 REGRESSION=518`. В TARGET исправлены 10
случаев и добавлен 21: совместимость общего режима 4, доказательство подписки
3, запрет допуска при восстановлении 2, ожидание выключения без повторного
POST 6, приоритет маршрута над активным CDN 3, согласованность standalone 3.
`PIN`, `TREE` (710/710, история 14/0 и 39/0), `TARGET_HEADS`, `IMAGE`,
`PACKAGES`, `OFFLINE_GUEST`, `ENVIRONMENT`, `CLEANUP`, `SHUTDOWN` — PASS.
`HOST_SUDO`, `PRIORITY_CHANGE`, `UNIT_QT_RERUN`, `HOST_READY`, `HOST_RELOAD`,
`LIVE_MEDIA`, `APPLY` — `SKIPPED`; реальные сценарий шлюза, sample, плеер,
curl, Xray, zapret2, команды переключения, сеть и приватные журналы не
использовались; `SYSTEMD_RELOAD_PENDING` остаётся за владельцем. Автоматический
fallback и воспроизведение на рабочем шлюзе остаются открытыми; успех в VM не
закрывает T04/T12.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-selective-vpn-return-2026-12-22-48500d49` |
| SHA ТЗ | `4821d3b949d187c3aeb87454325e7c180381e1ad` |
| Кандидат | `48500d490f8eb66588881950d0143e9ae6e5b966` |
| Родитель | `37651e0405d4ff6e8918dd35946546333bcdc64e` |
| Предыдущий отчёт и ТЗ | `b9c6b72f1027eaba4220bce215090e1e68b690a2` (MD `e901dadadbb8066cb9ab5fb407937ce12093da4c46c1bd14cfe040ca0922db0d`, JSON `ed0c399cccf95670aa210e614f797e8308d1f252a821795eb0a7dc3a94b8ca39`) и `35add20e9934339744b0765e5b476b5e6334e3c9` |
| Отчёт репетиции архивов | `3d82b624c58a83b994be010b698f3876e45f0f11` (MD `0039d8024bd1f126ca1e2d574528137de057e061a4f49efc075a00ed61bf2a0c`, JSON `0d135a87fa2d0aa4422fca7819e15bbd8a07e682da326e9e192f04a8179aacd8`) |
| Ветка и SHA-256 бандла | `refs/heads/codex/selective-vpn-return-20261222`; `a0aeef736979b6651e72e021ec4b381aa1a6421c4c094ce15b74f602e20ae1c0` — `bundle verify` OK, `list-heads` = кандидат |
| SHA-256 candidate.tar | `b3445c429776f20677aff9f9629f2a2db211c6e2a1368d381c5dc087c7e5246c`; изменены 5 файлов: `docs/helpers/selective_admission.py` `94922126…`, `docs/helpers/selective_flow_evidence.py` `92579267…`, `docs/helpers/selective_vpn_seek.sh` `c94e863b…`, `tests/test_selective_admission.py` `df19f267…`, `tests/test_selective_vpn_return.py` `c35f11bc…`; `src/` не менялся относительно принятого `2c511d82` |
| SHA-256 parent.tar | `ce58f52a95a10987a757e68e1f30234f54f24ae6dd217b688b4ff992b0f7137b` |
| SHA-256 `sources.sha256` | `4608ba655315ac4266f27ea41b574f35b9bdeda96ee7e0bf486311ebdf00e5f5` |
| Принятый qcow2 / кеш Qt | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747`; `unit-qt-base.qcow2` `5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb`; `unit-qt-environment.txt` `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89`; запись `dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253` — не менялись |
| Три JUnit | `PARENT.xml` `2a4227cc10444bf51f5c01a014b4ef1fdd02e1bef1d9c2e5ea4aefa5df6ad464`; `TARGET.xml` `155e5fe0576879c86fe442abe1d76d336c0d3ffddb2b192d737ce48db298da19`; `REGRESSION.xml` `b90ce15d53d672d75ce36542bd4ea523af14c0abc1a62ca1b455ccbf961d42c2` |
| Новый последовательный журнал | `serial.log` `f1b4f727347511acc3661d724a47f0316216ecb0bc6f4f2c009d031183bb21a3` |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, x86_64, QEMU 8.2.2, Python 3.12.3; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, SQLite 3.45.1, pytest 8.4.2, PyQt6 6.6.1, Qt 6.4.2; `boot_id` до/после совпал (`BOOT_ID_SAME=1`), значение не публикуется |
| Окно VM | 11:05:22–11:09:42Z (4 мин 20 с; старт гостя 11:05:58Z); `POWEROFF_REQUEST` 11:09:38Z, QEMU вышел 11:09:42Z |

## Результаты по фазам

| Фаза / поле | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | SHA ТЗ, `task^` = `b9c6b72f…`, `report^` = `92beaf6a…`, `report^^` = `35add20e…`; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = кандидат; изменены 5 файлов; `src` не менялся относительно принятого `2c511d82`; `tests/test_selective_vpn_return.py` `c35f11bc…`; отчёт `3d82b624…` в истории; `candidate.tar`, `parent.tar`, `unit-qt-environment.txt`, `sources.sha256`, образ и кеш сверены; `shutdown.py` сверен; оверлей создан из Qt-кеша; `bash -n` обоих скриптов прошёл без запуска |
| `TREE` | **PASS** | `TREE_RC=0`, `ok=true`; `release_inputs` 710/710, `added/removed/changed=[]`; от `2c511d82` — `candidate_only=14`, `target_only=0`; от `30bff0ad` — `candidate_only=39`, `target_only=0` |
| `TARGET_HEADS` | **MATCH** | `main` и `integration/proton-ui-20261211` — обе `30bff0adb238e87b833bdc267fc7cb5741235d5e` |
| `IMAGE` | **PASS** | принятый qcow2 и Qt-кеш сверены до/после; гость с `-nic none` (только `lo`), вход `readonly=on` и `ro,noatime`; `qemu-img check` — 0 ошибок (0,81 % allocated, 16,36 % fragmented, end offset 175 374 336) |
| `PACKAGES` | **PASS** | `noble_vm_baseline.sh --prepare-offline-guest`: `PACKAGES=PASS`, `RUNTIME=PASS`, `KERNEL_CVE/USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS` |
| `OFFLINE_GUEST` | **PASS** | `OFFLINE_GUEST=PASS`; сетевого адаптера в госте нет |
| `ENVIRONMENT` | **PASS** | `noble_qt_environment.sh` до/после совпал с `unit-qt-environment.txt` |
| `PARENT` | **PASS (ожидаемое воспроизведение)** | RC=1, **10 failed, 0 passed**, 21 deselected, 0 errors/skipped за 22,33 с; все 10 — `assert 0 == 2`; группы: `test_reject_premature_return` 6 (`vpn-before`/`vpn-after` × `restoring`/`standalone`/`requested`) и `test_reject_unqualified_vpn` 4 (`pool`/`unknown`/`idle`/`missing`); в дерево родителя `37651e04` скопирован только новый тест, помощники прежние |
| `TARGET` | **PASS** | RC=0, **31/31 passed**, 0 failed/errors/skipped за 30,02 с; 10 исправленных + 21 новый: общий режим 4, подписка 3, запрет допуска 2, ожидание выключения 6, активный CDN 3, standalone 3 |
| `REGRESSION` | **PASS** | RC=0, **518/518 passed**, 0 failed/errors/skipped за 136,13 с: `test_selective_admission` 23, `test_selective_vpn_range` 9, `test_standalone_cdn_compare` 42, `test_youtube_telemetry` 43, `test_desync_route_evidence` 49, `test_media_range_proof` 33, `test_playback_seek_replay` 46, `test_selective_probe_watch` 56, `test_playback_seek_flow` 57, `test_selective_vpn_seek` 40, `test_desync_vpn_control` 15, `test_desync_lan_control` 21, `test_selective_split_evidence` 76, `test_selective_off_release` 7, `test_zapret2_panel` 1 |
| `AUDIT` | **PASS** | `AUDIT RC=0`, `AUDIT=PASS REPRODUCED=10 TARGET=31 REGRESSION=518`; RC-строки ровно `PARENT RC=1`, `TARGET RC=0`, `REGRESSION RC=0`; имена 10 воспроизведённых случаев совпали с прошедшими в TARGET, 21 новый распределён по шести группам; 0 ошибок/пропусков; внешних соединений и реального плеера не было |
| `CLEANUP` | **PASS** | `CLEANUP=PASS`, `WORKDIR_REMOVED=1`, `LEFTOVER_TMP_DIRS=0`, `LEFTOVER_PROCESSES=0`; процессы `Xvfb`, `xvfb-run`, `dbus-run-session`, `pytest`, `test_selective_vpn_return`, `selective_vpn_seek`, `mpv`, `curl` — 0; `INPUTS_AFTER_RC=0`, `BOOT_ID_SAME=1`, `XGW_ABSENT=1`; `GUEST_CHECK_RC=0` |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (`POWEROFF_RC=0`), QEMU RC=0; `qemu-img check` — 0 ошибок; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, `qemu_exit=0`, `image_check_exit=0`, ошибок диска до/после 0/0 |
| `HOST_SUDO` | **SKIPPED** | на хосте `sudo` не выполнялся; привилегированные действия — только внутри гостя |
| `PRIORITY_CHANGE` | **SKIPPED** | приоритет и класс планирования QEMU не менялись (`nice=0`); `renice`/`chrt` не применялись |
| `UNIT_QT_RERUN` | **SKIPPED** | полный Unit и Qt, прежние маршруты, сборка, установка и откат не повторялись |
| `HOST_READY` | **SKIPPED** | проверка готовности рабочего шлюза не выполнялась; `SYSTEMD_RELOAD_PENDING` остаётся открытым |
| `HOST_RELOAD` | **SKIPPED** | команды systemd и обращения к рабочему шлюзу, панели, настройкам, трафику, снимкам и журналам на хосте не выполнялись |
| `LIVE_MEDIA` | **SKIPPED** | настоящие сценарий шлюза, sample, плеер, curl, Xray, zapret2, переключение режимов, сеть и приватные журналы не использовались; проверены только синтетические записи и локальный вывод Python |
| `APPLY` | **SKIPPED** | сборка, переустановка, перезапуск, слияние, тег и выпуск не выполнялись; успешная проверка не даёт разрешения менять рабочий шлюз |

## Воспроизведение и исправление

`PARENT` запускает новый тест `tests/test_selective_vpn_return.py` поверх
неизменённого родителя `37651e04`: 10 случаев получают ложный итоговый код
Bash 0 и падают на `assert 0 == 2` (21 случай исключён). Это шесть
преждевременных успехов (`vpn-before`/`vpn-after` × `restoring`,
`standalone`, `requested`) и четыре ложных подтверждения подписки
(`pool`, `unknown`, `idle`, `missing`).

`TARGET` — 31/31: все 10 исправлены, добавлен 21 случай в шести группах
(4 + 3 + 2 + 6 + 3 + 3).

## Возврат маршрута и ожидание выключения

**`vpn-before` и `vpn-after` (по 3 конфликта).** При `mode=state=off` и
любом из `gateway_route=vpn_restoring`, `without_vpn=true`,
`reason=vpn_requested`: код 2, ненулевой только соответствующий этап
(`vpn-before` либо `vpn-after`). Для `vpn-before` плеер не запускается
(`play-seek` отсутствует) и запроса журнала нет. Для `vpn-after` выполняются
завершающие проверки, `flow-seek=0`; возврат не считается успешным до
согласованного состояния и не требует повторной команды выключения.

**Допуск и ожидание.** Карточка `mode=state=off` с
`gateway_route=vpn_restoring` проходит сопоставление `matched`, но
`off(pending)` ложно, а для готовой карточки `off(ready)` истинно. При
восстановлении в обоих режимах (selective и standalone) `activate` /
`start_standalone` завершаются `TrialError expected_fresh_off`, квитанция не
создаётся.

**Выключение (6).** Для обоих исходных режимов (`selective`, `standalone`) и
трёх завершений: `ready` — код 0; таймаут 55 с — `TrialError off_deadline`;
смена ревизии (`config_key`) — `TrialError policy_changed`. Во всех шести
случаях выполнен **ровно один** имитированный POST
`(MODE, {"expected":"trial","mode":"off"})`; при таймауте карточка остаётся
в ожидании, при `ready`/смене ревизии — снята. Повторного POST нет.

**Активный CDN не отменяет маршрут (3).** При активном CDN (110 с) и любом
из трёх конфликтующих статусов `observe_admission` возвращает 2 — допуск не
происходит.

**Standalone (3).** При `standalone_pending`, `vpn_restoring` или
отсутствующем маршруте с активным `without_vpn` карточка не проходит
`standalone_ready`.

## Подписка и общий режим

**Отрицательные для подписки (4):** `pool` (тег пула), `unknown` (неизвестный
тег), `idle` (счётчик uplink не вырос), `missing` (нет downlink) — при
активном мосте в том же журнале. Код 2; ненулевой только `flow-seek`; пять
завершающих проверок сохранены. Итог: `ok=false`,
`subscription_verified=false`, `flow_seek=SUBSCRIPTION_UNCONFIRMED`; в
`flow-seek.out` нет приватных тегов, имён и адресов.

**Положительные для подписки (3):** Xray, мост sing-box, запасная подписка — `ok=true`,
`subscription_verified=true`, `flow_seek=VPN_CONFIRMED`; тег не попадает в
вывод. Для каждого сопоставленного медиапотока требуются выход подписки и
рост его счётчиков в обе стороны; сохраняются отсутствие клиентского
правила, перемотка на 480 с, воспроизведение 300 с и подтверждение сокетов
только в раннем окне наблюдения.

**Общий режим `--expect-route vpn` (4):** те же четыре отрицательных случая
по-прежнему дают `ok=true`, `flow_seek=VPN_CONFIRMED` и не содержат
`subscription_verified` — прежний смысл сохранён.

**Изоляция теста:** `selective_vpn_seek.sh` не запускался и не подключался
через `source`; выполнены только `bash -n`. Тест использует синтетические
записи, подмены служб/сети, локальный вывод Python и фикстуры панели; сеть,
реальные sample/curl/плеер/Xray/zapret2, переключение режимов и приватные
журналы не затрагивались.

## Артефакты и SHA-256

| Артефакт | Результат | SHA-256 |
| --- | --- | --- |
| `PARENT.xml` | 10 failed, 0 passed (ожидаемо), 21 deselected | `2a4227cc10444bf51f5c01a014b4ef1fdd02e1bef1d9c2e5ea4aefa5df6ad464` |
| `TARGET.xml` | 31/31 passed | `155e5fe0576879c86fe442abe1d76d336c0d3ffddb2b192d737ce48db298da19` |
| `REGRESSION.xml` | 518/518 passed | `b90ce15d53d672d75ce36542bd4ea523af14c0abc1a62ca1b455ccbf961d42c2` |
| `PARENT.log` / `TARGET.log` / `REGRESSION.log` | — | `0c54add04027d8da2321384c0eaff30fb30a204240313c3d0f5cdc35b238ea1c` / `183e44c7f8237a7301718727d2007c3f6389ee92fc4aa8acfbb0a69c57192983` / `2ca4ee610691c9583fc46c53b38993036638ddaec04aba75e66b2b4f843da00d` |
| `AUDIT.log` | `AUDIT=PASS REPRODUCED=10 TARGET=31 REGRESSION=518` | `a64f98e470fa2f5c8132941a2c6634b0cfa9b4b2ed2a657da9280eaeaaf2e68b` |
| `rc.log` / `JUNIT-AUDIT.log` | оба PASS | `7e4e52c58bf3609329abed73ceffd2e0315e9807259bf9f096096e187828d381` / `7027db5e25e14d7f68e2607e9695fe21d5b26177e3f67c0b59d95230b721bbf6` |
| `card-BC.log` / `cleanup.log` | — | `122cd77cbddf4dd1de4436c14ab5bb3a372ab135a915c03bae89ffceab209aac` / `16998e1155115284ac20e093ed8df8a16257bfca0fb7cdde7d9c06f0b56e251e` |
| `serial.log` / `IMAGE-CHECK.log` / `SHUTDOWN.json` | — | `f1b4f727347511acc3661d724a47f0316216ecb0bc6f4f2c009d031183bb21a3` / `15cf0fae465a623433135d3afa5d8f3b79dbe98079a5376c79ecc4f8aabed60f` / `b766c513806e94a79166ff09fd5bb16eddfc043523c8cfabaeea5578ae61b305` |
| `TREE.json` | — | `202d9866c6a16393f151614be238b924f17fa54dd00045584c5e71f4f76dbe3e` |
| `candidate.tar` / `parent.tar` | — | `b3445c42…` / `ce58f52a…` |

## Изоляция, сохранность и выключение

Гость запущен с `-nic none` (только `lo`), входной диск — `readonly=on` и
`ro,noatime`; внешних обращений не было. Проверены только синтетические
записи, подмены служб/сети и локальный вывод Python; настоящие сценарий
шлюза, sample, плеер, curl, Xray, zapret2, переключение режимов и приватные
журналы не использовались. Входные суммы сверены после
(`INPUTS_AFTER_RC=0`); принятый qcow2, Qt-кеш, архивы и сохранённые XML не
изменились; `boot_id` до/после совпал (значение не публикуется). Временный
рабочий каталог, диски, seed, оверлей и pin-каталог удалены; процессов и
временных каталогов нет; XGW не установлен. JUnit, логи групп, `AUDIT.log`,
JSON, журналы и исходные материалы сохранены локально. На хосте `sudo`,
`renice`/`chrt`, команды systemd и обращения к рабочему шлюзу не выполнялись.
Пути, URL, IP, настройки, приватные строки и сырые XML в отчёт не включены.

## Вывод

**Итог — PASS.** `PARENT` — 10 ложных успехов `assert 0 == 2` (21 исключено,
22,33 с), `TARGET` — 31/31 (30,02 с), `REGRESSION` — 518/518 по 15 модулям
(136,13 с); `AUDIT=PASS REPRODUCED=10 TARGET=31 REGRESSION=518`. Подтверждены:
блокировка преждевременного возврата в `vpn-before`/`vpn-after` при
`vpn_restoring`, `without_vpn` и `vpn_requested` с сохранением завершающих
проверок; запрет запуска плеера при незавершённом возврате; ожидание
выключения без повторного POST при `ready`, таймауте 55 с и смене ревизии в
обоих исходных режимах; ровно один POST на выключение; приоритет маршрута над
активным CDN; согласованность standalone; строгий `subscription` подтверждает
Xray, мост sing-box и запасную подписку, отвергает FreePool, неизвестный тег,
отсутствующий и неподвижный счётчик с `SUBSCRIPTION_UNCONFIRMED` без адресов
и тегов; общий `--expect-route vpn` сохраняет прежний смысл. `PIN`, `TREE`
(710/710, история 14/0 и 39/0), `IMAGE`, `CLEANUP`, `SHUTDOWN` — PASS.
`HOST_SUDO`, `PRIORITY_CHANGE`, `UNIT_QT_RERUN`, `HOST_READY`, `HOST_RELOAD`,
`LIVE_MEDIA`, `APPLY` — SKIPPED; `SYSTEMD_RELOAD_PENDING` остаётся за
владельцем. Автоматический fallback и воспроизведение на рабочем шлюзе
остаются открытыми; успех в VM не закрывает T04/T12.
