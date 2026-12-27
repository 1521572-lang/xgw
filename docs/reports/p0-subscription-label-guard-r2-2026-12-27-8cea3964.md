# ThinkCentre · P0 · Выбор живых серверов подписки, R2 (итог: PASS)

**Итог: PASS — привязка точна, все 878/878 проверок B и 19/19 проверок C пройдены; рабочее состояние не менялось.**
`PIN=PASS`, `TREE=PASS` (710/710, 0 изменений, 3 файла проверок), `TARGET_HEADS=MATCH`;
B: 16 отдельных процессов, все `rc=0`, 878 уникальных успешных случаев,
`summary.ok=true`, `errors=[]`. Четыре прежних падения карты теперь проходят
(все четыре сценария в `dashboard`, 96/96), `PROMOTION` — 40,79 с (в этих
условиях тайм-аут R1 не повторился), `DAEMON` — 70 passed (1 deselected,
компенсирован отдельным `promotion`). C: архив R1 `841f1a27…` (2 224 423
байта) проверен и дал `PACKED_GUI=PASS`, 19/19 в 8 группах, offscreen 10 /
X11 9; `ARCHIVE/MANIFEST/PREFIX/PACKED_*_BYTES` — совпали, `IMPORTS=INSTALLED_PREFIX`
во всех 8 логах. Оба VM выключены штатно (`SHUTDOWN=PASS`). `HOST_READY=BLOCKED`,
`APPLY=SKIPPED`; установка не выполнялась и не разрешена.

| Поле | Закреплённое / фактическое значение |
| --- | --- |
| ID | `p0-subscription-label-guard-r2-2026-12-27-8cea3964` |
| SHA ТЗ / SHA-256 карточки | `040189681b05144be367d7c8974c36a8a5f646f5` / `ecfa2262514fa4d6822cb494f7399d2fe8847e64dbe73680bb090184152421d8` |
| Кандидат | `8cea396484f2746589df1d64c9ba7e32d5f46ff1` |
| Родитель / основа бандла | `7db7985abd5ec88cd90a7141daf05dfbc6f0e48a` / `7db7985abd5ec88cd90a7141daf05dfbc6f0e48a` |
| Ветка и SHA-256 бандла | `refs/heads/codex/subscription-label-guard-r2-20261227`; `cf3c25a9fb0ef16bac5c54e742d4a6a16eb8fce0c7aabd1b28806f2b875ccf2a` |
| `candidate.tar` SHA-256 | `a30fbd13a239743d00f44550bc88daf8c8a80ec4ff23c5454e04982aae775101` |
| `parent.tar` SHA-256 | `382eedc5e256e31464ccba31190264a78337c00cd8ee6d242e60b4d600c2eee7` |
| Предыдущий отчёт / ТЗ | `17ea37e28f36967f9a5e8820ef2400c4e3d1c6fd` / `eef19326aadab659984a1d44faa9a75d393f9684`; MD `846317ffea73560ac353070277e380f6730474742ec6238a0257737c6bd65026`, JSON `40c5b2df20d6092d4f9f8f08f46f410651825641f2f9bb4ad58ba2d5e6da1901`; пара этого ТЗ на GitHub до старта отсутствовала |
| TREE / identity | `tree.json` `fe37a3eac8b7627918ddd9d21ddca072baaa61c474edc54439e19659f4dc467d`; `identity.json` `9d726d71a084fc2e3e8ab132dc47eecefe3e930ed578594c7437ac6bfbdc72d4`; `TREE=PASS`, 710/710, `changed=[]`; история `1/1/58`; `files` 3 (`0188f1524b9666a3acaed303945032ce7d73ebc97abbe81b7be8a505b9dd0398`), `previous-files` 21 (`7eb7ef40fab060ce30438086991c6dcd8610104f1e44d0f2b9b572fb4dc79bf0`), `names` 35 (`485b0bc4689599dafbf8a6fe06c4928af64f6997099586f6a98ae85c3ed8cc06`) |
| Целевые ветки | `main` и `integration/proton-ui-20261111` = `30bff0adb238e87b833bdc267fc7cb5741235d5e` (`MATCH`); ref кандидата = `8cea3964…` |
| Входы VM (2) | `candidate.tar` `a30fbd13…`; `upgrade.tar.gz` = архив R1 `841f1a27fc1de1c62f83062b7a8ee99a5da53347990155b1a0ef915238fd2e91` (2 224 423 байта) |
| Окно B (VM1) | `2026-12-27T13:25:58Z`–`13:59:10Z` (1992 с), `QEMU_RC=0`; гость `13:29:02–13:58:56Z`; `SHUTDOWN=PASS` |
| Окно C (VM2) | `2026-12-27T14:00:28Z`–`14:06:31Z` (363 с), `QEMU_RC=0`; гость `14:02:45–14:06:19Z`; `SHUTDOWN=PASS` |
| Время отчёта | `started_at_utc=2026-12-27T13:24:13Z`, `finished_at_utc=2026-12-27T14:09:01Z` |

