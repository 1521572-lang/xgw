# ThinkCentre · P2 · Итог проверки воспроизведения через VPN после перемотки

**Итог — PASS.** `PARENT` на неизменённой версии `39867e81` с новым тестом
дал **18 ложных успехов** — все 18 упали на `assert 0 == 2` (22 исключено
`-k test_reject_false_success`, 35,72 с); `TARGET` — **40/40 passed**
(60,83 с); `REGRESSION` — **358/358 passed** (8,99 с) по девяти модулям;
`AUDIT=PASS REPRODUCED=18 TARGET=40 REGRESSION=358`. В TARGET исправлены 18
случаев, три положительных сценария по 20 этапов, семь ранних отказов, 11
поздних отказов и один отказ записи таблицы этапов. `PIN`, `TREE` (710/710,
история 12/0 и 37/0), `TARGET_HEADS`, `IMAGE`, `PACKAGES`, `OFFLINE_GUEST`,
`ENVIRONMENT`, `CLEANUP`, `SHUTDOWN` — PASS. `HOST_SUDO`, `PRIORITY_CHANGE`,
`UNIT_QT_RERUN`, `HOST_READY`, `HOST_RELOAD`, `LIVE_MEDIA`, `APPLY` —
`SKIPPED`; реальные play/curl/mpv/Xray/zapret2, сеть, приватные журналы и
рабочий шлюз не использовались; `SYSTEMD_RELOAD_PENDING` остаётся за
владельцем. Успех в VM не подтверждает полевой результат T04/T12.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-vpn-seek-verdict-2026-12-22-ebdc637a` |
| SHA ТЗ | `b4e98bf99054f5c84313641976b1ecf06025d8e1` |
| Кандидат | `ebdc637a075587db0bcf46478e24a21bc155e346` |
| Родитель | `39867e81cf3c79dbec5654ba5a5016082a182664` |
| Предыдущий отчёт и ТЗ | `c1af4088930792fda3f79c79290d7eaab127dc26` (MD `2edf69f8cb2b4dc4ea2ecc9ec7db371af0e2fefb205636c3b94631c07534a32e`, JSON `67205b5a2a89b4d2aaf5f4b643a376943ca7210ff119ff623da17fc7a8467b28`) и `b1c94216039bd633a3a94599992197eb3ea8395a` |
| Отчёт репетиции архивов | `3d82b624c58a83b994be010b698f3876e45f0f11` (MD `0039d8024bd1f126ca1e2d574528137de057e061a4f49efc075a00ed61bf2a0c`, JSON `0d135a87fa2d0aa4422fca7819e15bbd8a07e682da326e9e192f04a8179aacd8`) |
| Ветка и SHA-256 бандла | `refs/heads/codex/vpn-seek-verdict-20261222`; `ddff324addf484368e75e9c07874fcdbf01e83ef27e5797e69d5d95bee1b3fd1` — `bundle verify` OK, `list-heads` = кандидат |
| SHA-256 candidate.tar | `af8c52112ba787f628299a099595327f75c8ca3f9e9984b0aad9183f77fdb39a`; изменены 2 файла: `docs/helpers/selective_vpn_seek.sh` `8d0c5dd2…`, `tests/test_selective_vpn_seek.py` `0d6bf21d…`; `src/` не менялся относительно принятого `2c511d82` |
| SHA-256 parent.tar | `aab6a2f62202d684ab081a6deea4e13c23d759df4a1d62155d484e26e6bc7c37` |
| SHA-256 `sources.sha256` | `b64470eebc35ea590c4e26d18544e40682b8629692f768a10e2d9157f57cfed2` |
| Принятый qcow2 / кеш Qt | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747`; `unit-qt-base.qcow2` `5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb`; `unit-qt-environment.txt` `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89`; запись `dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253` — не менялись |
| Три JUnit | `PARENT.xml` `a467d2c0ccfd23fe4cdddf14be14ea8cc5f2ef86055d124a192f67af24d90fa5`; `TARGET.xml` `47d2c7e4a6b8564e227c0a951237812d3f1b177d77721fb8814976ed4f00f984`; `REGRESSION.xml` `25cd45e5da5c41ccec132d65a7284c723337bd4d6e8928f0a1d6ab67984fcdb0` |
| Новый последовательный журнал | `serial.log` `f516e5dec3a1b7c089ab027e9ead459269097acc4bbe1804357e074f16874ab7` |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, x86_64, QEMU 8.2.2, Python 3.12.3; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, SQLite 3.45.1, pytest 8.4.2, PyQt6 6.6.1, Qt 6.4.2; `boot_id` до/после совпал (`BOOT_ID_SAME=1`), значение не публикуется |
| Окно VM (итоговый прогон) | 10:19:09–10:21:44Z (2 мин 35 с; старт гостя 10:19:38Z); `POWEROFF_REQUEST` 10:21:40Z, QEMU вышел 10:21:44Z; первый прогон 10:14:23–10:17:10Z |

