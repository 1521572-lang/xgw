# ThinkCentre · P1 · T04 · Проверка срока действия медиапары (итог: PASS для инструмента и контрактов; сохранённая пара NOT_AVAILABLE)

**Итог: PASS — только для инструмента и контрактов.** `bash -n` синтаксис
`standalone_return_live.sh` — PASS; контракты **91/91** (2,25 с), включая **24 новых
сценария `PAIR_WINDOW`**; `PRIOR_XML=PASS` 306/306 без пересечения имён; `DELTA_R2=PASS`
766/1; все пять команд (`mpv`, `ss`, `curl`, `yt-dlp`, `journalctl`) доступны в `PATH`.
Приватная папка прогона владельцем не передана (`T04_DIR` пуст), поэтому разбор сохранённой
пары не выполнялся: `RECORDED_PAIR=NOT_AVAILABLE`. Живая приёмка не проводилась:
`OBSERVATION=NOT_RUN`, `READINESS=NOT_RUN`, `HOST_READY=BLOCKED`, `APPLY=SKIPPED`,
`HOST_SUDO=SKIPPED`, `update_started=false`, `install_possible=false`,
`LIVE_RUSTDESK=NOT_RUN`, `LIVE_YOUTUBE=NOT_RUN`, `DAY_SELECTIVE=NOT_RUN`. Шлюз и сеть не
затрагивались.

| Поле | Значение |
| --- | --- |
| job_id | `p1-selective-pair-window-2026-12-29-f4d6a3dd` |
| task_sha / task_sha256 | `c79f93c98c4dbc408c642ee2fae6860e73a784aa` / `e1a3fc12c4991dc421fb389eb4490094f4de4a073e3079e21e65e41360b2594f` |
| candidate / parent | `f4d6a3dda5549be704c64db3da53b427311c915d` / `4a28467b640f64101a1567d333adcd73d85c4418` |
| bundle_ref / bundle_sha256 | `refs/heads/codex/selective-pair-window-20261229` / `4eb7e2ad6fdc1fba1dad00951fe0cb5fe9e108db59e96bff9b82e36ce665cb13` |
| candidate_tar / parent_tar | `6df6302a3b3caa449c9171f126c3f32b197145b97b9367ee4192eee99f5f4ceb` / `b75d48eb4a891eb981eb07a3258999d88f4dacf076edead8661b8e1bc6ae3059` |
| files / delta / names | `8ea4b5e0…` (3 файла) / `b5961d74…` (`src/xgw/watch/status.py`) / `3ece6640…` (38) |
| prior_report_sha / MD / JSON | `85ccc535fa7947b21164e81f097314b24c0c813a` / `d2934380f812ec9487e33ba4e86f9475d21a1651a292609f24380dcf78d32122` / `ce65c1833037e79244915b90fde539b74cefebce28ba827dda0daaf884b7355c` |
| Время | `started_at_utc=2026-12-29T16:31:25Z`, `finished_at_utc=2026-12-29T16:32:18Z` |

## Привязка, входы, контракты

- **PIN=PASS, TARGET_HEADS=MATCH:** обе ветки — `30bff0ad…`; кандидат `f4d6a3dd…`; от цели
  `0←101`, от R2-основы `cf36f302…` — `0←41`. Кандидат меняет
  `docs/helpers/standalone_cdn_compare.py`, `docs/helpers/standalone_return_live.sh`,
  `tests/test_standalone_cdn_compare.py`; поставка относительно R2 не менялась (`status.py`);
  бандл, `candidate.tar`, `parent.tar`, карточка и прежние отчёты (`85ccc535…`, `8da8064a…`)
  сверены.
- **INPUTS=PASS:** 7 входов — R2 `2adffdd9…`, R3 `9a4f7fac…`, `candidate.tar` `6df6302a…`,
  `parent.tar` `b75d48eb…`, `delta`, `names`, `prior.xml` (`7d7116b8…`, JUnit проверки
  4a28467b); `sources.sha256` `a9ef875a…`.
- **SHELL_SYNTAX=PASS:** `bash -n docs/helpers/standalone_return_live.sh` завершился без
  ошибок; скрипт не запускался.
- **CONTRACTS=PASS:** **91/91** за 2,25 с, без пропусков; группы:
  `test_standalone_cdn_compare` 66, `test_selective_admission` 23,
  `test_desync_route_evidence` 2. `contracts.xml` `1df762c5…`, журнал `5d699be5…`,
  `contract-check.log` `b96f096a…`.
- **PRIOR_XML=PASS:** 306/306 прежних успешных идентификаторов; пересечения имён с новым
  набором нет.
- **DELTA_R2=PASS:** `ARCHIVE_DELTA=PASS MEMBERS=766 CHANGED=1` (только `status.py`);
  `DELTA-R2-R3.log` `848dd8d5…`.

