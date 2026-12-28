# ThinkCentre · P1 · Повторное измерение частоты применения профилей на модельных часах (итог: BLOCKED)

**Итог: BLOCKED — кандидат на модельных часах прошёл все 12 сценариев CADENCE (0 отбрасываний,
0 повторов, 0 неверных путей, 12/12; сохранены 10/10 прежних строк и измерены 2 новые), но
`REFERENCE` (старый код `75272266`) не завершился: после 10 зафиксированных отказов прогон
остановился на оставшихся двух сценариях и был убит по таймауту 15 минут (`RC=124`), JUnit
не сформирован. Парное сопоставление 12 пар и проверка допустимых видов отказа старого кода
не выполнены; подтверждённой ошибки кандидата нет.**
`PIN=PASS`; `TREE=PASS`; `TARGET_HEADS=MATCH`; `INPUTS=PASS`; `REFERENCE=BLOCKED` (10 отказов
наблюдались, 2 сценария не завершены, JUnit отсутствует); `CADENCE=PASS` **12/12**;
`COMPARE=BLOCKED`; `SERIES=PASS` 3/3; `FOCUS=PASS` 13/13; `CONTRACTS=PASS` **358/358**;
`XRAY=PASS` (26.11.9); `NATIVE=PASS` 5/5 (24 конфигурации); `READINESS=SKIPPED`;
`HOST_READY=BLOCKED`; `APPLY=SKIPPED`; `HOST_SUDO=SKIPPED`; `install_possible=false`;
`OVERALL=BLOCKED`. Кандидат меняет только тест, наследует исправление демона из `239b938e` и
для установки R2 не предназначен; рабочая система не затрагивалась. Результат ограничен
моделью одного планового круга и не подтверждает 300 с покоя на шлюзе.

| Поле | Закреплённое / фактическое значение |
| --- | --- |
| ID | `p1-spare-profile-clock-2026-12-28-a9958bd2` |
| SHA ТЗ / SHA-256 карточки | `e3560cda92608c46b74da7cc42342282044a7755` / `60e9dda89a3e689d5b516fa263200fd0bcf86f94f328272a943c5791d1a801cd` |
| Кандидат | `a9958bd217da6244c13e276330e49ffaf7cc3823` |
| Родитель / основа бандла | `373edfb81d68407457ec6ae0bbd0da85fca132cd` / `373edfb81d68407457ec6ae0bbd0da85fca132cd` |
| Старая версия / `reference.tar` | `75272266c322da657b2b4d0071f8a2691d01f4b0` / `d3a4c0709467471109bbd7a7208efeb1a5204baa8e69a2da49bb2b93d8534d7b` |
| Ветка и SHA-256 бандла | `refs/heads/codex/spare-profile-clock-20261228`; `d682dbab420038ee5b5ba0bd46cfc375e945ed77e38d7df35ef951eebcf406bd` |
| `candidate.tar` / `parent.tar` | `e8ad7cf4fd4dbe9fff297b267b2a9bfe78414574484c07b60830744c4ac649ed` / `adc95092bf25c81ab353f99e7f7ee8a8a2726fd2ffd9556885aca39f4b7c5a23` |
| Отчёт R1 (cadence, apply-R12) / его ТЗ | `3d291e7a49cc588ea6b2452aadad4b79a9626cd3` / `cebb2ae7234cfaccfe0841a5820ad1739a3aef9a`; MD `895cd07ace9211f8ae2bb038f12fcabbf82cde5b69dc1c776c2fcc56ebe35611`, JSON `7ff2c4b9759cf4377c4a1de5fe879d18464ebb930ef6a3ef798ae72878f54332` |
| Отчёт преддопуска R1 (recovered-quiet) | `787b6c57094b18847d844641aab5a76cd46a8ed2`; MD `09ca3d0a…`, JSON `5fa30e66…` |
| TREE / identity | `identity.json` `b95b14fab13ddb7e2b65c5fa1c0f39c470c7c315055ebeb57adf421a0fed3284`; `files` `9ec63088755aa296aeac48de2ae9fe90ff6ebafac5c7bdc65c78ec55f6dc37e1` (1 файл: `tests/test_spare_profile_series.py`); `release-files` пуст; `names` 38 (`3ece6640f77f8e7511e14abaf49a6fc85cbb1faf65ad9d9bbdaef24df6f5fda8`); `target...candidate` = `0←80`; `release_changed=[]`; `reference_r2` `2adffdd9…` (справочно) |
| Xray / геоданные | Xray 26.11.9 `e87bce58…`; geoip.dat `283119b5…`; geosite.dat `daaae976…`; передан готовый ELF с геоданными рядом |
| Входы (12) | `candidate.tar` `e8ad7cf4…`, `parent.tar` `adc95092…`, `reference.tar` `d3a4c070…`, `history.json` `bf2d1e4a…`, `names` `3ece6640…`, `files` `9ec63088…`, `release-files` `e3b0c442…` (пуст), `previous.json` `7ff2c4b9…`, `health.json` `5fa30e66…`, `xray` `e87bce58…`, `geoip.dat` `283119b5…`, `geosite.dat` `daaae976…`; `sources.sha256` `8b3c52fc…` |
| Время отчёта | `started_at_utc=2026-12-28T11:24:51Z`, `finished_at_utc=2026-12-28T11:51:05Z` |

