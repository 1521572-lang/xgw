# ThinkCentre · P1 · Подписки из архивов в Qt и браузерах · ручной осмотр

**Итог: автоматическая приёмка — BLOCKED; Qt-группа — PASS (4/4 сессии), Firefox и Chromium — BLOCKED (нет кеша браузеров); ручной осмотр — UI_MANUAL=BLOCKED.**
Кандидат `9ebdf2b0` меняет только два helper-файла проверки
(`docs/helpers/release_subscription_ui.py`, `docs/helpers/subscription_ui_session.py`);
поставка не изменена: `TREE=PASS` (710/710, 0 изменений), поэтому полный CI,
сборка, системная установка и откаты не повторялись (`ARCHIVE=SKIPPED`,
`NATIVE_BUILD=SKIPPED`). В единственной поднятой Qt-VM обе роли и оба
Qt-вида прошли: `control/builtin`, `control/proton`, `candidate/builtin`,
`candidate/proton` — `RC=0`, по одному `ARCHIVE=PASS` с правильной суммой,
`MANIFEST=MATCH FILES=636`, `IMPORTS=INSTALLED_PREFIX NO_WRITES=PASS` и
финальному `SUBSCRIPTION_UI=PASS ROLE=… VIEW=…`; `ARCHIVE_DELTA=PASS
MEMBERS=766 CHANGED=24`; очистка, манифест (15 файлов) и выключение — PASS.
Firefox и Chromium не запускались: `BROWSER_CACHE_DIR` не задан, кеш
`browser-base.qcow2/json` в окружении отсутствует; их 4 сессии и обе ширины
(1280/390) помечены **BLOCKED**, успешными не считаются. Поэтому 8 сессий
и 3 VM не набраны и автоматический PASS по ТЗ невозможен.

Локального графического сеанса в гостях нет; Qt-сессии используют
`QT_QPA_PLATFORM=offscreen`, ручной просмотр экранов не выполнялся
(`UI_MANUAL=BLOCKED`). `HOST_SUDO`, `PRIORITY_CHANGE`, `HOST_READY`,
`HOST_RELOAD`, `APPLY` — `SKIPPED`; `LIVE_RUSTDESK`, `LIVE_YOUTUBE`,
`DAY_SELECTIVE` — `NOT_RUN`. Рабочий шлюз, службы, сеть, маршруты, RustDesk,
DNS, конфигурация, БД и журналы не затрагивались.

