# ThinkCentre · P0 · Мобильный интернет, повторная приёмка R2 (итог: PASS)

**Итог: PASS — привязка точна, 992/992 проверок B, две идентичные перепаковки и 19/19 C-проверок, все четыре интерфейса D (Qt builtin/proton, Chromium, Firefox).**
`PIN=PASS`, `TREE_DELTA=PASS` (ровно 4 поставляемых файла из 710, `TREE` rc=2
ожидаемо), `TARGET_HEADS=MATCH`; `DAEMON` — **73/73** (включая оба варианта
mobile-only `[relabeled]`/`[replaced]` и `test_mobile_only_inventory_needs_authoritative_and_nonempty_feed`),
`ACCESS` 55, `APPLIER` 37; `REPACK=PASS` — новый архив `2adffdd9…`
(2 231 692 байта, отличается от R1 `17a763d8…`), аудит внутри VM
`FILES 725 CHANGED 38`; `BUILTIN`, `PROTON`, `CHROMIUM`, `FIREFOX` — PASS;
исключение Firefox из R1 (`APIResponse.json: Response has been disposed`) не
повторилось, Firefox прошёл 1280/390, mobile group и отмену разрешения.
`HOST_READY=BLOCKED`, `APPLY=SKIPPED`; рабочая установка не изменялась.

| Поле | Закреплённое / фактическое значение |
| --- | --- |
| ID | `p0-mobile-subscription-group-r2-2026-12-27-cf36f302` |
| SHA ТЗ / SHA-256 карточки | `3c00d54e973e301a7752b039b23c4f04e4d0c8f4` / `0661db9d8fbb76c33b6aaeb7e71e98b1d8d45ad0e6e727caaaa2048d83f43e67` |
| Кандидат | `cf36f302f41e354e34f79e7bc19fec073bdd0abf` |
| Родитель / основа бандла | `da3130c8ff04124af0f44fbb99f76db73240d406` / `da3130c8ff04124af0f44fbb99f76db73240d406` |
| Ветка и SHA-256 бандла | `refs/heads/codex/subscription-mobile-group-r2-20261227`; `cb32d4c741e23d568f0be8add4abcdcf3e9c21d3f6eea050dd2e92a3b2f06e32` |
| `candidate.tar` SHA-256 | `0ae473edb268d088aef7346bd80927460b3019e769c1c1fc7aa766e6b225fe13` |
| `parent.tar` SHA-256 | `a28a35a176867eaa90bb53938f4fef912a62002206f443ae256fff9340ae6475` |
| Предыдущий отчёт / ТЗ | `3ecaf45df4d6dc792199b53c3b11a45e01353711` / `b1bd7fe263db0b1e73e27303f2a0c1af36c83529`; MD `c7cca884b789ffba514b3a1c2f41b7a355eedfa661214136a1a4b5b798c663bf`, JSON `e4a62b8163e1ea037f7605438fe2fe23483de9ffb2a6b217b3c8ddc549b5d444`; пара этого ТЗ на GitHub до старта отсутствовала |
| TREE_DELTA / identity | `tree.json` `79f871bcb849416ae516c560cf2e5cec830fca9de414be99f844c00fdebf421a`, `identity.json` `6f2d081cf104917fd226fb8862ee66103f37dedd8131f0ae7f61d101b1015791`; `TREE_DELTA=PASS`: `rc=2`, `ok=false`, 4 поставляемых файла (`ship` `b82b96aa73c04d4ab104c82fd78860cf367186b6fa6306584e6a98d24e083494`), 9 изменённых (`files` `0ac4948fae799fc6c733d990ec4f29a861ceab8a9ab6c60488c2c3b683ae01ab`), `names` 38 (`3ece6640f77f8e7511e14abaf49a6fc85cbb1faf65ad9d9bbdaef24df6f5fda8`); изменены `applier`, `daemon`, `engine`, `builder` + 5 тестовых/helper-файлов; история `1/1/60`; упаковка не менялась |
| Целевые ветки | `main` и `integration/proton-ui-20261111` = `30bff0adb238e87b833bdc267fc7cb5741235d5e` (`MATCH`); ref кандидата = `cf36f302…` |
| Новый архив / R1 | новый `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e`, 2 231 692 байта, sidecar `ce9d380f…`; R1 `17a763d8…` (2 230 712) отличается |
| Входы | `candidate.tar` `0ae473ed…`, `names` `3ece6640…`, `baseline.tar.gz` `ae5c6b30…` (2 210 773), `upgrade.tar.gz` = новый архив `2adffdd9…` |
| Окно Qt-VM (B+C+D-Qt) | `2026-12-27T16:42:33Z`–`17:19:29Z` (2216 с), `QEMU_RC=0`; гость `16:45:14–17:19:13Z`; `SHUTDOWN=PASS` |
| Окно Web-VM (D-браузеры) | `2026-12-27T17:32:04Z`–`17:39:27Z` (443 с), `QEMU_RC=0`; гость `17:34:20–17:39:15Z`; `SHUTDOWN=PASS` |
| Время отчёта | `started_at_utc=2026-12-27T16:41:05Z`, `finished_at_utc=2026-12-27T17:40:34Z` |

