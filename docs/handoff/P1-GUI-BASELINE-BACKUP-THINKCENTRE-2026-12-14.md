# ThinkCentre · P1 · Новая копия рабочего кода для отката GUI

Flash, подготовьте новую приватную копию установленного кода XGW для точного отката. Предыдущий комплект успешно проверен в VM, но сохранённая копия прошлого окна недоступна. Новый помощник сверяет базовый код и системный юнит, собирает архив и фиксирует контрольную сумму после повторной сверки. Команды установки в этом задании не требуются. [Отчёт по комплекту окна](https://github.com/1521572-lang/xgw/blob/c0bead7b1488b161d5030982d3c34576f6266a0a/docs/reports/2026-12-14T0248Z_p1-gui-release-window-preflight.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-baseline-backup-2026-12-14-ce7804b5` |
| Кандидат помощника копии | `ce7804b518698155eee2106836619432e5c2a414` |
| Родитель и предок бандла | `49c1a92efb4a782cf80bcefe8134bd066233c73a` |
| Принятый помощник окна | `3f9256d03c17c9eda2a4a1f1b985f64602a15c8c` |
| Рабочая базовая ревизия | `1914cda32d140b71616a1557dafd83abffc46d3e` |
| Исходник готового Linux-архива | `d5026fb925b52c9f11c6c9590cfd45a9f559ad9e` |
| Ветка бандла | `refs/heads/test/p1-gui-baseline-backup-20261214` |
| SHA-256 бандла | `ad661cccb5fb27f58f2044368ff17f664d528689b4a604c50368f813541e2789` |
| SHA-256 Linux-архива | `0c87376020263c2374d5a9e2a5b9ddab073ea5bf48730cc98e046efddb1f8b63` |
| SHA-256 ранее принятого `window.tar` | `883d96cd3b4e40009c73d018949ba9551a9f1bc7e17a0c88c629f9d8ec17eefb` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |

## A. Закрепление на ThinkCentre

Из клона с доступом к GitHub укажите `TASK_SHA` коммита публикации карточки и `XGW_ACCEPTED_VM_IMAGE` с абсолютным путём к принятому qcow2. После закрепления перенесите в гостя три исходных архива, `window.tar`, `sources.sha256` и принятый Linux-архив. Запустите производный диск без сетевого адаптера, например с `-nic none`.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
[[ "$task" =~ ^[0-9a-f]{40}$ ]]
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите путь к принятому qcow2}
[[ "$image" = /* && -f "$image" ]]
code=ce7804b518698155eee2106836619432e5c2a414
parent=49c1a92efb4a782cf80bcefe8134bd066233c73a
previous=3f9256d03c17c9eda2a4a1f1b985f64602a15c8c
ref=refs/heads/test/p1-gui-baseline-backup-20261214
card=docs/handoff/P1-GUI-BASELINE-BACKUP-THINKCENTRE-2026-12-14.md
artifact=docs/handoff/artifacts/xgw-p1-gui-baseline-backup.bundle
repo=$(git rev-parse --show-toplevel)
pin_dir=$(mktemp -d /var/tmp/xgw-gui-backup-pin.XXXXXXXX)
git -c http.version=HTTP/1.1 -C "$repo" fetch --no-tags origin "$task" "$parent"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$card")" = "$task"
test "$(git -C "$repo" log -1 --format=%H "$task" -- "$artifact")" = "$task"
git -C "$repo" show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' ad661cccb5fb27f58f2044368ff17f664d528689b4a604c50368f813541e2789 \
    "$pin_dir/code.bundle" | sha256sum --strict -c -
git -C "$repo" bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git -C "$repo" fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$code"
test "$(git -C "$repo" rev-parse "$code^")" = "$parent"
git -C "$repo" merge-base --is-ancestor "$previous" "$parent"
git -C "$repo" diff --quiet "$previous" "$parent" -- src android vpn_ui tests packaging pyproject.toml .github docs/helpers
expected=$(printf '%s\n' docs/helpers/proton_code_backup.py tests/test_proton_code_backup.py)
test "$(git -C "$repo" diff --name-only "$parent" "$code")" = "$expected"
git -C "$repo" diff --quiet "$previous" "$code" -- src vpn_ui packaging config.example.toml pyproject.toml
git -C "$repo" archive --format=tar --output="$pin_dir/window.tar" "$previous" \
    src docs/helpers/proton_code_live.py docs/helpers/proton_code_rehearsal.py \
    docs/helpers/install_code_live.py docs/helpers/install_code_readiness.py \
    docs/helpers/install_code_runtime.py
printf '%s  %s\n' 883d96cd3b4e40009c73d018949ba9551a9f1bc7e17a0c88c629f9d8ec17eefb "$pin_dir/window.tar" | sha256sum --strict -c -
git -C "$repo" archive -o "$pin_dir/candidate.tar" "$code"
git -C "$repo" archive -o "$pin_dir/parent.tar" "$parent"
git -C "$repo" archive -o "$pin_dir/installed-base.tar" "1914cda32d140b71616a1557dafd83abffc46d3e"
(cd "$pin_dir" && sha256sum candidate.tar parent.tar installed-base.tar window.tar >sources.sha256)
printf 'PIN=PASS\n'

printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 \
    "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-gui-backup-test.qcow2"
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
work=$(mktemp -d /tmp/xgw-gui-backup.XXXXXXXX)
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
for tree in candidate parent installed-base; do
    mkdir "$work/$tree"
    tar -xf "$XGW_INPUT_DIR/$tree.tar" -C "$work/$tree"
done
bash "$work/candidate/docs/helpers/noble_vm_baseline.sh" | tee "$work/packages.log"
~~~

## B. Приёмка помощника и отдельные группы

Выполните группы в госте отдельными процессами с отдельными журналами. BACKUP проверяет создание архива и его прав, несовпадение базы или юнита и правку во время сверки. INSTALL получил отдельный бюджет с учётом длительных проверок записи на диск.

~~~bash
run_suite() {
    local name=$1 limit=$2 rc=0 envdir="$work/$1-env"
    shift 2
    mkdir -p -- "$envdir/home" "$envdir/tmp" "$envdir/runtime" "$envdir/xgw"
    (cd "$work/candidate" &&
        env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$envdir/home" TMPDIR="$envdir/tmp" \
            XDG_RUNTIME_DIR="$envdir/runtime" XGW_ROOT="$envdir/xgw" PYTHONPATH=.:src:tests \
            PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 QT_QPA_PLATFORM=offscreen \
            timeout -k 15s "$limit" "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider \
            -vv --tb=short -o faulthandler_timeout=300 --basetemp "$envdir/pytest" \
            --junitxml="$work/$name.xml" "$@") >"$work/$name.log" 2>&1 || rc=$?
    printf '%s RC=%s\n' "$name" "$rc"
}
run_suite BACKUP 10m tests/test_proton_code_backup.py
run_suite WINDOW 15m tests/test_proton_code_live.py
run_suite PACKAGING 15m tests/test_build_release.py
run_suite INSTALL 90m tests/test_install.py
~~~

## C. Полный возврат из копии в госте

Разверните `installed-base.tar` в отдельный префикс через `stage` и добавьте в префикс системный юнит `xgw.service` из этой же ревизии, как в фазе C ТЗ `d9e24472`. Для этого задания вместо ручного создания tar используйте новый помощник. Свежий каталог `$work/backup` должен принадлежать пользователю и иметь права 0700. `$work/installed-prefix` — тестовый префикс.

~~~bash
mkdir -m 700 -- "$work/backup"
(
    cd "$work/candidate"
    "$TEST_PY" -B -m docs.helpers.proton_code_backup \
        --baseline "$work/installed-base" --root "$work/installed-prefix" --output "$work/backup"
) | tee "$work/capture.log"
capture_dir=$(sed -n 's/^BACKUP=PASS DIR=//p' "$work/capture.log")
test -n "$capture_dir"
(cd "$capture_dir" && sha256sum --strict -c current-payload.tar.sha256)
~~~

Возьмите распаковку принятого Linux-архива с закреплённой суммой и повторите `proton_code_rehearsal --backup "$capture_dir/current-payload.tar"` с ней в качестве `--source`. Ожидаются 635 файлов при временной установке и возврат базового кода с неизменными тестовыми настройками, юнитом и БД. Оба исхода укажите отдельно.

## D. Новая копия рабочего кода на ThinkCentre

Из новой распаковки закреплённого кандидата создайте приватный каталог для копии, например `mktemp -d` под домашним каталогом с `umask 077`. Используйте распаковку закреплённой базовой ревизии `1914cda3`, а в аргументе `--root` укажите `/`. Помощник только читает установленный код и юнит, включает их в новый архив и фиксирует SHA-256 после повторной сверки. Команды запуска, остановки, установки и миграции в этом задании отсутствуют.

Сразу сверьте созданную пару `current-payload.tar` и `current-payload.tar.sha256`. Контрольную сумму сохраните и в отдельной приватной записи для будущего окна. Повторите `tar --compare --numeric-owner --directory=/` в режиме чтения. При несовпадении базы или отказе доступа укажите HOST=BLOCKED и первую причину. Приватный путь, контрольную сумму копии и архив передавайте только внутри машины.

## E. Отчёт

После остановки VM сверьте хеш принятого образа. Опубликуйте `docs/reports/<UTC>_p1-gui-baseline-backup.md` в `docs/thinkcentre-updates` при любом исходе. Укажите ID, SHA ТЗ, кандидата, родителя и базовой ревизии, SHA-256 бандла, Linux-архива, `window.tar` и qcow2. Запишите PIN, IMAGE, PACKAGES, BACKUP, WINDOW, PACKAGING, INSTALL, FIXTURE_CAPTURE, EXACT_ROLLBACK и HOST с наличием отдельной записи контрольной суммы. Результат HOST относится к подготовке копии. Рабочее окно укажите отдельным статусом.
