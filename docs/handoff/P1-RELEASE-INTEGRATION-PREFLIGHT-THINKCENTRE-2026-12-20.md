# ThinkCentre · P1 · Проверка принятой поставки перед интеграцией

Flash, подготовьте проверяемую сводку перед решением об интеграции. Сверьте точные вершины main и integration/proton-ui-20261211, происхождение кандидата от установленной ревизии и 710 входных файлов Linux-сборки из трёх манифестов. Затем проверьте сводку на контрольных Git-репозиториях, выполните полный Unit and Qt и пробную воспроизводимую сборку в отдельной Ubuntu 24.04 VM. В отчёте нужна готовность кандидата к решению владельца. ТЗ относится к подготовке интеграции, любые слияния и обновление рабочего шлюза остаются отдельными этапами.

| Поле | Закреплённое значение |
| --- | --- |
| ID | p1-release-integration-preflight-2026-12-20 |
| Предыдущий отчёт очереди | a138f43869b7e864a2312d0be0ade03d0cb8f581 |
| Отчёт рабочего обновления | 733b907877a131396ee1d0bf1579486278e7dc65 |
| Принятый код Linux-поставки | b5cbbdeb23fe5cd235e762f4cafbd4bc3278fbb1 |
| SHA-256 принятого Linux-архива, размер | ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236, 2 210 773 байта |
| main | 71ba93b15a430460f275817ac41dc9cf373cbfef |
| integration/proton-ui-20261211 | 032eecd6473dcaf3a8c9f004ced4ea00d466d574 |
| Кандидат | 7db4d121930caf6df886e8250e2705625165b810 |
| Родитель и предок бандла | 1a2f0b754d1598bb4f4e324005eff4b81ee8992b |
| Ветка бандла | refs/heads/codex/release-integration-preflight-20261220 |
| SHA-256 бандла | 2789fc6600ceef9b4be0c0a30f4a3c907fb8c64bdc38ef276ae8cd43e704a6f6 |
| SHA-256 candidate.tar | e52838986c138fe4834f9db74069e5aeeb4a3a7a7be505621978297725ae852c |
| SHA-256 принятого qcow2 | b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 |

## A. Закрепление исходников и сравнение деревьев

Из полного клона GitHub задайте TASK_SHA и XGW_ACCEPTED_VM_IMAGE. Запишите фактические головы обеих веток. При смене цели подтвердите закреплённые коммиты и отметьте TARGET_HEADS=CHANGED отдельно, остальные доступные проверки кандидата выполняйте. Команды читают историю и манифесты, сборку и прогон выполняет гость.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$image" = /* && -f "$image" && "$EUID" != 0 ]]
code=7db4d121930caf6df886e8250e2705625165b810
parent=1a2f0b754d1598bb4f4e324005eff4b81ee8992b
accepted=b5cbbdeb23fe5cd235e762f4cafbd4bc3278fbb1
main=71ba93b15a430460f275817ac41dc9cf373cbfef
integration=032eecd6473dcaf3a8c9f004ced4ea00d466d574
ref=refs/heads/codex/release-integration-preflight-20261220
card=docs/handoff/P1-RELEASE-INTEGRATION-PREFLIGHT-THINKCENTRE-2026-12-20.md
artifact=docs/handoff/artifacts/xgw-p1-release-integration-preflight.bundle
pin_dir=$(mktemp -d /var/tmp/xgw-release-integration.XXXXXXXX)
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task"
for revision in "$parent" "$accepted" "$main" "$integration"; do
    git cat-file -e "$revision^{commit}" || git fetch --no-tags origin "$revision"
done
for report in a138f43869b7e864a2312d0be0ade03d0cb8f581 733b907877a131396ee1d0bf1579486278e7dc65; do
    git merge-base --is-ancestor "$report" "$task"
