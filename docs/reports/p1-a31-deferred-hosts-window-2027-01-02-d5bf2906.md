# ThinkCentre · P1 · Отложенное dns.hosts на границе окна перезапуска Xray (итог: PASS)

**Итог: PASS.** A31-P1.1 подтверждён. На родительском коде с тестом кандидата
**REPRO** дал ровно **3 ожидаемых отказа** (`restart` вместо `unchanged`): окно
закрывается после валидации (`03:00–03:30-start0-finish0-validation`), во время
ожидания блокировки (`03:00–03:30-start1-finish1-lock`) и при переходе через полночь
(`23:30–00:15-start2-finish2-lock`); Xray перезапускался вне окна. На кандидате
**FOCUS 3/3** (7,53 с): повторная проверка окна под блокировкой перед перезапуском;
вне окна перезапуска нет, метка deferred и last-good сохранены, dirty отсутствует;
в следующем окне ровно один перезапуск очищает метку, сохраняет конфиг и не
повторяется. **REGRESSION 566/566** за 1435,20 с (23:55 при лимите 25 мин), 0 skip/fail:
`test_applier` 43, `test_diff` 13, `test_daemon` 248, `test_daemon_main` 74,
`test_engine` 35, `test_generator` 52, `test_singbox_generations` 101; **SUMMARY** подтвердил
все 7 обязательных имён и проверки порядка `nfqws2-*`, срочного перезапуска, обновления
ядра, отложенных изменений и сохранения последней рабочей конфигурации. Единственное
изменение в поставке — `src/xgw/apply/applier.py` (второй путь — `tests/test_applier.py`);
192 пути от R6. VM 1601 с, `SHUTDOWN=PASS`, образ `56c6af44…` не изменён;
`SHA256SUMS` — 15 строк (SHA `26559e9b…`), `SHA256SUMS.sha256` (SHA `ade98be9…`),
результаты в закрытом `results-copy`. `CI=NOT_RUN`.

