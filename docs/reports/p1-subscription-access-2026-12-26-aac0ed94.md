# ThinkCentre · P1 · RustDesk через VPN, фильтры подписок и репетиция обновления

**Итог: CI — FAIL; репетиция поставки (repack-only) — PASS, `NATIVE_BUILD=BLOCKED`.**
В CI `ACCESS` дал **30/31**: `tests/test_nft.py::test_rustdesk_kernel_offload_keeps_both_transports_in_capture`
упал на `assert len(entries) == 2` — в цепочке `output` оказалось 3 правила
(дополнительно `udp dport 443` помимо TCP/UDP-исключений RustDesk).
`CORE` прошёл **715/715**, включая оба прежних 15-секундных тайм-аута;
`POOL` — 53/53. Полный `UNIT_QT` — **FAIL**: 6 571 тест, 6 460 passed, **12 failed**,
99 skipped; 11 исходных случаев изменили исход passed→failure
(3× `test_singbox_generations::test_preview_and_direct_bridge_use_member_tag_country`,
2× `test_xray_restart_sections`, 6× `test_zapret2_management::test_selective_youtube_client_priority`),
плюс новый rustdesk-тест. `DNS` — 53/53 PASS, `NFT` — 17/18 (тот же
rustdesk-тест), `UNIT_SUMMARY RC=2`, `AUDIT RC=1` (первая проверка
`AssertionError: ACCESS`), `JUNIT.sha256` не создан; `CI_CLEANUP` и
`CI_SHUTDOWN` — PASS.

Пакет для репетиции собран воспроизводимо без нативной пересборки:
`REPACK_CONTROL=PASS` (побайтовое воспроизведение v0.2.0), `REPACK_A/B` и
`REPRODUCIBLE` — PASS, оба архива `b555e481…`, 2 223 007 байт;
`DELTA_FREEPOOL` — 766 членов / 24 изменения; `DELTA_V020` — 766 / 33.
Архивная VM (третий, исправленный прогон) прошла `TARGET` 81/81,
`ARCHIVE_QT` 53/53, `ARCHIVE_DNS` 1/1 с четырьмя `PLAIN_53=0`,
`ARCHIVE_RUSTDESK` 2/2, `SYSTEM` 1/1 и `ARCHIVE_AUDIT=PASS`; четыре
DNS-маркера, откаты и отпечатки Qt подтверждены. `UI_MANUAL=BLOCKED`:
интерактивный графический осмотр в headless-VM не выполнялся; автоматические
Qt-группы отражены в `UNIT_QT`/`ACCESS`.

`HOST_SUDO`, `PRIORITY_CHANGE`, `HOST_READY`, `HOST_RELOAD`, `APPLY` —
`SKIPPED`; `LIVE_YOUTUBE`, `DAY_SELECTIVE`, `LIVE_RUSTDESK` — `NOT_RUN`;
рабочий шлюз, RustDesk, службы, конфигурация, БД, журналы и трафик хоста не
затрагивались.

