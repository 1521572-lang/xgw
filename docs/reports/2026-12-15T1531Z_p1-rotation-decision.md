# ThinkCentre · P1 · Решение планировщика ротации в снимке

Проверка публикации решения ротации в `selection.rotation_decision` и его вывода в
`rotation-snapshot`: новые коды решения, поведение при ожидании восстановления адреса проб, повторном
скане и передаче запроса сборки, а также старый/промежуточный/несвежий снимок. Прогон в одноразовой
Ubuntu 24.04 VM. Итог — **`PASS`**: `TARGET` 3/3, `DAEMON` 233/233, `ROTATION` 13/13, `JOURNAL` 10/10,
`RUNTIME` 30/30; гость завершён штатно (`SHUTDOWN=PASS`).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-rotation-decision-2026-12-15-a0706645` |
| SHA ТЗ (коммит публикации карточки) | `72825a2f2df59769e87566a22632813b89cc31b9` |
| Последний отчёт очереди | `081f6705c09c34d2035550eccd8179459ed5966d` — предок ТЗ |
| Кандидат диагностики | `a0706645c0f29e7c0f17f08bc9cc94b158a23d6f` |
| Родитель и предок бандла | `d2196c0c75d160aed3022385f84b9c5cf827b928` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/test/p1-rotation-decision-20261215` — `list-heads` = кандидат |
| SHA-256 бандла | `941658994d31bd65937097ecb298cfb9310ded3a6874619dbd0215e1659c9bf7` — `sha256sum --strict -c` OK, `bundle verify` OK |
| Принятый помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` — `noble_vm_shutdown.py` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после выключения |
| Версии | хост: Python 3.12.3, pytest 7.4.4; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, Python 3.12.3, pytest 8.4.2, PyQt6 6.6.1, Qt 6.4.2; QEMU 8.2.2, `qemu-img` 2.12.0; `boot_id` `4f9772ce-c4e8-4023-a7d6-1074735b9334` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = кандидат, `candidate^` = родитель; изменены ровно `docs/helpers/install_code_runtime.py`, `src/xgw/apply/rotation.py`, `src/xgw/daemon.py`, `tests/test_daemon.py`, `tests/test_install_code_runtime.py`; `candidate.tar.sha256` сошёлся в госте |
| `IMAGE` | **PASS** | хеш принятого qcow2 совпал до создания копии и после выключения VM |
| `PACKAGES` | **PASS** | `KERNEL_USN=MEETS`, `SQLITE=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `RUNTIME=PASS python=3.12.3 sqlite=3.45.1` |
| `TARGET` | **PASS** | 3 passed, 0 failed, 0 errors, 0 skipped за 21,76 с — ожидание восстановления адреса проб, повторный скан, пауза подготовки и срочная заявка |
| `DAEMON` | **PASS** | 233 passed, 0 failed, 0 errors, 0 skipped за 588,70 с (9:48); `tests/test_daemon.py` |
| `ROTATION` | **PASS** | 13 passed, 0 failed, 0 errors, 0 skipped за 1,58 с; `tests/test_rotation.py` |
| `JOURNAL` | **PASS** | 10 passed, 0 failed, 0 errors, 0 skipped за 1,58 с; `tests/test_rotation_journal.py` |
| `RUNTIME` | **PASS** | 30 passed, 0 failed, 0 errors, 0 skipped за 1,69 с; `tests/test_install_code_runtime.py` |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff`; QEMU код 0; `qemu-img check` код 0 (ошибок нет); помощник: `state=PASS`, `reasons=[]`, ошибок до/после 0/0, маркер выключения есть; от запроса до `reboot: Power down` ~3,8 с |

Пропусков и падений ни в одной группе нет; все перечисленные проверки выполнены полностью.

## Опубликованные коды решения

`RotationDecision` содержит 15 значений, публикуемых в `selection.rotation_decision`:
`not_evaluated`, `changed_config`, `probe_target_unavailable`, `probe_diagnostics_pending`,
`xray_unavailable`, `provider_unavailable`, `state_not_eligible`, `prepare_retry_wait`,
`inventory_missing`, `no_targets`, `members_unmapped`, `reserve_grace`, `no_plan`,
`rescan_requested`, `request_submitted`.

В `rotation-snapshot` поле `rotation.decision` выводится только для свежего снимка с завершённым шагом
watchdog (`watchdog.phase=complete`) и только если значение входит в этот перечень; иначе публикуется
`null` (при этом остальные поля `rotation` остаются). Без `--include-rotation` прежний
`gui-snapshot` поля `rotation` не содержит — прежний формат сохранён.

| Случай снимка | `rotation.decision` |
| --- | --- |
| Свежий, `watchdog.phase=complete`, допустимый код (например `prepare_retry_wait`, `request_submitted`) | код опубликован |
| Старый снимок без нового поля | `null` |
| Промежуточный снимок, `watchdog.phase=checks` | `null` |
| Несвежие данные (`updated=819` при времени чтения 1000) | `null` |
| Произвольная строка или список вместо кода | `null` |

## Ожидание, повторный скан и заявка на сборку

| Ситуация | Наблюдение |
| --- | --- |
| Ожидание восстановления адреса проб | при недоступном пробном адресе ручной скан не теряется: `scan_wait` = «Проверка запасных ждёт восстановления адреса проб.», решение `probe_target_unavailable`; после восстановления адреса скан продолжается |
| Повторный скан | устаревшие плановые сканы приводят к `rescan_requested`; на этом шаге замена не применяется, после повторного скана замена выполняется |
| Пауза после ошибки подготовки | на 59-й секунде в `DEGRADED` решение `prepare_retry_wait`, сборка не заказана; на 60-й секунде `DEGRADED` — `request_submitted` и обычная заявка |
| Срочный путь `ALL_DEAD` | на 59-й секунде при `ALL_DEAD` решение `request_submitted`, заявка на сборку с `urgent=True` сразу; пауза `DEGRADED` срочный путь не блокирует |
| Завершение ротации | проверяется по прежним признакам (применённая замена, `rotation_committed`); в `DAEMON` 233/233 и `ROTATION` 13/13 прежние сценарии сохранены |

## Завершение гостя

Гость запущен без сетевого адаптера (единственный интерфейс — `lo`) с отдельным логом последовательной
консоли с начала загрузки; QEMU ожидался тем же Bash, который его запустил. После проверок в гостевой
консоли отправлен один `sudo -n systemctl poweroff` (код 0, без второго запроса): `POWEROFF_REQUEST` в
15:24:02 UTC, `reboot: Power down` примерно через 3,8 с (метки ядра 703,81 → 707,58 с), QEMU
завершился с кодом 0, `qemu-img check` — без ошибок, помощник — `state=PASS`, `guest_power_down=true`,
ошибок диска до и после маркера — 0; ошибок ввода-вывода в журнале нет. Ограничение 120 с не
сработало, общий сторож 2400 с не сработал.

## Изоляция и отсутствие изменений

Гость работал без сетевого адаптера; кандидат передавался локальным диском. На ThinkCentre
установка, остановка демона и перезапуск Xray не выполнялись. Рабочий шлюз в проверке не участвовал и
не менялся: контрольные суммы его конфигурационных файлов те же, что до проверки, службы `xgw`,
`xgw-xray`, `xgw-singbox` остались `active`, перезапусков нет. Одноразовые диски, `seed.iso` и
временные каталоги удалены; логи и JUnit сохранены локально. Для рабочего окна действует прежняя
карточка допуска.

## Вывод

Кандидат `a0706645` публикует решение ротации в `selection.rotation_decision` и выводит его в
`rotation-snapshot` только для свежего завершённого снимка с допустимым кодом; старый, промежуточный и
несвежий снимки дают `decision=null`. Подтверждены ожидание восстановления адреса проб
(`probe_target_unavailable`), повторный скан (`rescan_requested`), пауза подготовки
(`prepare_retry_wait`) и передача запроса сборки (`request_submitted`, включая срочный `ALL_DEAD`).
Все группы прошли полностью; гость завершён штатно и чисто (`SHUTDOWN=PASS`); кандидат готов к
дальнейшей приёмке.
