# ThinkCentre · P1 · Условия обновления R5 при трёх участниках и 58 запасных (итог: PASS)

**Итог: PASS.** В одноразовой офлайн-VM пройдены **586/586** контрактов (576 прежних + 10
новых): `TARGET 586/586` за 58,37 с, `CLI_REGRESSION=PASS`, **субъекты R4 18** и **R5 24**
сохранены, **`PRIOR_XML=PASS 576/576`**. Новые 10 сценариев окна с **тремя участниками и
58 запасными**: 4 успешных (`healthy` 300 с; `checking` — снимок на 300 с, завершение на
310 с; `unmeasured` — сброс на 150 с, завершение на 460 с; `assembly` — сброс на 150 с,
завершение на 460 с) и **6 блокировок** (`new_member` — 150 с, `XGW_MEMBERS_CHANGED`;
`unavailable` — 40 с, `XGW_MEMBERS_UNAVAILABLE`; `daemon` — 300 с,
`SYSTEMD_DAEMON_CHANGED_DURING_READ`; `mixed_files` — 300 с,
`SUBSCRIPTION_PICKER_BASELINE_MISMATCH`; `missing_unit` — 300 с,
`MOBILE_REGISTERED_UNITS_MISMATCH`; `bundle` — 300 с, `MOBILE_RELEASE_BUNDLE_NOT_MATCHED`).
Архивы: `DELTA_R2` 766/7, `DELTA_R4` 766/1, `PAIR_LAYOUT` 636/629/7/1, `R4_AS_R5=REJECTED`,
**`STAGED_LAYOUT=PASS BASELINE=636 MIXED=635 RESTORED=636`** (временная копия R2, подмена
одного `sidebar.py` на R5 и возврат). **`SIDECAR_REVIEW=PASS`:** в JSON прежнего отчёта пары
одно поле `r4_sidecar_sha256` содержит опечатку `…d7a1b2`; фактический `reference.sha256`,
`inputs.files`, MD, ТЗ и `sources.sha256` содержат верное `cc11330e…1599`; `sources.sha256`
восстановлен по 10 записям побайтно (`2897a8f0…`), `count=11` включает сам `sources.sha256`;
прежний отчёт не редактировался. `SHUTDOWN=PASS` (`QEMU_RC=0`), образ-основа `56c6af44…` не
изменён. Рабочий шлюз не затрагивался.

