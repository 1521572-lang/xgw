# ThinkCentre · P1 · Установка XGW с группой «Мобильный интернет», R8 (итог: BLOCKED)

**Итог: BLOCKED — установка не начиналась: преддопуск `f7923ab2` завершён с BLOCKED
(контракты 306/306 и ожидание idle-измерения пройдены, но строгий преддопуск `RC=3` за 1806 с:
`blocked_by=["XGW_WATCHDOG_INCOMPLETE","XGW_ASSEMBLY_IDLE_UNCONFIRMED","XGW_HEALTH_WINDOW_TIMEOUT"]`;
сборка `ready`/`checks`, максимальное `idle` 147,377 с < 300 с), поэтому карточка установки
запрещает действия с рабочей системой.**
`PIN=BLOCKED`; `CONTRACTS=BLOCKED` (в преддопуске 306/306 пройдены, но готовность не
подтверждена); `HOST_READY=BLOCKED`; `CONSOLE=SKIPPED`, `BACKUP=SKIPPED`, `DB_BACKUP=SKIPPED`,
`FINAL_HOST_READY=SKIPPED`, `APPLY=SKIPPED`, `POST_FILES=SKIPPED`, `SERVICES=SKIPPED`,
`VPN=SKIPPED`, `LAN_WAN=SKIPPED`, `DATABASE=SKIPPED`, `GUI=SKIPPED`, `WEB=SKIPPED`,
`MOBILE_GROUP=SKIPPED`, `UPDATE=SKIPPED`, `ROLLBACK=SKIPPED`; `OVERALL=BLOCKED`.
Рабочая система, службы, сеть, настройки, БД и подписки не читались и не изменялись;
`sudo` не выполнялся; установка и откат не запускались.

