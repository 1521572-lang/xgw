# ThinkCentre · P1 · Осмотр экранов подписок и преддопуск ThinkCentre

**Итог: автоматическая приёмка, захват и визуальный осмотр — PASS; HOST_READY — BLOCKED (готовность не подтверждена); итог задания — BLOCKED.**
Кандидат `bd7bf2e2` меняет только helper'ы обзора/готовности и их тесты;
поставка не изменена (`TREE=PASS`, 710/710, 0 изменений). Четыре сессии
кандидата (`candidate` × `builtin`, `proton`, `firefox`, `chromium`) прошли
`RC=0`; `ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=33` в каждой VM;
`UI_CAPTURE=PASS` — все **24 кадра** (6 наборов × 4 состояния) сохранены,
PNG открываются, манифесты 20/17/17 сверены; `UI_VISUAL=PASS` — осмотрены
все 24 кадра, дефектов не обнаружено. `UI_MANUAL=BLOCKED`: интерактивного
графического сеанса в VM нет; осматривались кадры. Полный PASS требует
`HOST_READY`, но однократный read-only преддопуск вернул **RC=3**:
`XGW_GATEWAY_NOT_HEALTHY`, `XGW_MEMBERS_UNAVAILABLE`, `XGW_WATCHDOG_INCOMPLETE`;
`HOST_READY=BLOCKED`, рабочее состояние не менялось.

| Поле | Закреплённое / фактическое значение |
| --- | --- |
| ID | `p1-subscription-window-review-2026-12-27-bd7bf2e2` |
| SHA ТЗ / SHA-256 карточки | `255abd5d097a3d0221384cc1db368666798ea27d` / `eabcd5c79dc1667fe2ad77cbc385200c3876761d0155f597e698653618a952bd` |
| Кандидат / родитель | `bd7bf2e2b0f3ee3201e52077ac29e6179753032f` / `81a2ef1a7190e353cc3f2bb217151b85a967645b` |
| Ветка и SHA-256 бандла | `refs/heads/codex/subscription-window-review-20261227`; `b8b7fdc46ed589cd2311b79ed114fa3f10a5b834a32fa5e2d0605b4aa4d8c44c` |
| `candidate.tar` SHA-256 | `3cad1d2857401f0e36c1fc09b7ea667f7cc708773ee0047235221b437ecfda7b` |
| `parent.tar` SHA-256 | `20c4c1d4c57c82f18949f4bf73aba2a6951f040a861fffaab079ed64714f3c4a` |
| Предыдущий отчёт / ТЗ | `179b380c2f2f1840126dfe81fc2de2caa7b8622f` / `20927c67b2133a0d0202b8c129c40c1bcae69684`; MD `cda261a0…`, JSON `8d527d09…` — сверены; пара этого ТЗ на GitHub до старта отсутствовала |
| Архивы | контроль `ae5c6b30…` (2 210 773 байта); кандидат `b555e481…` (2 223 007 байт); `SOURCE_PIN=PASS`; `PRIOR_SOURCES` `04eb6e44…` совпал |
| TREE / identity | `TREE.json` `c7833bff…`, `identity.json` `3b61a25a…`; 710/710, `changed=[]`; история `1/9/53`; helper-файлов 5 (`c4fb6e1d…`); поставка, `packaging/third_party` и workflow не менялись |
| Целевые ветки | `main` и `integration/proton-ui-20261211` = `30bff0adb238e87b833bdc267fc7cb5741235d5e` (`MATCH`) |
| Входы (6) | `sources.sha256` `266eb00b…`; `candidate.tar` `3cad1d28…`, `previous.json` `8d527d09…`, `names` `d184065e…`, `baseline.tar.gz` `ae5c6b30…`, `candidate.tar.gz` `b555e481…`, `unit-qt-environment.txt` `cac36309…` |
| Кеши и оверлеи | Qt: `56c6af44…`/`db7ddd3e…`/`cac36309…`; браузеры: образ `7ae7f78f…`, запись `009d95ba…`; оверлеи: Qt `0f358626…`, Firefox `4b250364…`, Chromium `00bfa900…` — все PASS |
| Окна VM | Qt `07:58:31–08:04:36Z` (365 с); Firefox `07:58:31–08:04:38Z` (367 с); Chromium `08:04:57–08:08:49Z` (232 с); у всех `QEMU_RC=0`, идентификаторы загрузки различны и неизменны |
| Преддопуск | `08:09:03–08:10:29Z` (86 с), `READINESS RC=3`, блокировка; сырой JSON остаётся приватно |
| Время отчёта | `started_at_utc=2026-12-27T07:52:54Z`, `finished_at_utc=2026-12-27T08:14:06Z` |

## Результаты по фазам

