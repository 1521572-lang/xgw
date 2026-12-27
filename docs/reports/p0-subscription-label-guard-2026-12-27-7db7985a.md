# ThinkCentre · P0 · Выбор живых серверов подписок и новая сборка (итог: FAIL по регрессии)

**Итог: FAIL — FOCUS и HEALTH пройдены, привязка и D-перепаковка успешны, но REGRESSION завершился 4 отказами и зависанием (RC=124); установка не разрешена.**
`PIN=PASS`, `TREE_DELTA=PASS` (ровно 11 изменённых поставляемых файлов из 710,
`TREE` rc=2 ожидаемо, поставка требует новой приёмки), `TARGET_HEADS=MATCH`;
`FOCUS=30/30`, `HEALTH=235/235`; `REGRESSION` — 4 падения в
`test_map_markers_follow_visible_recent_servers` (все четыре сценария) и
зависание на `test_faster_spare_is_promoted_and_becomes_the_main` до
45-минутного тайм-аута (`rc=124`, 402 passed / 4 failed из 774 выбранных,
368 не выполнены, XML не создан). D: две независимые перепаковки совпали
побайтно — `841f1a27…`, 2 224 423 байта; контрольный sidecar и аудит
`FILES=725 CHANGED=35` (точно список `names`); `SHUTDOWN=PASS`. B: на хосте
установлен старый файл списка (совпал с target `30bff0ad`, не с base и не с
кандидатом); полного снимка панели нет — `PANEL=NOT_AVAILABLE`,
`COUNT_MATCH=UNCONFIRMED`; применённый счётчик неполный и не равен размеру
подписки. `HOST_READY=BLOCKED`, `APPLY=SKIPPED`; рабочий шлюз не изменялся.

| Поле | Закреплённое / фактическое значение |
| --- | --- |
| ID | `p0-subscription-label-guard-2026-12-27-7db7985a` |
| SHA ТЗ / SHA-256 карточки | `eef19326aadab659984a1d44faa9a75d393f9684` / `ddf45b1eba51b4dd04322b39eac7c73c3b884706e41b273d163a7b63d8fcf051` |
| Кандидат | `7db7985abd5ec88cd90a7141daf05dfbc6f0e48a` |
| Родитель / основа бандла | `f7ac940edf4b6f7480903725e021713568b730d8` / `2f85e6b0f7d6a1383cc0d92ae4a9754a0030a2c4` |
| Ветка и SHA-256 бандла | `refs/heads/codex/subscription-label-guard-20261227`; `9c935006fc900078e68db9eb8b5185f03a793615463f1cd6f1e40b634bda690a` |
| `candidate.tar` SHA-256 | `382eedc5e256e31464ccba31190264a78337c00cd8ee6d242e60b4d600c2eee7` |
| `parent.tar` / `base.tar` | `c7e8ac39ddb3a8a132a7867a0bf2233bcfb456f3fc5b767ec3ad6f81e4270157` / `907fb0f197e67bf148927357308bdbcd015d98bc53a0173dd67163cce81efff7` |
| Предыдущий отчёт / ТЗ | `7def03878381cbbf53af8cbef1ee466a5a60b723` / `8cd606f7a873818a6f13677023a439341a2d9da4`; MD `5d5c352a22c010987e032f1b917d97488ea88c9057bacc92dfda791f9bd312b2`, JSON `2217e16995eb43ca11f77879b90def560be020277db1c885932a525a2560bce2`; пара этого ТЗ на GitHub до старта отсутствовала |
| TREE_DELTA / identity | `TREE_DELTA=PASS`; `tree.json` `74698018df580c6fb2cf61684aafee2ed12526d3f5e9f5facab03052cbdcf1a2`, `identity.json` `b3c570bcc60c230c103f84f0ced9ca109050f7f53c6a5febab48488ac7ddec25`; `files` `7eb7ef40fab060ce30438086991c6dcd8610104f1e44d0f2b9b572fb4dc79bf0` (20 изменённых файлов), `ship` `968facf1cb38abfb1dde67e2c63b3b8780f0df13d5eb528934f7c60e73305fda` (11), `names` `485b0bc4689599dafbf8a6fe06c4928af64f6997099586f6a98ae85c3ed8cc06` (35); `TREE` `ok=false`, `accepted_history` candidate_only=2, target candidate_only=57; `release_inputs.changed` = ровно 11 поставляемых файлов |
| Целевые ветки | `main` и `integration/proton-ui-20261211` = `30bff0adb238e87b833bdc267fc7cb5741235d5e` (`MATCH`); ref кандидата = `7db7985a…` |
| Входы VM (4) | `candidate.tar` `382eedc5…`, `ship` `968facf1…`, `names` `485b0bc4…`, `baseline.tar.gz` `ae5c6b30…` (2 210 773 байта) |
| Окно VM | `2026-12-27T11:59:04Z`–`12:49:38Z` (3034 с), `QEMU_RC=0`; гость `12:01:36–12:49:22Z`; `SHUTDOWN=PASS` |
| Время отчёта | `started_at_utc=2026-12-27T11:56:30Z`, `finished_at_utc=2026-12-27T12:53:27Z` |

