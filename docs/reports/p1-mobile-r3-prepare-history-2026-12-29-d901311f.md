# ThinkCentre · P1 · Причины отказов подготовки sing-box перед R3 (итог: BLOCKED, контракт 461/462)

**Итог: BLOCKED — контрактный набор кандидата остановился на 461/462: детерминированный
отказ `test_preparation_history_is_opt_in_and_requires_a_window` (ожидался пустой
`timeline` при `include_timeline=True`, но `rotation_build_error` теперь попадает в
`timeline`).** По ТЗ при расхождении контрактов работа остановлена **до чтения шлюза**:
`PREPARATION_HISTORY=NOT_RUN`, `PRIOR_XML=NOT_RUN`, `DELTA_R2=NOT_RUN`,
`LIVE_COUNTS=NOT_RUN`, `EARLIER=NOT_RUN`, `OBSERVED_WINDOW=NOT_RUN`;
`OBSERVATION=NOT_RUN`, `READINESS=NOT_RUN`, `HOST_READY=BLOCKED`, `OVERALL=BLOCKED`;
`APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`, `update_started=false`, `install_possible=false`.
Рабочий шлюз не опрашивался и не менялся.

| Поле | Значение |
| --- | --- |
| job_id | `p1-mobile-r3-prepare-history-2026-12-29-d901311f` |
| task_sha / task_sha256 | `1b49afc67c534d3a70236e5ecbb5bf143eeef138` / `f46715c5221e8e7863155e459b9a68f9328cb4fa190a71921314d0ee40e98b21` |
| candidate / parent | `d901311f77c67f2c5f86a8f071ab9d522a1b64a4` / `081d2df8fc30bcad86b6605ff1bc62eba05eaf85` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/mobile-r3-prepare-history-20261229` / `c0a4c8715c96ecf5096e3fd864ae4721cf154151d50cbf962a09d82645b0f766` |
| candidate_tar / parent_tar | `1e72bc1fa353ab3cd1ac51e87847fa989618dfc617f9184dfdc4f408837c9371` / `529c30a34c3869a735df6f0e9cca97b24b4117b07771d7952708d4cfae865d64` |
| files / delta / names | `fd412640…` (4 файла) / `b5961d74…` (`src/xgw/watch/status.py`) / `3ece6640…` (38) |
| prior_report_sha / MD / JSON | `a9599fc4b30346cb207c89955166ced9d0634ab5` / `412ac7300e77fb19114cd8ac3aaed872124af03c1015737e9b6bd72a45b5b300` / `a55133f429f7e4c2158b88368089a614f391ca745bc123911bbba35e75d40193` |
| Время | `started_at_utc=2026-12-29T13:51:45Z`, `finished_at_utc=2026-12-29T13:53:12Z` |

## Привязка, входы, контракты

- **PIN=PASS, TARGET_HEADS=MATCH:** обе ветки — `30bff0ad…`; кандидат `d901311f…`; от цели
  `0←93`, от R2-основы `cf36f302…` — `0←33`. Кандидат меняет
  `docs/helpers/release_health_watch.py`, `docs/helpers/rotation_journal.py`,
  `tests/test_release_health_watch.py`, `tests/test_rotation_journal.py`; поставка
  относительно R2 не менялась (`status.py`). Бандл, `candidate.tar`, `parent.tar`,
  карточка и прежние отчёты (`a9599fc4…`, `2c5b22ea…`) сверены.
- **INPUTS=PASS:** 6 входов — R2 `2adffdd9…`, R3 `9a4f7fac…`, `candidate.tar` `1e72bc1f…`,
  `delta`, `names`, `prior.xml` (`3924c67c…`, JUnit проверки 081d2df8);
  `sources.sha256` `51ac60e2…`.
- **CONTRACTS=BLOCKED (RC=1):** **461 passed, 1 failed, 0 skipped** за 7,53 с из 462.
  Остальные группы и 9 новых случаев `preparation_history` (3 в health_watch, 6 в
  rotation_journal) прошли; `PREPARATION_HISTORY=PASS` в contract-check не выполнялся,
  `contracts.pass` не создан.
- **Остановка:** `PRIOR_XML` (файл доступен, `3924c67c…`) не сравнивался; блок B2
  (`DELTA_R2`, `LIVE_COUNTS`) не запускался; окна `EARLIER` (11:00:00–11:32:08) и
  `OBSERVED_WINDOW` (11:52:13–13:22:13) не читались, `preparation_history` не строилась;
  наблюдение и строгая проверка не назначались и не выполнялись.

## Первый отказ и причина

- **Тест:** `tests/test_rotation_journal.py::test_preparation_history_is_opt_in_and_requires_a_window`.
- **Ошибка:** `AssertionError: assert ('preparation_history' not in result and result["timeline"] == []); Left contains one more item: {'event': 'rotation_build_error', 'offset_us': 4000000}`.
- **Механизм:** при `summarize(..., window=(0, 5_000_000), include_timeline=True)` строка
  `config: замена участника: …` классифицируется как `rotation_build_error` и попадает в
  `timeline` (код включает `rotation_build_error` в `timeline` при `include_timeline`),
  тогда как тест ожидает пустой `timeline` и отсутствие `preparation_history`. Это
  рассогласование теста и нового поведения `timeline` в кандидате, а не сбой окружения:
  отказ воспроизведён изолированным запуском (1 failed in 1,41 с), остальные 461 случай
  прошли. Для исправления нужно согласовать ожидание теста с форматом `timeline`
  (учитывать ли `rotation_build_error` при `include_timeline=True`) и повторить контракты.
- **Последствие:** чтение журнала шлюза не выполнялось; заключение о причинах отказов
  подготовки Xray/DNS в этом задании **не получено** (источник каждого отказа остаётся
  неопределённым).

## Свидетельства и SHA-256

| Свидетельство | SHA-256 |
| --- | --- |
| `A.log` / `B1.log` | `fb661310…` / `e9d107e8…` |
| `contracts.xml` / `contracts.log` | `03d3053c…` / `b3e93021…` |
| `sources.sha256` | `51ac60e2…` |
| `files` / `delta` / `names` | `fd412640…` / `b5961d74…` / `3ece6640…` |

`B2.log` отсутствует — зависимый блок не запускался; полные XML и журнал контрактов
сохранены приватно.

## Вывод

`PIN=PASS`, `TARGET_HEADS=MATCH`, `INPUTS=PASS`; `CONTRACTS=BLOCKED` (461/462, первый отказ —
`test_preparation_history_is_opt_in_and_requires_a_window`: `rotation_build_error` попадает
в `timeline` при `include_timeline=True`, тест ожидает пустой список).
`PREPARATION_HISTORY=NOT_RUN`, `PRIOR_XML=NOT_RUN`, `DELTA_R2=NOT_RUN`,
`LIVE_COUNTS=NOT_RUN`, `EARLIER=NOT_RUN`, `OBSERVED_WINDOW=NOT_RUN`;
`OBSERVATION=NOT_RUN`, `READINESS=NOT_RUN`, `HOST_READY=BLOCKED`, `OVERALL=BLOCKED`;
`APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`, `update_started=false`, `install_possible=false`.
Рабочий шлюз не опрашивался и не менялся. Для продолжения требуется исправить
рассогласование теста/формата `timeline` в кандидате и повторить контракты; установка R3
по-прежнему требует отдельного согласования владельца, свежего строгого преддопуска,
проверенной копии и возврата к R2 при отказе.
