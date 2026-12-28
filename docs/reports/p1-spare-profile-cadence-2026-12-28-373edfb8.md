# ThinkCentre · P1 · Частота применения профилей запасных при плановых сканах (итог: BLOCKED)

**Итог: BLOCKED — обязательное парное сопоставление 12 расписаний не completed: на старом
коде `75272266` сценарий `[0.25-6-3]` при `discards=0` упал на проверке путей/повторов
(`wrong_paths=2`, `repeated=6`), что нарушает условие «случаи без отбрасываний должны
пройти»; кроме того, 6 сценариев `REFERENCE` и 2 сценария `CADENCE`
(`0.25-68-36`, `1.25-68-36`) завершились таймаутом стенда `gate.wait(5)`
(`tests/test_daemon.py:4296`) без метрик. 12 пар не получено, `pairs.json` не сформирован.**
`PIN=PASS`; `TREE=PASS`; `TARGET_HEADS=MATCH`; `INPUTS=PASS`; `SERIES=PASS` (3/3);
`FOCUS=PASS` (13/13); `CONTRACTS=PASS` **358/358**; `XRAY=PASS` (26.11.9); `NATIVE=PASS`
(5/5, 24 конфигурации); `REFERENCE=BLOCKED` (0/12 passed, 12 failed; 6 с метриками,
6 таймаутов); `CADENCE=BLOCKED` (10/12 passed, 2 таймаута); `COMPARE=BLOCKED`;
`READINESS=SKIPPED`; `HOST_READY=BLOCKED`; `APPLY=SKIPPED`; `HOST_SUDO=SKIPPED`;
`install_possible=false`; `OVERALL=BLOCKED`. Кандидат меняет только тест, наследует
исправление демона из `239b938e` и для установки R2 не предназначен; рабочая система не
затрагивалась. Результат ограничен моделью одного планового круга и не подтверждает 300 с
покоя на шлюзе.

| Поле | Закреплённое / фактическое значение |
| --- | --- |
| ID | `p1-spare-profile-cadence-2026-12-28-373edfb8` |
| SHA ТЗ / SHA-256 карточки | `cebb2ae7234cfaccfe0841a5820ad1739a3aef9a` / `954ac3dd267592a2598d3328d68790b47d47881cffaa41da5021d59bfa176fd9` |
| Кандидат | `373edfb81d68407457ec6ae0bbd0da85fca132cd` |
| Родитель / основа бандла | `8a6def8365d1d6b77fb9979e6ac5e28ae3f78975` / `8a6def8365d1d6b77fb9979e6ac5e28ae3f78975` |
| Старая версия / `reference.tar` | `75272266c322da657b2b4d0071f8a2691d01f4b0` / `d3a4c0709467471109bbd7a7208efeb1a5204baa8e69a2da49bb2b93d8534d7b` |
| Ветка и SHA-256 бандла | `refs/heads/codex/spare-profile-cadence-20261228`; `3dad4be00014d6aaf4312f06799b6b1949ff8275ab6509c623bc5841b3d7a633` |
| `candidate.tar` / `parent.tar` | `adc95092bf25c81ab353f99e7f7ee8a8a2726fd2ffd9556885aca39f4b7c5a23` / `9c4326e06663e48bcad8a0bc57d716fee5186a59de12a6d624063a79d1e8b3f8` |
| Отчёт R1 (xray, apply-R12) / его ТЗ | `0e1d7f5413c135faca12d4cdf9a59460467bce22` / `fcf3bb95ace530a29852db8622e33da36371f158`; MD `7a9bff82a7e6dd1a1a0c5976b8e719909117728bb601fc6f9743762c4f09ff12`, JSON `de8c1f9791f64cd76466be59ba6bcae114a97437955a94f1e5ebcaf789885bac` |
| Отчёт преддопуска R1 (recovered-quiet) | `787b6c57094b18847d844641aab5a76cd46a8ed2`; MD `09ca3d0a…`, JSON `5fa30e66…` |
| TREE / identity | `identity.json` `23b28ef286a18f4f8f2e1fe56fad2caf5f58d7691de7893016c5eab4d5eedf2f`; `files` `9ec63088755aa296aeac48de2ae9fe90ff6ebafac5c7bdc65c78ec55f6dc37e1` (1 файл: `tests/test_spare_profile_series.py`); `release-files` пуст; `names` 38 (`3ece6640f77f8e7511e14abaf49a6fc85cbb1faf65ad9d9bbdaef24df6f5fda8`); `target...candidate` = `0←79`; `release_changed=[]`; `reference_r2` `2adffdd9…` (справочно) |
| Xray / геоданные | Xray 26.11.9 `e87bce58…`; geoip.dat `283119b5…`; geosite.dat `daaae976…`; передан готовый ELF с геоданными рядом |
| Входы (12) | `candidate.tar` `adc95092…`, `parent.tar` `9c4326e0…`, `reference.tar` `d3a4c070…`, `history.json` `bf2d1e4a…`, `names` `3ece6640…`, `files` `9ec63088…`, `release-files` `e3b0c442…` (пуст), `previous.json` `de8c1f97…`, `health.json` `5fa30e66…`, `xray` `e87bce58…`, `geoip.dat` `283119b5…`, `geosite.dat` `daaae976…`; `sources.sha256` `c72271ce…` |
| Время отчёта | `started_at_utc=2026-12-28T10:53:08Z`, `finished_at_utc=2026-12-28T11:09:35Z` |