## Результаты по этапам

| Этап | Итог | Фактические данные |
| --- | --- | --- |
| `PIN` | **PASS** | `11:24:51–11:25:04Z`; `task^=3d291e7a`, `prev^=6e30828e`, `prev^^=cebb2ae7`, `base^=8a6def83`, `prev^^^=0e1d7f54`, `prev^^^^=54fdbf11`; карточка, бандл, cadence-отчёт (`3d291e7a`), recovered-quiet-отчёт (`787b6c57`), `previous.json` (`7ff2c4b9…`), `health.json` (`5fa30e66…`), `history.json` (`bf2d1e4a…`), `candidate.tar`, `parent.tar`, `reference.tar`, `files`, `names`, `heads` сверены; refs совпали; `cmp` подтвердил `reference` = `75272266` и демон кандидата = родитель |
| `TREE` | **PASS** | 1 изменённый файл — только `tests/test_spare_profile_series.py`; дельта поставки нулевая; 38 имён; `target...candidate` = `0←80` |
| `TARGET_HEADS` | **MATCH** | `main` и `integration/proton-ui-20261211` = `30bff0ad…`; ref кандидата = `a9958bd2…` |
| `INPUTS` | **PASS** | 12 входов; `sources.sha256` `8b3c52fc…`; SHA и `cmp` Xray/геоданных совпали |
| `REFERENCE` | **BLOCKED** | `11:25:04–11:40:04Z`, `RC=124`, 900 с (`timeout -k 10s 15m`); собрано 12 тестов; в логе зафиксированы **10 отказов** (`FFFFFFFFF…`), после чего прогон завис на оставшихся 2 сценариях и был прерван; `reference.xml`/JUnit не сформирован; метрик нет. Допустимые виды отказа старого кода (только `discards` или `repeats`) не подтверждены; таймаут не является допустимым исходом |
| `CADENCE` | **PASS** | `11:40:04–11:47:16Z`, `RC=0`, **431,64 с**, **12/12 passed**, 0 failed/skipped (JUnit `98824f9d…`); во всех 12 строках `discards=0`, `repeated=0`, `wrong_paths=0`, `probes=11×size/3`; 10 прежних валидных строк совпали с `3d291e7a` (10/10), 2 новые строки (`36/68/0,25` и `36/68/1,25`) измерены |
| `COMPARE` | **BLOCKED** | `REFERENCE` не дал 12 измеренных случаев и JUnit; 12 пар не сформировано, `pairs.json` отсутствует; первое нарушенное условие — незавершённый `REFERENCE` (10 отказов и 2 незавершённых сценария вместо 12 измеренных); 10/10 прежних строк `CADENCE` и 2/2 новых измерений кандидата подтверждены |
| `SERIES` | **PASS** | `11:47:16–11:48:05Z`, `RC=0`, 49 с; 3/3 passed (JUnit `2a5a0fcd…`): 3/12/36 запасных — 8 сборок, 8 применений, 0 отбрасываний; пробы 11/44/132; раунды `[2,2,2,1,1]` |
| `FOCUS` | **PASS** | `11:48:05–11:48:33Z`, `RC=0`, 28 с; 13/13 passed (JUnit `d8b203d8…`) |
| `CONTRACTS` | **PASS** | `RC=0`, 8,10 с: 358/358 passed, 0 failed/skipped; группы 103/92/38/18/53/32/22; 10 mobile; CLI-регрессия пройдена; JUnit `a9a0a2d0…` |
| `XRAY` | **PASS** | `Xray 26.11.9 (Xray, Penetrates Everything.) 676eaf6 (go1.27.3 linux/amd64)`; SHA-256 `xray`/`geoip.dat`/`geosite.dat` совпали |
| `NATIVE` | **PASS** | `11:49:13–11:50:14Z`, `RC=0`, 60,51 с; 5/5 passed (JUnit `f53a5959…`): 24 конфигурации (по 8 на 3/12/36 запасных); оба теста `test_fragment.py` прошли |
| `READINESS` / `HOST_READY` / `APPLY` / `HOST_SUDO` | **SKIPPED / BLOCKED / SKIPPED / SKIPPED** | новый преддопуск, установка, `sudo` и откат не запускались; `install_possible=false`; рабочая система не затрагивалась |

