# ThinkCentre · P0 · Мобильный интернет в подписках XGW (итог: FAIL)

**Итог: FAIL — мобильная политика не принята: DAEMON 71/72 (падение на запрете повторного использования старого закрепления в mobile-only ленте) и Firefox D (rc=1, ошибка фикстуры после 1280); остальные проверки прошли.**
`PIN=PASS`, `TREE_DELTA=PASS` (ровно 17 поставляемых файлов из 710, `TREE` rc=2
ожидаемо), `TARGET_HEADS=MATCH`; `REPACK=PASS` — две перепаковки совпали,
новый архив `17a763d8…` (2 230 712 байт), `FILES=725 CHANGED=38`
(точно `names`), отличается от R1; Qt D: `builtin` и `proton` — PASS;
Chromium — PASS (1280/390, mobile group); **Firefox — FAIL** (1280 PASS, затем
`APIResponse.json: Response has been disposed` в фикстуре вкладок, 390/mobile
не завершены). B: 989 уникальных случаев в 18 процессах; 17 процессов rc=0,
`daemon` — 71 passed, 1 failed (`test_mobile_only_feed_cannot_reuse_old_pin_or_create_direct_route`:
`assert not tags('proxy')` — остались 2 обычных proxy-тега). `HOST_READY=BLOCKED`,
`APPLY=SKIPPED`; рабочая установка не изменялась.

| Поле | Закреплённое / фактическое значение |
| --- | --- |
| ID | `p0-mobile-subscription-group-2026-12-27-da3130c8` |
| SHA ТЗ / SHA-256 карточки | `b1bd7fe263db0b1e73e27303f2a0c1af36c83529` / `a0587247c440bc76ff387766430cf15f81df7f9f25b087f29babae7015016791` |
| Кандидат | `da3130c8ff04124af0f44fbb99f76db73240d406` |
| Родитель / основа бандла | `8cea396484f2746589df1d64c9ba7e32d5f46ff1` / `8cea396484f2746589df1d64c9ba7e32d5f46ff1` |
| Ветка и SHA-256 бандла | `refs/heads/codex/subscription-mobile-group-20261227`; `515500ad95b22f87e2539b156f4817c79d401dfbddc627cf0f0d9b91181bb99b` |
| `candidate.tar` SHA-256 | `a28a35a176867eaa90bb53938f4fef912a62002206f443ae256fff9340ae6475` |
| `parent.tar` SHA-256 | `a30fbd13a239743d00f44550bc88daf8c8a80ec4ff23c5454e04982aae775101` |
| Предыдущий отчёт / ТЗ | `cf2b2c2f0f2dd79ab288b0ccace43776b51a244e` / `040189681b05144be367d7c8974c36a8a5f646f5`; MD `197c8542bbb57d204b3c90e5aeccced5f629fc08fe06f7110a6c23ad4044bdb1`, JSON `03a4ef63c4e737229cee14e82b4236a8d77b50bbe9993afe2bc35e30482513ff`; пара этого ТЗ на GitHub до старта отсутствовала |
| TREE_DELTA / identity | `tree.json` `64bdc227aaed20ce213170f8d49875cf9b9b8ec2641346a1cf7b76ed31c01164`, `identity.json` `17f7c6c01643608894e95b323937a06e34fd8fa98abbf31d1d6d321f0d67d531`; `TREE_DELTA=PASS`: `rc=2`, `ok=false`, 17 поставляемых файлов (`ship` `b9e542d214c0a5c367f48032418d5782c66a2156ea048ecd3ef618d26f7a80f7`), 27 изменённых (`files` `77dd83aa2cef92c605e39f36d9fe7f21e5496b3916a584c614edc3f67a06f311`), `names` 38 (`3ece6640f77f8e7511e14abaf49a6fc85cbb1faf65ad9d9bbdaef24df6f5fda8`); история `1/1/59`; поставка и упаковка не менялись |
| Целевые ветки | `main` и `integration/proton-ui-20261111` = `30bff0adb238e87b833bdc267fc7cb5741235d5e` (`MATCH`); ref кандидата = `da3130c8…` |
| Новый архив / R1 | новый: `17a763d86c97d5ea5d105b3f7b945c196a68f45b0beade5f218f5e3ccbc68b9b`, 2 230 712 байт, sidecar `c75fc7e9…`; R1 `841f1a27…` (2 224 423) не использовался как новый и не публиковался |
| Входы | `candidate.tar` `a28a35a1…`, `names` `3ece6640…`, `baseline.tar.gz` `ae5c6b30…` (2 210 773), `upgrade.tar.gz` = новый архив `17a763d8…` |
| Окно Qt-VM (B+C+D-Qt) | `2026-12-27T14:57:39Z`–`15:34:25Z` (2206 с), `QEMU_RC=0`; гость `15:00:37–15:34:08Z`; `SHUTDOWN=PASS` |
| Окно Web-VM (D-браузеры) | `2026-12-27T16:03:11Z`–`16:10:04Z` (413 с), `QEMU_RC=0`; гость `16:05:27–16:09:48Z`; `SHUTDOWN=PASS` |
| Время отчёта | `started_at_utc=2026-12-27T14:55:51Z`, `finished_at_utc=2026-12-27T16:11:08Z` |

