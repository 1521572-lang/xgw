# ThinkCentre · допуск внутри команды сбора Selective

Задание `P1-NFQUEUE-SELECTIVE-COLLECT-ADMISSION-THINKCENTRE-2026-12-05`. Готовая сводка клиентского окна подтверждена. В рабочем прогоне третий снимок не прошёл допуск, но серия стартовала. Кандидат проверяет те же снимки внутри команды сбора до первого запроса. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/49fe19b05e9e22a8722fe8c15af2e37d4e32168d/docs/reports/2026-12-05T184000Z_p1-nfqueue-selective-latency-summary.md)

Один ручной прогон DeepSeek Harness на Ubuntu 24.04 LTS. Автозапуск требует регистрации рецептуры с наблюдением правила и чтением журнала XGW на ThinkCentre. Допуск владельца к конкретному рабочему окну включает один источник, две HTTPS-пробы, профиль hostfakesplit_md5, ровно 80 запланированных запросов в полных сериях 20 + 40 + 20 суммарно по двум целям, по 10 + 20 + 10 на цель, чтение счётчиков и очереди с шагом 1 с до 330 с, применённой конфигурации в пределах 330 с и журнала `xgw.service`, а также штатный возврат настроек. При отсутствии окна выполните фазу A и опубликуйте `WINDOW=BLOCKED_WINDOW`.

## A. Закрепление и допуск

Выполните из полного клона с `origin`. [Бандл](./artifacts/xgw-p1-nfqueue-selective-collect-admission.bundle)

~~~bash
set -euo pipefail
umask 077
D=$(mktemp -d /tmp/xgw-selective-live-latency.XXXXXXXX)
TREE=$D/candidate
mkdir "$TREE"
REPO=$(git rev-parse --show-toplevel)
git -C "$REPO" fetch origin refs/heads/docs/thinkcentre-updates
HEAD_SHA=$(git -C "$REPO" rev-parse FETCH_HEAD)
card=docs/handoff/P1-NFQUEUE-SELECTIVE-COLLECT-ADMISSION-THINKCENTRE-2026-12-05.md
TASK=$(git -C "$REPO" log -1 --format=%H "$HEAD_SHA" -- "$card")
test -n "$TASK"
git -C "$REPO" show "$TASK:docs/handoff/artifacts/xgw-p1-nfqueue-selective-collect-admission.bundle" >"$D/candidate.bundle"
printf '%s  %s\n' a85a8b89185161ab1c95ab0fad8c800a7f5c44bc2c791df89312cc9ef8461f60 "$D/candidate.bundle" | sha256sum -c -
git clone -q --bare --no-hardlinks --no-local "$REPO" "$D/git"
git -C "$D/git" cat-file -e 'ef0ef9da5ce458479697fcce419c212f8d4854b0^{commit}' ||
    git -C "$D/git" fetch -q https://github.com/1521572-lang/xgw.git refs/heads/test/xgw-hosted-ci-node24-20261130
git -C "$D/git" bundle verify "$D/candidate.bundle"
git -C "$D/git" fetch -q "$D/candidate.bundle" refs/heads/test/nfqueue-selective-collect-admission-20261205
SHA=$(git -C "$D/git" rev-parse FETCH_HEAD)
test "$SHA" = 50d9f91b24d4c885d418bfcb6f837adc57b8826d
test "$(git -C "$D/git" rev-parse "$SHA^")" = 0a3f5bc342ab22991b066364ca70bc2c82582e12
git -C "$D/git" diff --exit-code eff172623763099b25565eb1affedb802134ffea "$SHA" \
    -- src packaging third_party vpn_ui config.example.toml
git -C "$D/git" archive "$SHA" | tar -xf - -C "$TREE"
printf 'TASK=%s\nPIN=PASS\n' "$TASK"

live_base=PASS
for file in zapret2.py watch/zapret2_control.py desync/client.py watch/checks.py net/nft.py apply/applier.py; do
    if ! cmp -s -- "$TREE/src/xgw/$file" "/opt/xgw/lib/xgw/$file"; then
        printf 'LIVE_BASE_MISMATCH=%s\n' "$file"
        live_base=UNVERIFIED
    fi
done
printf 'LIVE_BASE=%s\n' "$live_base"
(
    cd "$TREE"
    env PYTHONPATH=src:tests:. PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        timeout -k 5s 90 "${XGW_TEST_PYTHON:-/usr/bin/python3}" -B -P -m pytest \
        -q -o addopts= -p no:cacheprovider tests/test_selective_https_latency.py tests/test_selective_tls_queue.py \
        tests/test_selective_probe_watch.py tests/test_desync_monitor_queue.py tests/test_desync_route_evidence.py \
        tests/test_daemon.py::test_zapret2_tick_uses_api_and_restores_vpn_after_worker_death \
        tests/test_zapret2.py::test_failure_closes_gate_before_fallback
)
~~~

Контракты из закреплённого дерева включают журнал без записей применения при подтверждённом чтении службы, отсутствие подтверждённого чтения и варианты `attributed`, `unattributed` и `ambiguous` на синтетических данных. Контракт длительности проверяет обрезание интервалов на обеих границах, неполное совпадение и рассогласование часов. Контракт запросов проверяет полное и частичное пересечение, нулевой интервал и неполную запись попыток. В том же наборе четыре сценария `test_request_overlap_cli_replays_stable_and_changed_routes` прогоняют весь CLI на изолированных данных. В стабильном сценарии проверьте ноль записей применения и `overlap_state=not_observed` с причиной `no_attributed_intervals`. В сценарии с перестройкой ожидаются 5 000 мс подтверждённого отсутствия и две попытки с пересечением. Запрос страницы целиком внутри интервала завершился успешно. Запрос CDN пересёк возврат правила и завершился таймаутом TLS в данных теста. В третьем сценарии правило отсутствует на первом чтении, а подтверждённый возврат попадает в интервал запроса CDN. Проверьте `crossing_requests=1`, `intersecting_requests=0` и отсутствие полной пары. В четвёртом сценарии запись возврата опаздывает на 36 мс. Проверьте `attributed_late_log`, `unpaired_removals=0`, `attributed_absence_ms=0`, пустой список точных границ возврата и попадание клиентских попыток в `unmeasured` по `untimed_intervals`. Контракты отклоняют запись за пределом 100 мс, конкурирующую запись, иной следующий отпечаток и отсутствие следующего чтения. Опубликуйте `LATE_LOG_REPLAY=PASS` при прохождении этих контрактов и `OVERLAP_REPLAY=PASS` при прохождении всех четырёх сценариев CLI. При сбое укажите первый расходящийся результат. Контракт границ проверяет подсчёт одной попытки, пересёкшей и исчезновение, и возврат, а сквозной сценарий проверяет исход CDN на границе возврата. Укажите `BOUNDARY_REPLAY=PASS` после прохождения этих контрактов. Для `RECOVERY_PHASES_REPLAY=PASS` проверьте, что в сценарии `paired` учитываются свежие `route_reconcile`, `probe_inbound` и `active`, а старая запись CDN и устаревший снимок подготовки не попадают в сводку. В `late_log` точная пара отсутствует, а `pairs_with_bounds` содержит границы чтений. Для `RECOVERY_BOUNDS_REPLAY=PASS` также проверьте `test_recovery_phases_preserve_late_withdrawal_and_post_series_restoration`: запоздавшее снятие, возврат после серии и свежие фазы связываются в одну пару, метка пробы до достоверной границы снятия отбрасывается. Укажите `FALLBACK_REPLAY=PASS`, если изолированный тест `test_route_observations_link_fresh_fallback_to_its_failed_service_probe` связывает свежий `fallback` со штатной пробой и четыре варианта `test_failure_closes_gate_before_fallback` подтверждают порядок закрытия допуска, снятия маршрута и остановки процесса. Исход штатной пробы в рабочем окне отразите в `SERVICE_PROBE_FALLBACK`.

