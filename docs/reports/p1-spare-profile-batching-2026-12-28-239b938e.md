# ThinkCentre · P1 · Объединение смен профилей запасных при фоновой сборке (итог: PASS)

**Итог: PASS — привязка и изолированное воспроизведение выполнены: на неизменённом родителе
новая фикстура подтвердила дефект (первая сборка получает `discard=True`, тест падает на
`not job.discard`); на кандидате все 13 новых случаев прошли: три запасных дают 2 сборки,
2 применения и 0 отбрасываний, первый профиль применяется отдельно, остальные два
объединяются в следующей сборке; прежние группы регрессии на родителе и кандидате совпали
(539 → 552 случая, +13), 358 контрактов наблюдения прошли.**
`PIN=PASS`; `TREE=PASS` (2 изменённых файла, 1 изменение поставки `src/xgw/daemon.py`,
38 имён от v0.2.0); `TARGET_HEADS=MATCH`; `INPUTS=PASS`; `REPRO=PASS` (ожидаемый отказ
родителя); `FOCUS=PASS` (13/13); `PARENT=PASS` (537/539, 2 пропуска); `REGRESSION=PASS`
(550/552, 2 пропуска); `COMPARE=PASS` (OLD 539, NEW 13); `CONTRACTS=PASS` **358/358**;
`READINESS=SKIPPED`; `HOST_READY=BLOCKED`; `APPLY=SKIPPED`; `HOST_SUDO=SKIPPED`;
`install_possible=false`; `OVERALL=PASS`. Кандидат изменяет код демона и для установки R2 не
предназначен; рабочая система не затрагивалась.

| Поле | Закреплённое / фактическое значение |
| --- | --- |
| ID | `p1-spare-profile-batching-2026-12-28-239b938e` |
| SHA ТЗ / SHA-256 карточки | `33e199ed20faa1c0c0f50cfc3bb888d25f87a548` / `06ebb4d5c8eb45b67ed68bb802870fa0cea2442d69e4412380bf84d2b63344c5` |
| Кандидат | `239b938e736e768b6b52371dcbb7e35f39f37a6f` |
| Родитель / основа бандла | `75272266c322da657b2b4d0071f8a2691d01f4b0` / `75272266c322da657b2b4d0071f8a2691d01f4b0` |
| Ветка и SHA-256 бандла | `refs/heads/codex/spare-profile-batching-20261228`; `6f7289d097a1b48b9230bc56f868b2dc5c53a2ff0ebb483d238c45a2833c09d6` |
| `candidate.tar` / `parent.tar` | `536e4c115a40406c8a65006dac9d066cb04092ae4b8fd2f09a98db77359792b7` / `d3a4c0709467471109bbd7a7208efeb1a5204baa8e69a2da49bb2b93d8534d7b` |
| Отчёт R1 (apply-R10) / его ТЗ | `0d0805a1876b516175e91fe077391fcbcfc85533` / `176ba6f0ff1590da47faf0736d8cd42d6ae9b7bc`; MD `b9f7ad9894b426996cf85f37767ad76fb599a0e62a62146cad615ff5a5754de5`, JSON `bf2d1e4af4a629f3f2f35d98f2e1dfbead55c57ef187f1762e64b42efe103522` |
| Отчёт преддопуска R1 (profile-history) | `787b6c57094b18847d844641aab5a76cd46a8ed2`; MD `09ca3d0a…`, JSON `5fa30e66…` |
| Поставка / изменённые файлы | 2 файла: `src/xgw/daemon.py`, `tests/test_dualcore.py`; выпуск изменён только `src/xgw/daemon.py`; 38 имён от v0.2.0; `candidate_only=76`; `reference_r2` `2adffdd9…` (справочно) |
| TREE / identity | `identity.json` `aee06d53e2258b883ea66014beca028d21e992d896155f9ef4152650cd7b7ad6`; `files` `b8bd5899e109f7562b5a079cfd33d2211b3d729c80a76e2a332e72685ceb7605`, `release-files` `2de88a31797dee2bf6e43e73b54478abe90aeafd7c22250fe9296047376045ae`, `names` `3ece6640f77f8e7511e14abaf49a6fc85cbb1faf65ad9d9bbdaef24df6f5fda8`, `heads` `4d375ac6485057eea6aca9b1e4e7318d506b2d100b1950a2525dd69b0aedd532` |
| Входы (7) | `candidate.tar` `536e4c11…`, `parent.tar` `d3a4c070…`, `names` `3ece6640…`, `files` `b8bd5899…`, `release-files` `2de88a31…`, `previous.json` `bf2d1e4a…`, `health.json` `5fa30e66…`; `sources.sha256` `d1ec5d8c…` |
| Время отчёта | `started_at_utc=2026-12-28T08:36:15Z`, `finished_at_utc=2026-12-28T09:05:19Z` |

