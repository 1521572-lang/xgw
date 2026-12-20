# ThinkCentre · P1 · Повторная репетиция выпуска Linux на принятом тулчейне

Повторная репетиция процесса публикации Linux-архива XGW выполнена на кандидате
`30bff0adb238e87b833bdc267fc7cb5741235d5e` (родитель
`01eedbbf28056f2e6c3bdc7e493a6dd7680e3f6f`). Новый workflow запрашивает закреплённые
версии принятой сборки из штатных репозиториев Ubuntu (`gcc-13` `13.3.0-6ubuntu2~24.04.2`;
`libc6`, `libc6-dev`, `libc-bin` `2.39-0ubuntu8.13`), сверяет фактические `/usr/bin/cc` и
версии пакетов до сборки. Обе независимые сборки на GitHub runner совпали между собой и
**побайтово совпали с принятым архивом** `ae5c6b30…` размером 2 210 773 байта.
Аттестация SLSA выпущена и проверена онлайн и в офлайн-госте; негативные проверки
отклонены с ожидаемыми кодами. Результат готов к отдельному решению владельца о выпуске;
тег, релиз, установка XGW и изменение шлюза не выполнялись.

| Поле | Значение |
| --- | --- |
| ID | `p1-linux-release-toolchain-2026-12-20` |
| Отчёт первой репетиции | `a55b025eedc50cb5c432958614f19749b66929f8`; файл `docs/reports/2026-12-20T1432Z_p1-linux-release-rehearsal.md`, SHA-256 `b511111fea5e04ae2fed82b3c63b93ebcc299461736b43b089a99cc496278aa0` |
| SHA ТЗ (коммит публикации карточки) | `ddbaab41b7b9e27037674cc56fb0b0cf5da531c8` |
| Исходное ТЗ | `5851aafa451aaf27d08e15afd2fec2516dc158fe` |
| Кандидат R2 | `30bff0adb238e87b833bdc267fc7cb5741235d5e` |
| Родитель кандидата | `01eedbbf28056f2e6c3bdc7e493a6dd7680e3f6f` |
| `main` и `integration/proton-ui-20261211` | `2ecf02f594cc5dfc3e2a24b377324ab8badc6869` (не менялись) |
| Принятый коммит и архив | `b5cbbdeb23fe5cd235e762f4cafbd4bc3278fbb1`; SHA-256 `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236`, 2 210 773 байта |
| Бандл | `docs/handoff/artifacts/xgw-p1-linux-release-toolchain.bundle`, SHA-256 `0defae98e6baf80f648c8755a0365b7f0d15135b2af69a7940e050fa253974ea` |
| `candidate.tar` | SHA-256 `e664a2eafec9d50f5c882b43b022ee7794de881835997f8252117470da2b76a8` |
| Тестовый ref | `refs/heads/test/xgw-release-provenance-r2-20261220` → `30bff0ad…` |
| GitHub Actions | run **50640170385**, attempt **1**, workflow `XGW Linux release provenance`, https://github.com/1521572-lang/xgw/actions/runs/50640170385 |
| Время UTC | 2026-12-20T14:53Z — 15:00Z; публикация отчёта 15:04Z |
| Режим | обычный пользователь, временный каталог; установка и изменение шлюза не выполнялись |

| Фаза | Итог |
| --- | --- |
| `PIN` | **PASS** |
| `TARGET_HEADS` | **PASS** — `main` и `integration/proton-ui-20261211` = `2ecf02f5…` |
| `TREE` | **PASS** — 710/710, `added/removed/changed` пусты; у `main` 0/5, у принятого архива 0/24 |
| `TOOLCHAIN` | **PASS** — закреплённые версии найдены в штатных источниках, установлены и сверены до сборки |
| `BUILD` | **PASS** — задание `build` завершено успешно |
| `REPRODUCIBLE` | **PASS** — две сборки совпали, обе `.sha256` проверены, `cmp` успешен |
| `CHECKSUM` | **PASS** — скачанный архив совпал со своей `.sha256` и со сводкой сборки |
| `ACCEPTED_ARCHIVE` | **MATCH** — SHA-256 `ae5c6b30…`, 2 210 773 байта; байты совпали с принятым архивом |
| `ATTEST` | **PASS** — задание `attest` завершено успешно, аттестация загружена |
| `ONLINE` | **PASS** — происхождение подтверждено онлайн, код 0 |
| `OFFLINE` | **PASS** — положительная проверка в офлайн-госте, код 0 |
| `OFFLINE_NETNS` | **PASS** — в госте только `lo`, нет маршрута по умолчанию, внешний TCP недоступен |
| `CHANGED_ARCHIVE` | **PASS** — копия с добавленным байтом отклонена, код 1 |
| `WRONG_COMMIT` | **PASS** — родительский SHA отклонён, код 1 |
| `WRONG_REF` | **PASS** — `refs/tags/v0.2.0` отклонён, код 1 |
| `FINAL_POSITIVE` | **PASS** — повторная положительная проверка после отказов, код 0 |
| `SHUTDOWN` | **PASS** — штатное выключение, QEMU rc 0, `qemu-img check` без ошибок |
| `APPLY` | **SKIPPED** — установка не выполнялась, тег и релиз не создавались |

