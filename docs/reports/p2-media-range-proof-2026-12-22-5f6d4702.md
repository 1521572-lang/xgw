# ThinkCentre · P2 · Подтверждение диапазонов перед проверкой YouTube

**Итог — PASS.** На синтетических данных помощники подтверждены: `PARENT`
воспроизвёл ровно **23** отказа (`rc=1`, 23 failed, 10 исключено `-k`;
2,54 с); `TARGET` — **33/33** passed (2,58 с); `REGRESSION` — **166/166**
passed (5,09 с) по пяти модулям: `test_selective_admission` 23,
`test_selective_vpn_range` 9, `test_standalone_cdn_compare` 42,
`test_youtube_telemetry` 43, `test_desync_route_evidence` 49. `AUDIT=PASS
REPRODUCED=23 TARGET=33 REGRESSION=166`. Целевые группы PARENT/TARGET:
`test_probe_rejects_unproven` 5, `test_pair_rejects_unproven` 8,
`test_cdn_rejects_unproven` 4, `test_saved_sample_rejects_unproven` 3,
`test_seek_rejects_unproven` 2, `test_profile_rejects_unproven` 1; новые в
TARGET — `test_pair_checks_both_curl_outputs` 3 и `test_seek_header_bounds` 7.
`PIN`, `TREE` (710/710, история 9/0 и 34/0), `TARGET_HEADS`, `IMAGE`,
`PACKAGES`, `OFFLINE_GUEST`, `ENVIRONMENT`, `CLEANUP`, `SHUTDOWN` — PASS.
`HOST_SUDO`, `PRIORITY_CHANGE`, `UNIT_QT_RERUN`, `HOST_READY`, `HOST_RELOAD`,
`LIVE_MEDIA`, `APPLY` — `SKIPPED`; настоящие curl, медиафайлы, URL, браузер,
mpv, Xray, zapret2, архивы установки и стенд захвата не использовались;
`SYSTEMD_RELOAD_PENDING` остаётся за владельцем. Проверка относится только к
обработке синтетических данных curl и не подтверждает реальный CDN, качество
воспроизведения или готовность рабочего шлюза.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-media-range-proof-2026-12-22-5f6d4702` |
| SHA ТЗ | `f59a96b095c8e952aa0b1107ae179b724bb66b9a` |
| Кандидат | `5f6d47028136415a9bcd0da5ca39dbe8f82cac4a` |
| Родитель | `99c9e6cf5e527dd0732dce912b7f38f8642b1482` |
| Предыдущий отчёт и ТЗ | `20d7730b632a6e5d6082ea7dd0e5aa02b17f1128` (MD `40d6914fe3885f9aa4fc99fa12864cbb5dbb8415895094bd7b90dd742664d75f`, JSON `71a4c70699376c382974dc488ef9e3c30a762451b0bbe66fd7b847bf9661ab6f`) и `b0d3e01e4d730535246175e495f092fa7d3e6030` |
| Отчёт репетиции архивов | `3d82b624c58a83b994be010b698f3876e45f0f11` (MD `0039d8024bd1f126ca1e2d574528137de057e061a4f49efc075a00ed61bf2a0c`, JSON `0d135a87fa2d0aa4422fca7819e15bbd8a07e682da326e9e192f04a8179aacd8`) |
| Ветка и SHA-256 бандла | `refs/heads/codex/media-range-proof-20261222`; `2cae64c865859942b74207074c7bc44e7c79c267c244973ea85b83f4d7ee3909` — `bundle verify` OK, `list-heads` = кандидат |
| SHA-256 candidate.tar | `b4775ee1a542b54126de41649b5353ffe202cf52a635192ef0890b12053cdb8e`; изменены 6 файлов: `docs/helpers/headless_playback.py`, `docs/helpers/selective_vpn_range.py`, `docs/helpers/standalone_cdn_compare.py`, `tests/test_media_range_proof.py` (`45bac719…`), `tests/test_selective_admission.py`, `tests/test_standalone_cdn_compare.py`; `src/` не менялся относительно принятого `2c511d82` |
| SHA-256 parent.tar | `5d9f6cb92e49a57a109995126c7093c2e7d0f025aed307804bfa7edde5f2bc68` |
| SHA-256 `sources.sha256` | `d26f15426c833f7a39e9bd0839d2d558a5fba0e44df8faaa9143f58dc8cea0c8` |
| Принятый qcow2 / кеш Qt | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747`; `unit-qt-base.qcow2` `5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb`; `unit-qt-environment.txt` `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89`; запись `dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253` — не менялись |
| Три JUnit | `PARENT.xml` `f18c404e244efd51bcf1cee4064419eac2ba75bfee00bf26f3fecff0a4e88035`; `TARGET.xml` `d564ba4c5a2c11e848e6fbafc4f11c4b7130d72e2b99b701504357dacf1b72c8`; `REGRESSION.xml` `ce670a89cd3a7071b40309de614e178aa6a1f1e62ea321b05a2b20597873a9f2` |
| Новый последовательный журнал | `serial.log` `2b8c3f074fe0a22b6aa09e72ec82cdb2f3756a8c8b4c10ff117cbb88087e7846` |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, x86_64, QEMU 8.2.2, Python 3.12.3; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, SQLite 3.45.1, pytest 8.4.2, PyQt6 6.6.1, Qt 6.4.2; `boot_id` до/после совпал (`BOOT_ID_SAME=1`), значение не публикуется |
| Окно VM | 06:04:22–06:05:33Z (1 мин 11 с; старт гостя 06:04:58Z); `POWEROFF_REQUEST` 06:05:27Z, QEMU вышел 06:05:33Z |

