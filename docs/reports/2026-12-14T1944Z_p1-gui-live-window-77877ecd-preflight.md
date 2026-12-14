# ThinkCentre · P1 · Подготовка рабочего окна GUI 77877ecd

Сверка принятого пакета `77877ecd` (Linux-архив SHA-256 `02997bc2…e8d0f`) с комплектом рабочего окна:
допуск архива и отказы в отдельной Ubuntu 24.04 VM, затем готовность ThinkCentre и сверка сохранённой
копии для отката командами только для чтения. Итог — **`PASS` по всем выполненным чтениям**:
`WINDOW_CONTRACTS` 19/19, `SNAPSHOT` 17/17, четыре сценария архива пройдены, рабочий манифест —
`BASELINE` и 631 файл, юнит совпал, все каталоги отката на одном устройстве, приватная копия побайтно
совпадает с файловой системой, `quick_check` БД — `ok`, HTTPS через применённый Xray отвечает 200.
Снимок для окна свежий, но `ready=false` из-за `XGW_GATEWAY_NOT_HEALTHY` (`state=DEGRADED`), поэтому
установка в этом проходе — **`APPLY=SKIPPED`**; для окна нужны отдельное согласование владельцем и
свежая сверка непосредственно перед ним.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-live-window-77877ecd-preflight-2026-12-14-48377dc8` |
| SHA ТЗ (коммит публикации карточки) | `fe70ffd0eb22bef624a1a39ebc7a2b300cf6b14d` |
| Последний отчёт очереди | `17ca383060366d0e7712d65eb821427cbca93ce4` — предок ТЗ |
| Исходник Linux-архива | `77877ecde63c46392c739c0f8c4e80df4706f88a` |
| SHA-256 Linux-архива | `02997bc262457f950b9af8bd8107bfc5f4e9aaa4dd36771bea721b57885e8d0f` — сверен в `PIN` и в госте |
| Помощник и исходник window.tar | `48377dc895c5ed650b521e1982e05662298877df`; родитель `88ded7e6…` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/gui-live-window-77877ecd-20261214` — `list-heads` = помощник |
| SHA-256 бандла | `da06ea9cf11c9d37e08ca32cf66dc9d2e398613ff633ea213d888f20953cc8c9` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 window.tar | `2dc72bd9d8ba9cfaeda748f0fa8f1e98a5d94a6a0a0b930ddd9063a5658a8f60` — сверен на хосте и в госте |
| Рабочая базовая ревизия | `1914cda32d140b71616a1557dafd83abffc46d3e` |
| SHA-256 исторического внешнего юнита | `bdf5700038f6d1445008f7850ca744bb0a882a4a2fa4ae8ffea6294e7a8d7719` — совпал |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до и после VM |
| Версии | Python 3.12.3, pytest 8.4.2; гость — Ubuntu 24.04.5, ядро `6.8.0-155-generic`, без сетевого адаптера (`boot_id` `40176f27-d73b-4c33-a0bf-794596e278b3`) |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = помощник, `candidate^` = родитель; изменены ровно `docs/helpers/proton_code_live.py`, `tests/test_proton_code_live.py`; `window.tar` (`2dc72bd9…`) и Linux-архив (`02997bc2…`) сверены; `sources.sha256` сошёлся в госте |
| `IMAGE` | **PASS** | хеш принятого qcow2 совпал до создания копии и повторно после выключения VM |
| `PACKAGES` | **PASS** | `KERNEL_USN=MEETS`, `SQLITE=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `RUNTIME=PASS python=3.12.3 sqlite=3.45.1` |
| `WINDOW_CONTRACTS` | **PASS** | 19 passed, 0 skipped (`tests/test_proton_code_live.py`, `tests/test_proton_code_backup.py`) |
| `SNAPSHOT` | **PASS** | 17 passed, 0 skipped (`tests/test_install_code_runtime.py`) |
| `HOST` | **PASS (с ограничением готовности)** | манифест, юнит, файловые системы, приватная копия, БД и HTTPS — см. ниже |
| `APPLY` | **SKIPPED** | снимок не `ready`: `XGW_GATEWAY_NOT_HEALTHY`; нужны согласование владельцем и свежая сверка перед окном |

## Архив: допуск и отказы

| Сценарий | Результат |
| --- | --- |
| Принятый кандидат | `ARCHIVE=PASS PAYLOAD=MATCH FILES=635` — распаковка даёт 635 файлов, совпадающих с исходником пакета |
| Родительский помощник + новый кандидат | `parent-refusal=PASS BEFORE_EXTRACTION` — отказ «release candidate has no accepted archive» |
| Новый помощник + байты прежней ревизии | `wrong-revision=PASS BEFORE_EXTRACTION` — отказ «release archive SHA-256 mismatch» |
| Повреждённая копия | `tampered=PASS BEFORE_EXTRACTION` — отказ до извлечения, каталог `xgw` не создан |

## Готовность ThinkCentre (только чтение)

| Чтение | Значение |
| --- | --- |
| Рабочий манифест | `state=BASELINE`, `expected=631`, `matched_baseline=631`, `matched_candidate=581`, `changed=54`, `drift=0`, `extra=0`, `missing=0` |
| Снимок для окна (`gui-snapshot`, код 1) | `ready=false`, причины `XGW_GATEWAY_NOT_HEALTHY`, `state=DEGRADED`, `snapshot_age_s=2.6` |
| Участники / запасные | `alive=2`, `dead=3`, `unmeasured=0`; запасные: `last_scan_ok_or_slow=39` из `74` |
| Исторический внешний юнит `/etc/systemd/system/xgw.service` | SHA-256 совпал с закреплённым `bdf57000…` |
| Каталоги отката `/var/backups`, `/opt/xgw/lib`, `/opt/xgw`, `/usr/local/bin` | одно устройство (`st_dev=2050` у всех четырёх) |
| Приватная сохранённая копия | SHA-256 `f7162c3b…` совпал с независимой записью; `tar --compare --numeric-owner` — код 0 (файловая система идентична) |
| SQLite `/var/lib/xgw/state.db` (только чтение) | `PRAGMA quick_check` → `ok` |
| Признаки служб и трафика | `xgw`, `xgw-xray`, `xgw-singbox` — `active`; статус: `daemon=true`, `state=DEGRADED`, `pending_restart=false`, `xray.ok=true`, `capture.mode=on`, свежесть `~5 с`; перехват включён; DHCP-аренды читаются (7 строк) |
| HTTPS через применённый Xray (только чтение) | `200`, 57620 байт через HTTP-вход `127.0.0.1:10809` (и `200` через `10808`) |

Снимок свежий (`2,6 с`), но не готов: причина — `XGW_GATEWAY_NOT_HEALTHY` при `state=DEGRADED`
(`alive=2`, `dead=3`). Приватные файлы, их пути, параметры шлюза и запись согласования в отчёт не
передавались и остаются локально.

## Изоляция и отсутствие изменений

VM запускалась без сетевого адаптера; архивы передавались локальным диском, гостевые результаты
снимались после остановки; VM выключена штатно, ошибок ввода-вывода нет. Все команды на ThinkCentre —
только чтение: манифест и снимок через `install_code_readiness`/`install_code_runtime`, сверка юнита,
`stat`, сравнение приватной копии, `quick_check` и HTTP-проба через Xray. Установок, изменений
конфигурации и перезапусков не было: SHA-256 `/etc/xgw/config.toml` и `/etc/xgw/panel.json` те же, что
до проверки; служба `active`, `MainPID=2154`, `NRestarts=0`, `InvocationID` тот же, процесс Xray
рабочий (`MainPID=1791`, `NRestarts=0`). Одноразовые копии и временные каталоги удалены.

## Вывод

Комплект рабочего окна подготовлен и сверен: архив `77877ecd` допускается как принятый и побайтно
совпадает с исходником пакета, родительский и новый помощники корректно отклоняют чужие и повреждённые
байты до извлечения, рабочий манифест остаётся `BASELINE` на 631 файле, исторический юнит и каталоги
отката совпадают, приватная копия идентична файловой системе, БД проходит `quick_check`, HTTPS через
Xray отвечает. Единственное ограничение — снимок не `ready` из-за `XGW_GATEWAY_NOT_HEALTHY`
(`DEGRADED`); поэтому установка отложена (`APPLY=SKIPPED`) до отдельного согласованного окна со свежей
сверкой непосредственно перед ним.
