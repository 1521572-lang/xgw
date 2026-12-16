# ThinkCentre · P2 · Повтор приёмки предупреждения Tailscale SSH

Flash, воспроизведите шесть отказов `REGRESSION` на родителе и повторите весь блок в одной Ubuntu
24.04 VM. Причина отказов при первом прогоне — тестовая подмена `FakeSystem` не отвечала на
`tailscale debug prefs`. Теперь штатная подмена возвращает `RunSSH: false` по умолчанию. Все 13
целевых сценариев используют ту же подмену, а недоступные prefs моделируются штатной ошибкой CLI.
[Первый отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/ddaa0677ab29d97b6bb20367310a120a8bc69ae1/docs/reports/2026-12-16T1530Z_p2-tailscale-ssh-advisory.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-tailscale-ssh-advisory-r2-2026-12-16-12e05819` |
| Предыдущий отчёт очереди | `ddaa0677ab29d97b6bb20367310a120a8bc69ae1` |
| Кандидат | `12e05819b4df4148d9022f31b59f0bd5e2c1e952` |
| Родитель и предок бандла | `16b1e44026c05dfb1a79900012a26c92f03e355f` |
| Ревизия первого прогона | `f5b55b61a5367c571cc78925774fd82df9e91386` |
| Ветка бандла | `refs/heads/codex/tailscale-ssh-advisory-r2-20261216` |
| SHA-256 бандла | `2ff82d78e858c8dc952c11baaf6e6ebf7659681d3a964d7deab3c2a9bb2e730c` |
| SHA-256 candidate.tar | `923cde32a2abe6112fc5696ac909045f247719215e88bc0d6fd1a1db65cc5e6b` |
| SHA-256 parent.tar | `f7180190a07ee11914ce8b4748f70e9fea5a4fe7ececfca6a10b32b40d6aafc2` |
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
code=12e05819b4df4148d9022f31b59f0bd5e2c1e952
parent=16b1e44026c05dfb1a79900012a26c92f03e355f
first=f5b55b61a5367c571cc78925774fd82df9e91386
report=ddaa0677ab29d97b6bb20367310a120a8bc69ae1
ref=refs/heads/codex/tailscale-ssh-advisory-r2-20261216
card=docs/handoff/P2-TAILSCALE-SSH-ADVISORY-R2-THINKCENTRE-2026-12-16.md
artifact=docs/handoff/artifacts/xgw-p2-tailscale-ssh-advisory-r2.bundle
pin_dir=$(mktemp -d /tmp/xgw-tailscale-r2-pins.XXXXXXXX)
git cat-file -e "$parent^{commit}"
git merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$file")" = "$task"
done
git show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 2ff82d78e858c8dc952c11baaf6e6ebf7659681d3a964d7deab3c2a9bb2e730c "$pin_dir/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
test "$(git rev-parse "$parent^")" = "$first"
expected=$(printf '%s\n' tests/fakesys.py tests/test_tailscale.py)
test "$(git diff --name-only "$parent" "$code")" = "$expected"
git diff --exit-code "$first" "$code" -- src
git show 5644b5528aecd11b822af64de93e36363aadd1c9:docs/helpers/noble_vm_shutdown.py \
    >"$pin_dir/shutdown.py"
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/candidate.tar" "$code"
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/parent.tar" "$parent"
cat >"$pin_dir/sources.sha256" <<'SUMS'
923cde32a2abe6112fc5696ac909045f247719215e88bc0d6fd1a1db65cc5e6b  candidate.tar
f7180190a07ee11914ce8b4748f70e9fea5a4fe7ececfca6a10b32b40d6aafc2  parent.tar
SUMS
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-tailscale-ssh-r2.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

## B. Воспроизведение и регрессия в VM

Задайте `TEST_PY` на Python 3.12 с pytest и `XGW_INPUT_DIR` на диск с исходниками. На родителе
ожидаются код `1` и шесть отказов с `AssertionError: неожиданная команда: tailscale debug prefs`.
На кандидате ожидаются `TARGET` 13/13, `REGRESSION` 155/155 и код `0` в `CONSUMERS` для
остальных модулей, использующих общую подмену. Зафиксируйте причины возможных штатных пропусков.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /tmp/xgw-tailscale-ssh-r2.XXXXXXXX)
printf 'WORK=%s\n' "$work"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
for tree in parent candidate; do
    mkdir -m 700 -- "$work/$tree"
    tar -xf "$XGW_INPUT_DIR/$tree.tar" -C "$work/$tree"
done
mkdir -m 700 -- "$work/home" "$work/runtime" "$work/tmp"
bash "$work/candidate/docs/helpers/noble_vm_baseline.sh" 2>&1 | tee "$work/PACKAGES.log"
tailscale=tests/test_tailscale.py
baseline=("$tailscale::test_diag_service_state"
    "$tailscale::test_tailscale_status_diag_separates_control_plane_from_backend"
    "$tailscale::test_diag_fails_when_tailscale_runs_without_the_exceptions"
    "$tailscale::test_diag_path_by_netcheck"
    "$tailscale::test_diag_cgnat_from_the_provider"
    "$tailscale::test_diag_override_local_dns")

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
suite BASELINE parent "${baseline[@]}"
suite TARGET candidate "$tailscale::test_diag_tailscale_ssh_session_memory_warning"
suite REGRESSION candidate "$tailscale" tests/test_tailscale_t2.py tests/test_diag.py
suite CONSUMERS candidate tests/test_install.py tests/test_nm.py tests/test_notify_page.py \
    tests/test_ops.py
~~~

В отчёте приведите результаты шести сценариев и подтвердите, что обычная диагностика старого
демона с выключенным SSH проходит, а старый активный SSH выдаёт `TS-2026-015` с советом обновить
до `1.104.4`. Сохраните коды, JUnit и ближайшее диагностическое сообщение для каждого отказа.

## C. Завершение гостя и отчёт

Выключите гостя одним `sudo -n systemctl poweroff` и дождитесь процесса QEMU в том же Bash.
При тайм-ауте 120 секунд сохраните последовательный журнал. Подставьте фактические `QEMU_RC`,
`XGW_SERIAL_LOG` и `HOST_PY` на хосте.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-tailscale-ssh-r2.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
"$HOST_PY" -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте один обезличенный `docs/reports/<UTC>_p2-tailscale-ssh-advisory-r2.md` с SHA ТЗ,
кандидата, родителя и предыдущего отчёта, хешами бандла, tar и образа, итогами `PIN`, `IMAGE`,
`PACKAGES`, `BASELINE`, `TARGET`, `REGRESSION`, `CONSUMERS` и `SHUTDOWN`. Для рабочего шлюза
укажите `APPLY=SKIPPED`.