## Результаты по фазам

| Фаза | Итог | Фактические данные |
| --- | --- | --- |
| `PIN` | **PASS** | `16:41:05–16:41:12Z` (7 с); `task^=3ecaf45d`, `prev^=6939262e`, `prev^^=b1bd7fe2`, `prev^^^=cf2b2c2f`; карточка, бандл, R1-карточка/бандл/отчёт сверены; `candidate.tar`, `parent.tar`, `files`, `ship`, `names`, `tree` совпали |
| `TREE_DELTA` | **PASS** | `TREE_RC=2` ожидаемо, `ok=false`; `accepted=parent=da3130c8`; target `candidate_only=60`; `release_inputs.changed` = ровно 4 поставляемых файла; `files` 9; `names` 38 |
| `TARGET_HEADS` | **MATCH** | обе ветки `30bff0ad…`; ref кандидата `cf36f302…` |
| `PROMOTION` | **PASS** | отдельный процесс; 1/1 passed, 28,79 с, rc=0 |
| `DASHBOARD` | **PASS** | 97/97 passed, 242,21 с, rc=0 |
| `DAEMON` | **PASS** | 73 passed, 1 deselected (`promotion` отдельно), 660,72 с, rc=0; оба mobile-only варианта `[relabeled]`/`[replaced]` и mobile-only inventory пройдены; R1-падение исправлено |
| `ACCESS` | **PASS** | 55/55 passed, 8,02 с, rc=0 (R1: 54) |
| `SETTINGS` | **PASS** | 42/42 passed, 28,96 с, rc=0 |
| `APPLIER` | **PASS** | 37/37 passed, 29,93 с, rc=0 (R1: 36) |
| `ARCHIVE` | **PASS** | 73/73 passed, 18,19 с, rc=0 |
| `REGRESSION` | **PASS** | 11 модулей, все rc=0: `gui_qt` 61, `gui_pool_replies` 53, `vpn_ui_sidebar` 44, `gui_listing` 8, `gui_server_data` 10, `reality` 13, `engine` 34, `generator` 43, `panel` 267, `cli_commands` 73, `hotpath_optimizations` 8 |
| `B-итог` | **PASS** | 18 процессов, `unique=992`, сумма 992, все `rc=0`, `summary.ok=true`, `errors=[]`; ожидаемые числа сошлись (911 базовых + settings 42 + applier 37; access 55; dashboard 97; gui_qt 61; panel 267; archive 73; 6 consent; все mobile-сценарии); XML/логи всех 18 на месте |
| `MOBILE_POLICY` | **PASS** | daemon: оба mobile-only варианта и inventory-проверка; Qt builtin/proton: группа и возврат; Chromium/Firefox: 1280/390, mobile group, отмена разрешения; `MOBILE_GROUP=PASS` во всех четырёх интерфейсах |
| `REPACK` | **PASS** | baseline `ae5c6b30…` проверен; две независимые перепаковки rc=0, sidecar OK, `cmp` rc=0; новый архив `2adffdd9…`, 2 231 692 байта, отличается от R1; аудит **внутри VM**: `FILES 725 CHANGED 38` (отдельный `audit.py`, `audit.log`), список точно `names` |
| `BUILTIN` | **PASS** | Qt `builtin` rc=0: `ARCHIVE=PASS SHA256=2adffdd9…`, `MANIFEST=MATCH FILES=636`, `MOBILE_GROUP=PASS`, `IMPORTS=INSTALLED_PREFIX NO_WRITES=PASS`, `SUBSCRIPTION_UI=PASS ROLE=candidate VIEW=builtin` |
| `PROTON` | **PASS** | Qt `proton` rc=0: те же маркеры, `SUBSCRIPTION_UI=PASS ROLE=candidate VIEW=proton` |
| `CHROMIUM` | **PASS** | rc=0: `ARCHIVE=PASS`, `MANIFEST=MATCH FILES=636`, `BROWSER=chromium VERSION=160.0.8195.19`, `SERVED_ASSETS=PASS FILES=8` (×2), `VIEWPORT=1280/390 RESULT=PASS`, `MOBILE_GROUP=PASS`, `IMPORTS=INSTALLED_PREFIX NO_WRITES=PASS`, `SUBSCRIPTION_UI=PASS ROLE=candidate VIEW=chromium` |
| `FIREFOX` | **PASS** | rc=0: `ARCHIVE=PASS`, `MANIFEST=MATCH FILES=636`, `BROWSER=firefox VERSION=162.0`, `SERVED_ASSETS=PASS FILES=8` (×2), `VIEWPORT=1280 RESULT=PASS`, `VIEWPORT=390 RESULT=PASS`, `MOBILE_GROUP=PASS`, `IMPORTS=INSTALLED_PREFIX NO_WRITES=PASS`, `SUBSCRIPTION_UI=PASS ROLE=candidate VIEW=firefox`; R1-исключение `APIResponse.json: Response has been disposed` **не повторилось** |
| `SHUTDOWN` | **PASS** | обе VM: `QEMU_RC=0`, `qemu-img check` 0, `guest_power_down=true`, IO 0/0, `Power down`; Qt-VM `17:19:29Z`, Web-VM `17:39:27Z` |
| `HOST_READY` / `APPLY` | **BLOCKED / SKIPPED** | установка не выполнялась и не разрешена; `HOST_SUDO`, `PRIORITY_CHANGE`, `HOST_RELOAD` — `SKIPPED`; `LIVE_RUSTDESK`, `LIVE_YOUTUBE`, `DAY_SELECTIVE` — `NOT_RUN` |

