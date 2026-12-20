# ThinkCentre · P1 · Репетиция выпуска Linux и аттестация

Репетиция существующего процесса публикации Linux-архива XGW в отдельной тестовой ветке
GitHub выполнена на кандидате `01eedbbf28056f2e6c3bdc7e493a6dd7680e3f6f` (родитель
`82d9d88cce875be0eb6984ca442314d9b8c58e61`). Кандидат меняет только
`.github/workflows/linux-release-provenance.yml`: фиксирует окружение сборки, собирает
архив дважды, сверяет обе контрольные суммы и байты сборок и записывает SHA-256 в сводку
задания. Тестовый ref создан, обе сборки совпали между собой, аттестация SLSA выпущена и
проверена онлайн и в офлайн-госте; негативные проверки отклонены с ожидаемыми кодами.
При этом полученный архив **не совпал** с принятым `ae5c6b30…`: изменились `nfqws2` и
`bundle.json` из-за более старого тулчейна runner (cc `~24.04.1`, libc6 `8.12` против
`~24.04.2`, `8.13`). Процесс аттестации исправен; для выпуска нужен совпадающий архив с
аттестацией именно на ref тега либо отдельное решение о тулчейне/приёмке архива. Тег,
релиз, установка XGW и изменение шлюза не выполнялись.

| Поле | Значение |
| --- | --- |
| ID | `p1-linux-release-rehearsal-2026-12-20` |
| SHA ТЗ (коммит публикации карточки) | `5851aafa451aaf27d08e15afd2fec2516dc158fe` |
| Предыдущий отчёт | `76861ca9fc518835eb75722021301736e230f6f5` |
| Кандидат | `01eedbbf28056f2e6c3bdc7e493a6dd7680e3f6f` |
| Родитель кандидата | `82d9d88cce875be0eb6984ca442314d9b8c58e61` |
| `main` и `integration/proton-ui-20261211` | `2ecf02f594cc5dfc3e2a24b377324ab8badc6869` (не менялись) |
| Принятый Linux-архив | `b5cbbdeb23fe5cd235e762f4cafbd4bc3278fbb1`, SHA-256 `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236`, 2 210 773 байта |
| Бандл | `docs/handoff/artifacts/xgw-p1-linux-release-rehearsal.bundle`, SHA-256 `c35291e283f462fce31ea0a9169a61e92c5d593121a13cd54dac94a00c974b06` |
| `candidate.tar` | SHA-256 `c3125ac930905ace72daf7d4cf8dcb4ead10f6612209126400cf18a9b7956a2a` |
| Тестовый ref | `refs/heads/test/xgw-release-provenance-20261220` → `01eedbbf…` |
| GitHub Actions | run **50636556533**, attempt **1**, workflow `XGW Linux release provenance`, https://github.com/1521572-lang/xgw/actions/runs/50636556533 |
| Время UTC | 2026-12-20T14:19Z — 14:28Z; публикация отчёта 14:32Z |
| Режим | обычный пользователь, временный каталог; установка и изменение шлюза не выполнялись |

| Фаза | Итог |
| --- | --- |
| `PIN` | **PASS** |
| `TARGET_HEADS` | **PASS** — `main` и `integration/proton-ui-20261211` указывают на `2ecf02f5…` |
| `TREE` | **PASS** — 710/710 входов, `added/removed/changed` пусты; у `main` нет собственных коммитов |
| `BUILD` | **PASS** — задание `build` завершено успешно |
| `REPRODUCIBLE` | **PASS** — две сборки совпали, обе `.sha256` проверены, `cmp` успешен |
| `ATTEST` | **PASS** — задание `attest` завершено успешно, аттестация загружена |
| `CHECKSUM` | **PASS** — скачанный архив совпал со своей `.sha256` и со сводкой сборки |
| `ACCEPTED_ARCHIVE` | **MISMATCH** — `d4beccf5…`, 2 210 770 байт против `ae5c6b30…`, 2 210 773 байта |
| `ONLINE` | **PASS** — происхождение подтверждено онлайн, код 0 |
| `OFFLINE` | **PASS** — положительная проверка в офлайн-госте, код 0 |
| `OFFLINE_NETNS` | **PASS** — в госте только `lo`, нет маршрута по умолчанию, внешний TCP недоступен |
| `CHANGED_ARCHIVE` | **PASS** — копия с добавленным байтом отклонена, код 1 |
| `WRONG_COMMIT` | **PASS** — родительский SHA отклонён, код 1 |
| `WRONG_REF` | **PASS** — `refs/tags/v0.2.0` отклонён, код 1 |
| `FINAL_POSITIVE` | **PASS** — повторная положительная проверка после отказов, код 0 |
| `SHUTDOWN` | **PASS** — штатное выключение, QEMU rc 0, `qemu-img check` без ошибок |
| `APPLY` | **SKIPPED** — установка не выполнялась, тег и релиз не создавались |