| Поле | Итог | Фактические данные |
| --- | --- | --- |
| `PIN` | **PASS** | 5 с; SHA карточки/бандла, tar-суммы, `parent=81a2ef1a`, 5 helper/тест-файлов; `SOURCE_PIN=PASS`; `PIN=PASS` |
| `TREE` | **PASS** | `TREE=PASS` 710/710, 0 изменений; история `1/9/53` |
| `TARGET_HEADS` | **MATCH** | обе ветки `30bff0ad…`; ref кандидата указывает на `bd7bf2e2…` |
| `CONTRACTS` | **PASS** | **178/178** passed, 0 failed/errors/skipped (7,89 с): 11 новых проверок кадров, 14 новых преддопуска и прежние группы; `CONTRACTS=PASS NEW=25 TOTAL=178`; `contracts.xml` `0e3c684f…` |
| `CACHE` | **PASS** | Qt-кеш, браузерный кеш `REBUILT` (`7ae7f78f…`/`009d95ba…`) и три оверлея сверены; сетевых установок не было |
| `OFFLINE_GUEST` | **PASS** | три VM без сети (`-nic none`, только `lo`), без установки XGW; `OFFLINE_GUEST RC=0` в каждой; Qt-окружение до/после `cac36309…` совпало |
| `ARCHIVE_DELTA` | **PASS** | в каждой VM `ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=33` (33 изменения от v0.2.0); `DELTA RC=0` |
| `candidate-builtin` | **PASS** | 55 с; `RC=0`; `ARCHIVE=PASS SHA256=b555e481…`, `MANIFEST=MATCH FILES=636`, `IMPORTS=INSTALLED_PREFIX NO_WRITES=PASS`, `REVIEW_FRAMES=4 VIEW=builtin`, `SUBSCRIPTION_UI=PASS ROLE=candidate VIEW=builtin` |
| `candidate-proton` | **PASS** | 81 с; `RC=0`; те же маркеры, `REVIEW_FRAMES=4 VIEW=proton` |
| `candidate-firefox` | **PASS** | 165 с; `RC=0`; `BROWSER_CACHE=PASS PLAYWRIGHT=1.66.0`, `ARCHIVE=PASS`, `MANIFEST=MATCH FILES=636`, `BROWSER=firefox VERSION=162.0`, два `SERVED_ASSETS=PASS FILES=8`, `VIEWPORT=1280 RESULT=PASS`, `VIEWPORT=390 RESULT=PASS`, `IMPORTS=INSTALLED_PREFIX NO_WRITES=PASS`, `REVIEW_FRAMES=8 VIEW=firefox`, `SUBSCRIPTION_UI=PASS ROLE=candidate VIEW=firefox` |
| `candidate-chromium` | **PASS** | 102 с; `RC=0`; те же маркеры, `BROWSER=chromium VERSION=160.0.8195.19`, `REVIEW_FRAMES=8 VIEW=chromium` |
| `UI_CAPTURE` | **PASS** | **24 кадра** сохранены и открываются как PNG: builtin 4, proton 4, Firefox 1280 4, Firefox 390 4, Chromium 1280 4, Chromium 390 4; наборы `responding/tip/all/empty`; 3 VM; манифесты Qt 20 / Firefox 17 / Chromium 17 файлов проверены |
| `UI_VISUAL` | **PASS** | **24/24 фактически просмотрены**; дефектов не обнаружено; подробности ниже; сырые кадры не публикуются |
| `UI_MANUAL` | **BLOCKED** | графического сеанса в VM нет; интерактивная проверка вручную не выполнялась; просмотрены только сохранённые кадры |
| `CLEANUP` | **PASS** | Qt: `ENVIRONMENT RC=0`, `CLEANUP RC=0`; Firefox/Chromium: `BROWSER_CLEANUP RC=0` (`0/0`, 0,09/0,27 с), `CLEANUP RC=0`; netns пусты, временные `xgw-sub-ui-*` отсутствуют, 6 входов OK, идентификатор загрузки не менялся |
| `MANIFEST` | **PASS** | Qt 20 файлов `34d2fd04…`; Firefox 17 `627edb3a…`; Chromium 17 `5fa67e25…`; `MANIFEST RC=0` в serial, хостовая проверка OK, записей после манифеста нет |
| `SHUTDOWN` | **PASS** | все три `QEMU_RC=0`, `qemu-img check` 0, `guest_power_down=true`, IO 0/0, `Power down`; внутренний poweroff выполнен, fallback `POWEROFF_RC=1` во время идущего выключения |
| `READINESS` | **BLOCKED** | `RC=3`, 86 с; `blocked_by=[XGW_GATEWAY_NOT_HEALTHY, XGW_MEMBERS_UNAVAILABLE, XGW_WATCHDOG_INCOMPLETE]`; `window_check=BLOCKED`, `reload_pending_only=false`; `daemon_snapshot=current`; see details |
| `HOST_READY` | **BLOCKED** | готовность ThinkCentre не подтверждена; требуется отдельное решение владельца; никаких действий с systemd, службами, сетью и шлюзом не выполнялось |
| `ARCHIVE` / `NATIVE_BUILD` | **SKIPPED** | полный CI, сборка, установка и откаты не повторялись; архивы только сверены |
| `HOST_SUDO` / `PRIORITY_CHANGE` | **SKIPPED** | `sudo` на хосте и изменение приоритетов не выполнялись |
| `HOST_RELOAD` / `APPLY` | **SKIPPED** | перечитывания, перезапуска, установки и применения не было; `SYSTEMD_RELOAD_PENDING` не менялся |
| `LIVE_RUSTDESK` / `LIVE_YOUTUBE` / `DAY_SELECTIVE` | **NOT_RUN** | живые и сетевые проверки не входили в ТЗ |

