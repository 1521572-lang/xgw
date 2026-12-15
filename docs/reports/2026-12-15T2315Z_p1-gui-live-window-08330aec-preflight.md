# ThinkCentre · P1 · Подготовка рабочего окна GUI 08330aec

Проверка готовности к рабочему окну для архива `08330aec` (сопоставление участников Xray по стране
тега): допуск архива и три отказа до распаковки в одноразовой Ubuntu 24.04 VM, условия обновления из
принятого помощника, затем на ThinkCentre — установленный префикс, снимок готовности и копия для
отката. Итог — **`PASS` по выполненным чтениям**: `WINDOW_CONTRACTS` 60/60, `SNAPSHOT` 44/44, четыре
сценария архива пройдены, манифест — `BASELINE` и 631 файл, юнит и каталоги отката совпадают,
приватная копия побайтно совпадает с диском, `quick_check` БД — `ok`, прямой и проксированный HTTPS
отвечают 200; гость завершён штатно (`SHUTDOWN=PASS`). Снимок свежий, но не готов: `ready=false`,
`XGW_GATEWAY_NOT_HEALTHY`, `state=DEGRADED`, отвечают 2 из 5. На этом проходе **`APPLY=SKIPPED`** при
любом состоянии шлюза.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-live-window-08330aec-preflight-2026-12-16-03b911fa` |
| SHA ТЗ (коммит публикации карточки) | `6cd6296d2e95f3d078698e378f01c5c9143e79b7` |
| Последний отчёт очереди | `199b4dab2ce3110b5d5aba87abbda65dc4be4159` — предок ТЗ |
| Исходник Linux-архива | `08330aecd80fcb8dd329af51f1bc7eceef9adcd3`; SHA-256 `25ae1350b9b46410f2b74f5c8be45b072a54cbc64d5d39295fec9f24850d17c2` — сверен на хосте и в госте |
| Помощник и исходник window.tar | `03b911faf8109edda46a93c9f8dab4adf8cece4c`; SHA-256 window.tar `5a6f936aec262566e5b1d0cbc36d667d73c01d01fcd95bb10fe3d865ea3ac9e1` — сверен на хосте и в госте |
| Родитель и предок бандла | `42f48310d58de8393ff6bfba7343f675ae3da7cc` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/gui-live-window-08330aec-20261216` — `list-heads` = помощник |
| SHA-256 бандла | `acc1cb1267e22f9fefccdc7a335442ff77df4245a1a51cffc49eff3caa6328b8` — `sha256sum --strict -c` OK, `bundle verify` OK |
| Рабочая базовая ревизия | `1914cda32d140b71616a1557dafd83abffc46d3e`; SHA-256 исторического внешнего юнита `bdf5700038f6d1445008f7850ca744bb0a882a4a2fa4ae8ffea6294e7a8d7719` — совпал |
| Принятый помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` — `noble_vm_shutdown.py` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после выключения |
| Версии | хост: Python 3.12.3, pytest 7.4.4; гость: Ubuntu 24.04.5, ядро `6.8.0-155-generic`, Python 3.12.3, pytest 8.4.2, PyQt6 6.6.1, Qt 6.4.2; QEMU 8.2.2, `qemu-img` 2.12.0; `boot_id` `2bb200b5-3d06-445f-b916-dce97bf97d0c` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = помощник, `candidate^` = родитель; изменены ровно `docs/helpers/proton_code_live.py`, `tests/test_proton_code_live.py`; `window.tar` (`5a6f936a…`) и Linux-архив (`25ae1350…`) сверены; `sources.sha256` сошёлся в госте |
| `IMAGE` | **PASS** | хеш принятого qcow2 совпал до создания копии и после выключения VM |
| `PACKAGES` | **PASS** | `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS python=3.12.3 sqlite=3.45.1` |
| `WINDOW_CONTRACTS` | **PASS** | 60 passed, 0 failed, 0 errors, 0 skipped за 9,37 с; включая `test_xray_member_match_candidate_pins_the_accepted_archive`, закрепление архива `08330aec`, общую проверку готовности и переход в `DEGRADED` до/после HTTPS, прежние сценарии обновления, отката, захвата копии и ручного запуска; `IMPORTS=INSTALLED_PREFIX` |
| `ARCHIVE` | **PASS** | принятый кандидат — `PAYLOAD=MATCH FILES=635`; родительский помощник отклоняет SHA нового кандидата; новый помощник отклоняет байты архива при выборе `fdc9174d`; повреждённая копия отклонена до извлечения |
| `SNAPSHOT` | **PASS** | 44 passed, 0 failed, 0 errors, 0 skipped за 3,00 с (`tests/test_install_code_runtime.py`) |
| `HOST` | **PASS (чтения выполнены; готовность не подтверждена)** | манифест, юнит, файловые системы, приватная копия, БД, службы и HTTPS — см. ниже; снимок свежий, но `ready=false` |
| `APPLY` | **SKIPPED** | по условиям карточки; снимок не готов (`XGW_GATEWAY_NOT_HEALTHY`, `DEGRADED`); явного согласования владельцем на окно нет |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff`; QEMU код 0; `qemu-img check` код 0 (ошибок нет); помощник: `state=PASS`, `reasons=[]`, ошибок до/после 0/0, маркер выключения есть; от запроса до `reboot: Power down` ~9,0 с |

## Архив: допуск и отказы

