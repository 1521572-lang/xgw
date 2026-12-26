# ThinkCentre · P1 · Защита DNS в XGW

**Итог — FAIL по DNS; восстановление Qt — FAIL (таймаут 65 мин).** Обязательная
изолированная проверка `XRAY` не прошла: 1 тест из 1 упал на первом же
сравнении ответа CLI. Остальные фазы DNS прошли: `PIN`, `PREPARE`, `OFFLINE`,
`TARGET` (53/53), `FETCH` (316/316), `ROUTING` (498 passed, 3 skipped),
`WEB` (52/52), `NFT` (17/17), `COMPAT` (3/3), `CLEANUP` и `SHUTDOWN`.
`XRAY` — **FAIL** (1/1, 0 passed, 1 failed); поэтому итог по DNS — **FAIL**.
Без прохождения `XRAY` не подтверждены раздельные ответы `/vpn` и `/direct`
по HTTP/2 на одном IP, TCP/UDP, два внешних адреса, `bypass_hosts`,
обычный HTTP через VPN, прямой выход исключения, нулевой счётчик TCP/UDP 53
у имитации провайдера и поведение после отключения DoH, остановки Xray и
`disable`. Просмотром JSON эти проверки не подменялись.

Независимый контрольный прогон Qt (`REFERENCE`) также не завершён:
внешний `timeout -k 20s 65m` вернул `RC=124`; `release_ci_summary` —
`SUMMARY RC=2` (`invalid_or_inconsistent_release_reports`); unit-набор
прерван на ~17–18%. Все шесть Qt-групп успели завершиться без отказов
(220 passed). Совмещённый `junit.xml` и `coverage.xml` не созданы, ожидаемые
5 844 / 5 748 / 96 не подтверждены. Выключение REFERENCE VM прошло штатно:
`QEMU_RC=0`, `Power down`, `qemu-img check` RC=0.

Независимо от DNS подготовлен и запечатан новый кеш Qt; исходные файлы,
суммы и результаты прошлых заданий не заменялись. `HOST_SUDO`,
`PRIORITY_CHANGE`, `HOST_READY`, `HOST_RELOAD`, `APPLY` — `SKIPPED`;
`LIVE_YOUTUBE`, `DAY_SELECTIVE` — `NOT_RUN`; рабочая установка XGW,
systemd, панель, БД, журналы и трафик хоста не затрагивались.