| Поле | Значение |
| --- | --- |
| job_id | `p1-subscription-r5-window-2026-12-30-9ba0abea` |
| task_sha / task_sha256 | `8dd3df0b1e142d5e6f6149ee5505e14da8d0c517` / `46a551bb3d919b0beffd006be6f95b15efe7ae4feb337edc828f53568557bb11` |
| candidate / candidate_sha | `9ba0abea33a1797769f4beb09840fb03ce104977` / `9ba0abea33a1797769f4beb09840fb03ce104977` |
| parent | `370418b0ece3185c90b64be255482cd414a59511` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/subscription-r5-window-20261230` / `98591fdc77103c17d8133c05a7771fdddb344d5d3a3b8aa20f3da777b8e8c24e` |
| candidate_tar / parent_tar / files | `56d249e0…` / `7cc000ce…` / `aa6dd680…` |
| helper / window_tests / tests | `7353560a…` / `e1d82b96…` / `396ca080…` |
| delta / delta4 / names | `eee1e64b…` / `a7019aef…` / `5c363e68…` |
| prior pair report (MD/JSON) | `be892f8545822825edf80e9cfa947cab8157519f` / `06234464…` / `3f985628…` |
| prior contracts XML (576) | `02cd085e07fa7bfdaa874045749adc925d8577ff152a2b85153e925e2d3b8852` |
| R2 / R4 / R5 архивы | `2adffdd9…` / `d26f2038…` / `d2024c2c…` |
| R4 / R5 sidecar | `cc11330e…1599` / `6cb70bbf…` |
| sidebar R2 / R4 / R5 | `0fa5c5ca…` / `9714079c…` / `a835b2d5…` |
| Время | `started_at_utc=2026-12-30T23:02:30Z`, VM `23:14:39–23:18:39Z` (240 с), гость `23:16:31–23:18:27Z`, `finished_at_utc=2026-12-30T23:20:45Z` |

## Привязка, входы, окружение

- **PIN=PASS, TARGET_HEADS=MATCH:** цель — `30bff0ad…`; ветка кандидата — `9ba0abea…`;
  от цели `0←124`, от R2-основы `cf36f302…` — `0←64`; родитель — `0←123` / `0←63`.
  Изменён ровно один файл стенда — `tests/test_release_stable_health.py` (`e1d82b96…`);
  код поставки совпадает с R5; `delta` — 7 файлов R2→R5, `delta4` — только sidebar; `names` —
  39; `files` — 1; бандл и прежние отчёты сверены.
- **INPUTS=PASS (11):** `baseline.tar.gz` `2adffdd9…`, `candidate.tar.gz` `d2024c2c…`,
  `candidate.sha256` `6cb70bbf…`, `reference.tar.gz` `d26f2038…`, `reference.sha256`
  `cc11330e…1599`, `candidate.tar` `56d249e0…`, `delta`, `delta4`, `names`, `prior.xml`
  `02cd085e…` (576); `sources.sha256` (11 строк, включая себя)
  `13df0a592b5533262408a4e30ef8a27008fff04ce74f401a16c2be885be283e3`.
- **ENVIRONMENT=PASS:** образ Qt `56c6af44…` без дополнительных пакетов; манифест
  `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89`; `-nic none`, только
  `lo`, вход только для чтения, новый instance-id.

## SIDECAR_REVIEW (опечатка в JSON прежнего отчёта)

- **Два значения:** ошибочное в поле `r4_sidecar_sha256` JSON отчёта `be892f85…` —
  `cc11330ea72ee73e259946a778bc526474d53a478a45f3d6c9b0c5b5a50d7a1b2`; верное — **`cc11330ea72ee73e259946a778bc526474d53aacc475585760a6cda2adce1599`**
  (в `inputs.files["reference.sha256"]`, MD, ТЗ и `sources.sha256` — верное).
- **Фактический `reference.sha256`:** размер 104 Б, SHA-256
  `cc11330e…1599`, содержимое
  `d26f2038f016013b0e5ad130e75a414d813b750869ee834334151399933b9cee  xgw-0.2.0-linux-x86_64-zapret2.tar.gz`;
  архив R4 — 2 232 428 Б, SHA-256 `d26f2038…` — совпал.
- **`sources.sha256`:** SHA-256 `2897a8f0…`, 10 записей; восстановлен по 10 входам
  побайтно и совпал. `count=11` верен: 10 перенесённых файлов + сам `sources.sha256`.
- **`SHA256SUMS` пары:** `afdbc715f77f7a19ea6a626ad56fa16233e75a9e7d84e893178c9d9e51f3f597`,
  7 записей + манифест, проверен `sha256sum -c` — OK.
- **Причина:** опечатка при ручном вводе производного поля в JSON прежнего отчёта; ни один
  исходный файл значения `…d7a1b2` не имел. Прежний отчёт не редактировался; в новой
  проверке и отчёте используется подтверждённое `cc11330e…1599`.

## CONTRACTS 586/586 и WINDOW 10/10

| Группа | Случаев |
| --- | --- |
| `test_release_health_watch` | 214 |
| `test_release_stable_health` | 102 |
| `test_release_measured_health` | 38 |
| `test_release_systemd_recheck` | 18 |
| `test_release_archive_window_readiness` | 53 |
| `test_rotation_journal` | 43 |
| `test_release_window_archives` | 75 |
| `test_release_backup_window` | 18 |
| `test_rotation` | 21 |
| `test_daemon` | 4 |
| **Всего** | **586** |

- **TARGET 586/586** (58,37 с), `CONTRACTS RC=0`; `CLI_REGRESSION=PASS`; 18 R4 и 24 R5
  сценария, 21 мобильный; **PRIOR_XML=PASS 576/576** — прежний XML `02cd085e…` (576, все
  passed), ключи равны новому набору без 10 window-случаев.
- **10 новых сценариев окна** (3 участника, 58 запасных; время последнего чтения и причина):

| Сценарий | Блокировка/итог | Последнее чтение, с | Причина |
| --- | --- | --- | --- |
| `healthy` | `CHECKS_PASSED` | 300 | CHECKS_PASSED; 3 members + 58 spares; stable window 300 s |
| `checking` | `CHECKS_PASSED` | 310 | CHECKS_PASSED; checkpoint at 300 s, completion at 310 s |
| `new_member` | `XGW_MEMBERS_CHANGED` | 150 | BLOCKED; third member fingerprint replaced at 150 s |
| `unavailable` | `XGW_MEMBERS_UNAVAILABLE` | 40 | BLOCKED; third member not alive at 40 s |
| `unmeasured` | `CHECKS_PASSED` | 460 | CHECKS_PASSED; measurement reset at 150 s (alive None), completion at 460 s |
| `assembly` | `CHECKS_PASSED` | 460 | CHECKS_PASSED; idle reset at 150 s (assembly building), completion at 460 s |
| `daemon` | `SYSTEMD_DAEMON_CHANGED_DURING_READ` | 300 | BLOCKED; daemon identity changed during read |
| `mixed_files` | `SUBSCRIPTION_PICKER_BASELINE_MISMATCH` | 300 | BLOCKED; mixed install 635 baseline / 630 candidate |
| `missing_unit` | `MOBILE_REGISTERED_UNITS_MISMATCH` | 300 | BLOCKED; 9 of 10 units, xgw.service missing |
| `bundle` | `MOBILE_RELEASE_BUNDLE_NOT_MATCHED` | 300 | BLOCKED; release bundle absent |

- 4 успешных: `healthy` (300 с), `checking` (снимок 300 с, завершение 310 с), `unmeasured`
  (сброс на 150 с из-за отсутствия измерения, завершение 460 с), `assembly` (сброс на 150 с
  из-за сборки, завершение 460 с); у всех `health_window.stable=true`, `observed_s>=300`,
  `measurement_span_s>=300`, 3 участника и 58 запасных.
- 6 блокировок: `new_member` (150 с, `XGW_MEMBERS_CHANGED`), `unavailable` (40 с,
  `XGW_MEMBERS_UNAVAILABLE`), `daemon` (300 с, `SYSTEMD_DAEMON_CHANGED_DURING_READ`),
  `mixed_files` (300 с, `SUBSCRIPTION_PICKER_BASELINE_MISMATCH`), `missing_unit` (300 с,
  `MOBILE_REGISTERED_UNITS_MISMATCH`), `bundle` (300 с, `MOBILE_RELEASE_BUNDLE_NOT_MATCHED`);
  в каждом `window_check.state=BLOCKED`, причина в `blocked_by`.
- **Локальная поправка:** карточка C не создаёт `environment.txt`, хотя D его копирует;
  локально добавлен сбор `noble_qt_environment.sh` с проверкой пина
  `cac36309…` до D. Тесты, пины и архивы не менялись. Первый локальный запуск также
  содержал лишнюю строку-разделитель из разметки (не дефект карточки); после устранения —
  два чистых прогона, финальный PASS.

## DELTA, PAIR_LAYOUT и STAGED_LAYOUT

- **DELTA_R2=PASS:** `MEMBERS=766 CHANGED=7`; **DELTA_R4=PASS:** `MEMBERS=766 CHANGED=1`.
- **PAIR_LAYOUT=PASS:** `FILES=636 UNCHANGED=629 CHANGED=7 R4_TO_R5=1`; **R4_AS_R5=REJECTED**
  (`unexpected subscription sidebar`).
- **STAGED_LAYOUT=PASS:** временная копия R2 — 636 файлов (`BASELINE`, matched
  baseline 636, candidate 629, changed 7); замена одного `sidebar.py` на R5 — `MIXED`
  (matched baseline 635, candidate 630, changed 7); возврат R2-sidebar — снова 636 и
  `BASELINE`. `BASELINE=636 MIXED=635 RESTORED=636`.

## SHUTDOWN и границы

- **SHUTDOWN=PASS:** `QEMU_RC=0` (`ELAPSED_S=240`), `guest_power_down=true`,
  `image_check_exit=0`, `disk_io_errors_before/after=0`, `reasons=[]`; `R5WIN_INNER_RC=0`,
  `R5WIN_END_UTC=23:18:27Z`; `qemu-img check` без ошибок; образ-основа `56c6af44…` не
  изменён.
- **Границы:** только офлайн-VM; `-nic none`, без `sudo`, без запуска служб, nspawn,
  установки или отката на рабочем шлюзе. Рабочий шлюз остаётся на R2:
  `DIRECTORY=NOT_RECHECKED`, `prior_directory=TWO_CONFIGURED`, `HOST_READY=BLOCKED`,
  `OBSERVATION=NOT_RUN`, `READINESS=NOT_RUN`, `APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`,
  `update_started=false`, `install_possible=false`, `LIVE_RUSTDESK=NOT_RUN`,
  `LIVE_YOUTUBE=NOT_RUN`, `DAY_SELECTIVE=NOT_RUN`. Приватные XML, журналы и пути не
  публикуются.

## Вывод

`PIN=PASS`, `TARGET_HEADS=MATCH`, `INPUTS=PASS`, `SIDECAR_REVIEW=PASS` (опечатка только в
одном поле JSON прежнего отчёта; исправлена здесь), `ENVIRONMENT=PASS`, `CONTRACTS=PASS`
586/586, `WINDOW=PASS` 10/10, `PRIOR_XML=PASS` 576/576, `DELTA_R2=PASS` (766/7),
`DELTA_R4=PASS` (766/1), `PAIR_LAYOUT=PASS` (636/629/7/1), `R4_AS_R5=REJECTED`,
`STAGED_LAYOUT=PASS` (636/635/636), `SHUTDOWN=PASS`, **`OVERALL=PASS`**. Условия допуска R5
при трёх участниках и 58 запасных подтверждены: 300-секундное непрерывное окно, сбросы при
неизмеренном состоянии и сборке, шесть блокировок; временная копия R2 выдерживает подмену
одного sidebar и возврат. Установка R5 на рабочий шлюз по-прежнему требует отдельного
решения владельца.

## Входы (полные SHA-256)

| Файл | SHA-256 |
| --- | --- |
| `baseline.tar.gz` | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` |
| `candidate.sha256` | `6cb70bbff9daa46a763a11548ed414e07c51eba958f75d65abb9af3049847581` |
| `candidate.tar` | `56d249e01911a450be72710894e760b2d9d12a2b90d816e1abd94be3600b1f3b` |
| `candidate.tar.gz` | `d2024c2cba445d559cec8de0ea41b9219c2029a20222cd25799ddc9047cbe634` |
| `delta` | `eee1e64b0a66b9f890be758733098be34c54e572f70ef3b185a836c4d4001a5b` |
| `delta4` | `a7019aef716d3af8be26a34ff9c671d68388a45e186b7ad216484aab18429ab1` |
| `names` | `5c363e686a7728550452ef65460cf8b110dd4953c39baa820ab39e345a853301` |
| `prior.xml` | `02cd085e07fa7bfdaa874045749adc925d8577ff152a2b85153e925e2d3b8852` |
| `reference.sha256` | `cc11330ea72ee73e259946a778bc526474d53aacc475585760a6cda2adce1599` |
| `reference.tar.gz` | `d26f2038f016013b0e5ad130e75a414d813b750869ee834334151399933b9cee` |

