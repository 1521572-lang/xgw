# ThinkCentre · P2 · Полная регрессия Unit и Qt для архива с выборочной маршрутизацией YouTube

**Итог — PASS.** `TREE` — `ok=true`, 710/710 входов, история относительно
`2c511d82` 0/1 и относительно `30bff0ad` 0/26, `TARGET_HEADS=MATCH`;
`PAIR` — **`PAIR=PASS CHECKS=7 FILES=636 CHANGED=16 SYSTEMD=SKIPPED`** (семь
наблюдений, два отрицательных контроля RC=2); **11/11 целевых групп — 390
случаев**, все passed; **`UNIT_QT` — 5 844 случая: 5 748 passed, 96 skipped,
0 failed/errors** (unit 5 528 + Qt 220; 0 предупреждений), покрытие строк
**88,77 %** (44 787/50 455), ветвей **83,19 %** (14 373/17 278); `LEGACY`,
`FOCUSED`, `NUMBER`, `UNIT_SUMMARY` — RC=0, `OMITTED`/`COUNT`/`SWITCHED` —
ожидаемые RC=2; **`AUDIT=PASS BASELINE=5798 ADDED=46 FOCUS=390 OMITTED=10
SWITCHED=1`**; `CLEANUP`/`SHUTDOWN` — PASS. **Итог — PASS.** Успешная регрессия
не даёт разрешения изменить рабочий шлюз: `HOST_SUDO`, `PRIORITY_CHANGE`,
`HOST_READY`, `HOST_RELOAD`, `APPLY` — `SKIPPED`; сборка, переустановка,
перезапуск, слияние и выпуск не выполнялись; `SYSTEMD_RELOAD_PENDING` остаётся
открытым. Итоговый JUnit сохранён для следующей приёмки.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-selective-youtube-ci-2026-12-21-28b7e78f` |
| SHA ТЗ (коммит карточки, бандла и списка) | `c24d0ac56a900366bc3345185988d04767100e1e` |
| Отчёт репетиции и её ТЗ | `3d82b624c58a83b994be010b698f3876e45f0f11` (MD `0039d8024bd1f126ca1e2d574528137de057e061a4f49efc075a00ed61bf2a0c`, JSON `0d135a87fa2d0aa4422fca7819e15bbd8a07e682da326e9e192f04a8179aacd8`) и `09c0a77d6409939cb3fc130bd97104661bb4278b` |
| Отчёт базы JUnit и его ТЗ | `b49bec2b31d535ef7eed50a63c262e0e3aefed30` (MD `d198b3117b88c55ab486b75f1ed9de06b799080b29b6cdafa1fff806b014feda`, JSON `e62ec8a8ba62f297e3506c93574614588c1ec434b11bcb9c8e8d647b31e3180f`) и `8ff4a20c982add0743b91988db7b7f408465bb63` |
| Кандидат | `28b7e78f0f19597d709069451b0e5ec9fd47562b` |
| Родитель и источник принятого архива | `2c511d828a6972327407b59480b124e3420a3794` |
| Кандидат базы JUnit | `16c0e437e02f275a1e04410e9df90b36e2a19cf6` |
| Ветка и SHA-256 бандла | `refs/heads/codex/selective-youtube-ci-20261221`; `561f9005d5b1cf2dae11ee479b2fce0916d7fb78ec6247f7d0f6b763b49dbb57` — `bundle verify` OK, `list-heads` = кандидат |
| SHA-256 candidate.tar | `356ea53b1dd0b399a9b1968e59c7d0a0614c180c06fa15f847d68372caf1563f`; изменены ровно 2 файла: `docs/helpers/release_ci_summary.py` `c5eb801baa27deca1dc1399afdb4b329f0949d3192f04c8777c843cddda638a1`, `tests/test_release_ci_summary.py` `46ede5cc9bd1ac31e17691c3a1f894d165dfa041f6e1390cd85a94f8cb6fb067` |
| Список 46 новых случаев | `docs/handoff/artifacts/xgw-p2-selective-youtube-ci-added.txt`, SHA-256 `24a2d4bc6d4fa14fdfbb40f4da6a05ee8ff5e5e01aab54597fa9eb6cc10dda9b`, 46 строк |
| SHA-256 `sources.sha256` | `86b41436e79897cfc4c6f78daf75aff66bc455e315d3dee0e24648d374c87850` |
| Базовый архив v0.2.0 | `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236`, 2 210 773 байта |
| Архив выборочной маршрутизации R2 | `efb08763f7323a143ce13c160c2ff56ec4c69fa498a6cca307088275e5813e03`, 2 214 124 байта (не промежуточный `8d80e276…`) |
| Принятый qcow2 / кеш Qt | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747`; `unit-qt-base.qcow2` `5a11364ab83cccc733d2c4ba7a7c5e19862dff762acba8fe091e519fd808d1cb`; `unit-qt-environment.txt` `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89`; запись `dae37c4194c45c485be67c82e9f81a2aa1a43d837d253ab755d300da0040f253` — не менялись |
| Базовый JUnit | `4cc3882117d1a18f69ebd4d7a868d1b4b961c657645860bb91310d4a9803ff5d` (5 798 случаев; `b49bec2b`) |
| Итоговый JUnit / coverage | `unit-qt/junit.xml` `1d7ad3199273b2da684983c10612a99cf3bfb4e588f9bdadee67a85a2792e47b`; `coverage.xml` `cbc374c79f3d04ab54ca6d757abee935a10bfc38bd19ea65acd7add7a32ac31` |
| SHA-256 `TREE.json` / `target-heads.txt` | `78483906fd845589f66b38594745da535a0f0ffab0876987f0f6d805865172da` / `80eafaf37464082510bb38ae6cad075b342975c4293fe5884582bc3e208498d4` |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, x86_64, QEMU 8.2.2, Python 3.12.3; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, SQLite 3.45.1, pytest 8.4.2, coverage 7.10.7, PyQt6 6.6.1, Qt 6.4.2; `boot_id` до/после совпал (`BOOT_ID_SAME=1`), значение не публикуется |
| Окно VM | 00:05:06–01:18:19Z (1 ч 13 мин 13 с; старт гостя 00:05:35Z); `UNIT_QT` ≈1:09:36 (unit 1:06:47 + Qt 2:48); `POWEROFF_REQUEST` 01:18:15Z, QEMU вышел 01:18:19Z |