## Результаты по фазам

| Фаза | Итог | Фактические данные |
| --- | --- | --- |
| `PIN` | **PASS** | `14:55:51–14:55:58Z` (7 с); `task^=cf2b2c2f`, `prev^=74da4293`, `prev^^=db00b4d5`, `prev^^^=04018968`; карточка, бандл, предыдущие отчёты и R2-бандл сверены; `candidate.tar`, `parent.tar`, `files`, `ship`, `names`, `tree` совпали |
| `TREE_DELTA` | **PASS** | `TREE_RC=2` ожидаемо, `ok=false`; `accepted=parent=8cea3964`; target `candidate_only=59`; `release_inputs.changed` = ровно 17 поставляемых файлов; `files` 27; `names` 38 |
| `TARGET_HEADS` | **MATCH** | обе ветки `30bff0ad…`; ref кандидата `da3130c8…`; движения нет |
| `PROMOTION` | **PASS** | отдельный процесс; 1/1 passed, rc=0; тайм-аут R1/R2 не повторялся |
| `DASHBOARD` | **PASS** | 97/97 passed, rc=0; четыре сценария карты и новый сценарий карты пройдены |
| `DAEMON` | **FAIL** | 72 выбрано: **71 passed, 1 failed**, 1 deselected (`promotion` отдельно), 631,04 с, rc=1. Падение: `test_mobile_only_feed_cannot_reuse_old_pin_or_create_direct_route` — `AssertionError: assert (not tags('proxy'))`; в mobile-only ленте после обновления остались 2 обычных proxy-тега (значения не публикуются). Ожидалось отсутствие proxy-тегов и прямого выхода; первый отказ B |
| `ACCESS` | **PASS** | 54/54 passed, rc=0 |
| `SETTINGS` | **PASS** | 42/42 passed, rc=0 (`tests/test_managed.py`) |
| `APPLIER` | **PASS** | 36/36 passed, rc=0 (`tests/test_applier.py`) |
| `ARCHIVE` | **PASS** | 73/73 passed, rc=0 |
| `REGRESSION` | **PASS** | 11 модулей, все rc=0: `gui_qt` 61, `gui_pool_replies` 53, `vpn_ui_sidebar` 44, `gui_listing` 8, `gui_server_data` 10, `reality` 13, `engine` 34, `generator` 43, `panel` 267, `cli_commands` 73, `hotpath_optimizations` 8 |
| `B-итог` | **FAIL** | `unique=989`; сумма групп 989; ожидаемые числа сошлись (911 базовых + settings 42 + applier 36; access 54; dashboard 97; gui_qt 61; panel 267; archive 73; шесть mobile-consent; все обязательные mobile-сценарии присутствуют); `summary.ok=false`, `errors=[daemon_rc, daemon_outcome_or_duplicate]`; 17 из 18 процессов rc=0; XML/логи всех 18 на месте |
| `MOBILE_POLICY` | **FAIL** | Qt `builtin`/`proton` и Chromium подтвердили группу и согласие (MOBILE_GROUP=PASS); но daemon-сценарий mobile-only ленты упал (остались 2 proxy-тега), а Firefox D не дошёл до 390/mobile; политика в полном объёме не принята |
| `REPACK` | **PASS** | baseline `ae5c6b30…` проверен; две независимые перепаковки rc=0, sidecar OK, `cmp` rc=0; новый архив `17a763d8…`, 2 230 712 байт, отличается от R1; аудит `FILES 725 CHANGED 38` — точно `names`; проверка выполнена на хосте по извлечённому архиву (гостевой inline-аудит в обвязке был пропущен, см. примечания) |
| `BUILTIN` | **PASS** | Qt `builtin` rc=0: `ARCHIVE=PASS SHA256=17a763d8…`, `MANIFEST=MATCH FILES=636`, `MOBILE_GROUP=PASS`, `IMPORTS=INSTALLED_PREFIX NO_WRITES=PASS`, `SUBSCRIPTION_UI=PASS ROLE=candidate VIEW=builtin` |
| `PROTON` | **PASS** | Qt `proton` rc=0: те же маркеры, `SUBSCRIPTION_UI=PASS ROLE=candidate VIEW=proton`; группа и возврат к обычным серверам пройдены |
| `CHROMIUM` | **PASS** | rc=0: `ARCHIVE=PASS`, `MANIFEST=MATCH FILES=636`, `BROWSER=chromium VERSION=160.0.8195.19`, `SERVED_ASSETS=PASS FILES=8` (×2), `VIEWPORT=1280 RESULT=PASS`, `VIEWPORT=390 RESULT=PASS`, `MOBILE_GROUP=PASS`, `IMPORTS=INSTALLED_PREFIX NO_WRITES=PASS`, `SUBSCRIPTION_UI=PASS ROLE=candidate VIEW=chromium` |
| `FIREFOX` | **FAIL** | rc=1: `ARCHIVE=PASS`, `MANIFEST=MATCH FILES=636`, `BROWSER=firefox VERSION=162.0`, `VIEWPORT=1280 RESULT=PASS`; затем исключение `playwright._impl._errors.Error: APIResponse.json: Response has been disposed` в обработчике маршрута фикстуры вкладок панели; 390, `MOBILE_GROUP` и `SUBSCRIPTION_UI` не завершены. Первый результат сохранён; повтор не выполнялся |
| `SHUTDOWN` | **PASS** | обе VM: `QEMU_RC=0`, `qemu-img check` 0, `guest_power_down=true`, IO 0/0, `Power down`; Qt-VM `15:34:25Z`, Web-VM `16:10:04Z` |
| `HOST_READY` / `APPLY` | **BLOCKED / SKIPPED** | установка не выполнялась и не разрешена; `HOST_SUDO`, `PRIORITY_CHANGE`, `HOST_RELOAD` — `SKIPPED`; `LIVE_RUSTDESK`, `LIVE_YOUTUBE`, `DAY_SELECTIVE` — `NOT_RUN` |

