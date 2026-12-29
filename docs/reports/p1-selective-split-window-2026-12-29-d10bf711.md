# ThinkCentre · P1 · T04 · Совпадение интервалов видео и обычного HTTPS (итог: PASS для синтетических проверок)

**Итог: PASS — только для синтетических проверок T04.** Кандидат `d10bf711…` прошёл
**178/178** проверок (`test_selective_split_evidence` 83, `test_selective_fallback_evidence`
95), из них 6 отрицательных граничных и 2 положительных случая `two_intervals`; родитель
`ea2198df…` дал **ровно 6 ожидаемых отказов** (`RC=1`) на тех же граничных случаях, все — из-за
ошибочного подтверждения пересечения (`assert (True is False)` / `assert (not True)`), а не
из-за импорта или стенда. `PRIOR_XML=PASS` 27/27, `DELTA_R2=PASS` 766/1. Живая приёмка T04
не выполнялась: `LIVE_RUSTDESK=NOT_RUN`, `LIVE_YOUTUBE=NOT_RUN`, `DAY_SELECTIVE=NOT_RUN`,
`OBSERVATION=NOT_RUN`, `READINESS=NOT_RUN`, `HOST_READY=BLOCKED`, `APPLY=SKIPPED`,
`HOST_SUDO=SKIPPED`, `update_started=false`, `install_possible=false`. Шлюз не затрагивался.

