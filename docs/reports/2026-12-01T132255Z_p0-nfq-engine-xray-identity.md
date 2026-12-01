# ThinkCentre · допуск сокетов Xray в очередь Engine

Проверка выполнена от обычной учётной записи в приватном префиксе: три группы контрактов шли в
собственных временных каталогах с подставным системным слоем, рабочие службы только читались. Все
группы прошли: `ENGINE` 59 из 59, `CAPTURE` 202 из 202 при 16 ожидаемых пропусках, `STATUS_AND_RELEASE`
96 из 96; `HOST_FIELDS` совпали. В сгенерированных правилах очереди для TCP и UDP одновременно
требуются UID штатного Xray и mark_bypass, UID sing-box проверяется раньше; без отдельной учётной
записи Xray очередь не создаётся, обработчик не запускается, offload сохраняется.

| Поле | Значение |
| --- | --- |
| Карточка | `P0-NFQ-ENGINE-XRAY-IDENTITY-THINKCENTRE-2026-12-01`, `6aa53e7b445e5469855eb06970c850e99adbd7ed` |
| Кандидат | `6cf0557a3e65438b30afddc0bdb7308db651e4dd` |
| Родитель | `f981adc485b3a3801c445867cbc8d17c4bed268e` |
| База бандла | `ef0ef9da5ce458479697fcce419c212f8d4854b0` |
| SHA-256 бандла | `d263624b8f72ce8185ac23d63c50cfa64fc5ac235beb962b527b1bf85d3872ac` |
| ОС | Ubuntu 24.04.5 LTS, amd64 |
| Среда прогона | обычная учётная запись, без root, приватный префикс, подставной системный слой |
| Окно UTC | 2026-12-01T13:17Z — 13:22Z |

| Фаза | Итог |
| --- | --- |
| `PIN` | **PASS** |
| `ENGINE` | **PASS**, 59 из 59, пропусков 0, код 0 |
| `CAPTURE` | **PASS**, 202 прошло, 16 ожидаемых пропусков, код 0 |
| `STATUS_AND_RELEASE` | **PASS**, 96 из 96, пропусков 0, код 0 |
| `HOST_FIELDS` | **MATCH** |

## PIN

| Признак | Значение |
| --- | --- |
| Бандл: SHA-256 и `git bundle verify` | сошлись, `is okay` |
| Содержит | `refs/heads/test/nfq-engine-xray-identity-20261201` → `6cf0557a` |
| Родитель | `f981adc4` — совпал с заявленным |
| Импорт | вершина совпала с кандидатом |
| Дерево | полное, через `git archive`, 2 008 файлов |

Кандидат меняет `generator/profiles.py`, `net/nft.py`, `nfqws2.py`, `watch/zapret2_control.py` и
тесты `test_net.py`, `test_nfqws2.py`, `test_zapret2_panel.py`.

## Контракты

| Группа | Наборы | Прошло | Пропущено | Упало | Длительность | Код |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| `ENGINE` | `test_nfqws2.py`, `test_desync_worker.py`, `test_desync_standalone.py` | **59** | 0 | 0 | 2,80 с | **0** |
| `CAPTURE` | `test_net.py`, `test_nft.py` | **202** | 16 | 0 | 29,68 с | **0** |
| `STATUS_AND_RELEASE` | `test_zapret2_panel.py`, `test_build_release.py` | **96** | 0 | 0 | 10,65 с | **0** |
| Итого | — | **357** | **16** | **0** | — | 0 |

Целевые тесты карточки — оба **PASS**:

| Тест | Итог |
| --- | --- |
| `test_nfqueue_is_bounded_fail_open_and_loop_free` | **PASS** |
| `test_missing_dedicated_xray_identity_keeps_worker_and_queue_off` | **PASS** |

Условия приёмки:

| Фаза | Условие карточки | Подтверждение |
| --- | --- | --- |
| `ENGINE` | в правилах TCP и UDP одновременно UID Xray и mark_bypass; UID sing-box раньше; без отдельного UID Xray очередь не создаётся, обработчик не запускается, offload сохраняется; повтор защиты от повторного захвата, конфликта и пустого набора | 59 из 59 — **PASS**, оба целевых теста прошли |
| `CAPTURE` | независимый барьер, IPv4/IPv6, TPROXY/TUN, применение правил на подставном ядре | 202 из 202 выполненных — **PASS** |
| `STATUS_AND_RELEASE` | пояснение при отсутствии отдельной учётной записи Xray и контракты поставки | 96 из 96 — **PASS**, включая `test_engine_states[off-xray_identity_missing-off]` |

Пропуски `CAPTURE` — ожидаемые карточкой, все с причинами:

| Причина | Число | Какие проверки |
| --- | ---: | --- |
| «нужны nft и root» | 14 | `test_real_nft_accepts_rules` и `test_real_nft_accepts_blocked_rules_in_one_transaction` |
| «nft -c нужен root и nftables» | 1 | `test_quic_rules_pass_nft_check` |
| «dnsmasq не установлен» | 1 | `test_real_dnsmasq_accepts_config` |

Проверки реальных счётчиков и разделение выходов внутри Xray остаются открытой частью XGW-103.

## HOST_FIELDS

**`HOST_FIELDS=MATCH`**: `LoadState`, `ActiveState`, `SubState`, `InvocationID`,
`ExecMainStartTimestampMonotonic` и `NRestarts` для `xgw`, `xgw-xray`, службы sing-box и активного
слота `xgw-singbox-blue` до и после прогона совпали. Отдельных служб NFQUEUE нет — движок работает
внутри `xgw.service`; загруженных `nfq`-юнитов не было ни до, ни после.

## Остаток

- `CAPTURE` выполнялся без root: 15 проверок на реальном `nft` и одна на `dnsmasq` пропущены.
- Реальные счётчики и разделение выходов внутри Xray — открытая часть XGW-103.
- Приватные префиксы, JUnit и журналы остаются у исполнителя и в отчёт не включены.

## Итог

`PIN` — **PASS** (бандл, кандидат и родитель сверены). `ENGINE` — **PASS** (59 из 59, оба целевых
теста: ограниченная fail-open очередь без петель и сохранение offload при отсутствии отдельного UID
Xray), `CAPTURE` — **PASS** (202 из 202 выполненных, 16 ожидаемых пропусков: 15 × root/`nft`,
1 × `dnsmasq`), `STATUS_AND_RELEASE` — **PASS** (96 из 96); падений нет, у всех групп код 0.
`HOST_FIELDS` — **MATCH**, рабочие службы не затронуты.