## Результаты по фазам

| Фаза / поле | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | SHA ТЗ, `task^` = `20d7730b…`, `report^` = `e188e1e3…`, `report^^` = `b0d3e01e…`; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = кандидат; изменены ровно 6 файлов; `src` не менялся относительно принятого `2c511d82`; `test_media_range_proof.py` `45bac719…`; отчёты `3d82b624…` в истории; `candidate.tar`, `parent.tar`, `unit-qt-environment.txt`, `sources.sha256`, образ и кеш сверены; оверлей создан из Qt-кеша |
| `TREE` | **PASS** | `TREE_RC=0`, `ok=true`; `release_inputs` 710/710, `added/removed/changed=[]`; от `2c511d82` — `candidate_only=9`, `target_only=0`; от `30bff0ad` — `candidate_only=34`, `target_only=0` |
| `TARGET_HEADS` | **MATCH** | `main` и `integration/proton-ui-20261211` — обе `30bff0adb238e87b833bdc267fc7cb5741235d5e` |
| `IMAGE` | **PASS** | принятый qcow2 и Qt-кеш сверены до/после; гость с `-nic none` (только `lo`), вход `readonly=on` и `ro,noatime`; `qemu-img check` — 0 ошибок (0,71 % allocated, 13,89 % fragmented, end offset 154 009 600) |
| `PACKAGES` | **PASS** | `noble_vm_baseline.sh --prepare-offline-guest`: `PACKAGES=PASS`, `RUNTIME=PASS`, `KERNEL_CVE/USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS` |
| `OFFLINE_GUEST` | **PASS** | `OFFLINE_GUEST=PASS`; сетевого адаптера в госте нет |
| `ENVIRONMENT` | **PASS** | `noble_qt_environment.sh` до/после совпал с `unit-qt-environment.txt` |
| `PARENT` | **PASS (ожидаемое воспроизведение)** | RC=1, **23 failed, 0 passed, 0 errors, 0 skipped**, 10 deselected (`-k rejects_unproven`) за 2,54 с; все 23 отказа — утверждения `assert` в шести группах: probe 5, pair 8, cdn 4, saved_sample 3, seek 2, profile 1; в дерево родителя скопирован только новый файл тестов, помощники оставлены прежними |
| `TARGET` | **PASS** | RC=0, **33/33 passed**, 0 failed/errors/skipped за 2,58 с; все 23 прежних примера проходят; добавлены `test_pair_checks_both_curl_outputs` 3 и `test_seek_header_bounds` 7; проверены неверный Content-Range при 206 и подходящем размере, HTTP 200 с коротким телом, отсутствующее подтверждение CDN, размер файла меньше последнего байта, `*`, повторная проба с тем же адресом, RC=28 для допустимого диапазона, отсутствие подписанной ссылки, `partial` при противоречивом размере, сохранение HTTP 200 для страницы без Range и диагностика перенаправления |
| `REGRESSION` | **PASS** | RC=0, **166/166 passed**, 0 failed/errors/skipped за 5,09 с: `test_selective_admission` 23, `test_selective_vpn_range` 9, `test_standalone_cdn_compare` 42, `test_youtube_telemetry` 43, `test_desync_route_evidence` 49; все пять модулей без отказов и пропусков |
| `AUDIT` | **PASS** | `AUDIT RC=0`, `AUDIT=PASS REPRODUCED=23 TARGET=33 REGRESSION=166`; RC-строки ровно `PARENT RC=1`, `TARGET RC=0`, `REGRESSION RC=0`; все имена и группы сверены по JUnit; у PARENT только ожидаемые 23 отказа утверждений; сетевых обращений, реального проигрывателя и рабочего XGW не было |
| `CLEANUP` | **PASS** | `CLEANUP=PASS`, `WORKDIR_REMOVED=1`, `LEFTOVER_TMP_DIRS=0`, `LEFTOVER_PROCESSES=0`; процессы `Xvfb`, `xvfb-run`, `dbus-run-session`, `pytest`, `test_media_range_proof`, `mpv`, `curl` — 0; `INPUTS_AFTER_RC=0`, `BOOT_ID_SAME=1`, `XGW_ABSENT=1`; `GUEST_CHECK_RC=0` |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (`POWEROFF_RC=0`), QEMU RC=0; `qemu-img check` — 0 ошибок; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, `qemu_exit=0`, `image_check_exit=0`, ошибок диска до/после 0/0 |
| `HOST_SUDO` | **SKIPPED** | на хосте `sudo` не выполнялся; привилегированные действия — только внутри гостя |
| `PRIORITY_CHANGE` | **SKIPPED** | приоритет и класс планирования QEMU не менялись (`nice=0`); `renice`/`chrt` не применялись |
| `UNIT_QT_RERUN` | **SKIPPED** | полный Unit и Qt, прежние 169/9/125/166-случаи, маршруты, сборка, установка и откат не повторялись |
| `HOST_READY` | **SKIPPED** | проверка готовности рабочего шлюза не выполнялась; `SYSTEMD_RELOAD_PENDING` остаётся открытым |
| `HOST_RELOAD` | **SKIPPED** | команды systemd и обращения к рабочему шлюзу, панели, настройкам, трафику, снимкам и журналам на хосте не выполнялись |
| `LIVE_MEDIA` | **SKIPPED** | настоящие curl, медиафайлы, URL, браузер, mpv, Xray, zapret2 и внешние подключения не использовались; проверены только синтетические данные curl и локальный вывод Python |
| `APPLY` | **SKIPPED** | сборка, переустановка, перезапуск, слияние, тег и выпуск не выполнялись; успешная проверка не даёт разрешения менять рабочий шлюз |

