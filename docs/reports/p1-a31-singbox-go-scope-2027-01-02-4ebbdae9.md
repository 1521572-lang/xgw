# ThinkCentre · P1 · sing-box · Диапазоны версий Go и проверка профилей XGW (итог: BLOCKED)

**Итог: BLOCKED.** Независимые проверки прошли: **INVENTORY 23/23** (включая 8 новых),
**PROFILES 4/4**, **PINS 16/16**, **PROFILE_SHAPE=0**, **43 уникальных случая** без
отказов и пропусков; поставка **710 файлов** не изменилась (`97049210…`). Но обязательная
фаза чтения метаданных четырёх архивов заблокирована отсутствием входов: на хосте нет
`go1.26.12.linux-amd64.tar.gz` и четырёх архивов sing-box 1.14.7/1.14.9 × amd64/arm64
(INPUTS 2/7). Поэтому **GO_TOOL=BLOCKED**, **META=BLOCKED** для всех четырёх пар,
**LINT=BLOCKED** (`ruff` отсутствует); PASS для этого блока требует четырёх проверенных
архивов. `CI=NOT_RUN`.

| Поле | Значение |
| --- | --- |
| job_id | `p1-a31-singbox-go-scope-2027-01-02-4ebbdae9` |
| task_sha / task_sha256 | `60660a66…` / `8dea963fd3b8deb90546d2d2c11c114ac40a163dcfa954a540a3ef0a79ab4eec` |
| candidate / parent / android | `4ebbdae9…` / `5c093d72…` / `7e48111c…` |
| merge / orig / base / target / sub / old | `07a47c3b…` / `6cd6d8fa…` / `8bc9b21a…` / `30bff0ad…` / `58b32813…` / `cf36f302…` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/a31-singbox-go-scope-20270102` / `51ae9c41…` |
| docs_head | `316c52310828b536e8a1c71dd9f7c5365e212892` |
| previous_report / task | `fce6c778…` (MD `1d3e6b57…`, JSON `143836e4…`) / `aceeb6f6…` (SHA `a4fcad7b…`, бандл `e8eb7d10…`) |
| Go inventory / task | `65b54bfd…` (MD `544482f3…`, JSON — отсутствует, null; бандл `c10b8541…`) / `fb2b88c1…` |
| Reviewed handoff / task | `9cde32f3…` (MD `d8411734…`, JSON — отсутствует, null; бандл `8ae53679…`) / `ab03a0c1…` |
| Время | VM `13:54:11–13:56:57Z` (166 с); гость `13:55:57–13:56:47Z` (50 с); `finished_at_utc=2027-01-02T14:00:50Z` |

## Коммиты (полные SHA)

| Роль | Полный SHA |
| --- | --- |
| candidate | `4ebbdae97d16b3d9e2f821bc0bce4b20deb42f3f` |
| parent | `5c093d72bb13ee4ec0e7fbf39b75bfc6ddac4ed6` |
| android | `7e48111c6db91672cbf7bc45e98efbfb5cf418af` |
| merge | `07a47c3ba9c35b79b0ee7b6a6fcc3974d9ef4c26` |
| orig | `6cd6d8fac0125ae696a16a660d57695b785c3c57` |
| base | `8bc9b21a6b4089cb8712f4e84e3675d34babbe4c` |
| target | `30bff0adb238e87b833bdc267fc7cb5741235d5e` |
| sub | `58b3281389036fa42a25a8b5f7aa589df1578e8a` |
| old | `cf36f302f41e354e34f79e7bc19fec073bdd0abf` |
| previous_report | `fce6c7788dd0d94f4147ab9aa1fa2c0cecf6103e` |
| previous_task | `aceeb6f62ea803640548d51adca894d990e254d5` |
| go_report | `65b54bfdf6ba412c7b0ea39782a70c3d9120eb0f` |
| go_task | `fb2b88c19931f6e49a6d7e896b4a0a494c7ecfbd` |
| sb_report | `9cde32f3980b75b3f9ec69232f3d65d6cfa72760` |
| sb_task | `ab03a0c1f0346aa6b27f6a182d75133df7d20efc` |

## A: привязка, входы, ведомости

- **PIN=PASS:** задача `60660a66…` с родителем `fce6c778…`, `task^^`=`316c5231…`,
  `task^^^`=`aceeb6f6…`; бандл `51ae9c41…`; android `7e48111c…`; родители/merge/orig/
  база/цель/sub/old; прежние отчёты/ТЗ/бандлы и Go-инвентаризация/аттестации сверены;
  изменены 2 пути: `docs/helpers/singbox_go_inventory.py`,
  `tests/test_singbox_go_inventory.py`; поставка не изменилась.
- **SOURCES=PASS (41 строка, SHA `f78d131b…`)**, **INPUTS=BLOCKED (7 строк, SHA `1fbaef83…`):**
| Вход | Байт | Ожидаемый SHA-256 | Статус |
| --- | --- | --- | --- |
| `candidate.tar` | 52776960 | `5b5f24a61bac87e3fbeda440ad139babf1b7ff45c6a350a2a1297c5e20c826a7` | MATCH |
| `files` | 72 | `1611c6dbd64c36ad169a592c0455e90ff39da215f59dda304127247f5f41d103` | MATCH |
| `go1.26.12.linux-amd64.tar.gz` | — | `625e6b3f7170876645a980a9c5813c1bba8b3182ba2d06f002b8dcbb599b9f1f` | MISSING |
| `sing-box-1.14.7-linux-amd64.tar.gz` | — | `f75e976ec0159c7d4734708d66247303a3f5c923614aa37c5764bfd82e57b97a` | MISSING |
| `sing-box-1.14.7-linux-arm64.tar.gz` | — | `281d1ac13395622b14c79db146403fdae6d16b1eb7ac421dfbc29e55a6e0d54a` | MISSING |
| `sing-box-1.14.9-linux-amd64.tar.gz` | — | `24cadd90f6907ea0c5786a7dd61a3bfc1aa6b6fd0c4455fcf8737b57f6018f33` | MISSING |
| `sing-box-1.14.9-linux-arm64.tar.gz` | — | `4b5430e10694163a03abe0781213a4e1d9120394c21b65edcd6337d1b3a0d505` | MISSING |
- **ANCESTRY (8 строк, SHA `575e5a8d…`):** parent `0/1`, android `0/159`, merge `0/9`,
  orig `0/150`, base `0/161`, target `0/162`, sub `0/22`, old `0/102`.
- **ENVIRONMENT:** Ubuntu 24.04.5, Python 3.12.3, SQLite 3.45.1, pytest 8.4.2; сеть
  только `lo`, `-nic none`; вход `ro`, результат — отдельный `rw`.

## PAYLOAD

Ведомость поставки — **710 строк**, SHA-256
`9704921034ea9a28fad8a88c66bfdf931887c84c4ad446b2b7a2c2b764b9179e` (209 ядра + 431
интерфейс + 70 zapret2); `source-check` 31/31; совпадает с родителем; изменений в
поставке нет; `android`, `config.py`, README не затронуты.

## C: диапазоны Go и профили

**Бюллетень Go от 8 декабря 2026** (порог: 1.26.12 / 1.27.5). Проверено тестами с
подменами версий (без сети и без запуска Go), 23 случая:

| Запись | Тема | Ветки | Go 1.26.11 |
| --- | --- | --- | --- |
| GO-2026-7037 | Разбор форм, MIME и обратный HTTP-прокси | 26/27 | in_range |
| GO-2026-7038 | Обработка ошибок JSON в ветке Go 1.27 | 27 only | outside_range |
| GO-2026-7039 | Обработка имён полей multipart | 26/27 | in_range |
| GO-2026-7049 | HTTP-клиент с HTTPS-прокси | 26/27 | in_range |
| GO-2026-7051 | Преобразование имён IDNA в HTTP | 26/27 | in_range |
| GO-2026-7052 | Обратный прокси и заголовки после тела ответа | 26/27 | in_range |

- **Go 1.26.11:** 5 записей `in_range` (7037, 7039, 7049, 7051, 7052) и
  `GO-2026-7038` — `outside_range` (только ветка 1.27).
- **Go 1.27.4:** 6 `in_range`; **Go 1.26.12** и **Go 1.27.5:** 0 `in_range`
  (порог достигнут); неподдерживаемая ветка и предрелизы — `unknown`.
- CLI: с `--december-scope` добавляет `december_advisories`, без флага — нет
  (`test_cli_reports_version_scope_only_when_requested`, 2 случая).
- **INVENTORY:** 23/23 passed, 0 skip/fail (8 новых); **PINS:** 16/16
  (attestation 12 + `test_cores` 4); **PROFILES:** 4/4; **UNIQUE:** 43/43.
- **PROFILE_SHAPE (синтетические конфиги в памяти, содержимое не публикуется):**
  - `MAIN`: `LOOPBACK=YES CLASH=YES SECRET=YES INBOUND=socks`;
  - `NEXT`: `LOOPBACK=YES CLASH=YES SECRET=YES INBOUND=mixed`;
  - `PROBE`: `LOOPBACK=YES CLASH=NO SECRET=YES INBOUND=http`;
  - у MAIN и NEXT разные `clash_api` контроллеры/порты; `external_ui`,
    `external_ui_download_url`, `reverse_proxy` отсутствуют во всех трёх.
- **Ограничение:** диапазон версии и наличие настройки в синтетическом профиле не
  доказывают достижимость конкретного вызова на шлюзе.

## D: метаданные четырёх архивов — BLOCKED

- **GO_TOOL — BLOCKED:** нет `go1.26.12.linux-amd64.tar.gz` (SHA `625e6b3f…`).
- **META — BLOCKED:** нет `sing-box-1.14.7-linux-amd64.tar.gz` (`f75e976e…`),
  `1.14.7-linux-arm64.tar.gz` (`281d1ac1…`), `1.14.9-linux-amd64.tar.gz`
  (`24cadd90…`), `1.14.9-linux-arm64.tar.gz` (`4b5430e1…`).
- Справочно по прошлой инвентаризации (повторно не перечитывалось): все четыре архива
  собраны с **go1.26.11**; commit 1.14.7 — `36c518d82febfc36a2ce65ab5557ab14948e9afa`,
  1.14.9 — `45705f2fd5aaece9b64ee55802b5ec04e658c6a0`; Go 1.26.12 SHA `625e6b3f…`.
- Для разблокировки нужны пять файлов (Go 1.26.12 и четыре архива sing-box) в
  `XGW_GO_INPUTS`; после их появления D можно выполнить без изменений кода.

## Критерии

| ID | Итог | Наблюдение |
| --- | --- | --- |
| **PIN** | **PASS** | ТЗ 60660a66, бандл 51ae9c41, родители/merge/orig/база/цель/android/old, прежние отчёты/ТЗ/бандлы (fce6c778/aceeb6f6, Go fb2b88c1, reviewed ab03a0c1) сверены; 41 источник, 7 входов, 2 пути, ancestry 8 строк 575e5a8d… |
| **INPUTS** | **BLOCKED** | Присутствуют 2 из 7 входов (candidate.tar, files); отсутствуют go1.26.12.linux-amd64.tar.gz и четыре архива sing-box 1.14.7/1.14.9 × amd64/arm64; в ведомости 7 строк, missing = null |
| **PAYLOAD** | **PASS** | Ведомость 710 строк, SHA 97049210…; 209 ядра + 431 интерфейс + 70 zapret2; source-check 31/31; поставка не менялась относительно родителя; android/config.py/README не затронуты |
| **INVENTORY** | **PASS** | test_singbox_go_inventory: 23/23 passed, 0 skip/fail (8 новых), включая 23 проверки диапазонов/статусов/CLI с подменами; Go 1.26.11 → 5 in_range, 7038 outside_range; 1.27.4 → 6; 1.26.12/1.27.5 → 0; неизвестные/предрелизы → unknown |
| **PROFILES** | **PASS** | 4/4 passed (0 skip/fail): test_config_has_a_bridge_per_variant_and_nothing_else, test_ports_password_and_secret_survive_a_rebuild, test_prepare_api_switch_drain_and_next_generation, test_singbox_probe_config_mirrors_the_bridge |
| **PROFILE_SHAPE** | **PASS** | MAIN: loopback+Clash+secret+/socks; NEXT: loopback+Clash+secret+/mixed; PROBE: loopback+secret+/http без Clash; контроллеры/порты MAIN и NEXT различаются; external_ui/external_ui_download_url/reverse_proxy отсутствуют во всех трёх; конфиги не публикуются |
| **PINS** | **PASS** | 16/16 passed (test_singbox_attestation 12 + test_cores 4), 0 skip/fail |
| **UNIQUE** | **PASS** | 43 уникальных случая (23 INVENTORY + 4 PROFILES + 16 PINS), 43 passed, 0 failed/skipped; пересечений нет |
| **GO_TOOL** | **BLOCKED** | Нет локального go1.26.12.linux-amd64.tar.gz (SHA 625e6b3f…); чтение метаданных Go и GO_TOOL не выполнялись; установка Go не производилась |
| **META** | **BLOCKED** | Нет четырёх архивов sing-box (f75e976e…/281d1ac1…/24cadd90…/4b5430e1…); META-1.14.7/1.14.9 × amd64/arm64 не выполнялись. Справочно по прошлой инвентаризации: все четыре — go1.26.11, commit 36c518d8… (1.14.7) и 45705f2f… (1.14.9); повторно не подтверждено |
| **LINT** | **BLOCKED** | ruff отсутствует в VM и на хосте; фаза не запускалась |
| **SHUTDOWN** | **PASS** | QEMU_RC=0 (ELAPSED_S=166), guest_power_down=true, qemu-img check 0, disk_io_errors 0/0; образ 56c6af44… не изменён; сеть только lo; SHA256SUMS (4 строки, SHA 2d143c3f…) и SHA256SUMS.sha256 (SHA 40ba87ac…) проверены в VM и на хосте |

## E: результаты и SHUTDOWN

- 6 файлов результата: `logs.sha256`, `payload.sha256`, `phases`, `summary`,
  `SHA256SUMS`, `SHA256SUMS.sha256`; сырые логи/XML оставлены локально.
- `SHA256SUMS` — 4 строки, SHA-256
  `2d143c3fb834f163b3b4bd482e2f64fa43ddb4fe98ee5cabfc3ee1906bf1e4e1`;
  `SHA256SUMS.sha256` — 77 Б, SHA-256
  `40ba87ac70e53dda835dce6b85b56b09e08c443f7cd87617d6730ae5c831bdec`, строка
  `2d143c3fb834f163b3b4bd482e2f64fa43ddb4fe98ee5cabfc3ee1906bf1e4e1  SHA256SUMS`.
- `logs.sha256` покрывает 9 логов/XML: `INVENTORY.log` `a774b3d3…`, `INVENTORY.xml`
  `b2bc0fc6…`, `PINS.log` `b8630de2…`, `PINS.xml` `e271dfe9…`, `PROFILES.log`
  `5e17f7d2…`, `PROFILES.xml` `66cf73f5…`, `PROFILE_SHAPE.log` `d459e093…`,
  `inputs.log` `558158a5…`, `source-check.log` `519a6260…`.
- **SHUTDOWN=PASS:** `QEMU_RC=0` (`ELAPSED_S=166`), `guest_power_down=true`,
  `image_check_exit=0`, `disk_io_errors_before/after=0`, `reasons=[]`;
  `GSC_INNER_RC=0`, `GSC_END_UTC=13:56:47Z`; `qemu-img check` без ошибок; образ-основа
  `56c6af44…` до и после не изменён; сеть только `lo`.

Содержимое `SHA256SUMS`:

```
4f8df9557a68377443213f4d6da4b9f643769d95ff22fd077247c682b6410857  logs.sha256
9704921034ea9a28fad8a88c66bfdf931887c84c4ad446b2b7a2c2b764b9179e  payload.sha256
dd0755606329b324fd27e492ae6d207afcd63a34cfc05f8f3cf338f9a6166a12  phases
80ec2c947a73c3b1935f94d6d6570d52fc33034700f573be7840931fbaabdda0  summary
```

Содержимое `logs.sha256`:

```
a774b3d33573d41d8327b72d5fdccceb9c48c05a4afd1673fb55af31db858917  ./INVENTORY.log
b2bc0fc6956fbc198984236fbf1ebef903d3192b3f888e8bc3d21d314316ca52  ./INVENTORY.xml
b8630de2fdcfceab045255e256602e2fa00f1229a5ad01bb91261bc0dcb9b237  ./PINS.log
e271dfe95e6b78c4049c90e2fa34db1b5d600e38a31b037543f5c75aedb5d408  ./PINS.xml
5e17f7d29002e6d1f8092eafa2d5bc21305563187a1abc518f49b482c1b2a89f  ./PROFILES.log
66cf73f558daec20dcf4c2c5caddbb240e8d09c283a90974fb59019bc9b72982  ./PROFILES.xml
d459e0939ac9394da58569c175ff0cd1bde86b0dbcaa7561cec4aa05703d5edc  ./PROFILE_SHAPE.log
558158a58173886af42e63fb82609c9c15f7188c7f9e52db21de9ca65c19d9c7  ./inputs.log
519a6260b11ea0b65be44e9bf7538f7367f24ada7866ba87581b8622bf72dad4  ./source-check.log
```

## Первые сбои и локальные замечания

- В A закрывающая строка `~~~` попала в локальный скрипт и выполнилась после всех
  проверок; они уже прошли, использован созданный pin; исходники не менялись.
- Локальных архивов Go/sing-box на хосте нет (удалены после прошлой инвентаризации);
  установка Go и скачивание запрещены, поэтому D не выполнялась.
- Синтетические конфиги не публиковались; в отчёт вошли только метки формы.

## Границы

Только автономная Ubuntu 24.04 VM без сети (только `lo`), с синтетическими данными и
подменами; реальные ядра, Go-тулчейн, sing-box, VPN, шлюз и сеть не запускались.
Диапазоны подтверждены по таблице бюллетеня и тестам с подменами; достижимость вызовов
на шлюзе не проверялась. Метаданные четырёх архивов не перечитаны из-за отсутствия
входов. Смена базовой версии, живое окно и установка требуют отдельных решений
владельца. `CI=NOT_RUN`, `DIRECTORY=NOT_RECHECKED`, `prior_directory=TWO_CONFIGURED`,
`OBSERVATION=NOT_RUN`, `READINESS=NOT_RUN`, `HOST_READY=BLOCKED`,
`LIVE_SYSTEMD=NOT_RUN`, `LIVE_FREEPOOL=NOT_RUN`, `LIVE_SINGBOX=NOT_RUN`,
`LIVE_RUSTDESK=NOT_RUN`, `LIVE_YOUTUBE=NOT_RUN`, `DAY_SELECTIVE=NOT_RUN`,
`APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`, `update_started=false`, `install_possible=false`.

## Вывод

`PIN=PASS`, `SOURCES=PASS` (41), `INPUTS=BLOCKED` (2/7; 5 отсутствуют),
`PAYLOAD=PASS` (710; `97049210…`), `INVENTORY=PASS` 23/23, `PROFILES=PASS` 4/4,
`PROFILE_SHAPE=PASS`, `PINS=PASS` 16/16, `UNIQUE=PASS` 43/43, `LINT=BLOCKED`,
`GO_TOOL=BLOCKED`, `META=BLOCKED`, `SHUTDOWN=PASS`, **`OVERALL=BLOCKED`**; `CI=NOT_RUN`.
Независимые проверки диапазонов и синтетических профилей пройдены; для завершения нужны
пять локальных архивов (Go 1.26.12 и четыре sing-box).

## changed_files (2 пути от родителя)

```
docs/helpers/singbox_go_inventory.py
tests/test_singbox_go_inventory.py
```
