# ThinkCentre · P1 · Пауза демона при восстановлении файлов XGW

Проверьте повтор установки после прерванной замены файлов. Если в журнале сохранено восстановление и демон активен, остановка должна завершиться до первого изменения файлов. При ошибке восстановления журнал и резерв остаются для повтора, запуск демона откладывается. После успешного восстановления и отдельной ошибки подготовки демон может снова запуститься с прежними файлами. [Приёмка файлового отката](https://github.com/1521572-lang/xgw/blob/c2446d47cd57dc88d1c65b947a60d385236e0f48/docs/reports/2026-12-17T0925Z_p1-release-archive-rollback-r2.md).

| Поле | Закреплённое значение |
| --- | --- |
| ID | `p1-install-code-recovery-pause-2026-12-17-a4fc89c2` |
| Предыдущий отчёт очереди | `8aa0b9128d520ac970d3193f421b98a91c065594` |
| Кандидат | `a4fc89c2c566f22049ecc80899aeadf0be95beca` |
| Родитель и предок бандла | `a59f7d4427055f5faac76a6b0c6ed3cd75b44d31` |
| Ветка бандла | `refs/heads/codex/install-code-recovery-pause-20261217` |
| SHA-256 бандла | `ec2c68742ce7fc9499bd42eb90b7984529338383fc01a9e175d13f478edd9da7` |
| SHA-256 candidate.tar | `81c5ad4dc97569c13e6e866bd749b4ad254c34983a78e3aaaadd47fe59bcbbc0` |
| SHA-256 parent.tar | `0a6fbde39a7063a879accd2655340118eec248cd0c3cea1cb97c52b05fb7604c` |
| SHA-256 списка изменённых путей | `376a9ba464a5a4e8729b49459bbb7c9907c93b62987734f95a0ce9bd2eda8338` |
| SHA-256 принятого qcow2 | `b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747` |
| Помощник завершения VM | `5644b5528aecd11b822af64de93e36363aadd1c9` |

## A. Закрепление исходников

На хосте задайте полный `TASK_SHA` коммита публикации карточки и абсолютный `XGW_ACCEPTED_VM_IMAGE`. Передайте `candidate.tar`, `parent.tar` и `sources.sha256` гостю на отдельном диске только для чтения. Запустите копию Ubuntu 24.04 без сетевого адаптера и ведите последовательный журнал с загрузки.

~~~bash
set -euo pipefail
umask 077
task=${TASK_SHA:?Укажите полный SHA ТЗ}
image=${XGW_ACCEPTED_VM_IMAGE:?Укажите принятый qcow2}
[[ "$task" =~ ^[0-9a-f]{40}$ && "$EUID" != 0 && "$image" = /* && -f "$image" ]]
code=a4fc89c2c566f22049ecc80899aeadf0be95beca
parent=a59f7d4427055f5faac76a6b0c6ed3cd75b44d31
report=8aa0b9128d520ac970d3193f421b98a91c065594
ref=refs/heads/codex/install-code-recovery-pause-20261217
card=docs/handoff/P1-INSTALL-CODE-RECOVERY-PAUSE-THINKCENTRE-2026-12-17.md
artifact=docs/handoff/artifacts/xgw-p1-install-code-recovery-pause.bundle
pin_dir=$(mktemp -d /tmp/xgw-install-code-recovery-pause-pins.XXXXXXXX)
git fetch --no-tags origin "$task"
git cat-file -e "$parent^{commit}" || git fetch --no-tags origin "$parent"
git merge-base --is-ancestor "$report" "$task"
for file in "$card" "$artifact"; do
    test "$(git log -1 --format=%H "$task" -- "$file")" = "$task"
done
git show "$task:$artifact" >"$pin_dir/code.bundle"
printf '%s  %s\n' ec2c68742ce7fc9499bd42eb90b7984529338383fc01a9e175d13f478edd9da7 "$pin_dir/code.bundle" | sha256sum --strict -c -
git bundle verify "$pin_dir/code.bundle"
test "$(git bundle list-heads "$pin_dir/code.bundle")" = "$code $ref"
git fetch --no-tags "$pin_dir/code.bundle" "$ref"
test "$(git rev-parse FETCH_HEAD)" = "$code"
test "$(git rev-parse "$code^")" = "$parent"
git diff --name-only "$parent" "$code" >"$pin_dir/changed-files.txt"
printf '%s  %s\n' 376a9ba464a5a4e8729b49459bbb7c9907c93b62987734f95a0ce9bd2eda8338 "$pin_dir/changed-files.txt" | sha256sum --strict -c -
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/candidate.tar" "$code"
git -c tar.umask=0002 archive --format=tar -o "$pin_dir/parent.tar" "$parent"
printf '%s  %s\n' 81c5ad4dc97569c13e6e866bd749b4ad254c34983a78e3aaaadd47fe59bcbbc0 candidate.tar \
    0a6fbde39a7063a879accd2655340118eec248cd0c3cea1cb97c52b05fb7604c parent.tar >"$pin_dir/sources.sha256"
(cd "$pin_dir" && sha256sum --strict -c -- sources.sha256)
git show 5644b5528aecd11b822af64de93e36363aadd1c9:docs/helpers/noble_vm_shutdown.py >"$pin_dir/shutdown.py"
printf 'PIN=PASS\n'
printf '%s  %s\n' b87f0ac5606a603e676aeb821a3df5a70746e3d5476f4bca6287d6ac0cc4d747 "$image" >"$pin_dir/accepted-image.sha256"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
qemu-img create -f qcow2 -F qcow2 -b "$image" "$pin_dir/noble-install-code-recovery-pause.qcow2"
printf 'IMAGE=PASS WORK=%s\n' "$pin_dir"
~~~

Изменены `src/xgw/install.py` и `tests/test_install.py`.

## B. Воспроизведение и регрессия

В госте задайте TEST_PY на Python 3.12 с pytest, а XGW_INPUT_DIR на каталог диска входов. Выполните блок обычным пользователем. В BASELINE новый тест переносится в дерево родителя. Ожидаются три отказа по восстановлению либо порядку вызовов и один успешный сценарий с повреждённой записью. TARGET должен дать 4/4. В INSTALL и REGRESSION приведите число всех исходов, включая штатные пропуски.

~~~bash
set -euo pipefail
umask 077
[[ "${TEST_PY:?}" = /* && -x "$TEST_PY" && "${XGW_INPUT_DIR:?}" = /* && "$EUID" != 0 ]]
systemd-detect-virt --vm --quiet
interfaces=(/sys/class/net/*)
[[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" = /sys/class/net/lo && "$(uname -m)" = x86_64 ]]
work=$(mktemp -d /var/tmp/xgw-install-code-recovery-pause.XXXXXXXX)
printf 'WORK=%s\n' "$work"
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
for revision in parent candidate; do
    mkdir -m 700 -- "$work/$revision"
    tar -xf "$XGW_INPUT_DIR/$revision.tar" -C "$work/$revision"
done
cp -- "$work/candidate/tests/test_install.py" "$work/parent/tests/test_install.py"
cd "$work/candidate"
bash docs/helpers/noble_vm_baseline.sh 2>&1 | tee "$work/PACKAGES.log"
export PYTHONPATH=.:src:tests
export PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
run_tests() (
    revision=$1 phase=$2 rc=0
    shift 2
    cd "$work/$revision"
    timeout -k 5s 12m "$TEST_PY" -B -P -u -m pytest -o addopts= -p no:cacheprovider \
        -ra --tb=short --junitxml="$work/$phase.xml" "$@" 2>&1 | tee "$work/$phase.log" || rc=$?
    printf '%s RC=%s\n' "$phase" "$rc"
)
scenario=tests/test_install.py::test_reinstall_recovers_code_only_while_daemon_is_stopped
run_tests parent BASELINE "$scenario"
run_tests candidate TARGET "$scenario"
run_tests candidate INSTALL tests/test_install.py
run_tests candidate REGRESSION tests/test_install_code_live.py tests/test_install_code_readiness.py \
    tests/test_install_code_runtime.py tests/test_release_archive_rollback.py \
    tests/test_build_release.py
(cd "$XGW_INPUT_DIR" && sha256sum --strict -c -- sources.sha256)
~~~

Укажите отдельно четыре исхода. После успешного восстановления новый сбой подготовки должен вернуть `start` и прежние файлы. При отказе остановки остаются текущие файлы, резерв и журнал. При отказе переименования остаются журнал и резерв, повтор восстанавливает работоспособность. Повреждённая запись отклоняется до команд остановки и запуска. Фикстура проверяет сохранность настроек и запускаемого файла.

## C. Порядок восстановления с systemd в госте

В той же VM из обычной пользовательской сессии проверьте остановку временной службы. Служба выполняет только sleep. Префикс XGW расположен в рабочем каталоге задания. Если сеанс пользователя в госте не даёт доступ к менеджеру systemd, зафиксируйте NATIVE=BLOCKED и сохраните результаты B, чтобы было понятно, какая проверка осталась. [Руководство systemd-run для Ubuntu 24.04](https://manpages.ubuntu.com/manpages/noble/man1/systemd-run.1.html).

~~~bash
(
    set -euo pipefail
    [[ "$EUID" != 0 && "$work" = /var/tmp/xgw-install-code-recovery-pause.* ]]
    systemd-detect-virt --vm --quiet
    interfaces=(/sys/class/net/*)
    [[ "${#interfaces[@]}" -eq 1 && "${interfaces[0]}" = /sys/class/net/lo ]]
    if ! systemctl --user show-environment >/dev/null; then
        printf 'NATIVE=BLOCKED user-manager\n'
        exit 0
    fi
    unit="xgw-code-recovery-${work##*.}.service"
    trap 'systemctl --user stop "$unit" 2>/dev/null || true' EXIT
    systemd-run --user --unit="$unit" --property=Type=exec /usr/bin/sleep 180
    systemctl --user is-active --quiet "$unit"
    cd "$work/candidate"
    PYTHONPATH=src timeout -k 5s 90s "$TEST_PY" -B -P - "$work/native" "$unit" <<'PY'
import os
import sys
from pathlib import Path
from unittest.mock import patch

from xgw.config import Config
from xgw.install import Installer
from xgw.net import cmd
from xgw.paths import Paths

root = Path(sys.argv[1])
unit = sys.argv[2]
paths = Paths(root=root)
target = paths.lib_dir / "xgw"
old = target.with_name("xgw.old")
old.mkdir(parents=True)
target.mkdir()
(old / "daemon.py").write_bytes(b"# previous generation\n")
(target / "daemon.py").write_bytes(b"# interrupted generation\n")

def state():
    return cmd.run(["systemctl", "--user", "is-active", unit], check=False).strip()

def runner(args, **kwargs):
    if (len(args) != 3 or args[0] != "systemctl" or args[2] != "xgw.service"
            or args[1] not in ("is-active", "stop")):
        raise RuntimeError(f"Unexpected installer command: {args}")
    return cmd.run(["systemctl", "--user", args[1], unit], **kwargs).strip()

class Probe(Installer):
    def _install_code(self, *, before_switch=None):
        assert (target / "daemon.py").read_bytes() == b"# previous generation\n"
        assert not self._code_pending().exists()

installer = Probe(Config(), paths, runner=runner)
installer._code_pending().write_text('{"package": true, "launcher": false}\n')
replace = os.replace
seen = []

def observe(source, destination, *args, **kwargs):
    if source == old and destination == target:
        seen.append(state())
    return replace(source, destination, *args, **kwargs)

assert state() == "active"
with patch("os.replace", side_effect=observe):
    installer._code(before_switch=installer._pause_daemon)
assert len(seen) == 1 and seen[0] in ("inactive", "failed", "unknown"), seen
assert not old.exists()
assert not target.with_name("xgw.new").exists()
print(f"NATIVE=PASS initial_state=active state_at_rename={seen[0]}")
PY
) 2>&1 | tee "$work/NATIVE.log"
~~~

## D. Завершение гостя и отчёт

Выключите измеримого гостя одним `sudo -n systemctl poweroff` и дождитесь процесса QEMU в том же Bash. Дайте гостю до 180 секунд на штатное выключение. При тайм-ауте сохраните последовательный журнал. Подставьте на хосте фактические `QEMU_RC` и `XGW_SERIAL_LOG`.

~~~bash
set -euo pipefail
[[ "${QEMU_RC:?}" =~ ^[0-9]+$ ]]
[[ "${XGW_SERIAL_LOG:?}" = /* && -f "$XGW_SERIAL_LOG" ]]
image_rc=0
qemu-img check -f qcow2 "$pin_dir/noble-install-code-recovery-pause.qcow2" \
    2>&1 | tee "$pin_dir/IMAGE-CHECK.log" || image_rc=$?
/usr/bin/python3 -B -P "$pin_dir/shutdown.py" --serial-log "$XGW_SERIAL_LOG" \
    --qemu-exit "$QEMU_RC" --image-check-exit "$image_rc" \
    | tee "$pin_dir/SHUTDOWN.json" || printf 'SHUTDOWN RC=%s\n' "$?"
sha256sum --strict -c "$pin_dir/accepted-image.sha256"
~~~

Опубликуйте один обезличенный `docs/reports/<UTC>_p1-install-code-recovery-pause.md` при любом исходе. Укажите SHA ТЗ, кандидата и родителя, SHA-256 бандла, обоих tar и списка изменённых путей. Приведите `PIN`, `IMAGE`, `PACKAGES`, `BASELINE`, `TARGET`, `INSTALL`, `REGRESSION`, `NATIVE`, `SHUTDOWN` и `APPLY=SKIPPED` для рабочего шлюза. Укажите причину первой незавершённой фазы. Сборку пакета и установку на шлюз в этом задании пропустите.