## Воспроизведение, исправление и регрессия

`PARENT` запускает новый `tests/test_media_range_proof.py` в дереве родителя
`99c9e6cf` со старыми помощниками и `-k rejects_unproven`: 23 случая падают
ровно на утверждениях (`probe` 5, `pair` 8, `cdn` 4, `saved_sample` 3,
`seek` 2, `profile` 1), 10 случаев исключены. Это подтверждает прежние
дефекты: `probe-pair` пропускал неверный `Content-Range` при 206 и подходящем
размере; одиночный `probe` мог зачесть HTTP 200 с коротким телом; сравнение
CDN принимало отсутствующее подтверждение; профиль VPN не проверял, что
размер файла покрывает последний байт.

`TARGET` запускает тот же файл на кандидате `5f6d4702`: 33/33. Все 23 прежних
примера проходят; добавлены три проверки парного CLI и семь проверок границ
участка при ненулевом смещении. Подтверждены: неверный `Content-Range` и
неподходящий размер не засчитываются; второй неверный ответ оставляет первую
пробу и даёт `pinned_range_unconfirmed`; HTTP 200 для страницы без Range
сохраняет прежний контракт; `*` допустим; RC=28 при допустимом диапазоне
обрабатывается; подписанная ссылка не попадает в вывод; противоречивый размер
даёт `partial` даже при RC=28; диагностика перенаправления сохранена.

`REGRESSION` — 166/166 по пяти смежным модулям без ошибок и пропусков.
`src/` не менялся; у родителя и кандидата отличаются только шесть файлов
помощников и тестов, перечисленных в PIN.

## Артефакты и SHA-256

