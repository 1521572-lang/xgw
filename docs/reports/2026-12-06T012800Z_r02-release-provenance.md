# ThinkCentre · R-02 · происхождение Linux-архива XGW

Приёмка на Ubuntu 24.04 amd64: GitHub Actions собирает Linux-архив и публикует SLSA
provenance, ThinkCentre сверяет подлинность архива — онлайн, автономно по сохранённому
бандлу и с независимо полученными корнями Sigstore, — и проверяет отказы при подмене файла,
коммита, ref и ожидаемого издателя. Закреплённый кандидат опубликован в ветку приёмки
(сначала родитель, затем кандидат); теги и релизы не создавались. Итоги: **`PIN=PASS`**,
**`CONTRACTS=PASS`** (34 passed за 27.49 с), **`BUILD=PASS`** и **`ATTEST=PASS`** (оба задания
GitHub Actions завершились успешно), **`ONLINE=PASS`**, **`OFFLINE=PASS`** (по локальному
бандлу и независимо полученному trusted root), **`OFFLINE_NETNS=NOT_RUN`** — на хосте закрыт
непривилегированный `unshare --user --map-current-user --net`
(`unshare: write failed /proc/self/uid_map: Operation not permitted`), поэтому пропущена
только проверка изоляции сети. Все отрицательные проверки прошли: **`CHANGED_ARCHIVE=PASS`**
(код отказа 1), **`WRONG_COMMIT=PASS`** (код 1; ожидался `e9cf569b…`, получен
`ec814adc…`), **`WRONG_REF=PASS`** (код 1; ожидался `refs/tags/v0.2.0`, получен ref ветки
приёмки), **`WRONG_PUBLISHER=PASS`** (код 1; издатель не совпал). Финальная положительная
проверка после отказов снова подтвердила происхождение. Первой ошибки нет.

| Поле | Значение |
| --- | --- |
| ID | `p1-r02-release-provenance-2026-12-06-ec814adc` |
| SHA карточки (коммит публикации) | `6b365bd9d8e864279fc3a255ef56dafc02b84bc6` |
| Ветка отчётов | `origin/docs/thinkcentre-updates` = `a04ee76edcee122a4b4d5cb6fcfca3229f76cc97` (на момент закрепления) |
| Кандидат | `ec814adc210d1522c7525e34cd01eddbe77842a6` |
| Родитель | `e9cf569b174446570ef8bb5c32978f49180da46c` |
| Ветка приёмки / GitHub Actions | `refs/heads/test/xgw-release-provenance-20261206` |
| SHA-256 бандла | `670213e47c0f511aa1e47edf8f9c2563c1fb50f3a852589f481a4f2021e7d0d8` — **совпал** |
| SHA-256 итогового архива | `e786015430fe1aaf1fd676c86d0a7d661c373a51d8679aebba59c1f617753d04` |
| Архив | `xgw-0.2.0-linux-x86_64-zapret2.tar.gz`, 2 125 000 байт; `.sha256` проверен |
| GitHub Actions | run **47592908199**, attempt **1**, workflow `XGW Linux release provenance`, https://github.com/1521572-lang/xgw/actions/runs/47592908199 |
| ОС / архитектура | Ubuntu 24.04.5 LTS, amd64 (`x86_64`), Python 3.12.3; pytest 9.1.1 (venv) |
| GitHub CLI | `gh 2.106.1` (официальный релиз, SHA-256 архива CLI сверен); `stock gh 2.45.0` не содержит команд `attestation verify`/`trusted-root` |
| Время UTC | 2026-12-06T01:14Z — 01:28Z |
| Режим | обычный пользователь, временный каталог; установка XGW и изменение шлюза не выполнялись |

| Фаза | Итог |
| --- | --- |
| `PIN` | **PASS** |
| `CONTRACTS` | **PASS** — 34 passed / 0 failed / 0 skipped (27.49 с) |
| `BUILD` | **PASS** — задание `build` завершено успешно |
| `ATTEST` | **PASS** — задание `attest` завершено успешно |
| `ONLINE` | **PASS** — `Происхождение архива подтверждено: refs/heads/test/xgw-release-provenance-20261206 (ec814adc…)` |
| `OFFLINE` | **PASS** — по локальному `xgw-release-provenance.jsonl` и независимо полученному `trusted_root.jsonl` |
| `OFFLINE_NETNS` | **NOT_RUN** — непривилегированный `unshare --user --map-current-user --net` закрыт на хосте |
| `CHANGED_ARCHIVE` | **PASS** — отказ, код 1 (`verifying with issuer "sigstore.dev"` — digest не совпал) |
| `WRONG_COMMIT` | **PASS** — отказ, код 1 (`expected BuildSignerDigest to be e9cf569b…, got ec814adc…`) |
| `WRONG_REF` | **PASS** — отказ, код 1 (`expected SourceRepositoryRef to be refs/tags/v0.2.0,…`) |
| `WRONG_PUBLISHER` | **PASS** — отказ, код 1 (издатель не совпал) |

## A. Закрепление (`PIN`)

| Проверка | Результат |
| --- | --- |
| `git fetch … refs/heads/docs/thinkcentre-updates` и `git show <TASK>:<card>` | **PASS** |
| SHA-256 бандла (`sha256sum --strict -c`) | **совпал** (`670213e4…`) |
| `git cat-file -e ef0ef9da…`, клон `--shared --no-checkout` | **PASS** |
| `git bundle verify` | **PASS** |
| `fetch` из бандла `refs/heads/test/xgw-release-provenance-20261206` | **PASS** |
| Кандидат | `ec814adc…` — **совпал** |
| Родитель кандидата | `e9cf569b…` — **совпал** |
| Отдельное дерево кандидата (`switch --detach`) | **PASS** |

