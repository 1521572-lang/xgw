# ThinkCentre · стенд разделения выходов Xray в Engine

ThinkCentre принял учёт профилей FreePool на кандидате `9635ea1dfb738825a017b20ed6ae199c2912358b`. Прошли 360 контрактов с 15 ожидаемыми пропусками, обе серии `KERNEL_UID` прошли. Новый кандидат испытывает на синтетических сокетах двух выходов одного UID раздельные счётчики и возврат к штатной метке перед отправкой. [Отчёт о профилях FreePool](https://github.com/1521572-lang/xgw/blob/e1fdde7a5b418e03b0232242480a97411f270f0c/docs/reports/2026-12-01T143201Z_p0-nfq-engine-freepool-assignments.md)

| Поле | Закрепление |
| --- | --- |
| Кандидат | `a5bab918b3b812b9952babfc194bc509ee559ed4` |
| Родитель | `9635ea1dfb738825a017b20ed6ae199c2912358b` |
| База бандла | `ef0ef9da5ce458479697fcce419c212f8d4854b0` |
| Ref | `refs/heads/test/nfq-engine-outbound-lab-20261201` |
| SHA-256 бандла | `2e4fb7ddd2523fdfa5dddff841de51d60cf968dd33c697d98ac18a7a631fc8d5` |

[Бандл кандидата](artifacts/xgw-nfq-engine-outbound-lab.bundle)

DeepSeek Harness выполняет задание на ThinkCentre с Ubuntu 24.04 LTS. Контракты идут от обычной учётной записи в приватном префиксе с подставным системным слоем. Проверка счётчиков выполняется в отдельных сетевом и PID-пространствах. Рабочие службы используются только для контрольного чтения.

1. Закрепи коммит `docs/thinkcentre-updates`, из которого берёшь ТЗ и бандл. В приватном клоне проверь SHA-256, `git bundle verify`, указанный ref, полные SHA кандидата и родителя. Извлеки полное дерево кандидата через `git archive`. Укажи `PIN`.
2. Приватно прочитай `ActiveState`, `SubState`, `InvocationID`, `ExecMainStartTimestampMonotonic` и `NRestarts` для `xgw`, `xgw-xray`, sing-box в действующем слоте и для загруженных служб NFQUEUE до и после. Опубликуй `HOST_FIELDS=MATCH`, `DIFFER` или `UNAVAILABLE` и причину, если чтение неполное.
3. Задай `TREE` абсолютным путём к извлечённому дереву, `D` абсолютным путём к новому приватному каталогу с правами 0700. Для отдельного окружения pytest задай `XGW_TEST_PYTHON` абсолютным путём к его Python. Запусти группы командой ниже.

~~~bash
(
set -eu
umask 077
cd "$TREE"
test_python=${XGW_TEST_PYTHON:-/usr/bin/python3}
failures=0

run_phase() {
    label=$1
    shift
    phase=$(mktemp -d "$D/$label.XXXXXXXX")
    mkdir "$phase/home" "$phase/tmp" "$phase/run"
    rc=0
    env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin LANG=C.UTF-8 HOME="$phase/home" TMPDIR="$phase/tmp" \
        XDG_RUNTIME_DIR="$phase/run" XGW_ROOT="$phase/xgw" PYTHONPATH=.:src:tests \
        PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 timeout -k 5s 8m "$test_python" -B -P -m pytest \
        -o addopts= -p no:cacheprovider -q -rs --tb=short \
        --basetemp "$phase/pytest" --junitxml="$phase/results.xml" "$@" \
        >"$phase/pytest.log" 2>&1 || rc=$?
    printf '%s_RC=%s\n' "$label" "$rc"
    if [ "$rc" -ne 0 ]; then failures=1; fi
}

run_phase ENGINE tests/test_nfqws2.py tests/test_desync_worker.py tests/test_desync_standalone.py
run_phase CAPTURE tests/test_net.py tests/test_nft.py
run_phase STATUS_AND_RELEASE tests/test_zapret2_panel.py tests/test_build_release.py
run_phase DAEMON_SELECTION \
    tests/test_daemon.py::test_nfqws2_uses_applied_engine_profiles_including_freepool \
    tests/test_daemon.py::test_nfqws2_survives_reload_and_closes_on_shutdown
exit "$failures"
)
~~~

- `ENGINE` повторяет контракты допуска по UID штатного Xray и метке обхода, защиты от повторного захвата, конфликта и пустого набора. Приведи исходы обоих целевых тестов `test_nfqueue_is_bounded_fail_open_and_loop_free` и `test_missing_dedicated_xray_identity_keeps_worker_and_queue_off`.
- `CAPTURE` проверяет, что при одном профиле на выходе FreePool очередь появляется, при другом профиле на выходе участника очередь приостанавливается, а после их согласования возвращается. Проверь `test_capture_reconciles_engine_queue_with_applied_server_profiles`. В его контрольных фазах сохраняются TPROXY и независимый барьер.
- `STATUS_AND_RELEASE` проверяет пояснение, если отдельная учётная запись Xray отсутствует, и контракты поставки.
- `DAEMON_SELECTION` проверяет получение профилей из применённых выходов участника и FreePool, исключение служебных тегов, приоритет Selective и передачу контекста при reload. Укажи результат обоих тестов.

Для каждой группы укажи код выхода, число пройденных тестов и причины пропусков по JUnit. Ожидаемые числа — 59 для `ENGINE`, 203 для `CAPTURE` от обычной учётной записи, 96 для `STATUS_AND_RELEASE` и 2 для `DAEMON_SELECTION`. В `CAPTURE` 15 проверок nft требуют root. `PATH` уже включает `/usr/sbin`, где в предыдущем прогоне обнаружен `dnsmasq`. Если отдельная фаза недоступна, опубликуй её исход и запусти доступные фазы.

4. После контрактов выполни фазу `KERNEL_OUTBOUND` на том же закреплённом дереве. Обе серии используют отдельные сетевое и PID-пространства, отдельного синтетического получателя и соединения только через локальную пару veth. Проверка требует точного разрешения sudo для команды ниже. При недоступности укажи `BLOCKED_ACCESS` или `BLOCKED_DEPENDENCY` с фазой и обезличенной причиной. Выполнять её в пространстве рабочей сети нельзя.

~~~bash
(
set -eu
umask 077
cp "$TREE/docs/helpers/audit_kernel_lab.py" "$TREE/audit_kernel_lab.py"
host_net=$(stat -Lc '%i' /proc/self/ns/net)
acct_file=/proc/sys/net/netfilter/nf_conntrack_acct
before=$(cat "$acct_file")
failed=0
for attempt in 1 2; do
    rc=0
    sudo -n /usr/bin/timeout -k 5s 45s /usr/bin/unshare --net --mount --pid --fork \
        --kill-child=KILL --mount-proc /usr/bin/python3 -IB "$TREE/audit_kernel_lab.py" \
        engine-outbound "$host_net" >"$D/kernel-$attempt.jsonl" 2>"$D/kernel-$attempt.err" || rc=$?
    printf 'KERNEL_OUTBOUND_%d_RC=%s\n' "$attempt" "$rc"
    if [ "$rc" -ne 0 ]; then failed=1; fi
done
if [ "$(cat "$acct_file")" = "$before" ]; then
    printf 'HOST_ACCOUNTING=MATCH\n'
else
    printf 'HOST_ACCOUNTING=DIFFER\n'
    failed=1
fi
exit "$failed"
)
~~~

Для `KERNEL_OUTBOUND=PASS` обе серии завершились кодом 0. В каждой доставлено 28 проб IPv4/IPv6 TCP/UDP. В начальной фазе выходы A и B увеличивают только свои счётчики. После смены метки A он попадает в ту же свою очередь, а B сохраняет маршрут и соответствие своей очереди. Обычный выход и выход со старой меткой дают ноль по обоим счётчикам. У всех проб положительная дельта `normal_route` на конечном интерфейсе. Укажи результат по семейству, протоколу и фазе и число доставленных проб. При расхождении отметь `FAIL` и укажи контроль. `HOST_ACCOUNTING=MATCH` и `HOST_FIELDS=MATCH` обязательны для полного результата. Стенд использует синтетические сокеты, пустые очереди и временные правила. Подключение подтверждённого способа к генератору Xray и рабочему Engine остаётся отдельной фазой.

При любом исходе опубликуй один обезличенный Markdown `docs/reports/<UTC>_p0-nfq-engine-outbound-lab.md` в `docs/thinkcentre-updates`. Укажи полный SHA ТЗ и кандидата, SHA-256 бандла, `PIN`, исходы `ENGINE`, `CAPTURE`, `STATUS_AND_RELEASE`, `DAEMON_SELECTION`, `KERNEL_OUTBOUND`, `HOST_FIELDS` и `HOST_ACCOUNTING`. Приватные файлы, JUnit и журналы остаются у исполнителя.

Для автоматической очереди требуется зарегистрировать на ThinkCentre рецептуру с группами `ENGINE`, `CAPTURE`, `STATUS_AND_RELEASE`, `DAEMON_SELECTION` и фазой `KERNEL_OUTBOUND` для изолированного сетевого стенда. Настоящее ТЗ запускается вручную, один Markdown допустим для отчёта.