| Сценарий | Результат |
| --- | --- |
| Принятый кандидат `08330aec` | `ARCHIVE=PASS PAYLOAD=MATCH FILES=635` — 635 файлов совпадают с исходником пакета |
| Родительский помощник + новый кандидат | `parent-refusal=PASS BEFORE_EXTRACTION` — «release candidate has no accepted archive» |
| Новый помощник + байты архива при выборе `fdc9174d` | `wrong-revision=PASS BEFORE_EXTRACTION` — «release archive SHA-256 mismatch» |
| Повреждённая копия | `tampered=PASS BEFORE_EXTRACTION` — отказ до извлечения, каталог `xgw` не создан |

Условия обновления из принятого помощника (`proton_code_live`) подтверждены в `WINDOW_CONTRACTS` 60/60:
закреплён принятый архив `08330aec`; `healthy_status` использует общую проверку готовности (свежесть
от `not_before`, `HEALTHY`, Xray, включённый и подключённый перехват, явное булево состояние
перезапуска); переход `HEALTHY → DEGRADED` во время контрольной HTTPS-пробы отклоняется до установки
или приводит к точному откату после старта.

## Готовность ThinkCentre (только чтение)

| Чтение | Значение |
| --- | --- |
| Рабочий манифест | `state=BASELINE`, `expected=631`, `matched_baseline=631`, `matched_candidate=576`, `changed=59`, `drift=0`, `extra=0`, `missing=0` |
| Снимок (`rotation-snapshot`, код 1) | `ready=false`, причина `XGW_GATEWAY_NOT_HEALTHY`, `state=DEGRADED`, `snapshot_time_state=fresh`, `snapshot_age_s=20,8`; для будущего окна требуется `ready=true`, `state=HEALTHY` |
| Участники / запасные | `alive=2`, `dead=3`, `unmeasured=0`; запасные `last_scan_ok_or_slow=39` из `74` |
| Ротация в снимке | `decision=null` (ожидаемо для установленной `1914cda3`), `assembly_state=idle`, `assembly_outcome=null`, `last_rotation_age_s=null`, `dead_member_ages_known=3`, `oldest_dead_s=392 424,4`, `newest_dead_s=392 424,4` (≈4 сут 13 ч), `eligible_paths=28`, `other_eligible_paths=28`, `eligible_spares=37`, `watchdog_phase=complete`, `replacement_unavailable_reported=false` |
| Внешний юнит | SHA-256 совпал с закреплённым `bdf57000…` |
| Каталоги отката | все четыре на одном устройстве (`st_dev=2050`) |
| Приватная копия | SHA-256 совпал с независимой записью; `tar --compare --numeric-owner --directory=/` — код 0 (диск идентичен архиву) |
| БД состояния (SQLite, только чтение) | `PRAGMA quick_check` → `ok` |
| Службы и трафик | службы `active`, перезапусков нет; `daemon=true`, `state=DEGRADED`, `pending_restart=false`, `xray.ok=true`, `capture.mode=on`, `capture.lifecycle=connected`; DHCP-аренды читаются (7 строк) |
| HTTPS напрямую / через Xray | `200`/577 байт и `200`/577 байт |

Снимок свежий, но не готов: `ready=false`, единственная причина — `XGW_GATEWAY_NOT_HEALTHY` при
`state=DEGRADED` (`alive=2`, `dead=3`); `rotation.decision=null` для действующей ревизии `1914cda3`
ожидаемо. Приватные файлы, их пути, параметры шлюза и запись согласования в отчёт не передавались и
остаются локально. Готовность к установке фиксируется отдельно от результатов чтений: для окна нужны
свежий `ready=true`/`HEALTHY`, явное согласование владельцем и повторная сверка непосредственно перед
ним.

## Завершение гостя

Гость запущен без сетевого адаптера (единственный интерфейс — `lo`) с отдельным логом последовательной
консоли с начала загрузки; QEMU ожидался тем же Bash, который его запустил. После проверок в гостевой
консоли отправлен один `sudo -n systemctl poweroff` (код 0, без второго запроса): `POWEROFF_REQUEST` в
23:13:32 UTC, `reboot: Power down` примерно через 9,0 с (метки ядра 88,48 → 97,52 с), QEMU
завершился с кодом 0, `qemu-img check` — без ошибок, помощник — `state=PASS`, `guest_power_down=true`,
ошибок диска до и после маркера — 0; ошибок ввода-вывода в журнале нет. Ограничение 120 с не
сработало, общий сторож 1200 с не сработал.

## Изоляция и отсутствие изменений

Гость работал без сетевого адаптера; архивы передавались локальным диском. Все команды на ThinkCentre —
только чтение; установка, остановка демона и перезапуск Xray не выполнялись. Шлюз не менялся:
контрольные суммы его конфигурационных файлов те же, что до проверки; службы `xgw`, `xgw-xray`,
`xgw-singbox` остались `active`, перезапусков нет. Одноразовые диски, `seed.iso` и временные каталоги
удалены; логи и JUnit сохранены локально.

## Вывод

Архив `08330aec` допускается как принятый и побайтно совпадает с исходником; родительский и новый
помощники корректно отклоняют чужие и повреждённые байты до извлечения; условия обновления из
принятого помощника (включая закрепление архива и общую проверку готовности до/после HTTPS)
подтверждены 60/60. Рабочая база остаётся `BASELINE` на 631 файле, юнит и каталоги отката совпадают,
приватная копия идентична диску, БД проходит `quick_check`, прямой и проксированный HTTPS отвечают;
гость завершён штатно и чисто (`SHUTDOWN=PASS`). Готовность к установке не подтверждена: снимок
свежий, но `ready=false` из-за `XGW_GATEWAY_NOT_HEALTHY` (`DEGRADED`, 2 из 5); поэтому
`APPLY=SKIPPED` — для окна требуются свежий `ready=true`/`HEALTHY`, явное согласование владельцем и
повторная сверка непосредственно перед ним.
