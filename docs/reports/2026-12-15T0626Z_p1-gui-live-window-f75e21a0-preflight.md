# ThinkCentre · P1 · Подготовка рабочего окна GUI f75e21a0

Проверка принятого архива `f75e21a0` (очистка отчёта о трафике после 401) и комплекта рабочего окна:
допуск архива по SHA и штатные отказы в отдельной Ubuntu 24.04 VM, затем только чтениями на
ThinkCentre — установленный префикс, снимок готовности и существующая копия для отката. Итог —
**`PASS` по всем выполненным чтениям**: `WINDOW_CONTRACTS` 32/32, `SNAPSHOT` 19/19, четыре сценария
архива пройдены, манифест — `BASELINE` и 631 файл, юнит совпал, каталоги отката на одном устройстве,
приватная копия побайтно совпадает с диском, `quick_check` БД — `ok`, HTTPS через Xray отвечает 200;
гость завершён штатно (`SHUTDOWN=PASS`). Снимок свежий (`snapshot_time_state=fresh`), но не готов из-за
`XGW_GATEWAY_NOT_HEALTHY` (`DEGRADED`, отвечают 2 из 5 участников). На этом проходе зафиксировано
**`APPLY=SKIPPED`** при любом состоянии шлюза.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-live-window-f75e21a0-preflight-2026-12-15-c4926121` |
| SHA ТЗ (коммит публикации карточки) | `1dad11327b3306833dfa74e65a18af95defb76f4` |
| Последний отчёт очереди | `376e7ae544729b3243d034687398f13c73450b88` — предок ТЗ |
| Исходник Linux-архива | `f75e21a0cd8167e9fdd45537c4d70a2297877bef`; SHA-256 `979a2d225336e6ead18e15cd3222fa82d5d3af20379ead33b372166c48e86c9f` — сверен |
| Помощник и исходник window.tar | `c492612194df5aef8bd14cde6a48f30054655de7`; родитель `30eea103…` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/gui-live-window-f75e21a0-20261215` — `list-heads` = помощник |
| SHA-256 бандла | `4c5716d3f0b10bfd545740670cbb2c45f0ad2beb0c1ac5220ed2acde4df9a33e` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 window.tar | `c8ec4e8f31dde48b7bf13c12da6503b4764485881fdecff7de001d80a7ef661b` — сверен на хосте и в госте |
| Рабочая базовая ревизия | `1914cda32d140b71616a1557dafd83abffc46d3e`; SHA-256 внешнего юнита `bdf57000…` — совпал |
| Принятый помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` — `noble_vm_shutdown.py` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до запуска и после выключения |
| Версии | хост: Python 3.12.3, pytest 7.4.4; гость: Ubuntu 24.04.5, ядро `6.8.0-155-generic`, Python 3.12.3, pytest 8.4.2; QEMU 8.2.2, `qemu-img` 2.12.0; `boot_id` `5e98b787-df80-4fe9-8ec2-538c0f762ac8` |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = помощник, `candidate^` = родитель; изменены ровно `docs/helpers/proton_code_live.py`, `tests/test_proton_code_live.py`; `window.tar` (`c8ec4e8f…`) и Linux-архив (`979a2d22…`) сверены; `sources.sha256` сошёлся в госте |
| `IMAGE` | **PASS** | хеш принятого qcow2 совпал до создания копии и после выключения VM |
| `PACKAGES` | **PASS** | `KERNEL_USN=MEETS`, `SQLITE=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `RUNTIME=PASS python=3.12.3 sqlite=3.45.1` |
| `WINDOW_CONTRACTS` | **PASS** | 32 passed, 0 skipped (`tests/test_proton_code_live.py`, `tests/test_proton_code_backup.py`) |
| `SNAPSHOT` | **PASS** | 19 passed, 0 skipped (`tests/test_install_code_runtime.py`) |
| `ARCHIVE` | **PASS** | принятый кандидат — `PAYLOAD=MATCH FILES=635`; родительский помощник отклоняет SHA нового кандидата; новый помощник отклоняет байты архива при выборе `19211a67`; повреждённая копия отклонена до извлечения (три отказа PASS) |
| `SNAPSHOT` (хост) | **наблюдение** | код 1; `ready=false`, причина `XGW_GATEWAY_NOT_HEALTHY`, `state=DEGRADED`, `snapshot_time_state=fresh`, `snapshot_age_s=0.6` |
| `HOST` | **PASS (с ограничением готовности)** | манифест, юнит, файловые системы, приватная копия, БД, службы и HTTPS — см. ниже |
| `APPLY` | **SKIPPED** | по условиям карточки; снимок не готов: `XGW_GATEWAY_NOT_HEALTHY`, `state=DEGRADED` |
| `SHUTDOWN` | **PASS** | один `sudo -n systemctl poweroff`; QEMU код 0; `qemu-img check` код 0 (ошибок нет); помощник: `state=PASS`, `reasons=[]`, ошибок до/после 0/0, маркер выключения есть; от запроса до `reboot: Power down` ~6,0 с |