## Результаты по фазам

| Фаза | Итог | Фактические данные |
| --- | --- | --- |
| `PIN` | **PASS** | `11:56:30–11:56:52Z`; `task^=7def0387`, `prev^=17742c4f`, `prev^^=8cd606f7`; карточка/бандл/предыдущие отчёты/бандл R2 сверены; `candidate.tar`, `parent.tar`, `base.tar`, `files`, `ship`, `names`, `tree` — суммы совпали; `TREE` rc=2 ожидаемо; `TREE_DELTA=PASS` (11=new ship; `names`=35; 710/710) |
| `TARGET_HEADS` | **MATCH** | обе ветки `30bff0ad…`; ref кандидата `7db7985a…`; движения нет |
| `INSTALLED_LIST` | **MATCH_TARGET** | установленный файл списка: `d4ebd997…` = target `30bff0ad…`; base `4cad644b…` и кандидат `319eb341…` отличаются; на хосте старый код списка, не кандидат. Файл только читался |
| `APPLIED_ONLY` | **OBSERVED** | аудит применённых данных со статуса: 2 группы, 125 и 53 строки (178 строк — не размер подписки), отвечают 8 и 44 (52; участники 1+1, запасные 7+43), помечено 116+1, `positive_but_not_current` 1, `dead_members` 0, `unmeasured` 0, дублей 0, `spares_failed` 0/8, без скана 0/0, `enabled_before=null`, `retained=null`, `waiting=null`; `scope=applied_only`, `status=OBSERVED` |
| `PANEL` | **NOT_AVAILABLE** | приватный снимок полной панели не предоставлялся и не извлекался из браузера/сеанса; `rows` и `enabled_before` пользователя недоступны |
| `COUNT_MATCH` | **UNCONFIRMED** | полного снимка панели нет, установлен старый файл списка; сверить пользовательский счётчик (126 записей/125 включённых/15 ответов/12 после изменения) и прежние цифры нельзя; `COUNT_MATCH=UNCONFIRMED`; способ сравнения с другим клиентом не критерий |
| `PRIOR_OBSERVATION` | **PASS** | приватный `result.json` R2 (`606ba457…`) не пересоздавался; `summarize_blockers`: complete — 30 чтений, `without_issues=21`, `healthy_with_issues=7`, `unavailable=2`, `unmeasured=2`, `assembly_not_idle=7`, `assembly_only=5`, `changed_config=7`, `degraded_changed_config=1`; checkpoint — 81, `without_issues=60`, `healthy_with_issues=12`, `unavailable=9`, `unmeasured=3`, `assembly_not_idle=11`, `assembly_only=9`; repeat — 10, `without_issues=9`, `healthy_with_issues=1`, `assembly_not_idle=1`, `assembly_only=1`. Счётчики пересекаются; исторические снимки допуска не дают |
| `FOCUS` | **PASS** | 30/30 passed, 62,38 с, 0 failed/skipped; `test_subscription_access` 26, `test_panel` 2, `test_daemon_main` 1, `test_vpn_ui_dashboard` 1; Qt offscreen без пропуска, все 4 адресных случая |
| `HEALTH` | **PASS** | 235/235 passed, 21,57 с, 0 failed/skipped; группы: `test_release_health_watch` 48, `stable_health` 58, `measured_health` 38, `systemd_recheck` 18, `archive_window_readiness` 53, `rotation_journal` 20 — сумма 235 |
| `REGRESSION` | **FAIL** | **rc=124** (45-минутный тайм-аут); собрано 778, исключено 4 (уже проверены в FOCUS), выбрано 774; до остановки: **402 passed, 4 failed** (406 попыток, 52%), 368 не выполнены; XML не создан (pytest убит до summary). Первый отказ — `test_map_markers_follow_visible_recent_servers` (все 4 параметра: history/search/source/new-session; 7 успешных тестов файла до, затем `FFFF`); после остальных файлов — зависание на `test_faster_spare_is_promoted_and_becomes_the_main` (48-й в `test_daemon_main`, после 47 успешных) до тайм-аута. Текст assert не напечатан из-за тайм-аута; первый результат сохранён без повтора |
| `REPACK` | **PASS** | baseline `ae5c6b30…` проверен; две независимые перепаковки (tree1/tree2, `release_repack.py`) — обе rc=0, sidecar `.sha256` проверены, `cmp` rc=0; новый архив `xgw-0.2.0-linux-x86_64-zapret2.tar.gz` SHA-256 `841f1a27fc1de1c62f83062b7a8ee99a5da53347990155b1a0ef915238fd2e91`, 2 224 423 байта; аудит содержимого: **FILES 725 CHANGED 35**, список изменённых точно равен `names` (35); контрольный файл sidecar `cf0c290c…` сохранён приватно |
| `SHUTDOWN` | **PASS** | `QEMU_RC=0`, `qemu-img check` 0, `guest_power_down=true`, IO ошибок 0/0, `reboot: Power down`; выход `12:49:38Z`; внутренний `poweroff` выполнен (fallback `POWEROFF_RC=1` во время идущего выключения) |
| `RUFF` / `NODE_CHECK` | **NOT_AVAILABLE / PASS** | `ruff` в VM отсутствует (не устанавливался); `node --check src/xgw/ui/app.js` — rc=0 |
| `HOST_READY` | **BLOCKED** | установка не разрешена; регрессия C не пройдена, готовность не подтверждалась; рабочий шлюз остаётся на прежней версии |
| `APPLY` / `HOST_SUDO` / `PRIORITY_CHANGE` / `HOST_RELOAD` | **SKIPPED** | установки, настройки, `sudo`, приоритетов, перечитывания и перезапусков не было |
| `LIVE_RUSTDESK` / `LIVE_YOUTUBE` / `DAY_SELECTIVE` | **NOT_RUN** | живые и сетевые проверки не выполнялись; внешняя сеть в VM отключена (`-nic none`, только loopback) |

