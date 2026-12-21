# ThinkCentre · P2 · Сверка архивов отката и обновления, регрессия FreePool

Полный CI-прогон в одноразовой Ubuntu 24.04 VM (Qt-кеш, `-nic none`) прошёл:
**`TREE` ok=true**, **10/10 целевых групп** (140 случаев), **`UNIT_QT` — 5 798
случаев: 5 702 passed, 96 skipped, 0 failed/errors**, без предупреждений о fork;
**`PAIR=PASS CHECKS=5 FILES=636 CHANGED=14 SYSTEMD=SKIPPED`**; **`AUDIT=PASS
BASELINE=5746 ADDED=52 FOCUS=140 OMITTED=20`**; все сводки `LEGACY`, `FOCUSED`,
`UNIT_SUMMARY` RC=0, `OMITTED` и `COUNT` — ожидаемые RC=2; покрытие строк
**88,76 %** (44 771/50 439), ветвей **83,17 %** (14 361/17 268). `PIN`, `IMAGE`,
`PACKAGES`, `OFFLINE_GUEST`, `ENVIRONMENT`, `CLEANUP`, `SHUTDOWN` — PASS.
**Итог — PASS.** Успешная регрессия не даёт разрешения изменить рабочий шлюз:
`HOST_SUDO`, `PRIORITY_CHANGE`, `HOST_READY`, `HOST_RELOAD`, `APPLY` —
`SKIPPED`; `SYSTEMD_RELOAD_PENDING` остаётся открытым. Сборка, переустановка,
перезапуск, слияние и выпуск не выполнялись. Итоговый JUnit сохранён для
следующей приёмки.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-freepool-web-ci-2026-12-21-16c0e437` |
| SHA ТЗ (коммит карточки и бандла) | `8ff4a20c982add0743b91988db7b7f408465bb63` |
| Отчёт репетиции и её ТЗ | `bbf9a2a1bc8853f49a8b31d9950990e2e23d7442` (MD `9770a2cf59517a6d181b0da76ca43a6af64e35b83ca650a8cab58592880f9de5`, JSON `d6c5d247534a8ef6471e3dabb82e038de6e0667ffb7225ef4e27df262432def0`) и `5a16402b6bf36d9f3afb5be68c2f2b85a6396f01` |
| Отчёт базы JUnit и его ТЗ | `05e6c9f9aab524c1e40064f71d599e10e313d774` (`2026-12-21T1340Z_p2-panel-snapshot-ci.md`, SHA-256 `5f8cde9dbdca44f2d18a127aa9e4b548216dbfa144f8a39d79017c9eceb5cb62`) и `42a6495b8f2ee69342b7c2a686dd642689990b5d` |
| Кандидат | `16c0e437e02f275a1e04410e9df90b36e2a19cf6` |
| Родитель и кандидат архива | `fd0bcdb4c342b5a33bdc51d48b91e52d881379d3` — совпал (`candidate^`) |
| Кандидат архива и отчёты | `bcb802ca4678ee87d10c05cf91ba3ee2e4a75764`, `3438f4649edaf3035e18496dcf444c1d7766ef58` и `288ad6c45132f4a7d05ef78f16b9bdc2f8d165fc` |
| Кандидат базы JUnit | `40759d120535cae2cf5be955139a89db1cbdfc59` |
| Ветка и SHA-256 бандла | `refs/heads/codex/freepool-web-ci-20261221`; `04cb4d1701346d78fa6a2d3f8bc519a2abfc0ab79ebb68d517f99510c24451d7` — `bundle verify` OK, `list-heads` = кандидат |
| SHA-256 candidate.tar | `e354cb610a94ac2685da48c05c5286f8c4bfb3cff0d5582266a16f8f89355425`; изменены ровно 2 файла: `docs/helpers/release_archive_window_readiness.py` `ce2f90e801b08fbd61cfbdb51b76ae736d0f88c7ef4c7b9ec6f0b1983eb5f9e6`, `tests/test_release_window_archives.py` `ae888fc7ae2d4140e69326e299ed3f801921e6fce5ce9e6127ed7e03781035f2` |
| Архив обновления FreePool | `8d80e276da5feee05e113bf67421fa7fbede82b42c98268d7ecc66d0abc59389`, 2 213 829 байт |
| Базовый архив v0.2.0 | `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236`, 2 210 773 байта |
| SHA-256 `sources.sha256` | `6e38776b7d0b13f13173c51612f791375a367f06f7e636019824e122d2308f6d` |
| Принятый qcow2 / кеш Qt | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747`; `unit-qt-base.qcow2` `5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb`; `unit-qt-environment.txt` `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89`; запись `dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253` — не менялись |
| Базовый JUnit | `a037c418f2a87fb2e91db88773b2e4461d594aec21cde2d1e386969f8145e3b8` (5 746 случаев; из `05e6c9f9`) |
| Итоговый JUnit | `unit-qt/junit.xml` `4cc3882117d1a18f69ebd4d7a868d1b4b961c657645860bb91310d4a9803ff5d`; `coverage.xml` `e92f3cad17d520026df51ff106a325f6af59d4f89b71461ac9c0ff263e8fe8d3` |
| SHA-256 `TREE.json` | `b23e382dd8c59c929879e2f78c47678ee8e4844a1cc9d6f702f3b76bad1b08df`; `target-heads.txt` `80eafaf37464082510bb38ae6cad075b342975c4293fe5884582bc3e208498d4` |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, x86_64, QEMU 8.2.2, Python 3.12.3; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, SQLite 3.45.1, pytest 8.4.2, coverage 7.10.7, PyQt6 6.6.1, Qt 6.4.2; `boot_id` до/после совпал (`BOOT_ID_SAME=1`), значение не публикуется |
| Окно VM | 19:26:57–20:36:59Z (1 ч 10 мин 02 с; старт гостя 19:27:32Z); `UNIT_QT` ≈1:06:53 (unit 1:04:01 + Qt-группы 2:52) |