## Результаты по фазам

| Фаза / поле | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка, бандл и список в коммите ТЗ; отчёт репетиции `3d82b624…` (MD/JSON), отчёт базы `b49bec2b…` и его ТЗ, кандидат базы `16c0e437…` в истории; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = кандидат, `candidate^` = `2c511d82…`; изменены ровно 2 файла; `added.txt` — 46 строк, SHA-256 сверен; `candidate.tar` `356ea53b…`, оба архива, `baseline.xml`, `unit-qt-environment.txt`, `sources.sha256`; принятый qcow2 и Qt-кеш; оверлей создан из Qt-кеша |
| `TREE` | **PASS** | `TREE_RC=0`, `ok=true`; `release_inputs`: 710/710, `added=[]`, `removed=[]`, `changed=[]`; от `2c511d82`: `candidate_only=1`, `target_only=0`; от `30bff0ad`: `candidate_only=26`, `target_only=0` — ровно 1 и 26 новых коммитов |
| `TARGET_HEADS` | **MATCH** | `main` и `integration/proton-ui-20261211` — обе `30bff0adb238e87b833bdc267fc7cb5741235d5e` |
| `IMAGE` | **PASS** | принятый qcow2 и Qt-кеш сверены до/после; гость с `-nic none` (только `lo`), вход `readonly=on` и `ro,noatime`; `qemu-img check` — 0 ошибок (6,57 % allocated, 33,41 % fragmented, end offset 1 411 973 120) |
| `PACKAGES` | **PASS** | `noble_vm_baseline.sh --prepare-offline-guest`: `PACKAGES=PASS`, `RUNTIME=PASS`, `KERNEL_CVE/USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS` |
| `OFFLINE_GUEST` | **PASS** | `OFFLINE_GUEST=PASS`; сетевого адаптера в госте нет |
| `ENVIRONMENT` | **PASS** | `noble_qt_environment.sh` до/после совпал с `unit-qt-environment.txt` (`ENV_BEFORE_CMP=0`, `ENV_AFTER_CMP=0`) |
| `PAIR` | **PASS** | `PAIR RC=0`, `PAIR=PASS CHECKS=7 FILES=636 CHANGED=16 SYSTEMD=SKIPPED`; **семь наблюдений** в созданном дереве: `BASELINE` и `LEGACY` — `state=BASELINE`, `matched_baseline=636`, `matched_candidate=620`, `changed=16`, `blocked_by=[XGW_SNAPSHOT_UNREADABLE]`; `SWAPPED` и `WRONG_UPGRADE` — RC=2, `archive SHA-256 differs`, дерево не изменено; `ONLY_BUILDER` — `MIXED`, `635/621`, `blocked_by=[BASELINE_FILES_NOT_MATCHED, XGW_SNAPSHOT_UNREADABLE]`; `WITHOUT_ROUTES` — `MIXED`, `622/634`; `ALREADY_UPGRADED` — `CANDIDATE`, `620/636`; записей/каталогов помощника (`xgw-release-window-*`) не осталось; `bash`-блок целиком из карточки |
| `BASELINE_JUNIT` | **PASS** | сохранённый JUnit `b49bec2b` (`4cc38821…`, 5 798 случаев; 5 702 passed, 96 skipped) передан read-only и сверен; `LEGACY` подтвердил `baseline_cases=5798`, `missing_tests=[]`, `new_skips=[]`; `added_tests` — ровно 46 строк `added.txt` |
| `SUMMARY` | **PASS** | **43/43** passed (2,34 с), 0 failed/errors/skipped, RC=0; 12 новых проверок списка, параметров и совместимости |
| `ROUTES` | **PASS** | **217/217** passed (14,87 с), 0 failed/errors/skipped, RC=0; выборочная маршрутизация, правила подписок, диапазоны, `http-in`, режим всего дома |
| `CARRIER` | **PASS** | **10/10** passed (3,42 с), 0 failed/errors/skipped, RC=0 |
| `PROBE` | **PASS** | **10/10** passed (2,39 с), 0 failed/errors/skipped, RC=0; поведение и свидетельства восстановления только на фикстурах |
| `ROLLBACK` | **PASS** | **20/20** passed (2,14 с), 0 failed/errors/skipped, RC=0 |
| `TARGET` | **PASS** | **12/12** passed (2,19 с), 0 failed/errors/skipped, RC=0 |
| `WINDOW` | **PASS** | **53/53** passed (4,28 с), 0 failed/errors/skipped, RC=0 |
| `SYSTEMD` | **PASS** | **18/18** passed (2,02 с), 0 failed/errors/skipped, RC=0 |
| `POLL` | **PASS** | **2/2** passed (9,83 с), 0 failed/errors/skipped, RC=0; оба варианта остановки опроса подписок |
| `GUI` | **PASS** | **2/2** passed (4,11 с), 0 failed/errors/skipped, RC=0; кнопки YouTube с VPN в Qt |
| `DASHBOARD` | **PASS** | **3/3** passed (4,20 с), 0 failed/errors/skipped, RC=0; список ответивших серверов и обе темы |
| `UNIT_QT` | **PASS** | `tests/run_unit_ci.sh`: RC=0; **5 844 случая: 5 748 passed, 96 skipped, 0 failed, 0 errors**; unit — 5 528 passed, 96 skipped (1:06:47); шесть Qt-групп — 220 passed (2:48): `test_gui_poll` 12 (3,03 с), `test_gui_qt` 60 (71,91 с), `test_vpn_ui_map_visibility` 1 (3,41 с), `test_vpn_ui_sidebar` 44 (8,26 с), `test_vpn_ui_window` 9 (18,85 с), `test_vpn_ui_dashboard` 94 (62,58 с); все `CI_SUITE` RC=0, `GUI_PASS` совпал; **0 предупреждений**, строк `DeprecationWarning`/`fork` нет; покрытие строк **88,77 %** (44 787/50 455), ветвей **83,19 %** (14 373/17 278) |
| `LEGACY` | **PASS** | RC=0, `ok=true`, поля `focus` нет; `baseline_cases=5798`, `missing_tests=[]`, `new_skips=[]`; `total={passed:5748, skipped:96, failure:0, error:0}`; unit passed 5 528 |
| `FOCUSED` | **PASS** | RC=0, `focus.ok=true`, `reports=11`, `cases=390`, `missing_tests=[]`, `focus_not_passed=[]`, `combined_not_passed=[]` |
| `NUMBER` | **PASS** | RC=0, `ok=true`; прежняя сверка по количеству и присутствию всех 46 новых случаев: `added={expected:46, actual:46, not_in_focus:[]}`; совпадает с `FOCUSED` |
| `UNIT_SUMMARY` | **PASS** | RC=0, `ok=true`; `focus.added={expected:46, actual:46, not_in_focus:[], missing:[], unexpected:[]}`; совпадает с `FOCUSED` |
| `OMITTED` | **PASS** | ожидаемый RC=2 при исключении только PROBE: `focus.ok=false`, `focus.cases=380`, `not_in_focus` — ровно 10 новых случаев `test_release_selective_probe` (`test_foreign_import_root_is_rejected`, восемь `test_policy_evidence[...]`, `test_policy_in_checkout`); `missing=[]`, `unexpected=[]`; `baseline` совпал |
| `COUNT` | **PASS** | ожидаемый RC=2 при неизменных XML и списке: `focus.added={expected:45, actual:46, missing:[], unexpected:[], not_in_focus:[]}`, `focus.ok=false`, `ok=false` |
| `SWITCHED` | **PASS** | ожидаемый RC=2: в копии списка `scope1` заменён на `scope9` (46 строк); `missing=[tests.test_zapret2::test_selective_priority_preserves_scoped_tcp_rules[scope9]]`, `unexpected=[…[scope1]]`, `not_in_focus=[]`; ровно один missing и один unexpected |
| `AUDIT` | **PASS** | `AUDIT RC=0`, `AUDIT=PASS BASELINE=5798 ADDED=46 FOCUS=390 OMITTED=10 SWITCHED=1`; `JUNIT-AUDIT=PASS`: `UNIT_QT_STATS total=5844 passed=5748 skipped=96 failed=0`; `RC_AUDIT=PASS EXPECTED=20 BAD={}`; `PAIR_MARKER=PASS`, `AUDIT_MARKER=PASS` |
| `CLEANUP` | **PASS** | `CLEANUP=PASS`, `WORKDIR_REMOVED=1`, `LEFTOVER_TMP_DIRS=0`, `LEFTOVER_PROCESSES=0`; все проверенные процессы (`Xvfb`, `xvfb-run`, `dbus-run-session`, `run_unit_ci`, `pytest`, `coverage`, `test_release_ci_summary`, `test_release_window`, `test_release_archive_window`, `test_release_systemd_recheck`, `test_release_selective_probe`, `test_gui_qt`, `test_vpn_ui_dashboard`, `test_daemon`, `test_zapret2_management_linux`) — 0; `INPUTS_AFTER_RC=0`, `BOOT_ID_SAME=1`, `XGW_ABSENT=1`; `XGW_OPT/ETC/BIN=0`, `XGW_UNITS=0`; `GUEST_CHECK_RC=0` |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (`POWEROFF_RC=0`), QEMU RC=0; `qemu-img check` — 0 ошибок; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, `qemu_exit=0`, `image_check_exit=0`, ошибок диска до/после 0/0; `serial.log` SHA-256 `70ff8c9277f0eee23fae1ee036c6755a0fd1750a5974d91d6981a858f6732ce9` |
| `HOST_SUDO` | **SKIPPED** | на хосте `sudo` не выполнялся; привилегированные действия — только внутри гостя |
| `PRIORITY_CHANGE` | **SKIPPED** | приоритет и класс планирования QEMU не менялись (`nice=0`); `renice`/`chrt` не применялись |
| `HOST_READY` | **SKIPPED** | проверка готовности рабочего шлюза не выполнялась; `SYSTEMD_RELOAD_PENDING` остаётся открытым |
| `HOST_RELOAD` | **SKIPPED** | команды systemd и обращения к рабочему шлюзу, панели, трафику, журналам и настройкам на хосте не выполнялись |
| `APPLY` | **SKIPPED** | сборка, переустановка, перезапуск, слияние, тег, выпуск и изменение рабочего шлюза не выполнялись; успешная регрессия не даёт разрешения менять рабочий шлюз |

