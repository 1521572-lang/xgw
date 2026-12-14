# ThinkCentre · P1 · Подготовка рабочего окна GUI 362c25dd

Проверка принятого пакета `362c25dd` (клавиатурная навигация) и нового комплекта рабочего окна:
допуск архива по SHA и штатные отказы в отдельной Ubuntu 24.04 VM, затем доступные чтения на
ThinkCentre и сверка сохранённой копии для отката. Итог — **`PASS` по всем выполненным чтениям**:
`WINDOW_CONTRACTS` 26/26, `SNAPSHOT` 17/17, четыре сценария архива пройдены, манифест — `BASELINE` и
631 файл, юнит совпал, каталоги отката на одном устройстве, приватная копия побайтно совпадает с
диском, `quick_check` БД — `ok`, HTTPS через Xray отвечает 200. Снимок не готов
(`XGW_SNAPSHOT_NOT_FRESH`, `XGW_GATEWAY_NOT_HEALTHY`, `DEGRADED`), и по условиям карточки этот проход
сохраняет **`APPLY=SKIPPED`** независимо от результата снимка; для окна нужны явное согласование
владельцем и свежая сверка непосредственно перед ним.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-live-window-362c25dd-preflight-2026-12-15-3a412532` |
| SHA ТЗ (коммит публикации карточки) | `6ea3211cec5cdad8754836a7935434502221f31a` |
| Последний отчёт очереди | `1986584fa6c2719f6696621a5d4cf93ec4e7218d` — предок ТЗ |
| Исходник Linux-архива | `362c25dd76f297508ca88ec6c2e9bb2c58a7c609`; SHA-256 `018a1a4981af432649a6efe1184776a391c679d6962dfc7f67936f3466de21a6` — сверен |
| Помощник и исходник window.tar | `3a41253232d6922ae2d19e3ee7c271c4237929fd`; родитель `44ac3e01…` — совпал (`candidate^`) |
| Ветка бандла | `refs/heads/codex/gui-live-window-362c25dd-20261215` — `list-heads` = помощник |
| SHA-256 бандла | `95b21caa82aecea059dd083818373facef36cfb5dc2ba53c6b5b0c54e2995a45` — `sha256sum --strict -c` OK, `bundle verify` OK |
| SHA-256 window.tar | `df94a40acd23123b3b0375a0fc7d69b15282a02efa5dc05167787848ad0e1890` — сверен на хосте и в госте |
| Рабочая базовая ревизия | `1914cda32d140b71616a1557dafd83abffc46d3e`; SHA-256 внешнего юнита `bdf57000…` — совпал |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен до и после VM |
| Версии | Python 3.12.3, pytest 8.4.2; гость — Ubuntu 24.04.5, ядро `6.8.0-155-generic`, без сетевого адаптера (`boot_id` `4ee92450-b707-4c42-865d-7d2e16551c22`) |

## Результаты по фазам

| Фаза | Итог | Основание |
| --- | --- | --- |
| `PIN` | **PASS** | карточка и бандл в коммите ТЗ; SHA-256 бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = помощник, `candidate^` = родитель; изменены ровно `docs/helpers/proton_code_live.py`, `tests/test_proton_code_live.py`; `window.tar` (`df94a40a…`) и Linux-архив (`018a1a49…`) сверены; `sources.sha256` сошёлся в госте |
| `IMAGE` | **PASS** | хеш принятого qcow2 совпал до создания копии и повторно после выключения VM |
| `PACKAGES` | **PASS** | `KERNEL_USN=MEETS`, `SQLITE=MEETS`, `PYTHON_MINIMAL/STDLIB=MEETS`, `RUNTIME=PASS python=3.12.3 sqlite=3.45.1` |
| `WINDOW_CONTRACTS` | **PASS** | 26 passed, 0 skipped (`tests/test_proton_code_live.py`, `tests/test_proton_code_backup.py`) |
| `SNAPSHOT` | **PASS** | 17 passed, 0 skipped (`tests/test_install_code_runtime.py`) |
| `ARCHIVE` | **PASS** | принятый кандидат — `PAYLOAD=MATCH FILES=635`; родительский помощник отклоняет SHA нового кандидата; новый помощник отклоняет байты нового архива при выборе `77877ecd`; повреждённая копия отклонена до извлечения (три отказа PASS) |
| `HOST` | **PASS (с ограничением готовности)** | манифест, юнит, файловые системы, приватная копия, БД, службы и HTTPS — см. ниже |
| `APPLY` | **SKIPPED** | по условиям карточки; снимок не готов: `XGW_SNAPSHOT_NOT_FRESH`, `XGW_GATEWAY_NOT_HEALTHY`, `DEGRADED` |

## Архив: допуск и отказы

| Сценарий | Результат |
| --- | --- |
| Принятый кандидат `362c25dd` | `ARCHIVE=PASS PAYLOAD=MATCH FILES=635` — 635 файлов совпадают с исходником пакета |
| Родительский помощник + новый кандидат | `parent-refusal=PASS BEFORE_EXTRACTION` — «release candidate has no accepted archive» |
| Новый помощник + байты нового архива при выборе `77877ecd` | `wrong-revision=PASS BEFORE_EXTRACTION` — «release archive SHA-256 mismatch» |
| Повреждённая копия | `tampered=PASS BEFORE_EXTRACTION` — отказ до извлечения, каталог `xgw` не создан |

## Готовность ThinkCentre (только чтение)

| Чтение | Значение |
| --- | --- |
| Рабочий манифест | `state=BASELINE`, `expected=631`, `matched_baseline=631`, `matched_candidate=581`, `changed=54`, `drift=0`, `extra=0`, `missing=0` |
| Снимок (`gui-snapshot`, код 1) | `ready=false`, причины `XGW_SNAPSHOT_NOT_FRESH`, `XGW_GATEWAY_NOT_HEALTHY`, `state=DEGRADED`, `snapshot_age_s=null` |
| Участники / запасные | `alive=2`, `dead=3`, `unmeasured=0`; запасные `last_scan_ok_or_slow=48` из `74` |
| Внешний юнит `/etc/systemd/system/xgw.service` | SHA-256 совпал с закреплённым `bdf57000…` |
| Каталоги отката `/var/backups`, `/opt/xgw/lib`, `/opt/xgw`, `/usr/local/bin` | одно устройство (`st_dev=2050` у всех четырёх) |
| Приватная копия | SHA-256 `f7162c3b…` совпал с независимой записью; `tar --compare --numeric-owner --directory=/` — код 0 (диск идентичен архиву) |
| SQLite `/var/lib/xgw/state.db` (только чтение) | `PRAGMA quick_check` → `ok` |
| Службы и трафик | `xgw`, `xgw-xray`, `xgw-singbox` — `active`; статус: `daemon=true`, `state=DEGRADED`, `pending_restart=false`, `xray.ok=true`, `capture.mode=on`, свежесть `~2,6 с`; перехват включён; DHCP-аренды читаются (7 строк) |
| HTTPS напрямую / через Xray (`127.0.0.1:10809`) | `200`/57620 байт и `200`/57620 байт |

Снимок не готов: `XGW_SNAPSHOT_NOT_FRESH` (нет свежего снимка) и `XGW_GATEWAY_NOT_HEALTHY` при
`state=DEGRADED` (`alive=2`, `dead=3`). Приватные файлы, пути, параметры шлюза и запись согласования в
отчёт не передавались и остаются локально.

## Изоляция и отсутствие изменений

VM запускалась без сетевого адаптера; архивы передавались локальным диском, гостевые результаты
снимались после остановки; VM выключена штатно, ошибок ввода-вывода нет. Все команды на ThinkCentre —
только чтение; установка, остановка демона и перезапуск Xray не выполнялись. Шлюз не менялся:
SHA-256 `/etc/xgw/config.toml` и `/etc/xgw/panel.json` те же, что до проверки; служба `active`,
`MainPID=2154`, `NRestarts=0`, `InvocationID` тот же, процесс Xray рабочий (`MainPID=1791`,
`NRestarts=0`). Одноразовые копии и временные каталоги удалены.

## Вывод

Пакет `362c25dd` допускается как принятый и побайтно совпадает с исходником; родительский и новый
помощники корректно отклоняют чужие и повреждённые байты до извлечения; рабочая база остаётся
`BASELINE` на 631 файле, юнит и каталоги отката совпадают, приватная копия идентична диску, БД
проходит `quick_check`, HTTPS через Xray отвечает. Готовность к установке не подтверждена: снимок не
`ready` (`XGW_SNAPSHOT_NOT_FRESH`, `XGW_GATEWAY_NOT_HEALTHY`, `DEGRADED`), поэтому `APPLY=SKIPPED`; для
окна требуются явное согласование владельцем и свежая сверка непосредственно перед ним.
