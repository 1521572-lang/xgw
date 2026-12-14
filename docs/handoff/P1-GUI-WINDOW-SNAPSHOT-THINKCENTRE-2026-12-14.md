# ThinkCentre · P1 · Снимок состояния шлюза перед окном GUI

Flash, снимите обезличенный статус watchdog перед повтором окна GUI. Шлюз ранее сообщил `DEGRADED` при работающих DHCP, перехвате и HTTPS. Новый режим читает готовый снимок и показывает свежесть, количество отвечающих участников и причины, по которым снимок ещё не подходит для окна. Положительные отметки скана запасных показывают последний записанный результат проверки. [Отчёт об отложенном окне](https://github.com/1521572-lang/xgw/blob/08324bd4df80ad4e37d5f9efdf2e1c87a84b9b6e/docs/reports/2026-12-14T0452Z_p1-gui-live-window.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-window-snapshot-2026-12-14-d6d0674c` |
| Кандидат диагностики | `d6d0674ccc1f63233f8cc3476dbfb1ae33572349` |
| Родитель и предок бандла | `363195cf3885eb0e3c977ab44691600f94797b63` |
| ТЗ установки, ожидающее окна | `6e234c3b39d5a44c7ba1280af50bf37ddfb9e883` |
| Исходник принятого Linux-архива | `d5026fb925b52c9f11c6c9590cfd45a9f559ad9e` |
| Принятый помощник установки | `3f9256d03c17c9eda2a4a1f1b985f64602a15c8c` |
| Ветка бандла | `refs/heads/test/p1-gui-window-snapshot-20261214` |
| SHA-256 бандла | `176a9b65887e9732f1147daf03ff5f27d4064c1ec93c7bd42065fe00f1685ace` |
| SHA-256 Linux-архива | `0c87376020263c2374d5a9e2a5b9ddab073ea5bf48730cc98e046efddb1f8b63` |
| SHA-256 принятого `window.tar` | `883d96cd3b4e40009c73d018949ba9551a9f1bc7e17a0c88c629f9d8ec17eefb` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление на ThinkCentre

Из клона с доступом к GitHub укажите полный `TASK_SHA` коммита публикации карточки и абсолютный `XGW_ACCEPTED_VM_IMAGE`. Перенесите в гостя `candidate.tar` и `candidate.tar.sha256`. Загрузите производный диск без сетевого адаптера.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите путь к принятому qcow2}
[[ "$image" = /* && -f "$image" ]]
code=d6d0674ccc1f63233f8cc3476dbfb1ae33572349
parent=363195cf3885eb0e3c977ab44691600f94797b63
ref=refs/heads/test/p1-gui-window-snapshot-20261214
card=docs/handoff/P1-GUI-WINDOW-SNAPSHOT-THINKCENTRE-2026-12-14.md
artifact=docs/handoff/artifacts/xgw-p1-gui-window-snapshot.bundle
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-window-state-pin.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$artifact")" = "$task"
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 176a9b65887e9732f1147daf03ff5f27d4064c1ec93c7bd42065fe00f1685ace "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
expected=$(printf '%s\n' docs/helpers/install_code_runtime.py tests/test_install_code_runtime.py)
test "$(git -C "$repo" diff --name-only "$parent" "$code")" = "$expected"
git -C "$repo" diff --quiet d5026fb925b52c9f11c6c9590cfd45a9f559ad9e "$code" -- src vpn_ui packaging config.example.toml
git -C "$repo" archive -o "$pin_dir/candidate.tar" "$code"
(cd "$pin_dir" && sha256sum candidate.tar >candidate.tar.sha256)
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 \
    "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-window-state-test.qcow2"
printf 'IMAGE=PASS\n'
~~~

## B. Изолированная проверка

В госте задайте `XGW_INPUT_DIR` и `TEST_PY` как абсолютные пути к входным файлам и Python с pytest. Ожидаются 17 случаев в RUNTIME, включая 8 новых. При `DEGRADED` код выхода CLI равен 1, причины и числа доступны в JSON. При свежем `HEALTHY` с подтверждёнными полями код 0. Прочие режимы проверки установки должны пройти с прежними результатами.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
guest_interfaces=(/sys/class/net/*)
[[ "${#guest_interfaces[@]}" -eq 1 && "${guest_interfaces[0]}" == /sys/class/net/lo ]]
work=$(mktemp -d /tmp/xgw-window-state.XXXXXXXX)
mkdir -p "$work/candidate"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c candidate.tar.sha256)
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
run_suite RUNTIME tests/test_install_code_runtime.py
run_suite WINDOW tests/test_proton_code_live.py tests/test_proton_code_backup.py
run_suite LOGIN tests/test_panel.py -k 'login or without_session'
~~~

## C. Чтение шлюза

На ThinkCentre из проверенной распаковки выполните обычным пользователем `PYTHONPATH=.:src python3 -B -P -m docs.helpers.install_code_runtime gui-snapshot`. Снимите результат повторно после следующего штатного обновления статуса. В отчёт допустимы только поля этой команды. Сообщите, остался ли `DEGRADED`, изменилось ли число отвечающих участников и пришёл ли свежий `HEALTHY`. При стабильном `DEGRADED` оставьте окно отложенным. Результат `ready=true` относится к снимку. Для установки всё ещё требуется согласование владельца и проверки ТЗ `6e234c3b`.

Уточнение для приёмки Web. Вход открывается через корень панели `/` в чистой сессии, а одноразовый переход использует `/?login=…`. Проверка без cookie ожидает 200 и страницу входа на `/`, 401 на `/api/state`. Запрос `/login` штатно возвращает 404. Во время чтения состояния выпускать одноразовый код не требуется.

## D. Отчёт

После остановки VM сверьте хеш принятого образа. Опубликуйте `docs/reports/<UTC>_p1-gui-window-snapshot.md` с SHA текущего ТЗ и ТЗ установки, кандидата, родителя и бандла. Отметьте PIN, IMAGE, PACKAGES, RUNTIME, WINDOW, LOGIN, HOST_SNAPSHOT и статус согласования окна. Зафиксируйте только сводные коды и счётчики. Подготовка копии, перезапуск, ручные пробы серверов и установка в этом задании не требуются.