## Целевые группы, полный Unit and Qt и отличия от базы

| Группа | RC | Длительность, с | passed | skipped | errors | failures |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `SUMMARY` | 0 | 2,34 | 43 | 0 | 0 | 0 |
| `ROUTES` | 0 | 14,87 | 217 | 0 | 0 | 0 |
| `CARRIER` | 0 | 3,42 | 10 | 0 | 0 | 0 |
| `PROBE` | 0 | 2,39 | 10 | 0 | 0 | 0 |
| `ROLLBACK` | 0 | 2,14 | 20 | 0 | 0 | 0 |
| `TARGET` | 0 | 2,19 | 12 | 0 | 0 | 0 |
| `WINDOW` | 0 | 4,28 | 53 | 0 | 0 | 0 |
| `SYSTEMD` | 0 | 2,02 | 18 | 0 | 0 | 0 |
| `POLL` | 0 | 9,83 | 2 | 0 | 0 | 0 |
| `GUI` | 0 | 4,11 | 2 | 0 | 0 | 0 |
| `DASHBOARD` | 0 | 4,20 | 3 | 0 | 0 | 0 |

Итого 11 JUnit, **390 случаев**, все passed, 0 skipped/errors/failures.

`UNIT_QT` — **5 844 случая: 5 748 passed, 96 skipped, 0 failed, 0 errors**.
Unit: 5 528 passed + 96 skipped (1:06:47). Шесть Qt-групп: 220 passed —
`test_gui_poll` 12 (3,03 с), `test_gui_qt` 60 (71,91 с),
`test_vpn_ui_map_visibility` 1 (3,41 с), `test_vpn_ui_sidebar` 44 (8,26 с),
`test_vpn_ui_window` 9 (18,85 с), `test_vpn_ui_dashboard` 94 (62,58 с). Все
`CI_SUITE` RC=0, `GUI_PASS` совпал. **Предупреждений 0**, в том числе о fork:
`DeprecationWarning`/`fork` в журнале отсутствуют. Покрытие: строки
**88,77 %** (44 787/50 455), ветви **83,19 %** (14 373/17 278).