## Результаты по фазам

| Фаза / поле | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | SHA ТЗ, `task^` = `c1af4088…`, `report^` = `1b474d86…`, `report^^` = `b1c94216…`; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = кандидат; изменены 2 файла; `src` не менялся относительно принятого `2c511d82`; `tests/test_selective_vpn_seek.py` `0d6bf21d…`; отчёт `3d82b624…` в истории; `candidate.tar`, `parent.tar`, `unit-qt-environment.txt`, `sources.sha256`, образ и кеш сверены; `shutdown.py` сверен; оверлей создан из Qt-кеша; `bash -n` обоих скриптов прошёл без запуска |
| `TREE` | **PASS** | `TREE_RC=0`, `ok=true`; `release_inputs` 710/710, `added/removed/changed=[]`; от `2c511d82` — `candidate_only=12`, `target_only=0`; от `30bff0ad` — `candidate_only=37`, `target_only=0` |
| `TARGET_HEADS` | **MATCH** | `main` и `integration/proton-ui-20261211` — обе `30bff0adb238e87b833bdc267fc7cb5741235d5e` |
| `IMAGE` | **PASS** | принятый qcow2 и Qt-кеш сверены до/после; гость с `-nic none` (только `lo`), вход `readonly=on` и `ro,noatime`; `qemu-img check` — 0 ошибок (0,76 % allocated, 15,58 % fragmented, end offset 164 429 824) |
| `PACKAGES` | **PASS** | `noble_vm_baseline.sh --prepare-offline-guest`: `PACKAGES=PASS`, `RUNTIME=PASS`, `KERNEL_CVE/USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS` |
| `OFFLINE_GUEST` | **PASS** | `OFFLINE_GUEST=PASS`; сетевого адаптера в госте нет |
| `ENVIRONMENT` | **PASS** | `noble_qt_environment.sh` до/после совпал с `unit-qt-environment.txt` |
| `PARENT` | **PASS (ожидаемое воспроизведение)** | RC=1, **18 failed, 0 passed**, 22 deselected (`-k test_reject_false_success`), 0 errors/skipped за 35,72 с; каждый из 18 случаев — `assert 0 == 2`: родитель вернул ложный код 0; тест скопирован поверх неизменённого родителя, помощники прежние |
| `TARGET` | **PASS** | RC=0, **40/40 passed**, 0 failed/errors/skipped за 60,83 с; 18 исправленных + 22 новых: положительные 3, ранние отказы 7, поздние 11, отказ записи steps.tsv 1 |
| `REGRESSION` | **PASS** | RC=0, **358/358 passed**, 0 failed/errors/skipped за 8,99 с: `test_selective_admission` 23, `test_selective_vpn_range` 9, `test_standalone_cdn_compare` 42, `test_youtube_telemetry` 43, `test_desync_route_evidence` 49, `test_media_range_proof` 33, `test_playback_seek_replay` 46, `test_selective_probe_watch` 56, `test_playback_seek_flow` 57 |
| `AUDIT` | **PASS** | `AUDIT RC=0`, `AUDIT=PASS REPRODUCED=18 TARGET=40 REGRESSION=358`; RC-строки ровно `PARENT RC=1`, `TARGET RC=0`, `REGRESSION RC=0`; имена и причины `assert 0 == 2` сверены по JUnit; 0 ошибок/пропусков; внешних соединений, реального плеера и операций на хосте не было |
| `CLEANUP` | **PASS** | `CLEANUP=PASS`, `WORKDIR_REMOVED=1`, `LEFTOVER_TMP_DIRS=0`, `LEFTOVER_PROCESSES=0`; процессы `Xvfb`, `xvfb-run`, `dbus-run-session`, `pytest`, `test_selective_vpn_seek`, `selective_vpn_seek`, `mpv`, `curl` — 0; `INPUTS_AFTER_RC=0`, `BOOT_ID_SAME=1`, `XGW_ABSENT=1`; `GUEST_CHECK_RC=0` |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (`POWEROFF_RC=0`), QEMU RC=0; `qemu-img check` — 0 ошибок; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, `qemu_exit=0`, `image_check_exit=0`, ошибок диска до/после 0/0 |
| `HOST_SUDO` | **SKIPPED** | на хосте `sudo` не выполнялся; привилегированные действия — только внутри гостя |
| `PRIORITY_CHANGE` | **SKIPPED** | приоритет и класс планирования QEMU не менялись (`nice=0`); `renice`/`chrt` не применялись |
| `UNIT_QT_RERUN` | **SKIPPED** | полный Unit и Qt, прежние маршруты, сборка, установка и откат не повторялись |
| `HOST_READY` | **SKIPPED** | проверка готовности рабочего шлюза не выполнялась; `SYSTEMD_RELOAD_PENDING` остаётся открытым |
| `HOST_RELOAD` | **SKIPPED** | команды systemd и обращения к рабочему шлюзу, панели, настройкам, трафику, снимкам и журналам на хосте не выполнялись |
| `LIVE_MEDIA` | **SKIPPED** | реальные play/curl/mpv, сеть, старые приватные журналы, Xray, zapret2 и захват не использовались; проверены только синтетические записи и локальный вывод Python |
| `APPLY` | **SKIPPED** | сборка, переустановка, перезапуск, слияние, тег и выпуск не выполнялись; успешная проверка не даёт разрешения менять рабочий шлюз |

