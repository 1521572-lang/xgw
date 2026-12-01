# ThinkCentre · исключение sing-box из очереди Engine

Проверка выполнена от обычной учётной записи в приватном префиксе: три группы контрактов шли в
собственных временных каталогах с подставным системным слоем, рабочие службы только читались. Все
группы прошли: `ENGINE` 58 из 58, `CAPTURE` 202 из 202 при 16 ожидаемых пропусках, `STATUS_AND_RELEASE`
95 из 95; `HOST_FIELDS` совпали. Ранний выход из цепочки очереди для выделенного UID sing-box
подтверждён, включая порядок до правил mark_bypass; в сгенерированной цепочке правила для исходящих
TCP и UDP по mark_bypass сохраняются, барьер разрешает egress для sing-box и блокирует его доступ к
IPv4 и IPv6 loopback.

| Поле | Значение |
| --- | --- |
| Карточка | `P0-NFQ-ENGINE-SINGBOX-ISOLATION-THINKCENTRE-2026-12-01`, `c681ec329f0831cfac8ef301f570fca8ad0cdb2f` |
| Кандидат | `f981adc485b3a3801c445867cbc8d17c4bed268e` |
| Родитель | `1c152100911c94d4252ec97b1f8110f9ed48cbaf` |
| База бандла | `ef0ef9da5ce458479697fcce419c212f8d4854b0` |
| SHA-256 бандла | `e33bc28b5ef4b611ec8ea16dce63d10cc8c42376724397f01e68c662f38861c7` |
| ОС | Ubuntu 24.04.5 LTS, amd64 |
| Среда прогона | обычная учётная запись, без root, приватный префикс, подставной системный слой |
| Окно UTC | 2026-12-01T13:04Z — 13:06Z |

| Фаза | Итог |
| --- | --- |
| `PIN` | **PASS** |
| `ENGINE` | **PASS**, 58 из 58, пропусков 0, код 0 |
| `CAPTURE` | **PASS**, 202 прошло, 16 ожидаемых пропусков, код 0 |
| `STATUS_AND_RELEASE` | **PASS**, 95 из 95, пропусков 0, код 0 |
| `HOST_FIELDS` | **MATCH** |

## PIN

| Признак | Значение |
| --- | --- |
| Бандл: SHA-256 и `git bundle verify` | сошлись, `is okay` |
| Содержит | `refs/heads/test/nfq-engine-singbox-isolation-20261201` → `f981adc4` |
| Родитель | `1c152100` — совпал с заявленным |
| Импорт | вершина совпала с кандидатом |
| Дерево | полное, через `git archive`, 2 008 файлов |

Кандидат меняет `src/xgw/net/nft.py` (исключение сокетов штатной службы sing-box из цепочки
очереди) и `tests/test_nfqws2.py`.

## Контракты

| Группа | Наборы | Прошло | Пропущено | Упало | Длительность | Код |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| `ENGINE` | `test_nfqws2.py`, `test_desync_worker.py`, `test_desync_standalone.py` | **58** | 0 | 0 | 2,52 с | **0** |
| `CAPTURE` | `test_net.py`, `test_nft.py` | **202** | 16 | 0 | 30,60 с | **0** |
| `STATUS_AND_RELEASE` | `test_zapret2_panel.py`, `test_build_release.py` | **95** | 0 | 0 | 10,50 с | **0** |
| Итого | — | **355** | **16** | **0** | — | 0 |

Условия приёмки:

| Фаза | Условие карточки | Подтверждение |
| --- | --- | --- |
| `ENGINE` | ранний выход для выделенного UID sing-box, в том числе до правил mark_bypass; правила исходящих TCP/UDP по mark_bypass остаются; барьер разрешает egress sing-box и блокирует его доступ к IPv4/IPv6 loopback; прежние сценарии конфликта и пустого набора | 58 из 58 — **PASS**, включая `test_singbox_output_rule_matches_the_exact_uid_before_the_capture_mark` (6 параметров), `test_singbox_output_rule_unreadable_is_unknown`, `test_dedicated_singbox_uid_has_bypass_and_loopback_refusal` |
| `CAPTURE` | правила IPv4/IPv6, независимый барьер, TPROXY/TUN, переходы при изменении набора профилей на подставном ядре | 202 из 202 выполненных — **PASS** |
| `STATUS_AND_RELEASE` | контракты статуса Engine и состав поставки | 95 из 95 — **PASS** |

Пропуски `CAPTURE` — ожидаемые карточкой, все с причинами:

| Причина | Число | Какие проверки |
| --- | ---: | --- |
| «нужны nft и root» | 14 | `test_real_nft_accepts_rules` и `test_real_nft_accepts_blocked_rules_in_one_transaction` на реальном `nft` |
| «nft -c нужен root и nftables» | 1 | `test_quic_rules_pass_nft_check` |
| «dnsmasq не установлен» | 1 | `test_real_dnsmasq_accepts_config` |

Других пропусков нет. Счётчики реальных пакетов и независимое применение разных профилей — отдельный
этап XGW-103, в карточку не входили.

## HOST_FIELDS

**`HOST_FIELDS=MATCH`**: `LoadState`, `ActiveState`, `SubState`, `InvocationID`,
`ExecMainStartTimestampMonotonic` и `NRestarts` для `xgw`, `xgw-xray`, службы sing-box и активного
слота `xgw-singbox-blue` до и после прогона совпали. Отдельных служб NFQUEUE нет — движок работает
внутри `xgw.service`; загруженных `nfq`-юнитов не было ни до, ни после. Службы не останавливались и
не перезапускались.

## Остаток

- `CAPTURE` выполнялся без root: 15 проверок на реальном `nft` и одна на `dnsmasq` пропущены.
- Счётчики реальных пакетов и независимое применение разных профилей — отдельный этап XGW-103.
- Приватные префиксы, JUnit и журналы остаются у исполнителя и в отчёт не включены.

## Итог

`PIN` — **PASS** (бандл, кандидат и родитель сверены). `ENGINE` — **PASS** (58 из 58, включая
исключение UID sing-box перед mark_bypass и барьер egress/loopback), `CAPTURE` — **PASS** (202 из 202
выполненных, 16 ожидаемых пропусков: 15 × root/`nft`, 1 × `dnsmasq`), `STATUS_AND_RELEASE` —
**PASS** (95 из 95); падений нет, у всех групп код 0. `HOST_FIELDS` — **MATCH**, рабочие службы не
затронуты.
