# ThinkCentre · стенд разделения выходов Xray в Engine

Проверка выполнена от обычной учётной записи в приватном префиксе, фаза счётчиков — в отдельных
сетевом и PID-пространствах через `unshare` с точным разрешением sudo. Все четыре группы контрактов
прошли, `KERNEL_OUTBOUND` — PASS в обеих сериях: 28 проб доставлены, у каждого выхода растёт только
свой счётчик, выход со старой меткой даёт ноль по обоим счётчикам, `normal_route` положительна у всех
проб. Шлюз только читался.

| Поле | Значение |
| --- | --- |
| Карточка | `P0-NFQ-ENGINE-OUTBOUND-ISOLATION-LAB-THINKCENTRE-2026-12-01`, `33748b968eff8046c1d720d3b47702e1a45bc8b5` |
| Кандидат | `a5bab918b3b812b9952babfc194bc509ee559ed4` |
| Родитель | `9635ea1dfb738825a017b20ed6ae199c2912358b` |
| База бандла | `ef0ef9da5ce458479697fcce419c212f8d4854b0` |
| SHA-256 бандла | `2e4fb7ddd2523fdfa5dddff841de51d60cf968dd33c697d98ac18a7a631fc8d5` |
| ОС | Ubuntu 24.04.5 LTS, amd64 |
| Среда прогона | обычная учётная запись, приватный префикс; `KERNEL_OUTBOUND` — отдельные net/PID-пространства |
| Окно UTC | 2026-12-02T04:24Z — 04:30Z |

| Фаза | Итог |
| --- | --- |
| `PIN` | **PASS** |
| `ENGINE` | **PASS**, 59 из 59, пропусков 0 |
| `CAPTURE` | **PASS**, 203 прошло, 15 ожидаемых пропусков |
| `STATUS_AND_RELEASE` | **PASS**, 96 из 96 |
| `DAEMON_SELECTION` | **PASS**, 2 из 2 |
| `KERNEL_OUTBOUND` | **PASS**, обе серии |
| `HOST_FIELDS` | **MATCH** |
| `HOST_ACCOUNTING` | **MATCH** |

## PIN

| Признак | Значение |
| --- | --- |
| Бандл: SHA-256 и `git bundle verify` | сошлись, `is okay` |
| Содержит | `refs/heads/test/nfq-engine-outbound-lab-20261201` → `a5bab918` |
| Родитель | `9635ea1d` — совпал с заявленным |
| Импорт | вершина совпала с кандидатом |
| Дерево | полное, через `git archive`, 2 008 файлов |

Кандидат расширяет `docs/helpers/audit_kernel_lab.py`: режим `engine-outbound` с двумя выходами
одного UID и сменой метки.

## Контракты

| Группа | Прошло | Пропущено | Упало | Длительность | Код |
| --- | ---: | ---: | ---: | ---: | ---: |
| `ENGINE` | **59** | 0 | 0 | 3,06 с | **0** |
| `CAPTURE` | **203** | 15 | 0 | 31,01 с | **0** |
| `STATUS_AND_RELEASE` | **96** | 0 | 0 | 11,46 с | **0** |
| `DAEMON_SELECTION` | **2** | 0 | 0 | 4,01 с | **0** |

Целевые тесты — все **PASS**: `test_nfqueue_is_bounded_fail_open_and_loop_free`,
`test_missing_dedicated_xray_identity_keeps_worker_and_queue_off`,
`test_capture_reconciles_engine_queue_with_applied_server_profiles`,
`test_nfqws2_uses_applied_engine_profiles_including_freepool`,
`test_nfqws2_survives_reload_and_closes_on_shutdown`.

Пропуски `CAPTURE` — только nft-проверки без root: 14 × «нужны nft и root», 1 × «nft -c нужен root
и nftables». Проверка `dnsmasq` выполнена (PATH включает `/usr/sbin`).

## KERNEL_OUTBOUND

Обе серии в отдельных сетевом и PID-пространствах, синтетические сокеты, пустые очереди и временные
правила, соединения только через локальную пару veth; рабочее сетевое пространство не использовалось.
В каждой серии 28 проб: семейство × протокол × фаза × выход.

| Семейство / протокол | Фаза | Проб | `outbound_a` | `outbound_b` | `normal_route` |
| --- | --- | ---: | --- | --- | --- |
| IPv4 TCP | initial | 3 | A-проба → 5, остальные 0 | B-проба → 5, остальные 0 | положительна у всех |
| IPv4 TCP | updated | 4 | A → 5, остальные 0 | B → 5, остальные 0 | положительна у всех |
| IPv4 UDP | initial | 3 | A → 1, остальные 0 | B → 1, остальные 0 | положительна у всех |
| IPv4 UDP | updated | 4 | A → 1, остальные 0 | B → 1, остальные 0 | положительна у всех |
| IPv6 TCP | initial | 3 | A → 5, остальные 0 | B → 5, остальные 0 | положительна у всех |
| IPv6 TCP | updated | 4 | A → 5, остальные 0 | B → 5, остальные 0 | положительна у всех |
| IPv6 UDP | initial | 3 | A → 1, остальные 0 | B → 1, остальные 0 | положительна у всех |
| IPv6 UDP | updated | 4 | A → 1, остальные 0 | B → 1, остальные 0 | положительна у всех |

В фазе `updated` добавлена проба со старой меткой (`previous`): у неё нулевая дельта по обоим
счётчикам, маршрут при этом нормальный. Итоги обеих серий идентичны: доставлено **28 из 28**, все
пробы с `pass=true`, `normal_route` положительна у всех 28. `HOST_ACCOUNTING=MATCH`:
`nf_conntrack_acct` до и после равен 0.

## HOST_FIELDS

**`HOST_FIELDS=MATCH`**: `LoadState`, `ActiveState`, `SubState`, `InvocationID`,
`ExecMainStartTimestampMonotonic` и `NRestarts` для `xgw`, `xgw-xray`, службы sing-box и активного
слота `xgw-singbox-blue` до и после совпали; отдельных служб NFQUEUE нет — движок внутри
`xgw.service`. Шлюз не перезапускался.

## Остаток

- Стенд использует синтетические сокеты, пустые очереди и временные правила; подключение
  подтверждённого способа к генератору Xray и рабочему Engine остаётся отдельной фазой.
- Для 15 nft-проверок нужен привилегированный прогон.
- Приватные журналы, JUnit и JSON-строки серий остаются у исполнителя.

## Итог

`PIN` — **PASS**. `ENGINE` 59 из 59, `CAPTURE` 203 из 203 выполненных (15 nft-пропусков без root),
`STATUS_AND_RELEASE` 96 из 96, `DAEMON_SELECTION` 2 из 2 — **PASS**, все целевые тесты прошли.
`KERNEL_OUTBOUND` — **PASS** в обеих сериях (28 из 28 проб, раздельные счётчики A и B, нули у
обычного выхода и старой метки, положительный `normal_route`). `HOST_FIELDS` — **MATCH**,
`HOST_ACCOUNTING` — **MATCH**.
