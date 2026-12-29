# ThinkCentre · P1 · Преддопуск R3 после повторных отказов участника (итог: BLOCKED, контракт 435/436)

**Итог: BLOCKED — контрактный набор кандидата не прошёл: 435/436, один детерминированный
отказ `test_roster_quiet_does_not_open_preflight_on_short_series` (`ValueError: Invalid quiet
interval for stable roster observation`).** По ТЗ при ошибке контракта наблюдение и строгая
проверка не запускались: `OBSERVATION=NOT_RUN`, `READINESS=NOT_RUN`, `HOST_READY=BLOCKED`,
`OVERALL=BLOCKED`; наблюдение не выполнялось, `DELTA_R2`/`LIVE_COUNTS` не считались
(блок B2 требует `CONTRACTS=PASS`). Рабочий шлюз не затрагивался: `APPLY=SKIPPED`,
`HOST_SUDO=SKIPPED`, `update_started=false`, `install_possible=false`.

| Поле | Значение |
| --- | --- |
| job_id | `p1-mobile-r3-roster-window-2026-12-29-63d5af07` |
| task_sha / task_sha256 | `87cad92444d7c57ff45d5974c277e215cddf6871` / `ccc4d983471ff942a18d035cdefa1ffa83290f6c0d16277bea39582a16b11668` |
| candidate / parent | `63d5af0724a13cf497812ea4313e0fc9ff906a1c` / `29b405d27219d566e52e91b0a01519ff2f60d0ef` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/mobile-r3-roster-window-20261229` / `2b781b808df3b2ed117807ec0d0b7791387fda4acf520558c2f324638bcd1da7` |
| candidate_tar / parent_tar | `36035a13bc13890d0c9ce1d4e14845d189ad9216accce66b05929604279f0cda` / `b7af218b9e5bb7f703358d185b9bd23b17d6e0404661c8b6d15db04673ce234e` |
| files / delta / names | `a9503015…` (2 файла) / `b5961d74…` (`src/xgw/watch/status.py`) / `3ece6640…` (38) |
| prior_report_sha / MD / JSON | `f0fae3061e3d8ba7b0f7fa959b1d167be557f5ff` / `831ed3d79e56fa3cc0e109e4ab9db48aaf0c8b9818ada3b93f95fe549c259e38` / `685eb2c5e5ed82f049abfa226bb7bfa03159699658154c7c63764c647b6a7bfd` |
| Время | `started_at_utc=2026-12-29T09:31:30Z`, `finished_at_utc=2026-12-29T09:33:14Z` |

## Привязка, входы и остановка

- **PIN=PASS, TARGET_HEADS=MATCH:** обе ветки — `30bff0ad…`; кандидат `63d5af07…`; от цели
  `0←88`, от R2-основы `cf36f302…` — `0←28`. Кандидат меняет только
  `docs/helpers/release_health_watch.py` и `tests/test_release_health_watch.py`; поставка
  относительно R2 не менялась (`src/xgw/watch/status.py`, 38 имён). Бандл, `candidate.tar`,
  `parent.tar`, карточка, отчёт диагностики `f0fae306…` и отчёт преддопуска `1eaccffc…`
  сверены; версия R2/R3 и хеши `status.py` соответствуют принятым.
- **INPUTS=PASS:** 6 входов — `baseline.tar.gz` R2 `2adffdd9…`, `candidate.tar.gz` R3
  `9a4f7fac…`, `candidate.tar` `36035a13…`, `delta`, `names`, `prior.xml` `05ecd69a…`
  (JUnit диагностики 29b405d2); `sources.sha256` `63cde6a2…`. Оба архива совпали с
  принятыми хешами. `PRIOR_XML` доступен, но сравнение не выполнялось, поскольку контрактный
  этап остановился (`PRIOR_XML=NOT_RUN`, не `NOT_AVAILABLE`).
- **CONTRACTS=BLOCKED (RC=1):** **435 passed, 1 failed, 0 skipped** за 7,45 с из 436
  требуемых. Остальные группы и четыре из пяти новых случаев `roster_quiet` прошли; новые
  `failure_timeline` (3) и `--member-history` сохранены, CLI-регрессия прошла.
- **Остановка:** `contracts.pass` не создан, поэтому `contract-check` (сверка ключей с
  прежними 431 и `PRIOR_XML`) не выполнялся; блок B2 (`DELTA_R2`, `LIVE_COUNTS`) и блок C
  (наблюдение и строгая проверка) не запускались — `DELTA_R2=NOT_RUN`,
  `LIVE_COUNTS=NOT_RUN`, `OBSERVATION=NOT_RUN`, `READINESS=NOT_RUN`.

## Первый отказ и причина

- **Тест:** `tests/test_release_health_watch.py::test_roster_quiet_does_not_open_preflight_on_short_series`.
- **Ошибка:** `ValueError: Invalid quiet interval for stable roster observation` в
  `docs/helpers/release_health_watch.py` (проверка `roster_quiet_s` в `observe`).
- **Механизм:** валидатор `_valid_roster_quiet(seconds)` требует
  `HEALTH_WINDOW_S <= seconds <= RECOVERY_LIMIT - INTERVAL` (300 ≤ seconds ≤ 5390 при
  штатном `RECOVERY_LIMIT=5400`). В тесте фикстура `replay` подменяет `RECOVERY_LIMIT` на
  длину короткой серии (`(len(rows) - 1) * 10 = 600`), после чего запрошенный интервал 600 с
  перестаёт удовлетворять `600 <= 600 - 10`. В результате валидатор отклоняет корректный
  запрос `roster_quiet_s=600` именно в сценарии короткой серии. Это дефект связки
  тест/валидатор в кандидате, а не сбой окружения: отказ воспроизведён дважды, в том числе
  на чистой копии дерева кандидата; ни один из остальных 435 случаев не падал.
- **Последствие:** по условию ТЗ («при ошибке контракта остановитесь») наблюдение не
  начиналось, строгая проверка не открывалась, ожидание не повторялось.

## Свидетельства и SHA-256

| Свидетельство | SHA-256 |
| --- | --- |
| `A.log` / `B1.log` / `B2.log` | `6bb610fd…` / `be17eb9d…` / `56be09b6…` |
| `contracts.xml` / `contracts.log` | `ba088303…` / `7b6118eb…` |
| `sources.sha256` | `63cde6a2…` |

`B2.log` фиксирует остановку: `contracts.pass: No such file or directory` — подтверждение,
что зависимые этапы не выполнялись. Полные XML и журналы контрактов сохранены приватно.

## Вывод

`PIN=PASS`, `TARGET_HEADS=MATCH`, `INPUTS=PASS`; `CONTRACTS=BLOCKED` (435/436, первый отказ —
`test_roster_quiet_does_not_open_preflight_on_short_series`, `ValueError` из-за связи
`roster_quiet_s` с подменённым в фикстуре `RECOVERY_LIMIT`); `PRIOR_XML=NOT_RUN`
(доступен, не сравнивался), `DELTA_R2=NOT_RUN`, `LIVE_COUNTS=NOT_RUN`,
`OBSERVATION=NOT_RUN`, `READINESS=NOT_RUN`; `HOST_READY=BLOCKED`, `OVERALL=BLOCKED`;
`APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`, `update_started=false`, `install_possible=false`.
Рабочий шлюз не менялся и не опрашивался. Для продолжения требуется исправление кандидата
(согласование валидатора `roster_quiet_s` с ограничением короткой серии) и новый запуск
контрактов; установка R3 по-прежнему требует отдельного согласования владельца, нового
строгого преддопуска, проверенной копии и возможности возврата к R2.