**Отличия от базы `b49bec2b` (5 798 случаев: 5 702 passed, 96 skipped; unit
5 482, Qt 220):** +46 случаев (5 798 → 5 844), все новые — в целевых группах:
`test_release_ci_summary` 12, `test_release_selective_probe` 10,
`test_zapret2` 9, `test_freepool_traffic` 9, `test_zapret2_management` 6;
unit 5 482 → 5 528 (+46), Qt без изменений 220; пропусков по-прежнему 96,
`new_skips=[]`; `missing_tests=[]`; passed 5 702 → 5 748; покрытие строк
44 771 → 44 787 (+16), ветвей 14 361 → 14 373 (+12) при росте знаменателя
ветвей 17 268 → 17 278; предупреждений 0 → 0. `LEGACY`/`FOCUSED`/`NUMBER`/
`UNIT_SUMMARY` совпали; `OMITTED`/`COUNT`/`SWITCHED` дали ожидаемые RC=2 и
точные списки.

## PAIR: семь наблюдений

`PAIR.log` SHA-256 `8c4ae3eb7f8f83578f052a404c2561e1fa5d898bf4a85d163056f89e115dd7dd`.
`BASELINE` (`--baseline-archive` + SHA) и `LEGACY` (`--baseline` каталог) дали
одинаковый результат: `state=BASELINE`, `changed=16`, `matched_baseline=636`,
`matched_candidate=620`, `missing/extra/drift=0`,
`blocked_by=[XGW_SNAPSHOT_UNREADABLE]`. `SWAPPED` и `WRONG_UPGRADE` вернули
RC=2 с `archive SHA-256 differs`, не изменив дерево. `ONLY_BUILDER` — `MIXED`,
`matched_baseline=635`, `matched_candidate=621`; `WITHOUT_ROUTES` — `MIXED`,
`622/634`; `ALREADY_UPGRADED` — `CANDIDATE`, `620/636`; у всех трёх
`blocked_by=[BASELINE_FILES_NOT_MATCHED, XGW_SNAPSHOT_UNREADABLE]`. После
каждого наблюдения дерево не менялось, каталогов `xgw-release-window-*` в
`TMPDIR` не оставалось, записей помощника вне созданного дерева нет.
`SYSTEMD=SKIPPED` — проверялось только созданное дерево, без снимка
работающего демона; RC=0 не означает допуск рабочего шлюза.

