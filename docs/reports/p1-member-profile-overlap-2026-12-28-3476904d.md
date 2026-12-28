# ThinkCentre · P1 · Причина применения при объединении перестановки и смены профиля (итог: PASS)

**Итог: PASS — механизм подтверждён на трёх версиях: на историческом `75272266` смена
профиля запасного перезапускает сборку с сохранённым составом и записывает причину
«профиль» вместо «рейтинг» (`rating=0`, ожидаемый отказ); на родителе `68d36d35` срочный
профиль участника объединяется с перестановкой и также даёт `rating=0` и причину «профиль»
(ожидаемый отказ); кандидат `3476904d` сохраняет причину выбора состава в обоих случаях
(`rating=1`), при этом отдельное применение профиля по-прежнему записывает причину
«профиль» (`profile=1` в случае запасного, `profile=0` при объединении участника).**
`PIN=PASS`; `TREE=PASS`; `TARGET_HEADS=MATCH`; `INPUTS=PASS`; `HISTORICAL=PASS` (ожидаемый
отказ); `REPRO=PASS` (ожидаемый отказ); `FOCUS=PASS` 26/26; `SERIES=PASS` 3/3; `CADENCE=PASS`
12/12; `PARENT=PASS` 555/557; `REGRESSION=PASS` 557/559; `COMPARE=PASS` (12/12 пар совпали);
`CONTRACTS=PASS` 358/358; `XRAY=PASS` (26.11.9); `NATIVE=PASS` 5/5 (24 конфигурации);
`READINESS=SKIPPED`; `HOST_READY=BLOCKED`; `APPLY=SKIPPED`; `HOST_SUDO=SKIPPED`;
`install_possible=false`; `OVERALL=PASS`. Кандидат меняет демон и тест, для установки R2 не
предназначен; рабочая система не затрагивалась.

| Поле | Закреплённое / фактическое значение |
| --- | --- |
| ID | `p1-member-profile-overlap-2026-12-28-3476904d` |
| SHA ТЗ / SHA-256 карточки | `81d68be4fc59a4cd1f432c4004aef623315522f0` / `5d100fb107f13e161b61ea338660c6e32951e0dd06392cb978ecce2919e9bd92` |
| Кандидат / родитель | `3476904d6bed9c31e1e2bd440666961ea4370eee` / `68d36d354bc9804d5c9f1c1a5e3da769fde80fe4` |
| Ветка и SHA-256 бандла | `refs/heads/codex/member-profile-overlap-20261228`; `e90ca242551fce2ec1cbd9935e533cdc6462f5c2de2826b2ae4329f8d5d05c38` |
| `candidate.tar` / `parent.tar` / `historical.tar` | `806f5b8d47275dcd393f29d39e7cd590d2e24bb2aa20a1c1b3b8f30a770b8f68` / `bcd2b7ea18b072280f61448c1bcf3a93d768179d6ae269bb7ed19032518dd3e9` / `d3a4c0709467471109bbd7a7208efeb1a5204baa8e69a2da49bb2b93d8534d7b` |
| Отчёт R1 (member-history) / его ТЗ | `43533f4a6eb9bc3fa60f4ef2251bed1cf4b3ae62` / `0ece08466b06e51a03a0023a275d29c17727918f`; MD `d83f8f0d…`, JSON `db46631e…` |
| Отчёт родителя (followup) / JSON | `1496fcab72bb99efb991cbfb8a4a21850d5c2ce4`; JSON `f407a420…`; JUnit `3d6a8668…` |
| TREE / identity | `identity.json` `801e7800…`; `files` `b8bd5899…` (2 файла: `src/xgw/daemon.py`, `tests/test_dualcore.py`); `release-files` = `src/xgw/daemon.py` (`2de88a31…`); `names` 38 (`3ece6640…`); `target...candidate` = `0←77`; `release_changed=[src/xgw/daemon.py]`; `reference_r2` `2adffdd9…` (справочно) |
| Входы (11) | `candidate.tar` `806f5b8d…`, `historical.tar` `d3a4c070…`, `parent.tar` `bcd2b7ea…`, `cadence.json` `f407a420…`, `previous.json` `db46631e…`, `files` `b8bd5899…`, `names` `3ece6640…`, `release-files` `2de88a31…`, `xray` `e87bce58…`, `geoip.dat` `283119b5…`, `geosite.dat` `daaae976…`; `sources.sha256` `1ed7246a…` |
| Время отчёта | `started_at_utc=2026-12-28T17:52:36Z`, `finished_at_utc=2026-12-28T18:32:12Z` |