При расхождении рабочей базы, непрошедших контрактах или недоступной сессии выполните доступную часть A и запишите блокер.

Укажите `LATENCY_TARGETS_REPLAY=PASS`, если контракты `test_split_control_compares_complete_targets_independently` и `test_compare_window_uses_standard_files_and_reports_incomplete_input` проходят. При одиночном таймауте CDN полная серия страницы даёт дельты по p50/p95. Для CDN остаётся `PARTIAL`, для всей пары тоже `PARTIAL`. Отдельно проверяются несовпадение адреса или размеров ответов одной цели и общий сбой сопоставимости расписания.

Укажите `FALLBACK_REQUESTS_REPLAY=PASS`, если тест `test_fallback_cli_links_attempts_to_listener_loss_and_keeps_open_tail_unmeasured` прошёл в обоих вариантах чтения. Подтверждённая потеря даёт интервалы штатной пробы и чтений NFQUEUE, пересечение снятия и попытки после первого отсутствующего чтения. При отказе чтения временная привязка потери остаётся неподтверждённой. Открытый остаток после снятия относится к `unmeasured`, длительность по полным парам в этом сценарии 0 мс.

Укажите `RECOVERY_PROBES_REPLAY=PASS`, если `test_recovery_phases_identify_a_probe_result_retained_across_withdrawal` прошёл в обоих вариантах. Новый результат страницы внутри пары попадает в `service_probes`. Неизменившийся результат CDN попадает в `retained_probes` при свежем снимке до снятия. Вариант с устаревшим снимком до снятия пропускает этот результат.

Укажите `RECOVERY_START_REPLAY=PASS`, если прошли три варианта `test_recovery_phases_keep_pairs_crossing_client_series_start`. Точное снятие до начала измерения попадает в `pairs_with_bounds` с отрицательной меткой, а поздняя запись даёт интервал `straddles_series_start`. Пара, завершившаяся до начала серии, отсутствует в сводке. Длительность и список пересечений по-прежнему относятся к клиентской серии.

Укажите `CLIENT_OUTCOMES_REPLAY=PASS`, если `test_outcome_comparison_counts_all_attempts_including_timeout_and_process_error`, `test_split_control_compares_complete_targets_independently` и CLI `compare-window` прошли. Полное число попыток с неуспешными ответами даёт доли отказов и TLS-таймаутов, а потеря попытки, несовпадение адреса или расписания оставляют соответствующее сравнение частичным. Необходимо проверить изолированные варианты с таймаутом процесса и TLS.

Укажите `EXPOSURE_SCOPE_REPLAY=PASS`, если прошли `test_selective_unpaired_withdrawals_outside_series_keep_measured_exposure` и `test_selective_unpaired_withdrawal_before_start_extends_into_series`. Позднее снятие и раннее снятие с возвратом к началу серии учитываются отдельно. Раннее снятие без наблюдаемого возврата оставляет возможный интервал отсутствия от начала серии.

Укажите `OUTCOME_WINDOWS_REPLAY=PASS`, если прошёл `test_compare_outcome_windows_combines_attempts_and_keeps_target_checks`. Контракт проверяет суммарные попытки, дельты по каждому окну, разный адрес страницы при сопоставимом CDN и отклонение повторно переданного окна.

Укажите `OUTCOME_SPREAD_REPLAY=PASS`, если прошёл `test_compare_outcome_windows_reports_observed_delta_ranges`. В контракте три окна дают разные доли отказов. Проверяются суммарные попытки, общие дельты и наблюдаемый диапазон каждой цели.

Укажите `OUTCOME_PATH_REPLAY=PASS`, если прошёл `test_compare_outcome_windows_keeps_unconfirmed_path_separate`. Контракт проверяет отдельную сводку окна с неподтверждённым путём и отклонение повторного использования одной серии в двух группах.

Укажите `UNCONFIRMED_OUTCOMES_REPLAY=PASS`, если в `test_compare_outcome_windows_keeps_unconfirmed_path_separate` два окна с неподтверждённым путём дают свой диапазон, а статистика подтверждённых окон сохраняется. Контракт также проверяет индивидуальный вывод при одном таком окне и отказ при повторной передаче тех же серий.

Укажите `ABSENCE_BOUNDS_REPLAY=PASS`, если прошёл `test_selective_paired_absence_bounds_use_exact_withdrawal_and_read_brackets`. Тест проверяет сумму точной пары и двух пар с точными снятиями и возвратами в границах чтений.

Укажите `BOUNDED_OVERLAP_REPLAY=PASS`, если прошёл `test_request_overlap_uses_guaranteed_and_possible_brackets`. Тест использует снятие и возврат в границах чтений. Проверяются точные пределы длительности, полное и частичное пересечение гарантированного интервала, попадание только в возможный интервал и запрос вне интервалов.

Укажите `FIRST_BYTE_REPLAY=PASS`, если прошёл `test_compare_outcome_windows_preserves_first_byte_timeout_delta_and_range`. Контракт проверяет дельту ожидания первого байта в отдельном окне и относительно половин контроля, общий результат двух окон и диапазон с нулём для окна без таких таймаутов.

Укажите `RECOVERY_CLOCK_REPLAY=PASS`, если прошли восемь вариантов `test_recovery_phases_preserve_late_withdrawal_and_post_series_restoration`. При сдвиге стенных меток на +0,626 мс границы чтения и окончания по монотонным меткам совпадают с вариантом без сдвига. Для любой пары `after_series` сводка показывает время последнего чтения правила. Приведите также монотонный конец наблюдения, если он присутствует и следует за последним чтением. При свежем `active` сверьте метку фазы и временные границы пробы. Проверьте прежние границы клиентской серии и совместимость со старым журналом.