## A. Закрепление и целевые ветки (`PIN`, `TARGET_HEADS`, `TREE`)

Коммит карточки `5851aafa…` скачан из `origin`; его предками подтверждены предыдущий отчёт
`76861ca9…` и зафиксированное слияние в плане `8817f3e0…`. Карточка и бандл последний раз
изменены именно этим коммитом. Бандл извлечён из коммита, его SHA-256 совпал с
`c35291e2…`; `git bundle verify` успешен, `list-heads` даёт
`01eedbbf… refs/heads/codex/linux-release-rehearsal-20261220`. После fetch из бандла
`FETCH_HEAD` равен кандидату, родитель кандидата — `82d9d88c…`, а `git diff --name-only`
между родителем и кандидатом содержит только `.github/workflows/linux-release-provenance.yml`.
`candidate.tar` создан с `tar.umask=0002`, его SHA-256 совпал с `c3125ac9…`.

`release_integration_preflight.py` на отдельном дереве кандидата вернул `ok=true`:
`release_inputs` — 710/710, списки `added`, `removed`, `changed` пусты;
для `main` (`2ecf02…`) `target_only=0`, `candidate_only=4` — собственных коммитов у
закреплённого `main` нет. Для принятой истории `accepted_history` — `candidate_only=23`,
`target_only=0`.

| Проверка | Результат |
| --- | --- |
| `git ls-remote --heads origin refs/heads/main refs/heads/integration/proton-ui-20261211` | обе ветки = `2ecf02f5…` (`TARGET_HEADS=PASS`) |
| `git ls-remote --tags origin refs/tags/v0.2.0` | пусто |
| `gh release list --repo 1521572-lang/xgw` | пусто |
| Тестовый ref до публикации | отсутствовал |

## B. Сборка и аттестация на GitHub (`BUILD`, `REPRODUCIBLE`, `ATTEST`, `CHECKSUM`)

Тестовый ref отсутствовал, поэтому создан push-ом `--force-with-lease` из кандидата:
`refs/heads/test/xgw-release-provenance-20261220` = `01eedbbf…`. Workflow
`XGW Linux release provenance` запустился на `push`; найден один запуск:
run **50636556533**, attempt **1**, `event=push`, `headSha=01eedbbf…`,
`headBranch=test/xgw-release-provenance-20261220`, `path=.github/workflows/linux-release-provenance.yml`.
Запуск завершён `success`: `build` — `success` (14:19:37Z — 14:20:24Z), `attest` — `success`
(14:20:27Z — 14:20:33Z); повторных попыток не было.

Окружение сборки из сводки: Ubuntu 24.04, `x86_64`, Python 3.12.3, `cc (Ubuntu
13.3.0-6ubuntu2~24.04.1) 13.3.0`, GNU ld 2.42, gcc `4:13.2.0-7ubuntu1`,
libc6/libc6-dev `2.39-0ubuntu8.12`, libcap-dev `1:2.66-5ubuntu2.4`,
liblua5.4-dev `5.4.6-3build2`, libmnl-dev `1.0.5-2build1`,
libnetfilter-queue-dev `1.0.5-4build1`, libnfnetlink-dev `1.0.2-2build1`,
make `4.3-4.1build2`, pkg-config `1.8.1-2build1`, zlib1g-dev `1:1.3.dfsg-3.1ubuntu2.3`.

В задании `build` обе независимые сборки (`umask 022` и `umask 077`) завершились успешно;
обе команды `sha256sum --strict -c` выдали `OK`, `cmp` расхождений не нашёл. Итог в сводке
задания: SHA-256 `d4beccf5a697850d7cbe33f11e8cb2d1eda2f99823bf02c84a36156e4b5321bd`,
размер 2 210 770 байт.