## Результаты по этапам

| Этап | Итог | Фактические данные |
| --- | --- | --- |
| `PIN` | **PASS** | `10:53:08–10:53:17Z`; `task^=0e1d7f54`, `prev^=54fdbf11`, `prev^^=fcf3bb95`, `base^=0162c1bf`, `prev^^^=3aba9688`, `prev^^^^=1c3c4735`; карточка, бандл, xray-отчёт (`0e1d7f54`), recovered-quiet-отчёт (`787b6c57`), `previous.json`, `health.json`, `history.json` (`bf2d1e4a…`), `candidate.tar`, `parent.tar`, `reference.tar`, `files` (1), `names`, `heads` сверены; refs совпали; `cmp` подтвердил `reference` = `75272266` и демон кандидата = родитель |
| `TREE` | **PASS** | 1 изменённый файл — только `tests/test_spare_profile_series.py`; дельта поставки нулевая; от v0.2.0 — 38 имён; `target...candidate` = `0←79` |
| `TARGET_HEADS` | **MATCH** | `main` и `integration/proton-ui-20261211` = `30bff0ad…`; ref кандидата = `373edfb8…` |
| `INPUTS` | **PASS** | 9 входов на входе; после добавления Xray/геоданных — 12; `sources.sha256` `c72271ce…`; SHA всех файлов и `cmp` Xray/геоданных совпали |
| `REFERENCE` | **BLOCKED** | `10:53:17–10:59:31Z`, `RC=1`, 373,10 с; **0 passed, 12 failed, 0 skipped** (JUnit `c453f777…`): 6 сценариев `build=6 с` дали метрики и упали — 5 на ожидаемой проверке `discards == 0` (отбрасывания 4, 14, 1, 3, 9), а `[0.25-6-3]` при `discards=0` упал на `wrong_paths=2, repeated=6`; 6 сценариев `build=68 с` завершились таймаутом `assert gate.wait(5)` (`tests/test_daemon.py:4296`) без метрик. Условие карточки «отказ только на проверке отбрасываний; случаи без отбрасываний должны пройти» нарушено |
| `CADENCE` | **BLOCKED** | `10:59:31–11:04:48Z`, `RC=1`, 315,73 с; **10 passed, 2 failed, 0 skipped** (JUnit `101e69e4…`); 10 валидных строк — все `discards=0`, `wrong_paths=0`, `repeated=0`, пробы совпадают с `11×size/3`; `[0.25-68-36]` и `[1.25-68-36]` упали таймаутом `assert gate.wait(5)` (`tests/test_daemon.py:4296`) без метрик. 12/12 не достигнуто |
| `COMPARE` | **BLOCKED** | Первое нарушенное условие: на `REFERENCE [0.25-6-3]` `failed=True` при `discards=0` (ожидалось `failed == (discards > 0)`); кроме того, отсутствуют метрики 6 сценариев `REFERENCE` и 2 `CADENCE` (таймауты). 12 пар не получено; `pairs.json` не сформирован; доступные числа сохранены в `available.json` |
| `SERIES` | **PASS** | `11:04:48–11:05:38Z`, `RC=0`, 50 с; **3/3 passed** (JUnit `4eda2f47…`): 3 запасных — 11 проб, 8 сборок, 8 применений, 0 отбрасываний; 12 — 44 пробы, 8/8/0; 36 — 132 пробы, 8/8/0; раунды `[2,2,2,1,1]`; совпало с `0e1d7f54` |
| `FOCUS` | **PASS** | `11:05:38–11:06:06Z`, `RC=0`, 28 с; **13/13 passed** (JUnit `2ba4def9…`) |
| `CONTRACTS` | **PASS** | `RC=0`, 8,23 с: **358/358 passed**, 0 failed/skipped; группы 103/92/38/18/53/32/22; 10 mobile; CLI-регрессия пройдена; `JUnit` `4c827755…` |
| `XRAY` | **PASS** | `Xray 26.11.9 (Xray, Penetrates Everything.) 676eaf6 (go1.27.3 linux/amd64)`; SHA-256 `xray`/`geoip.dat`/`geosite.dat` совпали с закреплёнными |
| `NATIVE` | **PASS** | 60,89 с; **5/5 passed**, 0 failed/skipped (JUnit `4d40e886…`): `test_xray_accepts_spare_profile_batches[3/12/36]` — по 8 конфигураций (24 всего); `test_fragment.py::test_xray_accepts_the_config_with_fragmenting` — passed; `::test_xray_accepts_managed_finalmask_and_xhttp_xmux` — passed |
| `READINESS` / `HOST_READY` / `APPLY` / `HOST_SUDO` | **SKIPPED / BLOCKED / SKIPPED / SKIPPED** | новый преддопуск, установка, `sudo` и откат не запускались; `install_possible=false`; рабочая система не затрагивалась |