## JUnit, coverage, JSON и журналы — SHA-256

| Артефакт | Результат | SHA-256 |
| --- | --- | --- |
| Базовый JUnit `baseline.xml` | 5 798 случаев (5 702 passed, 96 skipped) | `4cc3882117d1a18f69ebd4d7a868d1b4b961c657645860bb91310d4a9803ff5d` |
| Итоговый `unit-qt/junit.xml` | 5 844 (5 748 passed, 96 skipped, 0 failed/errors) | `1d7ad3199273b2da684983c10612a99cf3bfb4e588f9bdadee67a85a2792e47b` |
| `unit-qt/coverage.xml` | 88,77 % строк / 83,19 % ветвей | `cbc374c79f3d04ab54ca6d757abee935a10bfc38bd19ea65acd7add7a32ac31` |
| `SUMMARY.xml` | 43/43 passed | `dc61b1a59b1ab51f855a6420b7df37466da1cf70bcda37c07a6d032ee4c8e112` |
| `ROUTES.xml` | 217/217 passed | `5529008cf7c81e86693a9293ea9773685da4b80476c7517379a20e9ae0f4e1e0` |
| `CARRIER.xml` | 10/10 passed | `e8750f423ed3d932074dac8a0b658bfd90df27feda0cc89f159f46aa1c601330` |
| `PROBE.xml` | 10/10 passed | `fd3be52c1308934ea943fc5177a1b9dfb0953c1c4f9d40d72ade37913d6df744` |
| `ROLLBACK.xml` | 20/20 passed | `689051e16ebc3c408a9c03550fc7ca478168282d17c151bc5de2b334f3e62771` |
| `TARGET.xml` | 12/12 passed | `e060e21dd6a7c2f6cc87993b26ed7c488479ae1f0d68da2815c113732e8bd8de` |
| `WINDOW.xml` | 53/53 passed | `5b125570a27d2c3d58dfd3c3bfc9a1f2579e0e9c4f87632ccec26925254c4b4d` |
| `SYSTEMD.xml` | 18/18 passed | `b823f04acca92999a8c6d250c1c538677089e118beaaf3abaec3851cf3aaa345` |
| `POLL.xml` | 2/2 passed | `3a2da3e883fd940c9a6e98e156467a31e062d201ee420f2833b3b593437d9509` |
| `GUI.xml` | 2/2 passed | `f235f24310ce55ef8d2f9727f41ae7324fb52975647d75bc8d4c056278b4efd4` |
| `DASHBOARD.xml` | 3/3 passed | `9dd43e802dfe5d0490f44edf5e71184c8b3ac43b1bf31b33dc7f8c595bae020f` |
| `JUNIT.sha256` | манифест 11 целевых + unit-qt (22 файла) | `6af80771d11a8fc9ee7bcec66c8327befae5e67eacdf505dac514786f8f4caa7` |
| `PAIR.log` / `audit.log` | — | `8c4ae3eb7f8f83578f052a404c2561e1fa5d898bf4a85d163056f89e115dd7dd` / `fbbfd7f2ec089dfdc18434d00109b1bf103ddedfcc3465a91612188547be817c` |
| `UNIT-QT.log` / `rc.log` | — | `0c076b31698a8f62dac20e453a4eb7e6631fc94440e11f8d966988734c29a418` / `acff7429c9d73d4a991c3d82150af9b58c0eda7af7644078283576dc0d7434b1` |
| `JUNIT-AUDIT.log` / `RC-AUDIT.log` | оба PASS | `6a9401baf4b34b20aaf7add9d04bc9301106545d7b0ffd4965b4da786dcefaa6` / `1fefa4a46699d1bf626a79e5ad968523ca12971cb269ff7a07e012d9951711e4` |
| `card-BCD.log` / `cleanup.log` | — | `c2be4612548d6dff18568a7e3ae6468d9a8a69d40dcfa1fa4358a68dff950cb5` / `c6b36bfd08ce3e5fb64bee5cddba4fd44bd5e4367eea01b793801f817c23302e` |
| `LEGACY.json` / `FOCUSED.json` / `NUMBER.json` | — | `821abda0…` / `355161c8…` / `b86b337c…` |
| `UNIT_SUMMARY.json` / `OMITTED.json` / `COUNT.json` / `SWITCHED.json` | — | `47192034…` / `7c6dbfcf…` / `8e7f4d69…` / `7e988fe7…` |
| `serial.log` / `IMAGE-CHECK.log` / `SHUTDOWN.json` | — | `70ff8c9277f0eee23fae1ee036c6755a0fd1750a5974d91d6981a858f6732ce9` / `6d21a4698e785567f8e920f60e583a09df7370bdb74a45140a9ec832be9df078` / `b766c513806e94a79166ff09fd5bb16eddfc043523c8cfabaeea5578ae61b305` |

