# ThinkCentre · профили Engine в применённых выходах FreePool

Проверка выполнена от обычной учётной записи в приватном префиксе: четыре группы контрактов шли с
подставным системным слоем, PATH включал `/usr/sbin` (поэтому `dnsmasq`-проверка выполнилась), а
фаза `KERNEL_UID` — в отдельных сетевом и PID-пространствах через `unshare` с точным разрешением
sudo. Все группы прошли: `ENGINE` 59, `CAPTURE` 203 (+15 ожидаемых пропусков), `STATUS_AND_RELEASE`
96, `DAEMON_SELECTION` 2. `KERNEL_UID` — PASS в обеих сериях: все 12 проб доставлены, у UID Xray
дельта очереди положительная, у контрольных UID нулевая при подтверждённой метке обхода.
`HOST_FIELDS` и `HOST_ACCOUNTING` совпали.

| Поле | Значение |
| --- | --- |
| Карточка | `P0-NFQ-ENGINE-FREEPOOL-ASSIGNMENTS-THINKCENTRE-2026-12-01`, `6a18dcd3e2f95ca59a4287592f7bbfa856188586` |
| Кандидат | `9635ea1dfb738825a017b20ed6ae199c2912358b` |
| Родитель | `fa28fe646cc4efc3222c82289e183a514d9c7238` |
| База бандла | `ef0ef9da5ce458479697fcce419c212f8d4854b0` |
| SHA-256 бандла | `b20986623e1f0b89be0b9e272e5b13007d9558683baa0c26aed66a89e2799ded` |
| ОС | Ubuntu 24.04.5 LTS, amd64 |
| Среда прогона | обычная учётная запись, приватный префикс; `KERNEL_UID` — отдельные net/PID-пространства |
| Окно UTC | 2026-12-01T14:27Z — 14:31Z |

| Фаза | Итог |
| --- | --- |
| `PIN` | **PASS** |
| `ENGINE` | **PASS**, 59 из 59, пропусков 0 |
| `CAPTURE` | **PASS**, 203 прошло, 15 ожидаемых пропусков |
| `STATUS_AND_RELEASE` | **PASS**, 96 из 96, пропусков 0 |
| `DAEMON_SELECTION` | **PASS**, 2 из 2 |
| `KERNEL_UID` | **PASS**, обе серии |
| `HOST_FIELDS` | **MATCH** |
| `HOST_ACCOUNTING` | **MATCH** |

## PIN

| Признак | Значение |
| --- | --- |
| Бандл: SHA-256 и `git bundle verify` | сошлись, `is okay` |
| Содержит | `refs/heads/test/nfq-engine-freepool-assignments-20261201` → `9635ea1d` |
| Родитель | `fa28fe64` — совпал с заявленным |
| Импорт | вершина совпала с кандидатом |
| Дерево | полное, через `git archive`, 2 008 файлов |

Кандидат меняет `daemon.py`, `generator/builder.py`, `net/capture.py` и тесты `test_daemon.py`,
`test_net.py`: один и тот же набор применённых профилей передаётся контроллеру и правилам перехвата.

## Контракты

| Группа | Наборы | Прошло | Пропущено | Упало | Длительность | Код |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| `ENGINE` | `test_nfqws2.py`, `test_desync_worker.py`, `test_desync_standalone.py` | **59** | 0 | 0 | 1,85 с | **0** |
| `CAPTURE` | `test_net.py`, `test_nft.py` | **203** | 15 | 0 | 26,00 с | **0** |
| `STATUS_AND_RELEASE` | `test_zapret2_panel.py`, `test_build_release.py` | **96** | 0 | 0 | 9,40 с | **0** |
| `DAEMON_SELECTION` | два теста `test_daemon.py` | **2** | 0 | 0 | 2,88 с | **0** |
| Итого | — | **360** | **15** | **0** | — | 0 |

Целевые тесты — все **PASS**:

| Тест | Группа | Итог |
| --- | --- | --- |
| `test_nfqueue_is_bounded_fail_open_and_loop_free` | `ENGINE` | **PASS** |
| `test_missing_dedicated_xray_identity_keeps_worker_and_queue_off` | `ENGINE` | **PASS** |
| `test_capture_reconciles_engine_queue_with_applied_server_profiles` | `CAPTURE` | **PASS** |
| `test_nfqws2_uses_applied_engine_profiles_including_freepool` | `DAEMON_SELECTION` | **PASS** |
| `test_nfqws2_survives_reload_and_closes_on_shutdown` | `DAEMON_SELECTION` | **PASS** |

Очередь подтверждена: при одном профиле на выходе FreePool она появляется, при другом профиле на
выходе участника приостанавливается, после согласования возвращается; TPROXY и независимый барьер в
контрольных фазах сохраняются.

Пропуски `CAPTURE` — только nft-проверки, требующие root:

| Причина | Число | Какие проверки |
| --- | ---: | --- |
| «нужны nft и root» | 14 | `test_real_nft_accepts_rules` и `test_real_nft_accepts_blocked_rules_in_one_transaction` |
| «nft -c нужен root и nftables» | 1 | `test_quic_rules_pass_nft_check` |

Проверка `dnsmasq` в этот раз выполнилась: PATH включал `/usr/sbin`. Для полного покрытия nft нужен
привилегированный прогон.

## KERNEL_UID

Обе серии в отдельных сетевом и PID-пространствах, соединения только через локальную пару veth. В
каждой 12 проб: три UID × четыре комбинации семейства и протокола, все доставлены, все строки с
`pass=true`.

| Комбинация | Серия 1: Xray | Серия 2: Xray | Контрольные UID (обе серии) |
| --- | ---: | ---: | --- |
| IPv4 TCP | **4** | **4** | 0 (метка 5) |
| IPv4 UDP | **1** | **1** | 0 (метка 1) |
| IPv6 TCP | **4** | **5** | 0 (метка 5) |
| IPv6 UDP | **1** | **1** | 0 (метка 1) |

Критерий `KERNEL_UID=PASS` выполнен: обе серии с кодом 0, все 12 проб доставлены, у UID Xray дельта
положительная, у `unrelated_uid` и `singbox_uid` — 0 при подтверждённой подстановке метки обхода.
Замечание: во второй серии на IPv6 TCP дельта составила 5 вместо локального эталона 4; по критерию
карточки (положительная дельта) это не отказ, контроль доставки и нулевых дельт пройден. Контроль
`HOST_ACCOUNTING=MATCH`: `nf_conntrack_acct` до и после равен 0.

## HOST_FIELDS

**`HOST_FIELDS=MATCH`**: `LoadState`, `ActiveState`, `SubState`, `InvocationID`,
`ExecMainStartTimestampMonotonic` и `NRestarts` для `xgw`, `xgw-xray`, службы sing-box и активного
слота `xgw-singbox-blue` до и после совпали. Отдельных служб NFQUEUE нет — движок работает внутри
`xgw.service`. Службы не останавливались и не перезапускались; демон HEALTHY, панель HTTP 200.

## Остаток

- Для 15 nft-проверок нужен привилегированный прогон (как в предыдущем отчёте о прогоне с правами).
- Разделение выходов внутри Xray проверяется отдельно.
- Приватные префиксы, JUnit, журналы стенда и JSON-строки серий остаются у исполнителя.

## Итог

`PIN` — **PASS**. `ENGINE` 59 из 59, `CAPTURE` 203 из 203 выполненных (15 nft-пропусков без root),
`STATUS_AND_RELEASE` 96 из 96, `DAEMON_SELECTION` 2 из 2 — **PASS**, все целевые тесты прошли.
`KERNEL_UID` — **PASS** в обеих сериях (12 проб доставлены, дельты Xray 4/1/4/1 и 4/1/5/1, контроли 0;
отклонение 5 вместо 4 на IPv6 TCP во второй серии отмечено). `HOST_FIELDS` — **MATCH**,
`HOST_ACCOUNTING` — **MATCH**.