## B. Группы (18 процессов, 992 случая)

| Процесс | Случаев | Итог | rc | Длительность |
| --- | --- | --- | --- | --- |
| promotion | 1 | 1 passed | 0 | 28,79 с |
| dashboard | 97 | 97 passed | 0 | 242,21 с |
| daemon | 73 (+1 deselected) | 73 passed | 0 | 660,72 с |
| access | 55 | 55 passed | 0 | 8,02 с |
| settings | 42 | 42 passed | 0 | 28,96 с |
| applier | 37 | 37 passed | 0 | 29,93 с |
| archive | 73 | 73 passed | 0 | 18,19 с |
| gui_qt | 61 | 61 passed | 0 | — |
| gui_pool_replies | 53 | 53 passed | 0 | — |
| vpn_ui_sidebar | 44 | 44 passed | 0 | — |
| gui_listing | 8 | 8 passed | 0 | — |
| gui_server_data | 10 | 10 passed | 0 | — |
| reality | 13 | 13 passed | 0 | — |
| engine | 34 | 34 passed | 0 | — |
| generator | 43 | 43 passed | 0 | — |
| panel | 267 | 267 passed | 0 | — |
| cli_commands | 73 | 73 passed | 0 | — |
| hotpath_optimizations | 8 | 8 passed | 0 | — |

Сумма 992, дубликатов нет, `summary.ok=true`, `errors=[]`, все 18 XML/логов
на месте. В daemon 73 passed + 1 deselected (компенсирован отдельным
`promotion`). R1-падение `test_mobile_only_feed_cannot_reuse_old_pin_or_create_direct_route`
теперь проходит в обоих вариантах `[relabeled]`/`[replaced]`; также пройдена
`test_mobile_only_inventory_needs_authoritative_and_nonempty_feed` и оба
варианта маршрутов `[same-id]`/`[new-ids]`. `ruff` отсутствует,
`node --check src/xgw/ui/app.js` — rc=0.

## C и D

- **REPACK:** 725 файлов, 38 изменений (список точно равен `names`); обе
  сборки идентичны, контрольные sidecar проверены; новый архив
  `2adffdd9…`, 2 231 692 байта, отличается от R1 `17a763d8…`. Аудит запущен
  отдельной командой **внутри VM** (`audit.py`/`audit.log`,
  `FILES 725 CHANGED 38`), сохранён отдельно от логов сборок; архив сохранён
  приватно и передан в D как `upgrade.tar.gz`.
- **D Qt:** `builtin` и `proton` — PASS, по процессу на вид; `MOBILE_GROUP=PASS`,
  `IMPORTS=INSTALLED_PREFIX NO_WRITES=PASS`, `SUBSCRIPTION_UI=PASS`,
  `MANIFEST=MATCH FILES=636`; проверены группа и возврат к обычным серверам.
