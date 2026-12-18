# ThinkCentre · P2 · Замена открытого Qt-окна после обновления ресурсов

Проверка следующего шага обновления Qt-панели: учитывает ли отпечаток запуска
поставляемые ресурсы (карту, иконки, иллюстрации) и заменяет ли новый экземпляр уже
открытое окно при изменении этих ресурсов. Кандидат `82b13240` меняет
`vpn_ui/main_xgw.py` (добавляет `_instance_stamp` с учётом ресурсов из манифеста,
отсутствующие опциональные ресурсы пропускаются) и `tests/test_gui_qt.py`.

В одноразовой Noble VM без сети (offscreen и X11 через `xvfb-run` + `dbus-run-session`):

- **`BASELINE`** (родитель `d465bac4` с тестом кандидата): **5 failed, 1 passed**
  (16,84 с) — ожидаемое воспроизведение дефекта. Первая причина:
  `test_proton_launch_stamp_changes_with_packaged_asset[assets/map_points.json]` —
  отпечаток запуска остался `dcce2cbb1a167212` после изменения байтов карты при
  сохранённом `mtime`; так же для `InfoCircle_16.svg` и `settings.png`; отдельно не
  изменился отпечаток при удалении опциональной иконки, а при изменении карты новый
  экземпляр не заменяет открытый (`fresh.notify_running()` вернул `True`, сокет не
  освобождён). Единственный успешный — `test_proton_launch_stamp_keeps_existing_code_and_frame_rules`
  (прежние правила кода/рамки не сломаны).
- **`TARGET`** (кандидат, offscreen): **6 passed** (6,40 с), RC=0 — те же шесть случаев:
  три типа ресурсов, наличие опционального ресурса, прежние правила и замена открытого
  экземпляра.
- **`X11`** (кандидат, `xcb`): **8 passed** (9,97 с), RC=0 — шесть новых проверок плюс
  `test_new_version_replaces_the_open_window_of_the_old_one` (прежняя передача сокета при
  обновлении кода) и `test_launcher_default_and_persistent_builtin_rollback` (штатный
  запуск запасного интерфейса).
- **`REGRESSION`** (кандидат, offscreen): **155 passed** (1491,03 с = 24:51), 0 failed,
  0 skipped, 0 errors — `tests/test_gui_qt.py`, `tests/test_vpn_ui_window.py`,
  `tests/test_vpn_ui_dashboard.py`, `tests/test_vpn_ui_sidebar.py`,
  `tests/test_vpn_ui_map_visibility.py`.
- **`PREFIX`** (изолированный префикс): **PASS**, RC=0 — `MANIFEST=MATCH FILES=636`,
  `PREFIX=PASS IMPORTS=INSTALLED_PREFIX ASSET_HANDOVER=PASS RESTORE=MATCH`;
  `import_root` и манифест указывают в установленный префикс, `main_xgw.py` и карта
  совпадают с деревом кандидата, отпечаток меняется после изменения байтов карты в
  префиксе и возвращается к исходному после восстановления.

**Одиночный экземпляр и освобождение сокета подтверждены:** при совпадающих байтах
повторный запуск поднимает существующее окно (`test_second_start_raises_the_first_window`
в регрессии: `notify_running()` истинен, новых экземпляров нет; в префиксе отпечаток
стабилен). При изменении ресурсов (`test_proton_asset_update_replaces_open_instance`,
`test_new_version_replaces_the_open_window_of_the_old_one`) старый экземпляр получает
замену, `old.server.isListening()` становится ложным, новый `listen` и обработка
следующего запуска работают в одном экземпляре. После восстановления байтов отпечаток
возвращается к исходному (`RESTORE=MATCH`).