| Поле | Значение |
| --- | --- |
| job_id | `p1-a31-deferred-hosts-window-2027-01-02-d5bf2906` |
| task_sha / task_sha256 | `6f799d1fa48652a2d348ccbf853c75fb67b408ec` / `aac7311a3c6c02740809b612db0a79e63707a1437e59ec8f6e0c62b4fe0a4213` |
| candidate_sha / parent / merge / orig | `d5bf2906…` / `461de23f…` / `07a47c3b…` / `6cd6d8fa…` |
| subscription / source_r2 / target / base | `58b32813…` / `cf36f302…` / `30bff0ad…` / `8bc9b21a…` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/a31-deferred-hosts-window-20270102` / `c31aec51…` |
| docs_head | `b97ae6cc2b9e4e0eb1746b59ffff7915f2b5123b` |
| previous_report / task | `27a009df…` (MD `ce8c631f…`, JSON `76b64baf…`) / `e126937e…` (SHA `d069d80a…`, бандл `e4af8176…`) |
| Время | VM `08:23:29–08:50:10Z` (1601 с); гость `08:25:10–08:49:56Z` (1486 с); `finished_at_utc=2027-01-02T08:54:29Z` |

## Коммиты и привязки (полные SHA)

| Роль | Полный SHA |
| --- | --- |
| candidate | `d5bf2906cf01cdb519f75007cd86995753f76988` |
| parent | `461de23fae1d13eeed2f3d6b6ce8a81a2aa6a852` |
| merge | `07a47c3ba9c35b79b0ee7b6a6fcc3974d9ef4c26` |
| orig | `6cd6d8fac0125ae696a16a660d57695b785c3c57` |
| subscription | `58b3281389036fa42a25a8b5f7aa589df1578e8a` |
| source_r2 | `cf36f302f41e354e34f79e7bc19fec073bdd0abf` |
| previous_report | `27a009df8d340a3974ae68baf11c1ee141a4fc5f` |
| previous_task | `e126937eb70016dea658fe450e453abeddb3e49c` |
| ci_base | `c77d96f12ec1a8c1a1d9b95b15cfa009187b12e5` |
| accepted | `88c6569f6d673c1a05b81a88452dd84287fb481f` |
| target | `30bff0adb238e87b833bdc267fc7cb5741235d5e` |
| base | `8bc9b21a6b4089cb8712f4e84e3675d34babbe4c` |

## A: привязка, источники, входы, окружение

- **PIN=PASS:** задача `6f799d1f…` с родителем `27a009df…`, `task^^`=`b97ae6cc…`,
  `task^^^`=`e126937e…`; бандл `c31aec51…`; родители/merge/orig/R2/R6/база/цель;
  прежние отчёт, ТЗ и бандл сверены; поставка от родителя изменилась только в
  `src/xgw/apply/applier.py`.
- **SOURCES=PASS (27 строк, SHA `f8fe115e…`)**, **INPUTS=PASS (4 входа, SHA `8b409846…`)**:
| Вход | Байт | SHA-256 |
| --- | --- | --- |
| `candidate.tar` | 52756480 | `f9178e1d76d0155338e0a411f4b9cb4f9819e556eb995043104d2e6f559ee33f` |
| `parent.tar` | 52746240 | `3026d5758582a9f122ac8be66397d47f922d1c9b78c987326d604e2808250ce3` |
| `files` | 47 | `6c0304994c8e7f4ecafd0567880f7a4f7e1767539ed531b46965f202629da583` |
| `subscription-files` | 5595 | `f8f7f652e10fa8a2573d94d64df24bc3761a95f48c1f5cbb2c9ddf5a2a2f4a55` |
- **ENVIRONMENT=PASS:** Ubuntu 24.04.5, Python 3.12.3, SQLite 3.45.1, pytest 8.4.2,
  coverage 7.10.7, PyQt6 6.6.1/Qt 6.4.2; манифест `cac36309…`; сеть только `lo`,
  `-nic none`; входной носитель `ro`, результирующий — отдельный `rw`.
- **ANCESTRY:** 7 строк (`parent 0/1`, `merge 0/4`, `orig 0/145`, `base 0/156`,
  `target 0/157`, `subscription 0/17`, `source_r2 0/97`), SHA `acc8b685…`.
- **PAYLOAD:** 710 исходных файлов, SHA `143026fc…`; `source-check` 710/710;
  changed_files — 2 пути, subscription_files — 192.

## B/C: воспроизведение, исправление, регрессия

- **REPRO (родитель + тест кандидата):** `REPRO RC=1`; 3 failed за 9,33 с:
  - `test_deferred_hosts_rechecks_window_before_restart[03:00-03:30-start0-finish0-validation]`
    — окно закрылось после валидации конфигурации;
  - `[03:00-03:30-start1-finish1-lock]` — окно закрылось при ожидании блокировки;
  - `[23:30-00:15-start2-finish2-lock]` — переход через полночь, окно закрылось при
    ожидании блокировки.
  Во всех трёх: `AssertionError: assert 'restart' == 'unchanged'` — родитель
  перезапускал Xray вне окна.
- **FOCUS (кандидат):** `FOCUS RC=0`; 3 passed за 7,53 с. Под блокировкой перед
  перезапуском окно проверяется повторно; вне окна перезапуска нет; метка deferred и
  last-good сохранены; dirty отсутствует; в следующем окне один перезапуск очищает
  метку, сохраняет конфиг и не повторяется.
- **REGRESSION (кандидат):** `REGRESSION RC=0`; **566 passed** за 1435,20 с (23:55):
  `test_applier` 43, `test_diff` 13, `test_daemon` 248, `test_daemon_main` 74,
  `test_engine` 35, `test_generator` 52, `test_singbox_generations` 101; 0 skip/fail.
  SUMMARY подтвердил `test_shared_dialers_are_added_before_clients_and_removed_last`,
  `test_nfqws2_dialer_is_applied_and_removed_via_api`,
  `test_deferred_hosts_use_latest_config_once_at_restart_window`,
  `test_deferred_hosts_never_overwrite_another_apply`,
  `test_deferred_dns_waits_for_window_and_core_update`,
  `test_pending_restart_is_urgent_when_all_dead`,
  `test_same_config_recovery_preserves_last_good_when_restart_fails`.
- **SUMMARY:** `SUMMARY RC=0`; `REPRO=PASS EXPECTED_FAILURES=3 FOCUS=PASS CASES=3`;
  `REGRESSION=PASS CASES=566` с разбивкой по модулям; 0 пропусков и отказов в
  FOCUS/REGRESSION.

## Критерии

| ID | Итог | Наблюдение |
| --- | --- | --- |
| **BIND** | **PASS** | PIN/SOURCES/INPUTS/ENVIRONMENT PASS; бандл c31aec51, 27 источников, 4 входа, 710 файлов поставки (payload 143026fc…); единственное изменение в поставке от родителя — src/xgw/apply/applier.py; второй путь родителя — tests/test_applier.py; 192 пути от R6; ancestry 7 строк SHA acc8b685… |
| **REPRO** | **PASS** | Родительский код + тест кандидата: 3/3 ожидаемых отказа за 9,33 с — [03:00-03:30-start0-finish0-validation], [03:00-03:30-start1-finish1-lock], [23:30-00:15-start2-finish2-lock]; все три: assert 'restart' == 'unchanged' — перезапуск вне окна после валидации/во время ожидания блокировки, включая переход через полночь |
| **FOCUS** | **PASS** | 3/3 passed за 7,53 с на кандидате: повторная проверка окна под блокировкой; вне окна перезапуска нет, метка и last-good сохранены, dirty отсутствует; в следующем окне ровно один перезапуск очищает метку, сохраняет конфиг и не повторяется |
| **REGRESSION** | **PASS** | 566/566 passed за 1435,20 с (23:55, лимит 25 мин), 0 skip/fail: test_applier 43, test_diff 13, test_daemon 248, test_daemon_main 74, test_engine 35, test_generator 52, test_singbox_generations 101; SUMMARY подтвердил все 7 обязательных имён, порядок nfqws2-*, срочный перезапуск, обновление ядра, отложенные изменения и сохранение последней рабочей конфигурации |
| **RESULTS_SHUTDOWN** | **PASS** | 17 файлов результата (15 выходов + SHA256SUMS + SHA256SUMS.sha256) перенесены и проверены: SHA256SUMS 15 строк SHA 26559e9b…, SHA256SUMS.sha256 SHA ade98be9…; результаты в закрытом results-copy; QEMU_RC=0 (ELAPSED_S=1601), guest_power_down=true, qemu-img check 0, disk_io_errors 0/0, образ 56c6af44… не изменён; сеть только lo |

## D: результаты и SHUTDOWN

- 17 файлов результата: 15 выходов + `SHA256SUMS` (15 строк, SHA `26559e9b…`) +
  `SHA256SUMS.sha256` (77 байт, SHA `ade98be9…`, строка
  `26559e9be2ca3fd869ede93aeb686cfa7e7798187fa2dd571c09e0abb047708c  SHA256SUMS`).
- Результаты скопированы в закрытый `results-copy` (0700/0400); `sha256sum -c` по
  `SHA256SUMS` и `SHA256SUMS.sha256` — OK. На GitHub публикуется только отчёт.
- **SHUTDOWN=PASS:** `QEMU_RC=0` (`ELAPSED_S=1601`), `guest_power_down=true`,
  `image_check_exit=0`, `disk_io_errors_before/after=0`, `reasons=[]`;
  `HOST_INNER_RC=0`, `HOST_END_UTC=08:49:56Z`; `qemu-img check` без ошибок; образ-основа
  `56c6af44…` до и после не изменён; сеть только `lo`.
- **Первый отказ:** REPRO — ожидаемые 3 отказа на родительском коде (описаны выше);
  это воспроизведение дефекта, а не сбой подготовки. FOCUS и REGRESSION на кандидате
  прошли; локальных поправок кода/тестов не было.

## Границы

Только автономная Ubuntu 24.04 VM без сети (только `lo`), с синтетическими данными и
подменами служб. Реальные службы, шлюз, устройства, конфигурация, БД и журналы не
затрагивались; на хосте не было сборки, распаковки и запуска проверок. Проверка
относится к границе окна перезапуска Xray; для нового кода нужен отдельный архив,
установка и слияние требуют отдельных решений владельца. `CI=NOT_RUN`,
`DIRECTORY=NOT_RECHECKED`, `prior_directory=TWO_CONFIGURED`, `OBSERVATION=NOT_RUN`,
`READINESS=NOT_RUN`, `HOST_READY=BLOCKED`, `LIVE_SYSTEMD=NOT_RUN`,
`LIVE_FREEPOOL=NOT_RUN`, `LIVE_SINGBOX=NOT_RUN`, `LIVE_RUSTDESK=NOT_RUN`,
`LIVE_YOUTUBE=NOT_RUN`, `DAY_SELECTIVE=NOT_RUN`, `APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`,
`update_started=false`, `install_possible=false`.

## Вывод

`PIN=PASS`, `SOURCES=PASS` (27), `INPUTS=PASS` (4), `ENVIRONMENT=PASS`,
`REPRO=PASS` (3 ожидаемых отказа), `FOCUS=PASS` 3/3, `REGRESSION=PASS` 566/566
(applier 43, diff 13), `SUMMARY=PASS`, `RESULTS=PASS` (17 файлов, обе ведомости),
`SHUTDOWN=PASS`, **`OVERALL=PASS`**; `CI=NOT_RUN`. Исправление A31-P1.1 подтверждено:
повторная проверка окна под блокировкой предотвращает перезапуск Xray вне окна.

## Выходы и SHA256SUMS (15 строк, SHA-256 `26559e9b…`)

| # | Файл | SHA-256 |
| --- | --- | --- |
| 1 | `./FOCUS.log` | `f8ad0b56b20bd2b22620b878e842a40d44785c2de691b61f0b9e11dffa476d82` |
| 2 | `./FOCUS.xml` | `bd6ef8686eebe44ccc3d78ad0e48044e4fc26bcbbb868e94f5dd27c728e86104` |
| 3 | `./REGRESSION.log` | `c552e8bae5055b5e6365ab1cc162e459e78e59a1c0e5cdbbd319c31a27bda752` |
| 4 | `./REGRESSION.xml` | `2d28bba2092265cc271dbca6844d981c391edeb41843c61f317044b85f7de120` |
| 5 | `./REPRO.log` | `2391ff2583a62398da090e4d9098dd3775dcaef96938e0e95efca1b4c135f554` |
| 6 | `./REPRO.xml` | `1b393252c4a22745480c1ccb5eacff8abbc51154f3ed1d1a4fc35f407ce27745` |
| 7 | `./environment.txt` | `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` |
| 8 | `./files` | `6c0304994c8e7f4ecafd0567880f7a4f7e1767539ed531b46965f202629da583` |
| 9 | `./inputs.sha256` | `8b409846ec8b3ab81564d273be8705ea05b3ae501719603426b8c37481e6ce52` |
| 10 | `./payload.sha256` | `143026fc0bc4c39664a9cb89a20aa21105d412f4cc972e4cf98bb3a3e64f37cd` |
| 11 | `./source-check.log` | `01e546e9e144a98a7ba2c2b27ca9c1ce65eae86570652200979935c5949777a9` |
| 12 | `./sources.sha256` | `f8fe115eb6cec4d8afb4fb5514c18be51baf4d18e3d9bf009eecbdfdabc9c5bc` |
| 13 | `./steps.log` | `b96818e1b7c658e76de1f4a40580058a26513b1bd1abf8c44ffbaf3e43b89510` |
| 14 | `./subscription-files` | `f8f7f652e10fa8a2573d94d64df24bc3761a95f48c1f5cbb2c9ddf5a2a2f4a55` |
| 15 | `./summary.log` | `7a74ca9dfd1e54de733bedc91c770a636ae3ffbd88e7567d2cbe93e9d139a1c4` |

## changed_files (2 пути от родителя)

```
src/xgw/apply/applier.py
tests/test_applier.py
```

## subscription_files (192 пути от R6-ветки)

```
.github/workflows/unit.yml
README.md
REPO_DIGEST.md
VPN_IMPROVEMENT_PLAN.md
android/RELEASE-SIGNING.md
android/app/build.gradle.kts
android/app/src/main/assets/index.html
android/app/src/main/java/net/xgw/android/ConfigCheck.kt
android/app/src/main/java/net/xgw/android/MainActivity.kt
android/app/src/main/java/net/xgw/android/PanelPolicy.kt
android/app/src/main/java/net/xgw/android/PhoneXray.kt
android/app/src/main/java/net/xgw/android/VpnSession.kt
android/app/src/main/java/net/xgw/android/XgwVpn.kt
android/app/src/test/java/net/xgw/android/ConfigCheckTest.kt
android/app/src/test/java/net/xgw/android/PanelPolicyTest.kt
android/app/src/test/java/net/xgw/android/VpnSessionTest.kt
android/gradle.properties
android/gradle/wrapper/gradle-wrapper.properties
docs/handoff/NEXT_STEP.md
docs/helpers/acceptance_test_gate.py
docs/helpers/release_archive_window_readiness.py
docs/helpers/release_backup_window.py
docs/plans/MECHANISMS-2026-12-31.md
docs/plans/ROADMAP.md
docs/plans/STATUS-INDEX.md
packaging/README.md
packaging/verify_release.py
src/xgw/actions.py
src/xgw/apply/applier.py
src/xgw/apply/singbox_generation.py
src/xgw/apply/singbox_process.py
src/xgw/cli.py
src/xgw/config.py
src/xgw/cores.py
src/xgw/cost.py
src/xgw/daemon.py
src/xgw/desync/cache.py
src/xgw/desync/client.py
src/xgw/desync/experiment.py
src/xgw/desync/flowseal.py
src/xgw/desync/monitor_recovery.py
src/xgw/desync/schema.py
src/xgw/desync/vpn_control.py
src/xgw/desync/worker.py
src/xgw/diag.py
src/xgw/engine.py
src/xgw/freepool/pool.py
src/xgw/freepool/probe.py
src/xgw/freepool/stats.py
src/xgw/freepool/store.py
src/xgw/freepool/traffic.py
src/xgw/generator/builder.py
src/xgw/generator/diff.py
src/xgw/generator/phone.py
src/xgw/generator/profiles.py
src/xgw/gui/app.py
src/xgw/gui/listing.py
src/xgw/gui/model.py
src/xgw/gui/operations.py
src/xgw/gui/pages.py
src/xgw/gui/theme.py
src/xgw/gui/traffic.py
src/xgw/gui/window.py
src/xgw/gui/zapret2.py
src/xgw/install.py
src/xgw/logs.py
src/xgw/managed.py
src/xgw/net/lan.py
src/xgw/nfqws2.py
src/xgw/parsers/common.py
src/xgw/parsers/convert.py
src/xgw/parsers/sbjson.py
src/xgw/parsers/xray_json.py
src/xgw/paths.py
src/xgw/store.py
src/xgw/uninstall.py
src/xgw/watch/panel.py
src/xgw/watch/panel_status_runtime.py
src/xgw/watch/shadow.py
src/xgw/watch/standalone.py
src/xgw/watch/status.py
src/xgw/watch/status_page.py
src/xgw/watch/status_snapshot.py
src/xgw/watch/zapret2_control.py
src/xgw/watch/zapret2_management.py
src/xgw/xraycore/binary.py
src/xgw/xraycore/service.py
src/xgw/zapret2.py
tests/requirements-ci.txt
tests/run_unit_ci.sh
tests/stand/lan_client.py
tests/stand/test_machine.py
tests/stand/test_stand_parts.py
tests/stand/test_stand_tailscale.py
tests/test_acceptance_gate.py
tests/test_api_integration.py
tests/test_appapi.py
tests/test_applier.py
tests/test_apply_live.py
tests/test_cli_commands.py
tests/test_convert.py
tests/test_cores.py
tests/test_daemon.py
tests/test_daemon_main.py
tests/test_desync_cache.py
tests/test_desync_event_socket.py
tests/test_desync_flowseal.py
tests/test_desync_monitor_policy.py
tests/test_desync_vpn_control.py
tests/test_desync_worker.py
tests/test_diag.py
tests/test_diff.py
tests/test_dns_protection.py
tests/test_dualcore.py
tests/test_engine.py
tests/test_events.py
tests/test_fq_codel_guarded_rollback.py
tests/test_fragment.py
tests/test_freepool.py
tests/test_freepool_backend.py
tests/test_freepool_cancel.py
tests/test_freepool_candidates.py
tests/test_freepool_diary_window.py
tests/test_freepool_sources.py
tests/test_freepool_traffic.py
tests/test_generator.py
tests/test_gui_map_https.py
tests/test_gui_poll.py
tests/test_gui_qt.py
tests/test_install.py
tests/test_install_code_readiness.py
tests/test_leak_incident.py
tests/test_masking.py
tests/test_nfqws2.py
tests/test_noble_qt_image.py
tests/test_noble_stand_cleanup.py
tests/test_noble_xray_inventory.py
tests/test_notify_page.py
tests/test_ops.py
tests/test_panel.py
tests/test_panel_installed_trial.py
tests/test_parsers.py
tests/test_paths.py
tests/test_playback_seek_flow.py
tests/test_proton_code_backup.py
tests/test_proton_code_live.py
tests/test_release_archive_gui.py
tests/test_release_archive_window_readiness.py
tests/test_release_backup_window.py
tests/test_release_health_watch.py
tests/test_release_provenance.py
tests/test_release_stable_health.py
tests/test_release_status_rollback.py
tests/test_release_subscription_rollback.py
tests/test_release_window_archives.py
tests/test_rotation_journal.py
tests/test_rustdesk_session_evidence.py
tests/test_selective_admission.py
tests/test_selective_vpn_range.py
tests/test_shutdown_invocation_acceptance.py
tests/test_singbox_attestation.py
tests/test_singbox_generations.py
tests/test_singbox_live.py
tests/test_standalone_cdn_compare.py
tests/test_standalone_exit_evidence.py
tests/test_state_db_live_audit.py
tests/test_store.py
tests/test_subscription_pipeline.py
tests/test_t11_panel_login_check.py
tests/test_tailscale_t2.py
tests/test_thinkcentre_acceptance_plan.py
tests/test_usage.py
tests/test_verify_apk_update.py
tests/test_vpn_ui_dashboard.py
tests/test_vpn_ui_map_visibility.py
tests/test_vpn_ui_sidebar.py
tests/test_vpn_ui_window.py
tests/test_watchdog_progress_gate.py
tests/test_xray_outbound_layout.py
tests/test_xray_restart_sections.py
tests/test_xray_traffic_rpc.py
tests/test_xray_transition.py
tests/test_zapret2.py
tests/test_zapret2_panel.py
tests/test_zapret2_redirect.py
tests/test_zapret2_status_reader.py
vpn_ui/main_xgw.py
vpn_ui/xgw/backend.py
vpn_ui/xgw/panels.py
vpn_ui/xgw/sidebar.py
vpn_ui/xgw/tools_window.py
vpn_ui/xgw/window.py
```