| Артефакт | Результат | SHA-256 |
| --- | --- | --- |
| `PARENT.xml` | 23 failed, 0 passed (ожидаемо) | `f18c404e244efd51bcf1cee4064419eac2ba75bfee00bf26f3fecff0a4e88035` |
| `TARGET.xml` | 33/33 passed | `d564ba4c5a2c11e848e6fbafc4f11c4b7130d72e2b99b701504357dacf1b72c8` |
| `REGRESSION.xml` | 166/166 passed | `ce670a89cd3a7071b40309de614e178aa6a1f1e62ea321b05a2b20597873a9f2` |
| `PARENT.log` / `TARGET.log` / `REGRESSION.log` | — | `bc9a99896a04a47b37dd1b2eb136fcbefe4bd6a8701f8cebccaa9fd1f67ae269` / `6281485b37ae701c2e6f3fc0235b0495950d4675f3a088b1dd56230c57cff603` / `f44d65b7cfdfd0f916fc5db7b1f457e9d22194b8783cc5d6448a4fc74661ed77` |
| `AUDIT.log` | `AUDIT=PASS REPRODUCED=23 TARGET=33 REGRESSION=166` | `8122fadffeb9e54d4c83eb5a02b826089cbddd04834aad38f606a7fe95ce815e` |
| `rc.log` / `JUNIT-AUDIT.log` | оба PASS | `2d87ed77691ef67e13f9ee916d69b4e9c6b7e9e145f0a4266186a45974b6eaea` / `7554d5c5afe681239ce0a9410638ab3fb1ba04e28a732f7a88b209b43f8d6136` |
| `card-BC.log` / `cleanup.log` | — | `d7ee898b0aa1d84592ce2a611ede8bf8f80b0d90735df53d9f82a6ee2174549d` / `b632bdd19c0cddef9589b866281a1e797bbca3f885a9e9a720c12d6184a95419` |
| `serial.log` / `IMAGE-CHECK.log` / `SHUTDOWN.json` | — | `2b8c3f074fe0a22b6aa09e72ec82cdb2f3756a8c8b4c10ff117cbb88087e7846` / `b659315e3e49c88696014df5ef6984ac6b3b08c2f7fb1d15b081f0f0c4f575eb` / `b766c513806e94a79166ff09fd5bb16eddfc043523c8cfabaeea5578ae61b305` |
| `TREE.json` | — | `0df8f85632287abe34e10318f8b0253eff01b3e607d38cc280e925bfc1b8504e` |
| `candidate.tar` / `parent.tar` | — | `b4775ee1…` / `5d9f6cb9…` |

## Изоляция, сохранность и выключение

Гость запущен с `-nic none` (только `lo`), входной диск — `readonly=on` и
`ro,noatime`; внешних обращений не было. Тесты работали только с
синтетическими результатами curl и локальным выводом Python; настоящие curl,
медиафайлы, URL, браузер, mpv, Xray, zapret2, архивы установки и стенд захвата
не использовались. Входные суммы сверены после (`INPUTS_AFTER_RC=0`);
принятый qcow2, Qt-кеш, архивы и сохранённые XML не изменились; `boot_id`
до/после совпал (значение не публикуется). Временный рабочий каталог, диски,
seed, оверлей и pin-каталог удалены; процессов и временных каталогов нет; XGW
не установлен. JUnit, логи групп, `AUDIT.log`, JSON, журналы и исходные
материалы сохранены локально. На хосте `sudo`, `renice`/`chrt`, команды
systemd и обращения к рабочему шлюзу не выполнялись. Пути, URL, IP, настройки,
журналы и сырые XML в отчёт не включены.

## Вывод

**Итог — PASS.** `PARENT` воспроизвёл 23 ожидаемых отказа (2,54 с, 10
исключено), `TARGET` — 33/33 (2,58 с), `REGRESSION` — 166/166 (5,09 с) по
пяти модулям; `AUDIT=PASS REPRODUCED=23 TARGET=33 REGRESSION=166`. Исправления
трёх помощников подтверждены на синтетических данных: неверный
`Content-Range`/размер, HTTP 200 с коротким телом, отсутствующее
подтверждение CDN, непокрытый последний байт, `*`, повторная проба, RC=28,
отсутствие подписанной ссылки и `partial` при противоречивом размере.
`PIN`, `TREE` (710/710, история 9/0 и 34/0), `IMAGE`, `CLEANUP`, `SHUTDOWN` —
PASS. `HOST_SUDO`, `PRIORITY_CHANGE`, `UNIT_QT_RERUN`, `HOST_READY`,
`HOST_RELOAD`, `LIVE_MEDIA`, `APPLY` — SKIPPED; `SYSTEMD_RELOAD_PENDING`
остаётся за владельцем. Проверка не подтверждает реальный CDN, качество
воспроизведения или готовность рабочего шлюза.
