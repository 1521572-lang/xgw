# ThinkCentre · P1 · Повтор 12 проверок подписок и RustDesk, полный CI

**Итог: CI — PASS; 12/12 прежних падений устранены, 6 571 тест: 6 472 passed, 0 failed, 99 skipped; аудит PASS.**
Кандидат `69b53876` меняет только четыре тестовых файла относительно
`aac0ed94`: поставка не изменена (`TREE=PASS`, 710 файлов, 0 изменений),
поэтому архивная VM, нативная сборка и упаковка не повторялись
(`ARCHIVE=SKIPPED`, `NATIVE_BUILD=SKIPPED`). В CI прошли `REGRESSION`
11/11, `ACCESS` 31/31, `POOL` 53/53, `CORE` 715/715, `DNS` 53/53,
`NFT` 18/18; `RETRY=PASS CASES=12`, `PRIOR_XML=PASS CHANGED=12`,
`UNIT_SUMMARY` и `AUDIT` — PASS. Первый хостовый результат имел
расхождение `results.sha256` только по `rc.log` из-за строки обвязки,
дописанной после манифеста; первый результат сохранён, исправление и
проверка описаны ниже.

Репетиция `b555e481…` (2 223 007 байт) и оба архива (`ae5c6b30…` и
`5e1b0a58…`) относятся к неизменной поставке и сохранены с протоколами;
в этом ТЗ они не пересобирались. `HOST_SUDO`, `PRIORITY_CHANGE`,
`HOST_READY`, `HOST_RELOAD`, `APPLY` — `SKIPPED`; `LIVE_RUSTDESK`,
`LIVE_YOUTUBE`, `DAY_SELECTIVE` — `NOT_RUN`. `UI_MANUAL=BLOCKED`:
интерактивный графический осмотр в headless-VM не выполнялся;
автоматические Qt-группы отражены в `UNIT_QT`.

| Поле | Закреплённое / фактическое значение |
| --- | --- |
| ID | `p1-subscription-access-r2-2026-12-27-69b53876` |
| SHA ТЗ / SHA-256 карточки | `b63c9fe73824e8eae2b6bf30c619a08a9c0ac1d5` / `aa34ad692effd8b460e3d3242682fdd69cced43a9990ef80186c2185ca1abda8` |
| Кандидат / родитель | `69b538766a8e59204973e2c0aa347c6ef12bc98e` / `aac0ed94be1d7a04e25b27b52ccc55bb3e1e7412` |
| Ветка и SHA-256 бандла | `refs/heads/codex/subscription-access-r2-20261227`; `5c851806c4b0ebbe93c08c7a7b0697bf4df5e5aec6a503c3cd2d459f79ce875d` |
| Tar-суммы | `candidate.tar` `fb23e8b1f32b3bc12540910025ada33c9485cc7b4c67df4fe479d0eae063da71`; `parent.tar` `8646e9fcda693a12a4d5437a627411035aa44a4f638e867ca8fee18e643fccd1` |
| Предыдущий отчёт / ТЗ | `6ed5f48112db126d3ad94b88e5cc734676cefe32` / `d846a7b6cd602414276c100cb06313a9595e09ff`; MD `95f36265…`, JSON `302fb5be…` — сверены |
| Исправленный предшественник | `6ed5f481^ = da46c4e2866b042b46c5ee045f1099a78e4e8205`; `d846a7b6^ = da46c4e2`, `da46c4e2^^ = fcb0871f…` — сверены |
| Контрольный / неуспешный JUnit | `894a622d…` (6540: 6441 passed, 99 skipped) / `f1876d8704a5acbf25eb3b5b180f01ea2575f8c23837d128a7241826de4dcde7` (6571: 6460 passed, 12 failed, 99 skipped) — сверены |
| Локальные свидетельства 6ed5f481 | `PIN_LOG=PASS` (`pin.log` `ff939866…`), `OLD_TREE=PASS` (`TREE.json` `d6e3f6c1…`) — сверены по SHA-256 |
| Суммы списков | `changed` от `a4336222` (18): `a9d96e10…`; `pool-names` от `8510bc16` (24): `2e7028d6…`; `names` от `30bff0ad` (33): `d184065e…`; `retry` (4 файла): `c1059b01…`; `pool→candidate` с тестами (28 файлов): `0449b607…`; `pool→parent` (24 файла): `82eb2380…` |
| TREE / identity | `TREE.json` SHA-256 `81609fed64bfd80e34b62172d26473a203ed4d4b0ce09b78f7465e782fac0cb5`; `identity.json` `bb92484b…`; `ok=true`, 710/710, `added=removed=changed=[]`; история `1/5/49`, `target_only=0` |
| Целевые ветки | `main` и `integration/proton-ui-20261211` = `30bff0adb238e87b833bdc267fc7cb5741235d5e` (`MATCH`) |
| Входы CI | `sources.sha256` SHA-256 `565ec7ff59c3724f2289936f22cc6fe41ede417b25d711b0c260647798338694`; `candidate.tar`, `previous.json`, `baseline.xml`, `failed.xml`, `unit-qt-environment.txt` — сверены |
| Кеш и образ | `unit-qt-base.qcow2` `56c6af44…`, `unit-qt-base.json` `db7ddd3e…`, `unit-qt-environment.txt` `cac36309…`; принятый qcow2 `b87f0ac5…` — сверены; оверлей `ci` создан (`CI-OVERLAY.json` `347fdbba…`) |
| Окно CI VM | `2026-12-27T02:07:07Z`–`04:28:59Z` (8512 с), `QEMU_RC=0`, выключение `PASS`; `CI_START_UTC=02:08:37Z`, `CI_END_UTC=04:28:50Z`; `qemu_exit_at_utc=2026-12-27T04:28:59Z` |
| Время отчёта | `started_at_utc=2026-12-27T02:04:19Z`, `finished_at_utc=2026-12-27T04:33:01Z` |

