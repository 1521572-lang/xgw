# ThinkCentre · P2 · Согласованность списка FreePool в GUI

Flash, проверьте список FreePool в боковой панели Proton GUI. При смене режима или региона старые строки исчезают, а поздний ответ по прежней сводке отбрасывается. Текст поиска сохраняется. При новой сводке в прежнем режиме и регионе GUI запрашивает список, сохраняя последние подходящие строки во время временной ошибки. После выключения пула чтение списка прекращается. [Принятый отчёт по трею](https://github.com/1521572-lang/xgw/blob/f559302e1ef454aa6137f80fc17261f302f7eb9e/docs/reports/2026-12-13T1652Z_p2-tray-daemon-state.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-gui-freepool-selection-2026-12-13-6ad3d236` |
| Кандидат | `6ad3d23607979f6952e16b89e5054f44ead0ef2e` |
| Родитель и предок бандла | `15aee6bf0e48ada875ce0ba2c750181daeaea7cf` |
| Принятый кандидат по трею | `62d8aebfda3f8585836d6beca94ba02567dc131c` |
| Ветка бандла | `refs/heads/test/p2-gui-freepool-selection-20261213` |
| SHA-256 бандла | `cbfc5462abb172de050cc1da32734e8217251afde5d382c693d9b596a1933ce9` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление на ThinkCentre

Из клона с доступом к GitHub укажите `TASK_SHA` коммита публикации карточки и `XGW_ACCEPTED_VM_IMAGE` с абсолютным путём к принятому qcow2. После закрепления перенесите в гостя два архива и `sources.sha256`. Запустите производный диск без сетевого адаптера, например с `-nic none`.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите путь к принятому qcow2}
[[ "$image" = /* && -f "$image" ]]
code=6ad3d23607979f6952e16b89e5054f44ead0ef2e
parent=15aee6bf0e48ada875ce0ba2c750181daeaea7cf
previous=62d8aebfda3f8585836d6beca94ba02567dc131c
ref=refs/heads/test/p2-gui-freepool-selection-20261213
card=docs/handoff/P2-GUI-FREEPOOL-SELECTION-THINKCENTRE-2026-12-13.md
artifact=docs/handoff/artifacts/xgw-p2-gui-freepool-selection.bundle
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-gui-pool-pin.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$artifact")" = "$task"
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' cbfc5462abb172de050cc1da32734e8217251afde5d382c693d9b596a1933ce9 \
    "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
git -C "$repo" merge-base --is-ancestor "$previous" "$parent"
git -C "$repo" diff --quiet "$previous" "$parent" -- src android vpn_ui tests packaging pyproject.toml .github
expected=$(printf '%s\n' src/xgw/gui/listing.py src/xgw/gui/pages.py tests/test_vpn_ui_dashboard.py vpn_ui/xgw/backend.py vpn_ui/xgw/sidebar.py)
test "$(git -C "$repo" diff --name-only "$parent" "$code")" = "$expected"
git -C "$repo" archive -o "$pin_dir/candidate.tar" "$code"
git -C "$repo" archive -o "$pin_dir/parent.tar" "$parent"
(cd "$pin_dir" && sha256sum candidate.tar parent.tar >sources.sha256)
printf 'PIN=PASS\n'

printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 \
    "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-gui-pool-test.qcow2"
printf 'IMAGE=PASS\n'
~~~

В госте задайте `XGW_INPUT_DIR` с абсолютным путём к переданным файлам и `TEST_PY` из принятой среды Python 3.12 с pytest и PyQt6/QtSvg. Локальный HTTP работает через loopback. Каждая группа запускается в своём процессе и временном окружении.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?Укажите абсолютный путь к Python}" = /* && -x "$TEST_PY" ]]
[[ "${XGW_INPUT_DIR:?Укажите абсолютный путь к архивам}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
guest_interfaces=(/sys/class/net/*)
[[ "${#guest_interfaces[@]}" -eq 1 && "${guest_interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /tmp/xgw-gui-pool.XXXXXXXX)
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
for tree in candidate parent; do
    mkdir "$work/$tree"
    tar -xf "$XGW_INPUT_DIR/$tree.tar" -C "$work/$tree"
done
bash "$work/candidate/docs/helpers/noble_vm_baseline.sh" | tee "$work/packages.log"

run_suite() {
    local suite=$1 tree=$2 budget=$3 rc=0 envdir="$work/$1-env"
    shift 3
    mkdir -p -- "$envdir/home" "$envdir/tmp" "$envdir/runtime"
    (
        cd "$work/$tree"
        env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$envdir/home" TMPDIR="$envdir/tmp" \
            XDG_RUNTIME_DIR="$envdir/runtime" XGW_ROOT="$envdir/xgw" PYTHONPATH=.:src:tests \
            PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 QT_QPA_PLATFORM=offscreen \
            timeout -k 15s "$budget" "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider \
            -q --tb=short --basetemp "$envdir/pytest" --junitxml="$work/$suite.xml" "$@"
    ) >"$work/$suite.log" 2>&1 || rc=$?
    printf '%s RC=%s\n' "$suite" "$rc"
}
~~~

## B. Контракт и отличие от родителя

Перенесите тестовый файл в распаковку родителя и запустите три сценария. В двух случаях ожидаются падения на проверке пустого списка после смены режима или региона. В третьем родитель ждёт старый интервал опроса после получения новой сводки. На кандидате проверьте, что предыдущий запрос не добавляет строки после смены выбора, следующий ответ обновляет список, текст поиска сохраняется и повтор чтения после ошибки восстанавливает список.

~~~bash
cp -- "$work/candidate/tests/test_vpn_ui_dashboard.py" "$work/parent/tests/test_vpn_ui_dashboard.py"
run_suite BASELINE parent 5m tests/test_vpn_ui_dashboard.py -k pool_sidebar
run_suite READ candidate 5m tests/test_vpn_ui_dashboard.py -k pool_sidebar
~~~

## C. Регрессии

Выполните группы независимо. READ входит в DASHBOARD. QT проверяет запасной интерфейс и его прежний контракт FreePool. LISTING проверяет общие модели карточек. PANEL проверяет HTTP-контракты, согласованность кеша и прежние команды. Используйте фикстуры, локальный loopback и offscreen.

~~~bash
run_suite DASHBOARD candidate 12m tests/test_vpn_ui_dashboard.py
run_suite SIDEBAR candidate 12m tests/test_vpn_ui_sidebar.py
run_suite QT candidate 20m tests/test_gui_qt.py
run_suite LISTING candidate 10m tests/test_gui_listing.py
run_suite PANEL candidate 45m tests/test_panel.py
~~~

## D. Отчёт

После остановки VM сверьте хеш принятого образа. Опубликуйте `docs/reports/<UTC>_p2-gui-freepool-selection.md` в `docs/thinkcentre-updates` при любом исходе. Укажите ID, SHA ТЗ, кандидата, родителя и ветку с хешем бандла, SHA-256 образа и обоих архивов. Запишите PIN, IMAGE, PACKAGES, BASELINE, READ, DASHBOARD, SIDEBAR, QT, LISTING и PANEL. Сохраните локально логи и JUnit. В отчёт передайте счётчики по группам, первое сообщение при сбое и обезличенный результат сравнения родителя с кандидатом. Прогон выполняется без sudo. Рабочие службы, установка и настройки сохраняются в исходном состоянии.