## Кадры и визуальный осмотр (24/24)

| Набор | Кадров сохранено | Просмотрено | Что видно |
| --- | --- | --- | --- |
| Qt `builtin` (светлая тема) | 4 | 4 | «Отвечают» и «Все» читаемы; выбранный фильтр и фокус различимы; в «Отвечают» 2 строки, в «Все» 6 строк, групповые действия видны; подсказка «Работающие участники и запасные со свежей успешной проверкой.» умещается; пустой список показывает «Нет свежих ответов…» |
| Qt `proton` (тёмная боковая панель) | 4 | 4 | вкладки «Все / Отвечают / Выбранные» читаемы, фокус и выбранная вкладка различимы; 2 строки в «Отвечают», 6 в «Все»; подсказка «Живые участники и запасные со свежей успешной проверкой.» умещается; пустое состояние читаемо; групповых действий в панели нет по макету, нижние действия видимы |
| Firefox `1280` | 4 | 4 | вкладки и выбранный фильтр читаемы; фокус на «Все (6)» виден; подсказка в границах 1280×850 и привязана к кнопке; в «Все» видны 6 строк (список прокручиваем) и групповые действия; пустое состояние и подсказка читаемы |
| Firefox `390` | 4 | 4 | компактная раскладка без потери кириллицы и обрезанных кнопок; подсказка в границах 390×850 и привязана к «Все (6)»; строки и групповые действия доступны; пустое состояние читаемо |
| Chromium `1280` | 4 | 4 | то же: читаемые вкладки/фильтр/фокус, подсказка в границах и у кнопки, 6 строк в «Все», групповые действия, пустое состояние |
| Chromium `390` | 4 | 4 | компактная раскладка; подсказка в границах 390×850 и у «Все (6)»; кнопки и значки видимы (в активной строке крестик переносится на вторую строку — допустимый перенос, не обрезание); строки/групповые действия и пустое состояние читаемы |

Наложений текста, потери русских символов, обрезанных кнопок и переполнения
подсказок не обнаружено. В Qt кадр `tip` содержит только саму подсказку и не
подтверждает её положение относительно главного окна; в браузерах проверены
обе ширины, границы и привязка к кнопке. Хеши/размеры не подменяли осмотр:
открыты все 24 PNG. Визуальный осмотр — PASS; ручной интерактивный осмотр
не выполнялся (`UI_MANUAL=BLOCKED`).

## Преддопуск ThinkCentre (read-only, один запуск)

- **Интервал:** `08:09:03–08:10:29Z`, 86 с, `RC=3`; повторов запуска не было.
- **Коды блокировки:** `XGW_GATEWAY_NOT_HEALTHY`, `XGW_MEMBERS_UNAVAILABLE`,
  `XGW_WATCHDOG_INCOMPLETE`; `window_check.state=BLOCKED`,
  `reload_pending_only=false`.
- **Наблюдение здоровья:** `completed=4`, `checkpoints=3`, `repeated=1`,
  `reason=XGW_GATEWAY_NOT_HEALTHY`, `stable=false`; `observed_s=60,031`,
  `measurement_span_s=62,409` при `required_s=300` — окно 300 с не набрано.
- **Снимок:** `state=DEGRADED`, `ready=false`, `members.alive=4`,
  `members.dead=1`, `members.unmeasured=0`; `alive/dead` без идентификаторов;
  spares `124` (последний скан OK/SLOW `65`); `rotation.watchdog_phase=checks`,
  `assembly_state=idle`, `decision=null`, `newest_dead_s=0,5`,
  `oldest_dead_s=0,5`, `last_rotation_age_s=7987,5`, `eligible_spares=64`,
  `eligible_paths=51`, `other_eligible_paths=51`; `snapshot_age_s=8,9`,
  `snapshot_time_state=fresh`; `daemon_snapshot=current`.