| Поле | Закреплённое / фактическое значение |
| --- | --- |
| ID | `p1-subscription-ui-archive-2026-12-27-9ebdf2b0` |
| SHA ТЗ / SHA-256 карточки | `43f82ccf897630ea99bd2559c4e25bcaaa3b48dc` / `26073f890722f62309a29d87acd8144097c8d53b1bbf1f0b15ed9767da7c3045` |
| Кандидат / родитель | `9ebdf2b003c98b227acdc76823670cdae81b13c3` / `69b538766a8e59204973e2c0aa347c6ef12bc98e` |
| Ветка и SHA-256 бандла | `refs/heads/codex/subscription-ui-archive-20261227`; `1fc8773c9b32cd90f1751b6a732cf0934100347d2700862701c2ee2ad2b6915c` |
| Tar-суммы | `candidate.tar` `b2f9399f147a66358e50f4bdcf4bf246306e0931636c62d33000da9c0ddc84fc`; `parent.tar` `fb23e8b1f32b3bc12540910025ada33c9485cc7b4c67df4fe479d0eae063da71` |
| Архивы | контроль `control.tar.gz` `5e1b0a5889b7702b51078d724619774cc97334f4516ff6ba391446f83795daaa` (2 214 763 байта); кандидат `candidate.tar.gz` `b555e481b38a4c868f5ce83bf74661a2f84a24387675c896a02a6448e234e80e` (2 223 007 байт) — оба сверены и использованы |
| Предыдущий отчёт / ТЗ | `7fafb84c15f315d6b34a941437e2b37750c998c0` / `b63c9fe73824e8eae2b6bf30c619a08a9c0ac1d5`; MD `cb5fff9a…`, JSON `9ed7c3ed…` — сверены |
| TREE / identity | `TREE.json` `deb13e03cc0291fd9a564e471478e08bc24ade37084c08506333483f0da62ad0`; `identity.json` `268fdb4f…`; `ok=true`, 710/710, `added=removed=changed=[]`; история `1/6/50`, `target_only=0` |
| Изменённые helper-файлы | `docs/helpers/release_subscription_ui.py` (`257d9020…`), `docs/helpers/subscription_ui_session.py` (`ce917cb6…`); список `helper_files_sha256` `7c94bb36…`; поставка и тесты `panel_demo/panel_server_tabs_browser/fake_tailscale` не менялись |
| Full diff от 8510bc16 | 44 / 47 / 49 путей: `82eb2380…` / `0449b607…` / `eb948cef…`; поставляемых изменений 24 (`pool-names` `2e7028d6…`); `changed` 18 (`a9d96e10…`), `names` 33 (`d184065e…`) |
| Целевые ветки | `main` и `integration/proton-ui-20261211` = `30bff0adb238e87b833bdc267fc7cb5741235d5e` (`MATCH`) |
| Входы и кеш Qt | `sources.sha256` `4330c0eb…`; `unit-qt-base.qcow2` `56c6af44…`, `unit-qt-base.json` `db7ddd3e…`, окружение `cac36309…`, принятый qcow2 `b87f0ac5…` — сверены; `OVERLAY-qt.json` `f47695c0…` |
| Кеш браузеров | `BROWSER_CACHE_DIR` не задан; `browser-base.qcow2` (`41128ebe…`) и `browser-base.json` (`f3e284ff…`) отсутствуют; сетевой установки и подмены не было — Firefox/Chromium **BLOCKED** |
| Окно Qt VM | `2026-12-27T05:16:51Z`–`05:23:13Z` (382 с), `QEMU_RC=0`, выключение `PASS`; гость `05:18:17Z`–`05:23:04Z`; образ после прогона проверен (`qemu-img check` RC=0) |
| Время отчёта | `started_at_utc=2026-12-27T05:13:58Z`, `finished_at_utc=2026-12-27T05:28:26Z` |

## Результаты по фазам

