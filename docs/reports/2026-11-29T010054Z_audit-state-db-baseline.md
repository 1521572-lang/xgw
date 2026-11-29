# ThinkCentre · приёмка миграции state.db и базовый прогон после аудита

Проверка исправления `2f60dcd` на согласованной копии рабочего журнала и измерение фактического состояния тестов рабочей ветки. Штатная база читалась только через SQLite backup во временную копию; настройки и службы шлюза остались под управлением работающей версии. Код по найденным ошибкам не менялся.

| Поле | Значение |
| --- | --- |
| Задание | `AUDIT-STATE-DB-BASELINE-2026-11-29` |
| Карточка | `7cfb112664c8f144217b6e735d2860e692eb2037`, sha256 бандла `feb7bef18e30dd6be9c694c397a4f6b46030f9d3fab1056df83527b2a4d6beb9` |
| Кандидат | `5174394c0a994c624f47fd9f94bca5c020d3de86` |
| Базовый коммит | `9e4c025efb5404086ae601f3dc535a9e881521dd` |
| ОС | Ubuntu 24.04.5 LTS, amd64 |
| Python / SQLite | 3.12.3 / 3.45.1 |
| pytest / PyQt6 / Qt | 8.4.2 / 6.6.1 / 6.4.2 |
| Окно UTC | 2026-11-29T00:31Z — 01:00Z |

## Фазы

| Фаза | Исход | Агрегаты |
| --- | --- | --- |
| A · копия SQLite | `DB_RC=0` | `quick_check` ok; версия схемы 0 → 1; 6 таблиц, 31 128 строк сохранены; три повторных открытия (два на запись, одно только для чтения) с ожидаемой версией; интерфейс журнала отдаёт сводку `by_purpose` |
| B1 · контракты | `PASS` | 39 tests passed за 30,1 с |
| B2 · полный прогон | `B2_RC=1` | 3403 passed, 24 failed, 42 skipped, 0 error, 1369,9 с |
| Временный юнит | завершён | `UNIT_INACTIVE` после прогона, лимит 45 минут не исчерпан |
| `HOST_FIELDS` | `MATCH` | состояния `xgw`, `xgw-xray`, `xgw-singbox` до и после совпали |

Объём копии (около 5,4 МиБ) уложился в предел 128 МиБ, чтение — в предел 40 с: A прошла без ограничений по размеру. Ранее неизвестной версии схемы не встретилось: рабочая база на версии 0, после открытия штатным `Store` — версия 1, содержимое исходных колонок не изменилось ни на одном из трёх открытий, включая открытие только для чтения.

B1 выполнил весь заданный набор и подтвердил три отдельных требования к миграции: четыре одновременных писателя сериализуются и сохраняют прежние данные, неудачный `ALTER` откатывается и повторяется, база с версией схемы из будущего отвергается до любой записи (в обоих режимах открытия, файл остаётся побайтно прежним).

## B2 · состав прогона

Прогон шёл в отдельном временном юните с собственной сетью, каталогом пользователя и без привилегий; файлы `xgw` были недоступны, каталог прогона — единственный доступный на запись. Pytest стартовал и выполнил весь набор (`--ignore=tests/stand`), поэтому `B2_RC=1` — это падения тестов, а не сбой окружения.

Тесты GUI действительно исполнялись, а не пропускались: `test_gui_qt` 21, `test_vpn_ui_sidebar` 12, `test_vpn_ui_window` 2, `test_vpn_ui_map_visibility` 1. Пропуск GUI, который сделал бы приёмку неполной, не возник.

| Пропуски (42) | Причина |
| --- | --- |
| 23 | нет `XGW_XRAY_BIN` / `XGW_SINGBOX_BIN` и root для живых ядер |
| 15 | нужны nft и root; часть — `nft -c` |
| 2 | нужен root |
| 1 | нет dnsmasq |
| 1 | нет `XGW_TEST_FREEPOOL_XRAY` |

Длительные группы: `test_tspu` 31,7 и 19,1 с, `test_fragment` 12,2 и 10,7 с, `test_daemon_main` 11,9 с, `test_install` 10,9 с, `test_guard` 8,2 / 7,8 / 7,8 с, `test_desync_jobs` 8,0 с. Аварии коллекции, отсутствия XML и остановки по времени не было — прогон полный.

## B2 · падения

Первый различающийся шаг для каждого падения и его класс. Столбец «в базе» — тот же тест, прогнанный тем же окружением на базовом коммите.