## Архив: допуск и отказы

| Сценарий | Результат |
| --- | --- |
| Принятый кандидат `f75e21a0` | `ARCHIVE=PASS PAYLOAD=MATCH FILES=635` — 635 файлов совпадают с исходником пакета |
| Родительский помощник + новый кандидат | `parent-refusal=PASS BEFORE_EXTRACTION` — «release candidate has no accepted archive» |
| Новый помощник + байты архива при выборе `19211a67` | `wrong-revision=PASS BEFORE_EXTRACTION` — «release archive SHA-256 mismatch» |
| Повреждённая копия | `tampered=PASS BEFORE_EXTRACTION` — отказ до извлечения, каталог `xgw` не создан |

## Готовность ThinkCentre (только чтение)

| Чтение | Значение |
| --- | --- |
| Рабочий манифест | `state=BASELINE`, `expected=631`, `matched_baseline=631`, `matched_candidate=579`, `changed=56`, `drift=0`, `extra=0`, `missing=0` |
| Снимок (`gui-snapshot`, код 1) | `ready=false`, причина `XGW_GATEWAY_NOT_HEALTHY`, `state=DEGRADED`, `snapshot_time_state=fresh`, `snapshot_age_s=0.6` |
| Участники / запасные | `alive=2`, `dead=3`, `unmeasured=0`; запасные `last_scan_ok_or_slow=45` из `74` |
| Внешний юнит `/etc/systemd/system/xgw.service` | SHA-256 совпал с закреплённым `bdf57000…` |
| Каталоги отката `/var/backups`, `/opt/xgw/lib`, `/opt/xgw`, `/usr/local/bin` | одно устройство (`st_dev=2050` у всех четырёх) |
| Приватная копия | SHA-256 `f7162c3b…` совпал с независимой записью; `tar --compare --numeric-owner --directory=/` — код 0 (диск идентичен архиву) |
| SQLite `/var/lib/xgw/state.db` (только чтение) | `PRAGMA quick_check` → `ok` |
| Службы и трафик | `xgw`, `xgw-xray`, `xgw-singbox` — `active`; статус: `daemon=true`, `state=DEGRADED`, `pending_restart=false`, `xray.ok=true`, `capture.mode=on`, свежесть `~1,0 с`; перехват включён; DHCP-аренды читаются (6 строк) |
| HTTPS напрямую / через Xray (`127.0.0.1:10809`) | `200`/57620 байт и `200`/57620 байт |

Снимок свежий, но не готов: единственная причина — `XGW_GATEWAY_NOT_HEALTHY` при `state=DEGRADED`
(`alive=2`, `dead=3`). Приватные файлы, пути, параметры шлюза и запись согласования в отчёт не
передавались и остаются локально.

## Завершение гостя

Гость запущен без сетевого адаптера с отдельным логом последовательной консоли с начала загрузки;
QEMU ожидался тем же Bash, который его запустил. После тестов в гостевой консоли отправлен один
`sudo -n systemctl poweroff` (код 0, без второго запроса): `POWEROFF_REQUEST` в 06:23:16 UTC,
`reboot: Power down` в 06:23:21 UTC (~6,0 с), QEMU завершился с кодом 0, `qemu-img check` — без
ошибок, помощник — `state=PASS`, `guest_power_down=true`, ошибок диска до и после маркера — 0; ошибок
ввода-вывода в журнале нет. Ограничение 120 с не сработало. Полный журнал и JSON помощника сохранены
локально.

## Изоляция и отсутствие изменений

Гость работал без сетевого адаптера; архивы передавались локальным диском. Все команды на ThinkCentre —
только чтение; установка, остановка демона и перезапуск Xray не выполнялись. Шлюз не менялся:
SHA-256 `/etc/xgw/config.toml` и `/etc/xgw/panel.json` те же, что до проверки; служба `active`,
`MainPID=2154`, `NRestarts=0`, `InvocationID` тот же, процесс Xray рабочий (`MainPID=1791`,
`NRestarts=0`). Одноразовые диски, `seed.iso` и временные каталоги удалены; логи и JUnit сохранены
локально.

## Вывод

Пакет `f75e21a0` допускается как принятый и побайтно совпадает с исходником; родительский и новый
помощники корректно отклоняют чужие и повреждённые байты до извлечения; рабочая база остаётся
`BASELINE` на 631 файле, юнит и каталоги отката совпадают, приватная копия идентична диску, БД
проходит `quick_check`, прямой и проксированный HTTPS отвечают; гость завершён штатно и чисто
(`SHUTDOWN=PASS`). Готовность к установке не подтверждена: снимок свежий, но `ready=false` из-за
`XGW_GATEWAY_NOT_HEALTHY` (`DEGRADED`); поэтому `APPLY=SKIPPED` — для окна требуются свежий
`HEALTHY`, явное согласование владельцем и повторная сверка непосредственно перед ним.