## Результаты по этапам

| Этап | Итог | Фактические данные |
| --- | --- | --- |
| `PIN` | **PASS** | `08:36:15–08:36:21Z`; `task^=0d0805a1`, `prev^=d4c869f3`, `prev^^=176ba6f0`, `prev^^^=a4681b41`, `prev^^^^=787b6c57`; карточка, бандл, profile-history-отчёт (`0d0805a1`), recovered-quiet-отчёт (`787b6c57`), `previous.json`, `health.json`, `candidate.tar`, `parent.tar`, `files` (2), `release-files` (`src/xgw/daemon.py`), `names`, `heads` сверены; refs кандидата и целевых веток совпали; `repro` = родитель с заменённым `tests/test_dualcore.py`, `cmp` совпал |
| `TREE` | **PASS** | 2 изменённых файла; ровно 1 изменение поставки (`src/xgw/daemon.py`); от v0.2.0 — 38 имён; `target...candidate` = `0←76`; поставка не затронута |
| `TARGET_HEADS` | **MATCH** | `main` и `integration/proton-ui-20261211` = `30bff0ad…`; ref кандидата = `239b938e…` |
| `INPUTS` | **PASS** | 7 входов; `sources.sha256` `d1ec5d8c…`; `candidate.tar` 51,8 МБ, `parent.tar` по SHA `d3a4c070…`; `cmp` `repro` и `parent` по `daemon.py` и тесту совпал |
| `REPRO` | **PASS (ожидаемый отказ)** | `08:36:21–08:36:30Z`, `RC=1`, 9 с; 1 случай `tests/test_dualcore.py::test_spare_trials_share_the_next_build_without_discarding_the_first` — **failure**; строка отказа: `tests/test_dualcore.py:302: assert dual._build is job and not job.discard and dual._build_next is None` → `assert (… and not True)`; первая сборка помечена `discard=True`; из-за короткого замыкания проверка `_build_next is None` в этом прогоне не вычислялась; ожидаемое поведение — первая сборка не отбрасывается, два запроса запасных объединяются в следующую сборку |
| `FOCUS` | **PASS** | `08:36:30–08:36:58Z`, `RC=0`, 28 с; **13/13 passed**, 0 failed/skipped (JUnit `394b07a7…`); сценарий трёх запасных: **2 сборки, 2 применения, 0 отбрасываний**; первый профиль применён на первой сборке, второй и третий профили — вместе в следующей сборке; сохранены пробы всех трёх (`_profile_trial` = `_saved["trials"]` = 3); пробы неприменённого профиля не ставились; отложенный запасной исключён из выбора при старом успехе; повторная проверка роли/профиля/порта (4 варианта: `promoted`, `removed`, `profile`, `port`) отменяет отправку; срочный запрос участника прерывает сборку и сохраняет приоритет, запасной остаётся отложенным; отключение авто-режима снимает отложенное решение; отложенный запасной не ставится поверх существующей очереди; повторная проверка профиля ждёт текущую сборку; сохранённая проба не воспроизводится во время сборки профиля; отклонённая пакетная заявка не записывает неприменённую пробу; скан во время сборки сохраняет следующую пробу |
| `PARENT` | **PASS** | `08:36:58–08:50:29Z`, `RC=0`, 811 с; **539 случаев: 537 passed, 2 skipped** (JUnit `34a06b80…`); оба пропуска — нативные тесты `tests/test_fragment.py::test_xray_accepts_the_config_with_fragmenting` и `::test_xray_accepts_managed_finalmask_and_xhttp_xmux`, причина «нужен Xray (XGW_XRAY_BIN)»; обязательные 358 контрактов в этот набор не входят |
| `REGRESSION` | **PASS** | `08:50:29–09:04:13Z`, `RC=0`, 824 с; **552 случая: 550 passed, 2 skipped** (JUnit `8ebd0d6d…`); те же 2 пропуска с той же причиной; иных отказов/пропусков нет |
| `COMPARE` | **PASS** | `COMPARE=PASS OLD 539 NEW 13`: все 539 имён и исходов родителя сохранены в кандидате (537 passed + 2 skipped), добавлены ровно 13 новых случаев `tests/test_dualcore.py` (все passed); 2 пропуска — отсутствие Xray, не регрессия |
| `CONTRACTS` | **PASS** | `RC=0`, 8,90 с: **358/358 passed**, 0 failed/skipped; группы: `test_release_health_watch` 103, `test_release_stable_health` 92, `test_release_measured_health` 38, `test_release_systemd_recheck` 18, `test_release_archive_window_readiness` 53, `test_rotation_journal` 32, `test_release_window_archives` 22; 10 mobile; CLI-регрессия пройдена; `JUnit` `28f77d0d…` |
| `READINESS` / `HOST_READY` / `APPLY` / `HOST_SUDO` | **SKIPPED / BLOCKED / SKIPPED / SKIPPED** | новый преддопуск, установка, `sudo` и откат не запускались; `install_possible=false`; рабочая система не затрагивалась |