## Результаты по фазам

| Фаза / поле | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; отчёт репетиции `bbf9a2a1…` и его ТЗ, отчёт базы `05e6c9f9…` и его ТЗ, база `40759d12…` в истории; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = кандидат, `candidate^` = `fd0bcdb4…`; `git archive` родителя `68922135…`; изменены ровно 2 файла; `candidate.tar`, baseline, upgrade, `unit-qt-environment.txt`, `panel.xml` (`a037c418…`), `sources.sha256`, принятый qcow2 и Qt-кеш сверены; оверлей создан из Qt-кеша |
| `TREE` | **PASS** | `TREE_RC=0`, `ok=true`; `release_inputs`: 710/710, `added=[]`, `removed=[]`, `changed=[]`; `accepted_history`: `candidate_only=2`, `target_only=0`; цель `30bff0ad`: `candidate_only=22`, `target_only=0` |
| `TARGET_HEADS` | **MATCH** | `main` и `integration/proton-ui-20261211` — обе `30bff0adb238e87b833bdc267fc7cb5741235d5e` |
| `IMAGE` | **PASS** | принятый qcow2 и Qt-кеш сверены до/после; гость с `-nic none` (только `lo`), входной диск `readonly=on` и `ro,noatime`; `qemu-img check` после выключения — 0 ошибок (6,48 % allocated, 33,72 % fragmented, end offset 1 393 885 184) |
| `PACKAGES` | **PASS** | `noble_vm_baseline.sh --prepare-offline-guest`: `PACKAGES=PASS`, `RUNTIME=PASS`, `KERNEL_CVE/USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS` |
| `OFFLINE_GUEST` | **PASS** | `OFFLINE_GUEST=PASS`, `OFFLINE_RC=0`; сетевого адаптера в госте нет |
| `ENVIRONMENT` | **PASS** | `noble_qt_environment.sh` до/после совпал с `unit-qt-environment.txt` (`ENV_BEFORE_CMP=0`, `ENV_AFTER_CMP=0`, RC=0) |
| `PAIR` | **PASS** | `PAIR RC=0`, `PAIR=PASS CHECKS=5 FILES=636 CHANGED=14 SYSTEMD=SKIPPED`; пять наблюдений в созданном дереве `$work/pair-root`: `BASELINE` и `LEGACY` — `state=BASELINE`, `matched_baseline=636`, `matched_candidate=622`, `changed=14`, `drift=0`, `blocked_by=[XGW_SNAPSHOT_UNREADABLE]`; `SWAPPED` и `WRONG_UPGRADE` — RC=2, `archive SHA-256 differs`, дерево не изменено; `MIXED` — `state=MIXED`, `matched_baseline=635`, `matched_candidate=623`, `blocked_by=[BASELINE_FILES_NOT_MATCHED, XGW_SNAPSHOT_UNREADABLE]`; записей/каталогов помощника (`xgw-release-window-*`) не осталось; `bash`-код целиком из карточки |
| `BASELINE_JUNIT` | **PASS** | сохранённый JUnit `05e6c9f9` (`a037c418…`, 5 746 случаев) передан read-only и сверен; `LEGACY` подтвердил `baseline_cases=5746`, `missing_tests=[]`, `new_skips=[]` |
| `TARGET` | **PASS** | 12/12 passed (2,35 с), 0 failed/errors/skipped, RC=0: независимые суммы, одноимённые архивы, совместимость с каталогом, сохранение блокировки, очистка и отклонение неверных входов до обращения к состоянию |
| `WINDOW` | **PASS** | 53/53 passed (4,67 с), 0 failed/errors/skipped, RC=0: старый интерфейс и повторная сверка регистрации на фикстурах, без вызовов systemd хоста |
| `SYSTEMD` | **PASS** | 18/18 passed (1,93 с), 0 failed/errors/skipped, RC=0 |
| `DELTA` | **PASS** | 17/17 passed (1,90 с), 0 failed/errors/skipped, RC=0 |
| `WEB` | **PASS** | 12/12 passed (1,90 с), 0 failed/errors/skipped, RC=0 |
| `ROLLBACK` | **PASS** | 20/20 passed (1,79 с), 0 failed/errors/skipped, RC=0 |
| `LOCK` | **PASS** | 1/1 passed (3,12 с), 0 failed/errors/skipped, RC=0; в общем прогоне `UNIT_QT` предупреждений о fork нет (0 warnings, `DeprecationWarning`/`fork` в журнале отсутствуют) |
| `POLL` | **PASS** | 2/2 passed (8,59 с), 0 failed/errors/skipped, RC=0 |
| `GUI` | **PASS** | 2/2 passed (3,89 с), 0 failed/errors/skipped, RC=0 |
| `DASHBOARD` | **PASS** | 3/3 passed (4,56 с), 0 failed/errors/skipped, RC=0 |
| `UNIT_QT` | **PASS** | `tests/run_unit_ci.sh`: RC=0; **5 798 случаев: 5 702 passed, 96 skipped, 0 failed, 0 errors**; unit — 5 482 passed, 96 skipped (1:04:01); шесть Qt-групп — 220 passed (2:52): `test_gui_poll` 12 (3,62 с), `test_gui_qt` 60 (63,68 с), `test_vpn_ui_map_visibility` 1 (3,42 с), `test_vpn_ui_sidebar` 44 (8,87 с), `test_vpn_ui_window` 9 (16,97 с), `test_vpn_ui_dashboard` 94 (75,06 с); `GUI_PASS` совпал; все `CI_SUITE` RC=0; `unit-qt/junit.xml` и `coverage.xml` созданы; **0 warnings** (включая fork), 96 штатных пропусков; покрытие строк **88,76 %** (44 771/50 439), ветвей **83,17 %** (14 361/17 268) |
| `LEGACY` | **PASS** | RC=0, `ok=true`, поля `focus` нет; `baseline_cases=5746`, `missing_tests=[]`, `new_skips=[]`; `total={passed:5702, skipped:96, failed:0, error:0}` |
| `FOCUSED` | **PASS** | RC=0, `focus.ok=true`, `reports=10`, `cases=140`, `missing_tests=[]`, `focus_not_passed=[]`, `combined_not_passed=[]`; поля `focus.added` нет |
| `UNIT_SUMMARY` | **PASS** | RC=0, `ok=true`; совпадает с `FOCUSED` после исключения `focus.added`; `focus.added={expected:52, actual:52, not_in_focus:[]}` |
| `OMITTED` | **PASS** | ожидаемый RC=2 при исключении только ROLLBACK; `focus.ok=false`, `focus.cases=120`, `focus.added={expected:52, actual:52, not_in_focus: 20 новых случаев test_release_web_rollback}`; `combined_not_passed=[]`, `missing_tests=[]`; `baseline` совпал |
| `COUNT` | **PASS** | ожидаемый RC=2 при неизменных файлах; `focus.added={expected:51, actual:52, not_in_focus:[]}`, `focus.ok=false`, `ok=false` |
| `AUDIT` | **PASS** | `AUDIT RC=0`, `AUDIT=PASS BASELINE=5746 ADDED=52 FOCUS=140 OMITTED=20`; `EXTRA_AUDIT RC=0`: `UNIT_QT_STATS total=5798 passed=5702 skipped=96 failed=0`; `RC_AUDIT=PASS EXPECTED=19 SEEN=19 BAD={}` |
| `CLEANUP` | **PASS** | `CLEANUP=PASS`, `WORKDIR_REMOVED=1`, `LEFTOVER_TMP_DIRS=0`, `LEFTOVER_PROCESSES=0`; все проверенные процессы (`Xvfb`, `xvfb-run`, `dbus-run-session`, `run_unit_ci`, `pytest`, `coverage`, целевые `test_*`) — 0; временных каталогов `xgw-release-window-*` нет; `INPUTS_AFTER_RC=0`, `BOOT_ID_SAME=1`, `XGW_OPT/ETC/BIN=0`, `XGW_UNITS=0`; `GUEST_CHECK_RC=0` |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (`POWEROFF_RC=0`), QEMU RC=0; `qemu-img check` — 0 ошибок; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, `qemu_exit=0`, `image_check_exit=0`, ошибок диска до/после 0/0; `POWEROFF_REQUEST` 20:36:51Z, QEMU вышел 20:36:59Z; `serial.log` SHA-256 `54ff0118200d7b747bd78301535235f6a42f594d47ec234a8bcf5aacc12a40cb` |
| `HOST_SUDO` | **SKIPPED** | на хосте `sudo` не выполнялся; привилегированные действия — только внутри гостя |
| `PRIORITY_CHANGE` | **SKIPPED** | приоритет и класс планирования QEMU не менялись (`nice=0`); `renice`/`chrt` не применялись |
| `HOST_READY` | **SKIPPED** | проверка готовности рабочего шлюза не выполнялась; `SYSTEMD_RELOAD_PENDING` остаётся открытым |
| `HOST_RELOAD` | **SKIPPED** | команды systemd и обращения к рабочему шлюзу, панели, настройкам, трафику, журналам и резервной копии на хосте не выполнялись |
| `APPLY` | **SKIPPED** | сборка, переустановка, перезапуск, слияние, тег, выпуск и изменение рабочего шлюза не выполнялись; успешная регрессия не даёт разрешения менять рабочий шлюз |

