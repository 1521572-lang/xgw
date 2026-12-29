# ThinkCentre · P1 · Установка XGW с группой «Мобильный интернет», R14 (итог: BLOCKED — установка не начиналась)

**Итог: BLOCKED — установка не начиналась.** Привязка, копия, локальная консоль, резервная
копия и база, а также повторный строгий преддопуск с нуля прошли (`FINAL_READINESS RC=0`,
`CHECKS_PASSED`, окно 320,394 с, покой 319,134 с), но обязательная сверка `payload.tar` с
рабочей системой непосредственно перед единственным запуском выявила **дрейф четырёх
runtime-управляемых файлов** относительно резервной копии, снятой в 02:47 UTC (конфигурация
Xray, конфигурация и текущее поколение sing-box, `last-good`). Целостность самой копии
(`saved`) подтверждена; дрейф вызван штатной работой шлюза во время 14-минутного финального
окна. По карточке при дрейфе данных установка пропускается: `APPLY=SKIPPED`,
`UPDATE=SKIPPED`, `ROLLBACK=SKIPPED` (не требовался), `APPLY.started` отсутствует,
установщик не запускался.**
`PIN=PASS`; `CONTRACTS=PASS` 399/399; `HOST_READY=PASS`; `CONSOLE=PASS`; `BACKUP=PASS`;
`DB_BACKUP=PASS`; `FINAL_HOST_READY=SKIPPED` (не дошло до проверки из-за дрейфа);
`APPLY=SKIPPED`; `POST_FILES=SKIPPED`; `SERVICES=SKIPPED`; `VPN=SKIPPED` (проверки маршрута
до/после отказа прошли: `xray`); `LAN_WAN=SKIPPED`; `DATABASE=SKIPPED`; `GUI=SKIPPED`;
`WEB=SKIPPED`; `MOBILE_GROUP=SKIPPED`; `UPDATE=SKIPPED`; `ROLLBACK=SKIPPED`;
`OVERALL=BLOCKED`; `apply_started=false`; `update_started=false`;
`rollback_required=false`; `rollback_complete=null`; `confirmed_version=b5cbbdeb`/v0.2.0;
`qt_fingerprint_after=null` (установленная версия не менялась); `install_possible=true`
(преддопуск дал право, но применение остановлено дрейфом). Рабочая версия `b5cbbdeb`/v0.2.0
и состояние ThinkCentre не изменялись; службы `xgw` и `xgw-xray` активны, `xgw-singbox`
неактивна (как в исходном состоянии); HTTPS через штатный прокси после отказа — 200, маршрут
`xray`; резервная копия сохранена приватно.