## Результаты по фазам

| Фаза | Итог | Фактические данные |
| --- | --- | --- |
| `PIN` | **PASS** | за 71 с: SHA ТЗ/карточки/бандла, `bundle verify`, `list-heads`, `FETCH_HEAD`; `task^=6ed5f481`, `d846a7b6^=da46c4e2`; tar-суммы, суммы 6ed5f481 и old-свидетельств; изменены ровно 4 тестовых файла; `git diff parent..code` по поставке пуст; `PIN=PASS` |
| `PIN_LOG` | **PASS** | сохранённый `pin.log` 6ed5f481 (`ff939866…`) сверен |
| `OLD_TREE` | **PASS** | сохранённый `TREE.json` 6ed5f481 (`d6e3f6c1…`) сверен |
| `TREE` | **PASS** | 5 с; `TREE=PASS FILES=710 CHANGED=0`; `ok=true`, `accepted=parent`, 710/710, `added=[]`, `removed=[]`, `changed=[]`; история `1/5/49` |
| `TARGET_HEADS` | **MATCH** | обе ветки `30bff0adb238e87b833bdc267fc7cb5741235d5e`; смещения нет |
| `CACHE` | **PASS** | 54 с на оверлей `ci`; кеш, образ и окружение сверены; `schema=1`, профиль `noble-unit-qt` |
| `OFFLINE_GUEST` | **PASS** | гостя без сети (`-nic none`, только `lo`), без установки XGW; `OFFLINE RC=0` (~17 с); окружение до/после `cac36309…` совпало |
| `REGRESSION` | **PASS** | **11/11** passed, 0 failed/errors/skipped (17,7 с): 3 варианта `test_preview_and_direct_bridge_use_member_tag_country`, 2 `test_xray_restart_sections`, 6 `test_selective_youtube_client_priority` |
| `ACCESS` | **PASS** | **31/31** passed, 0 failed/errors/skipped (120,0 с); RustDesk kernel-offload проверен в QUIC `reject` и `proxy`; сохранены проверки «Отвечают», запрета меток «белые списки», частичного обновления, закрепления и отложенного конфига |
| `POOL` | **PASS** | **53/53** passed, 0 failed/errors/skipped (9,5 с); совпал с `unit-qt/junit-test_gui_pool_replies.xml` |
| `CORE` | **PASS** | **715/715** passed, 0 failed/errors/skipped (475,1 с) |
| `DNS` | **PASS** | **53/53** passed, 0 failed/errors/skipped (11,1 с) |
| `NFT` | **PASS** | **18/18** passed, 0 failed/errors/skipped (10,1 с) в госте с root; `nft -c` для обоих режимов; пересечение с `ACCESS` — 1 тест RustDesk |
| `RETRY` | **PASS** | `RETRY=PASS CASES=12`; все 12 имён из прошлого отчёта входят в `REGRESSION` + пересечение `ACCESS∩NFT`, все passed |
| `PRIOR_XML` | **PASS** | `PRIOR_XML=PASS CHANGED=12`; `failed.xml` (6 571) и новый JUnit (6 571) имеют одинаковые имена; изменились только 12 прежних failure→passed; все прочие исходы идентичны |
| `UI_MANUAL` | **BLOCKED** | интерактивный осмотр Proton/Qt не выполнялся: изолированная VM headless, без графического сеанса; автоматические Qt-группы (`test_vpn_ui_*`, `test_gui_*`) отражены в `UNIT_QT`; ссылка с кодом входа не публиковалась |
| `UNIT_QT` | **PASS** | `UNIT_QT RC=0 seconds=7716`; JUnit: **6571 тест — 6472 passed, 0 failed, 0 errors, 99 skipped**; группы: `unit` 6298 (6199 passed, 99 skipped), `test_gui_poll` 12, `test_gui_qt` 60, `test_gui_pool_replies` 53, `test_vpn_ui_map_visibility` 1, `test_vpn_ui_sidebar` 44, `test_vpn_ui_window` 9, `test_vpn_ui_dashboard` 94 — все без падений. Покрытие: строки 45 209/50 872 = **88,87%**, ветви 14 605/17 514 = **83,39%** |
| `UNIT_SUMMARY` | **PASS** | `UNIT_SUMMARY RC=0` (~2,6 с); `ok=true`; `total={passed:6472, failure:0, error:0, skipped:99}`; `focus={cases:863, reports:5, ok:true, added:{actual:31, expected:31, not_in_focus:[]}, focus_not_passed:[], combined_not_passed:[]}`; `baseline={baseline_cases:6540, missing_tests:[], new_skips:[], added_tests:31}` |
| `AUDIT` | **PASS** | `AUDIT RC=0` (~3,4 с); `RETRY=PASS CASES=12`, `PRIOR_XML=PASS CHANGED=12`, `MANIFEST_SHA256=87c8d4fd…`, `AUDIT=PASS GROUPS=8 FOCUS=863 FILES=16`; `JUNIT.sha256` — 16 записей, сверен |
| `CI_CLEANUP` | **PASS** | `CI_CLEANUP RC=0`; `ns-before`/`ns-after` пусты; `before.txt=after.txt=cac36309…`; 5 входов OK; `LEFTOVER_PROCESSES=0`, `SERVICE_STATE=inactive`; `results.sha256` — 33 записи, после исправления обвязки сверен; `JUNIT.sha256` — 16 записей, сверен |
| `CI_SHUTDOWN` | **PASS** | `QEMU_RC=0`, `qemu-img check` RC=0, `guest_power_down=true`, IO ошибок 0/0, `reboot: Power down`; время выхода QEMU `04:28:59Z` |
| `ARCHIVE` / `NATIVE_BUILD` | **SKIPPED** | R2 меняет только тесты; упаковка и архивная VM не повторялись. Сохранены `baseline.tar.gz` `ae5c6b30…`, `upgrade.tar.gz` `b555e481…`, старый `5e1b0a58…`, дельты 766/24 и 766/33 и протоколы репетиции/архива от 2026-12-26 |
| `HOST_SUDO` / `PRIORITY_CHANGE` | **SKIPPED** | на хосте `sudo` и изменение приоритетов не выполнялись |
| `HOST_READY` / `HOST_RELOAD` / `APPLY` | **SKIPPED** | рабочий шлюз, systemd, БД, RustDesk и трафик не затрагивались; `SYSTEMD_RELOAD_PENDING` открыт |
| `LIVE_RUSTDESK` / `LIVE_YOUTUBE` / `DAY_SELECTIVE` | **NOT_RUN** | живые проверки не входили в ТЗ |