## Целевые группы, полный Unit and Qt и отличия от базы

Целевые группы выполнялись каждая в отдельном процессе; всего **140 случаев**
в 10 JUnit, все passed, 0 skipped/errors/failures:

| Группа | RC | Длительность, с | passed | skipped | errors | failures |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `TARGET` | 0 | 2,35 | 12 | 0 | 0 | 0 |
| `WINDOW` | 0 | 4,67 | 53 | 0 | 0 | 0 |
| `SYSTEMD` | 0 | 1,93 | 18 | 0 | 0 | 0 |
| `DELTA` | 0 | 1,90 | 17 | 0 | 0 | 0 |
| `WEB` | 0 | 1,90 | 12 | 0 | 0 | 0 |
| `ROLLBACK` | 0 | 1,79 | 20 | 0 | 0 | 0 |
| `LOCK` | 0 | 3,12 | 1 | 0 | 0 | 0 |
| `POLL` | 0 | 8,59 | 2 | 0 | 0 | 0 |
| `GUI` | 0 | 3,89 | 2 | 0 | 0 | 0 |
| `DASHBOARD` | 0 | 4,56 | 3 | 0 | 0 | 0 |

`UNIT_QT` — **5 798 случаев: 5 702 passed, 96 skipped, 0 failed, 0 errors**.
Unit: 5 482 passed + 96 skipped (1:04:01). Шесть Qt-групп: 220 passed —
`test_gui_poll` 12 (3,62 с), `test_gui_qt` 60 (63,68 с),
`test_vpn_ui_map_visibility` 1 (3,42 с), `test_vpn_ui_sidebar` 44 (8,87 с),
`test_vpn_ui_window` 9 (16,97 с), `test_vpn_ui_dashboard` 94 (75,06 с). Все
`CI_SUITE` RC=0, `GUI_PASS` совпал. **Предупреждений 0**, в том числе о fork:
`LOCK` 1/1, в общем прогоне строк `DeprecationWarning`/`fork` нет (в прежнем
полном прогоне было 2 предупреждения о fork; сейчас их нет). Покрытие: строки
**88,76 %** (44 771/50 439), ветви **83,17 %** (14 361/17 268).

