# ThinkCentre · поставка телеметрии TLS для Selective

Полный цикл для кандидата `eff17262…`: закрепление, сборка архива, контракты, полезная нагрузка
(ровно три файла телеметрии TLS), репетиция перехода в приватном префиксе, допуск рабочей базы и
рабочее окно с перезапуском `xgw.service` по явному согласию владельца. Окно прошло успешно:
`APPLY=PASS`, `WINDOW_RC=0`, контрольный HTTPS `200` до и после, ядра/настройки/слот совпали.
Рабочая диагностика `seqovl` и парные замеры — `NOT_RUN`.

| Поле | Значение |
| --- | --- |
| Задание | `P1-NFQUEUE-SELECTIVE-TLS-ROLLOUT-THINKCENTRE-2026-12-03`, `f830e71091388a993cba279a07ab3e74f1e4e958` |
| Кандидат | `eff172623763099b25565eb1affedb802134ffea` |
| Принятый исходник | `8b3a39a669537737d0625a9c0d2171070e2890d6` |
| Рабочая база | `29b3a5f223474be995aad90dc5e554e20623b728` |
| SHA-256 бандла | `8291ce1fa0fa8da15a7af4e7410f8335719a8a0b649c1e201935764ba47cfa5b` |
| SHA-256 архива | `4f283474ab2a368819fd6ffa1adf9ad9d3f09175769161e06890cc690140430d` (`xgw-0.2.0-linux-x86_64-zapret2.tar.gz`, 2 113 740 байт) |
| ОС | Ubuntu 24.04.5 LTS, amd64 (`x86_64`), Python 3.12.3 |
| Время UTC | 2026-12-03T10:24Z — 10:32Z (окно 10:29:53Z — 10:30:23Z) |
| Согласие на окно | **да** (задание на выполнение получено) |

| Этап | Итог |
| --- | --- |
| `PIN` | **PASS** |
| `BUILD` | **PASS** |
| `PAYLOAD` | **PASS** (628/628, изменено ровно 3 файла, импорт демона) |
| `CONTRACTS` | **PASS** (46 passed) |
| `PRIVATE_SWITCH` | **PASS** (`BASELINE → CANDIDATE → BASELINE`) |
| `PREP` | **PASS** |
| `WINDOW` | **PASS** (`WINDOW_RC=0`) |
| `APPLY` | **PASS** |
| `ROLLBACK` | **NOT_RUN** (не потребовался) |
| `LIVE_SEQOVL` | **NOT_RUN** |

## A. Закрепление и репетиция

| Признак | Значение |
| --- | --- |
| SHA задания | карточка присутствует в закреплённой вершине, TASK совпал |
| SHA-256 бандла | совпал (`sha256sum -c` — `OK`) |
| `git bundle verify` / импорт | `is okay`; `refs/heads/test/nfqueue-selective-tls-rollout-20261203` → `eff17262` |
| Кандидат / родитель | `eff17262` / `8b3a39a6` — совпали |
| Отличие от родителя | в `src`, `packaging`, `third_party`, `vpn_ui`, `config.example.toml` изменений нет (`git diff --exit-code`) |
| Рабочая база | `29b3a5f2…` — предок кандидата |

| Фаза | Результат |
| --- | --- |
| `BUILD` | штатный сборщик, код `0`, архив 2 113 740 байт, SHA-256 `4f283474…`, `.sha256` — `OK` |
| `PAYLOAD` | `628/628` путей базы и кандидата, изменены ровно 3 файла (`SELECTIVE_TLS_FILES`), содержимое совпало с деревом кандидата, нативный комплект валиден, импорт `xgw.daemon` — `PASS` |
| `CONTRACTS` | 46 passed за 10.21 с (`test_install_code_live.py`, `test_install_code_readiness.py`, `test_install_code_runtime.py`, `test_build_release.py`) |
| `PRIVATE_SWITCH` | три перехода `BASELINE → CANDIDATE → BASELINE` в приватном префиксе; контрольные файлы (`config.toml`, `sentinel`) сохранены, launcher печатает `0.2.0`, манифест с `selective_tls_layout` — без расхождений |
| `PREP` | рабочая база `BASELINE` (628 путей), юниты 10/10, launcher и нативный комплект совпадают, `/opt/xgw/lib` — `0755` |

