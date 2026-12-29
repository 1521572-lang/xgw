# ThinkCentre · P1 · T04 · Частые замеры сокета после перемотки (итог: BLOCKED, 299/301)

**Итог: BLOCKED — кандидат прошёл 299 из 301 проверки; оба отказа — `fast_gap` в
`test_selective_split_evidence`: при быстром чтении с пустым списком сокетов между двумя
валидными замерами кандидат теряет подтверждение воспроизведения/маршрута и возвращает
`playback_or_route_unconfirmed` вместо ожидаемого `media_overlap_unconfirmed` с сохранённым
подтверждением.** Остальные 299 проверок прошли, включая 178 прежних сценариев (все
идентификаторы сохранены и успешны), 16 из 18 сценариев `FAST_PEERS` и все 4 сценария
`CAPTURE_REPLAY`. По ТЗ при расхождении контрактов сверка архивов не выполнялась:
`DELTA_R2=NOT_RUN`; `CONTRACTS=BLOCKED`, `FAST_PEERS=PARTIAL`, `OVERALL=BLOCKED`.
Только синтетика: шлюз не затрагивался, `OBSERVATION=NOT_RUN`, `READINESS=NOT_RUN`,
`HOST_READY=BLOCKED`, `APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`, `update_started=false`,
`install_possible=false`, `LIVE_RUSTDESK=NOT_RUN`, `LIVE_YOUTUBE=NOT_RUN`,
`DAY_SELECTIVE=NOT_RUN`.