**Отличия от базы `05e6c9f9` (5 746 случаев):** +52 случая (5 746 → 5 798),
все новые — в целевых группах: `test_release_window_archives` 12,
`test_release_archive_delta` 17, `test_release_archive_web` 3,
`test_release_web_rollback` 20; пропусков по-прежнему 96, новых пропусков нет
(`new_skips=[]`); `missing_tests=[]`; passed 5 650 → 5 702; покрытие строк
44 772 → 44 771 и ветвей 14 362 → 14 361 (-1/-1 при том же округлённом
проценте; исходный код не менялся, отличие вызвано новым набором тестов);
предупреждений fork 2 → 0. `LEGACY`/`FOCUSED`/`UNIT_SUMMARY` совпали,
`OMITTED`/`COUNT` дали ожидаемые RC=2 и точные `not_in_focus`.

## PAIR: пять наблюдений

`PAIR.log` SHA-256 `57c357434422c90208a48c7a9448acffb4c921faacacc7fe7aee1fddb905fa2d`.
`BASELINE` (`--baseline-archive` + SHA) и `LEGACY` (`--baseline` каталог) дали
одинаковый результат: `state=BASELINE`, `changed=14`, `matched_baseline=636`,
`matched_candidate=622`, `missing=0`, `extra=0`, `drift=0`,
`blocked_by=[XGW_SNAPSHOT_UNREADABLE]`. `SWAPPED` (архивы переставлены) и
`WRONG_UPGRADE` (старый архив как upgrade) вернули RC=2 с
`archive SHA-256 differs`, не изменив дерево. `MIXED` (подменён только
`app.css` на новый) дал `state=MIXED`, `matched_baseline=635`,
`matched_candidate=623`, `blocked_by=[BASELINE_FILES_NOT_MATCHED,
XGW_SNAPSHOT_UNREADABLE]`. После каждого наблюдения дерево не менялось,
каталогов `xgw-release-window-*` в `TMPDIR` не оставалось; записи помощника
вне созданного `$work/pair-root` отсутствуют. `SYSTEMD=SKIPPED` — проверялось
только созданное дерево, без снимка работающего демона; RC=0 не означает
допуск рабочего шлюза.

