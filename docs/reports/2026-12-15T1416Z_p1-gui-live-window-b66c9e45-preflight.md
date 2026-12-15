# ThinkCentre · P1 · Подготовка рабочего окна GUI b66c9e45

Проверка принятого архива `b66c9e45` (клавиатурное копирование показателей) и комплекта рабочего окна:
допуск архива по SHA и штатные отказы в отдельной Ubuntu 24.04 VM, затем только чтениями на
ThinkCentre — установленный префикс, снимок готовности и существующая копия для отката. Итог —
**`PASS` по всем выполненным чтениям**: `WINDOW_CONTRACTS` 44/44, `SNAPSHOT` 19/19, четыре сценария
архива пройдены, манифест — `BASELINE` и 631 файл, юнит совпал, каталоги отката на одном устройстве,
приватная копия побайтно совпадает с диском, `quick_check` БД — `ok`, HTTPS напрямую и через Xray
отвечает 200; гость завершён штатно (`SHUTDOWN=PASS`). Снимок свежий (`snapshot_time_state=fresh`),
но не готов из-за `XGW_GATEWAY_NOT_HEALTHY` (`DEGRADED`, отвечают 2 из 5 участников). На этом проходе
зафиксировано **`APPLY=SKIPPED`** при любом состоянии шлюза.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-live-window-b66c9e45-preflight-2026-12-15-f24b9f19` |
| SHA ТЗ (коммит публикации карточки) | `9c57da6f43b5a454947a9ecf0b485585a976658f` |
| Последний отчёт очереди | `d086f8da9a3fe391a160b5f880b8a7bb29133bb2` — предок ТЗ |
| Исходник Linux-архива | `b66c9e45b91d83d9fef7f67a8f7b3ac91715b1b3`; SHA-256 `a213d861ba410809688aa0c6297c138e10da2cd52482c80a6405bc51b41ff622` — сверен в хосте и госте |
| Помощник и исходник window.tar | `f24b9f194364e4be6b443e5374108be9c459c376`; SHA-256 window.tar `1864b48cef3a54b89d1acbe2503a17492c4921102e501f423f546dfbb20499fe` — сверен на хосте и в госте |
| Родитель и предок бандла | `79a7ae6df3da70501d1af6108247baa4dc2f5913` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/gui-live-window-b66c9e45-20261215` — `list-heads` = помощник |
| SHA-256 бандла | `818040b3c490f7b4b90cfb2ae7dbefe09dac50fd7f65db01b6f65c99bab766e9` — `sha256sum --strict -c` OK, `bundle verify` OK |
| Рабочая базовая ревизия | `1914cda32d140b71616a1557dafd83abffc46d3e`; SHA-256 исторического внешнего юнита `bdf5700038f6d1445008f7850ca744bb0a882a4a2fa4ae8ffea6294e7a8d7719` — совпал |
| Принятый помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` — `noble_vm_shutdown.py` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после выключения |
| Версии | хост: Python 3.12.3, pytest 7.4.4; гость: Ubuntu 24.04.5, ядро `6.8.0-155-generic`, Python 3.12.3, pytest 8.4.2, PyQt6 6.6.1, Qt 6.4.2; QEMU 8.2.2, `qemu-img` 2.12.0; `boot_id` `1d05540d-d627-47f4-8372-2bdd8a51de8b` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = помощник, `candidate^` = родитель; изменены ровно `docs/helpers/proton_code_live.py`, `tests/test_proton_code_live.py`; `window.tar` (`1864b48c…`) и Linux-архив (`a213d861…`) сверены; `sources.sha256` сошёлся в госте |
| `IMAGE` | **PASS** | хеш принятого qcow2 совпал до создания копии и после выключения VM |
| `PACKAGES` | **PASS** | `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS python=3.12.3 sqlite=3.45.1` |
| `WINDOW_CONTRACTS` | **PASS** | 44 passed, 0 failed, 0 errors, 0 skipped за 9,91 с (`tests/test_proton_code_live.py`, `tests/test_proton_code_backup.py`) |
| `SNAPSHOT` | **PASS** | 19 passed, 0 failed, 0 errors, 0 skipped за 2,86 с (`tests/test_install_code_runtime.py`) |
| `ARCHIVE` | **PASS** | принятый кандидат — `PAYLOAD=MATCH FILES=635`; родительский помощник отклоняет SHA нового кандидата; новый помощник отклоняет байты архива при выборе `2e8e7e6e`; повреждённая копия отклонена до извлечения |
| `SNAPSHOT` (хост) | **наблюдение** | код 1; `ready=false`, причина `XGW_GATEWAY_NOT_HEALTHY`, `state=DEGRADED`, `snapshot_time_state=fresh`, `snapshot_age_s=6,0` |
| `HOST` | **PASS (с ограничением готовности)** | манифест, юнит, файловые системы, приватная копия, БД, службы и HTTPS — см. ниже |
| `APPLY` | **SKIPPED** | по условиям карточки; снимок не готов: `XGW_GATEWAY_NOT_HEALTHY`, `state=DEGRADED`; явного согласования владельцем на окно нет |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff`; QEMU код 0; `qemu-img check` код 0 (ошибок нет); помощник: `state=PASS`, `reasons=[]`, ошибок до/после 0/0, маркер выключения есть; от запроса до `reboot: Power down` ~9,7 с |