- **D Браузеры:** Chromium и Firefox — PASS; оба прошли 1280 и 390,
  `MOBILE_GROUP=PASS`, `SERVED_ASSETS=PASS FILES=8` (×2), отмену разрешения и
  `SUBSCRIPTION_UI=PASS`. R1-исключение Firefox (`Response has been disposed`)
  не повторилось. `BROWSER_ROOT` передан в процесс браузерного гостя и
  подтверждён (`BROWSER_ROOT_PASSED`), скрипты сверены по SHA-256 с копиями на
  носителе (по 2 совпадения для inner и root).
- **Примечания обвязки:** первые два запуска Web-VM не начали D из-за
  ошибок обвязки: в root-скрипте не был задан `BROWSER_ROOT` при `set -u`
  (в первом запуске — до `runuser`, во втором исправление не попало в
  скрипт); VM простаивали и были остановлены без результатов. Третий запуск
  с исправленным root-скриптом, обновлённым seed и копиями скриптов на
  носителе дал результаты Chromium/Firefox выше. Это ошибки стенда, не
  продукта; первые результаты продукта не перезапускались (D-браузеры
  выполнены один раз).

## Свидетельства и SHA-256

| Свидетельство | SHA-256 |
| --- | --- |
| `pin.log` / `identity.json` / `tree.json` / `heads` | `77b09c59…` / `6f2d081c…` / `79f871bc…` / `1e7c2ab1…` |
| `files` / `ship` / `names` / `previous.json` | `0ac4948f…` / `b82b96aa…` / `3ece6640…` / `e4a62b81…` |
| оверлеи Qt / браузерный | `f402b7df…` / `e084862a…` |
| скрипты inner/root Qt и браузеров; входы браузера | `f29c31ee…`/`8af2ed58…`; `d52dbc2b…`/`931b7ada…` |
| новый архив / sidecar | `2adffdd9…` / `ce9d380f…` |
| B: `summary.json` / `rc` / `daemon.xml` / `daemon.log` | `9c05ec83…` / `1f129f3a…` / `735b28c1…` / `ae106743…` |
| B: `dashboard.xml` / `archive.xml` / `access.xml` / `settings.xml` / `applier.xml` / `promotion.xml` | `9fb193e7…` / `0b7fad9f…` / `5a4b6f9b…` / `dedc6b2c…` / `e8ecc59c…` / `ac27ca5f…` |
| C: `C-rc.txt` / `audit.py` / `audit.log` | `23b6a98c…` / `f40f6a69…` / `d4d14322…` |
| D Qt: `builtin.log` / `proton.log` / `results` | `cf7ae2b5…` / `e6f20122…` / `61c2c698…` |
| D Web: `chromium.log` / `firefox.log` / `results` / `checks.sha256` | `99d78937…` / `cee3be49…` / `141a7d06…` / `44ec0b9b…` |
| Qt-VM serial / run-host / shutdown / image-check | `a0e9d00f…` / `14c9d02c…` / `b766c513…` / `17fa2db3…` |
| Web-VM serial / run-host / shutdown / image-check | `5fff7e98…` / `9e07446a…` / `b766c513…` / `fcb436cb…` |

Входы, `identity.json`, `tree.json`, `files/ship/names`, XML/логи B, `audit.py`
и `audit.log`, логи D, `summary.json`, новый архив с sidecar и приватные
свидетельства сохранены локально; в публикацию не входят. Временный каталог
PIN и временные диски удалены после публикации; старые отчёты, планы и код не
менялись. В отчёте нет имён, тегов, адресов, путей хоста, секретов, кадров,
сырых снимков, XML, логов и бинарных вложений.

## Вывод

Привязка и состав точны: `PIN=PASS`, `TREE_DELTA=PASS` (4 поставляемых файла,
`TREE` rc=2, `names` 38), `TARGET_HEADS=MATCH`. B: **992/992** в 18 отдельных
процессах, все `rc=0`, `summary.ok=true`, `errors=[]`; R1-падение daemon
исправлено (оба mobile-only варианта проходят), access 55, applier 37.
C: `REPACK=PASS` — две идентичные перепаковки `2adffdd9…` (2 231 692 байта),
аудит внутри VM `FILES 725 CHANGED 38`, R1-архив отличается. D: Qt
`builtin`/`proton`, Chromium и Firefox — PASS; Firefox 1280/390 и mobile
group пройдены, R1-исключение не повторилось. Обе VM выключены штатно.
Итог задания — **PASS**; `HOST_READY=BLOCKED`, `APPLY=SKIPPED`,
`LIVE_RUSTDESK/LIVE_YOUTUBE/DAY_SELECTIVE=NOT_RUN`; рабочая установка остаётся
на прежней версии до отдельной приёмки и решения владельца.