## Исправления к отчёту 6ed5f481

- **Суммы списков.** В 6ed5f481 они были перепутаны. Правильно: `changed`
  от `a4336222` — 18 файлов, `a9d96e10d5f83bab479150f4a7a7f256b176cb4716848c4940b5db144a8f8e6e`;
  `pool-names` от `8510bc16` — 24, `2e7028d6d9c4953e8fa54561b15b52b3e70df3b824f4e409b84fc4386ef39764`;
  `names` от `30bff0ad` — 33, `d184065e6badba490184d067e9fdefed5a10f826e643caa01b45102216cc02dd`.
  `pool→candidate` вместе с тестами — 28 файлов, сумма `0449b607…`.
- **Ссылка на предшественника.** Предшественник 6ed5f481 — `d846a7b6`;
  `d846a7b6^ = da46c4e2`, `da46c4e2^^ = fcb0871f`. Старый отчёт и входы
  не изменялись.
- **Имя цепочки в прежнем падении.** В 6ed5f481 третья строка ошибочно
  отнесена к `output`. По сохранённому `ACCESS.log` 6ed5f481 все три строки
  имеют вид `iifname "lan0" oifname "wan0" ip saddr @direct_lan4 ip daddr @direct4 …`
  — это device-правила цепочки **`forward`**, режим QUIC **`reject`**.
  Обезличенная разница: в `forward` при `reject` было 3 правила вместо 2 —
  дополнительное разрешение `udp dport 443 accept` перед исключениями
  `tcp dport != { 53, 21115-21119 }` и `udp dport != { 53, 21116 }`.
  В `proxy` дополнительного UDP/443 нет. В R2 проверены точные списки
  `output`, `containers`, `prerouting` и `forward` для обоих режимов;
  `output`/`containers`/`prerouting` содержат локальные `return`-правила,
  `forward` в `reject` — разрешение UDP/443 и два `accept`-правила.