## Доступные измерения CADENCE (12 пар; прочерк — таймаут, метрик нет)

Время стенда — логическое `elapsed_s`; фактическая длительность прогонов: `REFERENCE`
373,10 с, `CADENCE` 315,73 с.

| Запасных | Сборка, с | Пауза, с | Старый: пробы / сборки / отбр. / прим. / прим./мин / макс. пауза, с / стенд, с | Новый: пробы / сборки / отбр. / прим. / прим./мин / макс. пауза, с / стенд, с |
| --- | --- | --- | --- | --- |
| 3 | 6 | 0,25 | 17 / 5 / 0 / 5 / 2,5641 / 22,0 / 117,0 (упал: wrong_paths=2, repeated=6) | 11 / 5 / 0 / 5 / 2,5641 / 22,0 / 117,0 |
| 3 | 6 | 1,25 | 17 / 6 / 1 / 5 / 2,3904 / 22,25 / 125,5 | 11 / 6 / 0 / 6 / 2,4658 / 22,25 / 146,0 |
| 3 | 68 | 0,25 | — (timeout) | 11 / 5 / 0 / 5 / 0,7026 / 22,0 / 427,0 |
| 3 | 68 | 1,25 | — (timeout) | 11 / 6 / 0 / 6 / 0,6950 / 22,25 / 518,0 |
| 12 | 6 | 0,25 | 85 / 11 / 4 / 7 / 1,7968 / 23,5 / 233,75 | 44 / 7 / 0 / 7 / 2,2703 / 23,5 / 185,0 |
| 12 | 6 | 1,25 | 68 / 18 / 3 / 15 / 2,1214 / 22,25 / 424,25 | 44 / 15 / 0 / 15 / 2,2684 / 22,25 / 396,75 |
| 12 | 68 | 0,25 | — (timeout) | 44 / 8 / 0 / 8 / 0,6806 / 23,5 / 705,25 |
| 12 | 68 | 1,25 | — (timeout) | 44 / 9 / 0 / 9 / 0,6835 / 22,25 / 790,0 |
| 36 | 6 | 0,25 | 287 / 31 / 14 / 17 / 1,7193 / 23,5 / 593,25 | 132 / 16 / 0 / 16 / 2,1381 / 23,5 / 449,0 |
| 36 | 6 | 1,25 | 204 / 52 / 9 / 43 / 2,0497 / 22,25 / 1258,75 | 132 / 35 / 0 / 35 / 2,1677 / 22,25 / 968,75 |
| 36 | 68 | 0,25 | — (timeout) | — (timeout) |
| 36 | 68 | 1,25 | — (timeout) | — (timeout) |