| Тест | Первое расхождение | Класс | В базе |
| --- | --- | --- | --- |
| `background_build_helper::test_partial_copy_restores_both_files` | `FileExistsError` на временном файле записи: от прошлой неудачной записи остался файл, повтор идёт с `O_EXCL` | CODE | падает |
| `background_build_helper::test_failed_baseline_leaves_no_directory_then_degraded_prepares` | `ValueError` проверки: установленный файл должен принадлежать root | ENV | падает |
| `background_build_helper::test_failed_prepare_copy_cleans_only_its_temporary_directory` | то же | ENV | падает |
| `background_build_helper::test_restore_keeps_working_network_without_code_proof[True]` | то же | ENV | падает |
| `background_build_helper::test_restore_keeps_working_network_without_code_proof[False]` | то же | ENV | падает |
| `background_build_helper::test_terminal_refresh_claim_prevents_second_request` | `PermissionError` на смене владельца файла | ENV | падает |
| `cli::test_broken_subscription_falls_back_to_cache` | в перехвате лога пусто, хотя сообщение о кэше писалось; сам обработчик при этом ругается на закрытый поток | CODE | падает (и в одиночном прогоне) |
| `cli::test_server_rejected_by_xray_is_dropped` | в перехвате лога пусто | CODE | падает |
| `cli_commands::test_failed_reload_closes_preserved_nfqws2` | `AttributeError`: у двойника демона нет `close_desync` | EXPECTATION | падает |
| `diag::test_time_sleep_and_ipv6` | совет проверки IPv6 — «поднять сеть», тест ждёт «установку» | EXPECTATION | падает |
| `events::test_missing_program_is_skipped_with_a_warning` | в перехвате лога пусто | CODE | падает в наборе, отдельно проходит |
| `exit_node::test_tailnet_internet_goes_through_xray_and_direct_devices_around_it` | правило tailnet содержит установку метки соединения, тест ждёт правило без неё | EXPECTATION | падает |
| `exit_node::test_exit_node_without_capture[blocked]` | там же: метка соединения в правиле | EXPECTATION | падает |
| `nfq_lab::test_runtime_preflight_remains_non_intercepting_and_tls_only` | `runtime_option`: у профилей `fake-static-md5` и `fake-clone-md5` третий `--lua-init=` не проходит список допустимых | CODE | падает |
| `notify_page::test_desktop_sink_runs_notify_send_as_the_session_user` | текст уведомления «выход в домашнюю страну» вместо ожидаемого «трафик идёт мимо VPN» | EXPECTATION | падает |
| `paths::test_no_system_resolver_calls_in_xgw` | системный `getaddrinfo` в `fetch.py:502`; та же строка есть и в базовом коммите | CODE | падает |
| `singbox_generation_stream::test_existing_alternative_and_no_retry_after_summary` | `ValueError` «private output directory»: каталог вывода `/run/xgw-g1-fix2` не принадлежит root | ENV | падает |
| `singbox_generations::test_standalone_return_keeps_legacy_until_managed_bridge_is_verified` | сообщение о возврате слота не перехвачено | CODE | падает |
| `standalone_topology::test_stable_takes_final_sample_at_the_deadline[True]` | срезы `[0, 2, 4, 7]` вместо `[0, 2, 4, 5]` | UNKNOWN | теста нет в базе |
| `states::test_leak_detected` | в тексте действия нет «nftables» | EXPECTATION | падает |
| `tspu::test_a_lone_frozen_member_is_replaced_at_once_and_tried_with_fragmenting_as_a_spare` | в перехвате лога пусто | CODE | падает в наборе, отдельно проходит |
| `wave3_recovery::test_install_stops_controller_before_code_and_starts_without_second_sigterm` | `TypeError`: двойник `_code` не принимает новый аргумент `before_switch` | EXPECTATION | проходит |
| `wave3_recovery::test_fixed_window_cannot_be_cancelled_or_extended_by_operator_files[True]` | часы окна 28,0 вместо 25,0 | UNKNOWN | проходит |
| `wave3_recovery::test_fixed_window_cannot_be_cancelled_or_extended_by_operator_files[False]` | часы окна 29,5 вместо 25,0 | UNKNOWN | проходит |

**Классы:** CODE 8, EXPECTATION 7, ENV 6, UNKNOWN 3.

**Что это значит.** 22 из 24 падений воспроизводятся на базовом коммите тем же окружением: рабочая ветка была красной до кандидата, и кандидат эти расхождения не вносил. Только кандидат добавляет одно падение — устаревшую подпись двойника в `wave3` (тест ждёт `_code()` без аргумента, код зовёт с `before_switch`), — и один новый тест `standalone_topology`, которого в базе нет; в одиночном прогоне он проходит, а в полном наборе последний срез берётся позже срока.

ENV-падения объединяет одно: им нужны root и root-owned каталоги (`/run/xgw-g1-fix2`, установленные файлы), а прогон по условиям задания идёт без привилегий; это не дефект кода, а недоступная привилегия.

CODE-падения делятся на две группы. Первая — перехват журнала: часть проверок ждёт записи в перехваченный лог, но модуль `xgw` закрепляет собственный обработчик на потоке, который к моменту следующей проверки уже закрыт, и отключает передачу записей корневому логгеру; поэтому в наборе лог пуст, а отдельно те же тесты проходят. Одно из них (`cli::test_broken_subscription...`) падает и в одиночном прогоне. Вторая группа — правила и помощники: остаток временного файла при неудачной записи, несовместимость нового профиля с предполётным списком `nfq_lab`, системный резолвер в `fetch.py` (строка унаследована от базового коммита).

EXPECTATION-падения — это устаревшие ожидания в тестах: текст действия/совета/уведомления, правило с меткой соединения, двойник демона без нового метода. Код поменялся раньше тестов.

## Остаток

- Базовый набор красный и в базе, и в кандидате: 22 общих падения требуют решения разработчика, отдельного от этой приёмки.
- Кандидат вносит одно новое падение (подпись `_code`) и один порядково-зависимый тест (`standalone_topology`).
- Миграция `state.db` подтверждена только результатом A/B1; B2 к эффекту миграции не относится.
- Живые ядра, nftables и GUI-стенды с настоящими Xray/sing-box в набор не входили и не проверялись.

## Итог

A — пройдена: копия создаётся согласованно, `quick_check` чист, все исходные строки сохранены, три повторных открытия дают ожидаемую версию, журнал работает. B1 — пройден полностью. B2 — не зелёный: 24 падения, из которых 22 уже есть в базовом коммите, 1 внесено кандидатом, 1 — новый тест с зависимостью от порядка; GUI-тесты при этом исполнялись. Штатные юниты не изменились, временный юнит завершён, база и трафик не затрагивались.