## Результаты по фазам

| Фаза | Итог | Фактические данные |
| --- | --- | --- |
| `PIN` | **PASS** | `13:24:13–13:24:20Z` (7 с); `task^=17ea37e2`, `prev^=0e999281`, `prev^^=eef19326`; карточка/бандл/предыдущие отчёты/бандл R1 сверены; `candidate.tar`, `parent.tar`, `files`, `previous-files`, `names`, `tree` — суммы совпали |
| `TREE` | **PASS** | `TREE_RC=0`, `ok=true`; `accepted=parent=7db7985a`, `candidate=8cea3964`; 710/710, `changed=[]`; история `candidate_only=1`, target `candidate_only=58`; изменены 3 файла (`docs/helpers/release_archive_gui.py`, `tests/test_release_archive_gui.py`, `tests/test_vpn_ui_dashboard.py`); прежний R1 SHA `files` `7eb7ef40…` — 21 путь (20 Python + 1 JS) |
| `TARGET_HEADS` | **MATCH** | обе ветки `30bff0ad…`; ref кандидата `8cea3964…`; движения нет |
| `PROMOTION` | **PASS** | отдельный процесс; 1/1 passed, **40,79 с**, rc=0; `test_faster_spare_is_promoted_and_becomes_the_main`; тайм-аут R1 в этих условиях не повторился (причину R1 это не устанавливает) |
| `DASHBOARD` | **PASS** | 96/96 passed, 278,46 с, rc=0; четыре прежних падения `test_map_markers_follow_visible_recent_servers[history/search/source/new-session]` теперь проходят; новый сценарий `test_subscription_map_tracks_fresh_replies_and_label_changes` пройден; первый отказ — нет |
| `DAEMON` | **PASS** | 70 passed, 1 deselected (`promotion` вынесен отдельно), 621,85 с, rc=0; зависание R1 на промоушене не повторилось |
| `ACCESS` | **PASS** | 26/26 passed, rc=0 |
| `ARCHIVE` | **PASS** | 73/73 passed, rc=0 (`tests/test_release_archive_gui.py`) |
| `REGRESSION` | **PASS** | 11 модулей, все rc=0: `gui_qt` 60, `gui_pool_replies` 53, `vpn_ui_sidebar` 44, `gui_listing` 8, `gui_server_data` 10, `reality` 13, `engine` 34, `generator` 43, `panel` 266, `cli_commands` 73, `hotpath_optimizations` 8 — все passed |
| `B-итог` | **PASS** | `summary_rc=0`, `unique=878`, `errors=[]`, `ok=true`; сумма групп 878; все 16 XML/логов и rc на месте; 4 deselected только в `daemon` и компенсированы отдельным `promotion`; 4 прежних падения подтверждены прошедшими |
| `C` (`PACKED_GUI`) | **PASS** | архив R1 `841f1a27…`, 2 224 423 байта; `PACKED_RC=0`; `ARCHIVE=PASS`, `MANIFEST=MATCH FILES=636`, `PREFIX=PASS`, `PACKED_SIDEBAR_BYTES=MATCH`, `PACKED_CATALOG_BYTES=MATCH`, `PACKED_SUBSCRIPTION_BYTES=MATCH`, `PACKED_GUI=PASS`; 8 групп, **19/19**, offscreen 10 / X11 через Xvfb 9; `IMPORTS=INSTALLED_PREFIX` во всех 8 логах; Xvfb и D-Bus доступны |
| `SHUTDOWN` | **PASS** | обе VM: `QEMU_RC=0`, `qemu-img check` 0, `guest_power_down=true`, IO 0/0, `reboot: Power down`; VM1 `13:59:10Z`, VM2 `14:06:31Z`; внутренний poweroff выполнен (fallback `POWEROFF_RC=1` во время идущего выключения) |
| `HOST_READY` | **BLOCKED** | установка не выполнялась и не разрешена; рабочая установка, сеть, systemd и данные не затрагивались |
| `APPLY` / `HOST_SUDO` / `PRIORITY_CHANGE` / `HOST_RELOAD` | **SKIPPED** | без `sudo`, приоритетов, перечитывания, перезапуска и применения |
| `LIVE_RUSTDESK` / `LIVE_YOUTUBE` / `DAY_SELECTIVE` | **NOT_RUN** | внешняя сеть в VM отключена (`-nic none`, только loopback); живые проверки не запускались |