Укажите `FIRST_BYTE_ATTEMPTS_REPLAY=PASS`, если прошли оба варианта `test_request_overlap_uses_guaranteed_and_possible_brackets` и `test_request_overlap_counts_both_boundary_types_but_only_one_attempt`. Сверьте счётчики `first_byte_timeouts` и строки `first_byte_timeout_attempts`. Для попытки, пересёкшей две границы, ожидается одна строка с группами `overlap`, `withdrawal` и `restoration`. Для возможного пересечения ожидается одна строка с группами `unmeasured` и `bounded_possible`. Строка содержит цель, номер попытки и её начало и конец в миллисекундах от старта серии. При отсутствии таких таймаутов список отсутствует.

Укажите `POST_SERIES_PAIRS_REPLAY=PASS`, если прошёл `test_recovery_phases_keeps_pairs_wholly_after_series_separate`. Проверьте, что при снятии и возврате после конца серии сводка содержит `post_series_pairs` с границами, свежими фазами и сроком наблюдения. Для серии без собственных пар `state=not_observed`, `pairs=[]`, длительность отсутствия 0, список границ клиентских запросов пуст.

Укажите `POST_SERIES_QUEUE_REPLAY=PASS`, если прошли четыре варианта `test_post_series_queue_coverage_checks_the_recovery_bounds`. Непрерывность очереди проверяется от ранней границы снятия до свежего чтения `active` либо до поздней границы возврата при отсутствии подтверждённого `active`. Проверьте неполное покрытие до снятия и до `active`, полное покрытие и отдельный случай без `active`.

Укажите `QUEUE_DURATION_REPLAY=PASS`, если прошли три варианта `test_queue_only_duration_limit_applies_to_the_read_interval`. Сбор с шагом 1 с принимает 330 с и выдаёт 330 чтений при синтетических часах. Запрос 331 с отклоняется. Для шага 50 мс предел 120 с сохраняется.

Укажите `CONTROL_DRIFT_REPLAY=PASS`, если прошёл `test_split_control_reports_drift_independently_of_latency_and_client_outcomes`. Модуль проверяет контроль по каждой цели по полным сериям A1/A2 с совпадающими адресом, интервалом запросов и размерами ответов. Дрейф p50 — абсолютная разница, делённая на больший p50. Порог 35 % включительно даёт `STABLE`, превышение — `DRIFT`, недостаточные данные — `UNCOMPARABLE` с причиной. Сверьте, что сравнение исходов клиента и полный расчёт дельт задержки сохраняют собственные результаты.

Укажите `LATENCY_READINESS_REPLAY=PASS`, если прошёл `test_split_control_reports_drift_independently_of_latency_and_client_outcomes`. Сверьте три случая: полные серии и дрейф CDN, полные серии и стабильный контроль обеих целей, стабильный контроль и неполная серия страницы. Признак готовности по цели требует полных сопоставимых клиентских замеров и стабильного контроля. Признак по всему окну требует выполнения этих условий по обеим целям.

Укажите `PROFILE_LATENCY_REPLAY=PASS`, если прошли варианты `test_compare_window_reports_client_and_profile_latency_acceptance`. Для клиентской задержки нужны готовые данные по обеим целям и подтверждённый контрольный путь. Для вывода о задержке профиля также нужен подтверждённый путь Selective. Проверьте два подтверждённых пути, незакрытый путь Selective, неполные данные, незакрытый контрольный путь и отсутствие записи о пути Selective.

Укажите `COMPARE_COMMANDS_REPLAY=PASS`, если прошли пять вариантов `test_compare_window_reports_client_and_profile_latency_acceptance` для каждой команды и `test_compare_requires_split_control_when_path_verdicts_are_provided`. Команды `compare-window` и `compare --off-after` должны выдавать одинаковые результаты при одинаковых путях и данных. При двух сериях флаги проверки пути отклоняются с указанием требуемого `--off-after`.

Укажите `SNAPSHOT_REASON_REPLAY=PASS`, если прошли пять вариантов `test_profile_path_reports_failed_snapshot_without_host_details`. Снимки нумеруются с единицы. Проверьте отсутствие счётчика правила или очереди, выключенную метку допуска, отсутствующее число байтов и состояние вместо ожидаемого `active`. В выводе должны быть номер снимка и стабильная причина.

Укажите `PRE_SERIES_REPLAY=PASS`, если прошли четыре варианта `test_before_series_cli_checks_the_three_active_snapshots`. Три последовательных снимка `active` с совпадающей идентичностью и доступными полями допуска дают `READY`. При третьем `pending`, обратном порядке меток и изменившейся идентичности команда возвращает код 1 и соответствующий исход.

Укажите `LATENCY_WINDOWS_REPLAY=PASS`, если прошли `test_compare_outcome_windows_combines_attempts_and_keeps_target_checks` и `test_compare_outcome_windows_keeps_unconfirmed_path_separate`. Проверьте числа готовых окон для каждой цели и для обеих сразу, исходы отдельных окон, сохранение прежних дельт отказов и отдельный подсчёт для окон с неподтверждённым путём.

Укажите `LATENCY_SUMMARY_REPLAY=PASS`, если прошли `test_compare_window_uses_standard_files_and_reports_incomplete_input`, `test_compare_window_reports_client_and_profile_latency_acceptance` в обоих режимах и проверка нескольких окон. Сверьте, что в JSON одного окна есть счётчики `latency_readiness` для полных и частичных данных.

Укажите `COLLECT_ADMISSION_REPLAY=PASS`, если прошли три варианта `test_collect_selective_checks_admission_before_starting_https`. Для `READY` команда вызывает сбор с 20 запросами на цель. При третьем `pending` ожидаются код 3 и `BLOCKED_ADMISSION`, при нечитаемых снимках код 2 и `INVALID_SNAPSHOTS`. В обоих случаях вызов клиента отсутствует в контрактном тесте.

### Архивная сверка допуска