## A. Закрепление, TREE и целевые ветки (`PIN`, `TARGET_HEADS`, `TREE`)

Коммит карточки `ddbaab41…` скачан из `origin`; его предками подтверждены оба отчёта
(`76861ca9…`, `a55b025e…`), исходное ТЗ `5851aafa…` и зафиксированное слияние в плане
`8817f3e0…`. Карточка и бандл последний раз изменены именно этим коммитом. Бандл извлечён
из коммита, его SHA-256 совпал с `0defae98…`; `git bundle verify` успешен, `list-heads`
даёт `30bff0ad… refs/heads/codex/linux-release-toolchain-20261220`. После fetch из бандла
`FETCH_HEAD` равен кандидату, родитель — `01eedbbf…`, а `git diff --name-only` между
родителем и кандидатом содержит только `.github/workflows/linux-release-provenance.yml`.
`candidate.tar` создан с `tar.umask=0002`, его SHA-256 совпал с `e664a2ea…`.

`release_integration_preflight.py` на отдельном дереве кандидата вернул `ok=true`:
`release_inputs` — 710/710, списки `added`, `removed`, `changed` пусты; для `main`
(`2ecf02…`) `target_only=0`, `candidate_only=5`; для принятой истории
`accepted_history` — `target_only=0`, `candidate_only=24`. Собственных коммитов у
закреплённого `main` нет.

| Проверка | Результат |
| --- | --- |
| `git ls-remote --heads origin refs/heads/main refs/heads/integration/proton-ui-20261211` | обе ветки = `2ecf02f5…` (`TARGET_HEADS=PASS`) |
| `git ls-remote --tags origin refs/tags/v0.2.0` | пусто |
| `gh release list --repo 1521572-lang/xgw` | пусто |
| Тестовый ref до публикации | отсутствовал |

## B. Тулчейн, сборка и аттестация (`TOOLCHAIN`, `BUILD`, `REPRODUCIBLE`, `CHECKSUM`, `ATTEST`)

Тестовый ref создан push-ом `--force-with-lease` из кандидата:
`refs/heads/test/xgw-release-provenance-r2-20261220` = `30bff0ad…`. Workflow
`XGW Linux release provenance` запустился на `push`; найден один запуск:
run **50640170385**, attempt **1**, `event=push`, `headSha=30bff0ad…`,
`headBranch=test/xgw-release-provenance-r2-20261220`, `path=.github/workflows/linux-release-provenance.yml`.
Запуск завершён `success`: `build` — `success` (14:53:45Z — 14:54:46Z), `attest` —
`success` (14:54:49Z — 14:55:08Z); повторных попыток не было.

### Установка и проверка тулчейна

В шаге установки использованы штатные источники APT runner (`apt-get update` без
добавления или замены источников). Краткий вывод `apt-cache policy gcc-13 libc6 libc6-dev
libc-bin` до установки:

| Пакет | Установлено до | Кандидат | Результат после установки |
| --- | --- | --- | --- |
| `gcc-13` | `13.3.0-6ubuntu2~24.04.1` | `13.3.0-6ubuntu2~24.04.2` | `13.3.0-6ubuntu2~24.04.2` |
| `libc6` | `2.39-0ubuntu8.12` | `2.39-0ubuntu8.13` | `2.39-0ubuntu8.13` |
| `libc6-dev` | `2.39-0ubuntu8.12` | `2.39-0ubuntu8.13` | `2.39-0ubuntu8.13` |
| `libc-bin` | `2.39-0ubuntu8.12` | `2.39-0ubuntu8.13` | `2.39-0ubuntu8.13` |

