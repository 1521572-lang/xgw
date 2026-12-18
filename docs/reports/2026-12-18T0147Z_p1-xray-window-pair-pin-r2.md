# ThinkCentre · P1 · Повтор проверки конфигураций Xray (R2)

Кандидат `46ef3bb6` исправляет тестовую обёртку `change_config` в
`tests/test_xray_restart_sections.py`: она принимает `manifest_sha256` и передаёт его в
настоящее чтение пары, сохраняя проверку `INPUTS_CHANGED`. В одноразовой Noble VM без
сети воспроизведён прежний отказ и подтверждено исправление: **`BASELINE`** — 1 failed
(TypeError `unexpected keyword argument 'manifest_sha256'`, `BASELINE_EXPECTED_FAILURE=PASS`),
**`FIXED`** — 1 passed (3,07 с, RC=0), **`TARGET`** — 7/7 (6,87 с),
**`PROJECTION`** — **78/78** (5,18 с, 1 deselected; прежний отказ 77/78 устранён).
`RUNTIME` 6/6 и `HOST_VERIFY` (свежесть пары от 00:57 UTC) относятся к отчёту 01:20 UTC и
не перезапускались (`RUNTIME=REUSED`, `HOST_VERIFY=REUSED`): PIN подтверждает, что
относительно базового кандидата `89cece96` изменён только файл теста, помощник и
нативный сценарий не менялись; свежесть пары относится ко времени предыдущего чтения.
`PIN`, `IMAGE`, `BASELINE`, `FIXED`, `TARGET`, `PROJECTION`, `RUNTIME`, `HOST_VERIFY`,
`SHUTDOWN` — **PASS**; на шлюзе только чтения — **`APPLY=SKIPPED`**. Итог — **`PASS`**.
Рабочее окно Xray требует отдельного согласования владельцем.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-xray-window-pair-pin-r2-2026-12-18-46ef3bb6` |
| SHA ТЗ (коммит публикации карточки) | `d4feed2b5a4567365ee91632ebeecffc7893ed9e` |
| Первый отчёт очереди (01:20 UTC) | `a37009edb8fe1feb744e9b9c7b25f11cfae0035f` — `2026-12-18T0120Z_p1-xray-window-pair-pin.md` |
| Кандидат | `46ef3bb6042e377847852da49a43e7cd11915f88` |
| Родитель и предок бандла | `9df416704523d87a98b94a64b067d07cadc9b718` — совпал (`candidate^`) |
| Первый кандидат для воспроизведения (baseline) | `89cece96765b7b4f792133a36b4c420b18cfb932` — предок родителя (`merge-base --is-ancestor` OK) |
| Ветка бандла | `refs/heads/codex/xray-window-pair-pin-r2-20261218` — `list-heads` = кандидат |
| SHA-256 бандла | `26a3f008be0fba672603f3851c693c5749ef9eece27d16ebeb7841c27bdbd7fc` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 candidate.tar | `a301919719883d911effecc82b4a988721d2b0772976931d9e8d65dd6d71f61a` — сверен на хосте и в гостях до и после |
| SHA-256 baseline.tar | `f79e8a5c8610f797d6d888f367e0d40b5ca8b604c43f955b380c318fe3537db0` — сверен |
| SHA-256 списка изменённых путей | `de29d4b8c433009602335cd4d9bfb4111357772d8f94167f2f065c9e5ae01737` — ровно 1 файл: `tests/test_xray_restart_sections.py`; относительно baseline `89cece96` (без служебных `docs/handoff/NEXT_STEP.md`, `docs/plans/ROADMAP.md`, `docs/plans/STATUS-INDEX.md`) также изменён только этот файл |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до создания оверлея и после выключения |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-44-generic`, QEMU 8.2.2, Python 3.12.3, systemd 255; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, x86_64, Python 3.12.3, pytest 8.4.2, systemd `255.4-1ubuntu8.19`; `boot_id` гостя `348520af-1c05-4bf1-9f3e-04f6809f2c52` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл закреплены в коммите ТЗ; `parent^{commit}` существует, первый отчёт — предок ТЗ, `baseline` — предок родителя; SHA-256 бандла, `bundle verify`, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, `candidate^` = родитель; SHA-256 списка изменённых путей — ровно 1 файл `tests/test_xray_restart_sections.py`; относительно `baseline` `89cece96` также изменён только этот файл (помощник, API-тест и нативный сценарий не тронуты); SHA-256 `baseline.tar`, `candidate.tar` и `archives.sha256` сверены на хосте и в гостях дважды |
| `IMAGE` | **PASS** | `qemu-img check` оверлея — 0 ошибок (0,69 % allocated); гость без сети (`-nic none`, только `lo`), диск исходников с `readonly=on` и смонтирован `ro` (`INPUTS_OPTIONS=ro,relatime`); SHA-256 принятого qcow2 совпал до и после |
| `BASELINE` | **PASS (ожидаемый отказ воспроизведён)** | исходный кандидат `89cece96` на `test_verify_window_result_detects_config_replaced_during_read`: **1 failed** (7,85 с), `TypeError: ... change_config() got an unexpected keyword argument 'manifest_sha256'`, RC=1; `BASELINE_EXPECTED_FAILURE=PASS` |
| `FIXED` | **PASS** | кандидат `46ef3bb6` на том же тесте: **1 passed in 3.07s**, RC=0; обёртка `change_config(pair, *, manifest_sha256=None)` передаёт аргумент в настоящее чтение пары и по-прежнему проверяет отказ `INPUTS_CHANGED` при замене рабочей копии во время чтения |
| `TARGET` | **PASS** | **7 passed, 72 deselected in 6.87s**, RC=0 (`tests/test_xray_restart_sections.py -k 'validate_rehearsal or window_verification_binds_to_pair'`) |
| `PROJECTION` | **PASS** | **78 passed, 1 deselected in 5.18s**, RC=0 (`tests/test_xray_restart_sections.py -k 'not test_xray_check_accepts'`); прежний отказ 77/78 устранён, ожидаемые 78/78 достигнуты |
| `RUNTIME` | **PASS (REUSED)** | результат отчёта 01:20 UTC (`a37009ed…`): **6 passed in 30.29s**, RC=0, 6 сценариев (`success`, `input_changed`, `pair_changed`, `rollback_lost`, `baseline_lost`, `candidate_lost`); `pair_changed` отклонён `PAIR_MANIFEST_PIN_MISMATCH` до записи рабочих файлов, исходный процесс и конфиг сохранены, метрики остались на TCP; штатный сценарий — метрики TCP → Unix → TCP, конфиг восстановлен, `candidate`/`baseline` подтверждены. Повторно не запускался; PIN подтверждает неизменность кода помощника и API-теста относительно baseline |
| `HOST_VERIFY` | **PASS (REUSED)** | результат отчёта 01:20 UTC: `HOST_VERIFY RC=0`, `state=verified`, `reconcile.state=staged`, пара от 00:57 UTC была свежа на момент того чтения (`BASELINE_CHANGED`/`CANDIDATE_CHANGED`/`INPUTS_CHANGED` отсутствовали). Повторно не выполнялся; свежесть пары относится ко времени предыдущего чтения |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff` (код 0); QEMU RC=0; `qemu-img check` — 0 ошибок; помощник: `state=PASS`, `reasons=[]`, `guest_power_down=true`, ошибок диска до/после 0/0; от запуска QEMU до выхода ~1 мин 52 с, от `POWEROFF_REQUEST` до `reboot: Power down` ~10,1 с |
| `APPLY` | **`SKIPPED`** | на рабочем шлюзе только чтения и приватные временные каталоги; установка, перезапуск, правки рабочих конфигураций/юнитов не выполнялись; рабочее окно Xray требует отдельного согласования владельцем |

Незавершённых фаз нет. Первая причина отказа в этом прогоне отсутствует: прежний
`PROJECTION`-блокер (`TypeError` в тестовой обёртке) воспроизведён на baseline и устранён
в кандидате; `RUNTIME` и `HOST_VERIFY` переиспользованы из отчёта 01:20 UTC, поскольку
код помощника и нативного сценария не менялся (изменён только файл теста).

## Что изменено и что подтверждено

- **Исправление теста:** `change_config(pair, *, manifest_sha256=None)` вызывает
  `read_pair(pair, manifest_sha256=manifest_sha256)` и по-прежнему подменяет рабочую
  копию Xray-конфига на `candidate.json` в середине чтения; ожидается
  `ProjectionError("INPUTS_CHANGED")`. На baseline тест падает с `TypeError` из-за
  отсутствия параметра; на кандидате — проходит (`1 passed in 3.07s`).
- **Контракты и проекция:** `TARGET` 7/7 (привязка `--pair-sha256` в
  `verify_rehearsal`/`verify_window_result` и прежние проверки `validate_rehearsal`) и
  `PROJECTION` 78/78 (1 deselected) пройдены; суммы `baseline.tar`, `candidate.tar` и
  `archives.sha256` сверены до и после тестов (`FINAL_ARCHIVES_SHA_RC=0`).
- **Переиспользованные результаты:** `RUNTIME` 6/6 и `HOST_VERIFY` (свежесть сохранённой
  пары от 00:57 UTC) взяты из отчёта 01:20 UTC; их код и данные не пересматривались, так
  как кандидат меняет только тест. Рабочее окно Xray не открывалось и не применялось.
- **Сохранность:** на рабочем шлюзе только чтения; контрольные суммы конфигурационных
  файлов и состояние служб `xgw`, `xgw-xray`, `xgw-singbox` (`active`, прежние
  `MainPID`, `NRestarts=0`) совпали до и после. Временные каталоги, pin-каталог,
  распакованные исходники, диски, seed и оверлей удалены; приватная пара и её сумма не
  публикуются. Для рабочего шлюза — **`APPLY=SKIPPED`**.

## Вывод

Кандидат `46ef3bb6` исправляет только тестовую обёртку `change_config`, не меняя
помощник и нативный сценарий: на baseline воспроизведён ожидаемый `TypeError`
(`BASELINE_EXPECTED_FAILURE=PASS`), исправленный тест проходит (`FIXED` 1 passed),
`TARGET` 7/7 и `PROJECTION` **78/78** (1 deselected) достигнуты; прежний блокер 77/78
устранён. `RUNTIME` 6/6 и `HOST_VERIFY` переиспользованы из отчёта 01:20 UTC, поскольку
их код не менялся. Гость выключен штатно, принятый образ не изменился, рабочий шлюз не
затронут — **`APPLY=SKIPPED`**. Итог — **`PASS`**; рабочее окно Xray требует отдельного
согласования владельцем.