## Результаты по этапам

| Этап | Итог | RC / длительность | passed / failed / skipped | JUnit / лог |
| --- | --- | --- | --- | --- |
| `PIN` | **PASS** | `RC=0`; 17:52:36–17:52:52Z (16 с) | — | `A.log` `fa278f09…` |
| `TREE` | **PASS** | 2 файла: `src/xgw/daemon.py`, `tests/test_dualcore.py`; дельта поставки — только демон; 38 имён; `0←77`; 710/710 | — | `files` `b8bd5899…`; `release-files` `2de88a31…` |
| `TARGET_HEADS` | **MATCH** | `main` и `integration/proton-ui-20261211` = `30bff0ad…`; ref = `3476904d…` | — | `heads` `635fa6f8…` |
| `INPUTS` | **PASS** | 11 входов; SHA и `cmp` совпали | — | `sources.sha256` `1ed7246a…` |
| `HISTORICAL` | **PASS (ожидаемый отказ)** | `RC=1`; 17:52:59–17:53:06Z (7 с) | 0 / **1** / 0; `[spare]`: `metrics["rating"] == 1` → `0 == 1`; `profile_overlap`: `deferred=false, discarded=true, builds=2, applies=1, urgent=[false], proposals=1, rating=0, profile=1, members_changed=true` | JUnit `61163283…`; лог `33b81f0e…` |
| `REPRO` | **PASS (ожидаемый отказ)** | `RC=1`; 17:53:06–17:53:14Z (8 с) | 0 / **1** / 0; `[member]`: `metrics["rating"] == 1` → `0 == 1`; `profile_overlap`: `deferred=false, discarded=true, builds=2, applies=1, urgent=[true], proposals=1, rating=0, profile=1, members_changed=true` | JUnit `637de7c6…`; лог `0cbcc5c8…` |
| `FOCUS` | **PASS** | `RC=0`; 17:53:14–17:54:01Z (47 с) | **26 / 0 / 0**; planned, urgent, member и все пять проверок расписания; оба кандидатских `profile_overlap` | JUnit `761aa787…`; лог `60ce97af…` |
| `SERIES` | **PASS** | `RC=0`; 17:54:01–17:54:54Z (53 с) | **3 / 0 / 0**; 3/12/36: 8 сборок, 8 применений, 0 отбрасываний, пробы 11/44/132, раунды `[2,2,2,1,1]` | JUnit `fd234622…`; лог `fc76de2e…` |
| `CADENCE` | **PASS** | `RC=0`; 17:54:54–18:01:53Z (419 с) | **12 / 0 / 0**; все 12 — 0 повторов, 0 отбрасываний, 0 неверных путей, 0 `resumed_pending` | JUnit `9d61ee58…`; лог `1645ac61…` |
| `PARENT` | **PASS** | `RC=0`; 18:01:53–18:15:42Z (829 с) | **555 / 0 / 2** из 557; 2 skipped — Xray-тесты `test_fragment.py` | JUnit `bf05ab29…`; лог `4c2450b9…` |
| `REGRESSION` | **PASS** | `RC=0`; 18:15:42–18:29:40Z (838 с) | **557 / 0 / 2** из 559; 557 общих исходов совпали с `PARENT`, 2 новых passed (`[spare]`, `[member]`) | JUnit `895f5256…`; лог `44eb283f…` |
| `COMPARE` | **PASS** | 12 полных пар; применения 124 → 124; все поля совпали с `68d36d35` | — | `pairs.json` `ba3a2351…`; `cadence-check.log` `50250172…` |
| `CONTRACTS` | **PASS** | `RC=0`; 9,1 с | **358 / 0 / 0**; группы 103/92/38/18/53/32/22; 10 mobile; CLI-регрессия | JUnit `1027a904…`; лог `067a13b8…` |
| `XRAY` | **PASS** | Xray 26.11.9; SHA-256 `xray`/geoip/geosite совпали | — | версия `d9fc920f…` |
| `NATIVE` | **PASS** | `RC=0`; 61,57 с | **5 / 0 / 0**; 24 конфигурации (по 8 на 3/12/36); оба теста `test_fragment.py` — passed | JUnit `cfb8fb28…`; лог `c525be40…`; проверка `54fef818…` |
| `READINESS` / `HOST_READY` / `APPLY` / `HOST_SUDO` | **SKIPPED / BLOCKED / SKIPPED / SKIPPED** | — | новый преддопуск, установка, `sudo` и откат не запускались; `install_possible=false` | — |