Кандидаты присутствовали в `noble-updates`/`noble-security`; шаг установки завершился
успешно (код 0). Отдельный шаг проверки установленного тулчейна прошёл: `/usr/bin/cc`
сообщил `cc (Ubuntu 13.3.0-6ubuntu2~24.04.2) 13.3.0`, `dpkg-query` подтвердил
`gcc-13=13.3.0-6ubuntu2~24.04.2` и `libc6=libc6-dev=libc-bin=2.39-0ubuntu8.13`. То есть
`TOOLCHAIN=PASS`; `BLOCKED_PACKAGE` и `BLOCKED_DEPENDENCIES` не возникали. Остальные
инструменты сборки: Ubuntu 24.04, `x86_64`, Python 3.12.3, GNU ld 2.42, gcc
`4:13.2.0-7ubuntu1`, make `4.3-4.1build2`, pkg-config `1.8.1-2build1`, liblua5.4-dev
`5.4.6-3build2`, libnetfilter-queue-dev `1.0.5-4build1`, libnfnetlink-dev `1.0.2-2build1`,
libmnl-dev `1.0.5-2build1`, libcap-dev `1:2.66-5ubuntu2.4`, zlib1g-dev
`1:1.3.dfsg-3.1ubuntu2.3`.

### Сборка и сверка с принятым архивом

В задании `build` обе независимые сборки (`umask 022` и `umask 077`) завершились успешно;
обе команды `sha256sum --strict -c` выдали `OK`, `cmp` расхождений не нашёл. Итог в сводке
задания: SHA-256 `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236`,
размер 2 210 773 байта. Отдельное побайтовое сравнение скачанного архива с принятым
архивом `ae5c6b30…` (2 210 773 байта) дало полное совпадение: **`ACCEPTED_ARCHIVE=MATCH`**.

Артефакт `xgw-linux-attested-1` скачан через `gh run download`; в нём ровно три файла:

| Файл | Размер | SHA-256 |
| --- | --- | --- |
| `xgw-0.2.0-linux-x86_64-zapret2.tar.gz` | 2 210 773 байта | `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236` |
| `xgw-0.2.0-linux-x86_64-zapret2.tar.gz.sha256` | 104 байта | `9e80aa10e0748b9c0ae8baf34833771c75d44f33d9317b425b16f748846c203c` |
| `xgw-release-provenance.jsonl` | 11 587 байт | `dddc9e7adefd82568ff77e9344b5c1e6b3ede30c9b65ddbf2bcd718d0c76e1e0` |

`sha256sum --strict -c` для скачанного архива — `OK`; `CHECKSUM=PASS`. Аттестация типа
Build Provenance подписана через Public Good Sigstore и загружена в репозиторий (запись
Rekor, log index `4512988631`); аттестован именно архив
`xgw-0.2.0-linux-x86_64-zapret2.tar.gz@sha256:ae5c6b30…`.

### Unit and Qt на push

На тот же push GitHub автоматически запустил workflow `Unit and Qt`: run **50640170399**,
attempt **1**, `success`, `headSha=30bff0ad…`, ветка тестовая. Задание
`Ubuntu 24.04 · Python 3.12` шло 14:53:45Z — 15:00:16Z: **5 287 passed, 96 skipped**
(0 failed), покрытие 88.70 % строк (`44 634/50 322`) и 83.05 % ветвей (`14 320/17 242`).

## C. Проверка происхождения (`ONLINE`, `OFFLINE`, `OFFLINE_NETNS`, отказы)

Штатный GitHub CLI 2.45.0 не содержит команд `attestation`; использован официальный релиз
`gh 2.106.1`, архив которого сверен по SHA-256 с файлом контрольных сумм релиза
(`1bbab1a7006c882dcfb729ea48dd592958b0a681b38da26692018f941955266d`).

| Проверка | Команда/условия | Результат |
| --- | --- | --- |
| `ONLINE` | `verify_release.py <архив> --commit 30bff0ad… --ref refs/heads/test/xgw-release-provenance-r2-20261220` с `gh 2.106.1` | **PASS**, код 0: «Происхождение архива подтверждено…» |
| Доверенные корни | `gh attestation trusted-root --hostname github.com` независимо от архива | получен файл из 2 строк, 39 439 байт, SHA-256 `b751601b8a079b8cbacff365715fa4f4dd769f90aed105cf517debc3903fcd91` |
| `OFFLINE` | одноразовая Ubuntu 24.04 VM без сетевого адаптера, read-only входы, `--bundle xgw-release-provenance.jsonl --trusted-root trusted_root.jsonl` | **PASS**, код 0 |
| `OFFLINE_NETNS` | в госте только `lo`; маршрута по умолчанию нет; попытка внешнего TCP-соединения заблокирована | **PASS** |
| `CHANGED_ARCHIVE` | копия архива с добавленным байтом, исходные коммит/ref/бандл/корни | **PASS** (отказ, код 1): `Error: verifying with issuer "sigstore.dev"` — digest не совпал |
| `WRONG_COMMIT` | `--commit 01eedbbf…` (родитель) вместо кандидата | **PASS** (отказ, код 1): `expected BuildSignerDigest to be 01eedbbf…, got 30bff0ad…` |
| `WRONG_REF` | `--ref refs/tags/v0.2.0` вместо тестового ref | **PASS** (отказ, код 1): `expected SourceRepositoryRef to be refs/tags/v0.2.0, got refs/heads/test/xgw-release-provenance-r2-20261220` |
| `FINAL_POSITIVE` | повтор исходных входов после отказов | **PASS**, код 0 |