| Фаза | Итог | Фактические данные |
| --- | --- | --- |
| `PIN` | **PASS** | 40 с; SHA ТЗ/карточки/бандла, `bundle verify`, `list-heads`, `FETCH_HEAD`; `task^=7fafb84c`, `7fafb84c^^=b63c9fe7`; цепочка `b63c9fe7^=6ed5f481`, `6ed5f481^^=5ca76e90`, `d846a7b6^=da46c4e2`; tar-суммы, 44/47/49, списки поставки, `parent..code` = ровно 2 helper-файла; `PIN=PASS` |
| `TREE` | **PASS** | 4 с; `TREE=PASS FILES=710 CHANGED=0`; `ok=true`, `accepted=parent`, 710/710; история `1/6/50` |
| `TARGET_HEADS` | **MATCH** | обе ветки `30bff0ad…`; движения нет |
| `CACHE` | **PARTIAL** | Qt: PASS (кеш, образ, окружение сверены, оверлей `qt` создан); браузеры: **BLOCKED** (кеш отсутствует) |
| `OFFLINE_GUEST` | **PASS** (Qt) | гость без сети (`-nic none`, только `lo`), без установки XGW; `OFFLINE_GUEST RC=0` (~20 с); окружение до/после `cac36309…` совпало |
| `ARCHIVE_DELTA` | **PASS** | `ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=24`; контроль `5e1b0a58…` и кандидат `b555e481…` сверены по SHA-256 |
| `control/builtin` | **PASS** | 66 с; `RC=0`; `ARCHIVE=PASS SHA256=5e1b0a58…`; `MANIFEST=MATCH FILES=636`; `IMPORTS=INSTALLED_PREFIX NO_WRITES=PASS`; `SUBSCRIPTION_UI=PASS ROLE=control VIEW=builtin` |
| `control/proton` | **PASS** | 62 с; `ARCHIVE=PASS SHA256=5e1b0a58…`; `MANIFEST=MATCH FILES=636`; `IMPORTS=INSTALLED_PREFIX NO_WRITES=PASS`; `SUBSCRIPTION_UI=PASS ROLE=control VIEW=proton` |
| `candidate/builtin` | **PASS** | 61 с; `ARCHIVE=PASS SHA256=b555e481…`; `MANIFEST=MATCH FILES=636`; `IMPORTS=INSTALLED_PREFIX NO_WRITES=PASS`; `SUBSCRIPTION_UI=PASS ROLE=candidate VIEW=builtin` |
| `candidate/proton` | **PASS** | 63 с; `ARCHIVE=PASS SHA256=b555e481…`; `MANIFEST=MATCH FILES=636`; `IMPORTS=INSTALLED_PREFIX NO_WRITES=PASS`; `SUBSCRIPTION_UI=PASS ROLE=candidate VIEW=proton` |
| `control/firefox`, `control/chromium`, `candidate/firefox`, `candidate/chromium` | **BLOCKED** | кеш браузеров отсутствует; VM не поднимались; `BROWSER_CACHE=PASS`, версия движка, `SERVED_ASSETS=PASS FILES=8`, `VIEWPORT=1280/390 RESULT=PASS` отсутствуют; ширины 1280 и 390 не проверялись |
| `UI_MANUAL` | **BLOCKED** | локального графического сеанса в изолированной VM нет; Qt-сессии идут offscreen; визуальный осмотр Proton/Qt (читаемость, обрезание подписей, фокус, «Все») вручную не выполнялся; автоматические Qt-результаты учтены отдельно |
| `CLEANUP` | **PASS** (Qt) | `CLEANUP RC=0`; `ns-before/after` пусты; `ENVIRONMENT RC=0` (до/после равны); временный `xgw-sub-ui-*` в TMP отсутствует; процессов XGW/браузеров нет; 6 входов OK; браузеры — BLOCKED (не запускались) |
| `MANIFEST` | **PASS** (Qt) | `results.sha256` — 15 файлов, SHA-256 `86a190b36ef924718bd71488f149a3809d4f89675c3f8c77de55cf46c7e6a9d4`; гость `MANIFEST RC=0`, хостовая проверка всех 15 записей — OK; браузеры — BLOCKED |
| `SHUTDOWN` | **PASS** (Qt) | `QEMU_RC=0`, `qemu-img check` RC=0, `guest_power_down=true`, IO ошибок 0/0, `reboot: Power down`; выход QEMU `05:23:13Z`; внутренний `sudo systemctl poweroff` выполнен, fallback обвязки вернул `POWEROFF_RC=1` уже во время выключения (на итог не влияет) |
| `ARCHIVE` / `NATIVE_BUILD` | **SKIPPED** | архивная VM, нативная сборка, системная установка и откаты не повторялись; оба архива и протоколы сохранены |
| `HOST_SUDO` / `PRIORITY_CHANGE` | **SKIPPED** | на хосте `sudo` и изменение приоритетов не выполнялись |
| `HOST_READY` / `HOST_RELOAD` / `APPLY` | **SKIPPED** | рабочий шлюз, systemd, БД, RustDesk и трафик не затрагивались; `SYSTEMD_RELOAD_PENDING` открыт |
| `LIVE_RUSTDESK` / `LIVE_YOUTUBE` / `DAY_SELECTIVE` | **NOT_RUN** | живые проверки не входили в ТЗ |

## Матрица 2 × 4

| Роль | Qt `builtin` | Qt `proton` | Firefox `firefox` | Chromium `chromium` |
| --- | --- | --- | --- | --- |
| `control` (`5e1b0a58…`) | **PASS** 66 с | **PASS** 62 с | **BLOCKED** (нет кеша) | **BLOCKED** (нет кеша) |
| `candidate` (`b555e481…`) | **PASS** 61 с | **PASS** 63 с | **BLOCKED** (нет кеша) | **BLOCKED** (нет кеша) |

Ширины браузеров `1280` и `390`: для Firefox и Chromium — **BLOCKED**
(0 из 4 браузерных сессий, 0 из 8 браузерных ширин). Автоматический PASS
недопустим: пройдено 4 из 8 сессий и 1 из 3 VM.

## Что проверили Qt-сессии

- **Контроль:** в каждом виде показаны все семь имён, включая «Белые
  списки» (`Active`, `Белые списки`, `Offline`, `Expired`, `Slow`,
  `Disabled`, `Waiting`) — стенд чувствителен к метке.
- **Кандидат:** в данных панели и в «Все» — шесть строк; в «Отвечают» —
  только `Active` и `Slow`; `Offline`, `Expired`, `Disabled`, `Waiting`
  доступны только в полном списке; «Белые списки» исключены даже при
  положительном ответе. Проверены отсутствие дубликатов, пустой список и
  подсказка при недоступном ядре, восстановление двух ответов и сохранение
  фильтра после смены вкладки и обновления.