done
for published in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$published")" = "$task"
done
git show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 2789fc6600ceef9b4be0c0a30f4a3c907fb8c64bdc38ef276ae8cd43e704a6f6 "$pin_dir/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
expected=$(printf '%s\n' docs/helpers/release_integration_preflight.py tests/test_release_integration_preflight.py)
test "$(git diff --name-only "$parent" "$code")" = "$expected"
git ls-remote --heads origin refs/heads/main refs/heads/integration/proton-ui-20261211 \
    >"$pin_dir/target-heads.txt"
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/candidate.tar" "$code"
printf '%s  %s\n' e52838986c138fe4834f9db74069e5aeeb4a3a7a7be505621978297725ae852c candidate.tar >"$pin_dir/sources.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
tar -xOf "$pin_dir/candidate.tar" docs/helpers/release_integration_preflight.py >"$pin_dir/preflight.py"
tar -xOf "$pin_dir/candidate.tar" docs/helpers/noble_vm_shutdown.py >"$pin_dir/shutdown.py"
tree_rc=0
/usr/bin/python3 -I -B "$pin_dir/preflight.py" --repo "$(git rev-parse --show-toplevel)" \
    --accepted "$accepted" --candidate "$code" --target "$main" --target "$integration" \
    >"$pin_dir/TREE.json" || tree_rc=$?
printf 'PIN=PASS TREE_RC=%s\n' "$tree_rc"
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c -- "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-release-integration.qcow2"
~~~

TREE ожидает 710/710 входов и пустые added/removed/changed. Для main расхождение истории 0/2182, для интеграционной ветки 0/553, для установленной ревизии 0/17. Первая величина показывает коммиты только в целевой ревизии. Если иное, зафиксируйте фактические итоги и точную причину. Различающиеся функции отдельной ветки freepool остаются в прежней сверке и в этой операции не переносятся.

## B. Полный прогон и сборка в VM

Передайте candidate.tar и sources.sha256 через read-only диск, загрузите оверлей с -nic none и включите последовательный журнал с загрузки. Укажите TEST_PY (Python 3.12 с pytest, coverage и PyQt6) и XGW_INPUT_DIR. Для нативной сборки используйте Toolchain Noble из принятого прогона Linux-архива. Проверка зависимостей потребует cc, make, pkg-config, lua5.4, libnetfilter_queue, libnfnetlink, libmnl, libcap и zlib. Если инструменты недоступны, отметьте BUILD=BLOCKED_TOOLCHAIN и выполните независимые проверки. При наличии сохранённого принятого JUnit передайте его отдельно read-only через XGW_BASELINE_JUNIT и укажите в отчёте исходную ревизию.

~~~bash
set -euo pipefail
umask 077
[[ "$EUID" != 0 && "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" == 1 && "${interfaces[0]}" == /sys/class/net/lo ]]
[[ "$(findmnt -n -o OPTIONS --target "$XGW_INPUT_DIR")" =~ (^|,)ro(,|$) ]]
work=$(mktemp -d /var/tmp/xgw-release-integration.XXXXXXXX)
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
mkdir -m 700 -- "$work/src" "$work/home" "$work/tmp" "$work/runtime"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/src"
cd "$work/src"
bash docs/helpers/noble_vm_baseline.sh --prepare-offline-guest 2>&1 | tee "$work/OFFLINE-GUEST.log"

target_rc=0
env -i HOME="$work/home" TMPDIR="$work/tmp" XDG_RUNTIME_DIR="$work/runtime" \
    PATH=/usr/bin:/bin LANG=C.UTF-8 PYTHONPATH="$PWD:$PWD/src" PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
    timeout -k 5s 12m "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider -q \
    --junitxml="$work/TARGET.xml" tests/test_release_integration_preflight.py \
    >"$work/TARGET.log" 2>&1 || target_rc=$?
printf 'TARGET RC=%s\n' "$target_rc"

