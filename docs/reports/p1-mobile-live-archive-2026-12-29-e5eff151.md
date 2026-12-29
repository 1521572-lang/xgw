# ThinkCentre · P1 · Архив R3 и проверка счётчиков на установленном коде в VM (итог: PASS)

**Итог: PASS — собран воспроизводимый архив R3, оба гостевых интервала проверены, полная
регрессия Unit and Qt прошла, пропуски qemu-img закрыты отдельным повтором, гости выключены
штатно.** Две независимые сборки в первом госте дали побайтно одинаковый архив R3
(2 231 833 байта, SHA-256 `9a4f7fac…`), отличающийся от R2 ровно одним файлом
(`src/xgw/watch/status.py`); дельта к базе — 766/38, к R2 — 766/1. В R2-реплее ровно один
ожидаемый отказ `test_state_counts_applied_servers_after_mobile_retirement` — API показывает
`nodes` 5/243 при списках 3/58; в R3-реплее 5/5 успешно, подтверждены 3/58 в списках, сводке,
CLI и LAN-странице, сохранение статистики разбора и запрет выбора мобильной группы. Полная
регрессия: **6929 тестов — 6829 passed, 100 skipped, 0 failed/error**; 8 групп; покрытие
строк 88,93%, ветвей 83,46%; сравнение с R2: 6751 → 6929, добавлено 178, удалённых 0,
новых пропусков 0, восстановленных 0, пропуски 100 и их причины совпали. Повторившиеся
14 пропусков qemu-img закрыты свежим успешным повтором (14/14) в подготовленной VM с
qemu-utils 8.2.2 на том же `candidate.tar`. На рабочем шлюзе ничего не менялось:
`APPLY=SKIPPED`, `update_started=false`, `install_possible=false`.