## B. Группы (18 процессов, 989 случаев)

| Процесс | Случаев | Итог | rc |
| --- | --- | --- | --- |
| promotion | 1 | 1 passed | 0 |
| dashboard | 97 | 97 passed | 0 |
| daemon | 72 (+1 deselected) | 71 passed, **1 failed** | **1** |
| access | 54 | 54 passed | 0 |
| settings | 42 | 42 passed | 0 |
| applier | 36 | 36 passed | 0 |
| archive | 73 | 73 passed | 0 |
| gui_qt | 61 | 61 passed | 0 |
| gui_pool_replies | 53 | 53 passed | 0 |
| vpn_ui_sidebar | 44 | 44 passed | 0 |
| gui_listing | 8 | 8 passed | 0 |
| gui_server_data | 10 | 10 passed | 0 |
| reality | 13 | 13 passed | 0 |
| engine | 34 | 34 passed | 0 |
| generator | 43 | 43 passed | 0 |
| panel | 267 | 267 passed | 0 |
| cli_commands | 73 | 73 passed | 0 |
| hotpath_optimizations | 8 | 8 passed | 0 |

Сумма 989; `errors=[daemon_rc, daemon_outcome_or_duplicate]`; `summary.ok=false`.
Первый отказ: `test_mobile_only_feed_cannot_reuse_old_pin_or_create_direct_route`
(assert `not tags('proxy')`, получено 2 тега; mobile-only лента; значения
синтетических тегов не публикуются). Остальные 17 групп прошли полностью.
`ruff` в VM отсутствует, `node --check src/xgw/ui/app.js` — rc=0.

## C и D

- **REPACK:** 725 файлов, 38 изменений (список совпал с `names`), обе сборки
  идентичны, контрольные sidecar проверены; новый архив `17a763d8…`
  (2 230 712 байт), не равен R1 `841f1a27…`. Архив сохранён приватно и
  передан в D как `upgrade.tar.gz`; SHA и размер закреплены до D.
- **D Qt:** `builtin` и `proton` — PASS, по одному процессу на вид; в обоих
  `MOBILE_GROUP=PASS`, `IMPORTS=INSTALLED_PREFIX NO_WRITES=PASS`,
  `SUBSCRIPTION_UI=PASS`, `MANIFEST=MATCH FILES=636`.