| Поле | Закреплённое / фактическое значение |
| --- | --- |
| ID | `p1-dns-protection-2026-12-26-37e83ae7` |
| SHA ТЗ | `9564eb63070594790046795a7ba333fa4e5a272d` (`task^ = 9adc40bc…`) |
| SHA-256 карточки | `646378f2b48d71e22e421684973ba60d290b5b591c6fea254d533c15ffd0eeb0` |
| Кандидат | `37e83ae728b910a4d164e56678cecd4558127e5e` |
| Родитель | `8510bc167cd52cbfecad5e4c7f388e01c0551397` |
| Цепочка коммитов | `37e83ae7^=8510bc16`; `8510bc16^=f6e5b045`; `f6e5b045^=1d414302`; `1d414302^=9bbed817`. В строке PIN отчёта `9adc40bc` ошибочно указано `parent^=9bbed817`: фактический родитель `f6e5b045` — `1d414302` |
| Предыдущий отчёт | commit `9adc40bc005b8c4b856d2e5c1a018edf3875076e`; Markdown SHA-256 `f60de3c2cbaf49c490ad54dd5664726ac41f815755036cef15cafaa49cf46614`, JSON SHA-256 `0c9459d989580da33f071079729e8f0d718d81aaee9d9186d44fa6e16c123cf9` — сверены |
| Предыдущее ТЗ | `9078664a45009956dfaf59c3cc412e6d5285eed2`; его бандл `1b62032b08a322a8de2d5520e9d7525fff56971f03740acc45c7c0994d4b7e13` — сверен |
| Ветка и SHA-256 бандла | `refs/heads/codex/dns-protection-20261226`; `6b60181ea2173f0e52f839849c0ee08f62d8d921966ac17a04a79dbd744ebbf4`; `bundle verify` OK, `list-heads` = кандидат, `FETCH_HEAD` = кандидат, родитель кандидата = `8510bc16…` |
| Изменённые файлы | 22 файла от родителя, в т.ч. `src/xgw/config.py`, `src/xgw/fetch.py`, `src/xgw/diag.py`, `src/xgw/net/nft.py`, `src/xgw/watch/resolvers.py`, `tests/test_dns_protection.py`, стендовые DNS-тесты; карточка и бандл добавлены коммитом ТЗ |
| SHA-256 candidate.tar | `6ad6a7daec4fa8739838a3f43963632e5e6ef72cb1ac8c9624766eea3322247b` — сверен |
| SHA-256 parent.tar | `8cb0fc9de744022b4fc563eff23222fe122ded75b464cb2aa249f9f304aba597` — сверен |
| SHA-256 reference.tar | `356ea53b1dd0b399a9b1968e59c7d0a0614c180c06fa15f847d68372caf1563f` (база `28b7e78f0f19597d709069451b0e5ec9fd47562b`) — сверен |
| SHA-256 `sources.sha256` | `3e26690a08fcb6c0f1c628e453b1a7aade6a1d2269fbd83cd6521b655bb1ff35`; `candidate.tar`, `reference.tar`, `changed`, `xray`, `geoip.dat`, `geosite.dat` — сверены |
| Входы Xray | `xray` `e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d`; `geoip.dat` `283119b5c7679d3cc9a750e1b6da693ecfd42e5d5036b57f0c2d0505f76e36f4`; `geosite.dat` `daaae9760ab5e687845817967257a6e9883d42ac9c09f4b774a32bd5cb39b4d7`; Xray 26.11.9 — все сверены |
| Принятый qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` — сверен; оверлеи подготовлены от него |
| Версии | хост: Ubuntu 24.04.5 LTS, ядро `7.0.0-56-generic`, x86_64, QEMU 8.2.2; гость: Ubuntu 24.04.5 LTS, ядро `6.8.0-155-generic`, Python 3.12.3, SQLite 3.45.1, pytest 8.4.2, coverage 7.10.7, PyQt 6.6.1, Qt 6.4.2, Node.js 18.19.1; Xray 26.11.9 |
| Окно PREP VM | `2026-12-26T11:37:47Z`–`11:48:04Z` (617 с), `QEMU_RC=0`, выключение `PASS` |
| Окно DNS VM | `2026-12-26T11:54:06Z`–`12:12:55Z` (1129 с), `QEMU_RC=0`, `qemu_exit_at_utc=2026-12-26T12:12:55Z` |
| Окно REFERENCE VM | `2026-12-26T12:16:32Z`–`13:25:36Z` (4144 с), `QEMU_RC=0`; `REFERENCE RC=124` (таймаут 65 мин), выключение `PASS`, `qemu_exit_at_utc=2026-12-26T13:25:36Z` |
| Время отчёта | `started_at_utc=2026-12-26T11:35:12Z`, `finished_at_utc=2026-12-26T13:30:34Z` |

## Результаты по фазам

| Фаза | Итог | Фактические данные |
| --- | --- | --- |
| `PIN` | **PASS** | `task^=9adc40bc`, `9adc40bc^^=9078664a`, `parent=8510bc16`, `8510bc16^=f6e5b045`, `f6e5b045^=1d414302`; карточка и бандл последний раз изменены ТЗ; SHA карточки и бандла, `bundle verify`, `list-heads`, `FETCH_HEAD` = кандидат; `candidate.tar`/`parent.tar`/`reference.tar` и `sources.sha256` сверены; Xray и геоданные сверены; образ `b87f0ac5…` сверен; создан `prepare.qcow2` от принятого образа; `PIN=PASS` |
| `PREPARE` | **PASS** | подготовительная VM с сетью только для пакетов; `apt-get update` RC=0, установка пакетов RC=0, `venv` RC=0, `pip` RC=0, pytest 8.4.2, Node.js 18.19.1; `noble_vm_baseline.sh` → `PACKAGES=PASS`; Qt-пакеты установлены, `noble_qt_environment.sh` RC=0, `QT_PREPARE=PASS`; инвентарь `cac36309…`; `PREP_QEMU_RC=0`, `qemu-img check` RC=0, `PREP_SHUTDOWN.json` = `PASS` (0 ошибок диска, `guest_power_down=true`), окно 617 с |
| `CACHE` | **PASS** | новый кеш запечатан (240 с): `unit-qt-base.qcow2` SHA-256 `56c6af446c9d4079056881706a886ebdc6b0527877d8a6276fd03d30cb94fc0b`; запись `unit-qt-base.json` SHA-256 `db7ddd3ea7621ec81230405f88ba978b2344ae64507b63c5379684fa87e9be8c`; инвентарь `unit-qt-environment.txt` SHA-256 `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89`; профиль `noble-unit-qt`, `schema=1`; `cache.sha256` проверен; старый кеш и его суммы не использовались и не заменялись; сумма нового qcow2 отличается от утраченного старого (`5a11364a…`) |
| `OFFLINE` | **PASS** | в DNS VM сеть отсутствует (`-nic none`, только `lo`); `noble_vm_baseline.sh --prepare-offline-guest` → `OFFLINE_GUEST=PASS`; таймеры apt остановлены и замаскированы в runtime, locks свободны; RC=0, ~32 с |
| `TARGET` | **PASS** | 53 tests, 53 passed, 0 failed, 0 errors, 0 skipped (8.6 с внутри pytest, 13 с фазы). Покрыты: миграция в памяти без записи, ошибочный режим, строгая валидация адресов и bootstrap, политика до перезапуска и ожидание применённого поколения, раздельные маршруты для `off`/`selective`/`standalone`, защита от чужого ID/вопроса/порта, неверный тип/TC/redirect DoH, ошибочный CNAME, отрицательный UDP-ответ при недоступном TLS, согласованное отсутствие и расхождение ответов, отсутствие личных данных в сообщениях/диагностике |
| `FETCH` | **PASS** | 316 tests, 316 passed, 0 failed, 0 errors, 0 skipped (339.5 с внутри pytest, 344 с фазы); существующие проверки `test_fetch`, `test_config`, `test_engine`, `test_tspu`, `test_diag` сохранены |
| `ROUTING` | **PASS** | 501 tests: 498 passed, 0 failed, 0 errors, 3 skipped (262.4 с внутри pytest, 266 с фазы); наборы `test_generator`, `test_diff`, `test_net`, `test_nft`, `test_freepool_traffic`, `test_appapi`, `test_zapret2` (`-k 'not real_nft'`), включая пользовательские серверы, Android/phone-конфиги, VPN, selective, standalone, FreePool и пул/подписку. Пропуски старых тестов: `test_net::test_real_dnsmasq_accepts_config` — `dnsmasq не установлен`; `test_nft::test_quic_rules_pass_nft_check` — `nft -c нужен root и nftables`; `test_appapi::test_phone_config_passes_live_xray_test` — `нет XGW_XRAY_BIN — проверка живым Xray пропущена`. Эти пропуски не относятся к обязательным DNS-сценариям |
| `WEB` | **PASS** | `node --test tests/test_panel_reads_web.cjs`: 52 tests, 52 pass, 0 fail, 0 skipped; предупреждение снято для согласованной пары свежих ответов; 15 с фазы |
| `NFT` | **PASS** | `-k real_nft`: 17 tests, 17 passed, 0 failed, 0 errors, 0 skipped (14.9 с внутри pytest, 23 с фазы); три strict-сценария: `test_real_nft_accepts_rules[DNS strict]`, `test_real_nft_accepts_rules[DNS strict без перехвата]`, `test_real_nft_accepts_blocked_rules_in_one_transaction[blocked: DNS strict]`; также TUN, IPv6, LAN/шлюз и атомарный откат |
| `XRAY` | **FAIL** | 1 test, 0 passed, 1 failed, 0 errors, 0 skipped (42.3 с внутри pytest, 48 с фазы). `tests/stand/test_stand_dns_protection.py::test_strict_lan_dns_uses_doh_and_never_falls_back_to_port_53`: на строке 82 первая проверка `query(...)` вернула ожидаемые `answers` и `from`, но CLI добавил лишнее поле `seconds`, тогда как тест сравнивает словарь строго с двумя полями. Первая причина — несоответствие формата JSON-ответа CLI ожиданию нового теста. Проверка остановилась на первом утверждении; раздельные ответы `/vpn` и `/direct`, HTTP/2, TCP/UDP, адрес шлюза и два внешних адреса, обычное устройство и `bypass_hosts`, HTTP через VPN и прямой выход исключения, нулевой счётчик TCP/UDP 53 у имитации провайдера (включая отключение DoH, остановку Xray и `disable`) не выполнялись и не подтверждены |
| `COMPAT` | **PASS** | 3 tests, 3 passed, 0 failed, 0 errors, 0 skipped (268.1 с внутри pytest, 274 с фазы): две проверки смены WAN (`ipv4-only`, `dual-stack`) и одна проверка TLS-резолвера с холодным и тёплым стартом; после каждого теста стенд и netns убраны |
| `CLEANUP` | **PASS** | `ip netns list` до и после пуст (0/0), diff RC=0; `sources.sha256` в гостевом входе перепроверен; boot-id в пределах VM не изменился; тестовые процессы стенда завершены; на хосте после выхода VM процессов QEMU и pytest не осталось |
| `SHUTDOWN` | **PASS** | DNS VM: `QEMU_RC=0`, `qemu-img check` RC=0, `guest_power_down=true`, `disk_io_errors_before/after=0/0`, `SHUTDOWN.json` = `PASS`; время выхода QEMU `12:12:55Z` |
| `REFERENCE` | **FAIL** | Unit-набор CI прерван внешним `timeout -k 20s 65m` до завершения: `REFERENCE RC=124`, `SUMMARY RC=2` (`summary.json` = `invalid_or_inconsistent_release_reports`). Все 6 Qt-групп завершены: `test_gui_poll` 12, `test_gui_qt` 60, `test_vpn_ui_map_visibility` 1, `test_vpn_ui_sidebar` 44, `test_vpn_ui_window` 9, `test_vpn_ui_dashboard` 94 — 220 passed, 0 failed/errors/skips. Unit-набор остановлен на 17–18% (`test_daemon_main.py`); совмещённый `junit.xml`, `coverage.xml` и coverage не созданы; `junit_sha256=null`, `coverage_sha256=null`, `summary_sha256=c30aa5d2…`; манифест `REFERENCE.sha256` (9 файлов) — `9124152d…`, сверен. Ожидаемые 5 844/5 748/96 не подтверждены; 1 failed/23 errors в прерванном журнале — следствие прерывания и снятия временного состояния, не итог полного прогона. Входы `reference.tar`/`sources.sha256` и `before/after` (`cac36309…`) сверены; артефакты сохранены локально; использован отдельный boot-id; утраченный JUnit `1d7ad319…` не заменялся |
| `REF_SHUTDOWN` | **PASS** | `QEMU_RC=0`; `qemu-img check` RC=0; `guest_power_down=true`; IO ошибок 0/0; `reboot: Power down`. После timeout `systemd-shutdown` около 82 с ждал остаточный python-процесс прерванного unit-прогона, затем завершил выключение; время выхода QEMU `13:25:36Z` |
| `HOST_SUDO` | **SKIPPED** | на хосте `sudo` не выполнялся; все привилегированные команды — только внутри одноразовых VM |
| `PRIORITY_CHANGE` | **SKIPPED** | приоритеты/классы планирования не менялись |
| `HOST_READY` | **SKIPPED** | проверка готовности рабочего шлюза не выполнялась; `SYSTEMD_RELOAD_PENDING` остаётся открытым |
| `HOST_RELOAD` | **SKIPPED** | systemd, конфигурация, панель, БД, журналы и трафик рабочего хоста не затрагивались |
| `APPLY` | **SKIPPED** | установка, перезапуск, слияние, тег и выпуск не выполнялись; успешная проверка не даёт разрешения менять рабочий шлюз |
| `LIVE_YOUTUBE` | **NOT_RUN** | живая проверка YouTube не входила в это ТЗ |
| `DAY_SELECTIVE` | **NOT_RUN** | суточное наблюдение Selective не входило в это ТЗ |

## Восстановление контрольного JUnit Qt (независимо от DNS)

Новый кеш Qt запечатан (см. `CACHE`); от него создан второй чистый оверлей
и запущена отдельная VM без сети. Входы `reference.tar` (база `28b7e78f…`) и
`sources.sha256` сверены; `noble_vm_baseline.sh --prepare-offline-guest` →
`OFFLINE_GUEST=PASS`; инвентарь до и после совпал (`before.txt` = `after.txt` =
`cac36309…`).

Фактический итог `REFERENCE` — **FAIL (таймаут 65 мин)**: `REFERENCE RC=124`,
`SUMMARY RC=2`, `summary.json` = `{"error":"invalid_or_inconsistent_release_reports","ok":false}`.
Внешний `timeout -k 20s 65m` сработал до завершения unit-набора; прогресс
остановился на 17–18% в `test_daemon_main.py`. После снятия временного
состояния прерванного прогона в журнале появились 1 failed и 23 errors — это
артефакт прерывания, а не результат завершённого прогона. Все шесть
Qt-групп завершились успешно: `test_gui_poll` 12, `test_gui_qt` 60,
`test_vpn_ui_map_visibility` 1, `test_vpn_ui_sidebar` 44,
`test_vpn_ui_window` 9, `test_vpn_ui_dashboard` 94 — итого **220 passed**,
0 failed, 0 errors, 0 skipped.

Совмещённый `junit.xml` и `coverage.xml` не созданы; `junit_sha256` и
`coverage_sha256` — `null`, `summary.json` SHA-256 — `c30aa5d2…`, манифест
`REFERENCE.sha256` (9 файлов) SHA-256 — `9124152d…` (сверен). Ожидаемые
5 844 случая / 5 748 успешных / 96 пропусков не подтверждены; утраченный
JUnit `1d7ad319…` не заменялся и не приравнивался. Доступные входы и
артефакты сохранены локально: XML шести Qt-групп, `UNIT_QT.log`, `before.txt`,
`after.txt`, `summary.json`, `REFERENCE.sha256`, `OFFLINE.log`, `boot-id`;
`reference.tar`, `candidate.tar` и `sources.sha256` не изменились. Новый VM
использовал отдельный boot-id (значение в отчёт не выводится).

Выключение REFERENCE VM прошло штатно: `QEMU_RC=0`, `qemu-img check` RC=0,
`guest_power_down=true`, `reboot: Power down`; после timeout `systemd-shutdown`
около 82 с ждал остаточный python-процесс прерванного unit-прогона, затем
завершил выключение.

Старые файлы и суммы не заменялись: утраченный JUnit с SHA-256
`1d7ad3199273b2da684983c10612a99cf3bfb4e588f9bdadee67a85a2792e47b` не
восстанавливался и не приравнивался к новому прогону; исходная приёмка
`8510bc16` остаётся открытой до сравнения по именам. Поставка для нового
кандидата не собиралась; архив `5e1b0a58…` относится к родителю и изменений
DNS не содержит.

## Артефакты и SHA-256

| Артефакт | Результат | SHA-256 |
| --- | --- | --- |
| `pin.log` | PIN=PASS | `c2e009f14808823ff3d4c5238744084ce9eb5d8a067eb741b9d88c3b00d64589` |
| `card.sha256` / `sources.sha256` | сверено | `646378f2…` / `3e26690a…` |
| `changed` | 22 файла | `c67ab9b8138243fcb0b124d4eb776ec04f2846678e711f98f7e5d244b107bef3` |
| `environment.txt` / `PREP-BASELINE.log` | PASS | `cac36309…` / `602def92f7e38c1e1962d0b285e7fbe4d9f269a3467f84ba84b4949175d6ed55` |
| новый кеш: qcow2 / JSON / инвентарь | PASS | `56c6af44…` / `db7ddd3e…` / `cac36309…` |
| `TARGET.xml` | 53/53 | `fa0f5c881fc4331d6d4ab8bda309f86fc3a0f1c9d7b2f0856fdf23e54d13506b` |
| `FETCH.xml` | 316/316 | `760fd73f15d0a8f7eada316235e7df67023eb859509decf7444bc7a123cf15da` |
| `ROUTING.xml` | 498 passed, 3 skipped | `fc4bb8aa622ee644340b9f29d2781c4003c777626c2183e7923d070bf98a949d` |
| `WEB.log` | 52/52 | `b48400be22a230f6453cb048b27aea60fba170c88a297072250b746d217e6050` |
| `NFT.xml` | 17/17 | `4172be24cc5791ef9c93faf4eaa75449b9991723ec98a121c6944254622e711b` |
| `XRAY.xml` | 0/1, 1 failed | `55ffc07aac893c362fdb54976f1101c1b48d7637409be887648f4ee495ebf024` |
| `COMPAT.xml` | 3/3 | `59422fb74079a0f0aacb86383c81a5550c22c37976d3bb560ba7ccf967023a3e` |
| `DNS.sha256` / `rc.log` | подписи DNS-артефактов | `dd0088ce43dceb88c6e290a67e80a714c9e960174182ee333412c93c5971a40c` / `f241b086f29a8f1989c708a3a9e21b45141ccc1b7b3658d940732ac4b699db77` |
| `dns-SHUTDOWN.json` | PASS | `b766c513806e94a79166ff09fd5bb16eddfc043523c8cfabaeea5578ae61b305` |
| | `REFERENCE.sha256` | манифест (9 файлов), сверен | `9124152daa4daa8682e3b38d4a15e6cf45afa6b0839d17c8aa09855a3bda7d52` |
| `junit-test_gui_poll.xml` | 12/12 | `056a3a3e2b0964dbaa53b36f7cbbcbc4180d6e1c52c9545469c49feec67e91cb` |
| `junit-test_gui_qt.xml` | 60/60 | `75079aafc8faa13c7e1c1efff5070ed16551ff717369660efb7611f597dab417` |
| `junit-test_vpn_ui_dashboard.xml` | 94/94 | `dc41fd315fbfc3ec28b3eccc5b3114fad00834f016d47e2bc79156c186cbb669` |
| `junit-test_vpn_ui_map_visibility.xml` | 1/1 | `ab778f119ba95dd862bafad655bea510337a0cc5145040802019d4ec92ae5966` |
| `junit-test_vpn_ui_sidebar.xml` | 44/44 | `ca92a25b5c417c87d1ac9ba82929ab4118e80b9d8007d53773e6d186826c5f57` |
| `junit-test_vpn_ui_window.xml` | 9/9 | `50613d12795b18e4b349493777c63818f88ae18306452268432434f914fd7ae0` |
| `junit.xml` / `coverage.xml` | не созданы (timeout) | `null` / `null` |
| `summary.json` | ошибка неполного прогона | `c30aa5d23e4972faf759d886383603299c54e94e707cbc4b723ef762b1d092e2` |
| `UNIT_QT.log` | прервано на 17–18% | `04aba74390698eb2ffcac465c2b2f8884a206e4591c4e0d88e01abcc96e107d7` |
| `before.txt` / `after.txt` | инвентарь совпал | `cac36309941694c3c293429999a83aeaa4a5e26ca75b58f66db7d065295ccd89` (оба) |
| `ref-SHUTDOWN.json` | PASS | `b766c513806e94a79166ff09fd5bb16eddfc043523c8cfabaeea5578ae61b305` | | | |

Сырые журналы, XML, архивы VM, сертификаты и ключи в публикацию не включены;
они и контрольные суммы сохранены локально вместе с этим отчётом. В отчёте
намеренно нет локальных путей хоста, адресов клиентов, доменов подписок и
значений boot-id.

## Вывод

**DNS — FAIL.** `TARGET`, `FETCH`, `ROUTING`, `WEB`, `NFT`, `COMPAT`,
`CLEANUP` и `SHUTDOWN` прошли; обязательный `XRAY` упал 1/1 из-за лишнего
поля `seconds` в JSON-ответе CLI, которое новый тест не допускает. До
исправления формата ответа или ожидания теста остальные требования `XRAY`
(раздельные DoH-маршруты, TCP/UDP, `bypass_hosts`, HTTP через VPN, нулевой
счётчик TCP/UDP 53 и деградация при отключении DoH/Xray/`disable`) остаются
неподтверждёнными. **Восстановление Qt — FAIL (таймаут 65 мин)**:
все шесть Qt-групп прошли (220/220), но unit-набор прерван на ~17–18%, совмещённый JUnit/coverage и ожидаемые 5 844 / 5 748 / 96 не получены; старый утраченный JUnit не подменялся.

Рабочий шлюз, его службы, конфигурация, БД, журналы и трафик не
затрагивались; `APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`, `PRIORITY_CHANGE=SKIPPED`,
`HOST_READY=SKIPPED`, `HOST_RELOAD=SKIPPED`; `SYSTEMD_RELOAD_PENDING` остаётся
открытым.