В офлайн-гость переданы read-only копия верификатора (SHA-256
`ef8b1203de5d4cc36202cd146e4bc447b266e83341fc6ad8b65edb56da84a49b`, совпадает с
принятым архивом и кандидатом), три файла из артефакта, `trusted_root.jsonl` и
проверенный `gh 2.106.1`. Перед прогоном и после него `sha256sum --strict -c` подтвердил
все семь входных файлов (`INPUT_HASHES_BEFORE=PASS`, `INPUT_HASHES_AFTER=PASS`); входной
диск смонтирован только для чтения (`ro,noatime`). Все проверки выполнены обычным
пользователем `ubuntu`, без сети; выводы CLI и коды возврата сохранены.

### Выключение и целостность (`SHUTDOWN`)

Гость штатно запросил `systemctl poweroff` (`POWEROFF_RC=0`), ядро зафиксировало
`reboot: Power down`; QEMU завершился с кодом 0. Окно VM: 14:57:19Z — 15:00:07Z (2 мин
48 с), проверка в госте — 14:59:40Z — 14:59:55Z. `qemu-img check` оверлея — `No errors
were found` (код 0); SHA-256 принятого базового образа до и после (`b87f0ac5…`) не
изменился, SHA-256 входного диска (`254a85f7…`) также не изменился.

## D. Первая ошибка и границы

| Поле | Значение |
| --- | --- |
| Первая ошибка выполнения | нет |
| `ACCEPTED_ARCHIVE` | `MATCH` — SHA-256 и размер совпали, байты идентичны принятому архиву |
| `TOOLCHAIN` | `PASS` — версии установлены из штатных источников и сверены; сам по себе тулчейн не подменяет побайтовую сверку архива |
| `APPLY` | `SKIPPED` |
| Тег и релиз | не создавались; `refs/tags/v0.2.0` и релизы отсутствуют |
| Тестовый ref | оставлен для проверки происхождения: `refs/heads/test/xgw-release-provenance-r2-20261220` = `30bff0ad…` |
| Границы | аттестация подтверждает тестовый ref и коммит `30bff0ad…`; тег `v0.2.0` и выпуск требуют отдельного решения владельца |

## Итог

Репетиция R2 на принятом тулчейне завершена: **`PIN=PASS`**, **`TARGET_HEADS=PASS`**,
**`TREE=PASS`** (710/710; у `main` 0/5, у принятого архива 0/24), **`TOOLCHAIN=PASS`**,
**`BUILD=PASS`**, **`REPRODUCIBLE=PASS`**, **`CHECKSUM=PASS`**, **`ACCEPTED_ARCHIVE=MATCH`**
(`ae5c6b30…`, 2 210 773 байта), **`ATTEST=PASS`**. Происхождение проверено:
**`ONLINE=PASS`**, **`OFFLINE=PASS`**, **`OFFLINE_NETNS=PASS`**, **`CHANGED_ARCHIVE=PASS`**,
**`WRONG_COMMIT=PASS`**, **`WRONG_REF=PASS`**, **`FINAL_POSITIVE=PASS`**;
**`SHUTDOWN=PASS`**. **`APPLY=SKIPPED`**, тег и релиз не создавались. Архив и аттестация
готовы для отдельного решения владельца о выпуске.

[Карточка ТЗ](https://github.com/1521572-lang/xgw/blob/ddbaab41b7b9e27037674cc56fb0b0cf5da531c8/docs/handoff/P1-LINUX-RELEASE-TOOLCHAIN-THINKCENTRE-2026-12-20.md) ·
[Отчёт первой репетиции `a55b025e`](https://github.com/1521572-lang/xgw/blob/a55b025eedc50cb5c432958614f19749b66929f8/docs/reports/2026-12-20T1432Z_p1-linux-release-rehearsal.md) ·
[Кандидат `30bff0ad`](https://github.com/1521572-lang/xgw/commit/30bff0adb238e87b833bdc267fc7cb5741235d5e) ·
[Родитель `01eedbbf`](https://github.com/1521572-lang/xgw/commit/01eedbbf28056f2e6c3bdc7e493a6dd7680e3f6f) ·
[Run 50640170385](https://github.com/1521572-lang/xgw/actions/runs/50640170385)