| Поле | Значение |
| --- | --- |
| job_id | `p1-mobile-live-archive-2026-12-29-e5eff151` |
| task_sha / task_sha256 | `aceb54f995540ef37c1caf81a525fc5a5656a9f8` / `ef4ca4cd16eb15650984a32ff8d202eb519e921291921485aa60e0b4cf7aee3c` |
| candidate / parent | `e5eff1514539483285310849b5f8f01f40e1cbde` / `9290d8911fec2ec980c533c20ce78b14cbc8f17f` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/mobile-live-archive-20261229` / `c926dca11e9cc74f561f60668dd21ba5265cc15015f4392142cad8926e39e46d` |
| candidate_tar / parent_tar | `f413da0dfcb17426ed41dcca1a9427d5ee7f1c40e0ac5c279e476fbf4a977ff7` / `8173e5c743b24ac7e07da4700534765b939352ff0d73ce443b143850b8d9ae48` |
| prior_report_sha / MD / JSON | `4bb197f5b2227e7b4c3d1167cdc37a521429edb5` / `14d9a678aeb5451390086abfbaa21b8189b5ea67b7d28f587e2527b35cdc449e` / `aa2631c895ccf37110222f55a58fa26039949d935a87d7c007917cac44510bed` |
| Привязка R15 (преддопуск) | ТЗ `6ae180d775bc12a781b2e054f657c325ceb8b1e4` → отчёт `88ce3a55572c92d27548352baf4ac9191e796dcf` (MD `1f69d477…`, JSON `d14601b2…`) |
| Привязка R15 (установка) | ТЗ `46941787a6e40eac1b5b39e6c545de0e0b947021` → отчёт `b24eb7be6c017abb104a6c5dc82431c687bab46b` (MD `aafe3467…`, JSON `6a8f58dd…`) |
| R2 / база / R3 | `2adffdd9…` (2 231 692 B) / `ae5c6b30…` (2 210 773 B) / **`9a4f7fac26325616fd57599dad9a22d2e4e1a20d6dea68004e30ce5ebc9da29b` (2 231 833 B)** |
| Время | `started_at_utc=2026-12-29T05:16:30Z`, `finished_at_utc=2026-12-29T06:57:56Z` |

## Входы и привязка

- **PIN / TARGET_HEADS:** `PIN=PASS`; `TARGET_HEADS=MATCH` (`main` и
  `integration/proton-ui-20261211` = `30bff0ad…`; ref = `e5eff151…`; `0←84` от цели,
  `0←24` от R2-основы). Совпали карточка, бандл, `parent.tar`, `candidate.tar`, прежние
  отчёты (`4bb197f5`, `88ce3a55`, `b24eb7be`), `NEXT_STEP`. Изменён только
  `tests/test_panel.py` (`files` `40509c50…`), относительно R2-основы — только
  `src/xgw/watch/status.py` (`delta` `b5961d74…`), 38 имён (`names` `3ece6640…`).
- **INPUTS=PASS:** 7 входов: `candidate.tar` `f413da0d…`, `names` `3ece6640…`, `delta`
  `b5961d74…`, `baseline.tar.gz` `ae5c6b30…`, `r2.tar.gz` `2adffdd9…`, `r2.xml`
  `3fb1295d…` (JUnit R2, 6751 случай), `unit-qt-environment.txt` `cac36309…`;
  `sources.sha256` `81af56fd…`. Кеш Qt: образ `56c6af44…`, окружение `cac36309…`, запись
  `db7ddd3e…`, принятый базовый образ `b87f0ac5…` — сверены; оверлей создан из кеша.
- **R2 как эталон:** в `r2.xml` 6751 случай и 100 пропусков; R2-архив не подменялся
  кандидатом.

## Сборка R3 и дельты (гость 1: архив + два реплея)

- **REPACK_1 = PASS, REPACK_2 = PASS:** в одном гостевом сеансе (VM, только `lo`, вход
  только для чтения, чистый префикс) дважды распакован `candidate.tar` и выполнен
  `release_repack`; обе сборки дали файл `xgw-0.2.0-linux-x86_64-zapret2.tar.gz` одинакового
  размера **2 231 833 B** и SHA-256 **`9a4f7fac…`**; контрольные sidecar обеих сборок
  совпали (`b3f87f62…`); `dist1` и `dist2` побайтно равны (`REPRODUCIBLE=PASS`). R3
  отличается от R2 (`2adffdd9…`, 2 231 692 B); версия программы в R3 остаётся 0.2.0,
  нативный комплект 1.0.9 сохранён.
- **DELTA_BASE=PASS:** `ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=38`; изменённые файлы
  совпали с `names`.
- **DELTA_R2=PASS:** `ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=1`; единственное отличие от
  R2 — `src/xgw/watch/status.py`.
- **R2_REPLAY=PASS:** `REPLAY_RC=0`, `PYTEST_RC=1`, `CASES=1`, `OUTCOME=failure`;
  `MANIFEST=MATCH FILES=636`, `IMPORTS=INSTALLED_PREFIX`, SHA-256 установленного
  `status.py` — `3bff8ae6…`. Единственный отказ — `tests/test_panel.py:3504`
  `test_state_counts_applied_servers_after_mobile_retirement`: при списках 3/58 API вернул
  `nodes` `members=5`, `spares=243` вместо 3/58 — ровно тот дефект, что и в живом R2.
  Других падений/ошибок нет.
- **R3_REPLAY=PASS:** `REPLAY_RC=0`, `PYTEST_RC=0`, `CASES=5`, `OUTCOME=passed`
  (5 passed, 0 skipped); SHA-256 установленного `status.py` — `85b7aa26…`. Проверены
  3/58 в списках, `nodes`, строке CLI «Узлов: 3 активных, 58 запасных» и LAN-странице
  (`render_page`), сохранение статистики разбора (`dropped`, `duplicates`, `excluded`) и
  запрет выбора мобильной группы; два прежних теста сводки/панели также прошли.
- **Выключение гостя 1:** `QEMU_RC=0`, 170 с (05:18:19–05:21:09 UTC), `guest_power_down=true`,
  IO ошибок 0/0, `qemu-img check` RC=0; `SHUTDOWN=PASS`.

## Полная регрессия Unit and Qt (гость 2, отдельная VM)

- **UNIT_QT=PASS:** `RC=0`, **4629 с** (77 мин 09 с; QEMU 4691 с, 05:23:22–06:41:33 UTC);
  8 групп: `unit` 6552 passed / 100 skipped; `test_gui_poll` 12; `test_gui_pool_replies` 53;
  `test_gui_qt` 61; `test_vpn_ui_dashboard` 97; `test_vpn_ui_map_visibility` 1;
  `test_vpn_ui_sidebar` 44; `test_vpn_ui_window` 9. Итого **6929 тестов: 6829 passed,
  100 skipped, 0 failed, 0 error**. Покрытие: строки **45468/51129 = 88,93%**, ветви
  **14721/17638 = 83,46%**. `GUI_PASS` для 7 GUI-групп (277 тестов).
- **UNIT_SUMMARY=PASS:** `RC=0`, `ok=true`; все 9 обязательных проверок `required`
  прошли; `total` 6829/100/0/0; окружение совпало с входным `unit-qt-environment.txt`
  (`cac36309…`); `noble_vm_baseline --prepare-offline-guest` — `OFFLINE_GUEST=PASS`;
  `run_unit_ci.sh` контрольная сумма — OK.
- **COMPARE=PASS:** R2 6751 → R3 6929; добавлено **178**, удалённых 0, новых пропусков 0,
  восстановленных 0; пропусков 100 и в R2, и в R3; все добавленные прошли, все 100
  пропусков совпали по именам и причинам с R2 (0 отличий в сообщениях). Три новых случая
  счётчиков присутствуют в добавленных и прошли:
  `test_state_counts_applied_servers_after_mobile_retirement`,
  `test_status_summary_uses_applied_roles_after_mobile_retirement`,
  `test_status_summary_handles_empty_view_and_missing_history`. Новые имена по модулям:
  `test_release_health_watch` 94, `test_release_stable_health` 34,
  `test_release_backup_window` 14, `test_rotation_journal` 14,
  `test_release_window_archives` 10, `test_release_mobile_regression` 8,
  `test_runtime` 2, `test_panel` 1, `test_release_native_audit` 1 (полный список — в
  приватном `compare.json`; 178 имён).
- **Пропуски (100):** 24 — нет `XGW_XRAY_BIN` (интеграционный API); 17 — нужны `nft` и
  root; 14 — qemu-img; 9 — нужны `XGW_XRAY_BIN`, `XGW_SINGBOX_BIN` и root; 7 — нет
  `XGW_XRAY_BIN` (применение на живом Xray); 4 — изолированная systemd-recovery; 4 —
  изолированный Xray-transition; 4 — изолированный root-preflight; 2 — нет
  `XGW_XRAY_BIN` (живая проверка); 2 — нужен Xray; 2 — два закреплённых бинарника; и 11
  единичных причин (root, nftables, dnsmasq, отдельная сеть, конкретный Xray и т. п.).
  Все они — прежние штатные пропуски R2; новых ошибок под видом окружения нет. Пропуски
  qemu-img закрыты RETRY.
- **Выключение гостя 2:** `QEMU_RC=0`, `guest_power_down=true`, IO 0/0, `qemu-img check`
  RC=0; `SHUTDOWN=PASS`.

## RETRY (qemu-img)

- В среде Qt-образа `qemu-img` отсутствует, поэтому прежний пропуск qemu-img повторился:
  14 пропусков, включая `test_subscription_browser_recovery::test_rebuild_uses_accepted_base_in_new_directory`
  (тот самый случай, что закрывался отдельным прогоном в R2), а также 5 тестов
  `test_noble_browser_image`, 8 тестов `test_noble_qt_image`.
- В отдельном одноразовом prep-сеансе того же оверлея с временным сетевым адаптером
  установлен `qemu-utils=1:8.2.2+ds-0ubuntu1.20` (`APT_UPDATE_RC=0`, `APT_INSTALL_RC=0`,
  `QEMU_IMG_PRESENT=0` до установки); затем в офлайн-сеансе на **том же `candidate.tar`**
  прогнаны все 14 qemu-img-зависимых случаев: **RETRY=PASS**, `RC=0`, **14 passed** за
  16,02 с; `qemu-img version 8.2.2`; `RETRY.xml` `67c175a1…`, `RETRY.log` `e1f68616…`,
  `qemu-img.txt` `6765c47f…`, `rc.log` `81435da4…`. Первый результат (14 skipped в
  полном прогоне) сохранён; повтор не подменяет его.
- Выключение retry-гостя: `QEMU_RC=0`, 73 с, `guest_power_down=true`, IO 0/0,
  `qemu-img check` RC=0; `SHUTDOWN=PASS`. Prep-гость также завершился штатно
  (`reboot: Power down`, `QEMU_RC=0`).

## Очистка и сохранение

- **CLEANUP=PASS:** активных процессов QEMU нет; временных сетевых пространств имён нет;
  временные каталоги гостей на хосте отсутствуют; временный `pin` удалён после публикации;
  крупные образы/диски VM удалены после извлечения результатов.
- Артефакты сохранены приватно: архив R3 с sidecar, оба дистрибутива сборки, JUnit/логи
  реплеев, все 8 групп и объединённый JUnit, `coverage.xml`, `summary.json`,
  `compare.json`, `RETRY.*`, `qemu-*.txt`, `UNIT_QT.log`, серийные журналы и отчёты
  выключения; входы и R2/базовый архивы сохранены рядом. В публикацию входят только
  счётчики, имена проверок, относительные времена и контрольные суммы; путей, сырых
  данных, конфигураций и XML в отчёте нет.

## Свидетельства и SHA-256

| Свидетельство | SHA-256 |
| --- | --- |
| `A.log` / `B1.log` | `70a1147e…` / `c7e5c87d…` |
| входы: `candidate.tar` / `parent.tar` / `code.bundle` | `f413da0d…` / `8173e5c7…` / `c926dca1…` |
| `files` / `delta` / `names` / `sources.sha256` | `40509c50…` / `b5961d74…` / `3ece6640…` / `81af56fd…` |
| R3-архив / sidecar | `9a4f7fac…` / `b3f87f62…` |
| `build1.log` / `build2.log` / `r3.sha256` / `size` | `d8817d45…` / `8692f0db…` / `b8cefba1…` / `843cc518…` |
| `base.log` / `r2.log` (VM1) | `6ed074ed…` / `1e4a7581…` |
| `r2.xml` / `r3.xml` / `r2.log` / `r3.log` / `rc.log` | `8ef50957…` / `5bf7a80e…` / `1e4a7581…` / `670212b7…` / `3e824723…` |
| VM1 serial / host | `8f9cbaa4…` / `e27712d1…` |
| `UNIT_QT.log` / `summary.json` / `compare.json` / `rc.log` | `37927efb…` / `d518bd6e…` / `73107f71…` / `5090fa6f…` |
| `environment.txt` / `prepare.log` / идентификатор загрузки гостя | `cac36309…` / `4079db5b…` / `f8697058…` |
| `junit.xml` / `junit-unit.xml` | `aafb94d5…` / `c6cc9fec…` |
| `junit-test_gui_poll.xml` / `_gui_pool_replies` / `_gui_qt` | `38409db6…` / `95b958cc…` / `b932c5ec…` |
| `junit-test_vpn_ui_dashboard.xml` / `_map_visibility` / `_sidebar` / `_window` | `c74620a5…` / `4884eee8…` / `8ef84e38…` / `d1d98cb7…` |
| `coverage.xml` | `6641bec7…` |
| VM2 serial / host | `6ed67e88…` / `01954665…` |
| `RETRY.xml` / `RETRY.log` / `qemu-img.txt` / `rc.log` | `67c175a1…` / `e1f68616…` / `6765c47f…` / `81435da4…` |
| retry/prep serial | `4b10b267…` / `49b30f78…` |
| shutdown JSON (VM1 / VM2 / retry) | `b766c513…` (все три) |

## Вывод

`PIN=PASS`, `TARGET_HEADS=MATCH`, `INPUTS=PASS`. `REPACK_1=PASS`, `REPACK_2=PASS`,
`REPRODUCIBLE=PASS`: R3 — **2 231 833 B**, SHA-256 **`9a4f7fac…`**, обе сборки идентичны.
`DELTA_BASE=PASS` (766/38), `DELTA_R2=PASS` (766/1, только `status.py`). `R2_REPLAY=PASS`
(ровно один ожидаемый отказ: `nodes` 5/243 при списках 3/58), `R3_REPLAY=PASS` (5/5; 3/58
в списках, сводке, CLI и LAN-странице; статистика разбора сохранена; выбор мобильной
группы запрещён). `UNIT_QT=PASS` (6929: 6829 passed, 100 skipped, 0 failed/error; 8 групп;
строки 88,93%, ветви 83,46%), `UNIT_SUMMARY=PASS` (9/9 required, `ok=true`),
`COMPARE=PASS` (6751 → 6929, +178, 0 missing, 0 новых пропусков, 0 восстановленных,
причины 100 пропусков совпали с R2; три новых случая счётчиков прошли), `RETRY=PASS`
(14/14 qemu-img-случаев в подготовленной VM с qemu-utils 8.2.2 на том же `candidate.tar`),
`CLEANUP=PASS`, `SHUTDOWN=PASS`, `OVERALL=PASS`. На рабочем шлюзе ничего не менялось:
`APPLY=SKIPPED`, `update_started=false`, `install_possible=false`. R3 и артефакты сохранены
приватно для следующего этапа приёмки.