## PAIR_WINDOW = PASS (24 сценария)

- **Успешные (5):** `direct_retry-pair_verified`, `historical-pair_verified`,
  `long_url-pair_verified`, `same_boundary-pair_verified`, `vpn_retry-pair_verified`.
  Срок проверяется по времени записи, включая повторные запросы; после истечения ссылки
  архив можно разобрать повторно (исторический случай). Успешный результат требует
  HTTP 206, ровно 65 536 байт и правильного Content-Range на обоих маршрутах.
- **Истечение срока (3):** `expiry_during_retry-expired_during_pair`,
  `expiry_during_vpn-expired_during_pair`, `expiry_equal-expired_during_pair` — окончание
  ровно в момент истечения и более позднее окончание отклоняются как истёкшие внутри пары.
- **Срок не подтверждён (3):** `duplicate_expiry-deadline_unconfirmed`,
  `missing_expiry-deadline_unconfirmed`, `oversize-deadline_unconfirmed`.
- **Окно/порядок (5):** `overlap-window_unconfirmed`, `retry_rewind-window_unconfirmed`,
  `reversed-window_unconfirmed`, `invalid_time-window_unconfirmed`,
  `missing_time-window_unconfirmed`.
- **Цель/адресат/дайджест (5):** `other_peer-target_unconfirmed`,
  `other_url-target_unconfirmed`, `private_peer-target_unconfirmed`,
  `wrong_digest-target_unconfirmed`, `invalid_host-deadline_unconfirmed`.
- **Невалидные данные и доступ (3):** `public-invalid_evidence`,
  `public_record-invalid_evidence`, `symlink-invalid_evidence`.
- **Синтетическая часть:** пять успешных случаев и все негативные проверки прошли; это
  проверка инструмента, а не реального трафика.

## TOOLS и RECORDED_PAIR

- **TOOLS=PASS:** в `PATH` найдены все пять команд: `curl=true`, `journalctl=true`,
  `mpv=true`, `ss=true`, `yt-dlp=true` (наличие проверено без запуска);
  `tools.json` `ba4cd276…`.
- **RECORDED_PAIR=NOT_AVAILABLE:** `T04_DIR` не задан; владелец не передавал приватную папку
  одного прогона (`pair-format.json`, `direct-cdn.out`, `off-cdn.out`, `direct-route.out`,
  `off-route.out`). Другие файлы не искались; разбор не запускался, исходные файлы и их
  хеши не публикуются. Следовательно, для реальной пары не подтверждены совпадение цели и
  адресата, маршруты, диапазоны и сроки; живая приёмка T04 остаётся открытой. Даже успешный
  разбор архивной пары не открыл бы полевую приёмку без нового согласованного окна.

## Свидетельства и SHA-256

| Свидетельство | SHA-256 |
| --- | --- |
| `A.log` / `B1.log` / `B2.log` / `C.log` | `c666612e…` / `d809b24e…` / `e627780a…` / `224a6dc5…` |
| `contracts.xml` / `contracts.log` / `contract-check.log` | `1df762c5…` / `5d699be5…` / `b96f096a…` |
| `DELTA-R2-R3.log` / `tools.json` / `sources.sha256` | `848dd8d5…` / `ba4cd276…` / `a9ef875a…` |

## Вывод

`PIN=PASS`, `TARGET_HEADS=MATCH`, `INPUTS=PASS`, `SHELL_SYNTAX=PASS`, `CONTRACTS=PASS`
91/91, `PAIR_WINDOW=PASS` (24 сценария, 5 успешных), `PRIOR_XML=PASS` 306/306 (без
пересечения), `DELTA_R2=PASS` 766/1, `TOOLS=PASS` (все пять команд доступны),
`RECORDED_PAIR=NOT_AVAILABLE` (приватная папка не передана), `OVERALL=PASS` — **только
инструмент и контракты**. `OBSERVATION=NOT_RUN`, `READINESS=NOT_RUN`, `HOST_READY=BLOCKED`,
`APPLY=SKIPPED`, `HOST_SUDO=SKIPPED`, `update_started=false`, `install_possible=false`,
`LIVE_RUSTDESK=NOT_RUN`, `LIVE_YOUTUBE=NOT_RUN`, `DAY_SELECTIVE=NOT_RUN`. Для живой
приёмки T04 нужны реальная пара запросов на один ресурс, один IPv4 и один диапазон, а
также воспроизведение, перемотка, обычный HTTPS через VPN, возврат после отказа и два
чтения счётчика одного сокета внутри HTTPS; для установки R3 — отдельное согласование
владельца, свежий строгий преддопуск, проверенная копия и возврат к R2 при отказе.
