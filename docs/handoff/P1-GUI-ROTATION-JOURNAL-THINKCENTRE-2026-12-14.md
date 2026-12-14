# ThinkCentre · P1 · События сборки и ротации перед установкой GUI

Flash, проверьте обезличенные счётчики журнала `xgw.service` для текущего запуска демона. Предыдущий снимок показал три отказа продолжительностью около 71 часа, 40 пригодных запасных и отсутствие записи о последней замене. Два отсчёта дали `building` и `ready`, без установленной причины. Журнал нужен, чтобы увидеть исходы, которых нет в двух отсчётах. [Отчёт по снимку ротации](https://github.com/1521572-lang/xgw/blob/f0e5857b99b6ea9272f5b4a588d17d63d7c81185/docs/reports/2026-12-14T0935Z_p1-gui-rotation-snapshot.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-rotation-journal-2026-12-14-95ebcab9` |
| Кандидат диагностики | `95ebcab9d48688fe1e3bbdd4848205e93f95e0ea` |
| Родитель и предок бандла | `73cc86c9f978fcf0eb64d9500120fea47e055aad` |
| Ветка бандла | `refs/heads/test/p1-gui-rotation-journal-20261214` |
| SHA-256 бандла | `e06e3cce983a7c08b3c7c099531560a6a5fd281efb0c66f249e85a7c1f999c91` |
| Исходник принятого GUI | `06fbbf65bd517adbe1fdcd47b5690b60ae564a6b` |
| ТЗ рабочего окна | `016b08edf62320307e23fe0510636bed10fe8609` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление исходников

Из клона с доступом к GitHub задайте полный TASK_SHA коммита публикации карточки и абсолютный XGW_ACCEPTED_VM_IMAGE. Передайте candidate.tar и candidate.tar.sha256 в VM. Загрузите одноразовый qcow2 без сетевого адаптера.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите путь к принятому qcow2}
[[ "$image" = /* && -f "$image" ]]
code=95ebcab9d48688fe1e3bbdd4848205e93f95e0ea
parent=73cc86c9f978fcf0eb64d9500120fea47e055aad
ref=refs/heads/test/p1-gui-rotation-journal-20261214
card=docs/handoff/P1-GUI-ROTATION-JOURNAL-THINKCENTRE-2026-12-14.md
artifact=docs/handoff/artifacts/xgw-p1-gui-rotation-journal.bundle
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-gui-rotation-journal-pin.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
for published in "$card" "$artifact"; do
    test "$(git -C "$repo" log -1 --format=%H "$task" -- "$published")" = "$task"
done
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' e06e3cce983a7c08b3c7c099531560a6a5fd281efb0c66f249e85a7c1f999c91 "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
expected=$(printf '%s\n' docs/helpers/rotation_journal.py tests/test_rotation_journal.py)
test "$(git -C "$repo" diff --name-only "$parent" "$code")" = "$expected"
git -C "$repo" diff --quiet 06fbbf65bd517adbe1fdcd47b5690b60ae564a6b "$code" -- src vpn_ui packaging third_party \
    pyproject.toml config.example.toml
git -C "$repo" archive -o "$pin_dir/candidate.tar" "$code"
(cd "$pin_dir" && sha256sum candidate.tar >candidate.tar.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-gui-rotation-journal.qcow2"
printf 'IMAGE=PASS\n'
~~~

## B. Изолированная проверка

Укажите TEST_PY как абсолютный путь к Python с pytest, а XGW_INPUT_DIR — к входным файлам. Ожидаются JOURNAL 3/3 и RUNTIME 21/21. Подтвердите подсчёт начатых, завершённых и отброшенных сборок, отложенного и принятого применения, события завершённой ротации и пустого журнала. Сообщения другой службы или другого запуска, произвольные значения и содержимое журнала в JSON-вывод не попадают.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
guest_interfaces=(/sys/class/net/*)
[[ "${#guest_interfaces[@]}" -eq 1 && "${guest_interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /tmp/xgw-gui-rotation-journal.XXXXXXXX)
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- candidate.tar.sha256)
mkdir -m 700 -- "$work/candidate"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/candidate"
bash "$work/candidate/docs/helpers/noble_vm_baseline.sh" | tee "$work/packages.log"
run_suite() {
    local name=$1 rc=0 envdir="$work/$1-env"
    shift
    mkdir -p "$envdir/home" "$envdir/tmp" "$envdir/runtime" "$envdir/root"
    (cd "$work/candidate" &&
        env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$envdir/home" TMPDIR="$envdir/tmp" \
            XDG_RUNTIME_DIR="$envdir/runtime" XGW_ROOT="$envdir/root" PYTHONPATH=.:src:tests \
            PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 timeout -k 15s 15m "$TEST_PY" -B -P -m pytest \
            -o addopts= -p no:cacheprovider -q --junitxml="$work/$name.xml" "$@") \
        >"$work/$name.log" 2>&1 || rc=$?
    printf '%s RC=%s\n' "$name" "$rc"
}
run_suite JOURNAL tests/test_rotation_journal.py
run_suite RUNTIME tests/test_install_code_runtime.py
~~~

## C. Чтение журнала на ThinkCentre

Из отдельной сверенной распаковки выполните команды без sudo. Если обычному пользователю журнал недоступен, допускается та же команда journalctl через уже разрешённый sudo -n. При отсутствии доступа отметьте JOURNAL_HOST=BLOCKED и сохраните остальные результаты. В частном каталоге хранится только итог JSON и, при необходимости, локальное сообщение об ошибке доступа. В журнале берутся не более 5000 строк текущего запуска за последние 6 часов.

~~~bash
set -u -o pipefail
umask 077
out=$(mktemp -d /var/tmp/xgw-rotation-journal.XXXXXXXX) || exit 2
invocation=$(systemctl show xgw.service -p InvocationID --value) || exit 2
[[ "$invocation" =~ ^[0-9a-f]{32}$ && "$invocation" != 00000000000000000000000000000000 ]] || exit 2
timeout 30s journalctl --no-pager -u xgw.service --since=-6h --lines=5000 -o json \
    "_SYSTEMD_INVOCATION_ID=$invocation" 2>"$out/journal.err" |
    PYTHONPATH=.:src python3 -B -P -m docs.helpers.rotation_journal --invocation "$invocation" \
    >"$out/summary.json"
codes=("${PIPESTATUS[@]}")
after=$(systemctl show xgw.service -p InvocationID --value)
if [[ "$invocation" == "$after" && "${codes[0]}" -eq 0 && "${codes[1]}" -eq 0 ]]; then
    cat "$out/summary.json"
    printf 'JOURNAL_HOST=PASS\n'
else
    printf 'JOURNAL_HOST=BLOCKED JOURNAL_RC=%s SUMMARY_RC=%s\n' "${codes[0]}" "${codes[1]}"
fi
snapshot_rc=0
PYTHONPATH=.:src python3 -B -P -m docs.helpers.install_code_runtime rotation-snapshot \
    || snapshot_rc=$?
printf 'HOST_ROTATION_RC=%s\n' "$snapshot_rc"
~~~

Код снимка 1 при DEGRADED означает, что готовность ещё не подтверждена. Сопоставьте счётчики журнала с текущим снимком. При пустом журнале, смене запуска или неполном промежутке не делайте вывода об отсутствии события вне прочитанной выборки. Нулевой счётчик ротации при наличии записей означает, что её сообщения не встретились среди прочитанных записей. Счётчики общих сборок могут включать работы вне ротации.

## D. Отчёт

После остановки VM сверьте хеш исходного диска по accepted-image.sha256. Опубликуйте docs/reports/<UTC>_p1-gui-rotation-journal.md с SHA карточки, кандидата, родителя и ТЗ рабочего окна, веткой и SHA-256 бандла. Отметьте PIN, IMAGE, PACKAGES, JOURNAL, RUNTIME, JOURNAL_HOST и HOST_ROTATION. Приведите только итоговые счётчики, наблюдённый охват и коды состояния. Рабочее окно установки остаётся отдельным этапом. [ТЗ рабочего окна](https://github.com/1521572-lang/xgw/blob/016b08edf62320307e23fe0510636bed10fe8609/docs/handoff/P1-GUI-LIVE-WINDOW-06FBBF65-THINKCENTRE-2026-12-14.md).