| Поле | Закреплённое / фактическое значение |
| --- | --- |
| ID | `p1-mobile-apply-r14-2026-12-29-49eb6c9a` |
| SHA ТЗ / SHA-256 карточки | `92e6727f20aa39bd9627e78e54daf4c09457a0bb` / `d4009976cd80c7399f6d2cb55f61620fda3048c6b58db7c169b17d3a1bd2c987` |
| Кандидат / родитель | `49eb6c9a7615a1780ad7bc1f06eed017b3ae4a9d` / `6942e697c6fc955dfa88f25457f445d58a675ecc` |
| Ветка и SHA-256 бандла | `refs/heads/codex/mobile-r2-swap-evidence-20261229`; `03a7df105061f74ca49a1f4563b5a9e0fb0244392786efe9b56bc235189ae519` |
| `candidate.tar` / `parent.tar` | `c8a93fe4ff026d8cb9529278feef11588e2418884db76eeededf9ee9c5cf2037` / `119b896280d2bce057d34818b9d014ead4ed50e665326ab3ad5cef081acf5f75` |
| Архив R2 / база v0.2.0 | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` (2 231 692 B) / `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236` (2 210 773 B) |
| Отчёт преддопуска (R2-SWAP-EVIDENCE) / его ТЗ | `c589a367d7b559da82360bb25f6f6815fcb429a1` / `a9cf4bef95a227b491141f48887e0d06f330eacc`; MD `b69251b1…`, JSON `d0bbdca5…` |
| Карточка преддопуска | `f4f88dc94a2c05ee90b89366563d90d2379f3212d03e2785c994aa538d911bd3` (`a9cf4bef`) |
| Отчёт R1 (swap-trace) / его ТЗ | `ec9cd8cfd530c4e466800921b1a718509175baef` / `5119431248a3b6123969776641c8b9283181f23c` |
| Время отчёта | `started_at_utc=2026-12-29T02:47:38Z`, `finished_at_utc=2026-12-29T03:04:13Z` |

## Ход применения и первая ошибка

1. **A. Привязка и проверка копии — PASS.** `identity.json` сверен с опубликованным отчётом
   преддопуска (`c589a367…`), `HEAD` совпал с ним; `NEXT_STEP` содержит задание
   `92e6727f…`; карточка и обе контрольные суммы совпали; отчёт установки R14 до начала
   отсутствовал; отчёты R1/R2 и их JSON совпали; `STRICT_WINDOW=PASS`;
   `ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=38`; оба архива и `names` скопированы в приватный
   каталог.
2. **B. Консоль, копия и резервная копия — PASS.** Подтверждены локальная консоль и сессия
   владельца; штатный маршрут до установки: HTTPS 200, принятый маршрут `xray`;
   `INSTALL_PREREQUISITES=PASS` (пакеты, отсутствие незавершённых операций, версии ядер,
   свежий снимок, `mobile_lists=false`, установка = `BASELINE` 636/636, 37 изменений,
   599 совпадений с кандидатом, комплект `VALID`/`MATCH`, ярлыки). Создана приватная
   копия: архивы, `names`, `sources.sha256`, `candidate.tar`, распакованные `candidate`,
   `baseline`, `unpacked`, `payload.tar` (полный снимок 636 файлов, 10 юнитов, настроек,
   `var/lib/xgw`, ярлыков), `network.tar`, `unit-status.txt`, `packages.txt`,
   `runtime-before.json`; отдельная согласованная копия SQLite через Online Backup API
   (`DATABASE_BACKUP=PASS`, `quick_check=ok`, совпадение `user_version`). `BACKUP=PASS`.
3. **C. Финальный строгий преддопуск — PASS; сверка перед запуском — FAIL (дрейф).**
   - Повторный строгий преддопуск с нуля: **`FINAL_READINESS RC=0 seconds=846`**;
     `CHECKS_PASSED`; `blocked_by=[]`; окно `observed_s=320,394`,
     `measurement_span_s=longest_idle_s=319,134` (≥300); `completed=13`, `checkpoints=44`,
     `repeated=12`; `busy_reads=9`, `idle_resets=3`, `unmeasured_reads=0`,
     `measurement_resets=0`, `stable=true`, `reason=null`; снимок HEALTHY 5 живых / 0 мёртвых
     / 0 неизмеренных, `ready=true`, свежий; systemd STABLE (5/5 оба раза); дерево установки
     `BASELINE` 636/636; 10/10 units; комплект `VALID`/`MATCH` 1.0.9; ярлыки MATCH.
     `check-ready.py` подтвердил `STRICT_WINDOW=PASS`.
   - Проверка резервной копии `saved` против `payload.tar`: **PASS** (копия целостна).
   - Сверка `payload.tar` с рабочей системой: **FAIL** — четыре runtime-управляемых файла
     изменились после снятия копии (время изменения и размер): конфигурация Xray,
     конфигурация и текущее поколение sing-box, `last-good`. Штатный шлюз за 14 минут
     финального окна выполнил 58 сборок/56 изменений профилей запасных, поэтому эти
     файлы закономерно обновились; настройки пользователя и БД не менялись сверх
     штатной работы.
   - По карточке при дрейфе данных применение не выполняется: `APPLY=SKIPPED`,
     `APPLY.started` не создавался, `install.sh` не запускался, `apply.rc` отсутствует.

## Фазы

| Фаза | Итог | RC / длительность | Причина / факт |
| --- | --- | --- | --- |
| `PIN` | **PASS** | `RC=0`; 02:47:38–02:48:00Z | привязка, отчёты, `NEXT_STEP`, `ARCHIVE_DELTA=PASS`, копия и `STRICT_WINDOW=PASS` |
| `CONTRACTS` | **PASS** | 399/399 | подтверждено по отчёту преддопуска и `contracts.xml` (`c5da8af6…`) |
| `HOST_READY` | **PASS** | — | преддопуск `c589a367…` с `HOST_READY=PASS`; `install_possible=true` |
| `CONSOLE` | **PASS** | — | локальная консоль и сессия владельца; VPN до установки: 200, `xray`; `INSTALL_PREREQUISITES=PASS` |
| `BACKUP` | **PASS** | — | `payload.tar`, архивы, юниты, настройки, сеть; `BACKUP=PASS` |
| `DB_BACKUP` | **PASS** | — | Online Backup API, `quick_check=ok`; `DATABASE_BACKUP=PASS` |
| `FINAL_HOST_READY` | **SKIPPED** | — | не дошло: остановлено дрейфом на сверке `payload.tar` до этой проверки; сам финальный строгий преддопуск — `RC=0` |
| `APPLY` | **SKIPPED** | — | дрейф 4 runtime-файлов; `apply_started=false`; установщик не запускался |
| `POST_FILES` / `SERVICES` / `LAN_WAN` / `DATABASE` / `GUI` / `WEB` / `MOBILE_GROUP` | **SKIPPED** | — | установка не начиналась; приёмка не выполнялась |
| `VPN` | **SKIPPED** | — | приёмочные проверки не выполнялись; до установки и после отказа HTTPS 200, маршрут `xray`, прямого выхода нет |
| `UPDATE` | **SKIPPED** | — | `update_started=false` |
| `ROLLBACK` | **SKIPPED** | — | не требовался: изменений нет, `rollback_required=false`, `rollback_complete=null` |
| `OVERALL` | **BLOCKED** | — | преддопуск PASS, но обязательная сверка перед запуском выявила дрейф; установка не начиналась |

## `pre_apply_final_readiness`

- `rc=0`; `seconds=846`; причина остановки — `null`; `member_followup` отсутствует —
  преддопуск пройден с первой попытки, исходный снимок не заменялся.
- Оба интервала: `observed_s=320,394`; `measurement_span_s=319,134`;
  `longest_idle_s=319,134`; `busy_reads=9`; `idle_resets=3`; `unmeasured_reads=0`;
  `measurement_resets=0`; `completed=13`; `checkpoints=44`; `repeated=12`; `stable=true`.
- Последний снимок: `HEALTHY`, `ready=true`, 5/0/0, `reasons=[]`, свежий; rotation idle,
  `state_not_eligible`; systemd STABLE 5/5 (обе проверки); установка `BASELINE` 636/636
  (37 изменений, 599 совпадений с кандидатом, 0 дрейфа/пропусков/лишних); 10/10 units;
  комплект `VALID`/`MATCH` 1.0.9; ярлыки MATCH; `blocked_by=[]`; `CHECKS_PASSED`.

## Состояние после отказа

- `APPLY.started` отсутствует, `apply.rc` и `INSTALL.log` отсутствуют — установщик не
  запускался; изменения файлов/служб/настроек/БД не вносились.
- `xgw` и `xgw-xray` активны, `xgw-singbox` неактивна (как в исходном состоянии);
  контрольный HTTPS через штатный прокси после отказа — 200, принятый маршрут `xray`.
- Рабочая версия — `b5cbbdeb`/v0.2.0 (`ae5c6b30…`); R2 `2adffdd9…` не установлен; идентификатор сборки Qt не менялся. Откат не требовался и не запускался.
- Приватная резервная копия и распакованные `baseline`/`unpacked` сохранены; каталог `pin`
  удаляется после публикации отчёта.

## Свидетельства и SHA-256

| Свидетельство | SHA-256 |
| --- | --- |
| `A.log` / `B.log` / `C.log` | `a4add5c0…` / `495f22a3…` / `22ecef7a…` |
| `identity.json` | `0e6cc660…` |
| `FINAL-READINESS.json` / `.rc` / `.log` | `9815ea46…` / `72491edb…` / `632328bf…` |
| `check-ready.py` / `check-ready.sha256` | `3c6f7588…` / `d3a00b1d…` |
| `DELTA.log` / `vpn-before.json` / `vpn-after-failure.json` | `6ed074ed…` / `89c9dd53…` / `4277ab4b…` |
| `runtime-before.json` / `payload.tar` / `state.db.backup` | `4d89ebe8…` / `f75d0e6d…` / `6dd5b000…` |
| `backup.sha256` / `network.tar` | `95df434e…` / `95990848…` |
| `APPLY.started` / `apply.rc` / `INSTALL.log` | отсутствуют (не создавались) |

Приватные свидетельства и резервная копия сохранены локально; в публикацию входят только
счётчики, обезличенные метки, относительные времена и контрольные суммы. В отчёте нет
адресов, имён, идентификаторов, путей, настроек, ключей, содержимого БД, конфигов, логов,
XML и снимков. Карточки, планы и предыдущие отчёты не редактировались.

## Вывод

Преддопуск R2-SWAP-EVIDENCE `a9cf4bef` (`c589a367…`) — полный PASS, `HOST_READY=PASS`,
установка разрешена. В R14 пройдены привязка, копия, консоль, резервная копия и база,
финальный строгий преддопуск (`RC=0`, 846 с, окно 320,394 с, покой 319,134 с,
`CHECKS_PASSED`). Однако обязательная сверка рабочей системы с резервной копией перед
единственным запуском выявила дрейф четырёх runtime-управляемых файлов (Xray, sing-box,
`last-good`), возникший из-за штатных сборок во время финального окна. По карточке при
дрейфе данных установка пропускается: **`APPLY=SKIPPED`, `UPDATE=SKIPPED`**,
`apply_started=false`, `update_started=false`, `rollback_required=false`,
`rollback_complete=null`, `OVERALL=BLOCKED`. Установка R2 не начиналась; рабочая версия
`b5cbbdeb`/v0.2.0 и состояние ThinkCentre не изменены; шлюз работает, маршрут `xray`,
резервная копия сохранена. Для продолжения требуется новая попытка с резервной копией,
снятой непосредственно перед запуском (или без сравнения динамических runtime-файлов),
и новое согласование; повторно установку не запускать.