## JUnit, coverage и журналы — SHA-256

| Артефакт | SHA-256 |
| --- | --- |
| Базовый JUnit `panel.xml` | `a037c418f2a87fb2e91db88773b2e4461d594aec21cde2d1e386969f8145e3b8` |
| Итоговый `unit-qt/junit.xml` | `4cc3882117d1a18f69ebd4d7a868d1b4b961c657645860bb91310d4a9803ff5d` |
| `unit-qt/coverage.xml` | `e92f3cad17d520026df51ff106a325f6af59d4f89b71461ac9c0ff263e8fe8d3` |
| `TARGET.xml` | `5277269055bbe34f94063f99bbba01687e575afe6e0f41e00db8a9f7c7cf8237` |
| `WINDOW.xml` | `9b6be57bdac497f5f46f72c26533231063679e7cd8db0f4f8d72759b23a7ed5b` |
| `SYSTEMD.xml` | `034417db1f9cb72c4e6e9d98f165e77712788e9e8c37dd592988634799e42c5f` |
| `DELTA.xml` | `0971f5210aff92c56d4618f66b48b122a829a7340255a4c9b29cec37f65cce8f` |
| `WEB.xml` | `fbaf74fd9138e1568ebf4f6f852e951dbe15cd15575657a10320767de153fa29` |
| `ROLLBACK.xml` | `f02c27a16385124aea3ab3e4236785181cb1efffc6caa0c0c1474b855d5a3037` |
| `LOCK.xml` | `9bbbf4308c34ca67fe18a213c78204f423f1862ae9028086cbe53f26ff6da9e0` |
| `POLL.xml` | `b2fa639909eaa1515c4cc551224977895e0c41a66eed4fea3af84e8f7cd6467d` |
| `GUI.xml` | `27ed43db804386901d6973e616ef4193e34a7b353ffcdfcea566b0f7f56d040b` |
| `DASHBOARD.xml` | `ad2e626b1d917688e2565e7a4d6c4bc0ef0cddf49fc02c5a213620f5866e1799` |
| `JUNIT.sha256` (манифест 10 целевых + unit-qt) | `9927ac51e07ed16f5e0492294425b4ab2075fcea3646648c074a6eb2b81bf54b` |
| `PAIR.log` | `57c357434422c90208a48c7a9448acffb4c921faacacc7fe7aee1fddb905fa2d` |
| `audit.log` | `c35b64ec900e09aea9b80e98709bc25451148a1357c35a3362885e1986b30e2b` |
| `UNIT-QT.log` | `ea9cab47c52420bb7d82e84dd37d7e1d27c69b1d2f68358ea852c060f36239b9` |
| `rc.log` | `8c7ff97608a973ddf276349f82ab78198e2b30dd5a3fb2a9061cf9281bda6006` |
| `EXTRA-AUDIT.log` | `e269145ec796c8814c8a4fa81234f8d2f9b15c695d5c91bbefc00b7c16f54e9c` |
| `LEGACY.json` / `FOCUSED.json` / `UNIT_SUMMARY.json` | `eac0d988…` / `17bb6d39…` / `4c940826…` |
| `OMITTED.json` / `COUNT.json` | `08f58ae0…` / `78e15bf4…` |
| `serial.log` | `54ff0118200d7b747bd78301535235f6a42f594d47ec234a8bcf5aacc12a40cb` |