## Разбор C и D

- **FOCUS и HEALTH — полный успех:** 30/30 и 235/235, все группы совпали с
  ожидаемыми числами; Qt без пропусков; HEALTH — синтетический журнал,
  переполнение/границы/лимиты/закрытый перечень источников проверены тестами.
- **REGRESSION — дефект/регрессия кандидата:** четыре падения одного
  параметризованного теста карты маркеров (`test_map_markers_follow_visible_recent_servers`,
  все сценарии) и незавершение теста
  `test_faster_spare_is_promoted_and_becomes_the_main` (промоушен быстрого
  запасного) до тайм-аута. Это не недоступность окружения: PyQt6/offscreen,
  pytest 8.4.2 и все прежние файлы работали; FOCUS/HEALTH прошли. Первый
  результат не перезапускался; подробности assert недоступны, поскольку
  pytest не дошёл до summary (лог и XMl-отсутствие сохранены).
- **D — успешно, но не закрывает приёмку:** перепаковка использует прежний
  нативный компонент; две сборки идентичны, контрольный sidecar верен,
  изменённые файлы точно совпали со списком `names`; опубликование бинарника
  не выполнялось (архив сохранён приватно). Замечание обвязки: в гостевом
  скрипте inline-аудит тар-содержимого был пропущен (пустой heredoc, rc=0
  без вывода); аудит выполнен на хосте по извлечённому архиву и сохранён
  (`FILES 725 CHANGED 35`), на сами сборки и `cmp` это не влияет.