- **`builtin`:** реальные `ServersPage` и `Sidebar` под PyQt6 offscreen;
  клавиатура (`Space`), поиск `Expired`, независимость FreePool, отсутствие
  команд выбора/изменения; у кандидата проверена видимость групповых действий.
- **`proton`:** реальные `Sidebar`/`tabs` встроенного Qt; `Tab`/`Left`,
  поиск `Expired`, вкладки `responding`/`admitted`, независимость FreePool,
  отсутствие вызовов действий; в контроле — семь имён, без фильтра.
- Браузерные проверки (`aria-pressed`, фокус, подсказки, Escape/Tab/Space,
  групповые действия, счётчики 2→0→2, `SERVED_ASSETS`, ширины 1280/390) **не
  выполнялись** из-за отсутствия кеша и в PASS не засчитываются.

## Первая ошибка / причина BLOCKED

Единственная причина неполной приёмки — отсутствие кеша браузеров:
`BROWSER_CACHE_DIR` не задан, `browser-base.qcow2` и `browser-base.json` с
закреплёнными суммами в окружении не найдены. Сетевые установки, создание
заменителя кеша и подмена входов запрещены ТЗ и не выполнялись. Это
ограничение доступного входа, а не сбой продукта или Qt-стенда: все
доступные Qt-сессии прошли. Браузерные VM, их очистка, манифесты и
выключение отсутствуют (BLOCKED), а не считаются успешными.

## Артефакты и SHA-256

| Артефакт | Результат | SHA-256 |
| --- | --- | --- |
| `pin.log` / `identity.json` / `TREE.json` / `target-heads.txt` | PASS | `b3b652a9…` / `268fdb4f…` / `deb13e03…` / `80eafaf3…` |
| `OVERLAY-qt.json` / `qt.sha256` | PASS | `f47695c0…` / `7a0299a8…` |
| `delta.log` | 766/24 | `03be2845f11148b2ab9f872a413a447d80a912994b01bd58236b43eca28d11b9` |
| `control-builtin.log` / `control-proton.log` | PASS | `10598588…` / `43b86960…` |
| `candidate-builtin.log` / `candidate-proton.log` | PASS | `d73af082…` / `25904597…` |
| `rc.log` / `cleanup.log` / `OFFLINE.log` | PASS | `873e5245…` / `f6a446d6…` / `4079db5b…` |
| `results.sha256` (15) | PASS | `86a190b36ef924718bd71488f149a3809d4f89675c3f8c77de55cf46c7e6a9d4` |
| `qt-SHUTDOWN.json` / `qt-image-check.txt` | PASS | `b766c513…` / `4cd1412e…` |
| `qt-serial.log` / `browser-cache-check.txt` | PASS / BLOCKED | `cb8a69a4…` / `b448d7ed…` |

Сырые логи, результаты Qt-VM, `sources.sha256`, `previous.json`, `pool-names`,
оба архива (`control.tar.gz`, `candidate.tar.gz`), `identity.json`, `TREE.json`,
`results.sha256` и `OVERLAY-qt.json` сохранены локально для следующего этапа.
В публикацию включены только обезличенные итоги; в отчёте нет локальных
путей хоста, идентификаторов загрузки, адресов, URL с токенами, cookies,
настроек, образов, скриншотов и полных журналов.

## Вывод

Доступная часть выполнена полностью: Qt-группа — **PASS** (4/4 сессии,
обе роли, оба вида, правильные `ARCHIVE`/`MANIFEST`/`IMPORTS`/`SUBSCRIPTION_UI`,
дельта 766/24, очистка, манифест 15 файлов и штатное выключение). Firefox и
Chromium — **BLOCKED** из-за отсутствия кеша браузеров; ручной осмотр —
**BLOCKED** из-за отсутствия графического сеанса. Итоговая автоматическая
приёмка — **BLOCKED**, не PASS; продукт и стенд в доступной Qt-части
замечаний не дали. Рабочий шлюз, службы, сеть, RustDesk, DNS, конфигурация,
БД и журналы не затрагивались; `SYSTEMD_RELOAD_PENDING` остаётся открытым.