`PIN`, `IMAGE`, `PACKAGES`, `BASELINE`, `TARGET`, `X11`, `REGRESSION`, `PREFIX`,
`SHUTDOWN` — **PASS**; рабочий шлюз и графический сеанс не затрагивались —
**`APPLY=SKIPPED`**. Итог — **`PASS`**.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-gui-packaged-asset-handover-2026-12-18-82b13240` |
| SHA ТЗ (коммит публикации карточки) | `a7b187cba9ecb03130b0d43633daca2afb519abd` |
| Последний отчёт очереди (08:32 UTC) | `aa617501cfe0e04a6951d038f8ea6aaae8dfb3d9` — `2026-12-18T0832Z_p1-gui-server-action-focus-system.md`, входит в ТЗ |
| Кандидат | `82b13240e0ce518b46ed8edb978e2914be2f058a` |
| Родитель и предок бандла | `d465bac41ad399aa85339576f730658eefd732c0` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/gui-packaged-asset-handover-20261218` — `list-heads` = кандидат |
| SHA-256 бандла | `40633c7fae25374e532237339749b4699aa32df037e90f1a0640dcd8589da64b` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `773a5bf5ff90ea4645a16b7df91d001c75143127bdb7218b9eefb77594de9b35`; изменены 2 файла: `tests/test_gui_qt.py`, `vpn_ui/main_xgw.py` (список — `e7c5f4caa03a50bd3f31568584d0116d1a5b2f37838372ea10da4c23f52b3847`); сверен на хосте и в госте |
| SHA-256 parent.tar | `b9d8fbdc85c35931a7371c8fd477c170449fdcb7fe7a6854cc7b6bd6c61f47ad` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до создания оверлея и после выключения |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, QEMU 8.2.2, Python 3.12.3; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, pytest 8.4.2, PyQt6 `6.6.1`, Qt `6.4.2`, Xvfb `21.1.12`, dbus `1.14.10`; `boot_id` `0a6c669f-7e6b-4850-8622-6235b2d408fb` |

## Результаты по фазам

| Фаза | Итог | Счётчик | Основание / первая причина |
| --- | --- | --- | --- |
| `PIN` | **PASS** | — | карточка и бандл закреплены в коммите ТЗ; `parent`, `report`, `shutdown` достижимы; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; SHA-256 списка изменённых путей — 2 ожидаемых файла; SHA-256 `candidate.tar`, `parent.tar` и `sources.sha256` сверены на хосте и в госте |
| `IMAGE` | **PASS** | 0 ошибок | `qemu-img check` — 0 ошибок: 2,16 % после подготовки, 2,89 % после прогона; SHA-256 принятого qcow2 совпал до и после; гость без сети (`-nic none`, только `lo`), входы на отдельном ext4-диске с `readonly=on`, смонтированы `ro` |
| `PACKAGES` | **PASS** | — | базовые проверки среды `PACKAGES=PASS`; для X11 в одноразовую копию с временной сетью установлены `xvfb 2:21.1.12-1ubuntu1.9`, `dbus-x11 1.14.10-4ubuntu4.2`, `xauth 1:1.1.2-1build1`, `dbus 1.14.10-4ubuntu4.2`, `libxcb-cursor0 0.1.4-1build1`, `libxcb-xinerama0 1.15-1ubuntu2`, `libxkbcommon-x11-0 1.6.0-1build1`, `libegl1 1.7.0-1build1`, `libgl1 1.7.0-1build1`, `libxcb-icccm4 0.4.1-1.1build3`, `libxcb-image0 0.4.0-2build1`, `libxcb-keysyms1 0.4.0-1build4`, `libxcb-render-util0 0.3.9-1build4`, `libxcb-shape0 1.15-1ubuntu2`, `libxcb-xkb1 1.15-1ubuntu2`, `libxkbcommon0 1.6.0-1build1`, `libxcb-randr0 1.15-1ubuntu2`, `libxcb-sync1 1.15-1ubuntu2`, `libxcb-xfixes0 1.15-1ubuntu2`, `libxcb-glx0 1.15-1ubuntu2`, `libfontconfig1 2.15.0-1.1ubuntu2`; дымовые проверки Qt `offscreen` и `xcb` прошли; подготовительный QEMU завершился штатно, ~4 мин 46 с |
| `BASELINE` | **PASS (воспроизведение дефекта)** | **5 failed, 1 passed** (16,84 с), RC=1 | первая причина: отпечаток запуска не изменился при изменении байтов `assets/map_points.json` (`dcce2cbb1a167212` до и после, `mtime` сохранён); также `InfoCircle_16.svg`, `settings.png`; не изменился при удалении опциональной иконки; при изменении карты `fresh.notify_running()` вернул `True` (замены и освобождения сокета нет); прежние правила кода/рамки прошли |
| `TARGET` | **PASS** | **6 passed** (6,40 с), RC=0 | 3 параметризованных ресурса + наличие опционального ресурса + прежние правила + замена открытого экземпляра |
| `X11` | **PASS** | **8 passed** (9,97 с), RC=0 | шесть новых проверок + прежняя передача сокета при обновлении кода + штатный запуск запасного интерфейса; Xvfb + dbus |
| `REGRESSION` | **PASS** | **155 passed** (1491,03 с = 24:51), RC=0 | 0 failed, 0 skipped, 0 errors; все пять файлов регрессии; полный список случаев — в JUnit/логах |
| `PREFIX` | **PASS** | RC=0 | `MANIFEST=MATCH FILES=636`; `PREFIX=PASS IMPORTS=INSTALLED_PREFIX ASSET_HANDOVER=PASS RESTORE=MATCH`; `import_root`/манифест указывают в установленный префикс, `main_xgw.py` и карта совпали с кандидатом, отпечаток изменился после правки карты в префиксе и вернулся после восстановления |
| `SHUTDOWN` | **PASS** | QEMU RC=0 | один `sudo -n systemctl poweroff` (код 0); `qemu-img check` — 0 ошибок; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, ошибок диска до/после 0/0; от `POWEROFF_REQUEST` до `reboot: Power down` ~8,7 с; от запуска QEMU до выхода ~28 мин 41 с |
| `APPLY` | **`SKIPPED`** | — | рабочий шлюз и рабочий графический сеанс не затрагивались; установка на шлюз не выполнялась |

