# ThinkCentre · P1 · Проверка профилей запасных на Xray 26.11.9 (итог: PASS)

**Итог: PASS — привязка, повторение серий и целевых проверок, контракты наблюдения и нативная
проверка Xray выполнены: 3/3 серии (8 сборок, 8 применений, 0 отбрасываний в каждой),
13/13 случаев фокуса, 358/358 контрактов, Xray 26.11.9 подтверждён по версии и SHA-256,
5/5 нативных случаев пройдены, все 24 конфигурации (по 8 для 3, 12 и 36 запасных) и оба
ранее пропущенных теста `test_fragment.py` приняты штатным Xray.**
`PIN=PASS`; `TREE=PASS` (изменён только `tests/test_spare_profile_series.py`, дельта
поставки нулевая, 38 имён от v0.2.0); `TARGET_HEADS=MATCH`; `INPUTS=PASS`; `SERIES=PASS`
(3/3); `FOCUS=PASS` (13/13); `CONTRACTS=PASS` **358/358**; `XRAY=PASS` (26.11.9);
`NATIVE=PASS` (5/5, 24 конфигурации); `READINESS=SKIPPED`; `HOST_READY=BLOCKED`;
`APPLY=SKIPPED`; `HOST_SUDO=SKIPPED`; `install_possible=false`; `OVERALL=PASS`.
Кандидат наследует исправление демона из `239b938e`, меняет только тест и для установки R2
не предназначен; рабочая система не затрагивалась.

| Поле | Закреплённое / фактическое значение |
| --- | --- |
| ID | `p1-spare-profile-xray-2026-12-28-8a6def83` |
| SHA ТЗ / SHA-256 карточки | `fcf3bb95ace530a29852db8622e33da36371f158` / `e1159aed098902b1e58450d3dc6e097a11491285e479b71130fcd4877f10fa4b` |
| Кандидат | `8a6def8365d1d6b77fb9979e6ac5e28ae3f78975` |
| Родитель / основа бандла | `0162c1bf70270ad741cd74df5cd51c6ad77979b9` / `0162c1bf70270ad741cd74df5cd51c6ad77979b9` |
| Ветка и SHA-256 бандла | `refs/heads/codex/spare-profile-xray-20261228`; `b076dd5e727873fae0ed0080017239ed7d0a7667d6e44247e0fa667f50adc2b5` |
| `candidate.tar` / `parent.tar` | `9c4326e06663e48bcad8a0bc57d716fee5186a59de12a6d624063a79d1e8b3f8` / `a272cd5f43e5c82c17037dfb40b3d5f55c7a4c639f1f660c9450e1216eaed862` |
| Отчёт R1 (series, apply-R11) / его ТЗ | `3aba968858c8d4dc18a27823172bf7b527d20c6f` / `46bdc42ad47150e750b6dbee326d6b522ea6b3b1`; MD `8045e1b1146974796de40388d5537087d368d5422297c62bc49bbe72b03d646c`, JSON `6e23d50e161428dfa69eade3352b166f1f6830dd283a98f96c7db688ff5f4e32` |
| Отчёт преддопуска R1 (recovered-quiet) | `787b6c57094b18847d844641aab5a76cd46a8ed2`; MD `09ca3d0a…`, JSON `5fa30e66…` |
| TREE / identity | `identity.json` `f20a1f62a9c0e8ac1ef84cf5b53ea853aa619409447a8f8da9ac65a1e9e8d5c4a6`; `files` `9ec63088755aa296aeac48de2ae9fe90ff6ebafac5c7bdc65c78ec55f6dc37e1` (1 файл: `tests/test_spare_profile_series.py`); `release-files` пуст; `names` 38 (`3ece6640f77f8e7511e14abaf49a6fc85cbb1faf65ad9d9bbdaef24df6f5fda8`); `target...candidate` = `0←78`; `release_changed=[]`; `reference_r2` `2adffdd9…` (справочно) |
| Xray / геоданные | Xray 26.11.9 `e87bce58…`; geoip.dat `283119b5…`; geosite.dat `daaae976…`; архив не использовался (передан готовый ELF с геоданными рядом) |
| Входы (10) | `candidate.tar` `9c4326e0…`, `parent.tar` `a272cd5f…`, `names` `3ece6640…`, `files` `9ec63088…`, `release-files` `e3b0c442…` (пуст), `previous.json` `6e23d50e…`, `health.json` `5fa30e66…`, `xray` `e87bce58…`, `geoip.dat` `283119b5…`, `geosite.dat` `daaae976…`; `sources.sha256` `fe61ae77…` |
| Время отчёта | `started_at_utc=2026-12-28T10:34:00Z`, `finished_at_utc=2026-12-28T10:37:32Z` |

## Результаты по этапам