## Изоляция, сохранность и выключение

Гость запущен с `-nic none` (только `lo`), входной диск — `readonly=on` и
`ro,noatime`; внешних запросов к реальным подпискам, сайтам и рабочему шлюзу
не было, все фикстуры локальные. Входные суммы сверены после опыта
(`INPUTS_AFTER_RC=0`); принятый qcow2, Qt-кеш, архивы, baseline JUnit и
итоговый JUnit не пострадали; `boot_id` до/после совпал (значение не
публикуется). Полный `UNIT_QT` выполнялся на неизменённом Qt-кеше; пять
проверок qcow2 остались штатными пропусками (они отдельно пройдены в
`288ad6c4`). Временный рабочий каталог удалён, процессов и временных
каталогов не осталось; XGW не установлен. Сохранены итоговый `junit.xml` (для
следующей приёмки), `coverage.xml`, 10 целевых JUnit, JSON сводок, `PAIR.log`,
`audit.log`, `UNIT-QT.log`, `rc.log` и `serial.log`; временные диски, seed и
pin-каталог удалены. На хосте `sudo`, `renice`/`chrt`, команды systemd и
обращения к рабочему шлюзу не выполнялись.

## Вывод

**Итог — PASS.** `TREE` ok=true (710/710, история 2/0 и 22/0 без изменений
релиза), `PAIR` — 5 наблюдений с двумя ожидаемыми RC=2 и без записей
помощника; 10/10 целевых групп (140 случаев), `UNIT_QT` 5 798/5 702/96/0 без
предупреждений, покрытие 88,76 % строк / 83,17 % ветвей; `LEGACY`, `FOCUSED`,
`UNIT_SUMMARY` RC=0, `OMITTED`/`COUNT` — ожидаемые RC=2; `AUDIT=PASS
BASELINE=5746 ADDED=52 FOCUS=140 OMITTED=20`; `CLEANUP`, `SHUTDOWN` — PASS.
`HOST_SUDO=SKIPPED`, `PRIORITY_CHANGE=SKIPPED`, `HOST_READY=SKIPPED`,
`HOST_RELOAD=SKIPPED`, `APPLY=SKIPPED`; рабочая установка и слияние не
выполнялись, `SYSTEMD_RELOAD_PENDING` остаётся за владельцем.