## Воспроизведение и проверка механизма

- **Дефект старого кода подтверждён:** в `repro` (родитель + новый тест) второй запрос
  запасного приводит к `discard=True` у первой сборки; тест падает на утверждении
  `assert dual._build is job and not job.discard and dual._build_next is None`
  (`tests/test_dualcore.py:302`). Точная строка отказа — в JUnit/логе `repro`; ожидалось, что
  первая сборка не будет отброшена, а два запроса запасных объединятся в следующую сборку.
- **Кандидат исправляет механизм:** три запасных → две сборки, два применения, ноль
  отбрасываний; первый профиль применяется отдельно, второй и третий — пакетом в следующей
  сборке; пробы сохраняются только для применённых профилей; отложенный запасной исключается
  из выбора по старому скану и повторно проверяется (роль, профиль, порт) перед отправкой;
  срочный запрос участника сохраняет приоритет; при смене режима или исчезновении сервера
  отложенное решение снимается.
- **Регрессия:** одинаковые группы (7 файлов) на неизменённом родителе и кандидате; 539
  случаев родителя полностью сохранены, 13 новых случаев добавлены; 2 пропуска в обоих
  наборах — отсутствие нативного Xray, не связано с изменением. Обязательные 358 контрактов
  наблюдения выполнены отдельно на кандидате и прошли.
- **Границы:** всё выполнялось в изолированных каталогах от обычного пользователя, без
  доступа к рабочим файлам, журналу, службам и сети; кандидат меняет код демона и не
  предназначен для установки R2. Рабочая версия `b5cbbdeb`/v0.2.0 и состояние ThinkCentre не
  изменялись.

## Свидетельства и SHA-256