## Измерения CADENCE кандидата (12 строк; старый код метрик не дал)

Время стенда — логическое `elapsed_s`; фактическая длительность `CADENCE` 431,64 с, `REFERENCE`
900 с (таймаут). Для `REFERENCE` во всех строках — прочерк: JUnit и метрики отсутствуют.

| Запасных | Сборка, с | Пауза, с | Старый: пробы / повторы / сборки / отбр. / прим. / прим./мин / макс. пауза, с / стенд, с | Новый: пробы / повторы / сборки / отбр. / прим. / прим./мин / макс. пауза, с / стенд, с |
| --- | --- | --- | --- | --- |
| 3 | 6 | 0,25 | — | 11 / 0 / 5 / 0 / 5 / 2,5641 / 22,0 / 117,0 |
| 3 | 6 | 1,25 | — | 11 / 0 / 6 / 0 / 6 / 2,4658 / 22,25 / 146,0 |
| 3 | 68 | 0,25 | — | 11 / 0 / 5 / 0 / 5 / 0,7026 / 22,0 / 427,0 |
| 3 | 68 | 1,25 | — | 11 / 0 / 6 / 0 / 6 / 0,6950 / 22,25 / 518,0 |
| 12 | 6 | 0,25 | — | 44 / 0 / 7 / 0 / 7 / 2,2703 / 23,5 / 185,0 |
| 12 | 6 | 1,25 | — | 44 / 0 / 15 / 0 / 15 / 2,2684 / 22,25 / 396,75 |
| 12 | 68 | 0,25 | — | 44 / 0 / 8 / 0 / 8 / 0,6806 / 23,5 / 705,25 |
| 12 | 68 | 1,25 | — | 44 / 0 / 9 / 0 / 9 / 0,6835 / 22,25 / 790,0 |
| 36 | 6 | 0,25 | — | 132 / 0 / 16 / 0 / 16 / 2,1381 / 23,5 / 449,0 |
| 36 | 6 | 1,25 | — | 132 / 0 / 35 / 0 / 35 / 2,1677 / 22,25 / 968,75 |
| 36 | 68 | 0,25 | — | 132 / 0 / 10 / 0 / 10 / 0,6759 / 23,5 / 887,75 |
| 36 | 68 | 1,25 | — | 132 / 0 / 10 / 0 / 10 / 0,6795 / 22,25 / 883,0 |

- **Частота по новым измерениям (кандидат):** при сборке 6 с — 2,1381–2,5641 прим./мин;
  при сборке 68 с — 0,6759–0,7026 прим./мин. Внутри 6-секундных пар чаще всего выше при
  паузе 0,25 с, кроме 36 запасных (0,25 с: 2,1381 против 1,25 с: 2,1677); внутри
  68-секундных пар при 0,25 с — 0,6759–0,7026 против 0,6795–0,6950 при 1,25 с (без
  устойчивого направления). **Сравнение со старым кодом в этом прогоне невозможно**:
  `REFERENCE` не дал ни одной строки метрик; историческое сравнение 6-секундных пар из
  отчёта `3d291e7a` остаётся справочным и здесь не перемерялось.
- **Сохранение и новые измерения:** `CADENCE` — совпало **10/10** прежних валидных строк
  (`probes`, `builds`, `applies`, `discards`, `learned`, `restored`, `wrong_paths`,
  `repeated`, `starts_s`, `ends_s`, `applies_s`, `elapsed_s`), новых измерений **2/2**
  (`0.25-68-36` и `1.25-68-36`); `REFERENCE` — проверить совпадение прежних 6 строк
  невозможно (JUnit отсутствует), новых измерений **0/6**.
- **Число случаев с отбрасываниями:** `CADENCE` — 0/12; `REFERENCE` — неизвестно (JUnit нет;
  в логе только 10 отказов без деталей).
- **Таймаут `REFERENCE`:** `RC=124` после 900 с; в логе 10 символов `F` и обрыв на 11-м
  сценарии; причина — незавершённые сценарии `build=68 с` на старом коде (не
  зафиксировано метриками); повтор ради PASS не выполнялся.

## Свидетельства и SHA-256

