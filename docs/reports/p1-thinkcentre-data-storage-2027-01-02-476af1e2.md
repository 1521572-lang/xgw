# ThinkCentre · P1 · Кэш и временные файлы XGW на Data (итог: PASS)

**Итог: PASS.** Подтверждены привязки, **HOST_LAYOUT**, маршрутизация путей и
поведение `xgw-project`/helper в автономной VM. Гость: **SYNC=PASS**, **PATHS=PASS**,
**ENV=PASS**, **WORK=PASS**, **REFUSALS=10/10**, **RECOVERY=PASS**; временный файл —
**SAME_AS_DATA=YES** и **DIFFERENT_FROM_ROOT=YES**; дочерняя команда при отказах не
запускалась. На хосте: `project-volume` (UUID и путь), каталог данных `0700` на
отдельном подключённом томе, нужные каталоги и четыре прежних пути-симлинка указывают
на том; установленный `xgw-project` побайтно совпадает с helper кандидата. Изменены
только 2 пути (`AGENTS.md`, `docs/helpers/thinkcentre_data.sh`), поставка
`src/android/vpn_ui/third_party/packaging` не затронута. Настройки и подключения хоста
не менялись; Android отложен и не затрагивался. VM — 77 с, **SHUTDOWN=PASS**, образ
`56c6af44…` не изменён. `CI=NOT_RUN`, `HOST_SUDO=SKIPPED`, `APPLY=SKIPPED`,
`LIVE_GATEWAY=NOT_RUN`, `PHONE=NOT_RUN`, `update_started=false`.