## Архив: допуск и отказы

| Сценарий | Результат |
| --- | --- |
| Принятый кандидат `b66c9e45` | `ARCHIVE=PASS PAYLOAD=MATCH FILES=635` — 635 файлов совпадают с исходником пакета |
| Родительский помощник + новый кандидат | `parent-refusal=PASS BEFORE_EXTRACTION` — «release candidate has no accepted archive» |
| Новый помощник + байты архива при выборе `2e8e7e6e` | `wrong-revision=PASS BEFORE_EXTRACTION` — «release archive SHA-256 mismatch» |
| Повреждённая копия | `tampered=PASS BEFORE_EXTRACTION` — отказ до извлечения, каталог `xgw` не создан |

## Готовность ThinkCentre (только чтение)

| Чтение | Значение |
| --- | --- |
| Рабочий манифест | `state=BASELINE`, `expected=631`, `matched_baseline=631`, `matched_candidate=578`, `changed=57`, `drift=0`, `extra=0`, `missing=0` |
| Снимок (`gui-snapshot`, код 1) | `ready=false`, причина `XGW_GATEWAY_NOT_HEALTHY`, `state=DEGRADED`, `snapshot_time_state=fresh`, `snapshot_age_s=6,0` |
| Участники / запасные | `alive=2`, `dead=3`, `unmeasured=0`; запасные `last_scan_ok_or_slow=47` из `74` |
| Внешний юнит | SHA-256 совпал с закреплённым `bdf57000…` |
| Каталоги отката | все четыре на одном устройстве (`st_dev=2050`) |
| Приватная копия | SHA-256 совпал с независимой записью; `tar --compare --numeric-owner --directory=/` — код 0 (диск идентичен архиву) |
| БД состояния (SQLite, только чтение) | `PRAGMA quick_check` → `ok` |
| Службы и трафик | службы `active`, перезапусков нет; статус: `daemon=true`, `state=DEGRADED`, `pending_restart=false`, `xray.ok=true`, `capture.mode=on`, `capture.lifecycle=connected`; перехват включён; DHCP-аренды читаются (3 строки) |
| HTTPS напрямую / через Xray | `200`/577 байт и `200`/577 байт |

Снимок свежий, но не готов: единственная причина — `XGW_GATEWAY_NOT_HEALTHY` при `state=DEGRADED`
(`alive=2`, `dead=3`). Приватные файлы, их пути, параметры шлюза и запись согласования в отчёт не
передавались и остаются локально.

## Завершение гостя

Гость запущен без сетевого адаптера (единственный интерфейс — `lo`) с отдельным логом последовательной
консоли с начала загрузки; QEMU ожидался тем же Bash, который его запустил. После проверок в гостевой
консоли отправлен один `sudo -n systemctl poweroff` (код 0, без второго запроса): `POWEROFF_REQUEST` в
14:14:27 UTC, `reboot: Power down` примерно через 9,7 с (метки ядра 124,49 → 134,15 с), QEMU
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

Архив `b66c9e45` допускается как принятый и побайтно совпадает с исходником; родительский и новый
помощники корректно отклоняют чужие и повреждённые байты до извлечения; рабочая база остаётся
`BASELINE` на 631 файле, юнит и каталоги отката совпадают, приватная копия идентична диску, БД
проходит `quick_check`, прямой и проксированный HTTPS отвечают; гость завершён штатно и чисто
(`SHUTDOWN=PASS`). Готовность к установке не подтверждена: снимок свежий, но `ready=false` из-за
`XGW_GATEWAY_NOT_HEALTHY` (`DEGRADED`); поэтому `APPLY=SKIPPED` — для окна требуются свежий
`HEALTHY`, явное согласование владельцем и повторная сверка непосредственно перед ним.