Артефакт `xgw-linux-attested-1` скачан через `gh run download`; в нём ровно три файла:

| Файл | Размер | SHA-256 |
| --- | --- | --- |
| `xgw-0.2.0-linux-x86_64-zapret2.tar.gz` | 2 210 770 байт | `d4beccf5a697850d7cbe33f11e8cb2d1eda2f99823bf02c84a36156e4b5321bd` |
| `xgw-0.2.0-linux-x86_64-zapret2.tar.gz.sha256` | 104 байта | `d795032397b46d1e43a3a8412075b6d084d5bc7fb914f133c714fc23abe1b7f3` |
| `xgw-release-provenance.jsonl` | 11 695 байт | `30e6391d8f52ec2efef66cd57b1816d2cccda3d7ae384831f1b05a6c605d4ce7` |

`sha256sum --strict -c` для скачанного архива — `OK`; `CHECKSUM=PASS`. Аттестация типа
Build Provenance подписана через Public Good Sigstore и загружена в репозиторий (запись
Rekor, log index `4512344823`).

### Сравнение с принятым архивом (`ACCEPTED_ARCHIVE=MISMATCH`)

Список элементов архива совпал: 766 элементов, в том числе 725 файлов. Приватное
побайтовое сравнение с принятым архивом `ae5c6b30…` (2 210 773 байта) выявило ровно два
изменённых файла:

- `xgw/zapret2/1.0.9/nfqws2` — 242 200 байт; SHA-256 принятого
  `446674549919979c296f6cc6dbb513c810b93442399d4817820672bfb624ad1d`, полученного
  `5e05de8db6547f1208bbbb9ddf7a2d0a7ef27e0cfbdcf6205961867fce0fb857`;
- `xgw/zapret2/1.0.9/bundle.json` — 2 455 байт; записаны `cc` `~24.04.1` и libc6 `8.12`
  вместо `~24.04.2` и `8.13`, а также обновлён хеш `nfqws2`.

Расхождение согласуется с дрейфом тулчейна GitHub runner: у принятого архива закреплены
`cc (Ubuntu 13.3.0-6ubuntu2~24.04.2)` и libc6 `2.39-0ubuntu8.13`. Архив воспроизводим на
самом runner (две сборки совпали), но не совпадает с принятым. Проверка происхождения
полученного архива продолжена и выполнена успешно (раздел C). Для выпуска требуется
совпадающий архив с аттестацией именно на ref тега и отдельное решение владельца.

### Unit and Qt на push

На тот же push GitHub автоматически запустил workflow `Unit and Qt`: run **50636556529**,
attempt **1**, `success`, `headSha=01eedbbf…`, ветка тестовая. Задание
`Ubuntu 24.04 · Python 3.12` шло 14:19:37Z — 14:25:24Z: **5 287 passed, 96 skipped**
(0 failed), покрытие 88.70 % строк (`44 634/50 322`) и 83.05 % ветвей (`14 320/17 242`).

## C. Проверка происхождения (`ONLINE`, `OFFLINE`, `OFFLINE_NETNS`, отказы)

Штатный GitHub CLI 2.45.0 не содержит команд `attestation`; использован официальный релиз
`gh 2.106.1`, архив которого сверен по SHA-256 с файлом контрольных сумм релиза
(`1bbab1a7006c882dcfb729ea48dd592958b0a681b38da26692018f941955266d`).

