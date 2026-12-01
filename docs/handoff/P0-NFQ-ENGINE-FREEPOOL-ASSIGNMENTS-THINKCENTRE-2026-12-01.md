# ThinkCentre · профили Engine в применённых выходах FreePool

ThinkCentre принял счётчики очереди IPv4 и IPv6 для TCP и UDP на кандидате `fa28fe646cc4efc3222c82289e183a514d9c7238`. Дополнительный привилегированный прогон дал 373 успешных теста без пропусков. Новый кандидат передаёт один и тот же набор применённых профилей участников, запасных и FreePool контроллеру и правилам перехвата. [Отчёт о счётчиках](https://github.com/1521572-lang/xgw/blob/c459cd39b3ea642a51fbf86abbc78cc7db2c5eed/docs/reports/2026-12-01T141426Z_p0-nfq-engine-dual-stack-uid.md) · [Дополнительный прогон](https://github.com/1521572-lang/xgw/blob/f49d11ba2a3cc339ad799da238a4c67ef55de58b/docs/reports/2026-12-01T142007Z_p0-nfq-engine-root-run.md)

| Поле | Закрепление |
| --- | --- |
| Кандидат | `9635ea1dfb738825a017b20ed6ae199c2912358b` |
| Родитель | `fa28fe646cc4efc3222c82289e183a514d9c7238` |
| База бандла | `ef0ef9da5ce458479697fcce419c212f8d4854b0` |
| Ref | `refs/heads/test/nfq-engine-freepool-assignments-20261201` |
| SHA-256 бандла | `b20986623e1f0b89be0b9e272e5b13007d9558683baa0c26aed66a89e2799ded` |

[Бандл кандидата](artifacts/xgw-nfq-engine-freepool-assignments.bundle)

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

Для `KERNEL_UID=PASS` обе серии завершились кодом 0. В каждой доставлены все 12 проб, по три UID для каждой комбинации семейства адресов и протокола. В строке `xray_uid` дельта очереди положительна. У `unrelated_uid` и `singbox_uid` дельта равна 0, независимые счётчики подтверждают подстановку той же метки обхода. Укажи дельты по каждой комбинации и отдельно для каждой серии. Локально тестовый UID Xray дал 4 совпадения для TCP и 1 для UDP в обоих семействах. При расхождении отметь `FAIL` и укажи контроль. `HOST_ACCOUNTING=MATCH` и `HOST_FIELDS=MATCH` обязательны для полного результата. Разделение выходов внутри Xray проверяется отдельно.

При любом исходе опубликуй один обезличенный Markdown `docs/reports/<UTC>_p0-nfq-engine-freepool-assignments.md` в `docs/thinkcentre-updates`. Укажи полный SHA ТЗ и кандидата, SHA-256 бандла, `PIN`, исходы `ENGINE`, `CAPTURE`, `STATUS_AND_RELEASE`, `DAEMON_SELECTION`, `KERNEL_UID`, `HOST_FIELDS` и `HOST_ACCOUNTING`. Приватные файлы, JUnit и журналы остаются у исполнителя.

Для автоматической очереди требуется зарегистрировать на ThinkCentre рецептуру с группами `ENGINE`, `CAPTURE`, `STATUS_AND_RELEASE`, `DAEMON_SELECTION` и фазой `KERNEL_UID` для изолированного сетевого стенда. Настоящее ТЗ запускается вручную, один Markdown допустим для отчёта.