| Поле | Закреплённое / фактическое значение |
| --- | --- |
| ID | `p1-mobile-apply-r8-2026-12-28-4e197d5b` |
| SHA ТЗ / SHA-256 карточки | `6a9b70912a60db188d2a55772067584f427558e0` / `646adbe963dd9a569917945373a31e749d07275312ef583ddb9e1e9a75ab6373` |
| Кандидат | `4e197d5bae06dec6986afe0576cffa48a36bd5f0` |
| Родитель / основа бандла | `0e139eb3b71c5fb7336f2470efbce90b67d9c650` / `0e139eb3b71c5fb7336f2470efbce90b67d9c650` |
| Ветка и SHA-256 бандла | `refs/heads/codex/mobile-followup-clock-20261228`; `79af0b3e6db673569e4fca039ace7d93c3434ccf8b9cd7d09f2509a781cf1afe` |
| `candidate.tar` / `parent.tar` | `f24dd5a7e9cb40e2a10c0fb16ddac7d0ed6345d68b12fb881d3c69dd6fa47a3f` / `ca668460b9aa18f2361dca2742a6e62ee93c28fdae348df8fd424b9988089361` |
| Отчёт преддопуска (followup-clock) / его ТЗ | `102c7f10d3219396a1c547ec81b1c6e4b18eb4f0` / `f7923ab2acac3cc2c29604faabfcdb93dbe7dcad`; MD `618b815b…`, JSON `9a74805a…` |
| Архив R2 / база v0.2.0 | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` (2 231 692) / `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236` (2 210 773) |
| Время отчёта | `started_at_utc=2026-12-28T03:06:56Z`, `finished_at_utc=2026-12-28T03:07:09Z` |

## Почему установка запрещена

1. **Преддопуск `f7923ab2` завершён с BLOCKED.** В опубликованном отчёте
   `p1-mobile-followup-clock-2026-12-28-4e197d5b`: `CONTRACTS=PASS` (306/306; follow-up 9/9,
   семь прежних падений закрыты), `OBSERVATION=PASS` (`OBSERVED`, `start_fresh_check=true`,
   2 завершённых HEALTHY 5/0/0, сборка `idle`), но `READINESS=BLOCKED` (`RC=3`, 1806 с,
   `blocked_by=["XGW_WATCHDOG_INCOMPLETE","XGW_ASSEMBLY_IDLE_UNCONFIRMED",
   "XGW_HEALTH_WINDOW_TIMEOUT"]`; HEALTHY 5/0/0, сборка `ready`/`checks`, `longest_idle_s=147,377`,
   `idle_resets=9`, `completed=0`, `member_followup` не потребовался), `HOST_READY=BLOCKED`.
2. **Следствие:** установка запрещена. Карточка: «При BLOCKED, FAIL, пропуске обязательного
   этапа или отсутствии отчёта установка запрещена»; владельческое согласие действует «после
   полного PASS по ТЗ f7923ab2 с HOST_READY=PASS». Предыдущие попытки R2–R7 установку не
   начинали.
3. **Проверка привязки:** `HEAD=102c7f10d3219396a1c547ec81b1c6e4b18eb4f0`; коммит задания
   `6a9b7091…` — предок `HEAD`; отчёт установки R8 до начала отсутствовал; отчёт преддопуска
   и его контрольные суммы совпали; параллельных операций установки/преддопуска нет.
   В `READY_DIR` преддопуска нет успешного `ready/ready_rc.txt` (`RC=3`), поэтому условие
   установки не выполнено.

## Что фактически проверено и сохранено

- Только чтение Git и опубликованного отчёта преддопуска (`102c7f10…`): `readiness.json`
  (`9a74805a…`) и `readiness.md` (`618b815b…`) подтверждают BLOCKED и отсутствие установки.
- Резервная копия от попытки R2 (payload, SQLite-копия, сетевые настройки, снимок состояния)
  остаётся в закрытом каталоге; новая копия для R8 не создавалась, так как преддопуск не
  пройден и установка не начиналась.
- `APPLY.started` не создавался, `install.sh` не запускался; службы/сеть/правила/режим/
  настройки/БД не изменялись; `sudo`, консоль и графическая сессия не использовались;
  рабочая версия осталась `b5cbbdeb`/v0.2.0 (`ae5c6b30…`).
- Старые отчёты, карточки, планы и код не менялись; локальные свидетельства сохранены
  приватно.

## Свидетельства и SHA-256

| Свидетельство | SHA-256 |
| --- | --- |
| Карточка установки R8 | `646adbe963dd9a569917945373a31e749d07275312ef583ddb9e1e9a75ab6373` |
| Отчёт преддопуска MD / JSON | `618b815b89bb822c9451562a63b51f04ff37e5b41be26046d7cdf7adb17a7187` / `9a74805a821707c00bc69c746ee9dc05b8e513756d6bb34cb6323989f178baa2` |
| Карточка преддопуска MD | `e5696f8eb4614b2b04d9e168921f4955f1173e88c0d7f6e3b47620187585c165` |
| Архив R2 / база v0.2.0 | `2adffdd984ee3f8a4a35fd09c5ab3d09f970a36b65f50edea89cfebe20d3097e` / `ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236` |
| Кандидат / родитель / бандл | `4e197d5b…` / `0e139eb3…` / `79af0b3e…` |

Опубликованный отчёт преддопуска и его JSON сохранены локально; других данных установки
не создавалось. В отчёте нет адресов, имён, идентификаторов, путей, настроек, ключей,
кодов авторизации, содержимого БД, конфигов и журналов. Временные каталоги `pin` удаляются
после публикации; резервная копия R2 сохраняется.

## Вывод

Преддопуск `f7923ab2` завершён с **BLOCKED**: контракты 306/306 (follow-up 9/9) и ожидание
idle-измерения пройдены, но строгий преддопуск `RC=3` за 1806 с — сборка `ready`/`checks`,
`longest_idle_s=147,377` < 300 с, `idle_resets=9`, `completed=0`; `blocked_by=["XGW_WATCHDOG_INCOMPLETE",
"XGW_ASSEMBLY_IDLE_UNCONFIRMED","XGW_HEALTH_WINDOW_TIMEOUT"]`, `READINESS=BLOCKED`,
`HOST_READY=BLOCKED`. Поэтому установка архива `2adffdd9…` на рабочий ThinkCentre запрещена и
не начиналась. `APPLY=SKIPPED`, `UPDATE=SKIPPED`, `ROLLBACK=SKIPPED`; рабочая версия — прежняя
`b5cbbdeb`/v0.2.0, состояние системы не изменялось. Для продолжения нужен период, когда
сборка остаётся `idle` не менее 300 с при HEALTHY 5/5, успешный строгий `HOST_READY=PASS` и
новое окно установки с резервной копией и местной консолью.