Незавершённых фаз нет. Для `BASELINE` отказы ожидаемы и являются воспроизведением
дефекта; `TARGET`, `X11`, `REGRESSION`, `PREFIX` завершились без отказов и пропусков.

## `BASELINE`: причины отказов

| Случай | Результат на родителе | Причина |
| --- | --- | --- |
| `test_proton_launch_stamp_changes_with_packaged_asset[assets/map_points.json]` | **FAIL** | отпечаток запуска не изменился (`dcce2cbb1a167212` до и после) при изменении байтов карты с тем же `mtime` |
| `test_proton_launch_stamp_changes_with_packaged_asset[assets/icons/InfoCircle_16.svg]` | **FAIL** | то же для иконки |
| `test_proton_launch_stamp_changes_with_packaged_asset[assets/illustrations/dark/settings.png]` | **FAIL** | то же для иллюстрации |
| `test_proton_launch_stamp_tracks_optional_packaged_asset_presence` | **FAIL** | отпечаток не изменился после удаления опциональной иконки |
| `test_proton_asset_update_replaces_open_instance` | **FAIL** | после изменения карты новый экземпляр не заменяет открытый: `fresh.notify_running()` вернул `True`, старый сокет продолжает обслуживать запуск |
| `test_proton_launch_stamp_keeps_existing_code_and_frame_rules` | **PASS** | прежние правила (локальные файлы, `--theme`, `--native-titlebar`, `.py` кода) работают |

## Одиночный экземпляр, замена и сокет

- **Совпадающие байты:** `test_second_start_raises_the_first_window` (в `REGRESSION`)
  подтверждает, что повторный запуск с тем же отпечатком поднимает существующее окно
  (`notify_running()` истинен, новый экземпляр не создаётся); в `PREFIX` отпечаток при
  неизменных байтах стабилен (`before == _instance_stamp(False)`).