| Этап | Итог | Фактические данные |
| --- | --- | --- |
| `PIN` | **PASS** | `10:34:00–10:34:08Z`; `task^=3aba9688`, `prev^=1c3c4735`, `prev^^=46bdc42a`, `base^=239b938e`, `prev^^^=e22ea99f`, `prev^^^^=00773809`; карточка, бандл, series-отчёт (`3aba9688`), recovered-quiet-отчёт (`787b6c57`), `previous.json` (`6e23d50e…`), `health.json` (`5fa30e66…`), `candidate.tar`, `parent.tar`, `files` (1), `names`, `heads` сверены; refs совпали; демон кандидата и родителя совпал (`cmp`) |
| `TREE` | **PASS** | 1 изменённый файл — только `tests/test_spare_profile_series.py`; дельта поставки нулевая; от v0.2.0 — 38 имён; `target...candidate` = `0←78` |
| `TARGET_HEADS` | **MATCH** | `main` и `integration/proton-ui-20261211` = `30bff0ad…`; ref кандидата = `8a6def83…` |
| `INPUTS` | **PASS** | 7 входов на входе; после добавления Xray и геоданных — 10 входов, `sources.sha256` `fe61ae77…`; все SHA сверены; `cmp` Xray/геоданных в `xray` и `input` совпал |
| `SERIES` | **PASS** | `10:34:08–10:35:03Z`, `RC=0`, 55 с; **3/3 passed** (JUnit `fed3d2e0…`); по размерам: 3 — пробы 11, обучено 2, возвращено 1, сборки 8, применения 8, отбрасывания 0, раунды `[2,2,2,1,1]`; 12 — пробы 44, обучено 8, возвращено 4, сборки 8, применения 8, отбрасывания 0; 36 — пробы 132, обучено 24, возвращено 12, сборки 8, применения 8, отбрасывания 0; значения совпали с `rows` отчёта `3aba9688` (кроме ожидаемых применений/отбрасываний: 8/0) |
| `FOCUS` | **PASS** | `10:35:03–10:35:35Z`, `RC=0`, 32 с; **13/13 passed** (JUnit `839c2551…`) |
| `CONTRACTS` | **PASS** | `RC=0`, 10,31 с: **358/358 passed**, 0 failed/skipped; группы: `test_release_health_watch` 103, `test_release_stable_health` 92, `test_release_measured_health` 38, `test_release_systemd_recheck` 18, `test_release_archive_window_readiness` 53, `test_rotation_journal` 32, `test_release_window_archives` 22; 10 mobile; CLI-регрессия пройдена; `JUnit` `7b6db078…` |
| `XRAY` | **PASS** | Локальный Xray из принятого комплекта: `xray version` → `Xray 26.11.9 (Xray, Penetrates Everything.) 676eaf6 (go1.27.3 linux/amd64)`; SHA-256 `xray` `e87bce58…`, `geoip.dat` `283119b5…`, `geosite.dat` `daaae976…` совпали с закреплёнными; версия 26.11.9 подтверждена |
| `NATIVE` | **PASS** | `10:35:51–10:37:01Z`, `RC=0`, 70 с; **5/5 passed**, 0 failed/skipped (JUnit `e23dc65f…`): `test_xray_accepts_spare_profile_batches[3/12/36]` — по **8** проверенных конфигураций на размер, всего **24** конфигурации; `test_fragment.py::test_xray_accepts_the_config_with_fragmenting` — **passed**; `test_fragment.py::test_xray_accepts_managed_finalmask_and_xhttp_xmux` — **passed** (оба ранее пропущенных теста закрыты) |
| `READINESS` / `HOST_READY` / `APPLY` / `HOST_SUDO` | **SKIPPED / BLOCKED / SKIPPED / SKIPPED** | новый преддопуск, установка, `sudo` и откат не запускались; `install_possible=false`; рабочая система не затрагивалась |

## Нативная проверка Xray (кратко)

- **Комплект:** локальный Xray 26.11.9 (`e87bce58…`) и геоданные (`283119b5…`,
  `daaae976…`) из принятого локального комплекта; архив `Xray-linux-64.zip` не
  использовался, передан готовый ELF с `geoip.dat`/`geosite.dat` рядом; все SHA-256
  совпали, версия подтверждена.
- **Конфигурации:** в каждой серии проверки шли в порядке применения; для 3, 12 и 36
  запасных проверено по 8 конфигураций (включая возврат к базе) — всего 24; все приняты
  штатным Xray. Два отдельных теста `test_fragment.py` (fragmenting и managed
  finalmask/xhttp xmux) прошли — ранее они пропускались из-за отсутствия `XGW_XRAY_BIN`.