Возьмите первые три снимка из рабочего окна [отчёта ThinkCentre](https://github.com/1521572-lang/xgw/blob/49fe19b05e9e22a8722fe8c15af2e37d4e32168d/docs/reports/2026-12-05T184000Z_p1-nfqueue-selective-latency-summary.md). Укажите абсолютный путь к `path.jsonl` в `SAVED_SNAPSHOTS`. Сверьте, что снимки взяты до первого клиентского запроса в этом окне.

~~~bash
head -n 3 -- "$SAVED_SNAPSHOTS" >"$D/archive-pre-series.jsonl"
status=0
env PYTHONPATH="$TREE:$TREE/src" /usr/bin/python3 -B -P -m docs.helpers.selective_tls_queue \
    "$D/archive-pre-series.jsonl" --before-series || status=$?
printf 'PRE_SERIES_EXIT=%s\n' "$status"
~~~

В `ARCHIVE_COLLECT_ADMISSION` укажите `OBSERVED`, если архивный запуск вернул код 1, `SNAPSHOT_UNCONFIRMED`, номер 3 и причину `expected_active`, а контракт сборщика подтвердил остановку до первого запроса при том же исходе проверки. Зафиксируйте, что в исходном окне измерение продолжилось после отказа допуска, и оставьте его данные в группе с неподтверждённым путём. При недоступном архиве укажите `NOT_AVAILABLE`, при расхождении — `UNCONFIRMED`. Фаза выполняется без новых запросов.

## B. Клиентские серии и проверка завершения реконсиляции

1. Сохраните исходные настройки. Возьмите из [ТЗ рабочей пробы](https://github.com/1521572-lang/xgw/blob/187e9549e9a53c243e7cb89749f80279dcb9d7b5/docs/handoff/P1-NFQUEUE-SELECTIVE-LIVE-TLS-THINKCENTRE-2026-12-03.md) процедуру включения и возврата профиля через панель. Назначения — [YouTube Terms](https://www.youtube.com/t/terms) и [Google Video HTTPS](https://redirector.googlevideo.com/generate_204). С утверждённого источника один раз выберите по одному текущему разрешённому IPv4 для каждого имени. Храните адреса приватно и используйте одну пару во всех сериях. Во всех сериях сохраните тот же источник, клиент `curl`, разрешение имён, параметры TLS, настройки профиля и контроля. При отсутствии Linux-клиента с `curl` на согласованном источнике укажите `LATENCY=BLOCKED_SOURCE`.
2. Снимите фоновое чтение и показания правила и ID ядра до и после каждой серии по [ТЗ сверки времени счётчиков](https://github.com/1521572-lang/xgw/blob/8c72ada839bf1982e8aff8b4566128a1395f2720/docs/handoff/P1-NFQUEUE-SELECTIVE-COUNTER-TIMING-THINKCENTRE-2026-12-03.md). A1 и A2 выполняются в свежем `off` с совпадением политики и подтверждённым отсутствием цепочки `zapret2_queue` и слушателя. В A2 дождитесь полного завершения штатного возврата настроек, затем проверьте панель, таблицу `nft -j list table inet xgw_guard` и `no_listener` по чтению ядра. При незавершённом возврате в пределах окна зафиксируйте пропуск A2 и закончите восстановление.
3. Включите `hostfakesplit_md5` через штатную панель. Перед серией подтвердите свежий `active`, совпадение политики, очередь и успех штатной пробы. При недопуске укажите причину. Для подтверждённого активного пути нужны положительные дельты правила и ID ядра при сопоставимом фоне, неизменном владельце и непрерывности очереди. Если сразу после серии читается `pending route_reconcile`, сохраните этот снимок четвёртым и дождитесь штатного возврата в `active` во время чтения очереди. Помощник проверяет дополнительный снимок, отсутствие роста счётчиков после конца серии, совпадение идентичности и непрерывность до восстановления. Сверьте также журнал панели на отсутствие `fallback`. При недоступном подтверждении опубликуйте исход `END_STATE_UNCONFIRMED` и доступные дельты. При изменившихся счётчиках после серии сохраните `COUNTERS_CHANGED_AFTER_SERIES` и исходные границы дельт. В обоих случаях укажите `PATH_HOSTFAKESPLIT_MD5=UNCONFIRMED`.
4. В A1 и A2 по 10 запросов страницы и 10 CDN, в активной серии 20 запросов на цель. Чередуйте цели каждые 7 с. Пределы `curl` 5 с, процесса 6 с. Сохраняйте журналы приватно. Выполните по одной запланированной серии A1, B и A2 в пределах согласованного объёма. При таймауте сохраните первый результат, код и относительный интервал запроса. Для сравнения используйте исходные серии. Для чтения ядра используйте режим 330 с с шагом 1 с. Используйте HTTPS-сборщик именно из закреплённого кандидата. Для совместимого отсчёта времени клиентская серия и наблюдатель читают часы ThinkCentre. Если тот же отсчёт подтвердить нельзя, оставьте `REQUEST_OVERLAP=INCONCLUSIVE_CLOCK` и сохраните остальные доступные результаты. `CLIENT_TREE`, `OUT`, `PAGE_PEER` и `CDN_PEER` указывают на приватное дерево, каталог и утверждённые IPv4, как в фазе B.1.

Запустите наблюдатель применённой конфигурации перед фоновыми снимками. В отчёте укажите время первого чтения относительно старта серии и наличие правила в нём. Запустите чтение NFQUEUE после фоновых снимков по прежнему расписанию. Чтение правила и очереди длится до 330 с с прежним порядком запуска. Границы клиентской серии сохраняются. Ожидание пятого снимка для проверки пути ограничено первыми 300 с чтения очереди.

### Файлы снимков и клиентских серий

Точное чтение сначала проверьте без sudo. Если таблицу ядра или счётчик nft можно прочитать только с повышением прав, подготовьте закрытую копию текущего кандидата и используйте способ запуска и очистки из [ТЗ чтения NFQUEUE](https://github.com/1521572-lang/xgw/blob/2db68578096b4f0ffbb0c00f25c6a0dac97f448f/docs/handoff/P1-NFQUEUE-SELECTIVE-QUEUE-READER-THINKCENTRE-2026-12-03.md). В таком случае вместо первой функции используйте вторую. `TOOLS` относится к закрытой root-копии текущего кандидата. Для каждого профиля укажите `XGW_SELECTED_QUEUE` из его свежего статуса. Для проверки отсутствия слушателя в A2 используйте номер очереди последнего активного профиля.

~~~bash
watch_profile() {
    env PYTHONPATH="$TREE:$TREE/src" timeout -k 3s 335 /usr/bin/python3 -B -P \
        -m docs.helpers.selective_probe_watch --queue "$XGW_SELECTED_QUEUE" "$@"
}
~~~

~~~bash
watch_profile() {
    timeout -k 3s 335 sudo -n /usr/bin/python3 -I -B -c \
        'import sys; sys.path[:0] = [sys.argv[1], sys.argv[1] + "/src"]; del sys.argv[1]; from docs.helpers.selective_probe_watch import main; main()' \
        "$TOOLS" --queue "$XGW_SELECTED_QUEUE" "$@"
}
~~~

В A2 чтение `watch_profile --queue-only --seconds 1` должно показать `no_listener` по успешным снимкам. Перед запуском подтвердите также исчезновение правила и свежий `off`. Для активного профиля четыре независимых снимка добавляются в `path.jsonl` нового приватного каталога. Отчёт по снимкам использует начало и конец из HTTPS-серии. Чтения очереди и данные клиента пишутся отдельно.

~~~bash
umask 077
export PYTHONPATH="$CLIENT_TREE"
collect_control() (
    set -o noclobber
    timeout -k 3s 145 /usr/bin/python3 -B -P -m docs.helpers.selective_https_latency \
        collect --control-half --page-peer "$PAGE_PEER" --cdn-peer "$CDN_PEER" >"$OUT/$1.json"
)

collect_active() (
    set -o noclobber
    local label=$1 detail reader route_reader snapshots series journal_start journal_end profile_snapshot_deadline
    test "$label" = hostfakesplit_md5 || return 2
    detail=$(mktemp -d -- "$D/profile-$label.XXXXXXXX") || return
    snapshots="$detail/path.jsonl"
    series="$OUT/$label.json"
    if [[ -e "$series" ]]; then
        printf '%s SERIES_ALREADY_EXISTS\n' "$label"
        return 2
    fi

    journal_start=$(date +%s)
    env PYTHONPATH="$TREE:$TREE/src" timeout -k 3s 335 /usr/bin/python3 -B -P \
        -m docs.helpers.selective_route_status_watch --seconds 330 --write-fingerprints \
        >"$detail/route.jsonl" 2>"$detail/route.log" &
    route_reader=$!
    watch_profile --once >>"$snapshots" || printf '%s BACKGROUND_BEFORE_MISSING\n' "$label"
    sleep 3
    watch_profile --once >>"$snapshots" || printf '%s BACKGROUND_AFTER_MISSING\n' "$label"
    profile_snapshot_deadline=$((SECONDS + 300))
    watch_profile --queue-only --queue-interval-ms 1000 --seconds 330 \
        >"$detail/queue.jsonl" 2>"$detail/queue.log" &
    reader=$!
    sleep 2
    watch_profile --once >>"$snapshots" || printf '%s SERIES_BEFORE_MISSING\n' "$label"
    local collection_status=0
    timeout -k 3s 290 /usr/bin/python3 -B -P -m docs.helpers.selective_https_latency \
        collect-selective "$snapshots" --page-peer "$PAGE_PEER" --cdn-peer "$CDN_PEER" \
        >"$detail/client-collection.json" || collection_status=$?
    if (( collection_status == 3 )); then
        cat -- "$detail/client-collection.json"
        printf '%s PRE_SERIES=BLOCKED_SNAPSHOT\n' "$label"
        return 3
    fi
    if (( collection_status != 0 )); then
        printf '%s SERIES_COLLECTION=INCOMPLETE\n' "$label"
        return 4
    fi
    cat -- "$detail/client-collection.json" >"$series" || return 4
    printf '%s PRE_SERIES=READY\n' "$label"
    if watch_profile --once >"$detail/after.json"; then
        cat -- "$detail/after.json" >>"$snapshots"
        if /usr/bin/python3 -c 'import json,sys; row=json.load(sys.stdin); sys.exit(not (row.get("state") == "pending" and row.get("reason") == "route_reconcile"))' <"$detail/after.json"; then
            while (( SECONDS < profile_snapshot_deadline )) && kill -0 "$reader" 2>/dev/null; do
                sleep 1
                followup=$(watch_profile --once) || break
                if printf '%s\n' "$followup" |
                    /usr/bin/python3 -c 'import json,sys; sys.exit(json.load(sys.stdin).get("state") != "active")'; then
                    printf '%s\n' "$followup" >>"$snapshots"
                    break
                fi
            done
        fi
    else
        printf '%s SERIES_AFTER_MISSING\n' "$label"
    fi
    wait "$reader" || printf '%s QUEUE_COLLECTION=INCOMPLETE\n' "$label"
    wait "$route_reader" || printf '%s ROUTE_COLLECTION=INCOMPLETE\n' "$label"
    env PYTHONPATH="$TREE:$TREE/src" /usr/bin/python3 -B -P -m docs.helpers.selective_tls_queue \
        "$detail/route.jsonl" --route-observations --series "$series" ||
        printf '%s ROUTE_READ_INCOMPLETE\n' "$label"
    journal_end=$(($(date +%s) + 1))
    if (ulimit -f 2048; timeout -k 2s 15 sudo -n /usr/bin/journalctl --quiet --no-pager \
        --boot --since="@$journal_start" --until="@$journal_end" --lines=5000 --output=json \
        --output-fields=MESSAGE,_BOOT_ID,_SYSTEMD_UNIT,_UID \
        _SYSTEMD_UNIT=xgw.service _UID=0) \
        >"$detail/writes.jsonl" 2>"$detail/writes.log"; then
        attribution() {
            env PYTHONPATH="$TREE:$TREE/src" /usr/bin/python3 -B -P \
                -m docs.helpers.xray_config_writes \
                --rule-observations "$detail/route.jsonl" --service-journal \
                --boot-id "$(cat /proc/sys/kernel/random/boot_id)" "$@" <"$detail/writes.jsonl"
        }
        if ! attribution --series "$series" --queue-journal "$detail/queue.jsonl"; then
            printf 'SERIES_EXPOSURE=INCONCLUSIVE\n'
            attribution || printf 'WRITE_ATTRIBUTION=INCONCLUSIVE\n'
        fi
    else
        printf 'WRITE_ATTRIBUTION=BLOCKED_READ\n'
    fi
    env PYTHONPATH="$TREE:$TREE/src" /usr/bin/python3 -B -P -m docs.helpers.selective_tls_queue \
        "$snapshots" --profile-path --series "$series" --queue-journal "$detail/queue.jsonl" ||
        printf '%s PROFILE_PATH=UNCONFIRMED\n' "$label"
    env PYTHONPATH="$TREE:$TREE/src" /usr/bin/python3 -B -P -m docs.helpers.selective_tls_queue \
        "$detail/queue.jsonl" --continuity --series "$series" ||
        printf '%s QUEUE_CONTINUITY=UNCONFIRMED\n' "$label"
)
# В подтверждённом off
collect_control off-before
# Только после допуска профиля
active_status=0
collect_active hostfakesplit_md5 || active_status=$?
case $active_status in
    3) printf 'ACTIVE_SERIES=NOT_RUN\n' ;;
    0) ;;
    *) printf 'ACTIVE_SERIES=INCOMPLETE\n' ;;
esac
# После штатного возврата и проверки снятия защиты
collect_control off-after
~~~

Перед сравнением задайте `XGW_PATH_OFF_VERDICT` по наблюдениям A1/A2 (значения `CONFIRMED_NO_PATH` или `UNCONFIRMED`) и `XGW_PATH_SELECTIVE_VERDICT` по счётчикам, очереди, снимкам и наблюдателю правила (значения `PASS` или `UNCONFIRMED`). Метки должны относиться к тем же трём сериям. Выполняйте сравнение, если активная серия запущена и доступны все три файла.

~~~bash
if [[ -f "$OUT/hostfakesplit_md5.json" ]]; then
    /usr/bin/python3 -B -P -m docs.helpers.selective_https_latency \
        compare-window "$OUT" \
        --path-off "$XGW_PATH_OFF_VERDICT" --path-selective "$XGW_PATH_SELECTIVE_VERDICT" |
        tee "$D/client-compare.json"
fi
~~~

Для активной серии используйте команду `collect-selective` и сохраните её код возврата. Укажите `COLLECT_ADMISSION_LIVE=READY`, если в файле активной серии есть `pre_series.result=READY`, или `BLOCKED`, если команда вернула код 3 и активная серия не создана. При ошибке чтения снимков укажите `UNCONFIRMED`, при пропуске окна — `NOT_RUN`. Опубликуйте также исход `PRE_SERIES`. При `BLOCKED_SNAPSHOT` укажите номер и причину при наличии, выполните штатный возврат профиля и укажите `WINDOW=BLOCKED_ADMISSION`. Активную серию и сравнение задержки в таком случае пропустите. Перед закрытием временного каталога дождитесь завершения фоновых чтений в пределах их штатных таймаутов. Для завершённой серии приведите результат проверки снимков и раздельные дельты фона и серии. `COUNTERS_OBSERVED` подтверждает сопоставимость снимков. Для `PATH_*=PASS` нужны положительные дельты правила и ID ядра в серии при сопоставимом фоне, сохранённый слушатель и активное состояние. При пропуске или смене идентичности используйте статус помощника и отмечайте путь как неподтверждённый. При `SNAPSHOT_UNCONFIRMED` приведите `snapshot` и `reason`, а также время соответствующего снимка относительно старта серии, если оно доступно. При отказе допуска укажите `BLOCKED_ADMISSION`.

5. Для каждой серии опубликуйте попытки, успехи, ошибки, объёмы, p50/p95 и разбивку по фазам. В активной серии публикуйте исход наблюдателя клиентского правила и число снимков. Если получено `ROUTE_RULE_ABSENT_AT_SAMPLE`, укажите относительное время и оставьте `PATH_HOSTFAKESPLIT_MD5=UNCONFIRMED` для всей серии. `ROUTE_PRESENT_AT_SAMPLES` подтверждает только сделанные чтения; его учитывайте вместе с непрерывностью очереди и счётчиками. `ROUTE_READ_INCOMPLETE` укажите отдельно с причиной. При естественной реконсиляции сопоставьте момент отсутствия правила с границей серии. Режимы меняются только для контрольных серий и штатного возврата настроек. Опубликуйте временную границу четвёртого снимка, состояние, итог анализа и, если получен пятый снимок, задержку подтверждения и покрытие очередью. При `active` в четвёртом снимке отметьте `RECONCILE=NOT_OBSERVED`. При естественном возврате покажите отдельно сохранённые дельты серии и результат пятого снимка. Сравнение профилей в этом прогоне `NOT_RUN`. Для `LATENCY_TARGETS` приведите по каждой цели `result`, причину частичного исхода и, при полной сопоставимой серии, p50/p95 и `delta_ms` из `target_comparisons`. При одинаковом составе ответов A1 и A2 приложите `control_drift_ms` (A2 минус A1) и дельты B к каждой контрольной половине из `delta_by_control_ms`. Отдельно укажите оценку сопоставимости контрольных половин и итог проверки путей. Дельты описывают клиентское измерение. Для `CLIENT_OUTCOMES` приведите по каждой цели `result`, число попыток, все отказы и TLS-таймауты по сериям, `delta_pp` (активная серия минус объединённый контроль) и `delta_by_control_pp` из `outcome_comparisons`. Дельты выражены в процентных пунктах. Укажите дельту `first_byte_timeout` и число таких таймаутов в каждой серии при наличии. Перенесите в отчёт фактические счётчики попыток A1/B/A2 из JSON каждой цели. Укажите `OBSERVED` при сопоставимости обеих целей, `PARTIAL` при недостаточных или несопоставимых данных и `NOT_RUN` при пропуске рабочего окна. Укажите исход проверки пути. Небольшая выборка описывает конкретное окно. Для вывода о режиме используйте подтверждённые пути и сопоставимые контроли. Если окно недоступно, укажите `LATENCY_TARGETS=NOT_RUN` и сохраните пересчёт предыдущего окна, если он доступен. Для `CONTROL_DRIFT` приведите по каждой цели p50 обеих половин, `p50_drift_pct`, `result` и общий `control_comparable`. При общем `false` укажите цель и причину. Используйте порог из сводки. Для `LATENCY_READINESS` приведите `client_latency_ready_by_target` и `client_latency_ready` с условиями, которые не выполнены. Для `LATENCY_SUMMARY_LIVE` прочитайте готовые поля `latency_readiness` и `latency_acceptance` из `client-compare.json`. Укажите `OBSERVED`, если файл получен одним штатным запуском сравнения, `RECOVERED`, если потребовался пересчёт из тех же серий, `UNCONFIRMED` при недоступном выводе и `NOT_RUN`, если активную серию пропустили. Для `LATENCY` и `PROFILE_LATENCY` приведите исходы `latency_acceptance.client` и `latency_acceptance.profile` и причины из `blockers`. Сверьте их с исходами проверки пути из того же окна.

   Сбор читает ограниченную по времени выборку журнала службы. Укажите число `service_rows` и число `writes` между первым и последним чтениями конфигурации. `writes=0` при наличии `service_rows` означает отсутствие записей применения в этом интервале. Без доверенных записей службы в этом же интервале укажите `inconclusive/journal_coverage_unverified`. При лимите строк используйте `inconclusive/journal_limit`. Зафиксируйте ошибки чтения отдельно.

   По каждому исчезновению и восстановлению правила опубликуйте границы наблюдения, а для `attributed` также относительное время записи, `source` и `method`. Метки помощника даны в миллисекундах от первого чтения наблюдателя. Метки `ROUTE_OBSERVATION` отсчитываются от начала HTTPS-серии. Обычное совпадение требует, чтобы последняя запись между двумя чтениями однозначно совпала с отпечатком текущей конфигурации. При пустом интервале до чтения кандидат ищет одну доверенную запись в пределах 100 мс после чтения. Для `attributed_late_log` запись должна предшествовать следующему чтению, оба чтения должны видеть одинаковый отпечаток и состояние, а других записей до следующего чтения быть не должно. Укажите `LATE_LOG_LIVE=OBSERVED` с источником, методом, границами чтений и `log_delay_ms` при таком совпадении. В полной серии без совпадений укажите `NOT_OBSERVED`, при неполном чтении `UNCONFIRMED`, при отсутствии окна `NOT_RUN`. Отдельно укажите `unattributed`, `ambiguous`, `no_rule_changes`, `inconclusive` с причиной или `BLOCKED_READ`. При недоступном чтении журнала сохраните остальные результаты. Привязка устанавливает источник совпавшей записи. Сбои TLS и их время оцениваются по клиентскому измерению. Наблюдайте штатные изменения конфигурации. Исходные журналы, отпечатки и идентификатор загрузки храните приватно.

   Для `SERVICE_PROBE_FALLBACK` используйте объект `fallback` в сводке `ROUTE_OBSERVATION`. При штатном отказе пробы приведите причину, фазу и вид ошибки, начало и конец штатной пробы с учётом возможного повтора, время первого свежего снимка `fallback`, время совпавшей записи снятия `zapret2_route/api` и границы потери слушателя по последнему положительному и первому отсутствующему чтениям. Сопоставьте доступные метки с клиентскими попытками и укажите неизвестные поля. Метки штатной пробы даны от начала активной серии. Укажите `NOT_OBSERVED`, если в полной серии такой отказ не зафиксирован. При неполном чтении укажите `UNCONFIRMED`, при отсутствии рабочего окна используйте `NOT_RUN`. Для этого задания наблюдайте естественное состояние службы.

   Для `FALLBACK_REQUESTS` используйте `fallback_requests` в сводке атрибуции. При `OBSERVED` приведите время штатной пробы, метку снятия, последнее положительное и первое отсутствующее чтение NFQUEUE, первый свежий снимок `fallback` и результаты попыток в четырёх списках. Один запрос может войти в несколько списков. `listener_loss_overlap` означает пересечение интервала между чтениями. `after_first_absent_read` отмечает начало запроса после первого отсутствующего чтения выбранной очереди. Эти метки сами по себе не подтверждают маршрут или причину клиентского исхода. При отсутствии события используйте `NOT_OBSERVED`, при неполном свидетельстве `UNCONFIRMED` с причиной, при пропуске рабочего окна `NOT_RUN`.

   Для `RECOVERY_PHASES` используйте `recovery_phases` из штатной сводки. Для каждой пары приведите точные метки из `pairs` либо границы чтений из `pairs_with_bounds`. Для пары из `pairs_with_bounds` приведите `withdrawal_window`, если поле присутствует. Снятие до начала серии отмечается `before_series`, границы чтений по разные стороны старта — `straddles_series_start`. Отрицательные метки показывают время до начала серии. Также зафиксируйте `restoration_window`: `within_series`, `after_series` или `straddles_series_end`. Укажите первые свежие `route_reconcile`, `probe_inbound`, `nfqueue` и `active` при наличии и время успешных штатных проб, целиком попавших между поздней границей снятия и ранней границей возврата. Метки состояний относятся к чтениям, время пробы включает возможный повтор. Для `RECOVERY_PROBES` приведите по каждой измеренной паре свежие `service_probes` и результаты `retained_probes`. Последние сопоставляют одинаковые метки завершившейся пробы в свежих снимках `active` до снятия и после возврата. Укажите источник снятия и возврата из `changes`. Для `POST_SERIES_PAIRS` приведите отдельные пары из `post_series_pairs` с границами, фазами и последним чтением правила. Укажите `queue_coverage.result`, `from_ms`, `through_ms` и `last_listener_ms`, если есть чтения. Отдельно укажите число чтений и последнюю метку очереди относительно старта серии. Для `QUEUE_DURATION_LIVE=OBSERVED` подтвердите, что чтение с шагом 1 с продолжалось после +300 000 мс, а клиентские попытки и первые четыре снимка сохранили прежний порядок. При прерывании чтения используйте `PARTIAL`, без окна — `NOT_RUN`. Метки даны от начала клиентской серии. При `CONTINUOUS` сверьте наличие свежего `active` либо укажите, что подтверждена очередь до поздней границы возврата. При отсутствии данных очереди укажите причину. Отметьте `OBSERVED` при наличии пары, `NOT_OBSERVED` при полном ряде без такой пары, `UNCONFIRMED` при неполном чтении или неустановленной атрибуции и `NOT_RUN` при пропуске окна. Для `RECOVERY_COVERAGE` опубликуйте все фазы каждой пары `after_series`, границы возврата, `last_rule_sample_ms` и `observer_end_ms`. Если в четвёртом снимке было `pending route_reconcile`, укажите начало и конец этого снимка и пятого `active` относительно старта серии. Укажите `OBSERVED` при совпадении порядка событий, наличии свежего чтения `active` с правилом к концу пятого снимка и непрерывности очереди до него. Если подтверждена только часть цепочки, укажите `UNCONFIRMED` и перечислите подтверждённые метки. Для полного ряда без возврата после серии укажите `NOT_OBSERVED`, без рабочего окна — `NOT_RUN`. Отметьте, если результат пробы отсутствует в снимках, и сохраните итог `RECOVERY_PHASES`. При пропуске рабочего окна укажите `RECOVERY_PROBES=NOT_RUN`. Длительность и пересечения клиентской серии считайте по `SERIES_EXPOSURE` в её исходных границах. При наличии пары укажите `OBSERVED` и перечислите пробелы. Для полного ряда без пары используйте `NOT_OBSERVED`, при расхождении часов или неполном чтении `UNCONFIRMED`, при отсутствии окна `NOT_RUN`.

   Для `SERIES_EXPOSURE` приведите `series_ms`, интервал каждой пары в пределах серии и сумму `attributed_absence_ms`. Укажите долю от длительности серии, `unpaired_removals` для изменений с возможным пересечением серии и `unpaired_removals_outside_series` для событий вне неё. Отсутствие второго поля соответствует нулю. Доля учитывает пары с измеренными метками исчезновения и возврата. При наличии `paired_absence_bounds_ms` приведите его `min` и `max` отдельно от точной величины. Поле учитывает атрибутированные пары с границами чтений и точные пары. При наличии `bounded_intervals` приведите возможный и гарантированный интервалы. В `request_overlap.bounded_groups` укажите числа попыток, успехов, TLS-таймаутов и таймаутов ожидания первого байта по каждой цели для `inside`, `overlap` и `possible`. Последняя категория включает пересечения только возможного интервала. Для привязанных пар с запоздавшей записью и остатка после снятия без возврата приведите возможные интервалы из `untimed_intervals` и число попыток `unmeasured`. Метка `logged_ms` показывает время журнальной записи, для вывода о времени фактического изменения используйте границы чтений. При отсутствии пары или `absent_at_first_read=true` укажите границу наблюдения и открытый остаток. Если серия неполна по временны́м границам или часы расходятся, укажите `inconclusive/series_alignment`. Сверьте, возникли ли снова `daemon_rebuild/api` и `zapret2_route/api`. Используйте естественные перестройки и сопоставляйте таймауты HTTPS с измеренными интервалами отдельно.

   Для `REQUEST_OVERLAP` опубликуйте по цели число попыток, успешных ответов и таймаутов TLS внутри измеренного интервала (`inside`), с частичным пересечением (`overlap`), вне измеренных интервалов (`outside`) и для нулевой длительности после округления (`unmeasured`). В отчёте укажите число измеренных пар, границы покрытия и исчезновения без совпавшей пары. Совпадение по времени характеризует HTTPS-запрос в этом окне. Подтверждение маршрута оценивайте по отдельным критериям пути и непрерывности очереди. Публикуйте `overlap_state`, `intersecting_requests` и причину из `overlap_reason`, если помощник её вернул. Для `not_observed` отметьте фазу `NOT_OBSERVED` и приведите доступные счётчики. При неполной временной шкале укажите статус и причину помощника. Отдельно приведите `first_byte_timeouts` по цели для обычных групп, интервалов с границами и пересечений границ. При отсутствии поля используйте ноль. Сверьте `first_byte_timeout_attempts` с журналом клиента. Для каждой строки приведите цель, номер попытки, относительный интервал и все группы. При отсутствии строк укажите, были ли таймауты первого байта и доступна ли атрибуция.

   Для `REQUEST_BOUNDARIES` приведите значения `boundary_crossings.withdrawal` и `boundary_crossings.restoration` по обеим целям. Граница должна лежать между началом и концом запроса. Запрос, пересёкший обе границы, входит в обе сводки и учитывается один раз в `crossing_requests`. Приведите `crossing_requests` и относительные метки подтверждённых границ. При открытом начале учитывайте подтверждённый возврат в сводке границ. Группы `inside` и `overlap` считают пересечения измеренных интервалов. Попадания только в возможный интервал по чтениям относятся к `unmeasured`. `intersecting_requests` может быть нулём при пересечении одиночного возврата. При отсутствии пересечений отметьте `NOT_OBSERVED` для соответствующей границы. Сопоставляйте штатные перестройки в пределах согласованного расписания. Если расстояние до границы укладывается в неопределённость привязки часов или округления, сообщите номинальное пересечение и обе метки без утверждения о порядке событий. Дельты p50/p95 отражают время клиента по всей серии. Для утверждения о пути через Selective требуется подтверждение `PATH_HOSTFAKESPLIT_MD5`.

   Отдельно укажите изменение набора активных служб, если наблюдалось за окном. Подтверждённую штатную смену поколения sing-box отметьте в `HOST_FIELDS` и приведите относительное время из журнала.

6. Верните режим, профиль, домены и прежние пробы при любом исходе. Проверьте свежую панель, штатный контрольный HTTPS и поля служб. Замеры относятся ко времени ответа клиента. Время обработки пакетов в ядре отдельно не измеряется.

## Отчёт

При любом исходе опубликуйте один Markdown `docs/reports/<UTC>_p1-nfqueue-selective-collect-admission.md` в `docs/thinkcentre-updates`. Запишите ID, SHA ТЗ, кандидата `50d9f91b24d4c885d418bfcb6f837adc57b8826d`, родителя `0a3f5bc342ab22991b066364ca70bc2c82582e12`, установленной базы `eff172623763099b25565eb1affedb802134ffea`, SHA-256 бандла и ОС. Приведите исходы `PIN`, `LIVE_BASE`, `CONTRACTS`, `OVERLAP_REPLAY`, `BOUNDARY_REPLAY`, `FALLBACK_REPLAY`, `LATE_LOG_REPLAY`, `RECOVERY_PHASES_REPLAY`, `RECOVERY_BOUNDS_REPLAY`, `RECOVERY_PROBES_REPLAY`, `RECOVERY_START_REPLAY`, `CLIENT_OUTCOMES_REPLAY`, `EXPOSURE_SCOPE_REPLAY`, `OUTCOME_WINDOWS_REPLAY`, `OUTCOME_SPREAD_REPLAY`, `OUTCOME_PATH_REPLAY`, `UNCONFIRMED_OUTCOMES_REPLAY`, `ABSENCE_BOUNDS_REPLAY`, `BOUNDED_OVERLAP_REPLAY`, `FIRST_BYTE_REPLAY`, `RECOVERY_CLOCK_REPLAY`, `FIRST_BYTE_ATTEMPTS_REPLAY`, `POST_SERIES_PAIRS_REPLAY`, `POST_SERIES_QUEUE_REPLAY`, `QUEUE_DURATION_REPLAY`, `CONTROL_DRIFT_REPLAY`, `LATENCY_READINESS_REPLAY`, `PROFILE_LATENCY_REPLAY`, `COMPARE_COMMANDS_REPLAY`, `SNAPSHOT_REASON_REPLAY`, `PRE_SERIES_REPLAY`, `LATENCY_WINDOWS_REPLAY`, `LATENCY_SUMMARY_REPLAY`, `COLLECT_ADMISSION_REPLAY`, `LATENCY_TARGETS_REPLAY`, `FALLBACK_REQUESTS_REPLAY`, `ARCHIVE_COLLECT_ADMISSION`, `WINDOW`, `PRE_SERIES`, `COLLECT_ADMISSION_LIVE`, `PATH_OFF`, `PATH_HOSTFAKESPLIT_MD5`, `QUEUE_READER`, `QUEUE_DURATION_LIVE`, `QUEUE_CONTINUITY`, `ROUTE_OBSERVATION`, `SERVICE_PROBE_FALLBACK`, `FALLBACK_REQUESTS`, `WRITE_ATTRIBUTION`, `LATE_LOG_LIVE`, `RECOVERY_PHASES`, `RECOVERY_PROBES`, `RECOVERY_COVERAGE`, `POST_SERIES_PAIRS`, `SERIES_EXPOSURE`, `REQUEST_OVERLAP`, `REQUEST_BOUNDARIES`, `RECONCILE`, `CONTROL_DRIFT`, `LATENCY_READINESS`, `LATENCY_SUMMARY_LIVE`, `LATENCY`, `PROFILE_LATENCY`, `LATENCY_TARGETS`, `CLIENT_OUTCOMES`, `COMPARE_PROFILES`, `PROFILE_RESTORE` и `HOST_FIELDS`. Публикуйте обезличенные метрики. Перед публикацией исключите адреса и префиксы интерфейсов, имена локальных интерфейсов, идентификаторы владельцев, ключи политик, сырые JSONL и параметры сессии.