ci_rc=0
XGW_CI_QT_TIMEOUT=15m timeout -k 30s 180m bash tests/run_unit_ci.sh "$TEST_PY" "$work/unit-qt" \
    >"$work/UNIT-QT.log" 2>&1 || ci_rc=$?
printf 'UNIT_QT RC=%s\n' "$ci_rc"
baseline=()
if [[ -n "${XGW_BASELINE_JUNIT:-}" ]]; then
    [[ "$XGW_BASELINE_JUNIT" = /* && -r "$XGW_BASELINE_JUNIT" ]]
    [[ "$(findmnt -n -o OPTIONS --target "$XGW_BASELINE_JUNIT")" =~ (^|,)ro(,|$) ]]
    baseline=(--baseline "$XGW_BASELINE_JUNIT")
else
    printf 'BASELINE_JUNIT=NOT_AVAILABLE\n'
fi
summary_rc=0
PYTHONPATH="$PWD:$PWD/src" "$TEST_PY" -B -P -m docs.helpers.release_ci_summary \
    "$work/unit-qt" "${baseline[@]}" >"$work/UNIT-SUMMARY.json" || summary_rc=$?
printf 'UNIT_SUMMARY RC=%s\n' "$summary_rc"

if command -v cc make pkg-config >/dev/null &&
    pkg-config --exists lua5.4 libnetfilter_queue libnfnetlink libmnl libcap zlib; then
    for mode in 022 077; do
        tree="$work/build-$mode"
        mkdir -m 700 -- "$tree"
        tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$tree"
        rc=0
        (cd "$tree"; umask "$mode"; PYTHONPATH=src timeout -k 10s 15m "$TEST_PY" -B -P \
            packaging/build_release.py --output "$work/dist-$mode") >"$work/BUILD-$mode.log" 2>&1 ||
            rc=$?
        printf 'BUILD_%s RC=%s\n' "$mode" "$rc"
    done
    archive=xgw-0.2.0-linux-x86_64-zapret2.tar.gz
    cmp -- "$work/dist-022/$archive" "$work/dist-077/$archive"
    printf 'REPRODUCIBLE=PASS\n'
    printf '%s  %s\n' ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236 "$work/dist-022/$archive" |
        sha256sum --strict -c -
    printf 'ACCEPTED_ARCHIVE=MATCH\n'
else
    printf 'BUILD=BLOCKED_TOOLCHAIN\n'
fi
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
~~~

TARGET 5/5. Сводка проверяет неизменную поставку при изменениях диагностики, несовпадения манифестов и ветку с собственным коммитом. Для Unit and Qt приложите счётчики семи групп и покрытия, результат общего JUnit и при наличии базового набора дельту новых пропусков. Ожидается отсутствие отказов. При несовпадении SHA-256 архива зафиксируйте отдельно совпадение двух новых сборок, конкретные отличия членов и версии toolchain, используя сохранённый принятый архив, если он имеется. Совпадение исходников без совпадения архива отмечайте отдельным статусом.

## C. Выключение VM и отчёт

Выключите гостя одним sudo -n systemctl poweroff. На хосте задайте фактические QEMU_RC и XGW_SERIAL_LOG, выполните qemu-img check -f qcow2 для оверлея и передайте его код вместе с QEMU_RC в закреплённый shutdown.py. Повторно сверьте accepted-image.sha256.

Опубликуйте один docs/reports/<UTC>_p1-release-integration-preflight.md с SHA карточки, кандидата, родителя и отчётов, хешами бандла, tar и образа. Отметьте PIN, TARGET_HEADS, TREE, IMAGE, PACKAGES, OFFLINE_GUEST, TARGET, UNIT_QT, UNIT_SUMMARY, BUILD, REPRODUCIBLE, ACCEPTED_ARCHIVE, SHUTDOWN и APPLY=SKIPPED. Для первой незавершённой фазы укажите причину. Решение владельца о слиянии принимается отдельно от этой проверки.
