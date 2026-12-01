# ThinkCentre · счётчики очереди Engine по UID

Проверка выполнена от обычной учётной записи в приватном префиксе: три группы контрактов шли с
подставным системным слоем, а фаза `KERNEL_UID` — в отдельных сетевом и PID-пространствах через
`unshare` с точным разрешением sudo, как требует карточка. Все контракты прошли: `ENGINE` 59 из 59,
`CAPTURE` 202 из 202 при 16 ожидаемых пропусках, `STATUS_AND_RELEASE` 96 из 96. `KERNEL_UID` — PASS в
обеих сериях: у Xray дельта очереди положительная, у постороннего UID и UID sing-box нулевая при
подтверждённой подстановке той же метки обхода. `HOST_FIELDS` и `HOST_ACCOUNTING` совпали.

| Поле | Значение |
| --- | --- |
| Карточка | `P0-NFQ-ENGINE-KERNEL-UID-THINKCENTRE-2026-12-01`, `ca9f466422ef1193b246b28ca7c9b7e8ce80b24f` |
| Кандидат | `7fb8187eed0d7693ff8a98cbd6c3db101a48e924` |
| Родитель | `6cf0557a3e65438b30afddc0bdb7308db651e4dd` |
| База бандла | `ef0ef9da5ce458479697fcce419c212f8d4854b0` |
| SHA-256 бандла | `670a630c6246ea9394eb543d09738d32dbaa0141510dca696e0a83454f487cbc` |
| ОС | Ubuntu 24.04.5 LTS, amd64 |
| Среда прогона | обычная учётная запись, приватный префикс, отдельные net/PID-пространства для счётчиков |
| Окно UTC | 2026-12-01T13:58Z — 14:08Z |

| Фаза | Итог |
| --- | --- |
| `PIN` | **PASS** |
| `ENGINE` | **PASS**, 59 из 59, пропусков 0, код 0 |
| `CAPTURE` | **PASS**, 202 прошло, 16 ожидаемых пропусков, код 0 |
| `STATUS_AND_RELEASE` | **PASS**, 96 из 96, пропусков 0, код 0 |
| `KERNEL_UID` | **PASS**, обе серии, код 0 |
| `HOST_FIELDS` | **MATCH** |
| `HOST_ACCOUNTING` | **MATCH** |

## PIN

| Признак | Значение |
| --- | --- |
| Бандл: SHA-256 и `git bundle verify` | сошлись, `is okay` |
| Содержит | `refs/heads/test/nfq-engine-kernel-uid-20261201` → `7fb8187e` |
| Родитель | `6cf0557a` — совпал с заявленным |
| Импорт | вершина совпала с кандидатом |
| Дерево | полное, через `git archive`, 2 008 файлов |

Кандидат меняет `docs/helpers/audit_kernel_lab.py` — счётчики реального ядра для трёх синтетических
отправителей.

## Контракты

| Группа | Наборы | Прошло | Пропущено | Упало | Длительность | Код |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| `ENGINE` | `test_nfqws2.py`, `test_desync_worker.py`, `test_desync_standalone.py` | **59** | 0 | 0 | 3,26 с | **0** |
| `CAPTURE` | `test_net.py`, `test_nft.py` | **202** | 16 | 0 | 30,59 с | **0** |
| `STATUS_AND_RELEASE` | `test_zapret2_panel.py`, `test_build_release.py` | **96** | 0 | 0 | 11,37 с | **0** |
| Итого | — | **357** | **16** | **0** | — | 0 |

Оба целевых теста `ENGINE` — **PASS**: `test_nfqueue_is_bounded_fail_open_and_loop_free` и
`test_missing_dedicated_xray_identity_keeps_worker_and_queue_off`.

Пропуски `CAPTURE` — ожидаемые карточкой, все с причинами:

| Причина | Число | Какие проверки |
| --- | ---: | --- |
| «нужны nft и root» | 14 | проверки на реальном `nft` |
| «nft -c нужен root и nftables» | 1 | `test_quic_rules_pass_nft_check` |
| «dnsmasq не установлен» | 1 | `test_real_dnsmasq_accepts_config` |

## KERNEL_UID

Обе серии запускались в отдельных сетевом и PID-пространствах (`unshare --net --mount --pid --fork`,
`--mount-proc`), синтетический получатель и соединения только через локальную пару veth; рабочее
сетевое пространство не использовалось.

| Серия | Отправитель | Доставка | Дельта очереди | Метка обхода | Итог |
| --- | --- | --- | ---: | ---: | --- |
| 1 | `xray_uid` | все три TCP доставлены | **4** | — | **PASS** |
| 1 | `unrelated_uid` | все три TCP доставлены | **0** | 5 | **PASS** |
| 1 | `singbox_uid` | все три TCP доставлены | **0** | 5 | **PASS** |
| 2 | `xray_uid` | все три TCP доставлены | **4** | — | **PASS** |
| 2 | `unrelated_uid` | все три TCP доставлены | **0** | 5 | **PASS** |
| 2 | `singbox_uid` | все три TCP доставлены | **0** | 5 | **PASS** |

Обе серии завершились кодом 0; локальные значения совпали с ожидаемыми (4, 0, 0). Контроль
`HOST_ACCOUNTING=MATCH`: `nf_conntrack_acct` до и после не изменился, то есть хостовая настройка не
затронута.

## HOST_FIELDS

**`HOST_FIELDS=MATCH`**: `LoadState`, `ActiveState`, `SubState`, `InvocationID`,
`ExecMainStartTimestampMonotonic` и `NRestarts` для `xgw`, `xgw-xray`, службы sing-box и активного
слота `xgw-singbox-blue` до и после совпали. Отдельных служб NFQUEUE нет — движок работает внутри
`xgw.service`. Службы не останавливались и не перезапускались.

## Остаток

- `CAPTURE` выполнялся без root: 15 проверок на реальном `nft` и одна на `dnsmasq` пропущены.
- IPv6, UDP и различение выходов внутри Xray проверяются отдельно, как указано в карточке.
- Приватные префиксы, JUnit, журналы стенда и JSON-строки серий остаются у исполнителя.

## Итог

`PIN` — **PASS** (бандл, кандидат и родитель сверены). `ENGINE` — **PASS** (59 из 59, оба целевых
теста), `CAPTURE` — **PASS** (202 из 202 выполненных, 16 ожидаемых пропусков), `STATUS_AND_RELEASE` —
**PASS** (96 из 96). `KERNEL_UID` — **PASS** в обеих сериях: доставка всех трёх TCP, дельта очереди 4 у
`xray_uid` и 0 у `unrelated_uid` и `singbox_uid` при подтверждённой подстановке метки обхода.
`HOST_FIELDS` — **MATCH**, `HOST_ACCOUNTING` — **MATCH**, рабочие службы и настройки хоста не
затронуты.