| Поле | Значение |
| --- | --- |
| job_id | `p1-selective-split-window-2026-12-29-d10bf711` |
| task_sha / task_sha256 | `f012c6f3c0eb34cf2737df1920ee0765f40953c4` / `d96d059ab4f33913e01864b80d920bf3f74bd1434450746e389ecd11968a0e9f` |
| candidate / parent | `d10bf71179ccad6abd127c710e5d7790131684b7` / `ea2198df6bbeb535940746db28ffd9ac1755cfa0` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/selective-split-window-20261229` / `9882f6a6d645f510abd8f57233ad870cc7ad1207889a07be543a2320ef7e460d` |
| candidate_tar / parent_tar | `e97575727ddfd940e239d532e38b1e515a32cb28413d75126587ce9a18eb19a8` / `5db5419a65bcb0fc1bcdddc5d88e83394324d1ebe6c4a2b87b9eeef6151ae74f` |
| files / delta / names | `50c525c8…` (3 файла) / `b5961d74…` (`src/xgw/watch/status.py`) / `3ece6640…` (38) |
| prior_report_sha / MD / JSON | `684ee3554a032736c49344d11e89939af76a6d17` / `245c4ef8bd8e9e403a4d0b28736844b5aa90a0fcc2d5543ad56f2ca9f1b26cc1` / `cb4ef0181b330841d119666fe410d2723abe2ad0a5e4a4cc89abd42146a1c96f` |
| Время | `started_at_utc=2026-12-29T15:41:35Z`, `finished_at_utc=2026-12-29T15:43:23Z` |

## Привязка, входы, контракты

- **PIN=PASS, TARGET_HEADS=MATCH:** обе ветки — `30bff0ad…`; кандидат `d10bf711…`; от цели
  `0←98`, от R2-основы `cf36f302…` — `0←38`. Кандидат меняет
  `docs/helpers/selective_split_evidence.py`,
  `tests/test_selective_fallback_evidence.py`,
  `tests/test_selective_split_evidence.py`; поставка относительно R2 не менялась
  (`status.py`); бандл, `candidate.tar`, `parent.tar`, карточка и прежние отчёты
  (`684ee355…`, `b16fb224…`) сверены.
- **INPUTS=PASS:** 7 входов — R2 `2adffdd9…`, R3 `9a4f7fac…`, `candidate.tar` `e9757572…`,
  `parent.tar` `5db5419a…`, `delta`, `names`, `prior.xml` (`339a9d21…`, JUnit проверки
  ea2198df); `sources.sha256` `22a91194…`. Архивы совпали с принятыми хешами.
- **PARENT=PASS (ожидаемые отказы):** на родительском дереве (в приватную копию добавлены
  только два новых тестовых файла) запущены 6 граничных случаев; `RC=1`, все 6 —
  `failure`, ровно `short_control`/`late_start`/`early_end` для
  `test_control_rejects_false_split` и `test_bad_post_failure_evidence`. Причины — именно
  ложное подтверждение пересечения (`assert (True is False)`, `assert (not True)`); ошибок
  импорта или стенда нет. `parent.xml` `d2bae7bd…`, `parent.log` `68be0efd…`.
- **CONTRACTS=PASS:** **178/178** за 6,03 с, без пропусков; `RC=0`; группы
  `test_selective_split_evidence` 83, `test_selective_fallback_evidence` 95;
  `contracts.xml` `545a087d…`, журнал `cd8cc3de…`.
- **Примечание к проверке:** первый прогон `contract-check` остановился на сравнении
  `row["outcome"] == "failed"` — `acceptance_test_gate.read` возвращает для падений
  `"failure"`; это расхождение подписи в проверочном фрагменте карточки, а не отказ
  кандидата или стенда. Проверка выполнена с фактической меткой `"failure"`; все
  содержательные условия совпали (6 отказов родителя = 6 граничных случаев; 178 успешных
  кандидата; 2 положительных `two_intervals`; `PRIOR_XML` 27/27 без пересечения имён).
  `contract-check.log` `5d226c0a…`.
- **PRIOR_XML=PASS:** 27/27 прежних случаев; пересечения имён с новыми нет.
- **DELTA_R2=PASS:** `ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=1` (только `status.py`);
  `DELTA-R2-R3.log` `848dd8d5…`.

## BOUNDARY = PASS

- **Отрицательные (6):** для двух режимов (`test_control_rejects_false_split`,
  `test_bad_post_failure_evidence`) и трёх границ:
  - `short_control`: HTTPS 104,2–104,9 с, рост счётчика известен лишь 104,01–105,1 с;
  - `late_start`: начало запроса на 1 мкс позже первого чтения;
  - `early_end`: конец на 1 мкс раньше второго чтения.
  На родителе все 6 подтверждали ложное пересечение; на кандидате все 6 корректно
  отклоняют совместную передачу (`media_overlap_unconfirmed`) и не выставляют
  `worker_fallback_verified`; подтверждение воспроизведения и маршрут обычного HTTPS через
  подписку при этом сохраняются.
- **Положительные (2):** `two_intervals` — два полных интервала по 16 КиБ на одном сокете
  (суммарно 32 КиБ в точных границах 104,01–105,1 с) подтверждают передачу к 106,1 с; для
  возврата после отказа `vpn_control_to_media_overlap_s` — 8,1 и 9,1 с. Оба случая прошли на
  кандидате.
- **Критерий T04:** учтены только интервалы между двумя чтениями счётчика одного сокета
  внутри HTTPS-запроса; `thin_overlap` (одного байта недостаточно) остаётся открытым
  критерием для будущего полевого сбора; короткое окно с недостаточным числом чтений не
  закрывает T04.

## Вывод

`PIN=PASS`, `TARGET_HEADS=MATCH`, `INPUTS=PASS`, `PARENT=PASS` (RC=1, 6 ожидаемых отказов
ложного пересечения), `CONTRACTS=PASS` 178/178 (6 отрицательных + 2 положительных
граничных случая `BOUNDARY=PASS`), `PRIOR_XML=PASS` 27/27, `DELTA_R2=PASS` 766/1,
`OVERALL=PASS` — **только синтетические проверки T04**. `LIVE_RUSTDESK=NOT_RUN`,
`LIVE_YOUTUBE=NOT_RUN`, `DAY_SELECTIVE=NOT_RUN`, `OBSERVATION=NOT_RUN`,
`READINESS=NOT_RUN`, `HOST_READY=BLOCKED`, `APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`,
`update_started=false`, `install_possible=false`. Живая приёмка T04 (реальный медиадиапазон,
воспроизведение, перемотка, обычный HTTPS через VPN, возврат после отказа и два чтения
счётчика одного сокета внутри HTTPS-запроса) остаётся открытой и требует отдельного
задания; для установки R3 — отдельное согласование владельца, свежий строгий преддопуск,
проверенная копия и возврат к R2 при отказе.

## Свидетельства и SHA-256

| Свидетельство | SHA-256 |
| --- | --- |
| `A.log` / `B1.log` / `B2.log` | `ba2d9d50…` / `30f2bd7f…` / `a02bae2e…` |
| `parent.xml` / `parent.log` | `d2bae7bd…` / `68be0efd…` |
| `contracts.xml` / `contracts.log` | `545a087d…` / `cd8cc3de…` |
| `contract-check.log` / `DELTA-R2-R3.log` / `sources.sha256` | `5d226c0a…` / `848dd8d5…` / `22a91194…` |