## Три версии: причина, состав, применения, срочность

| Версия / случай | Предложений | Отброш.| Прим. | Сборок | Срочность (urgent) | Причина в журнале: rating / profile | Состав изменён | Deferred | Итог |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `75272266` (historical), запасной `[spare]` | 1 | 1 | 1 | 2 | `[false]` | **0 / 1** — «профиль» вместо «рейтинг» | да | false | ожидаемый отказ `rating==0` |
| `68d36d35` (repro), участник `[member]` | 1 | 1 | 1 | 2 | `[true]` | **0 / 1** — «профиль» вместо «рейтинг» | да | false | ожидаемый отказ `rating==0` |
| `3476904d` (кандидат), запасной `[spare]` | 1 | 0 | 2 | 2 | `[false,false]` | **1 / 1** — рейтинг и отдельный профиль | да | true | passed |
| `3476904d` (кандидат), участник `[member]` | 1 | 1 | 1 | 2 | `[true]` | **1 / 0** — рейтинг сохранён при объединении | да | false | passed |

- **Исторический `75272266`:** смена профиля запасного перезапускает сборку с сохранённым
  составом; одно применение, одно отбрасывание, причина в журнале — «профиль» (`rating=0`),
  срочности нет. Ожидаемый отказ на проверке причины подтверждён.
- **Родитель `68d36d35`:** запрос запасного ждёт, но срочный профиль участника объединяется
  с перестановкой; фактический состав изменён, одно применение, одно отбрасывание, причина
  «профиль» (`rating=0`), `urgent=[true]`. Ожидаемый отказ подтверждён.
- **Кандидат `3476904d`:** в случае запасного — `deferred=true`, 2 применения (рейтинг +
  отдельный профиль), отбрасываний нет, `profile=1` (самостоятельное применение профиля
  сохраняет прежнюю причину «профиль»); в случае участника — срочный профиль объединяется с
  перестановкой, одно применение и одно отбрасывание, но причина выбора состава сохраняется:
  `rating=1`, `profile=0`; `members_changed=true` в обоих случаях. Таким образом,
  исправление меняет только причину в журнале при объединении и не меняет фактический
  состав/применения.
- **planned / urgent / member:** кандидат проходит все три (`FOCUS` 26/26), включая
  `test_spare_profiles_across_scan_steps[planned/urgent/member]`.
- **Пять проверок расписания:** `collecting`, `overrun`, `scan-only`, `pending-only`,
  `wan-down` — все passed в `FOCUS`; родительские общие исходы совпали (557/557).
- **Отдельно:** `test_high_spare_that_answers_again_returns_by_rating`,
  `test_background_build_coalesces_and_keeps_latest_request`,
  `test_background_build_manual_choice_cancels_old_rotation` — все passed в `FOCUS`.

## Сопоставление 12 расписаний с родителем `68d36d35`

Все 12 пар совпали с отчётом `1496fcab` по всем полям (`spares`, `gap_s`, `build_s`,
`probes`, `learned`, `restored`, число применений/сборок, время первого применения,
завершение, активность в минуту, максимальная пауза, `applies_s`, `starts_s`, `ends_s`):
`APPLIES=124` у обоих, `matches=true` для 12/12. Контрольные тяжёлые строки: `36/6/1,25` —
36 применений за 995,0 с; `36/68/1,25` — 10 применений за 888,0 с. Правка причины в журнале
не сдвинула расписание и не изменила состав; 12 строк — в `pairs.json`.

