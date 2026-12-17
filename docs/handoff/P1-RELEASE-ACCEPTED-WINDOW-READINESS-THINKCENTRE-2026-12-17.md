# ThinkCentre · P1 · Чтения перед рабочим окном для принятого архива

Linux-архив `23c5b49d` прошёл независимую проверку сборки и системную приёмку. Сверьте его с рабочей базой `1914cda3`, зарегистрированными юнитами, каталогом zapret2 1.0.9 и свежим состоянием шлюза. Помощник только читает рабочую систему и возвращает один JSON. Рабочее окно по-прежнему требует свежего HEALTHY и согласования владельцем. [Системная приёмка архива](https://github.com/1521572-lang/xgw/blob/b1bf3233df1b7af567fb1486e6ef80b318253464/docs/reports/2026-12-17T1545Z_p1-release-panel-system-r2.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-release-accepted-window-readiness-2026-12-17-765744f1` |
| Предыдущий отчёт очереди | `b1bf3233df1b7af567fb1486e6ef80b318253464` |
| Поставляемая ревизия | `23c5b49d3fc776ce72a826dabeb0e0a1fb8dc733` |
| Кандидат с помощником | `765744f1123b97aec7d426576b3a14d8f5c827e5` |
| Родитель и предок бандла | `9c45bba79006d2867d78083201369022695d7fc6` |
| Ветка бандла | `refs/heads/codex/release-accepted-window-readiness-20261217` |
| SHA-256 бандла | `0e8bbca0a3597c1ce93472bfe983deca7914a7c8e43431b4b6e29302f875910e` |
| SHA-256 candidate.tar | `a9e42c4aead3eef2b36cacecef5dbc9d7d176e3412f22217c80526779f3fb33f` |
| SHA-256 списка изменённых путей | `a98adf18768a5a883e69d1e7fa290f16fbad7152e052b8d47df47f196d519700` |
| Рабочая база | `1914cda32d140b71616a1557dafd83abffc46d3e` |
| SHA-256 baseline.tar | `f7e74d061394de0d5862bc598d8cf729982163088ec864592ade7b8a2b94a31d` |
| SHA-256 Linux-архива | `394c328c0261c0c50a125754241e440de7291d7a36bb41017a6222522b315439` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |

## A. Закрепление исходников

На хосте задайте полный `TASK_SHA` коммита публикации карточки и абсолютный `XGW_ACCEPTED_VM_IMAGE`. Передайте `candidate.tar`, `baseline.tar` и `sources.sha256` гостю на отдельном диске только для чтения. Запустите копию Ubuntu 24.04 без сетевого адаптера и ведите последовательный журнал с загрузки.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 && "$image" = /* && -f "$image" ]]
code=765744f1123b97aec7d426576b3a14d8f5c827e5
parent=9c45bba79006d2867d78083201369022695d7fc6
report=b1bf3233df1b7af567fb1486e6ef80b318253464
ref=refs/heads/codex/release-accepted-window-readiness-20261217
card=docs/handoff/P1-RELEASE-ACCEPTED-WINDOW-READINESS-THINKCENTRE-2026-12-17.md
artifact=docs/handoff/artifacts/xgw-p1-release-accepted-window-readiness.bundle
pin_dir=$(mktemp -d /tmp/xgw-release-accepted-window-readiness-pins.XXXXXXXX)
git fetch --no-tags origin "$task"
git cat-file -e "$parent^{commit}" || git fetch --no-tags origin "$parent"
git merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$file")" = "$task"
done
git show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' 0e8bbca0a3597c1ce93472bfe983deca7914a7c8e43431b4b6e29302f875910e "$pin_dir/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin_dir/changed-files.txt"
printf '%s  %s\n' a98adf18768a5a883e69d1e7fa290f16fbad7152e052b8d47df47f196d519700 "$pin_dir/changed-files.txt" | sha256sum --strict -c -
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/candidate.tar" "$code"
baseline=1914cda32d140b71616a1557dafd83abffc46d3e
git cat-file -e "$baseline^{commit}" || git fetch --no-tags origin "$baseline"
git diff --exit-code 23c5b49d3fc776ce72a826dabeb0e0a1fb8dc733 "$code" -- packaging src vpn_ui third_party pyproject.toml config.example.toml
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/baseline.tar" "$baseline"
printf '%s  %s\n' a9e42c4aead3eef2b36cacecef5dbc9d7d176e3412f22217c80526779f3fb33f candidate.tar \
    f7e74d061394de0d5862bc598d8cf729982163088ec864592ade7b8a2b94a31d baseline.tar >"$pin_dir/sources.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
git show 5644b5528aecd11b822af64de93e36363aadd1c9:docs/helpers/noble_vm_shutdown.py >"$pin_dir/shutdown.py"
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-release-accepted-window-readiness.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

Добавлены `docs/helpers/release_archive_window_readiness.py` и `tests/test_release_archive_window_readiness.py`. На входах сохраните Linux-архив после проверки SHA-256. Если файл удалён, пересобирайте из `candidate.tar` в обычной пользовательской среде Ubuntu 24.04 amd64 по предыдущему ТЗ и сверяйте точные байты. [Команды сборки](https://github.com/1521572-lang/xgw/blob/a6688e254f2d0dddf7e08855ed986897813aa4ef/docs/handoff/P1-INSTALL-PANEL-ASSETS-THINKCENTRE-2026-12-17.md#c-нативная-сборка).

## B. Контракты в одноразовой VM

В госте задайте TEST_PY и XGW_INPUT_DIR на Python 3.12 с pytest и диск входов. Выполните блок обычным пользователем. Ожидаются три сценария в TARGET и прежние проверки чтения в REGRESSION.


~~~bash
set -euo pipefail
umask 077
[[ "$EUID" != 0 && "§{XGW_INPUT_DIR:?}" = /* && "§{TEST_PY:?}" = /* && -x "$TEST_PY" ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "§{#interfaces[@]}" -eq 1 && "§{interfaces[0]}" = /sys/class/net/lo ]]
work=$(mktemp -d /var/tmp/xgw-release-accepted-window-readiness.XXXXXXXX)
( cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256 )
mkdir -m 700 -- "$work/candidate"
tar -xf "$XGW_INPUT_DIR/candidate.tar" -C "$work/candidate"
cd "$work/candidate"
bash docs/helpers/noble_vm_baseline.sh 2>&1 | tee "$work/PACKAGES.log"
export PYTHONPATH=.:src:tests
export PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
run_tests() {
    local phase=$1 rc=0
    shift
    timeout -k 5s 12m "$TEST_PY" -B -P -u -m pytest -o addopts= -p no:cacheprovider \
        -ra --tb=short --junitxml="$work/$phase.xml" "$@" 2>&1 | tee "$work/$phase.log" || rc=$?
    printf '%s RC=%s\n' "$phase" "$rc"
}
run_tests TARGET tests/test_release_archive_window_readiness.py
run_tests REGRESSION tests/test_install_code_readiness.py tests/test_install_code_runtime.py \
    tests/test_zapret2_bundle.py
( cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256 )
~~~

## C. Чтения рабочего ThinkCentre

На ThinkCentre используйте pin_dir из A. Укажите PACKED_ARCHIVE, абсолютный путь к принятому артефакту. Команда работает обычным пользователем. Укажите только агрегаты из снимка, состояние установленного дерева, версию и состояние каталога, имена отличающихся юнитов и причины блокировки. Если считывание недоступно, укажите ограничение в отчёте. Применение из этого задания не запускается.

~~~bash
set -euo pipefail
umask 077
archive=§{PACKED_ARCHIVE:?Укажите абсолютный путь к принятому Linux-архиву}
[[ "$EUID" != 0 && "$archive" = /* && -f "$archive" ]]
( cd "$pin_dir" && sha256sum --strict -c -- sources.sha256 )
host_work=$(mktemp -d /var/tmp/xgw-release-accepted-window-host.XXXXXXXX)
for input in candidate baseline; do
    mkdir -m 700 -- "$host_work/$input"
    tar -xf "$pin_dir/$input.tar" -C "$host_work/$input"
done
env -i PATH=/usr/bin:/bin LANG=C.UTF-8 \
    PYTHONPATH="$host_work/candidate:$host_work/candidate/src" \
    /usr/bin/python3 -B -P -m docs.helpers.release_archive_window_readiness \
    --archive "$archive" --sha256 RELEASE_HASH \
    --baseline "$host_work/baseline" --root / \
    >"$host_work/READINESS.json" 2>"$host_work/READINESS.log"
printf 'READINESS=%s\n' "$host_work/READINESS.json"
~~~

Сопоставьте registered_units с предыдущим чтением, в котором четыре файла отличались от архива, без публикации их содержимого. Совпадение или различия влияют на подготовку рабочего окна. Отдельно укажите `blocked_by`и последние доступные счётчики шлюза. Пустой список означает, что перечисленные технические проверки прошли. Согласование отдельного окна остаётся за владельцем.

## D. Завершение гостя и отчёт

Выключите измеримого гостя одним `sudo -n systemctl poweroff` и дождитесь процесса QEMU в том же Bash. Дайте гостю до 180 секунд на штатное выключение. При тайм-ауте сохраните последовательный журнал. Подставьте на хосте фактические `QEMU_RC` и `XGW_SERIAL_LOG`.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-release-accepted-window-readiness.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
/usr/bin/python3 -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте один обезличенный `docs/reports/<UTC>_p1-release-accepted-window-readiness.md` при любом исходе. Укажите SHA ТЗ, кандидата, родителя и базы, SHA-256 входов, PIN, IMAGE, PACKAGES, TARGET, REGRESSION, READINESS, SHUTDOWN и APPLY=SKIPPED. Для первой незавершённой фазы укажите причину.
