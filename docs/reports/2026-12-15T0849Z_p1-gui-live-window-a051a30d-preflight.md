# ThinkCentre · P1 · Подготовка рабочего окна GUI a051a30d

Проверка принятого архива `a051a30d` (пауза между неудачными ротациями) и комплекта рабочего окна:
допуск архива по SHA и штатные отказы в отдельной Ubuntu 24.04 VM, затем только чтениями на
ThinkCentre — установленный префикс, снимок готовности и существующая копия для отката. Итог —
**`PASS` по всем выполненным чтениям**: `WINDOW_CONTRACTS` 35/35, `SNAPSHOT` 19/19, четыре сценария
архива пройдены, манифест — `BASELINE` и 631 файл, юнит совпал, каталоги отката на одном устройстве,
приватная копия побайтно совпадает с диском, `quick_check` БД — `ok`, HTTPS напрямую и через Xray
отвечает 200; гость завершён штатно (`SHUTDOWN=PASS`). Снимок свежий (`snapshot_time_state=fresh`),
но не готов из-за `XGW_GATEWAY_NOT_HEALTHY` (`DEGRADED`, отвечают 2 из 5 участников). На этом проходе
зафиксировано **`APPLY=SKIPPED`** при любом состоянии шлюза.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-live-window-a051a30d-preflight-2026-12-15-bd81cf3a` |
| SHA ТЗ (коммит публикации карточки) | `44b0aa1832c361bf707f1b8dba68722cba49c349` |
| Последний отчёт очереди | `d400dccb9e1fee8a942faea6c37d65f3c9d0bc53` — предок ТЗ |
| Исходник Linux-архива | `a051a30db9d737076a52cca0b051bd348daa97c9`; SHA-256 `0d0238d11d7c3576254a99205eeda4f3b6369c2c94ff82218c97dd32b77f9465` — сверен в хосте и госте |
| Помощник и исходник window.tar | `bd81cf3a352f61f8848ee3445fef51b9fff5fff1`; SHA-256 window.tar `0d4ab191334436d6a679cabb517d69d44ce2b16822a403aae57dddbbc150dbfd` — сверен на хосте и в госте |
| Родитель и предок бандла | `c492612194df5aef8bd14cde6a48f30054655de7` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/gui-live-window-a051a30d-20261215` — `list-heads` = помощник |
| SHA-256 бандла | `d8b3f2214fe62b8c785c0ace97e74dc4a780ea9fe6f0d841810a411482b9a637` — `sha256sum --strict -c` OK, `bundle verify` OK |
| Рабочая базовая ревизия | `1914cda32d140b71616a1557dafd83abffc46d3e`; SHA-256 исторического внешнего юнита `bdf5700038f6d1445008f7850ca744bb0a882a4a2fa4ae8ffea6294e7a8d7719` — совпал |
| Принятый помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` — `noble_vm_shutdown.py` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после выключения |
| Версии | хост: Python 3.12.3, pytest 7.4.4; гость: Ubuntu 24.04.5, ядро `6.8.0-155-generic`, Python 3.12.3, pytest 8.4.2, PyQt6 6.6.1, Qt 6.4.2; QEMU 8.2.2, `qemu-img` 2.12.0; `boot_id` `90096160-4a68-4f41-a503-1bea5f8fc6a2` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = помощник, `candidate^` = родитель; изменены ровно `docs/helpers/proton_code_live.py`, `tests/test_proton_code_live.py`; `window.tar` (`0d4ab191…`) и Linux-архив (`0d0238d1…`) сверены; `sources.sha256` сошёлся в госте |
| `IMAGE` | **PASS** | хеш принятого qcow2 совпал до создания копии и после выключения VM |
| `PACKAGES` | **PASS** | `KERNEL_CVE=MEETS`, `KERNEL_USN=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `SQLITE=MEETS`, `RUNTIME=PASS python=3.12.3 sqlite=3.45.1` |
| `WINDOW_CONTRACTS` | **PASS** | 35 passed, 0 failed, 0 errors, 0 skipped за 9,52 с (`tests/test_proton_code_live.py`, `tests/test_proton_code_backup.py`) |
| `SNAPSHOT` | **PASS** | 19 passed, 0 failed, 0 errors, 0 skipped за 2,22 с (`tests/test_install_code_runtime.py`) |
| `ARCHIVE` | **PASS** | принятый кандидат — `PAYLOAD=MATCH FILES=635`; родительский помощник отклоняет SHA нового кандидата; новый помощник отклоняет байты архива при выборе `f75e21a0`; повреждённая копия отклонена до извлечения (три отказа PASS) |
| `SNAPSHOT` (хост) | **наблюдение** | код 1; `ready=false`, причина `XGW_GATEWAY_NOT_HEALTHY`, `state=DEGRADED`, `snapshot_time_state=fresh`, `snapshot_age_s=10,1` |
| `HOST` | **PASS (с ограничением готовности)** | манифест, юнит, файловые системы, приватная копия, БД, службы и HTTPS — см. ниже |
| `APPLY` | **SKIPPED** | по условиям карточки; снимок не готов: `XGW_GATEWAY_NOT_HEALTHY`, `state=DEGRADED`; явного согласования владельцем на окно нет |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff`; QEMU код 0; `qemu-img check` код 0 (ошибок нет); помощник: `state=PASS`, `reasons=[]`, ошибок до/после 0/0, маркер выключения есть; от запроса до `reboot: Power down` ~8,2 с |

## Архив: допуск и отказы

| Сценарий | Результат |
| --- | --- |
| Принятый кандидат `a051a30d` | `ARCHIVE=PASS PAYLOAD=MATCH FILES=635` — 635 файлов совпадают с исходником пакета |
| Родительский помощник + новый кандидат | `parent-refusal=PASS BEFORE_EXTRACTION` — «release candidate has no accepted archive» |
| Новый помощник + байты архива при выборе `f75e21a0` | `wrong-revision=PASS BEFORE_EXTRACTION` — «release archive SHA-256 mismatch» |
| Повреждённая копия | `tampered=PASS BEFORE_EXTRACTION` — отказ до извлечения, каталог `xgw` не создан |

## Готовность ThinkCentre (только чтение)

| Чтение | Значение |
| --- | --- |
| Рабочий манифест | `state=BASELINE`, `expected=631`, `matched_baseline=631`, `matched_candidate=579`, `changed=56`, `drift=0`, `extra=0`, `missing=0` |
| Снимок (`gui-snapshot`, код 1) | `ready=false`, причина `XGW_GATEWAY_NOT_HEALTHY`, `state=DEGRADED`, `snapshot_time_state=fresh`, `snapshot_age_s=10,1` |
| Участники / запасные | `alive=2`, `dead=3`, `unmeasured=0`; запасные `last_scan_ok_or_slow=45` из `74` |
| Внешний юнит | SHA-256 совпал с закреплённым `bdf57000…` |
| Каталоги отката | все четыре на одном устройстве (`st_dev=2050`) |
| Приватная копия | SHA-256 `f7162c3b…` совпал с независимой записью; `tar --compare --numeric-owner --directory=/` — код 0 (диск идентичен архиву) |
| БД состояния (SQLite, только чтение) | `PRAGMA quick_check` → `ok` |
| Службы и трафик | службы `active`, перезапусков нет; статус: `daemon=true`, `state=DEGRADED`, `pending_restart=false`, `xray.ok=true`, `capture.mode=on`, `capture.lifecycle=connected`, свежесть `~3,2 с`; перехват включён; DHCP-аренды читаются (6 строк) |
| HTTPS напрямую / через Xray | `200`/577 байт и `200`/577 байт |

Снимок свежий, но не готов: единственная причина — `XGW_GATEWAY_NOT_HEALTHY` при `state=DEGRADED`
(`alive=2`, `dead=3`). Приватные файлы, их пути, параметры шлюза и запись согласования в отчёт не
передавались и остаются локально.

## Завершение гостя

Гость запущен без сетевого адаптера (единственный интерфейс — `lo`) с отдельным логом последовательной
консоли с начала загрузки; QEMU ожидался тем же Bash, который его запустил. После тестов в гостевой
консоли отправлен один `sudo -n systemctl poweroff` (код 0, без второго запроса): `POWEROFF_REQUEST` в
08:46:19 UTC, `reboot: Power down` примерно через 8,2 с (метки ядра 138,67 → 146,91 с), QEMU
завершился с кодом 0, `qemu-img check` — без ошибок, помощник — `state=PASS`, `guest_power_down=true`,
ошибок диска до и после маркера — 0; ошибок ввода-вывода в журнале нет. Ограничение 120 с не
сработало, общий сторож 1200 с не сработал. Полный журнал и JSON помощника сохранены локально.

## Изоляция и отсутствие изменений

Гость работал без сетевого адаптера; архивы передавались локальным диском. Все команды на ThinkCentre —
только чтение; установка, остановка демона и перезапуск Xray не выполнялись. Шлюз не менялся:
контрольные суммы его конфигурационных файлов те же, что до проверки; службы `xgw`, `xgw-xray`,
`xgw-singbox` остались `active`, перезапусков нет. Одноразовые диски, `seed.iso` и временные каталоги
удалены; логи и JUnit сохранены локально.

## Вывод

Архив `a051a30d` допускается как принятый и побайтно совпадает с исходником; родительский и новый
помощники корректно отклоняют чужие и повреждённые байты до извлечения; рабочая база остаётся
`BASELINE` на 631 файле, юнит и каталоги отката совпадают, приватная копия идентична диску, БД
проходит `quick_check`, прямой и проксированный HTTPS отвечают; гость завершён штатно и чисто
(`SHUTDOWN=PASS`). Готовность к установке не подтверждена: снимок свежий, но `ready=false` из-за
`XGW_GATEWAY_NOT_HEALTHY` (`DEGRADED`); поэтому `APPLY=SKIPPED` — для окна требуются свежий
`HEALTHY`, явное согласование владельцем и повторная сверка непосредственно перед ним.