## Замечания обвязки

Единственный прогон VM — **PASS с первого раза**, повторов не было. Две
особенности собственной обвязки, на вердикт не влияющие: (1) гостевая
самопроверка покрытия в `JUNIT-AUDIT` была настроена на прежние округлённые
значения 88,76/83,17 и напечатала `COVERAGE_MARKERS=FAIL`; фактические
показатели из журнала — 88,77/83,19, ворота `JUNIT_AUDIT`/`AUDIT` от этой
метки не зависели; (2) `JUNIT.sha256`, собранный в госте, содержал имена
файлов `unit-qt` без префикса каталога; на хосте манифест пересобран с
корректными путями и проверен (`6af80771…`, 22 файла), XML не менялись.
Обе особенности исправлены без перезапуска тестов и не затрагивают
результаты фаз.

## Изоляция, сохранность и выключение

Гость запущен с `-nic none` (только `lo`), входной диск — `readonly=on` и
`ro,noatime`; внешних запросов к реальным подпискам, сайтам и рабочему шлюзу
не было. Входные суммы сверены после опыта (`INPUTS_AFTER_RC=0`); принятый
qcow2, Qt-кеш, базовый JUnit, оба архива и `added.txt` не изменились;
`boot_id` до/после совпал (значение не публикуется). Временный рабочий
каталог удалён, процессов и временных каталогов не осталось; XGW не
установлен. Сохранены итоговый JUnit (для следующей приёмки), `coverage.xml`,
11 целевых JUnit, JSON сводок, `PAIR.log`, `audit.log`, `UNIT-QT.log`,
`rc.log`, `added.txt`, оба архива и `serial.log`; временные диски, seed и
pin-каталог удалены. На хосте `sudo`, `renice`/`chrt`, команды systemd и
обращения к рабочему шлюзу не выполнялись. Конфигурации, URL проб, сырые
журналы, XML и локальные пути в отчёт не включены.

## Вывод

**Итог — PASS.** `TREE` ok=true (710/710, история 1/0 и 26/0 относительно
принятого и цели); `PAIR` — 7 наблюдений, два ожидаемых RC=2, без записей
помощника; 11/11 целевых групп (390 случаев), `UNIT_QT` 5 844/5 748/96/0
без предупреждений, покрытие 88,77 % строк / 83,19 % ветвей; `LEGACY`,
`FOCUSED`, `NUMBER`, `UNIT_SUMMARY` RC=0, `OMITTED`/`COUNT`/`SWITCHED` —
ожидаемые RC=2; `AUDIT=PASS BASELINE=5798 ADDED=46 FOCUS=390 OMITTED=10
SWITCHED=1`; `CLEANUP`, `SHUTDOWN` — PASS. `HOST_SUDO=SKIPPED`,
`PRIORITY_CHANGE=SKIPPED`, `HOST_READY=SKIPPED`, `HOST_RELOAD=SKIPPED`,
`APPLY=SKIPPED`; рабочая установка и слияние не выполнялись,
`SYSTEMD_RELOAD_PENDING` остаётся за владельцем.