## B. Рабочее окно

**`WINDOW=PASS`, `APPLY=PASS`, `WINDOW_RC=0`.** Помощник выполнен отдельным служебным юнитом
(`Type=exec`, лимит 15 минут), фактически 30 секунд; приватный резерв создан до переключения.
Наблюдённые маркеры:

| Маркер | Значение |
| --- | --- |
| `BEFORE_SLOT` | `green` |
| `HTTPS 200 BYTES …` до и после переключения | `200`, 57 620 байт — оба раза |
| `DAEMON_RESTART` | `PASS CORES=MATCH SETTINGS=MATCH SLOT=green` |
| `INSTALLED_LEASES` | `PASS` |
| `APPLY` | `PASS` |
| `WINDOW_RC` | `0` |

`ROLLBACK` не запускался: переключение и проверки прошли с первого раза. Повторный запуск в том же
окне не выполнялся.

## Состояние после окна

| Признак | Значение |
| --- | --- |
| Версия | `xgw 0.2.0` |
| Установленное дерево против эталонов | `CANDIDATE`: 628 путей, 628 совпадений, изменено 3, `missing/extra/drift` = 0, `code_only=true` |
| Конфигурация | не менялась: `mode=off`, `state=off`, профиль `hostfakesplit_md5`, `fresh`, `policy_matched` |
| Контрольный HTTPS | `200` (87 533 байта), панель — `200` |
| Шлюз | `HEALTHY` с момента перезапуска |
| `HOST_FIELDS` | **DIFFER**: `xgw.service` перезапущен (изменился `InvocationID`) — плановый перезапуск демона по `DAEMON_RESTART=PASS`; `xgw-xray.service` и `xgw-singbox-green.service` — без изменений; поле `ExecMainStartTimestampMonotonic` появилось в снимке «после» (различие схемы снимка, не изменение службы) |

## Первое расхождение

Расхождений нет: `PIN`, `BUILD`, `PAYLOAD` (628/628, 3 файла), `CONTRACTS` (46/46),
`PRIVATE_SWITCH` (3 перехода), `PREP`, окно (`APPLY=PASS`) и послеоконная сверка установленного
дерева (`CANDIDATE`, 628/628) прошли с первого раза. `HOST_FIELDS=DIFFER` объясняется плановым
перезапуском `xgw.service` и различием набора полей в снимках.

## Остаток

- Рабочая диагностика `seqovl` (TLS-таймаут пробы страницы) — в отдельном согласованном окне.
- Профили Selective и рабочие HTTPS-пробы — в отдельном задании после приёмки поставки.
- Парные рабочие замеры, `COMPARE`, `DRAIN`, `LATENCY` — `NOT_RUN`.

## Итог

`PIN` — **PASS**, `BUILD` — **PASS** (архив 2 113 740 байт, SHA-256 `4f283474…`), `PAYLOAD` —
**PASS** (628/628, изменено ровно 3 файла телеметрии, импорт демона), `CONTRACTS` — **PASS**
(46/46), `PRIVATE_SWITCH` — **PASS**, `PREP` — **PASS**. `WINDOW` — **PASS** (`WINDOW_RC=0`),
`APPLY` — **PASS** (контрольный HTTPS `200`/57 620 байт до и после, ядра/настройки/слот `green`
совпали, `INSTALLED_LEASES=PASS`), `ROLLBACK` — **NOT_RUN** (не потребовался). После окна
установлено дерево `CANDIDATE` (628/628), конфигурация не менялась, шлюз `HEALTHY`.
`HOST_FIELDS=DIFFER` — плановый перезапуск `xgw.service`. `LIVE_SEQOVL` — **NOT_RUN**.
