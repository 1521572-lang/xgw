# ThinkCentre · P1 · Готовность выпуска Qt и ярлык текущего графического сеанса

Установка и откат архива `c85d1aa9…` приняты в VM. Сверьте готовность ThinkCentre только чтением перед отдельным согласованным окном. В графическом сеансе проверьте системный ярлык и разрешение идентификатора `xgw-panel.desktop` с учётом каталогов XDG. Сравните управляющие команды и адрес панели с системным ярлыком. Снимите актуальные классификации дерева, юнитов и состояния шлюза. `APPLY=SKIPPED`.

[Правила приоритета каталогов XDG](https://specifications.freedesktop.org/basedir/latest/) · [Идентификаторы Desktop Entry](https://specifications.freedesktop.org/desktop-entry/latest/file-naming.html)

[Системная приёмка архива](https://github.com/1521572-lang/xgw/blob/70a94b6a1de3d9c8e8bd5a66788cc27e55c6b5dd/docs/reports/2026-12-19T1201Z_p1-gui-search-results-focus-system.md) · [Предыдущая сверка юнитов](https://github.com/1521572-lang/xgw/blob/36c3f72837885f52b413ccf7d9b7cb59c626eb35/docs/reports/2026-12-18T2308Z_p1-gui-location-scroll-readiness.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-gui-session-desktop-readiness-2026-12-19-b3f7f908` |
| Предыдущий отчёт очереди | `70a94b6a1de3d9c8e8bd5a66788cc27e55c6b5dd` |
| Поставляемая ревизия | `a8046707e2c342f6b88f372a8ddee0c4e2516e44` |
| Кандидат с помощником | `b3f7f908a9753828bc440336496f5bba5505994b` |
| Родитель и предок бандла | `6e53fe603043c8529ccf43b8122fbf3fdf0a232a` |
| Ветка бандла | `refs/heads/codex/gui-session-desktop-readiness-20261219` |
| SHA-256 бандла | `a792c8d548270af4219ff4f6a318b612904b8feec4b412aa4015d686785d9f3f` |
| SHA-256 candidate.tar | `0180d7d92847db5d06fe7f2098728c587b401fffd1cd83e55aba6a6ae67d385f` |
| SHA-256 parent.tar | `7d226ec6557c3cb1eb61a1733c0e2d052dd8ea12e55ce365b6c348fd764b4985` |
| SHA-256 списка изменённых путей | `a98adf18768a5a883e69d1e7fa290f16fbad7152e052b8d47df47f196d519700` |
| Рабочая база | `1914cda32d140b71616a1557dafd83abffc46d3e` |
| SHA-256 baseline.tar | `f7e74d061394de0d5862bc598d8cf729982163088ec864592ade7b8a2b94a31d` |
| SHA-256 Linux-архива | `c85d1aa91cf8ba1a8a70ed0bb6972e4ebd368caa293a3bf49a8a8f8e0e6b93f3` |
| Размер Linux-архива | 2 210 722 байт |
| SHA-256 `locations.py` | `82bb557c9f5451b60d2d3d160882dbaad2d1760d0ea2bf629371b04e45888ed9` |
| SHA-256 `sidebar.py` | `af5a7835c24163c99275258fce3758dfc908d4f0d8c79d6189d4d55c70efe6aa` |
| SHA-256 исходников Linux-архива | `6ccbbaee216bc276471d3494fc5ac972f57bf87b180361a0a95d2bbaa251e182` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |

## A. Закрепление исходников

На хосте задайте полный `TASK_SHA` коммита публикации карточки и абсолютный `XGW_ACCEPTED_VM_IMAGE`. Передайте `candidate.tar`, `parent.tar`, `baseline.tar` и `sources.sha256` гостю на отдельном диске только для чтения. Запустите копию Ubuntu 24.04 без сетевого адаптера и ведите последовательный журнал с загрузки.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 && "$image" = /* && -f "$image" ]]
code=b3f7f908a9753828bc440336496f5bba5505994b
parent=6e53fe603043c8529ccf43b8122fbf3fdf0a232a
report=70a94b6a1de3d9c8e8bd5a66788cc27e55c6b5dd
ref=refs/heads/codex/gui-session-desktop-readiness-20261219
card=docs/handoff/P1-GUI-SESSION-DESKTOP-READINESS-THINKCENTRE-2026-12-19.md
artifact=docs/handoff/artifacts/xgw-p1-gui-session-desktop-readiness.bundle
pin_dir=$(mktemp -d /tmp/xgw-gui-session-desktop-readiness-pins.XXXXXXXX)
git -c http.version=HTTP/1.1 fetch --no-tags origin "$task"
git cat-file -e "$parent^{commit}" || git fetch --no-tags origin "$parent"
git merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$file")" = "$task"
done
git show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' a792c8d548270af4219ff4f6a318b612904b8feec4b412aa4015d686785d9f3f "$pin_dir/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin_dir/changed-files.txt"
printf '%s\n' docs/helpers/release_archive_window_readiness.py tests/test_release_archive_window_readiness.py |
    diff - "$pin_dir/changed-files.txt"
printf '%s  %s\n' a98adf18768a5a883e69d1e7fa290f16fbad7152e052b8d47df47f196d519700 "$pin_dir/changed-files.txt" | sha256sum --strict -c -
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/candidate.tar" "$code"
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/parent.tar" "$parent"
baseline=1914cda32d140b71616a1557dafd83abffc46d3e
release=a8046707e2c342f6b88f372a8ddee0c4e2516e44
for revision in "$baseline" "$release"; do
    git cat-file -e "$revision^{commit}" || git fetch --no-tags origin "$revision"
done
git diff --exit-code "$release" "$code" -- README.md pyproject.toml config.example.toml src packaging vpn_ui third_party
test "$(git show "$release:vpn_ui/xgw/locations.py" | sha256sum | cut -d' ' -f1)" = 82bb557c9f5451b60d2d3d160882dbaad2d1760d0ea2bf629371b04e45888ed9
test "$(git show "$release:vpn_ui/xgw/sidebar.py" | sha256sum | cut -d' ' -f1)" = af5a7835c24163c99275258fce3758dfc908d4f0d8c79d6189d4d55c70efe6aa
test "$(git -c tar.umask=0002 archive --format=tar "$release" | sha256sum | cut -d' ' -f1)" = 6ccbbaee216bc276471d3494fc5ac972f57bf87b180361a0a95d2bbaa251e182
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/baseline.tar" "$baseline"
printf '%s  %s\n' 0180d7d92847db5d06fe7f2098728c587b401fffd1cd83e55aba6a6ae67d385f candidate.tar \
    7d226ec6557c3cb1eb61a1733c0e2d052dd8ea12e55ce365b6c348fd764b4985 parent.tar \
    f7e74d061394de0d5862bc598d8cf729982163088ec864592ade7b8a2b94a31d baseline.tar >"$pin_dir/sources.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
git show 5644b5528aecd11b822af64de93e36363aadd1c9:docs/helpers/noble_vm_shutdown.py >"$pin_dir/shutdown.py"
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-gui-session-desktop-readiness.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

Проверьте сохранённый Linux-архив по сумме из таблицы. Если он недоступен, воспроизведите две сборки из `a8046707` по разделу B ТЗ `c71b13a4`. Для этого создайте `candidate.tar` командой `git -c tar.umask=0002 archive --format=tar "$release"` и сверьте хеш исходников из таблицы. [Приёмка сборки](https://github.com/1521572-lang/xgw/blob/c71b13a4be99d89315f0707737a9bca7a6cc68ca/docs/handoff/P1-GUI-SEARCH-RESULTS-FOCUS-RELEASE-THINKCENTRE-2026-12-19.md).

## B. Контракты в одноразовой VM

В госте задайте `TEST_PY` и `XGW_INPUT_DIR` на Python 3.12 с pytest и диск входов. Выполните блок обычным пользователем. Ожидаются BASELINE с подтверждением неполноты старой сверки, TARGET 53/53 и REGRESSION 92/92. В фикстуре родителя создайте корректный системный ярлык и скрытый пользовательский ярлык с тем же ID. Старая проверка сообщает MATCH для системного файла. На кандидате проверьте 11 сценариев разрешения ID, включая пользовательский приоритет, другой адрес, скрытый ярлык, неоднозначность двух имён, отсутствие ID и совпадающую копию. Проверьте три варианта каталогов XDG по умолчанию и при переопределении. В отчёт включайте только классификации. Фикстуры проверяют отсутствие изменений файлов.


~~~bash
set -euo pipefail
umask 077
[[ "$EUID" != 0 && "${XGW_INPUT_DIR:?}" = /* && "${TEST_PY:?}" = /* && -x "$TEST_PY" ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" = /sys/class/net/lo ]]
[[ "$(findmnt -n -o OPTIONS --target "$XGW_INPUT_DIR")" =~ (^|,)ro(,|$) ]]
work=$(mktemp -d /var/tmp/xgw-gui-session-desktop-readiness.XXXXXXXX)
( cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256 )
for tree in candidate parent; do
    mkdir -m 700 -- "$work/$tree"
    tar -xf "$XGW_INPUT_DIR/$tree.tar" -C "$work/$tree"
done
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
    return "$rc"
}
baseline_rc=0
(
    cd "$work/parent"
    "$TEST_PY" -B -P - "$work/legacy-root" <<'PY'
import sys
from pathlib import Path

from docs.helpers.release_archive_window_readiness import desktop_entrypoints
from xgw.install import DESKTOP_ENTRY, LAUNCHER
from xgw.paths import Paths

root = Path(sys.argv[1])
paths = Paths(root)
paths.launcher.parent.mkdir(parents=True)
paths.launcher.write_text(LAUNCHER.format(lib=paths.lib_dir.as_posix()), encoding="utf-8")
paths.launcher.chmod(0o755)
entry = DESKTOP_ENTRY.format(launcher=paths.launcher.as_posix(), icon="xgw",
                             url="http://127.0.0.1:48921/")
paths.desktop_file.parent.mkdir(parents=True)
paths.desktop_file.write_text(entry, encoding="utf-8")
override = root / "home/test/.local/share/applications/xgw-panel.desktop"
override.parent.mkdir(parents=True)
override.write_text(entry.replace("Type=Application", "Type=Application\nHidden=true"),
                    encoding="utf-8")
assert desktop_entrypoints(root) == {"launcher": "MATCH", "desktop_file": "MATCH"}
assert "Hidden=true" in override.read_text()
print("BASELINE=PASS SYSTEM_MATCH_WITH_HIDDEN_OVERRIDE")
PY
) 2>&1 | tee "$work/BASELINE.log" || baseline_rc=$?
target_rc=0
regression_rc=0
run_tests TARGET tests/test_release_archive_window_readiness.py || target_rc=$?
run_tests REGRESSION tests/test_install_code_readiness.py tests/test_install_code_runtime.py \
    tests/test_zapret2_bundle.py || regression_rc=$?
( cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256 )
[[ "$baseline_rc" -eq 0 && "$target_rc" -eq 0 && "$regression_rc" -eq 0 ]]
~~~

## C. Чтения рабочего ThinkCentre

На ThinkCentre используйте `pin_dir` из A. Укажите `PACKED_ARCHIVE`, абсолютный путь к принятому артефакту. Команда работает обычным пользователем в том же сеансе, где планируется пользоваться XGW. Она считывает файлы, эффективные юниты и снимок демона без запуска установленного `xgw` или ярлыка. Используйте окружение именно планируемого графического сеанса, включая HOME, XDG_DATA_HOME и XDG_DATA_DIRS. Если окружение графического сеанса недоступно, отметьте SESSION_DESKTOP=BLOCKED и выполните остальные чтения без параметра `--session-desktop-entrypoint`. Сохраните локальный JSON. В отчёт перенесите классификации `desktop_entrypoints`, `session_desktop_entrypoint`, состояния дерева и каталога, `registered_units`, `systemd`, `daemon_snapshot`, агрегаты снимка, причины `blocked_by` и имена директив из `unit_directives`. Значения параметров, адрес и порт панели, содержимое команды и ярлыка, PID, `InvocationID`, времена запуска и приватные данные остаются локально. При недоступности чтения отметьте затронутую фазу.

~~~bash
set -euo pipefail
umask 077
archive=${PACKED_ARCHIVE:?Укажите абсолютный путь к принятому Linux-архиву}
[[ "$EUID" != 0 && "$archive" = /* && -f "$archive" ]]
[[ "$(stat -c %s -- "$archive")" -eq 2210722 ]]
( cd "$pin_dir" && sha256sum --strict -c -- sources.sha256 )
host_work=$(mktemp -d /var/tmp/xgw-gui-session-desktop-readiness-host.XXXXXXXX)
for input in candidate baseline; do
    mkdir -m 700 -- "$host_work/$input"
    tar -xf "$pin_dir/$input.tar" -C "$host_work/$input"
done
env -i PATH=/usr/bin:/bin LANG=C.UTF-8 \
    HOME="$HOME" XDG_DATA_HOME="${XDG_DATA_HOME-}" XDG_DATA_DIRS="${XDG_DATA_DIRS-}" \
    PYTHONPATH="$host_work/candidate:$host_work/candidate/src" \
    /usr/bin/python3 -B -P -m docs.helpers.release_archive_window_readiness \
    --archive "$archive" --sha256 c85d1aa91cf8ba1a8a70ed0bb6972e4ebd368caa293a3bf49a8a8f8e0e6b93f3 \
    --baseline "$host_work/baseline" --root / --systemd --unit-directives --desktop-entrypoints \
    --session-desktop-entrypoint \
    >"$host_work/READINESS.json" 2>"$host_work/READINESS.log"
printf 'READINESS=%s\n' "$host_work/READINESS.json"
~~~

Для `desktop_entrypoints.launcher=MATCH` должны совпасть байты команды, созданной установщиком для системного префикса, и доступ на исполнение. Для `desktop_entrypoints.desktop_file=MATCH` проверьте команды окна, браузера и повторного входа и одинаковый адрес панели на loopback для окна и браузера. Любое другое значение укажите дословно. `MISSING`, `UNCONFIRMED`, `DIFFERENT` и `NOT_EXECUTABLE` дают соответствующий блокировщик `XGW_LAUNCHER_NOT_CONFIRMED` или `XGW_DESKTOP_ENTRY_NOT_CONFIRMED`. При `SYSTEMD_UNIT_DIRECTIVES_UNCONFIRMED` укажите, какой фрагмент или какая из двух сторон сравнения осталась неподтверждённой. В `session_desktop_entrypoint` укажите `state` и `source` без путей и адресов. Совпадающая копия может иметь `source=override`, поскольку проверяются команды и адрес панели. Любое состояние кроме MATCH добавляет `XGW_SESSION_DESKTOP_ENTRY_NOT_CONFIRMED`. Сопоставьте юниты с предыдущей сверкой и сообщите свежие `daemon_snapshot` и `blocked_by`. Рабочая установка ждёт свежего `HEALTHY` и отдельного согласования.

## D. Завершение гостя и отчёт

Выключите измеримого гостя одним `sudo -n systemctl poweroff` и дождитесь процесса QEMU в том же Bash. Дайте гостю до 480 секунд на штатное выключение. При тайм-ауте сохраните последовательный журнал. Подставьте на хосте фактические `QEMU_RC` и `XGW_SERIAL_LOG`.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-gui-session-desktop-readiness.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
/usr/bin/python3 -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте один обезличенный `docs/reports/<UTC>_p1-gui-session-desktop-readiness.md` при любом исходе. Укажите SHA ТЗ, предыдущего отчёта, кандидата, родителя и базы, SHA-256 входов, PIN, IMAGE, PACKAGES, BASELINE, TARGET, REGRESSION, READINESS, DESKTOP_ENTRYPOINTS, SESSION_DESKTOP, SYSTEMD, UNIT_DIRECTIVES, SHUTDOWN и APPLY=SKIPPED. Для UNIT_DIRECTIVES дайте сравнение с обеими ревизиями и отдельно отметьте неразобранные фрагменты. Для первой незавершённой фазы укажите причину.
