# ThinkCentre · P2 · чтение статуса трея

Flash, проверьте `GET` и `HEAD /api/tray` на локальном стенде. Значок берёт состояние, версии ядер и основной сервер из снимка демона. Действующее ручное закрепление берётся из SQLite. При чтении трея запрос к Xray за выбором балансировщика больше не нужен. Обычная панель продолжает получать выбор балансировщика. Сводная приёмка предыдущего кандидата завершена. [Отчёт P1 R5](https://github.com/1521572-lang/xgw/blob/4ac7216854eebf2527670de93e9b0f311295b4a7/docs/reports/2026-12-13T1354Z_p1-noble-panel-integration-r5.md).

Токен трея и его локальная область действия сохраняются. Код входа браузера и срок cookie относятся к основной панели. Формат JSON, пустой ответ HEAD, команды трея и возврат после появления исправного снимка проверяются через существующие клиенты.

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p2-tray-status-read-2026-12-13-d6485016` |
| Кандидат | `d6485016a2512478de1d571e23ffd6f0e3c48229` |
| Родитель и предок бандла | `de74cb00137f21dc2c9148b166e83ebdb2ae47f2` |
| Принятый P1 R5 | `aa8e90d137e92682ade229674aef755a6793c519` |
| Ветка бандла | `refs/heads/test/p2-tray-status-read-20261213` |
| SHA-256 бандла | `988205edc9e85cd07bd634b7d16f32fc94d34f1b0eeb29eb921d655e8d8d175e` |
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
code=d6485016a2512478de1d571e23ffd6f0e3c48229
parent=de74cb00137f21dc2c9148b166e83ebdb2ae47f2
accepted=aa8e90d137e92682ade229674aef755a6793c519
ref=refs/heads/test/p2-tray-status-read-20261213
card=docs/handoff/P2-TRAY-STATUS-READ-THINKCENTRE-2026-12-13.md
artifact=docs/handoff/artifacts/xgw-p2-tray-status-read.bundle
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-tray-pin.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$artifact")" = "$task"
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 988205edc9e85cd07bd634b7d16f32fc94d34f1b0eeb29eb921d655e8d8d175e \
    "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
git -C "$repo" merge-base --is-ancestor "$accepted" "$parent"
git -C "$repo" diff --quiet "$accepted" "$parent" -- src android vpn_ui tests packaging
expected=$(printf '%s\n' src/xgw/watch/panel.py tests/test_tray.py)
test "$(git -C "$repo" diff --name-only "$parent" "$code")" = "$expected"
git -C "$repo" archive -o "$pin_dir/candidate.tar" "$code"
git -C "$repo" archive -o "$pin_dir/parent.tar" "$parent"
(cd "$pin_dir" && sha256sum candidate.tar parent.tar >sources.sha256)
printf 'PIN=PASS\n'

printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 \
    "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-tray-test.qcow2"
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
work=$(mktemp -d /tmp/xgw-tray.XXXXXXXX)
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

Для сравнения перенесите только новый тестовый файл в распаковку родителя. Ожидается один отказ по счётчику обращений к `_selected` на родителе, затем обе проверки на кандидате проходят. Сверьте, что на кандидате запрос для обычной панели по-прежнему читает выбор Xray, а GET и HEAD трея обходятся снимком. Проверьте выбор основного, закреплённый запасной, отработку недоступности и истечения закрепления, тумблер основного, сохранность снимка и повтор после восстановления.

~~~bash
cp -- "$work/candidate/tests/test_tray.py" "$work/parent/tests/test_tray.py"
run_suite BASELINE parent 5m \
    tests/test_tray.py::test_tray_reads_saved_status_without_querying_core_selection
run_suite READ candidate 5m \
    tests/test_tray.py::test_tray_reads_saved_status_without_querying_core_selection \
    tests/test_tray.py::test_tray_status_recovers_when_snapshot_is_restored
~~~

## C. Регрессии

Выполните группы независимо. READ входит в TRAY, учитывайте эти два случая один раз. В TRAY также проходят существующие сценарии старого клиента и обе команды трея. В PANEL проверьте прежние снимки и обычный выбор серверов, в QT_TRAY — открытие, доступность действий и опрос, в DASHBOARD — главное окно в обеих темах. Укажите причины пропусков. Для PANEL допускается прежний штатный пропуск живого Xray.

~~~bash
run_suite TRAY candidate 12m tests/test_tray.py
run_suite PANEL candidate 45m tests/test_panel.py
run_suite QT_TRAY candidate 12m tests/test_gui_qt.py -k tray
run_suite DASHBOARD candidate 12m tests/test_vpn_ui_dashboard.py
~~~

## D. Отчёт

После остановки VM сверьте хеш принятого образа. Опубликуйте `docs/reports/<UTC>_p2-tray-status-read.md` в `docs/thinkcentre-updates` при любом исходе. Укажите ID, SHA ТЗ, кандидата, родителя и ветку с хешем бандла, SHA-256 гостевого образа и обоих архивов. Запишите PIN, IMAGE, PACKAGES, BASELINE, READ, TRAY, PANEL, QT_TRAY и DASHBOARD, счётчики JUnit и первый сбой каждой фазы. Сохраните логи и JUnit локально, в отчёт передайте обезличенные данные. Прогон выполняется без sudo. Рабочие службы, установка и настройки сохраняются в исходном состоянии.