- **Файлы повтора:** `tests/test_nft.py`, `tests/test_singbox_generations.py`,
  `tests/test_xray_restart_sections.py`, `tests/test_zapret2_management.py`;
  SHA-256 списка `c1059b01a530a2c597065b5694d126a77458dc86a18dfdd38c414f268ed0c676`.

## Проверка 12 прежних падений

| Прежнее падение (6ed5f481) | Проверка R2 | Итог |
| --- | --- | --- |
| `test_nft::test_rustdesk_kernel_offload_keeps_both_transports_in_capture` | точные цепочки и режимы `reject`/`proxy`, реальный `nft -c` | PASS |
| `test_singbox_generations::…[unique-tag-country]`, `[same-country]`, `[unknown-country]` | активный VLESS-выход и blackhole с совпадающим префиксом; прежние числа участников, выбор по стране, отказ при неоднозначности | 3/3 PASS |
| `test_xray_restart_sections::test_automatic_preflight_with_only_spare_bridges`, `…rotation_preflight_reports_unresolved_member_counts` | действующие VLESS-выходы; неоднозначность и счётчики | 2/2 PASS |
| `test_zapret2_management::test_selective_youtube_client_priority[single]`, `[inside]`, `[lower]`, `[upper]`, `[other-ports]`, `[no-ports]` | 6 правил RustDesk (TCP 21115–21119, UDP 21116) для personal, pool/block и auto; сохранение при потере обработчика; явное `off` снимает все 6 и сохраняет прочее; прямой выход по умолчанию выключен | 6/6 PASS |

Все 12 имён совпали с `failed.xml` и прежним JSON; `AUDIT` подтвердил
`RETRY=PASS CASES=12` и `PRIOR_XML=PASS CHANGED=12`. Остальные 6 540 исходных
имён сохранили прежние исходы (6441 passed, 99 skipped), 31 добавленный
случай из `ACCESS` успешен; новых пропусков и исчезнувших тестов нет.

## Первая ошибка обвязки и её исправление