## Воспроизведение дефекта и исправление

`PARENT` запускает новый тест `tests/test_selective_vpn_seek.py` в дереве
неизменённого родителя `39867e81` с `-k test_reject_false_success`: 18
случаев получают ложный итоговый код Bash 0 и падают на `assert 0 == 2`:
`direct`, `selective`, `mixed`, `partial`, `duplicate`, `limit`,
`empty-journal`, `rotation`, `rule-after`, `little-data`, `missing-seek`,
`different-summary`, `short`, `stopped`, `malformed`, `no-samples`,
`empty-samples`, `empty-summary`. 22 остальных случая исключены.

`TARGET` — 40/40: 18 исправленных случаев теперь возвращают код 2; пять
завершающих проверок (`vpn-after`, `https-after`, `settings-after`,
`settings-unchanged`, `route-tools-cleanup`) присутствуют, единственная
ненулевая запись — `flow-seek=2`, `ok=false`. `UNEXPECTED_ROUTE` — для
`direct`, `mixed` и `selective`; `PARTIAL` — для `partial`; `stopped` —
`VPN_CONFIRMED` при `playback_verified=false`; для `no-samples`,
`empty-samples` и `empty-summary` запрос журнала не выполнялся, причина
`missing_playback_evidence`. Вывод не содержит адресов, cookie/идентификаторов,
приватных значений, порта, boot-id и локального пути.

## Подтверждённый VPN, ранние и поздние отказы

**Положительные (3).** При Xray (`groups={"xray":1}`), sing-box
(`{"sing-box":1}`) и их сочетании (`{"xray":1,"sing-box":1}`): код 0, ровно
20 этапов, все коды 0, `ok=true`, `flow_seek=VPN_CONFIRMED`,
`seek_evidence=verified`, `playback_verified=true`, `unmatched` пуст.
Запрос журнала выполняется один раз после сводки и замеров, с `_PID=42`,
`xgw-xray.service`, `--since @100 --until @251`, `-n 5000`, полями
`MESSAGE,_PID,_BOOT_ID,_SYSTEMD_UNIT`; файлы `play-seek.out`,
`play-samples.jsonl`, `route-journal.jsonl`, `flow-seek.out` созданы с
режимом без групповых/прочих битов.