| Поле | Значение |
| --- | --- |
| job_id | `p1-selective-socket-sampling-2026-12-29-6eddcf76` |
| task_sha / task_sha256 | `8a222b5e1c784f7b1cf61f88b32ba6e77ebf509e` / `8ad0acb35bfada4074f0a51a2d577e8386271b7e6b2ce9dcbbe2f834a087f6c4` |
| candidate / parent | `6eddcf76a3ff61a7cf49caa956e48ce3b6ca42ab` / `d10bf71179ccad6abd127c710e5d7790131684b7` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/selective-socket-sampling-20261229` / `ebef4db1da62016c6f60efa9c8b4025acc75eaaf6337fed3744676fe39143517` |
| candidate_tar / parent_tar | `9df7b42f78bfe7de1d5320380b155ec166e1d2e7d040a94c9e170fd1abda86a4` / `e97575727ddfd940e239d532e38b1e515a32cb28413d75126587ce9a18eb19a8` |
| files / delta / names | `764b7e4e…` (6 файлов) / `b5961d74…` (`src/xgw/watch/status.py`) / `3ece6640…` (38) |
| prior_report_sha / MD / JSON | `79957d682acd41ca5344298a6d7d96760190f5af` / `6d13044162265d6758b354b01b2631dc7bb66848930e59bae87de3638af05774` / `80748d35866cd23b8cfc370d13c8e431d9fae1c41fafe89887e7c6546f304d27` |
| Время | `started_at_utc=2026-12-29T16:01:30Z`, `finished_at_utc=2026-12-29T16:03:02Z` |

## Привязка, входы, контракты

- **PIN=PASS, TARGET_HEADS=MATCH:** обе ветки — `30bff0ad…`; кандидат `6eddcf76…`; от цели
  `0←99`, от R2-основы `cf36f302…` — `0←39`. Кандидат меняет
  `docs/helpers/headless_playback.py`, `docs/helpers/selective_flow_evidence.py`,
  `tests/test_playback_seek_flow.py`, `tests/test_playback_seek_replay.py`,
  `tests/test_selective_fallback_evidence.py`, `tests/test_selective_split_evidence.py`;
  поставка относительно R2 не менялась (`status.py`); бандл, `candidate.tar`, `parent.tar`,
  карточка и прежние отчёты (`79957d68…`, `684ee355…`) сверены.
- **INPUTS=PASS:** 7 входов — R2 `2adffdd9…`, R3 `9a4f7fac…`, `candidate.tar` `9df7b42f…`,
  `parent.tar` `e9757572…`, `delta`, `names`, `prior.xml` (`545a087d…`, JUnit проверки
  d10bf711); `sources.sha256` `6af60261…`.
- **CONTRACTS=BLOCKED (RC=1):** **299 passed, 2 failed, 0 skipped** из 301 за 8,11 с.
  Группы: `test_playback_seek_flow` 65, `test_playback_seek_replay` 52,
  `test_selective_split_evidence` 88, `test_selective_fallback_evidence` 96.
  `contracts.pass` не создан, формальный `contract-check` не выполнялся; `contracts.xml`
  `810a4919…`, журнал `1acea45c…`.
- **PRIOR_XML=PASS (проверено отдельно):** все **178** идентификаторов предыдущего набора
  присутствуют в новом результате и имеют исход `passed`; добавлено 123 новых проверки
  (178 → 301), удалённых нет. Формальная сверка через `contract-check` не запускалась
  из-за двух отказов.
- **DELTA_R2=NOT_RUN:** блок B2 требует `CONTRACTS=PASS`; сверка архивов не выполнялась.

## FAST_PEERS = PARTIAL (18 сценариев: 16 passed, 2 failed)

- **Прошли (16):** 8 случаев `test_fast_peers_reject_incoherent_reads` (`wrong_phase`,
  `bad_list`, `too_many`, `overlap`, `rewind`, `different_peer`, `duplicate`, `next_tick`);
  3 случая `test_fast_peers_requires_both_options`; `test_fast_peers_skips_late_reads`;
  `test_media_alone_does_not_check_ordinary_https[fast_single]`;
  `test_control_rejects_false_split[fast_single]`;
  `test_split_requires_media_and_one_subscription[fast_peers]`;
  `test_worker_return[fast_peers]`.
- **Отказы (2), оба `fast_gap`:**
  1. `tests/test_selective_split_evidence.py::test_media_alone_does_not_check_ordinary_https[fast_gap]` —
     `assert result["ok"] and result["flow_seek"] == "SELECTIVE_CONFIRMED"` → `result["ok"]` = False;
  2. `tests/test_selective_split_evidence.py::test_control_rejects_false_split[fast_gap]` —
     ожидалось `reason == "media_overlap_unconfirmed"`, получено
     **`playback_or_route_unconfirmed`**.
- **Наблюдаемая причина:** сценарий `fast_gap` (HTTPS 104,2–104,9 с) содержит три быстрых
  чтения после перемотки: 104,25–104,26 с (валидное), 104,50–104,51 с с пустым списком
  сокетов и 104,75–104,76 с (валидное). В кандидате новая ветка `_capture_rows` /
  `_consistent_sockets` (`docs/helpers/selective_flow_evidence.py`) принимает пустое
  чтение в окно, но расчёт воспроизведения/маршрута после этого считает поток
  несогласованным и возвращает `playback_or_route_unconfirmed`; ожидалось сохранить
  подтверждение воспроизведения и маршрута обычного HTTPS и получить
  `media_overlap_unconfirmed`. Это не ошибка импорта/стенда: все остальные 299 проверок
  прошли, включая `fast_single` и `fast_peers`.

## CAPTURE_REPLAY = PASS (4/4)

Прошли все четыре сценария `test_capture_to_replay_without_player`
(`6.5-485.25-flags0`, `600-605-flags1`, `6.5-485.25-flags2`, `6.5-485.25-flags3`); также
прошли `test_replay_cli_is_offline_and_does_not_echo_private_data` (5 параметров) и
`test_incoherent_evidence_fails_closed[capture]`. Воспроизведение без mpv и повторное
чтение сохранённых записей остаются рабочими; счётчики воспроизведения и оценка качества
не менялись.

## Свидетельства и SHA-256

| Свидетельство | SHA-256 |
| --- | --- |
| `A.log` / `B1.log` | `7e43a7d6…` / `cdcd56e2…` |
| `contracts.xml` / `contracts.log` | `810a4919…` / `1acea45c…` |
| `prior.xml` / `sources.sha256` | `545a087d…` / `6af60261…` |

## Вывод

`PIN=PASS`, `TARGET_HEADS=MATCH`, `INPUTS=PASS`; `CONTRACTS=BLOCKED` (299/301; первый отказ —
`test_media_alone_does_not_check_ordinary_https[fast_gap]`, второй —
`test_control_rejects_false_split[fast_gap]`; оба из-за `playback_or_route_unconfirmed` на
промежуточном быстром чтении с пустым списком сокетов); `FAST_PEERS=PARTIAL` (16/18),
`CAPTURE_REPLAY=PASS` (4/4), `PRIOR_XML=PASS` (178/178 сохранены, добавлено 123),
`DELTA_R2=NOT_RUN`; `OVERALL=BLOCKED`. Синтетическая проверка T04 не завершена: требуется
исправить обработку пустого быстрого чтения в `fast_gap` (сохранять подтверждение
воспроизведения/маршрута и выдавать `media_overlap_unconfirmed`) и повторить 301 проверку;
после успешных контрактов — сверка архивов. Живая приёмка T04 и установка R3 остаются
открытыми; `OBSERVATION=NOT_RUN`, `READINESS=NOT_RUN`, `HOST_READY=BLOCKED`,
`APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`, `update_started=false`, `install_possible=false`.