## Группы B (16 процессов, 878 случаев)

| Процесс | Случаев | Итог | rc | Длительность |
| --- | --- | --- | --- | --- |
| promotion | 1 | 1 passed | 0 | 40,79 с |
| dashboard | 96 | 96 passed | 0 | 278,46 с |
| daemon | 70 (+1 deselected) | 70 passed | 0 | 621,85 с |
| access | 26 | 26 passed | 0 | — |
| archive | 73 | 73 passed | 0 | — |
| gui_qt | 60 | 60 passed | 0 | — |
| gui_pool_replies | 53 | 53 passed | 0 | — |
| vpn_ui_sidebar | 44 | 44 passed | 0 | — |
| gui_listing | 8 | 8 passed | 0 | — |
| gui_server_data | 10 | 10 passed | 0 | — |
| reality | 13 | 13 passed | 0 | — |
| engine | 34 | 34 passed | 0 | — |
| generator | 43 | 43 passed | 0 | — |
| panel | 266 | 266 passed | 0 | — |
| cli_commands | 73 | 73 passed | 0 | — |
| hotpath_optimizations | 8 | 8 passed | 0 | — |

Сумма 878; дубликатов случаев нет; `summary.errors=[]`. Первый отказ в B
отсутствует. R1-падения: четыре сценария карты — PASS в `dashboard`; R1-зависание
на промоушене — PASS в отдельном `promotion` (40,79 с); R1-причина задержки не
устанавливается этим прогоном.

## C. Проверка окна из архива R1 (19/19)

| Группа | Случаев | Платформа | Итог |
| --- | --- | --- | --- |
| PACKED_DEGRADED | 4 | offscreen | 4 passed |
| PACKED_MOUSE_HANDOFF | 3 | X11 (Xvfb) | 3 passed |
| PACKED_RECENT_MAP | 4 | offscreen | 4 passed |
| PACKED_RECENT_MAP_X11 | 4 | X11 (Xvfb) | 4 passed |
| PACKED_SUBSCRIPTION_COUNT | 1 | offscreen | 1 passed |
| PACKED_SUBSCRIPTION_COUNT_X11 | 1 | X11 (Xvfb) | 1 passed |
| PACKED_SUBSCRIPTION_MAP | 1 | offscreen | 1 passed |
| PACKED_SUBSCRIPTION_MAP_X11 | 1 | X11 (Xvfb) | 1 passed |