**Ранние отказы (7):** `vpn-before-fresh` и `vpn-before-policy` (неверные
типы `fresh` и `policy_matched`), `vpn-before` (VPN уже активен),
`https-before`, `resolve`, `route-before`, `rule-before` — код 2, отказ на
соответствующем этапе, `play-seek` не запускается, запроса журнала нет;
если маршрутные инструменты успели отработать, завершающие проверки
сохранены.

**Поздние отказы (11):** `play-seek` (таймаут 124), `route-after`,
`journal-error` (ошибка чтения журнала), `wide`, `new-epoch`, `vpn-after`,
`vpn-after-fresh`, `vpn-after-policy`, `https-after`, `settings-change`,
`route-tools-cleanup` — код 2; пять завершающих проверок сохранены.
При таймауте плеера `play-seek=124`, затем `flow-seek=0`, но итог — отказ
(подтверждение маршрута не отменяет таймаут). При `route-after`, `wide`,
`new-epoch` запроса журнала не было. Ошибка очистки (`route-tools-cleanup`)
и изменение настроек (`settings-unchanged`) дают отказ при сохранённых
контролях; неверные типы `fresh`/`policy_matched` на втором снимке
блокируют `vpn-after`.

**Отказ записи `steps.tsv` (1):** если `steps.tsv` — каталог, код 2 и
`vpn-before.out` не создан: выполнение останавливается до плеера.

**Изоляция теста:** `selective_vpn_seek.sh` не запускался и не подключался
через `source`; выполнены только `bash -n`. Тест вызывает фрагменты через
собственную Bash-оболочку с заглушками для sudo, служб, таймеров, плеера,
снимков, журнала, очистки и прав; на PATH дочерней оболочки только
`env`/`cmp`/`tee`, Python — по абсолютному пути. Сеть, реальные
play/curl/mpv, Xray, zapret2, снимки, журналы и рабочий шлюз не
затрагивались.

## Замечание об обвязке

Первый прогон (10:14:23–10:17:10Z) по всем проверкам карточки прошёл:
`AUDIT=PASS REPRODUCED=18 TARGET=40 REGRESSION=358`, `PARENT` 18 failed,
`TARGET` 40/40, `REGRESSION` 358/358. Наш дополнительный JUnit-самоконтроль
ошибочно сравнивал элементы `testcase` из разных разборов XML по
идентичности и отнёс 18 случаев PARENT к новым группам TARGET, выставив
ложный `JUNIT_AUDIT=FAIL`/`JUNIT_OK=0` (и `GUEST_CHECK_RC=1`). Первый прогон
и его свидетельства сохранены локально. Сравнение исправлено на кортежи
`(classname, name)`, создан свежий оверлей и перезапущены те же входы;
итоговый прогон дал `JUNIT_OK=1` и `GUEST_CHECK_RC=0`. Код кандидата и
карточка не менялись.

## Артефакты и SHA-256

