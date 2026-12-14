# ThinkCentre · P2 · Предупреждение о недоступных серверах в GUI

Flash, проверьте на принятом образе Ubuntu 24.04 сводку Proton GUI при частичном отказе подписочных серверов. На ThinkCentre свежий снимок показал 2 отвечающих участника из 5 при работающем VPN. В таком состоянии в GUI должна появиться жёлтая надпись «Часть серверов недоступна». Страна, текущий сервер, протокол, замер, RTT, ядро и кнопка «Отключить» остаются доступны. [Отчёт по снимку шлюза](https://github.com/1521572-lang/xgw/blob/3190cf07240621a368c6c5ecfa3f0a1379508550/docs/reports/2026-12-14T0513Z_p1-gui-window-snapshot.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-gui-degraded-status-2026-12-14-9478a8b7` |
| Кандидат | `9478a8b79f98145f204a818286ef8ff2f61661b1` |
| Родитель и предок бандла | `384009428182a1a9ec8f718eeb7502d2c8bd4596` |
| Ветка бандла | `refs/heads/test/p2-gui-degraded-status-20261214` |
| SHA-256 бандла | `5ac2c4f17c04c7fda0a1ef2a789208bbac7626e74aa2a652a4aab4a54ed11f48` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление исходников

Из клона с доступом к GitHub укажите полный TASK_SHA коммита публикации карточки и абсолютный XGW_ACCEPTED_VM_IMAGE. Загрузите одноразовый диск в VM без сетевого адаптера. Передайте в VM два архива и файл sources.sha256. Исходный qcow2 используется как подложка.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите путь к принятому qcow2}
[[ "$image" = /* && -f "$image" ]]
code=9478a8b79f98145f204a818286ef8ff2f61661b1
parent=384009428182a1a9ec8f718eeb7502d2c8bd4596
ref=refs/heads/test/p2-gui-degraded-status-20261214
card=docs/handoff/P2-GUI-DEGRADED-STATUS-THINKCENTRE-2026-12-14.md
artifact=docs/handoff/artifacts/xgw-p2-gui-degraded-status.bundle
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-gui-degraded-pin.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$artifact")" = "$task"
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 5ac2c4f17c04c7fda0a1ef2a789208bbac7626e74aa2a652a4aab4a54ed11f48 "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
expected=$(printf '%s\n' tests/test_vpn_ui_dashboard.py vpn_ui/xgw/overview.py vpn_ui/xgw/panels.py)
test "$(git -C "$repo" diff --name-only "$parent" "$code")" = "$expected"
git -C "$repo" archive -o "$pin_dir/candidate.tar" "$code"
git -C "$repo" archive -o "$pin_dir/parent.tar" "$parent"
(cd "$pin_dir" && sha256sum candidate.tar parent.tar >sources.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-gui-degraded.qcow2"
printf 'IMAGE=PASS\n'
~~~

## B. Изолированная приёмка

Вместо рабочих данных используются фикстуры. Запустите группы отдельными процессами с PyQt6. Ожидаются 24 проверки DASHBOARD, 7 WINDOW, 18 SIDEBAR, 1 MAP и 47 QT. Для BASELINE выполните новый тест поверх родительского кода. Ожидается одно падение на тексте «Часть серверов недоступна», фактический текст родителя — «Защищено». Код 1 по другой причине отметьте как отклонение.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
guest_interfaces=(/sys/class/net/*)
[[ "${#guest_interfaces[@]}" -eq 1 && "${guest_interfaces[0]}" == /sys/class/net/lo ]]
ulimit -c 0
work=$(mktemp -d /tmp/xgw-gui-degraded.XXXXXXXX)
mkdir -p "$work/candidate" "$work/parent"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c sources.sha256)
for revision in candidate parent; do
    tar -xf "$XGW_INPUT_DIR/$revision.tar" -C "$work/$revision"
done
cp "$work/candidate/tests/test_vpn_ui_dashboard.py" "$work/parent/tests/test_vpn_ui_dashboard.py"
bash "$work/candidate/docs/helpers/noble_vm_baseline.sh" | tee "$work/packages.log"
run_suite() {
    local name=$1 revision=$2 rc=0 envdir="$work/$1-env"
    shift 2
    mkdir -p "$envdir/home" "$envdir/tmp" "$envdir/runtime" "$envdir/root"
    (cd "$work/$revision" &&
        env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$envdir/home" TMPDIR="$envdir/tmp" \
            XDG_RUNTIME_DIR="$envdir/runtime" XGW_ROOT="$envdir/root" PYTHONPATH=.:src:tests \
            QT_QPA_PLATFORM=offscreen XGW_UI_QT=PyQt6 PYTHONFAULTHANDLER=1 \
            PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 timeout -k 15s 15m "$TEST_PY" -B -P -m pytest \
            -o addopts= -o faulthandler_timeout=90 -p no:cacheprovider -q \
            --junitxml="$work/$name.xml" "$@") >"$work/$name.log" 2>&1 || rc=$?
    printf '%s RC=%s\n' "$name" "$rc"
}
run_suite BASELINE parent tests/test_vpn_ui_dashboard.py::test_degraded_gateway_keeps_confirmed_vpn_details
run_suite DASHBOARD candidate tests/test_vpn_ui_dashboard.py
run_suite WINDOW candidate tests/test_vpn_ui_window.py
run_suite SIDEBAR candidate tests/test_vpn_ui_sidebar.py
run_suite MAP candidate tests/test_vpn_ui_map_visibility.py
run_suite QT candidate tests/test_gui_qt.py
~~~

В DASHBOARD подтвердите переходы HEALTHY → DEGRADED → ожидание VPN → устаревшие данные → бесплатный пул → HEALTHY. В подписочном DEGRADED карта и метрики сохраняются, предупреждение выделено жёлтым. Для неподтверждённого маршрута и устаревшего снимка действуют прежние надписи. В режиме трафика через бесплатный пул сводка показывает состояние этого маршрута. WINDOW включает отдельный сценарий переходов Standalone. Ruff по трём изменённым файлам выполните в госте при наличии инструмента. Все испытания проводятся внутри одноразовой VM.

## C. Отчёт

После остановки VM сверьте хеш исходного qcow2 по файлу accepted-image.sha256. Опубликуйте docs/reports/<UTC>_p2-gui-degraded-status.md с SHA карточки, родителя и кандидата, веткой и SHA-256 бандла. Укажите PIN, IMAGE, PACKAGES, BASELINE, DASHBOARD, WINDOW, SIDEBAR, MAP, QT и RUFF с кодами, числом случаев и первой причиной каждого отклонения. Сохраните локально логи и JUnit. Результат относится к коду GUI. Окно установки актуального архива d5026fb9 ведётся по [ТЗ установки 6e234c3b](https://github.com/1521572-lang/xgw/blob/6e234c3b39d5a44c7ba1280af50bf37ddfb9e883/docs/handoff/P1-GUI-LIVE-WINDOW-THINKCENTRE-2026-12-14.md) после согласования владельцем и при свежем HEALTHY.