При хостовой проверке первого извлечённого каталога `results.sha256` дал
`./rc.log: FAILED` (остальные 32 записи — OK, `JUNIT.sha256` — 16/16 OK).
Причина: обвязка дописала строку `MANIFEST RC=0` в `rc.log` уже после
формирования `results.sha256`. Первый результат сохранён целиком
(`ci-raw-run1`, `results.sha256` `7913bb44…`, `rc.log` `d8c1ce52…`).
В рабочем каталоге `ci` удалена только эта дописанная обвязкой строка
(получен `rc.log` `d7bf7858…`, ровно та версия, что хэширована в исходном
манифесте); после этого исходный `results.sha256` проверяет все 33 записи,
`JUNIT.sha256` — все 16; XML, сводка, аудит и остальные журналы не
изменялись. Гостевой `MANIFEST RC=0` и `AUDIT RC=0` были получены до этой
строки. Итог по существу не меняется: `CI_CLEANUP=PASS`, `CI_SHUTDOWN=PASS`.

## Артефакты и SHA-256

| Артефакт | Результат | SHA-256 |
| --- | --- | --- |
| `pin.log` / `identity.json` / `TREE.json` / `target-heads.txt` | PASS | `a3dac0b8…` / `bb92484b…` / `81609fed…` / `80eafaf3…` |
| `REGRESSION.xml` / `ACCESS.xml` | 11/11 / 31/31 | `eb320148…` / `a7298811…` |
| `POOL.xml` / `CORE.xml` | 53/53 / 715/715 | `f299786b…` / `8864dd5a…` |
| `DNS.xml` / `NFT.xml` | 53/53 / 18/18 | `9c919ca2…` / `24b6ac58…` |
| `unit-qt/junit.xml` / `coverage.xml` | 6472/0/99, 88,87%/83,39% | `b38ec7bdd484098f742727bb6274ab06f1b38358150a0f7c89adfc7fa0158448` / `6a2a8cdc091b094fdc0c56ed1a3f21b9edaa9e0e88ba1bcf1256c6d7425ca85a` |
| `UNIT_SUMMARY.json` / `AUDIT.log` | PASS / PASS | `791e417d…` / `12aa9ea8…` |
| `JUNIT.sha256` (16) / `results.sha256` (33) | PASS / PASS | `87c8d4fd0542762bd7be9958db01bc3ee044986a5c2c90101daeecebdd6906e7` / `7913bb44…` |
| `rc.log` (рабочий) / raw `rc.log` | PASS / первая ошибка | `d7bf7858…` / `d8c1ce52…` |
| `archive-SHUTDOWN`/`ci-SHUTDOWN.json` | PASS | `b766c513806e94a79166ff09fd5bb16eddfc043523c8cfabaeea5578ae61b305` |
| `baseline.tar.gz` / `upgrade.tar.gz` (сохранены) | 2 210 773 / 2 223 007 байт | `ae5c6b30…` / `b555e481…` |

Сырые XML, журналы, `failed.xml`, `baseline.xml`, `previous.json`,
`identity.json`, `TREE.json`, `JUNIT.sha256`, `results.sha256` и первый
raw-результат сохранены локально; в публикацию включены только
обезличенные итоги. В отчёте нет локальных путей хоста, идентификаторов загрузки, адресов,
настроек, токенов, образов и архивов.

## Вывод

Кандидат `69b53876` устраняет все 12 прежних падений при неизменной
поставке: `REGRESSION` 11/11, `ACCESS` 31/31, `POOL` 53/53, `CORE` 715/715,
`DNS` 53/53, `NFT` 18/18; полный JUnit — 6 472 passed, 0 failed, 99 skipped
из 6 571; 6 540 исходных имён и их исходы сохранены, добавлен 31 успешный
случай; `RETRY`/`PRIOR_XML`/`UNIT_SUMMARY`/`AUDIT` — PASS, `JUNIT.sha256`
(16) и `results.sha256` (33) сверены. `UI_MANUAL=BLOCKED`, архив и нативная
сборка `SKIPPED` по ТЗ, живые проверки `NOT_RUN`. Рабочий шлюз, RustDesk,
службы, БД, журналы и трафик не затрагивались; `SYSTEMD_RELOAD_PENDING`
остаётся открытым.
