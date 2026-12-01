# ThinkCentre · счётчики очереди Engine по UID

ThinkCentre принял ограничение очереди по UID Xray и метке обхода на кандидате `6cf0557a3e65438b30afddc0bdb7308db651e4dd`. Прошли 357 тестов, 16 штатно пропущены, `HOST_FIELDS=MATCH`. Новый кандидат добавляет проверку счётчиков реального ядра для трёх синтетических отправителей. [Отчёт о допуске Xray](https://github.com/1521572-lang/xgw/blob/e43e7359f7e4b0e0b7763052efed366bd2b9ed00/docs/reports/2026-12-01T132255Z_p0-nfq-engine-xray-identity.md)

| Поле | Закрепление |
| --- | --- |
| Кандидат | `7fb8187eed0d7693ff8a98cbd6c3db101a48e924` |
| Родитель | `6cf0557a3e65438b30afddc0bdb7308db651e4dd` |
| База бандла | `ef0ef9da5ce458479697fcce419c212f8d4854b0` |
| Ref | `refs/heads/test/nfq-engine-kernel-uid-20261201` |
| SHA-256 бандла | `670a630c6246ea9394eb543d09738d32dbaa0141510dca696e0a83454f487cbc` |

[Бандл кандидата](artifacts/xgw-nfq-engine-kernel-uid.bundle)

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
    env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$phase/home" TMPDIR="$phase/tmp" \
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
exit "$failures"
)
~~~

- `ENGINE` повторяет контракты допуска по UID штатного Xray и метке обхода, защиты от повторного захвата, конфликта и пустого набора. Приведи исходы обоих целевых тестов `test_nfqueue_is_bounded_fail_open_and_loop_free` и `test_missing_dedicated_xray_identity_keeps_worker_and_queue_off`.
- `CAPTURE` проверяет независимый барьер, IPv4/IPv6, TPROXY/TUN и применение правил на подставном ядре. Проверки реальных счётчиков и разделение выходов внутри Xray остаются открытой частью XGW-103.
- `STATUS_AND_RELEASE` проверяет пояснение, если отдельная учётная запись Xray отсутствует, и контракты поставки.

Для каждой группы укажи код выхода, число пройденных тестов и пропусков. Сверь числа по JUnit и приведи причину каждого пропуска. Ожидаемые числа прошедших тестов — 59 для `ENGINE`, 202 или 203 для `CAPTURE` и 96 для `STATUS_AND_RELEASE`. В `CAPTURE` 15 проверок nft требуют root, ещё одна требует установленный dnsmasq. Для каждой группы используй свой журнал. Если отдельная фаза недоступна, опубликуй её исход и запусти доступные фазы.

4. После контрактов выполни фазу `KERNEL_UID` на том же закреплённом дереве. Обе серии используют отдельные сетевое и PID-пространства, отдельного синтетического получателя и соединения только через локальную пару veth. Проверка требует точного разрешения sudo для команды ниже. При недоступности укажи `BLOCKED_ACCESS` или `BLOCKED_DEPENDENCY` с фазой и обезличенной причиной. Выполнять её в пространстве рабочей сети нельзя.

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
        engine-uid "$host_net" >"$D/kernel-$attempt.jsonl" 2>"$D/kernel-$attempt.err" || rc=$?
    printf 'KERNEL_UID_%d_RC=%s\n' "$attempt" "$rc"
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

Для `KERNEL_UID=PASS` обе серии завершились кодом 0. В каждой получатель подтвердил доставку всех трёх TCP-соединений. В строке `xray_uid` очередь имеет положительную дельту. У `unrelated_uid` и `singbox_uid` дельта очереди 0, а отдельные счётчики подтверждают подстановку той же метки обхода. Укажи дельты отдельно для каждой серии. Локально обе серии дали 4, 0 и 0. При расхождении отметь `FAIL` и укажи контроль, по которому оно обнаружено. `HOST_ACCOUNTING=MATCH` и `HOST_FIELDS=MATCH` обязательны для полного результата. IPv6, UDP и различение выходов внутри Xray проверяются отдельно.

При любом исходе опубликуй один обезличенный Markdown `docs/reports/<UTC>_p0-nfq-engine-kernel-uid.md` в `docs/thinkcentre-updates`. Укажи полный SHA ТЗ и кандидата, SHA-256 бандла, `PIN`, исходы `ENGINE`, `CAPTURE`, `STATUS_AND_RELEASE`, `KERNEL_UID`, `HOST_FIELDS` и `HOST_ACCOUNTING`. Приватные файлы, JUnit и журналы остаются у исполнителя.

Для автоматической очереди требуется зарегистрировать на ThinkCentre рецептуру с группами `ENGINE`, `CAPTURE`, `STATUS_AND_RELEASE` и фазой `KERNEL_UID` для изолированного сетевого стенда. Настоящее ТЗ запускается вручную, один Markdown допустим для отчёта.