- **Где частота выросла/снизилась/осталась прежней (только пары с метриками, 6 с):**
  по применениям в минуту рост в 5 из 6 пар: `3/6/1,25` (2,3904 → 2,4658),
  `12/6/0,25` (1,7968 → 2,2703), `12/6/1,25` (2,1214 → 2,2684),
  `36/6/0,25` (1,7193 → 2,1381), `36/6/1,25` (2,0497 → 2,1677); без изменения —
  `3/6/0,25` (2,5641 → 2,5641); снижения нет. По числу применений: без изменения —
  `3/6/0,25` (5 → 5), `12/6/0,25` (7 → 7), `12/6/1,25` (15 → 15); рост — `3/6/1,25`
  (5 → 6); снижение — `36/6/0,25` (17 → 16) и `36/6/1,25` (43 → 35) при сокращении
  отбрасываний (14 → 0 и 9 → 0) и меньшем числе сборок (31 → 16 и 52 → 35).
  Для `build=68 с` сравнение невозможно: у `REFERENCE` метрик нет (таймауты), у
  `CADENCE` есть только 3 и 12 запасных (0,681–0,703 прим./мин); для 36 запасных — таймаут.
- **Число случаев с отбрасываниями:** `REFERENCE` — 5 из 6 валидных строк с
  `discards>0` (4, 14, 1, 3, 9), 1 строка с `discards=0` (`[0.25-6-3]`, упала не на
  отбрасываниях), 6 строк без метрик; `CADENCE` — 0 из 10 валидных строк, 2 без метрик.
- **Таймауты:** `assert gate.wait(5)` в `tests/test_daemon.py:4296` (через `assemble` в
  `tests/test_daemon.py`) — 6 сценариев `REFERENCE` (`build=68 с`, все размеры) и 2
  сценария `CADENCE` (`0.25-68-36`, `1.25-68-36`); это не числовое нарушение метрик, а
  отсутствие замера; повтор прогона ради PASS не выполнялся.
- **Ограничение:** модель одного планового круга с подменёнными ядрами, часами и сетью;
  результаты не подтверждают 300 с покоя и не заменяют преддопуск; время стенда — не
  фактическая длительность теста.

## Свидетельства и SHA-256