| Поле | Закреплённое / фактическое значение |
| --- | --- |
| ID | `p1-subscription-access-2026-12-26-aac0ed94` |
| SHA ТЗ / SHA-256 карточки | `d846a7b6cd602414276c100cb06313a9595e09ff` / `8580a251d7f5d29601d78dcda1a194811ca2f5c45a73318715b97eaaa96f36d9` |
| Кандидат / родитель | `aac0ed94be1d7a04e25b27b52ccc55bb3e1e7412` / `7104cc243666e54a9277bb701c72a22bcf1b1d50` |
| База инкремента / FreePool Qt / цель | `a433622221c81fa6270696ac14428bf54b99c929` / `8510bc167cd52cbfecad5e4c7f388e01c0551397` / `30bff0adb238e87b833bdc267fc7cb5741235d5e` |
| Предыдущий отчёт | commit `f7cbd6e30f49344ba5b6edfaa13c2d2e14b059f3`; MD `1d5f12bb2039ad20c174681b076e559842cee8cc30a1b6db7581b06ba1a83343`, JSON `2bed42f7b2a732a3ec26fa1b9e51d431ff5717752afb16dc66af2eff4975e826` — сверены |
| Предыдущее ТЗ | `fcb0871f745e6bda2f09f8a078638327d264f9a3`; его карточка `a45edb28…` и бандл `aeb8be47…` — сверены |
| Ветка и SHA-256 бандла | `refs/heads/codex/subscription-access-20261226`; `a1360b1fce7fcb309d2cf218185e7a454c4693f55338011ac0f62f0c32a56b08`; `bundle verify` OK, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, родитель = `7104cc24…`, `parent^` = `a4336222…` |
| Tar-суммы | `candidate.tar` `8646e9fcda693a12a4d5437a627411035aa44a4f638e867ca8fee18e643fccd1`; `parent.tar` `d924df6bd7bcf72129d307c84ae5807fd99697d44ed8f8cf2970c75c1b280b60`; `old.tar` `744b948c84257b163892eaa6184f00ea988f21888f1141cda2a4d631c75af2ea`; `pool.tar` `8cb0fc9de744022b4fc563eff23222fe122ded75b464cb2aa249f9f304aba597`; `target.tar` `e664a2eafec9d50f5c882b43b022ee7794de881835997f8252117470da2b76a8` — сверены |
| Списки поставки | `changed` от `8510bc16` SHA-256 `82eb2380…`; `changed` от `a4336222` `d184065e…`; `pool-names` `a9d96e10…` (24); `names` `2e7028d6…` (33); `pool-names` (12) `7316e706…`; `names` (28) `7aaa8b61…` |
| Контрольный JUnit | `894a622dd34a66cd2f790a1d7387a87d9d7b47804414eb602c2f362a875429ec` (6540 тестов, 6441 passed, 99 skipped) — сверен |
| Входы CI | `sources.sha256` SHA-256 `402a0def31930ad78239025fe89e80abf0dc9e7cf2c7efc42757360848d5990f`; `candidate.tar`, `baseline.xml`, инвентарь — сверены |
| Кеш и образ | `unit-qt-base.qcow2` `56c6af44…`, `unit-qt-base.json` `db7ddd3e…`, `unit-qt-environment.txt` `cac36309…`; принятый qcow2 `b87f0ac5…` — сверены |
| Репетиционный архив | `b555e481b38a4c868f5ce83bf74661a2f84a24387675c896a02a6448e234e80e`, 2 223 007 байт; A и B идентичны; v0.2.0 control совпал с `ae5c6b30…` |
| Старые архивы-входы | FreePool Qt `5e1b0a5889b7702b51078d724619774cc97334f4516ff6ba391446f83795daaa` (2 214 763); v0.2.0 `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236` (2 210 773) — сверены |
| Версии и VM | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-56-generic`, QEMU 8.2.2, Python 3.12.3, gcc 13.3.0-6ubuntu2~24.04.2, libc 2.39-0ubuntu8.14; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, pytest 8.4.2, coverage 7.10.7, PyQt 6.6.1, Qt 6.4.2, Node.js 18.19.1, Xray 26.11.9, sing-box 1.14.9; VM: KVM, 4 vCPU, 4096 МБ |
| Окно PREP VM | `2026-12-26T22:25:13Z`–`22:36:11Z` (658 с), `QEMU_RC=0`, выключение `PASS`, образ проверен |
| Окно CI VM | `2026-12-26T22:07:05Z`–`2026-12-27T01:34:22Z` (12437 с), `QEMU_RC=0`, выключение `PASS`, `qemu_exit_at_utc=2026-12-27T01:34:22Z`; `UNIT_QT RC=1` (11376 с) |
| Окно ARCHIVE VM (итог) | `2026-12-26T23:16:59Z`–`23:52:14Z` (2115 с), `QEMU_RC=0`, выключение `PASS`, `qemu_exit_at_utc=2026-12-26T23:52:14Z` |
| Время отчёта | `started_at_utc=2026-12-26T22:02:44Z`, `finished_at_utc=2026-12-27T01:39:00Z` |

## Результаты по фазам

| Фаза | Итог | Фактические данные |
| --- | --- | --- |
| `PIN` | **PASS** | `task^=f7cbd6e3`, `f7cbd6e3^^=fcb0871f`, `parent=7104cc24`, `parent^=a4336222`; SHA ТЗ, карточки и бандла; `bundle verify`, `list-heads`, `FETCH_HEAD`; tar-суммы, списки, суммы предыдущего отчёта, входы, образ и кеш сверены; `PIN=PASS` |
| `TREE` | **PASS** | `RC=2`, `ok=false` (ожидаемо из-за 18 правок); `release_inputs` 710/710; `accepted_history` от `a4336222`: `candidate_only=2`, `target_only=0`; цели: `8510bc16` — 4/0, `30bff0ad` — 48/0 |
| `TREE_DELTA` | **PASS** | подтверждены все 18 имён (`config.example.toml`, `src/xgw/actions.py`, `config.py`, `daemon.py`, `engine.py`, `freepool/store.py`, `generator/builder.py`, `gui/listing.py`, `gui/pages.py`, `model.py`, `net/capture.py`, `net/nft.py`, `ui/app.js`, `ui/index.html`, `watch/panel.py`, `zapret2.py`, `vpn_ui/xgw/catalog.py`, `vpn_ui/xgw/sidebar.py`), история 2/4/48 и `added/removed=[]`; `TREE_DELTA=PASS CHANGED=18` |
| `TARGET_HEADS` | **MATCH** | `main` и `integration/proton-ui-20261211` = `30bff0adb238e87b833bdc267fc7cb5741235d5e` |
| `CACHE` | **PASS** | кеш da46c4e2 сверен; созданы оверлеи `ci` и `archive` от принятого образа и кеша; `schema=1`, профиль `noble-unit-qt`; `cache.sha256` проверен |
| `NATIVE_BUILD` | **BLOCKED** | нативная пересборка не выполнялась (только repack на неизменённом компоненте из v0.2.0); `echo NATIVE_BUILD=BLOCKED REPACK_ONLY=1` |
| `REPACK_CONTROL` | **PASS** | `release_repack.py` на исходниках `30bff0ad` + baseline `ae5c6b30…` побайтно воспроизвёл v0.2.0 (2 210 773 байта) |
| `REPACK_A` / `REPACK_B` | **PASS** | два независимых repack с `umask 077` и `022`; каждый архив `b555e481…`, 2 223 007 байт; `.sha256` внутри совпали |
| `REPRODUCIBLE` | **PASS** | архивы A и B побайтно равны (`cmp`), суммы и размеры совпали |
| `DELTA_FREEPOOL` | **PASS** | `ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=24` |
| `DELTA_V020` | **PASS** | `ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=33` |
| `OFFLINE_GUEST` | **PASS** | CI VM без сети; `PACKAGES=PASS`, `OFFLINE_GUEST=PASS`; инвентарь совпал |
| `ACCESS` | **FAIL** | 30/31 passed, 1 failed, 0 errors, 0 skipped; `tests/test_nft.py::test_rustdesk_kernel_offload_keeps_both_transports_in_capture` — `AssertionError: assert 3 == 2` на `len(entries)` в цепочке `output`: три правила вместо двух (`udp dport 443` + TCP/UDP-исключения RustDesk). Остальные 30 тестов, включая политику RustDesk, прошли |
| `POOL` | **PASS** | 53/53 passed, 0 failed/errors/skipped |
| `CORE` | **PASS** | 715/715 passed, 0 failed/errors/skipped; оба прежних 15-секундных теста (`test_reject_unqualified_vpn[idle]`, `test_reject_false_success[partial]`) прошли |
| `DNS` | **PASS** | `DNS RC=0`; 53 tests: 53 passed, 0 failed/errors/skipped (22.5 с): `test_dns_protection.py` 52 + `test_net::test_strict_dns_waits_for_the_applied_generation_and_recovers` 1; `DNS.xml` SHA-256 `a3c00df5…` |
| `NFT` | **FAIL** | `NFT RC=1`; 18 tests: 17 passed, **1 failed**, 0 errors/skipped (21.6 с): `tests.test_nft::test_rustdesk_kernel_offload_keeps_both_transports_in_capture` (`assert 3 == 2`); `NFT.xml` SHA-256 `bc4a0f35…` |
| `UI_MANUAL` | **BLOCKED** | интерактивный осмотр Proton/Qt-интерфейсов не выполнялся: изолированные VM headless, без графического сеанса; автоматические Qt-тесты и `test_subscription_access` отражены отдельно; ссылка с кодом входа не публиковалась |
| `UNIT_QT` | **FAIL** | `UNIT_QT RC=1 seconds=11376`; JUnit: **6571 tests — 6460 passed, 12 failed, 0 errors, 99 skipped**; группы: `unit` 6298 (6187 passed / 12 failed / 99 skipped), `test_gui_poll` 12, `test_gui_qt` 60, `test_gui_pool_replies` 53, `test_vpn_ui_map_visibility` 1, `test_vpn_ui_sidebar` 44, `test_vpn_ui_window` 9, `test_vpn_ui_dashboard` 94 — все Qt-группы без падений. Покрытие: строки 45 204/50 872 = **88,86%**, ветви 14 603/17 514 = **83,38%**. `junit.xml` SHA-256 `f1876d8704a5acbf25eb3b5b180f01ea2575f8c23837d128a7241826de4dcde7`, `coverage.xml` `f3c464f89e8257d8951694ae862954b99b4642e87f563821a981ae20b9958163`; внутри pytest 10 367,81 с |
| `UNIT_SUMMARY` | **FAIL** | `UNIT_SUMMARY RC=2`; `ok=false`; `total={passed:6460, failure:12, error:0, skipped:99}`; `focus.cases=852`, `focus.reports=4`, `focus.added.actual=31` = `expected=31`, `not_in_focus=[]`, `focus_not_passed` = `test_nft::test_rustdesk_kernel_offload_keeps_both_transports_in_capture`, `combined_not_passed` — тот же; `baseline={baseline_cases:6540, missing_tests:[], added_tests:31, new_skips:[]}`. Сравнение имён и исходов: отсутствующих 0, новых пропусков 0, добавлено 31 (`ACCESS`), у 11 исходных случаев исход changed `passed→failure` (3+2+6 перечисленных выше), плюс 1 новый провал; всего 12 failure. SHA-256 `637adbe22b2b82817ac74568eadef5ec4071070ef853baf389365a846d95cf50` |
| `AUDIT` | **FAIL** | `AUDIT RC=1`; первая проверка `rc.log` упала на `ACCESS`: `AssertionError: ACCESS` (в `rc.log` строка `ACCESS RC=1`). `AUDIT.log` SHA-256 `f7115bc4a1ad9d631d17901742f1043ab7eebb598b7158b71b3801c34b791dc3`; `JUNIT.sha256` не создан (`null`). Диагностика по исходным XML подтвердила все имена/исходы и 12 падений; аудит не изменялся |
| `CI_CLEANUP` | **PASS** | `CI_CLEANUP RC=0`; `ns-before`/`ns-after` пусты, `ns.diff` пуст; `before.txt`=`after.txt`=`cac36309…`; `inputs-after.log` — 3 входа OK; `LEFTOVER_PROCESSES=0`, `SERVICE_STATE=inactive`; `results.sha256` (30 файлов) сверен, `MANIFEST RC=0`; `JUNIT.sha256` не создан |
| `CI_SHUTDOWN` | **PASS** | `QEMU_RC=0`, `qemu-img check` RC=0, `guest_power_down=true`, IO ошибок 0/0, `reboot: Power down`; время выхода QEMU `01:34:22Z` |
| `PREPARE` | **PASS** | подготовительная VM с сетью; `APT_UPDATE_RC=0`, `APT_INSTALL_RC=0`, 972 пакета, все инструменты (`systemd-nspawn`, `machinectl`, `nsenter`, `ip`, `nft`, `nmcli`, `ufw`, `dnsmasq`, `sstpc`, `curl`, `rg`) найдены; штатное выключение, `QEMU_RC=0`, образ проверен |
| `TARGET` | **PASS** | 81/81 passed, 0 failed/errors/skipped |
| `ARCHIVE_QT` | **PASS** | 53/53 passed, 0 failed/errors/skipped |
| `ARCHIVE_DNS` | **PASS** | 1/1 passed; маркеры: `online PLAIN_53=0`, `offline PLAIN_53=0`, `stopped PLAIN_53=0`, `disabled PLAIN_53=0` |
| `ARCHIVE_RUSTDESK` | **PASS** | 2/2 passed: `test_service_ports_and_neighbor_have_opposite_routes[False]` и `[True]`; оба источника (`gw`, `lan`), служебные порты и соседний TCP 21120; расхождений в контрольном порту нет |
| `SYSTEM` | **PASS** | 1/1 passed (1472.3 с); `RELEASE_FRESH_OK`, `RELEASE_UPGRADE_OK`, `RELEASE_RESTORE_OK`, `RELEASE_REMOVAL_OK`; 636 файлов, 11 отказов; 6 HTTP-ресурсов, 17 хешей проверены; БД/службы/маршруты/YouTube/Qt-фильтр подтверждены |
| `ARCHIVE_AUDIT` | **PASS** | `AUDIT=PASS PHASES=16 REJECTED=11 HTTP=96 FILE_HASHES=272 PANEL_STATE=16 EMPTY=1 PRESERVED=15 NEXT_DAY=0 ROUTE_POLICY=16 POOL_REPLIES=16 ARCHIVE_QT=53` |
| `ARCHIVE_CLEANUP` | **PASS** | `ns` 0/0; процессы тестов/стенда и `machinectl` отсутствуют; инвентарь пакетов до/после и после подготовки совпал (972 строки); корень machine удалён; `MANIFEST RC=0` |
| `ARCHIVE_SHUTDOWN` | **PASS** | `QEMU_RC=0`, `qemu-img check` RC=0, `guest_power_down=true`, IO ошибок 0/0, `reboot: Power down`; время выхода QEMU `23:52:14Z` |
| `HOST_SUDO` / `PRIORITY_CHANGE` | **SKIPPED** | на хосте `sudo` и изменение приоритетов не выполнялись |
| `HOST_READY` / `HOST_RELOAD` / `APPLY` | **SKIPPED** | рабочий шлюз, systemd, БД, RustDesk и трафик не затрагивались; `SYSTEMD_RELOAD_PENDING` открыт |
| `LIVE_YOUTUBE` / `DAY_SELECTIVE` / `LIVE_RUSTDESK` | **NOT_RUN** | живые проверки не входили в ТЗ; доступность публичного ID/реле RustDesk и реального сеанса не проверялась |

## Повторы и первые ошибки

- **CI:** `CORE` впервые выполнен с двумя прежними 15-секундными тайм-аутами
  (в отчёте da46c4e2); в этом прогоне оба теста прошли, `CORE` 715/715.
  `ACCESS` выполнялся один раз: 30/31, первая ошибка —
  `test_rustdesk_kernel_offload_keeps_both_transports_in_capture`, `assert 3 == 2`.
- **Архив, прогон 1** (`22:36:57–22:41:15Z`, `QEMU_RC=0`): остановлен на
  `cmp: unit-qt-environment.txt: No such file` — в моей обвязке было лишнее
  сравнение инвентаря с диском входов (в карточке D его нет); частичные
  результаты сохранены как `archive-run1`.
- **Архив, прогон 2** (`22:42:05–23:13:16Z`, `QEMU_RC=0`): `TARGET` 81/81,
  `ARCHIVE_QT` 53/53, `SYSTEM` 1/1, аудит и выключение прошли;
  `ARCHIVE_DNS`/`ARCHIVE_RUSTDESK` не собрались из-за `ModuleNotFoundError:
  No module named 'pins'` — в payload не был скопирован `tests/pins.py`;
  исправлена обвязка, результаты сохранены как `archive-run2`.
- **Архив, прогон 3** (`23:16:59–23:52:14Z`, `QEMU_RC=0`): полный успех всех фаз
  (см. ниже); исправление затронуло только копирование `tests/pins.py` в
  тестовый payload.

## Детали архива

Подготовительный сеанс (сеть разрешена) установил 972 пакета, включая
`systemd-container`, `network-manager`, `sstp-client`, `dnsutils`, `liblua5.4-0`
и `ripgrep`; все требуемые инструменты и `systemd-nspawn`/`machinectl`
доступны. Инвентарь после подготовки (`prep-packages.txt`), до и после
архивного прогона совпал побайтно: SHA-256 `14d6c153…` (972 строки).

В архивной VM без сети (`-nic none`, только `lo`) `PACKAGES=PASS` и
`OFFLINE_GUEST=PASS`. `TARGET` — 81/81 (15.0 с), `ARCHIVE_QT` — 53/53
(10.6 с, импортированы `listing`, `pages`, `catalog` из распакованного
архива), `ARCHIVE_DNS` — 1/1 (201.9 с) с четырьмя маркерами
`DNS_STAGE=online/offline/stopped/disabled PLAIN_53=0`,
`ARCHIVE_RUSTDESK` — 2/2 (94.9 с). `SYSTEM` — 1/1 (1472.3 с): 636 файлов,
откаты `REJECTED=11`, `RELEASE_RESTORE_OK`, `LOCAL_RESTORE_OK`,
`RELEASE_REMOVAL_OK`; отпечатки Qt: FRESH и UPGRADE
`64a09d099ac38f95`, REJECTED/RESTORE `567839ff1b755248`. Аудит:
`AUDIT=PASS PHASES=16 REJECTED=11 HTTP=96 FILE_HASHES=272 PANEL_STATE=16
EMPTY=1 PRESERVED=15 NEXT_DAY=0 ROUTE_POLICY=16 POOL_REPLIES=16 ARCHIVE_QT=53`;
проверены 6 HTTP-ресурсов, 17 хешей, БД, службы, маршрут через подписку,
исключение YouTube и фильтр Qt; `results.sha256` (26 файлов) сверен,
`machinectl` 0, процессов стенда/тестов нет, корень machine удалён.
Обе политики RustDesk (`rustdesk_direct=False` и `True`) проверены с двух
источников (`gw` и `lan`) по 7 подключениям (TCP 21115–21119, UDP 21116 и
соседний TCP 21120): маршруты служебных портов и контрольного соседа
противоположны и совпали с ожидаемыми; расхождений в контрольном порту нет.
Архивный прогон завершён штатным `Power down`, QEMU `RC=0`, образ проверен.

Первые ошибки повторных прогонов (`archive-run1`: лишний `cmp` в обвязке;
`archive-run2`: не скопирован `tests/pins.py`) сохранены вместе с частичными
результатами; они не связаны с содержимым кандидата и исправлены в обвязке.

## Артефакты и SHA-256

| Артефакт | Результат | SHA-256 |
| --- | --- | --- |
| `pin.log` / `TREE.json` / `target-heads.txt` | PASS | `ff939866…` / `d6e3f6c1…` / `80eafaf3…` |
| `phaseB.log` / `DELTA-FREEPOOL.log` / `DELTA-V020.log` | PASS | `3e214c10…` / `03be2845…` / `643bae9b…` |
| `BUILD-a.log` / `BUILD-b.log` | PASS | `bf0a9139…` / `c05b6f81…` |
| `upgrade.tar.gz` (A=B) | 2 223 007 байт | `b555e481b38a4c868f5ce83bf74661a2f84a24387675c896a02a6448e234e80e` |
| `TARGET.xml` / `ARCHIVE_QT.xml` | 81/81 / 53/53 | `f06893bf479949743de40b206cbb2e0b225686350bd53debaa71e74a0ed9e9f0` / `5b6c40ab3d1cffc56cc60a5ec3815c5d5e06c0f37e8d5dbea9d03e6b562ddcc3` |
| `ARCHIVE_DNS.xml` / `stages.txt` | 1/1, 4 маркера | `d7c8269977947cdaaad4cb3c2f2e21ba320ceb1d4f386c0ceb212d8ebfce8c58` / `8ebf5c0899fc225e72f0feed67d9bccd1eae158db5215ad06fdb9e5799bdc774` |
| `ARCHIVE_RUSTDESK.xml` | 2/2 | `90cc192be9c8ef169e0d2951d297efce473fedb37f75b41725094cf4651ad20d` |
| `SYSTEM.xml` / `AUDIT.log` | 1/1 / PASS | `0fd793820976e28deb3aa36d894fc6b3243700505d44d787bbd3efb08e942b1b` / `e4095be06bb171ac41b301e31621b32ab64ab646a3124f1d67bbbe02351f4c64` |
| `results.sha256` (архив) | 26 файлов, сверен | `d530049cd6436c18e7ffa43106cedaba3c1ee6d93152918a7422930333131f80` |
| `packages-*.txt` (972 строки) | prep = before = after | `14d6c153088874c45f31c257d4fb80e00b10df176e9f009c0684c6f06babac73` |
| `archive-SHUTDOWN.json` | PASS | `b766c513806e94a79166ff09fd5bb16eddfc043523c8cfabaeea5578ae61b305` |
| CI: `ACCESS.xml` / `CORE.xml` / `POOL.xml` | 30/31 / 715/715 / 53/53 | `ACCESS.xml` `f5efb703…`, `CORE.xml` `69311b2f…`, `POOL.xml` `7b3bd9e0…`, `DNS.xml` `a3c00df5…`, `NFT.xml` `bc4a0f35…` |
| CI: `unit-qt/junit.xml` | 6571 тест: 6460 passed, 12 failed, 0 errors, 99 skipped | `f1876d8704a5acbf25eb3b5b180f01ea2575f8c23837d128a7241826de4dcde7` |
| CI: `unit-qt/coverage.xml` | 88,86% строк / 83,38% ветвей | `f3c464f89e8257d8951694ae862954b99b4642e87f563821a981ae20b9958163` |
| CI: `UNIT_SUMMARY.json` / `AUDIT.log` | FAIL, RC=2, ok=false / FAIL, RC=1, `AssertionError: ACCESS` | `637adbe22b2b82817ac74568eadef5ec4071070ef853baf389365a846d95cf50` / `f7115bc4a1ad9d631d17901742f1043ab7eebb598b7158b71b3801c34b791dc3` |
| CI: `results.sha256` / `JUNIT.sha256` | 30 файлов, сверен, RC=0; `JUNIT.sha256` отсутствует | `14060c70de1ab77b06f4a297da81f6ffa80923f441dcff7a079fc502b05950de` / `null` |
| `ci-SHUTDOWN.json` | PASS | `b766c513806e94a79166ff09fd5bb16eddfc043523c8cfabaeea5578ae61b305` |

Сырые журналы, XML, образы VM, сертификаты и ключи в публикацию не включены;
они и контрольные суммы, а также кеш и оба результатных манифеста сохранены
локально для следующего задания. В отчёте намеренно нет локальных путей
хоста, boot-id, адресов клиентов, доменов подписок и ссылок с кодом входа.

## Вывод

**Итог: CI — FAIL, репетиция поставки — PASS при `NATIVE_BUILD=BLOCKED`.**
Кандидат `aac0ed94` не проходит полную регрессию: `ACCESS` 30/31 (первое
отклонение — `test_rustdesk_kernel_offload_keeps_both_transports_in_capture`,
`assert 3 == 2` в цепочке `output`), `NFT` 17/18, полный `UNIT_QT` — 6460
passed / 12 failed из 6571 (11 прежних случаев деградировали в
`singbox_generations`, `xray_restart_sections`, `zapret2_management`, плюс
новый rustdesk-тест); `UNIT_SUMMARY RC=2`, `AUDIT RC=1` (`AssertionError:
ACCESS`), `JUNIT.sha256` не создан. `CORE` — 715/715 (оба прежних
тайм-аута прошли), `POOL` — 53/53, `DNS` — 53/53; `CI_CLEANUP` и
`CI_SHUTDOWN` — PASS.

Репетиционная часть выполнена полностью: `PIN`, `TREE`, `TREE_DELTA`,
`TARGET_HEADS`, `CACHE` — PASS; `NATIVE_BUILD=BLOCKED` (только repack);
`REPACK_CONTROL`, `REPACK_A/B`, `REPRODUCIBLE`, `DELTA_FREEPOOL` (766/24),
`DELTA_V020` (766/33) — PASS; архивный прогон 3 — `PREPARE`, `TARGET` 81/81,
`ARCHIVE_QT` 53/53, `ARCHIVE_DNS` 1/1 с четырьмя маркерами,
`ARCHIVE_RUSTDESK` 2/2, `SYSTEM` 1/1, `ARCHIVE_AUDIT`,
`ARCHIVE_CLEANUP`, `ARCHIVE_SHUTDOWN` — PASS. Первые ошибки архивных
прогонов 1 и 2 сохранены и не связаны с кандидатом. `UI_MANUAL=BLOCKED`
(нет интерактивного графического сеанса); `LIVE_YOUTUBE`, `DAY_SELECTIVE`,
`LIVE_RUSTDESK` — `NOT_RUN`; рабочая установка не затрагивалась.

Рабочий шлюз, RustDesk, его службы, конфигурация, БД, журналы и трафик не
затрагивались; `APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`, `PRIORITY_CHANGE=SKIPPED`,
`HOST_READY=SKIPPED`, `HOST_RELOAD=SKIPPED`; `SYSTEMD_RELOAD_PENDING` остаётся
открытым.