## B. Контракты (`CONTRACTS`)

`PYTHONPATH=<src> pytest -q tests/test_build_release.py tests/test_release_provenance.py`
(обычный пользователь, отдельный `TMPDIR`).

| Показатель | Значение |
| --- | --- |
| Всего тестов | 34 |
| passed | **34** |
| failed / errors / skipped | **0 / 0 / 0** |
| Длительность | 27.49 с |

## C. Сборка и аттестация на GitHub (`BUILD`, `ATTEST`)

| Проверка | Результат |
| --- | --- |
| Публикация родителя и кандидата в ветку приёмки | **PASS** (`git ls-remote` = `ec814adc…`) |
| Теги/релизы | не создавались |
| Запуск workflow `XGW Linux release provenance` | найден, run **47592908199**, attempt **1** |
| Метаданные запуска | `head_sha=ec814adc…`, `head_branch=test/xgw-release-provenance-20261206`, `path=.github/workflows/linux-release-provenance.yml` — **совпали** |
| Общий итог запуска | `completed` / `success` |
| Задание `build` | `completed` / **success** |
| Задание `attest` | `completed` / **success** |
| Артефакт `xgw-linux-attested-1` | скачан: архив, `.sha256`, `xgw-release-provenance.jsonl` |
| `sha256sum --strict -c` | **OK** |
| SHA-256 архива | `e786015430fe1aaf1fd676c86d0a7d661c373a51d8679aebba59c1f617753d04` |

## D. Проверка provenance (`ONLINE`, `OFFLINE`, `OFFLINE_NETNS`, отказы)

| Проверка | Команда | Результат |
| --- | --- | --- |
| `ONLINE` | `verify_release.py <archive> --commit ec814adc… --ref refs/heads/test/…` (через `gh attestation verify`) | **PASS**, код 0 |
| Доверенные корни | `gh attestation trusted-root --hostname github.com` → непустой `trusted_root.jsonl` | **PASS** |
| `OFFLINE` | `verify_release.py … --bundle xgw-release-provenance.jsonl --trusted-root trusted_root.jsonl` | **PASS**, код 0 |
| `OFFLINE_NETNS` | `unshare --user --map-current-user --net -- verify_release.py …` | **NOT_RUN**: `write failed /proc/self/uid_map: Operation not permitted` (непривилегированные user namespaces закрыты на хосте; граница прогона отмечена) |
| `CHANGED_ARCHIVE` | изменённая копия (`+1 байт`), тот же бандл | **PASS** (отказ, код 1) |
| `WRONG_COMMIT` | `--commit e9cf569b…` (родитель) | **PASS** (отказ, код 1) |
| `WRONG_REF` | `--ref refs/tags/v0.2.0` | **PASS** (отказ, код 1) |
| `WRONG_PUBLISHER` | `gh attestation verify … --repo cli/cli` с локальным бандлом | **PASS** (отказ, код 1) |
| Финальная положительная проверка | `verify_release.py … offline` | **PASS**, код 0 |

Причины отказов: для изменённого архива и чужого издателя — несовпадение
digest/identity (`verifying with issuer "sigstore.dev"`); для чужого коммита — ожидаемый
`BuildSignerDigest` не совпал; для чужого ref — ожидаемый `SourceRepositoryRef` не совпал.
Отказы сети, доступа и недоступные команды отрицательными проверками не считались.

## E. Первая ошибка и границы

| Поле | Значение |
| --- | --- |
| Первая ошибка | **нет** (все подтверждающие проверки успешны, отказы — ожидаемые) |
| `BLOCKED` | нет |
| Граница прогона | **`OFFLINE_NETNS=NOT_RUN`** — непривилегированный user namespace на хосте закрыт; автономная проверка при этом выполнена в обычном процессе (`OFFLINE=PASS`) |
| Инструмент | штатный `gh 2.45.0` не содержит нужных команд аттестации; использован официальный `gh 2.106.1` (SHA-256 архива CLI сверен) |
| Приватность | токены и локальные журналы авторизации в отчёт не переносились |

## Итог

Карточка `6b365bd9…` (ветка отчётов на момент закрепления `a04ee76…`), кандидат `ec814adc…`
(родитель `e9cf569b…`, бандл `670213e4…`), опубликованы в ветку приёмки; теги и релизы не
создавались. **`PIN=PASS`**, **`CONTRACTS=PASS`** (34 passed за 27.49 с). GitHub Actions run
**47592908199** (attempt 1): задания **`build`=success** и **`attest`=success**; скачан
артефакт `xgw-linux-attested-1`, SHA-256 архива
`e786015430fe1aaf1fd676c86d0a7d661c373a51d8679aebba59c1f617753d04`, `.sha256` проверен.
**`ONLINE=PASS`**, **`OFFLINE=PASS`** (локальный бандл + независимый trusted root);
**`OFFLINE_NETNS=NOT_RUN`** (непривилегированный netns закрыт на хосте).
**`CHANGED_ARCHIVE`**, **`WRONG_COMMIT`**, **`WRONG_REF`**, **`WRONG_PUBLISHER`** — все
**PASS** с ожидаемыми отказами (код 1), после чего положительная проверка снова подтвердила
происхождение. Первой ошибки нет; установка XGW и изменение шлюза не выполнялись.
