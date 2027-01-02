# ThinkCentre · P1 · A31-P1.3 · Метаданные четырёх архивов sing-box (итог: PASS)

**Итог: PASS** для пяти ранее заблокированных фаз: **GO_TOOL** и четырёх **META**
(1.14.7/1.14.9 × amd64/arm64). Закреплённый Go **1.26.12** принят; все четыре архива
прочитаны проверенным считывателем: `rc=0`, `mismatches=[]`, **go1.26.11**, ревизии
`36c518d8…` (1.14.7) и `45705f2f…` (1.14.9), `below_bulletin_floor`; по пять
`in_range` и `GO-2026-7038` — `outside_range`. Это совпало с прошлой инвентаризацией;
номер версии не доказывает достижимость вызовов на шлюзе. Входы **7/7**, ведомость
`3e1896b2…`; поставка и helper не изменены; `reader.log` пуст (`e3b0c442…`),
`READER_RC=0`. `INVENTORY`, `PROFILES`, `PROFILE_SHAPE`, `PINS` и повторная проверка
поставки — `NOT_RUN` по карточке; `LINT=BLOCKED`; Android отложен и не затрагивался.
VM — 77 с, **SHUTDOWN=PASS**, образ `56c6af44…` не изменён. `HOST_SUDO=SKIPPED`,
`APPLY=SKIPPED`, `LIVE_GATEWAY=NOT_RUN`, `CI=NOT_RUN`, `update_started=false`.