| Свидетельство | SHA-256 |
| --- | --- |
| `run.log` / `identity.json` / `heads` / `files` / `release-files` / `names` | `4505decf643245c366f9462b4f60682a5c77f88449322ee59d7ce9112c4c5eb4` / `23b28ef286a18f4f8f2e1fe56fad2caf5f58d7691de7893016c5eab4d5eedf2f` / `e2c9d492482560a173750982a0397c02edf8dd67e43d212e1f6266d75bbb7630` / `9ec63088755aa296aeac48de2ae9fe90ff6ebafac5c7bdc65c78ec55f6dc37e1` / `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` / `3ece6640f77f8e7511e14abaf49a6fc85cbb1faf65ad9d9bbdaef24df6f5fda8` |
| `previous.json` / `history.json` / `input/sources.sha256` | `de8c1f9791f64cd76466be59ba6bcae114a97437955a94f1e5ebcaf789885bac` / `bf2d1e4af4a629f3f2f35d98f2e1dfbead55c57ef187f1762e64b42efe103522` / `c72271ceda7bd103a777f066582ceab5d9804b5b2f080a511a17921e133a5ec8` |
| `reference.xml` / `reference.log` | `c453f777eee7103e479c26b4c4b1d2b484ad0a1e5e297e778511f0bcca05ace4` / `dbf5d2bb348f3d573bee9a3a5798c712d33d88afa0d43c15565f285d9c7500dc` |
| `cadence.xml` / `cadence.log` | `101e69e40e5eb99e590d6c05a1c6c08e6b7e19b62b882166fa0ab2df4c9dca53` / `6a5f43978893125e35f32b313a101cc63f368a09d3c0f38f96a19927910e4432` |
| `series.xml` / `series.log` | `4eda2f476120e1eb87d8b5f96699085940134693c05d7eec4b5d0e7490a0d48a` / `c6eedaca5035f4bc8fc9154b66c6da1da8a2ffe31d887515d24b288ec2e6e1d7` |
| `focus.xml` / `focus.log` | `2ba4def9e644c08831e72f1d038a65d06dd71e525e8ccf8115770d054a03344d` / `7e4d4972c9f3c7e04ac897be6ffae9011a24938cc0b662da016adaac022e2fc6` |
| `contracts.xml` / `contracts.log` | `4c827755d3809dea969dc44fb9e3251a96be9865a8e5974b02ce6b65e8129953` / `7ada353d0aabc48178a4c5745c5d8fc7ce1800db3b8b4a47f7361d53dd6da541` |
| `native.xml` / `native.log` | `4d40e886daeee70b8f8a46714a7fd787f6147a09a1c99300ada1dd85965ca840` / `1e999e6a29344fc96b089889cff4005071a9c356f15f5a91e183486d0c2731cb` |
| `available.json` / `xray-version.log` / `native-check.log` | `d1c720249552c197826b4d6e9f3614e427401aacd31e87f48c078e434911cb8d` / `d9fc920ff83100a2f0f68e188017b579ab623a6030ee4d15b06a7460dc5365a4` / `54fef818d63d97349c59f89e9075c166212900fb05cdb8efa7f5826b4a0093fa` |

Входы (12 файлов), `identity.json`, `heads`, `files`, `release-files`, `names`,
`previous.json`, `history.json`, JUnit/логи `reference`/`cadence`/`series`/`focus`/`native`,
`contracts.xml`/логи, `available.json`, `xray-version.log`, `native-check.log`,
`series-check.log` и `sources.sha256` сохранены локально; в публикацию не входят. В отчёте
нет адресов, имён, идентификаторов, путей, настроек, ключей, XML, логов, снимков и
отдельных замеров. Каталог `pin` удаляется после публикации; код, планы и старые отчёты не
менялись.

## Вывод

`PIN=PASS`, `TREE=PASS` (только `tests/test_spare_profile_series.py`, дельта поставки
нулевая, 38 имён, `TARGET_HEADS=MATCH`), `INPUTS=PASS`; `SERIES=PASS` 3/3, `FOCUS=PASS`
13/13, `CONTRACTS=PASS` 358/358, `XRAY=PASS` (26.11.9), `NATIVE=PASS` 5/5 (24 конфигурации,
оба теста `test_fragment.py`). Обязательное парное сопоставление `COMPARE` не выполнено:
`REFERENCE=BLOCKED` (0/12; `[0.25-6-3]` при `discards=0` упал на `wrong_paths=2`,
`repeated=6`; 6 таймаутов `gate.wait(5)`), `CADENCE=BLOCKED` (10/12; 2 таймаута
`0.25-68-36`, `1.25-68-36`), 12 пар не получено; первое нарушенное условие — отказ
`REFERENCE [0.25-6-3]` при нулевых отбрасываниях. Подтверждённой ошибки кандидата в
метриках нет (10 валидных строк — 0 отбрасываний, 0 неверных путей, 0 повторов), поэтому
итог — **BLOCKED**, а не FAIL. Установка R2 не выполнялась; рабочая версия и состояние
ThinkCentre не изменены. Для продолжения требуется исправление/уточнение стендовой модели
`cadence` (таймауты `gate.wait(5)` при `build=68 с` и поведение старого кода на
`[0.25-6-3]`) и повторное парное измерение 12 пар.