- **Границы:** валидатор XGW в режиме обычного пользователя исключает вход TUN; результат
  подтверждает приём конфигураций валидатором, без запуска туннеля и без измерения времени
  применения на рабочем шлюзе. Проверка выполнена на изолированном стенде с подменёнными
  ядрами, подписками, часами и сетью; рабочие файлы, журнал, службы и сеть не затрагивались.

## Свидетельства и SHA-256

| Свидетельство | SHA-256 |
| --- | --- |
| `run.log` / `identity.json` / `heads` / `files` / `release-files` / `names` | `1aa7bf4e2007211fde72251bbf0cfa532e65915b75348cea8bc680c27478a749` / `f20a1f62a9c0e8ac1ef84cf5b53ea853aa619409447a8f8da9ac65a1e9e8d5c4a6` / `f6d1eeac2256f97e230a737e5c6fdbd0c084b17144047dbe1a430bb27464c544` / `9ec63088755aa296aeac48de2ae9fe90ff6ebafac5c7bdc65c78ec55f6dc37e1` / `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` / `3ece6640f77f8e7511e14abaf49a6fc85cbb1faf65ad9d9bbdaef24df6f5fda8` |
| `previous.json` / `input/sources.sha256` | `6e23d50e161428dfa69eade3352b166f1f6830dd283a98f96c7db688ff5f4e32` / `fe61ae77a4f7b5f64425b89a081f4f385e91974d4327ceae7eee6ba0eb8e0e3a` |
| `xray` / `geoip.dat` / `geosite.dat` | `e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d` / `283119b5c7679d3cc9a750e1b6da693ecfd42e5d5036b57f0c2d0505f76e36f4` / `daaae9760ab5e687845817967257a6e9883d42ac9c09f4b774a32bd5cb39b4d7` |
| `series.xml` / `series.log` | `fed3d2e0a012febe9070ceb67bd2bb3d25af4e98dd397c162dac859d058d1fb9` / `0f2b31072c8431aa371c9352ae8d2461e43add77f6237bf65a9506ddc09eb6d2` |
| `focus.xml` / `focus.log` | `839c2551d32207ee5f1dabca2f48f2284d58911c7eeeb0a4bf35fb0554e333fd` / `499fcf7aa924af8c33be9be8ad911444c81f13cf60d0c1a7bf088b524bda56a1` |
| `contracts.xml` / `contracts.log` | `7b6db07832455487fb17dca87c52f6c847d1f841c9730d08bcda536eb0a3c5e6` / `4efd3e223aaedd8d98c670d08b2e47780485aa210d3ba8e64aa1193601e474cd` |
| `native.xml` / `native.log` | `e23dc65fd8c199286a0860af052e793df8acbd576fec66da492fa89b292e4159` / `dab9dcfd076ce302d1559425fbcd17404cb87504c9cd6dcc9efca1764cda0349` |
| `xray-version.log` / `native-check.log` / `series-check.log` | `d9fc920ff83100a2f0f68e188017b579ab623a6030ee4d15b06a7460dc5365a4` / `54fef818d63d97349c59f89e9075c166212900fb05cdb8efa7f5826b4a0093fa` / `e28375830e78bf141be835cbc577bdc321b36adbca8dcaf497d9bc0a34200165` |

Входы (10 файлов), `identity.json`, `heads`, `files`, `release-files`, `names`,
`previous.json`, JUnit/логи `series`/`focus`/`native`, `contracts.xml`/логи,
`xray-version.log`, `native-check.log`, `series-check.log` и `sources.sha256` сохранены
локально; в публикацию не входят. В отчёте нет адресов, имён, идентификаторов, путей,
настроек, ключей, XML, логов, снимков и отдельных замеров. Каталог `pin` удаляется после
публикации; код, планы и старые отчёты не менялись.

## Вывод

`PIN=PASS`, `TREE=PASS` (только `tests/test_spare_profile_series.py`, дельта поставки
нулевая, 38 имён, `TARGET_HEADS=MATCH`), `INPUTS=PASS`. `SERIES=PASS` **3/3** (8 сборок,
8 применений, 0 отбрасываний в каждой; пробы 11/44/132; обучено 2/8/24; возвращено 1/4/12;
раунды `[2,2,2,1,1]`), `FOCUS=PASS` **13/13**, `CONTRACTS=PASS` **358/358**.
`XRAY=PASS` (26.11.9, SHA-256 подтверждены), `NATIVE=PASS` **5/5**: 24 конфигурации
(по 8 на 3/12/36 запасных) и оба теста `test_fragment.py` приняты штатным Xray.
`READINESS`, `HOST_READY`, `APPLY`, `HOST_SUDO` — пропущены; `install_possible=false`; итог
задания — **PASS**. Установка R2 не выполнялась; рабочая версия и состояние ThinkCentre не
изменены.