| Свидетельство | SHA-256 |
| --- | --- |
| `run.log` / `identity.json` / `heads` / `files` / `release-files` / `names` | `3677ca8b2b546a3747790dcc3cab210dd755f803d029b3d4f110d76eaea947e8` / `aee06d53e2258b883ea66014beca028d21e992d896155f9ef4152650cd7b7ad6` / `4d375ac6485057eea6aca9b1e4e7318d506b2d100b1950a2525dd69b0aedd532` / `b8bd5899e109f7562b5a079cfd33d2211b3d729c80a76e2a332e72685ceb7605` / `2de88a31797dee2bf6e43e73b54478abe90aeafd7c22250fe9296047376045ae` / `3ece6640f77f8e7511e14abaf49a6fc85cbb1faf65ad9d9bbdaef24df6f5fda8` |
| `previous.json` / `health.json` / `input/sources.sha256` | `bf2d1e4af4a629f3f2f35d98f2e1dfbead55c57ef187f1762e64b42efe103522` / `5fa30e664373f45f4276a4e0fe2bbcd3e0de2877924d9bad1d3f35e308d49ab7` / `d1ec5d8cb3c42c625bcc8d85b163ee9b2eec40d92c7f7aa280e84082e54535f0` |
| `repro.xml` / `repro.log` | `2a0eb46cda4c44aec11667736b7c70d083480241a7a77092a2ed12b445305d75` / `4c677d57ce1c2e991ce82140fed181c3a203e57ca8831869c9d8c5c919f709e1` |
| `focus.xml` / `focus.log` | `394b07a778950a8f0e6e0d05e6c68ccdd8ddbf4b4b04caa38558df1e2499b4ee` / `2e084f02961b249f322068749aba794052c14acd20cd64e0e3c1696cc94af3dc` |
| `parent.xml` / `parent.log` | `34a06b803548afadc5759e9c4f7bdc67966b16a6244304d6560ef3cf60174a92` / `829d9443d384e743a41c5ee8d8428b5c867dd0eeee4ca22c8375b5ce1b713ff6` |
| `regression.xml` / `regression.log` | `8ebd0d6d101af6b6e52a0a6650f445b189d9f983fc6ade39db76c426a0774bd3` / `5df183e760a7ab3e8a67b528374b5cfd397b8fd00ce5f266b326e2473ad9db29` |
| `compare.log` / `contracts.xml` / `contracts.log` | `1ed46b956687e697c44e7efb48d75cc87e15fc950ede33f9309e67b6baaf19ce` / `28f77d0d08ad1cb65ddd308fcf4fcc04547be05d3ff025bd3b022a732c5fcaf6` / `d73773c3f1434163c343b21708526af096222c2a29bede4356b2092a9d7326a1` |

Входы, `identity.json`, `heads`, `files`, `release-files`, `names`, `previous.json`,
`health.json`, JUnit/логи четырёх прогонов, `compare.log`, `contracts.xml`/логи и
`sources.sha256` сохранены локально; в публикацию не входят. В отчёте нет адресов, имён,
идентификаторов, путей, настроек, ключей, XML, логов, снимков и отдельных замеров.
Каталог `pin` удаляется после публикации; код, планы и старые отчёты не менялись.

## Вывод

`PIN=PASS`, `TREE=PASS` (2 изменённых файла, 1 изменение поставки `src/xgw/daemon.py`,
38 имён от v0.2.0, `TARGET_HEADS=MATCH`), `INPUTS=PASS`. `REPRO=PASS`: старый код помечает
первую сборку `discard=True` и падает на `not job.discard` (строка 302 `tests/test_dualcore.py`).
`FOCUS=PASS` (13/13): на кандидате три запасных дают 2 сборки, 2 применения, 0 отбрасываний,
пробы сохраняются только для применённых профилей, отложенные запасные проходят повторную
проверку, срочный участник сохраняет приоритет. `PARENT=PASS` (537/539, 2 пропуска из-за
отсутствия Xray), `REGRESSION=PASS` (550/552, те же 2 пропуска), `COMPARE=PASS` (OLD 539,
NEW 13), `CONTRACTS=PASS` **358/358**. `READINESS`, `HOST_READY`, `APPLY`, `HOST_SUDO` —
пропущены; `install_possible=false`; итог задания — **PASS**. Установка R2 не выполнялась;
рабочая версия и состояние ThinkCentre не изменены.