## Выходы VM (полные SHA-256)

| Файл | SHA-256 |
| --- | --- |
| `DELTA-R2-R5.log` | `c596dc4f95710a34741890f009c4d1800c18bd9aaffab7331678536176076c9d` |
| `DELTA-R4-R5.log` | `848dd8d55a2f3e19cc8cb4f2a3364659a5a4b968214c823102119c3693c70c19` |
| `SHA256SUMS` | `750723962293fc850029bb76a25770fb8e8012e5ce8f18ceb790b22e5d106352` |
| `contract-check.log` | `edcea0a2b794ba3357c0499c6a4f6b5d839851afedcc30c371c0fe083f5c12c3` |
| `contracts.log` | `c4fb0d373fee3e7a2de8cf8776836e275d1a6fe44c4afb36d515b3fd270477ac` |
| `contracts.xml` | `d8e3528dc30fda0edb27bd05875918521ad6307690cf4923f2c44b7c81a57b08` |
| `environment.txt` | `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` |
| `pair.log` | `2a1d4b1160a5dbc1ba3a6a1d7a8469171760835c85a9e3bec9df8302ebc364e7` |

## Прочие свидетельства (полные SHA-256)

| Свидетельство | SHA-256 |
| --- | --- |
| `sources.sha256` / `prior.xml` | `13df0a592b5533262408a4e30ef8a27008fff04ce74f401a16c2be885be283e3` / `02cd085e07fa7bfdaa874045749adc925d8577ff152a2b85153e925e2d3b8852` |
| `A.log` / `B.log` / `vm-serial.log` | `8f8282b3bd56469c073a3c76da85b99fe5e98941ecc28b075d25043d488c74ff` / `b6c1e5eb1862d1d1ca481f9b4be61de910ddffb84beb84143795660fc973b155` / `40c58c05b2cca19ec3a0e1a906f36b3a5051e35553f7a6dd45e2718299f92f02` |
| `IMAGE-CHECK.log` / `SHUTDOWN.json` | `be8370d2bdcdee79128d3d8e12f396745a0f79acd97b63a5be27eb490cc0245e` / `b766c513806e94a79166ff09fd5bb16eddfc043523c8cfabaeea5578ae61b305` |
| `reference.sha256` / R4 архив | `cc11330ea72ee73e259946a778bc526474d53aacc475585760a6cda2adce1599` / `d26f2038f016013b0e5ad130e75a414d813b750869ee834334151399933b9cee` |
| R2 / R5 архивы | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` / `d2024c2cba445d559cec8de0ea41b9219c2029a20222cd25799ddc9047cbe634` |
| R5 sidecar / `test_release_stable_health.py` | `6cb70bbff9daa46a763a11548ed414e07c51eba958f75d65abb9af3049847581` / `e1d82b965792e114ca9e25ea829a108d33911e3f3b363c5172f6b84fe85ee6ce` |
| `release_archive_window_readiness.py` / `test_release_window_archives.py` | `7353560ae3aaad8beae2b14306110a53a7b44ff0574c341569ece737208bfc6a` / `396ca08077524e9fdbac2fdb46f6449fa1c3572db02b98dceb2f926019bc53e6` |
| Прежний pair `SHA256SUMS` / `sources.sha256` (восстановлен) | `afdbc715f77f7a19ea6a626ad56fa16233e75a9e7d84e893178c9d9e51f3f597` / `2897a8f050575f440c44550af8f3c3738fb0170944c523f72e826a239fa39629` |
| Прежний pair MD / JSON | `06234464ff3b36141d50419947d01dd27659204f5d8c3c2f48bfbb1204698893` / `3f9856287c801f7ce2b0f2c29c699adcf181fc0c2ee188066fda81d01a2bc785` |
