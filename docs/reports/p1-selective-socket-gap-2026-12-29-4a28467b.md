# ThinkCentre · P1 · T04 · Разрыв между частыми замерами сокета (итог: PASS для синтетических проверок)

**Итог: PASS — только для синтетических проверок T04.** Кандидат `4a28467b…` прошёл
**306/306** проверок (8,48 с), включая оба прежних отказа `fast_gap` и 5 новых проверок:
`FAST_GAP=PASS` (3/3), `SAMPLING_RATES=PASS` (4/4), `CAPTURE_REPLAY=PASS` (4/4),
`FAST_PEERS=PASS` (19 сценариев). `PRIOR_XML`: все 301 прежних идентификатора сохранены —
299 прежних успешных прошли повторно, 2 исправлены, добавлено 5 новых; `DELTA_R2=PASS`
766/1. Живая приёмка T04 не выполнялась: `LIVE_RUSTDESK=NOT_RUN`, `LIVE_YOUTUBE=NOT_RUN`,
`DAY_SELECTIVE=NOT_RUN`, `OBSERVATION=NOT_RUN`, `READINESS=NOT_RUN`, `HOST_READY=BLOCKED`,
`APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`, `update_started=false`, `install_possible=false`.
Шлюз не затрагивался.

| Поле | Значение |
| --- | --- |
| job_id | `p1-selective-socket-gap-2026-12-29-4a28467b` |
| task_sha / task_sha256 | `a59f22775c35e1fca74c8f7bc763dc166590f506` / `fd84d5e88480d830ec233297f90fd7517aa4c9306da90ec6d515f80767d413be` |
| candidate / parent | `4a28467b640f64101a1567d333adcd73d85c4418` / `6eddcf76a3ff61a7cf49caa956e48ce3b6ca42ab` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/selective-socket-gap-20261229` / `21b1e9861fd59def3b06b01053f77cb2b2efc6967efb8bf566f1bc683669710c` |
| candidate_tar / parent_tar | `b75d48eb4a891eb981eb07a3258999d88f4dacf076edead8661b8e1bc6ae3059` / `9df7b42f78bfe7de1d5320380b155ec166e1d2e7d040a94c9e170fd1abda86a4` |
| files / delta / names | `e0c59ff7…` (3 файла) / `b5961d74…` (`src/xgw/watch/status.py`) / `3ece6640…` (38) |
| prior_report_sha / MD / JSON | `8da8064abf3a453c0214d8fd69ff0f0c31b468e7` / `9e0721670e682a632bcd53cc9d0f0fc0e2c71c223fe3c20e3f75de06d9eb33d9` / `99f102be887ffa4e9dbec96d996c261ed3b68d788f7d861c1c7b7883628d752e` |
| Время | `started_at_utc=2026-12-29T16:11:30Z`, `finished_at_utc=2026-12-29T16:12:44Z` |

## Привязка, входы, контракты

- **PIN=PASS, TARGET_HEADS=MATCH:** обе ветки — `30bff0ad…`; кандидат `4a28467b…`; от цели
  `0←100`, от R2-основы `cf36f302…` — `0←40`. Кандидат меняет
  `docs/helpers/selective_flow_evidence.py`, `tests/test_playback_seek_flow.py`,
  `tests/test_selective_fallback_evidence.py`; поставка относительно R2 не менялась
  (`status.py`); бандл, `candidate.tar`, `parent.tar`, карточка и прежние отчёты
  (`8da8064a…`, `79957d68…`) сверены.
- **INPUTS=PASS:** 7 входов — R2 `2adffdd9…`, R3 `9a4f7fac…`, `candidate.tar` `b75d48eb…`,
  `parent.tar` `9df7b42f…`, `delta`, `names`, `prior.xml` (`810a4919…`, JUnit проверки
  6eddcf76 — прежний протокол с 299 успешными и 2 отказами `failure`); `sources.sha256`
  `223e4422…`.
- **CONTRACTS=PASS:** **306/306** за 8,48 с, без пропусков; группы:
  `test_playback_seek_flow` 69, `test_playback_seek_replay` 52,
  `test_selective_split_evidence` 88, `test_selective_fallback_evidence` 97.
  `contracts.xml` `7d7116b8…`, журнал `aa787b3e…`, `contract-check.log` `aed15ef6…`.
- **PRIOR_XML=PASS:** 301 прежний идентификатор; 299 ранее успешных прошли повторно,
  **2 исправлены** (`test_media_alone_does_not_check_ordinary_https[fast_gap]`,
  `test_control_rejects_false_split[fast_gap]`), добавлено **5** новых
  (`3 fast_gap + 4 sampling_rates - 2 fixed` = 5). Удалённых нет.
- **DELTA_R2=PASS:** `ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=1` (только `status.py`);
  `DELTA-R2-R3.log` `848dd8d5…`.

## FAST_GAP = PASS (3/3)

- Основные чтения на секундах 104 и 105 подтверждают 32 КиБ на одном сокете; между ними
  при HTTPS 104,2–104,9 с есть дополнительные чтения 104,25–104,26 и 104,75–104,76 с, а в
  104,50–104,51 с список сокетов пуст.
- **`test_media_alone_does_not_check_ordinary_https[fast_gap]`:** `ok=true`,
  `flow_seek=SELECTIVE_CONFIRMED` — воспроизведение и маршрут видео подтверждены по
  основным чтениям; пустое дополнительное чтение не отменяет подтверждение.
- **`test_control_rejects_false_split[fast_gap]`:** `ok=false`,
  `reason=media_overlap_unconfirmed`; маршрут обычного HTTPS через подписку подтверждён;
  пропущенный/пустой дополнительный замер не засчитывается как передача внутри запроса.
- **`test_bad_post_failure_evidence[fast_gap]`:** для возврата после отказа
  `subscription_verified=true`, `worker_fallback_verified` отсутствует; `ok=false`.
- Каждый подходящий сокет учитывается один раз; непрерывность чтений внутри HTTPS
  требуется только для подтверждения совместной передачи.

## SAMPLING_RATES = PASS (4/4)

| Случай | Ожидание | Результат |
| --- | --- | --- |
| `fast_only` | сокет виден только между основными отсчётами → `VPN_CONFIRMED`, 1 сокет | PASS |
| `second_route` | второй сокет с прямым выходом → `UNEXPECTED_ROUTE`, 2 сокета | PASS |
| `below_threshold` | два наблюдения одних и тех же 32 767 байт не суммируются → `INCONCLUSIVE`, 0 | PASS |
| `missing_tick` | пропущенный основной замер прерывает последовательность → `INCONCLUSIVE`, 0 | PASS |

## FAST_PEERS = PASS (19 сценариев) и CAPTURE_REPLAY = PASS (4/4)

- **FAST_PEERS (19):** 8 `test_fast_peers_reject_incoherent_reads` (включая `wrong_phase`,
  `bad_list`, `too_many`, `overlap`, `rewind`, `different_peer`, `duplicate`, `next_tick`),
  3 `test_fast_peers_requires_both_options`, `test_fast_peers_skips_late_reads`,
  `test_media_alone_does_not_check_ordinary_https[fast_single]`,
  `test_control_rejects_false_split[fast_single]`,
  `test_split_requires_media_and_one_subscription[fast_peers]`,
  `test_worker_return[fast_peers]` и три `fast_gap` (выше). Все прошли.
- **CAPTURE_REPLAY (4/4):** `test_capture_to_replay_without_player`
  (`6.5-485.25-flags0`, `600-605-flags1`, `6.5-485.25-flags2`, `6.5-485.25-flags3`);
  повторное чтение без mpv, счётчики воспроизведения и оценка качества не изменились.

## Вывод

`PIN=PASS`, `TARGET_HEADS=MATCH`, `INPUTS=PASS`, `CONTRACTS=PASS` 306/306,
`FAST_PEERS=PASS` (19, включая 3 `FAST_GAP`), `SAMPLING_RATES=PASS` (4/4),
`CAPTURE_REPLAY=PASS` (4/4), `PRIOR_XML=PASS` (301: 299 повторно + 2 исправлены + 5 новых),
`DELTA_R2=PASS` 766/1, `OVERALL=PASS` — **только синтетические проверки T04**.
`LIVE_RUSTDESK=NOT_RUN`, `LIVE_YOUTUBE=NOT_RUN`, `DAY_SELECTIVE=NOT_RUN`,
`OBSERVATION=NOT_RUN`, `READINESS=NOT_RUN`, `HOST_READY=BLOCKED`, `APPLY=SKIPPED`,
`HOST_SUDO=SKIPPED`, `update_started=false`, `install_possible=false`. Живая приёмка T04
(реальный медиадиапазон, воспроизведение, перемотка, обычный HTTPS через VPN, возврат после
отказа и два чтения счётчика одного сокета внутри HTTPS) остаётся открытой; для установки
R3 нужны отдельное согласование владельца, свежий строгий преддопуск, проверенная копия и
возврат к R2 при отказе.

## Свидетельства и SHA-256

| Свидетельство | SHA-256 |
| --- | --- |
| `A.log` / `B1.log` / `B2.log` | `84961e9e…` / `b81c7234…` / `4134e51e…` |
| `contracts.xml` / `contracts.log` / `contract-check.log` | `7d7116b8…` / `aa787b3e…` / `aed15ef6…` |
| `DELTA-R2-R3.log` / `sources.sha256` | `848dd8d5…` / `223e4422…` |