- **B — ограниченный охват:** установлен старый target-файл списка; полного
  снимка панели нет. Поэтому `APPLIED_ONLY` — только применённые участники и
  запасные из статуса (125+53 строк, 52 отвечают), а не размер подписки;
  `COUNT_MATCH=UNCONFIRMED`; окно GUI не инспектировалось, фильтры не
  переключались. `PRIOR_OBSERVATION` подтвердил прежние агрегаты; повторное
  20-минутное наблюдение не выполнялось.
- **Первый отказ:** фаза `REGRESSION` — первое падение
  `test_map_markers_follow_visible_recent_servers[history]` (все 4 сценария);
  затем зависание `test_faster_spare_is_promoted_and_becomes_the_main` и
  `rc=124` по тайм-ауту. В FOCUS/HEALTH/D отказов нет.

## Свидетельства и SHA-256

| Свидетельство | SHA-256 |
| --- | --- |
| `pin.log` / `identity.json` / `tree.json` / `heads` | `870aed05…` / `b3c570bc…` / `74698018…` / `31764b4c…` |
| `files` / `ship` / `names` / `previous.json` | `7eb7ef40…` / `968facf1…` / `485b0bc4…` / `2217e169…` |
| B: `listing-hashes.txt` / `installed-list.txt` / `applied.json` / `prior-blockers.json` / `host-checks` | `494e953a…` / `1b1bc8a8…` / `b6c9a00d…` / `d1671b77…` / `9d4b5ec0…` |
| оверлей Qt / лог и JSON FOCUS | `7e2435f5…` / `7b8dfb60…`, `a78c1bd7…` |
| лог и JSON HEALTH | `20d40dec…`, `511dafa7…` |
| `REGRESSION.log` / `rc` / `suite-rcs` / `suite-summary.txt` | `419a427f…` / `3f872413…` / `4d46d172…` / `071d285a…` |
| новый архив / контрольный sidecar / аудит перепаковки | `841f1a27…` / `cf0c290c…` / `06a70e16…` |
| `results.sha256` (манифест результата VM) | `0c0174ca…` |
| serial / run-host / `SHUTDOWN.json` / image-check | `0185ec8c…` / `ff056082…` / `b766c513…` / `398e600c…` |

Входы, `identity.json`, `tree.json`, `files/ship/names`, B-агрегаты, логи и
XML FOCUS/HEALTH, `REGRESSION.log` (без XML), манифест VM, приватный новый
архив с sidecar и аудит сохранены локально; сырые XML, журналы, имена,
отпечатки, адреса, пути, снимки и бинарник в публикацию не входят. Временный
каталог PIN удалён после публикации; старые отчёты, планы и код не менялись.

## Вывод

Привязка точна: `PIN=PASS`, `TREE_DELTA=PASS` (11 поставляемых файлов,
новый состав требует новой приёмки), `TARGET_HEADS=MATCH`. B: на хосте
старый target-файл списка; `APPLIED_ONLY=OBSERVED`, `PANEL=NOT_AVAILABLE`,
`COUNT_MATCH=UNCONFIRMED`; `PRIOR_OBSERVATION=PASS`. C: `FOCUS=30/30`,
`HEALTH=235/235`, но **`REGRESSION=FAIL`** — 4 падения карты маркеров и
зависание на промоушене запасного (rc=124, 402 passed / 4 failed, 368 не
выполнены). D: `REPACK=PASS` — две идентичные перепаковки `841f1a27…`
(2 224 423 байта), `FILES 725 CHANGED 35`; `SHUTDOWN=PASS`. Итог задания —
**FAIL** из-за регрессии кода; `HOST_READY=BLOCKED`, `APPLY=SKIPPED`,
`LIVE_RUSTDESK/LIVE_YOUTUBE/DAY_SELECTIVE=NOT_RUN`; установка не разрешена,
рабочий шлюз на прежней версии.