- **D Браузеры:** Chromium — PASS (1280 и 390, mobile group, 8 ассетов,
  согласие/отмена); Firefox — FAIL после успешного 1280: в фикстуре вкладок
  панели ответ освобождён до чтения (`APIResponse.json: Response has been
  disposed`), поэтому 390 и mobile-группа не проверены. Ошибка в тестовой
  обвязке/фикстуре Firefox; первый результат сохранён, повторов не было.
- **Примечания обвязки:** (1) в гостевом C inline-аудит тар-содержимого был
  пропущен (пустой heredoc); аудит выполнен на хосте по извлечённому архиву
  и сохранён; на сборки и `cmp` не влияет. (2) Первые два запуска Web-VM не
  начали D из-за ошибок обвязки: в первом root-скрипт не передал
  `BROWSER_ROOT` (unbound under `set -u`), во втором seed ещё содержал
  старый скрипт; обе VM простаивали и были остановлены без результатов.
  Третий запуск с исправленным seed дал результаты Chromium/Firefox выше;
  это ошибки стенда, не продукта.

## Свидетельства и SHA-256

| Свидетельство | SHA-256 |
| --- | --- |
| `pin.log` / `identity.json` / `tree.json` / `heads` | `13eadbdb…` / `17f7c6c0…` / `64bdc227…` / `3e8d1930…` |
| `files` / `ship` / `names` / `previous.json` | `77dd83aa…` / `b9e542d2…` / `3ece6640…` / `03a4ef63…` |
| оверлеи Qt / браузерный | `9d0f01d7…` / `5953217b…` |
| новый архив / sidecar | `17a763d8…` / `c75fc7e9…` |
| B: `summary.json` / `rc` / `daemon.xml` / `daemon.log` | `abba10dd…` / `e5f3c400…` / `775730dc…` / `8c9208bf…` |
| B: `dashboard.xml` / `archive.xml` / `access.xml` / `settings.xml` / `applier.xml` / `promotion.xml` | `2bd73baa…` / `6ac0a810…` / `419c491d…` / `85b9a412…` / `16c32e9f…` / `098e08b3…` |
| C: `C-rc.txt` / аудит перепаковки | `789f7b83…` / `d4d14322…` |
| D Qt: `builtin.log` / `proton.log` / `results` | `8c6f715d…` / `cec99b6e…` / `61c2c698…` |
| D Web: `chromium.log` / `firefox.log` / `results` / `checks.sha256` | `306671a7…` / `249ee434…` / `2ddc7f74…` / `1cdd26cc…` |
| Qt-VM serial / run-host / shutdown / image-check | `5dd1a18f…` / `903f3ecf…` / `b766c513…` / `fd560f73…` |
| Web-VM serial / run-host / shutdown / image-check | `1d918b32…` / `0f3b08c3…` / `b766c513…` / `7a50a49c…` |

Входы, `identity.json`, `tree.json`, `files/ship/names`, XML/логи B, логи C и
D, `summary.json`, новый архив с sidecar и приватные свидетельства сохранены
локально; в публикацию не входят. Временный каталог PIN и временные диски
удалены после публикации; старые отчёты, планы и код не менялись. В отчёте
нет имён, тегов, адресов, путей хоста, секретов, кадров, сырых снимков,
XML, логов и бинарных вложений.

## Вывод

Привязка и состав точны: `PIN=PASS`, `TREE_DELTA=PASS` (17 поставляемых
файлов, `TREE` rc=2, `names` 38), `TARGET_HEADS=MATCH`. B: 989 случаев,
17 процессов rc=0, но **DAEMON — FAIL** (1 из 72: mobile-only лента сохранила
2 proxy-тега, `assert not tags('proxy')`). C: `REPACK=PASS` — две идентичные
перепаковки `17a763d8…` (2 230 712 байт), `FILES 725 CHANGED 38`, R1-архив
отличается. D: Qt `builtin`/`proton` и Chromium — PASS; **Firefox — FAIL**
(после 1280 `APIResponse.json: Response has been disposed` в фикстуре вкладок).
`MOBILE_POLICY=FAIL`, общий итог — **FAIL**; `HOST_READY=BLOCKED`,
`APPLY=SKIPPED`, `LIVE_RUSTDESK/LIVE_YOUTUBE/DAY_SELECTIVE=NOT_RUN`;
рабочая установка остаётся на прежней версии. Код, планы и старые отчёты не
изменялись.