Итого 19/19 (offscreen 10, X11 9); все XML — только `passed`; во всех 8 логах
`IMPORTS=INSTALLED_PREFIX`; `ARCHIVE=PASS`, `MANIFEST=MATCH FILES=636`,
`PREFIX=PASS`, `PACKED_SIDEBAR_BYTES=MATCH`, `PACKED_CATALOG_BYTES=MATCH`,
`PACKED_SUBSCRIPTION_BYTES=MATCH`, `PACKED_GUI=PASS`. Архив R1 не изменялся и
не публиковался.

**Замечание обвязки (не дефект продукта):** первый запуск C в VM1 не
состоялся из-за ошибки обвязки — каталог `packed` был предсоздан скриптом
(`[Errno 17] File exists`); сохранён как первый результат C. После
исправления обвязки C выполнен в отдельной VM2 на том же образе Qt и тех же
входах (тот же `candidate.tar` и `upgrade.tar.gz`); получен полный PASS 19/19.
B-результаты VM1 не перезапускались и не заменялись.

## Свидетельства и SHA-256

| Свидетельство | SHA-256 |
| --- | --- |
| `pin.log` / `identity.json` / `tree.json` / `heads` | `49ff0218…` / `9d726d71…` / `fe37a3ea…` / `36ff5226…` |
| `files` / `previous-files` / `names` / `previous.json` | `0188f152…` / `7eb7ef40…` / `485b0bc4…` / `2217e169…` |
| оверлеи Qt B / C | `31f34000…` / `e47fd24f…` |
| B: `summary.json` / `rc` / `promotion.xml` / `dashboard.xml` / `daemon.xml` | `f6cd8b5c…` / `57c2ecd5…` / `5f478741…` / `9db8e854…` / `8d2b49ba…` |
| B: `archive.xml` / `access.xml` / `panel.xml` / `hotpath_optimizations.xml` | `a6569e8c…` / `8724cd8c…` / `7525bdd0…` / `0e20610d…` |
| B: serial / run-host / `SHUTDOWN` / image-check | `189c0a11…` / `15706171…` / `b766c513…` / `2efb983d…` |
| C: `packed.log` / `C-archive-check.log` / `checks.sha256` / `C-rc.txt` | `3034b1c3…` / `e49df37d…` / `5359ec55…` / `a9dad336…` |
| C: serial / run-host / `SHUTDOWN` / image-check | `9ba42509…` / `38feb8ec…` / `b766c513…` / `4889e7f8…` |

Все XML/логи 16 процессов B, `summary.json`, логи и XML 8 групп C, скрипты и
манифесты сохранены приватно; в публикацию не входят. Приватный архив R1,
`candidate.tar`, old-отчёты и рабочее состояние не изменялись. Временный
каталог PIN удалён после публикации. В отчёте нет имён, тегов, адресов,
путей хоста, секретов, кадров, сырых снимков, XML, логов и бинарных вложений.

## Вывод

Привязка точна: `PIN=PASS`, `TREE=PASS` 710/710 (изменены только 3 файла
проверок), `TARGET_HEADS=MATCH`; архив R1 `841f1a27…` подтверждён по SHA-256
и размеру. B: **878/878** в 16 отдельных процессах, все `rc=0`, `summary.ok=true`,
`errors=[]`; четыре прежних падения карты проходят, `PROMOTION` — 40,79 с,
`DAEMON` — 70 passed, зависание R1 в этих условиях не повторилось. C:
**19/19** (offscreen 10, X11 9), `PACKED_GUI=PASS`; первый сбой C был ошибкой
обвязки и сохранён, исправленный C в VM2 прошёл полностью. Обе VM выключены
штатно (`SHUTDOWN=PASS`). Итог задания — **PASS**; `HOST_READY=BLOCKED`,
`APPLY=SKIPPED`, `LIVE_RUSTDESK/LIVE_YOUTUBE/DAY_SELECTIVE=NOT_RUN`; рабочая
установка остаётся на прежней версии до отдельной приёмки и решения владельца.