| Поле | Значение |
| --- | --- |
| job_id | `p1-thinkcentre-data-storage-2027-01-02-476af1e2` |
| task_sha / task_sha256 | `39c9bc2b…` / `047074f8a7b02e79cb390fbe769de98c4d4f5f5171a641d4ac5b32ec572b54b1` |
| candidate / parent | `476af1e2…` / `4ebbdae9…` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/thinkcentre-data-storage-20270102` / `5d497570…` |
| docs_head | `db0a910bcd5ec7211d183062f0a4965a03c3d70f` |
| previous_report / task | `83c0bc3c…` (MD `d599728e…`, JSON `565fdbe5…`) / `4e2b5103…` (SHA `e86706a9…`, бандл `5dcfd5b5…`) |
| previous accounted / plan | `590a4839…` / `a86f93ec…` |
| deferred Android candidate / task | `772dcd5a…` / `4e2b5103…` — не затрагивались |
| Время | VM `16:43:09–16:44:26Z` (77 с); гость `16:43:51–16:43:55Z` (4 с); `finished_at_utc=2027-01-02T16:47:13Z` |

## A: привязка и HOST_LAYOUT

- **PIN=PASS:** TASK_SHA `39c9bc2b…` (SHA-256 `047074f8…b54b1`), бандл `5d497570…`,
  ref, родитель `4ebbdae9…`, `docs_head` `db0a910b…`; предыдущие отчёты `83c0bc3c…`
  (MD `d599728e…`, JSON `565fdbe5…`) и `590a4839…`; `files` — 2 пути: `AGENTS.md`,
  `docs/helpers/thinkcentre_data.sh`.
- **Входы и ведомость (SHA-256 `1a6745e7…`):**
| Вход | Байт | SHA-256 |
| --- | --- | --- |
| `AGENTS.md` | 4903 | `7ed2ee5dc92a1313775385c96d80f0b863e808fed9a68fc38af03a32688a792c` |
| `thinkcentre_data.sh` | 3239 | `dd33dde1fa2577be1be5c0dc09b3c50a9a45986d22a70bdac1631b5f92668cd1` |
| `files` | 43 | `966b7828072e1f8d3efd22f4e2ccb03c59505620e1d8bca1c6e3d36f1c9b6eeb` |
| `SHA256SUMS` | 234 | `1a6745e7153054b1625209ffd92cb034810d2d0525772584eb137ae7a1858442` |

Содержимое входной ведомости `SHA256SUMS`:

```
7ed2ee5dc92a1313775385c96d80f0b863e808fed9a68fc38af03a32688a792c  AGENTS.md
dd33dde1fa2577be1be5c0dc09b3c50a9a45986d22a70bdac1631b5f92668cd1  thinkcentre_data.sh
966b7828072e1f8d3efd22f4e2ccb03c59505620e1d8bca1c6e3d36f1c9b6eeb  files
```
- **HOST_LAYOUT=PASS:** `project-volume` содержит UUID и абсолютный путь; каталог
  данных — `0700`, владелец — текущий пользователь, `realpath` канонический; UUID
  совпал с `findmnt`; устройство отличается от `/`; `work`, `cache/xgw`, `tmp/xgw`,
  `input-cache` находятся на устройстве тома; `~/.cache/xgw`, `~/zcod/work`,
  `~/zcod/tmp`, `~/zcod/work-input-cache` дают `-ef` на цели; `~/.local/bin/xgw-project`
  побайтно равен helper (`dd33dde1…`) и `--paths` отвечает; входная ведомость
  совпала в хосте и VM. Настройки хоста и подключения дисков не изменялись.
- **SOURCE_CHECK:** `git diff` от родителя — только `AGENTS.md` и
  `docs/helpers/thinkcentre_data.sh`; `src`, `android`, `vpn_ui`, `third_party`,
  `packaging` без изменений. Helper завершается `exec "$@"` — команда и аргументы
  передаются без изменений; `XGW_ROOT` и `XDG_RUNTIME_DIR` он не трогает.

## B: автономная проверка в госте

Гость: Ubuntu 24.04 x86_64, обычный пользователь, сеть только `lo`, `-nic none`;
вход `ro`, результат — отдельный `rw`; положительный сценарий — на tmpfs гостя
(отдельное устройство от корня); UUID подменён только в госте локальным `findmnt`
(синтетический `AAAA1111`), монтажи и системные каталоги не менялись.

- **SYNC=PASS:** `SHA256SUMS` входов сверена в VM до исполнения, SHA-256
  `1a6745e7…` совпал; входы только для чтения.
- **PATHS=PASS:** `--paths` вывел `XGW_DATA_ROOT`, `XGW_WORK_ROOT`,
  `XDG_CACHE_HOME`, `TMPDIR` в ожидаемых каталогах тома.
- **ENV=PASS:** 18 переменных (`TMPDIR/TMP/TEMP`, `XDG_CACHE_HOME`,
  `XGW_WORK_ROOT`, `XGW_INPUT_CACHE`, `XGW_VM_ARCHIVE`, `XGW_LOGS_DIR`,
  `PYTHONPYCACHEPREFIX`, `PIP_CACHE_DIR`, `UV_CACHE_DIR`, `RUFF_CACHE_DIR`,
  `MYPY_CACHE_DIR`, `GOCACHE`, `GOMODCACHE`, `npm_config_cache`) указывают внутрь
  тома и не на его корень; `PYTEST_ADDOPTS` ровно
  `-o cache_dir=<том>/cache/xgw/project/pytest`; `tempfile.gettempdir()` — `tmp/xgw`;
  `XGW_ROOT` и `XDG_RUNTIME_DIR` сохранены. **TMP_DEVICE:** `SAME_AS_DATA=YES`,
  `DIFFERENT_FROM_ROOT=YES`, `DATA_DEV_DIFFERENT_FROM_ROOT=YES`.
- **WORK=PASS:** `--new-work case-001` вернул `<том>/work/case-001` с режимом `0700`.
- **REFUSALS=10/10:** все отказы — код `78`, пустой stdout, непустой stderr;
  дочерняя команда не запускалась (метка `STARTED` отсутствует); в домашнем каталоге
  `cache/xgw` не создан.

| Случай отказа | Код | Дочерняя команда |
| --- | --- | --- |
| --new-work case-001 (уже существует) | 78 | не запускалась |
| --new-work .. | 78 | не запускалась |
| --new-work a/b | 78 | не запускалась |
| --new-work без имени | 78 | не запускалась |
| нет project-volume | 78 | не запускалась |
| относительный путь тома | 78 | не запускалась |
| неверный UUID | 78 | не запускалась |
| путь на системном разделе | 78 | не запускалась |
| режим каталога 0755 | 78 | не запускалась |
| tmp указывает symlink в другое место | 78 | не запускалась |

- **RECOVERY=PASS:** после подмены `tmp` симлинком и восстановления каталога helper
  штатно выполнил `true`.

## Критерии

| ID | Итог | Наблюдение |
| --- | --- | --- |
| **PIN** | **PASS** | TASK_SHA 39c9bc2b (sha256 047074f8…b54b1), бандл 5d497570…, ref и родитель 4ebbdae9… сверены; docs_head db0a910b…; предыдущие отчёты 83c0bc3c (MD d599728e…/JSON 565fdbe5…) и 590a4839; 2 пути files: AGENTS.md, docs/helpers/thinkcentre_data.sh |
| **HOST_LAYOUT** | **PASS** | project-volume (UUID и абсолютный путь), каталог 0700, владелец, realpath, UUID по findmnt, отдельное устройство от /; work, cache/xgw, tmp/xgw, input-cache на устройстве тома; ~/.cache/xgw, ~/zcod/work, ~/zcod/tmp, ~/zcod/work-input-cache дают -ef на цели; ~/.local/bin/xgw-project побайтно равен helper (dd33dde1…); входная ведомость 1a6745e7… совпала |
| **SYNC** | **PASS** | SHA256SUMS входов проверена в VM до исполнения; SHA-256 ведомости 1a6745e7… совпал; 3 входа (AGENTS.md 7ed2ee5d…, thinkcentre_data.sh dd33dde1…, files 966b7828…) и манифест на месте |
| **PATHS** | **PASS** | --paths вывел XGW_DATA_ROOT, XGW_WORK_ROOT, XDG_CACHE_HOME, TMPDIR в ожидаемых каталогах тестового тома |
| **ENV** | **PASS** | все 18 проверенных переменных указывают внутрь тома и не на корень; PYTEST_ADDOPTS ровно -o cache_dir=<том>/cache/xgw/project/pytest; tempfile в tmp/xgw; XGW_ROOT и XDG_RUNTIME_DIR сохранены; TMP_DEVICE: SAME_AS_DATA=YES, DIFFERENT_FROM_ROOT=YES |
| **WORK** | **PASS** | --new-work case-001 создал <том>/work/case-001 с режимом 0700 |
| **REFUSALS** | **PASS** | 10/10 отказов: код 78, пустой stdout, непустой stderr; дочерняя команда echo не запускалась (STARTED отсутствует); в домашнем каталоге cache/xgw не создан |
| **RECOVERY** | **PASS** | после symlink-подмены tmp и восстановления каталога helper штатно выполнил true |
| **SOURCE_CHECK** | **PASS** | изменены только AGENTS.md и docs/helpers/thinkcentre_data.sh; поставка src/android/vpn_ui/third_party/packaging не изменена; exec "$@" передаёт команду и аргументы без изменений; XGW_ROOT/XDG_RUNTIME_DIR helper не трогает |
| **SHUTDOWN** | **PASS** | QEMU_RC=0 (77 с), guest_power_down=true, qemu-img check 0, disk_io_errors 0/0; образ 56c6af44… не изменён; сеть только lo; status d19af3aa… и SHA256SUMS fa12fa3f… проверены |

## Результаты, ведомости и SHUTDOWN

- 2 файла результата: `status` (SHA-256
  `d19af3aaad3866f19c19ee12a5f9034987e17556555c2af3163f229ab7ccf349`) и
  `SHA256SUMS` (SHA-256
  `fa12fa3f2f18f5f394b07b27b4d689e030bfd1c36b3e001d91d1b8abc3d363ce`).
  Содержимое `SHA256SUMS`:

```
d19af3aaad3866f19c19ee12a5f9034987e17556555c2af3163f229ab7ccf349  status
```

- Входная ведомость `SHA256SUMS` — SHA-256 `1a6745e7…`; helper — `dd33dde1…`;
  `AGENTS.md` — `7ed2ee5d…`; `files` — `966b7828…`.
- **SHUTDOWN=PASS:** `QEMU_RC=0` (`ELAPSED_S=77`), `guest_power_down=true`,
  `image_check_exit=0`, `disk_io_errors_before/after=0`, `reasons=[]`;
  `DS_INNER_RC=0`, `DS_END_UTC=16:43:55Z`; `qemu-img check` без ошибок; образ-основа
  `56c6af44…` до и после не изменён; сеть только `lo`.
- Логи (приватно): `A.log` `479de716…`, `vm-serial.log` `234429ed…`,
  `IMAGE-CHECK.log` `55ab482c…`, `SHUTDOWN.json` `b766c513…`; в отчёт не публикуются.

## Первые сбои и локальные замечания

- Продуктовых сбоев нет. Первые два запуска A на хосте завершились на проверке
  формата `TASK_SHA256`: локально был передан 63-символьный хеш вместо 64-символьного.
  После передачи полного `047074f8…b54b1` A прошёл; код, настройки хоста и входы не
  менялись. В гостевом прогоне сбоев нет.

## Границы

Только автономная Ubuntu 24.04 VM без сети (`lo`, `-nic none`); поведение helper
проверялось в гостевой VM. На хосте — только Git, чтение метаданных места хранения,
сверка SHA, подготовка входов, управление VM и публикация. Настройки хоста,
подключения дисков, старые образы, рабочий шлюз, подписки, сервисы и Android не
изменялись. Гостевые проверки используют tmpfs гостя и синтетический UUID; реальные
разделы/UUID в гость не переносились. Сборка, CI, доступ к шлюзу, перезапуск,
установка и изменение подписок исключены. `HOST_SUDO=SKIPPED`, `APPLY=SKIPPED`,
`CI=NOT_RUN`, `LIVE_GATEWAY=NOT_RUN`, `PHONE=NOT_RUN`, `update_started=false`.
Свои временные каталоги VM и подготовки удалены после проверки путей и переноса
отчёта; рабочие данные и копии пользователя сохранены.

## Вывод

`PIN=PASS`, `HOST_LAYOUT=PASS`, `SYNC=PASS`, `PATHS=PASS`, `ENV=PASS`, `WORK=PASS`,
`REFUSALS=10/10`, `RECOVERY=PASS`, `SOURCE_CHECK=PASS`, `SHUTDOWN=PASS`,
**`OVERALL=PASS`**; `CI=NOT_RUN`. Настройка ThinkCentre Data принята: кэш, временные
файлы, рабочие каталоги и входы XGW направлены на Data; прежние пути сохранены.