| Проверка | Команда/условия | Результат |
| --- | --- | --- |
| `ONLINE` | `verify_release.py <архив> --commit 01eedbbf… --ref refs/heads/test/xgw-release-provenance-20261220` с `gh 2.106.1` | **PASS**, код 0: «Происхождение архива подтверждено…» |
| Доверенные корни | `gh attestation trusted-root --hostname github.com` независимо от архива | получен файл из 2 строк, 39 439 байт, SHA-256 `b751601b8a079b8cbacff365715fa4f4dd769f90aed105cf517debc3903fcd91` |
| `OFFLINE` | одноразовая Ubuntu 24.04 VM без сетевого адаптера, read-only входы, `--bundle xgw-release-provenance.jsonl --trusted-root trusted_root.jsonl` | **PASS**, код 0 |
| `OFFLINE_NETNS` | в госте только `lo`; маршрута по умолчанию нет; попытка внешнего TCP-соединения заблокирована | **PASS** |
| `CHANGED_ARCHIVE` | копия архива с добавленным байтом, исходные коммит/ref/бандл/корни | **PASS** (отказ, код 1): `Error: verifying with issuer "sigstore.dev"` — digest не совпал |
| `WRONG_COMMIT` | `--commit 82d9d88c…` (родитель) вместо кандидата | **PASS** (отказ, код 1): `expected BuildSignerDigest to be 82d9d88c…, got 01eedbbf…` |
| `WRONG_REF` | `--ref refs/tags/v0.2.0` вместо тестового ref | **PASS** (отказ, код 1): `expected SourceRepositoryRef to be refs/tags/v0.2.0, got refs/heads/test/xgw-release-provenance-20261220` |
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
`reboot: Power down`; QEMU завершился с кодом 0. Окно VM: 14:25:25Z — 14:27:50Z (2 мин
25 с), сама проверка в госте — 14:27:27Z — 14:27:39Z. `qemu-img check` оверлея — `No
errors were found` (код 0); SHA-256 принятого базового образа до и после (`b87f0ac5…`)
не изменился, SHA-256 входного диска также не изменился.

## D. Первая ошибка и границы

| Поле | Значение |
| --- | --- |
| Первая ошибка выполнения | нет; расхождение архива — результат репетиции, а не сбой процесса |
| `ACCEPTED_ARCHIVE` | `MISMATCH` — см. раздел B |
| `APPLY` | `SKIPPED` |
| Тег и релиз | не создавались; `refs/tags/v0.2.0` и релизы отсутствуют |
| Тестовый ref | оставлен для проверки происхождения: `refs/heads/test/xgw-release-provenance-20261220` = `01eedbbf…` |
| Границы | аттестация подтверждает именно тестовый ref и коммит `01eedbbf…`; тег `v0.2.0` и выпуск требуют отдельного этапа |

## Итог

Репетиция опубликована в тестовую ветку: **`PIN=PASS`**, **`TARGET_HEADS=PASS`**,
**`TREE=PASS`** (710/710), **`BUILD=PASS`**, **`REPRODUCIBLE=PASS`**, **`ATTEST=PASS`**,
**`CHECKSUM=PASS`**. Обе сборки на runner дали одинаковый архив `d4beccf5…` (2 210 770
байт); он **не совпал** с принятым `ae5c6b30…` (2 210 773 байта) — изменены
`xgw/zapret2/1.0.9/nfqws2` и `xgw/zapret2/1.0.9/bundle.json` при более старом тулчейне
runner (`cc ~24.04.1`, libc6 `8.12`). Проверка происхождения исправна: **`ONLINE=PASS`**,
**`OFFLINE=PASS`**, **`OFFLINE_NETNS=PASS`**, **`CHANGED_ARCHIVE=PASS`**,
**`WRONG_COMMIT=PASS`**, **`WRONG_REF=PASS`**, **`FINAL_POSITIVE=PASS`**;
**`SHUTDOWN=PASS`**. **`APPLY=SKIPPED`**, тег и релиз не создавались. Процесс готов к
аттестации; для выпуска нужен совпадающий с принятым архив, аттестованный на ref тега, и
отдельное решение владельца о тулчейне или приёмке нового архива.

[Карточка ТЗ](https://github.com/1521572-lang/xgw/blob/5851aafa451aaf27d08e15afd2fec2516dc158fe/docs/handoff/P1-LINUX-RELEASE-REHEARSAL-THINKCENTRE-2026-12-20.md) ·
[Кандидат `01eedbbf`](https://github.com/1521572-lang/xgw/commit/01eedbbf28056f2e6c3bdc7e493a6dd7680e3f6f) ·
[Родитель `82d9d88c`](https://github.com/1521572-lang/xgw/commit/82d9d88cce875be0eb6984ca442314d9b8c58e61) ·
[Предыдущий отчёт `76861ca9`](https://github.com/1521572-lang/xgw/blob/76861ca9fc518835eb75722021301736e230f6f5/docs/reports/2026-12-20T0835Z_p1-release-integration-preflight-r2.md) ·
[Run 50636556533](https://github.com/1521572-lang/xgw/actions/runs/50636556533)
