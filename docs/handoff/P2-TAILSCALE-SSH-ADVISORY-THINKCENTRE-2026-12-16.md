# ThinkCentre · P2 · Предупреждение Tailscale SSH в xgw diag

Flash, проверьте `xgw diag` в отдельной Ubuntu 24.04 VM. Для запущенного `tailscaled` версии
ниже `1.104.4` с подтверждённым `RunSSH: true` ожидается предупреждение `TS-2026-015`.
Версию берите из `Version` в `tailscale status --json`. Контрактные тесты подменяют ответы CLI,
поэтому для проверки достаточно VM без сетевого адаптера. [Официальный бюллетень](https://tailscale.com/security-bulletins#ts-2026-015) · [Принятый отчёт P1](https://github.com/1521572-lang/xgw/blob/a84c2df1e05a1c1340d7499508ab007d135451a7/docs/reports/2026-12-16T1505Z_p1-hotpath-optimizations.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-tailscale-ssh-advisory-2026-12-16-f5b55b61` |
| Предыдущий отчёт очереди | `a84c2df1e05a1c1340d7499508ab007d135451a7` |
| Кандидат | `f5b55b61a5367c571cc78925774fd82df9e91386` |
| Родитель и предок бандла | `9e41ec8be047ea641c565deb4b50f75b78c85347` |
| Ветка бандла | `refs/heads/codex/tailscale-ssh-advisory-20261216` |
| SHA-256 бандла | `82b73c875111e8cf2c5e4d460ee5dc058afbb635fe95873ce570dd11f173dc51` |
| SHA-256 candidate.tar | `e74007bd4bf7a0b88df987322383d4091f325eaf76e8a7a052c147d5a8bdc90c` |
| SHA-256 parent.tar | `8bef12b22cd2b1cfac6d8fde90c36a362b49b6f9e5ca59a650dd1c3b308c5e33` |
| Принятый помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление исходников

В клоне с доступом к GitHub задайте полный `TASK_SHA` коммита публикации карточки и абсолютный
`XGW_ACCEPTED_VM_IMAGE`. Передайте оба tar и `sources.sha256` на отдельном диске только для чтения.
Запустите VM с созданной копией без сетевого адаптера и ведите последовательный журнал с загрузки.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$image" = /* && -f "$image" && "$EUID" != 0 ]]
code=f5b55b61a5367c571cc78925774fd82df9e91386
parent=9e41ec8be047ea641c565deb4b50f75b78c85347
report=a84c2df1e05a1c1340d7499508ab007d135451a7
ref=refs/heads/codex/tailscale-ssh-advisory-20261216
card=docs/handoff/P2-TAILSCALE-SSH-ADVISORY-THINKCENTRE-2026-12-16.md
artifact=docs/handoff/artifacts/xgw-p2-tailscale-ssh-advisory.bundle
pin_dir=$(mktemp -d /tmp/xgw-tailscale-pins.XXXXXXXX)
git cat-file -e "$parent^{commit}"
git merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$file")" = "$task"
done
git show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 82b73c875111e8cf2c5e4d460ee5dc058afbb635fe95873ce570dd11f173dc51 "$pin_dir/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
expected=$(printf '%s\n' src/xgw/diag.py src/xgw/tailscale.py tests/test_tailscale.py)
test "$(git diff --name-only "$parent" "$code")" = "$expected"
git show 5644b5528aecd11b822af64de93e36363aadd1c9:docs/helpers/noble_vm_shutdown.py \
    >"$pin_dir/shutdown.py"
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/candidate.tar" "$code"
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/parent.tar" "$parent"
cat >"$pin_dir/sources.sha256" <<'SUMS'
e74007bd4bf7a0b88df987322383d4091f325eaf76e8a7a052c147d5a8bdc90c  candidate.tar
8bef12b22cd2b1cfac6d8fde90c36a362b49b6f9e5ca59a650dd1c3b308c5e33  parent.tar
SUMS
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-tailscale-ssh.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

## B. Воспроизведение и регрессия в VM

Задайте `TEST_PY` на Python 3.12 с pytest и `XGW_INPUT_DIR` на диск с исходниками. На родителе
ожидаются два отказа по отсутствию предупреждения для короткой и полной версии. На кандидате
ожидаются 13/13, включая границу `1.104.4`, `1.106.5`, выключенный SSH, повреждённый или
недоступный ответ prefs и остановленный daemon backend. Для предупреждения используется локальная
версия демона, поля `ClientVersion` и неизвестные значения `RunSSH` не влияют на вывод.
Сохраните коды, JUnit и первую причину каждого отказа. В смежном прогоне повторите проверки
разбора `status`, `prefs`, `serve status`, Tailscale Serve/Funnel и диагностики XGW.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /tmp/xgw-tailscale-ssh.XXXXXXXX)
printf 'WORK=%s\n' "$work"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
for tree in parent candidate; do
    mkdir -m 700 -- "$work/$tree"
    tar -xf "$XGW_INPUT_DIR/$tree.tar" -C "$work/$tree"
done
mkdir -m 700 -- "$work/home" "$work/runtime" "$work/tmp"
bash "$work/candidate/docs/helpers/noble_vm_baseline.sh" 2>&1 | tee "$work/PACKAGES.log"
install -m 0600 -- "$work/candidate/tests/test_tailscale.py" "$work/parent/tests/test_tailscale.py"
target=tests/test_tailscale.py::test_diag_tailscale_ssh_session_memory_warning

suite() (
    phase=$1
    tree=$2
    shift 2
    cd "$work/$tree" || exit
    rc=0
    timeout --kill-after=10s 12m env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" \
        XDG_RUNTIME_DIR="$work/runtime" TMPDIR="$work/tmp" XGW_ROOT="$work/root-$phase" \
        PYTHONPATH=.:src:tests QT_QPA_PLATFORM=offscreen PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider -ra --tb=short \
        --junitxml="$work/$phase.xml" "$@" 2>&1 | tee "$work/$phase.log" || rc=$?
    printf '%s RC=%s\n' "$phase" "$rc"
)
suite BASELINE parent "$target[old]" "$target[old-stamped]"
suite TARGET candidate "$target"
suite REGRESSION candidate tests/test_tailscale.py tests/test_tailscale_t2.py tests/test_diag.py
~~~

Проверьте, что при старой версии запрос `debug prefs` выполняется один раз, а на исправленной или
неизвестной версии пропускается. При недоступных prefs диагностируется остальная связь, а текст
ошибки чтения prefs в предупреждения не попадает. Результат `REGRESSION` ожидает код `0`. Укажите
причины штатных пропусков, если они есть.

## C. Завершение гостя и отчёт

Выключите гостя командой `sudo -n systemctl poweroff` и дождитесь процесса QEMU в том же Bash.
При тайм-ауте 120 секунд сохраните последовательный журнал. Подставьте фактические `QEMU_RC`,
`XGW_SERIAL_LOG` и `HOST_PY` на хосте.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-tailscale-ssh.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
"$HOST_PY" -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте один обезличенный `docs/reports/<UTC>_p2-tailscale-ssh-advisory.md` с SHA ТЗ, кандидата,
родителя и предыдущего отчёта, хешами бандла, tar и образа, итогами `PIN`, `IMAGE`, `PACKAGES`,
`BASELINE`, `TARGET`, `REGRESSION` и `SHUTDOWN`. Для рабочего шлюза укажите `APPLY=SKIPPED`.