| Артефакт | Результат | SHA-256 |
| --- | --- | --- |
| `PARENT.xml` | 18 failed, 0 passed (ожидаемо), 22 deselected | `a467d2c0ccfd23fe4cdddf14be14ea8cc5f2ef86055d124a192f67af24d90fa5` |
| `TARGET.xml` | 40/40 passed | `47d2c7e4a6b8564e227c0a951237812d3f1b177d77721fb8814976ed4f00f984` |
| `REGRESSION.xml` | 358/358 passed | `25cd45e5da5c41ccec132d65a7284c723337bd4d6e8928f0a1d6ab67984fcdb0` |
| `PARENT.log` / `TARGET.log` / `REGRESSION.log` | — | `1cf66bf5b81b465d0026d0b01686ab214005f20f6ae3e822cb1165a4a46b8f41` / `5687e707f8ac95b682a8ee8e0d2ec7d9d1bd588a437dbd4debabecebcd4dff6b` / `d42223d011127c247aa6ad3e8d37e4c71c74bf6222fd74fa36fb1363dae0c4f5` |
| `AUDIT.log` | `AUDIT=PASS REPRODUCED=18 TARGET=40 REGRESSION=358` | `dea3b5e211e5279fdb9f1a79290242a839665b72dc09ec06a52020355473db6a` |
| `rc.log` / `JUNIT-AUDIT.log` | оба PASS | `3cd57c5415b50f8a5fefd38a02eda94e63d51f43dc87cc74dcd0d5da5b4a7bfc` / `d8d3bfe98b2c8afc95f88909d744b1362f9f2a5999f6282ebc350c91e20dca66` |
| `card-BC.log` / `cleanup.log` | — | `f504a1de9ce180f2c56d614307852addba48b89ec4f10121c6f440fde58bb1eb` / `8380578cc381e9f1ff96745c97b1cd4236b73770306595de578e2ac8ee064420` |
| `serial.log` / `IMAGE-CHECK.log` / `SHUTDOWN.json` | — | `f516e5dec3a1b7c089ab027e9ead459269097acc4bbe1804357e074f16874ab7` / `709773a1e3f06c59705fac5ee787abb1d23d47482b7d7a01dba331b5b194d68d` / `b766c513806e94a79166ff09fd5bb16eddfc043523c8cfabaeea5578ae61b305` |
| `TREE.json` | — | `ded4433489c0041da600f8c61726111eed846fea7e129a7553e4f2a11a0ea3fe` |
| `candidate.tar` / `parent.tar` | — | `af8c5211…` / `aab6a2f6…` |

## Изоляция, сохранность и выключение

Гость запущен с `-nic none` (только `lo`), входной диск — `readonly=on` и
`ro,noatime`; внешних обращений не было. Тесты работали только с
синтетическими записями и локальными файлами; реальные play/curl/mpv, сеть,
старые приватные журналы, Xray, zapret2, захват, снимки и рабочий шлюз не
использовались. Входные суммы сверены после (`INPUTS_AFTER_RC=0`); принятый
qcow2, Qt-кеш, архивы и сохранённые XML не изменились; `boot_id` до/после
совпал (значение не публикуется). Временный рабочий каталог, диски, seed,
оверлей и pin-каталог удалены; процессов и временных каталогов нет; XGW не
установлен. JUnit, логи групп, `AUDIT.log`, JSON, журналы и исходные
материалы сохранены локально. На хосте `sudo`, `renice`/`chrt`, команды
systemd и обращения к рабочему шлюзу не выполнялись. Пути, URL, IP,
настройки, приватные строки и сырые XML в отчёт не включены.

## Вывод

**Итог — PASS.** `PARENT` — 18 ложных успехов (все `assert 0 == 2`, 22
исключено), `TARGET` — 40/40, `REGRESSION` — 358/358 по девяти модулям;
`AUDIT=PASS REPRODUCED=18 TARGET=40 REGRESSION=358`. Исправление
подтверждено: Xray, sing-box и их сочетание дают `VPN_CONFIRMED` при
положительном воспроизведении; прямой/смешанный/Selective —
`UNEXPECTED_ROUTE`, частичный — `PARTIAL`, остановленный — `VPN_CONFIRMED`
без подтверждения воспроизведения; пустые данные плеера не запрашивают
журнал; ранние отказы не запускают плеер; таймаут плеера остаётся отказом
даже при подтверждённом маршруте; неверные типы `fresh`/`policy_matched`
блокируют этап; завершающие проверки VPN, HTTPS и настроек сохраняются;
ошибка очистки и отказ записи `steps.tsv` дают отказ. `PIN`, `TREE`
(710/710, история 12/0 и 37/0), `IMAGE`, `CLEANUP`, `SHUTDOWN` — PASS.
`HOST_SUDO`, `PRIORITY_CHANGE`, `UNIT_QT_RERUN`, `HOST_READY`,
`HOST_RELOAD`, `LIVE_MEDIA`, `APPLY` — SKIPPED; `SYSTEMD_RELOAD_PENDING`
остаётся за владельцем. Успех в VM не подтверждает полевой результат
T04/T12.