| Свидетельство | SHA-256 |
| --- | --- |
| `run.log` / `identity.json` / `heads` / `files` / `release-files` / `names` | `6f68f062040e685cf8cd99765c8d356a1576956fba2990cb3309f6d791081f1f` / `b95b14fab13ddb7e2b65c5fa1c0f39c470c7c315055ebeb57adf421a0fed3284` / `30955288f27b886cf8b89d3cc813342d8e13000a9d48434531a97bbe7f0c3cc2` / `9ec63088755aa296aeac48de2ae9fe90ff6ebafac5c7bdc65c78ec55f6dc37e1` / `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` / `3ece6640f77f8e7511e14abaf49a6fc85cbb1faf65ad9d9bbdaef24df6f5fda8` |
| `previous.json` / `history.json` / `input/sources.sha256` | `7ff2c4b9759cf4377c4a1de5fe879d18464ebb930ef6a3ef798ae72878f54332` / `bf2d1e4af4a629f3f2f35d98f2e1dfbead55c57ef187f1762e64b42efe103522` / `8b3c52fc432c3aecb1093262402d3b6449cf308d7b71830d67eaa325a1b38c2d` |
| `reference.log` (JUnit отсутствует) | `c7616059964ea0b4dadab69ece634124e9973905edc79bdeefabe7de120921ec` |
| `cadence.xml` / `cadence.log` | `98824f9ddd88082e0e152021255881d0ca116ffadf9146308d3fb39af720a320` / `c63677c75a9462d8020a73984fe0f5d1d02585488bcff8d9f77c6a8d80d5194a` |
| `series.xml` / `series.log` | `2a5a0fcdf2657af4fa4e8f92d7144b21d3d38d134f339c0233af43ad0069169d` / `32e1b2ea739e8a26185026d1ed75d1f95d7ed031554331c41067a4ef674aff88` |
| `focus.xml` / `focus.log` | `d8b203d8dd45a3a1823844b4e35d8bd3ee6f3fe06902e82e8854a3fcd78ff4d5` / `6a84b61fcba0e80f508dcc1a50b8d4207eae9c458b505f29b5be8ecd0552c531` |
| `contracts.xml` / `contracts.log` | `a9a0a2d0ae1d8c8cdb8a923f72846043cb8d25edb298d68c36a31b1899fda4a1` / `14c1cfb8f6b1e8f2ce7af8473543483b2faf7453dec308713cea3f19555ff24d` |
| `native.xml` / `native.log` | `f53a5959a8ac8ff3c5ea94785d8a6174d615d8c97b739cdcda792abbd6f0eed0` / `241b5d35c84ce70ce84524791f147ed0f9daba9086d655416d94562c8f144caf` |
| `available.json` / `xray-version.log` / `native-check.log` | `b86b2387d2495676d0c2c451851682d8d9d20d5c5d64019036d1bde2cf8868fa` / `d9fc920ff83100a2f0f68e188017b579ab623a6030ee4d15b06a7460dc5365a4` / `54fef818d63d97349c59f89e9075c166212900fb05cdb8efa7f5826b4a0093fa` |

Входы (12 файлов), `identity.json`, `heads`, `files`, `release-files`, `names`,
`previous.json`, `history.json`, JUnit/логи `reference` (только лог)/`cadence`/`series`/
`focus`/`native`, `contracts.xml`/логи, `available.json`, `xray-version.log`,
`native-check.log`, `series-check.log` и `sources.sha256` сохранены локально; в публикацию не
входят. В отчёте нет адресов, имён, идентификаторов, путей, настроек, ключей, XML, логов,
снимков и отдельных замеров. Каталог `pin` удаляется после публикации; код, планы и старые
отчёты не менялись.

## Вывод

`PIN=PASS`, `TREE=PASS`, `TARGET_HEADS=MATCH`, `INPUTS=PASS`. `CADENCE=PASS` **12/12**:
0 отбрасываний, 0 повторов, 0 неверных путей, пробы 11/44/132; 10/10 прежних строк совпали,
2 новые измерены. `SERIES=PASS` 3/3, `FOCUS=PASS` 13/13, `CONTRACTS=PASS` 358/358,
`XRAY=PASS` (26.11.9), `NATIVE=PASS` 5/5 (24 конфигурации). `REFERENCE=BLOCKED`: старый код
после 10 зафиксированных отказов не завершил 2 сценария и убит по таймауту 900 с (`RC=124`),
JUnit и метрики отсутствуют; допустимые виды отказа не подтверждены. `COMPARE=BLOCKED`:
12 пар не сформировано, первое нарушенное условие — незавершённый `REFERENCE`; подтверждённой
ошибки кандидата нет, поэтому итог — **BLOCKED**, а не FAIL. Установка R2 не выполнялась;
рабочая версия и состояние ThinkCentre не изменены. Для продолжения нужно устранить
зависание старого кода на сценариях `build=68 с` (или ограничить их измерение) и повторить
парное сравнение 12 пар.