**Ограничение модели:** проверка выполнена на изолированном стенде с подменёнными ядрами,
подписками, часами и сетью; она подтверждает механизм записи причины, но не доказывает
фактическую смену состава на рабочем шлюзе. Совпадение последовательности с историческим
журналом (предложение → отбрасывание → применение) нельзя приписывать реальной смене
состава на шлюзе; результаты не подтверждают 300 с покоя.

## Свидетельства и SHA-256

| Свидетельство | SHA-256 |
| --- | --- |
| `A.log` / `B-run.log` / `identity.json` / `heads` | `fa278f09…` / `64dbaea8…` / `801e7800…` / `635fa6f8…` |
| `files` / `release-files` / `names` / `previous.json` / `cadence.json` | `b8bd5899…` / `2de88a31…` / `3ece6640…` / `db46631e…` / `f407a420…` |
| `input/sources.sha256` | `1ed7246a…` |
| `historical.xml` / `historical.log` | `61163283…` / `33b81f0e…` |
| `repro.xml` / `repro.log` | `637de7c6…` / `0cbcc5c8…` |
| `focus.xml` / `focus.log` | `761aa787…` / `60ce97af…` |
| `series.xml` / `series.log` | `fd234622…` / `fc76de2e…` |
| `cadence.xml` / `cadence.log` | `9d61ee58…` / `1645ac61…` |
| `parent.xml` / `parent.log` | `bf05ab29…` / `4c2450b9…` |
| `regression.xml` / `regression.log` | `895f5256…` / `44eb283f…` |
| `overlap.json` / `regression-check.log` | `9479f9a2…` / `d597f571…` |
| `pairs.json` / `cadence-check.log` | `ba3a2351…` / `50250172…` |
| `contracts.xml` / `contracts.log` | `1027a904…` / `067a13b8…` |
| `native.xml` / `native.log` / `native-check.log` | `cfb8fb28…` / `c525be40…` / `54fef818…` |
| `xray-version.log` | `d9fc920f…` |

Входы (11 файлов), `identity.json`, `heads`, `files`, `release-files`, `names`,
`previous.json`, `cadence.json`, JUnit/логи `historical`/`repro`/`focus`/`series`/`cadence`/
`parent`/`regression`, `overlap.json`, `regression-check.log`, `pairs.json`,
`cadence-check.log`, `contracts.xml`/логи, `native.xml`/логи, `native-check.log`,
`xray-version.log` и `sources.sha256` сохранены локально; в публикацию не входят. В отчёте
нет адресов, имён, идентификаторов, путей, настроек, ключей, XML, логов, снимков и
отдельных замеров. Каталог `pin` удаляется после публикации; код, планы и старые отчёты не
менялись.

## Вывод

`PIN=PASS`, `TREE=PASS` (демон + тест; дельта поставки — только `src/xgw/daemon.py`; 38
имён; `TARGET_HEADS=MATCH`), `INPUTS=PASS`. `HISTORICAL=PASS` (ожидаемый отказ `rating==0`
на `75272266`, причина «профиль», 1 применение, 1 отбрасывание, состав изменён) и
`REPRO=PASS` (ожидаемый отказ на `68d36d35`, срочный участник, 1 применение, 1 отбрасывание,
причина «профиль», состав изменён); `FOCUS=PASS` 26/26 (planned/urgent/member и пять
проверок расписания); `SERIES=PASS` 3/3; `CADENCE=PASS` 12/12; `COMPARE=PASS` 12/12 пар
совпали, применения 124 → 124; `PARENT=PASS` 555/557; `REGRESSION=PASS` 557/559 (557 общих
исходов совпали, 2 новых passed); `CONTRACTS=PASS` 358/358; `XRAY=PASS` (26.11.9);
`NATIVE=PASS` 5/5 (24 конфигурации, оба теста `test_fragment.py`). Кандидат сохраняет
причину «рейтинг» при объединении (`rating=1` в обоих случаях) и прежнюю причину «профиль»
при самостоятельном применении (`profile=1` в случае запасного); состав и число применений
не изменены. Установка R2 не выполнялась; рабочая версия и состояние ThinkCentre не
изменены. Итог задания — **PASS** (механизм подтверждён на стенде; фактическая смена
состава на шлюзе по-прежнему не установлена; 300 с покоя не подтверждаются).