- **Установленное дерево:** `state=BASELINE`, `expected=636`,
  `matched_baseline=636`, `matched_candidate=604`, `changed=32`, `drift=0`,
  `extra=0`, `missing=0`, `code_only=false`; 32 отличия от кандидата — в
  ожидаемых пределах (README.md в корне установки не входит).
- **Юниты/systemd:** `registered_units` 10/10 (`missing=[]`, `modified=[]`);
  systemd `checked=5`, `confirmed=5`, `unconfirmed=[]`, `drop_ins=[]`,
  `fragment_mismatch=[]`, `reload_pending=[]`; recheck `STABLE`,
  `pending_before=0`, `pending_after=0`, `changed_units=[]`, второе
  подтверждение 5/5.
- **Пакет и ярлыки:** `release_bundle.source=VALID`, `target=MATCH`,
  `version=1.0.9`; `desktop_entrypoints` desktop_file/launcher — `MATCH`;
  `session_desktop_entrypoint` source=system, state=`MATCH`;
  `unit_directives={}` — расхождений нет.
- **Причина остановки:** рабочее состояние ThinkCentre сейчас не готово:
  шлюз не HEALTHY, один участник недоступен, watchdog не завершён; это не
  дефект кандидата и не ошибка стенда. Для продолжения нужно отдельное
  решение владельца; перед будущей установкой проверку следует обновить.
- Сырой JSON и stderr сохранены приватно (`result.json` `7b956f0c…`,
  `read.log` `66eba6a7…`, `ready.sha256` `3d9d75d8…`); в публикацию не входят.

## Артефакты и SHA-256

| Артефакт | Результат | SHA-256 |
| --- | --- | --- |
| `pin.log` / `identity.json` / `TREE.json` / `target-heads.txt` | PASS | `472ee29f…` / `3b61a25a…` / `c7833bff…` / `80eafaf3…` |
| `contracts.xml` / `contracts.log` | 178/178 | `0e3c684f…` / `5615d274…` |
| `sources.sha256` / оверлеи Qt, Firefox, Chromium | PASS | `266eb00b…` / `0f358626…`, `4b250364…`, `00bfa900…` |
| Qt: `results.sha256` (20) / `candidate-builtin.log` / `candidate-proton.log` | PASS | `34d2fd04…` / `04610108…` / `e0a5653f…` |
| Firefox: `results.sha256` (17) / `candidate-firefox.log` | PASS | `627edb3a…` / `1b25dfed…` |
| Chromium: `results.sha256` (17) / `candidate-chromium.log` | PASS | `5fa67e25…` / `1122565c…` |
| `delta.log` / `cleanup.log` / `browser-cleanup.log` | PASS | `643bae9b…` / `e720e4d6…` / `441aa88f…`, `1629201c…` |
| `rc.log` Qt / Firefox / Chromium | PASS | `4b3f6aeb…` / `63d195eb…` / `46340273…` |
| serial Qt / Firefox / Chromium; shutdown | PASS | `321bafe1…`, `054ffbf9…`, `6d555582…`; `b766c513…` |
| readiness `result.json` / `read.log` / `ready.sha256` | BLOCKED | `7b956f0c…` / `66eba6a7…` / `3d9d75d8…` |

Входы, три оверлея, 24 кадра, логи, манифесты, `identity.json`, `TREE.json`,
контракты, readiness-свидетельства и оба архива сохранены локально; кеши
остаются приватными. В публикацию не включены кадры, XML, сырой JSON
готовности, пути, снимки статуса, сырые журналы, конфигурация, имена
устройств/участников, адреса, ключи, идентификаторы загрузки, архивы и образы.

## Вывод

Обязательная автоматическая часть пройдена: PIN, TREE, 178 контрактов,
три VM, четыре сессии, `ARCHIVE_DELTA` 766/33, три очистки, манифесты и
выключения — PASS; 24 кадра сняты, открыты и просмотрены без дефектов
(`UI_CAPTURE=PASS`, `UI_VISUAL=PASS`). `UI_MANUAL=BLOCKED` (нет
интерактивного сеанса). Read-only преддопуск вернул `RC=3` с тремя кодами
(`XGW_GATEWAY_NOT_HEALTHY`, `XGW_MEMBERS_UNAVAILABLE`,
`XGW_WATCHDOG_INCOMPLETE`); `HOST_READY=BLOCKED`, итог задания — **BLOCKED**,
а не PASS. Рабочий шлюз, systemd, сеть, маршруты, RustDesk, DNS,
конфигурация, БД и журналы не изменялись; `SYSTEMD_RELOAD_PENDING` остаётся
открытым.