- **Изменение ресурсов:** `test_proton_asset_update_replaces_open_instance` (TARGET и
  X11) и `test_new_version_replaces_the_open_window_of_the_old_one` (X11) подтверждают
  замену: старый экземпляр получает сигнал замены, `old.server.isListening()` становится
  ложным (сокет освобождён), новый экземпляр успешно `listen` и обрабатывает следующий
  запуск; `fresh.notify_running()` для заменяющего запуска — `False`.
- **Восстановление:** после возврата байтов карты отпечаток возвращается к исходному
  (`RESTORE=MATCH` в `PREFIX`, проверки TARGET).

## Примечания

- **Нагрузка хоста и тайм-аут регрессии.** Во время прогона load average хоста держался
  около 9; первый запуск `REGRESSION` был остановлен штатным 15-минутным лимитом на 40-м
  тесте `test_vpn_ui_dashboard.py` (RC=124, это не падение теста). Повторный прогон в
  той же одноразовой VM выполнен с увеличенным **только для `REGRESSION`** лимитом 30 мин;
  все **155** тестов прошли за 24:51 без падений и пропусков. Логи первой попытки
  сохранены локально вместе с итоговыми.
- **Служебный `ALL_RC`.** Напечатанное обвязкой `ALL_RC=1`/`GUEST_CHECK_RC=1` — артефакт
  её собственной проверки: функция `record` не возвращала ненулевой код `BASELINE`,
  поэтому условие «`baseline_rc != 0`» не выполнилось. Фактические результаты и коды фаз:
  `BASELINE` 5 failed / 1 passed (RC=1, ожидаемо), `TARGET` 6/0 (RC=0), `X11` 8/0
  (RC=0), `REGRESSION` 155/0 (RC=0), `PREFIX` RC=0, SHA-256 входов RC=0.
- **Изоляция.** Принятый qcow2 скопирован в одноразовый оверлей; X11-зависимости
  поставлены только в одноразовую копию с временным сетевым адаптером; измерительный
  гость запущен с `-nic none` (только `lo`), входы (`candidate.tar`, `parent.tar`,
  `sources.sha256`) — на отдельном диске, смонтированы `ro`; SHA-256 входов сверены до и
  после. Логи/JUnit всех прогонов, включая `BASELINE`, `TARGET`, `X11`, `REGRESSION`,
  `PREFIX`, сохранены локально. Принятый образ не менялся, финальный `qemu-img check` — 0
  ошибок; временные диски, seed, оверлей, распакованные исходники и pin-каталог удалены.
- Рабочий шлюз и графический сеанс не затрагивались; контрольные суммы конфигурации
  шлюза и состояние служб `xgw`, `xgw-xray`, `xgw-singbox` (`active`, прежние `MainPID`,
  `NRestarts=0`) совпали до и после — **`APPLY=SKIPPED`**.

## Вывод

Кандидат `82b13240` добавляет учёт поставляемых ресурсов (карта, иконки, иллюстрации) в
отпечаток запуска Qt-окна и тем самым обеспечивает замену открытого экземпляра при
изменении ресурсов; при совпадающих байтах сохраняется один экземпляр. На родителе
воспроизведены пять отказов (три типа ресурсов, удаление опционального ресурса, отсутствие
замены открытого экземпляра) при одном успешном прежнем сценарии; на кандидате `TARGET`
6/6, `X11` 8/8, полная регрессия **155/155** без падений и пропусков, `PREFIX=PASS` с
совпадением манифеста (636 файлов), `import_root`, `main_xgw.py`, карты и возвратом
отпечатка после восстановления. Одиночный экземпляр при совпадающих байтах и освобождение
сокета при замене подтверждены. Гость выключен штатно, принятый образ и входы не
изменились, рабочий шлюз и графический сеанс не затронуты — **`APPLY=SKIPPED`**. Итог —
**`PASS`**.