| Поле | Значение |
| --- | --- |
| job_id | `p1-a31-singbox-go-meta-2027-01-02-476af1e2` |
| task_sha / task_sha256 | `8da05bff…` / `11b444c0ceaa2643fc4e1a8454d357e1c9da99ea4132104539c38251e3ee16d3` |
| candidate / parent | `476af1e2…` / `4ebbdae9…` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/thinkcentre-data-storage-20270102` / `5d497570…` |
| runner / reader | `94d32665…` (`docs/handoff/artifacts/thinkcentre_go_meta.py`) / `5457d96a…` |
| docs_head | `3c30bee3acfe656244c9f92e2b7115312b547304` |
| previous_report / task (Data) | `329d8a4f…` (MD `ae5b430a…`, JSON `28cb4db4…`) / `39c9bc2b…` (SHA `047074f8…`, бандл `5d497570…`) |
| scope_report / task | `fcba79f2…` (MD `fd852b17…`, JSON `414c3956…`) / `60660a66…` (SHA `8dea963f…`, бандл `51ae9c41…`) |
| Время | VM `17:11:56–17:13:13Z` (77 с); гость `17:12:39–17:12:51Z` (12 с); `finished_at_utc=2027-01-02T17:16:07Z` |

## A: привязка, входы, ведомость

- **PIN=PASS:** TASK_SHA `8da05bff…` (SHA-256 `11b444c0…16d3`), бандл `5d497570…`,
  candidate `476af1e2…`, parent `4ebbdae9…`, ref; `docs_head` `3c30bee3…`; отчёт/ТЗ
  Data (`329d8a4f`/`39c9bc2b`) и scope (`fcba79f2`/`60660a66`) с контрольными суммами;
  `files` — 2 пути (`AGENTS.md`, `docs/helpers/thinkcentre_data.sh`); runner
  `94d32665…`; `src/xgw` и helpers совпадают с родителем.
- **Входы (7/7, ведомость `3e1896b2…`, 7 строк):**
| Вход | Байт | SHA-256 |
| --- | --- | --- |
| `candidate.tar` | 4208640 | `9b916f6b1f116f720a5b50de73df5a2c5740498bbbc0d58a7dc4d0ce28b7dce9` |
| `thinkcentre_go_meta.py` | 3118 | `94d326654f1be99aa89adc63a25978364c0f31b29eb8e9b201cc8fced80d6b80` |
| `go1.26.12.linux-amd64.tar.gz` | 67114759 | `625e6b3f7170876645a980a9c5813c1bba8b3182ba2d06f002b8dcbb599b9f1f` |
| `sing-box-1.14.7-linux-amd64.tar.gz` | 32006206 | `f75e976ec0159c7d4734708d66247303a3f5c923614aa37c5764bfd82e57b97a` |
| `sing-box-1.14.7-linux-arm64.tar.gz` | 29416390 | `281d1ac13395622b14c79db146403fdae6d16b1eb7ac421dfbc29e55a6e0d54a` |
| `sing-box-1.14.9-linux-amd64.tar.gz` | 32066841 | `24cadd90f6907ea0c5786a7dd61a3bfc1aa6b6fd0c4455fcf8737b57f6018f33` |
| `sing-box-1.14.9-linux-arm64.tar.gz` | 29467651 | `4b5430e10694163a03abe0781213a4e1d9120394c21b65edcd6337d1b3a0d505` |

Содержимое входной ведомости `SHA256SUMS`:

```
9b916f6b1f116f720a5b50de73df5a2c5740498bbbc0d58a7dc4d0ce28b7dce9  candidate.tar
94d326654f1be99aa89adc63a25978364c0f31b29eb8e9b201cc8fced80d6b80  thinkcentre_go_meta.py
625e6b3f7170876645a980a9c5813c1bba8b3182ba2d06f002b8dcbb599b9f1f  go1.26.12.linux-amd64.tar.gz
f75e976ec0159c7d4734708d66247303a3f5c923614aa37c5764bfd82e57b97a  sing-box-1.14.7-linux-amd64.tar.gz
281d1ac13395622b14c79db146403fdae6d16b1eb7ac421dfbc29e55a6e0d54a  sing-box-1.14.7-linux-arm64.tar.gz
24cadd90f6907ea0c5786a7dd61a3bfc1aa6b6fd0c4455fcf8737b57f6018f33  sing-box-1.14.9-linux-amd64.tar.gz
4b5430e10694163a03abe0781213a4e1d9120394c21b65edcd6337d1b3a0d505  sing-box-1.14.9-linux-arm64.tar.gz
```

- Пять архивов взяты из Data-кэша без скачивания; SHA и длины совпали.

## B: GO_TOOL и четыре META

Гость: Ubuntu 24.04 x86_64, обычный пользователь, сеть только `lo`, `-nic none`;
вход `ro`, результат — отдельный `rw`. Go распакован в гостевом временном каталоге;
считыватель запущен с `env -i` и `GOENV=off GOTOOLCHAIN=local GOWORK=off GOPROXY=off
GOSUMDB=off GOTELEMETRY=off GOFLAGS=''`; sing-box не запускался — только чтение
Go BuildInfo (`go version -m -json`) для копии без права исполнения.

- **GO_TOOL=PASS:** `go version go1.26.12 linux/amd64`; архив `625e6b3f…`.
- **META (все rc=0, `mismatches=[]`):**

| Пара | RC | Go | Commit | Примечание |
| --- | --- | --- | --- | --- |
| `META-1.14.7-amd64` | 0 | go1.26.11 | `36c518d82febfc36a2ce65ab5557ab14948e9afa` | below_bulletin_floor; amd64; 5 in_range, 7038 outside_range |
| `META-1.14.7-arm64` | 0 | go1.26.11 | `36c518d82febfc36a2ce65ab5557ab14948e9afa` | below_bulletin_floor; arm64; 5 in_range, 7038 outside_range |
| `META-1.14.9-amd64` | 0 | go1.26.11 | `45705f2fd5aaece9b64ee55802b5ec04e658c6a0` | below_bulletin_floor; amd64; 5 in_range, 7038 outside_range |
| `META-1.14.9-arm64` | 0 | go1.26.11 | `45705f2fd5aaece9b64ee55802b5ec04e658c6a0` | below_bulletin_floor; arm64; 5 in_range, 7038 outside_range |

| Запись | 1.14.7 amd64 | 1.14.7 arm64 | 1.14.9 amd64 | 1.14.9 arm64 |
| --- | --- | --- | --- | --- |
| Запись | 1.14.7 amd64 | 1.14.7 arm64 | 1.14.9 amd64 | 1.14.9 arm64 |
| --- | --- | --- | --- | --- |
| GO-2026-7037 | in_range | in_range | in_range | in_range |
| GO-2026-7038 | outside_range | outside_range | outside_range | outside_range |
| GO-2026-7039 | in_range | in_range | in_range | in_range |
| GO-2026-7049 | in_range | in_range | in_range | in_range |
| GO-2026-7051 | in_range | in_range | in_range | in_range |
| GO-2026-7052 | in_range | in_range | in_range | in_range |

- **READER_RC=0**, `reader.log` пуст (SHA `e3b0c442…`); `metadata.json` содержит
  `GO_TOOL` (`rc=0`, `PASS`) и четыре `META` без расхождений.
- Сверка с прошлой инвентаризацией (`fcba79f2`): все четыре пары — `go1.26.11`,
  ревизии совпали; `GO-2026-7038` относится к ветке 1.27 и потому `outside_range`;
  остальные пять — `in_range`. Достижимость вызовов на шлюзе не проверялась.

## Критерии

| ID | Итог | Наблюдение |
| --- | --- | --- |
| **PIN** | **PASS** | TASK_SHA 8da05bff (sha256 11b444c0…16d3), бандл 5d497570…, candidate 476af1e2, parent 4ebbdae9, ref; docs_head 3c30bee3…; отчёт/ТЗ Data (329d8a4f/39c9bc2b) и scope (fcba79f2/60660a66) с контрольными суммами; 7 входов; 2 пути diff (AGENTS.md, docs/helpers/thinkcentre_data.sh); runner 94d32665…; input manifest 3e1896b2… |
| **GO_TOOL** | **PASS** | go1.26.12.linux-amd64.tar.gz SHA 625e6b3f… совпал; распакованный Go сообщил ровно go version go1.26.12 linux/amd64; metadata.GO_TOOL: rc=0, status=PASS |
| **META_713_AMD64** | **PASS** | META-1.14.7-amd64: rc=0, PASS, mismatches=[]; go1.26.11, commit 36c518d8…, amd64, below_bulletin_floor; 5 in_range (7037/7039/7049/7051/7052), GO-2026-7038 outside_range |
| **META_713_ARM64** | **PASS** | META-1.14.7-arm64: rc=0, PASS, mismatches=[]; go1.26.11, commit 36c518d8…, arm64, below_bulletin_floor; 5 in_range, GO-2026-7038 outside_range |
| **META_719_AMD64** | **PASS** | META-1.14.9-amd64: rc=0, PASS, mismatches=[]; go1.26.11, commit 45705f2f…, amd64, below_bulletin_floor; 5 in_range, GO-2026-7038 outside_range |
| **META_719_ARM64** | **PASS** | META-1.14.9-arm64: rc=0, PASS, mismatches=[]; go1.26.11, commit 45705f2f…, arm64, below_bulletin_floor; 5 in_range, GO-2026-7038 outside_range |
| **PACKAGING** | **PASS** | 7/7 входов совпали по SHA и длине; input manifest 3e1896b2…; candidate.tar 4208640 Б; src/xgw и helpers не изменены относительно родителя; go1.26.12 и 4 архива sing-box взяты из Data-кэша без скачивания |
| **SHUTDOWN** | **PASS** | QEMU_RC=0 (77 с), guest_power_down=true, qemu-img check 0, disk_io_errors 0/0; образ 56c6af44… не изменён; сеть только lo; metadata.json/ summary / SHA256SUMS / SHA256SUMS.sha256 проверены на хосте |
| **SCOPE** | **NOT_RUN** | INVENTORY 23, PROFILES 4, PROFILE_SHAPE, PINS 16 и проверка поставки пропущены по карточке (приняты ранее, fcba79f2); LINT=BLOCKED (ruff отсутствует); Android отложен |

## Результаты, ведомости и SHUTDOWN

- 4 файла результата: `metadata.json` (SHA-256 `256f71b9…`), `summary` (SHA-256
  `d7703ea4…`), `SHA256SUMS` (SHA-256 `af0ae472…`), `SHA256SUMS.sha256` (SHA-256
  `1e97161a…`). Содержимое `SHA256SUMS`:

```
256f71b97aaacd122719ef2a8d069b63d5a6cf70475ef6ee45cb665b34611808  metadata.json
d7703ea461eb9e2980067384b7daa41b7b8ff12f0c23c404e403d96ceb3ef0e9  summary
```

  `SHA256SUMS.sha256`:

```
af0ae472245ae5ca3bd67680e4301876a067c7ff84453812459b51556a3c9167  SHA256SUMS
```

- **SHUTDOWN=PASS:** `QEMU_RC=0` (`ELAPSED_S=77`), `guest_power_down=true`,
  `image_check_exit=0`, `disk_io_errors_before/after=0`, `reasons=[]`;
  `GM_INNER_RC=0`, `GM_END_UTC=17:12:51Z`; `qemu-img check` без ошибок; образ-основа
  `56c6af44…` до и после не изменён; сеть только `lo`.
- `logs.sha256` (SHA-256 `6a7372fa…`):

```
1f21a68383060c9dc4892615ec6e181e4ce5a69ef73c233aeea391701c9b8d9b  A.log
acff72a6af82bcb1654002bf42f78a5d6a6f00e2588ec0055cf39d51995dfcbc  vm-serial.log
8a1ab8aec0e0a3b18b39465f3b3e564af70eb86fb23e876f2e0ebc68baa6a778  IMAGE-CHECK.log
b766c513806e94a79166ff09fd5bb16eddfc043523c8cfabaeea5578ae61b305  SHUTDOWN.json
```

## Первая причина и остаток

- Первых сбоев нет; продуктовых дефектов и расхождений метаданных не обнаружено.
  Остаток по этому блоку — нулевой: GO_TOOL и четыре META закрыты.
- Вне блока: `LINT=BLOCKED` (нужен Ruff); `INVENTORY`, `PROFILES`, `PROFILE_SHAPE`,
  `PINS` и повторная проверка поставки — `NOT_RUN` по карточке (приняты ранее);
  Android отложен решением владельца; сборка APK/телефон остаются открытыми.

## Границы

Только автономная Ubuntu 24.04 VM без сети (`lo`, `-nic none`). На хосте — только
Git, чтение свойств Data, сверка SHA, подготовка входов, управление VM и публикация.
Пять архивов взяты из Data-кэша; загрузок, установок, sudo, CI, смены версий,
обращений к шлюзу/службам/подпискам/устройствам не было. sing-box не запускался,
arm64 не эмулировался, проверки достижимости уязвимостей не выполнялись. Сырые
журналы, архивы и приватные пути не публикуются. Собственный временный каталог
`go-meta-…` удалён после проверки и переноса результатов; рабочие данные и копии
пользователя сохранены.

## Вывод

`PIN=PASS`, `GO_TOOL=PASS`, `META-1.14.7-amd64=PASS`, `META-1.14.7-arm64=PASS`,
`META-1.14.9-amd64=PASS`, `META-1.14.9-arm64=PASS`, `PACKAGING=PASS` (7/7 входов),
`INVENTORY=NOT_RUN`, `PROFILES=NOT_RUN`, `PROFILE_SHAPE=NOT_RUN`, `PINS=NOT_RUN`,
`LINT=BLOCKED`, `SHUTDOWN=PASS`, **`OVERALL=PASS`** для пяти фаз; `CI=NOT_RUN`.
Остаток по A31-P1.3: сборка APK и телефонное испытание — вне этого прохода.
