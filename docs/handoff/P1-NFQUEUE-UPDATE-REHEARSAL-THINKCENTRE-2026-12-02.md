# ThinkCentre · P2-OBS-14 · репетиция обновления и отката NFQUEUE

Выполнить один прогон DeepSeek Harness на Ubuntu 24.04 LTS amd64. Применить принятый Linux-архив в двух временных корнях. Проверить штатную замену кода и восстановление прежних файлов после ошибки на последнем шаге. База стенда — родитель кандидата. Состав файлов рабочего шлюза и работоспособность служб после установки проверяются в согласованном окне.

Выполнить вручную от обычной учётной записи в приватном каталоге. Для запуска через автоматическую очередь нужна регистрация этой рецептуры на ThinkCentre. Использовать [закреплённый бандл](https://github.com/1521572-lang/xgw/blob/d4f72c68169ed9744390cbb59e3bd2c70effe1d2/docs/handoff/artifacts/xgw-p1-nfqueue-profile-delivery.bundle) и архив из [отчёта о нативной сборке](https://github.com/1521572-lang/xgw/blob/de373bd629d06479fc4a17a96e1fb4cbb0636483/docs/reports/2026-12-02T194800Z_p1-nfqueue-full-release.md).

## Закрепление

Выполнить из полного клона. При ошибке закрепления записать `PIN=FAIL` и прекратить прогон.

~~~bash
set -euo pipefail
umask 077
D=$(mktemp -d /tmp/xgw-nfqueue.XXXXXXXX)
TREE=$D/candidate
BASELINE=$D/baseline
mkdir "$TREE" "$BASELINE"
REPO=$(git rev-parse --show-toplevel)
git -C "$REPO" fetch origin refs/heads/docs/thinkcentre-updates
HEAD_SHA=$(git -C "$REPO" rev-parse FETCH_HEAD)
card=docs/handoff/P1-NFQUEUE-UPDATE-REHEARSAL-THINKCENTRE-2026-12-02.md
TASK=$(git -C "$REPO" log -1 --format=%H "$HEAD_SHA" -- "$card")
test -n "$TASK"
bundle=docs/handoff/artifacts/xgw-p1-nfqueue-profile-delivery.bundle
git -C "$REPO" show "d4f72c68169ed9744390cbb59e3bd2c70effe1d2:$bundle" >"$D/candidate.bundle"
printf '%s  %s\n' ac0188cad95533d9b31f9a2523ee3ff6694ef22c162dec1e21a3c7a86ab68054 "$D/candidate.bundle" | sha256sum -c -
git clone -q --bare --no-hardlinks --no-local "$REPO" "$D/git"
git -C "$D/git" cat-file -e 'ef0ef9da5ce458479697fcce419c212f8d4854b0^{commit}' ||
    git -C "$D/git" fetch -q https://github.com/1521572-lang/xgw.git refs/heads/test/xgw-hosted-ci-node24-20261130
git -C "$D/git" bundle verify "$D/candidate.bundle"
git -C "$D/git" fetch -q "$D/candidate.bundle" refs/heads/test/nfqueue-profile-delivery-20261202
SHA=$(git -C "$D/git" rev-parse FETCH_HEAD)
PARENT=$(git -C "$D/git" rev-parse "$SHA^")
test "$SHA" = f761785cdce0cdc9d3fbfa7efc36d9b4c66546d8
test "$PARENT" = 3c25543f30c3402528d5ae0178cefce59f015411
git -C "$D/git" archive "$SHA" | tar -xf - -C "$TREE"
git -C "$D/git" archive "$PARENT" | tar -xf - -C "$BASELINE"
printf 'TASK=%s\nPIN=PASS\n' "$TASK"
~~~

## Изолированная репетиция

В той же оболочке задать `XGW_RELEASE_ARCHIVE` равным приватному пути к сохранённому архиву `xgw-0.2.0-linux-x86_64-zapret2.tar.gz`. При его отсутствии записать `ARCHIVE=BLOCKED_MISSING`. Путь к архиву и локальные журналы остаются у исполнителя. Штатный установщик здесь вызывается только для замены файлов. Допустимый дочерний процесс ограничен компиляцией Python в каталоге стенда.

~~~bash
A=${XGW_RELEASE_ARCHIVE:-}
if [[ ! -f "$A" ]]; then
    echo ARCHIVE=BLOCKED_MISSING
    exit 1
fi
printf '%s  %s\n' 91314b1fcfd0dcbdbe0dfc0187b53ae11df52ccc04828daee82dba28c38b1ebb "$A" | sha256sum -c -
mkdir "$D/rehearsal"
timeout -k 5s 3m /usr/bin/python3 -I -B - "$TREE" "$BASELINE" "$A" "$D/rehearsal" <<'PYTHON'
import os
import shutil
import stat
import subprocess
import sys
import tarfile
from pathlib import Path
from unittest.mock import patch

source, baseline, archive, work = map(Path, sys.argv[1:])
assert os.geteuid() != 0
assert work.parent == source.parent == baseline.parent
with tarfile.open(archive, "r:gz") as stream:
    stream.extractall(work / "release", filter="data")
release = work / "release/xgw"
sys.path.insert(0, str(release / "src"))
from xgw import config, install, zapret2_bundle
from xgw.paths import Paths

package_source = release / "src/xgw"
changed = (
    "desync/client.py", "desync/monitor_queue.py", "desync/worker.py",
    "watch/panel.py", "watch/zapret2_control.py", "ui/zapret2.js",
)
for name in changed:
    assert (package_source / name).read_bytes() == (source / "src/xgw" / name).read_bytes(), name
assert zapret2_bundle.validate(release / zapret2_bundle.RELATIVE)["files"]["nfqws2"] == (
    "dbe87fcf5b428d98491f745f919c73b08c426e36174c38a96e49335faac5d5e8"
)
print("ARCHIVE=PASS", flush=True)


def inventory(root):
    entries = {}
    for path in sorted(root.rglob("*")):
        name = path.relative_to(root)
        if "__pycache__" in name.parts:
            continue
        assert not path.is_symlink(), name
        entries[name] = (
            stat.S_IMODE(path.stat().st_mode),
            path.read_bytes() if path.is_file() else None,
        )
    return entries


def prepare(name):
    paths = Paths(work / name)
    package = paths.lib_dir / "xgw"
    shutil.copytree(baseline / "src/xgw", package)
    install.gui_bundle.copy_to_stage(baseline / "vpn_ui", package / "_desktop/vpn_ui")
    shutil.copytree(baseline / "packaging", paths.opt / "packaging")
    shutil.copy2(baseline / "config.example.toml", paths.opt / "config.example.toml")
    paths.launcher.parent.mkdir(parents=True, exist_ok=True)
    paths.launcher.write_bytes(b"#!/bin/false\n")
    paths.launcher.chmod(0o755)
    protected = (paths.config_file, paths.var / "synthetic-state", paths.opt / "zapret2/synthetic")
    for item in protected:
        item.parent.mkdir(parents=True, exist_ok=True)
        item.write_bytes(b"preserve\n")
    assert (package / "desync/monitor_queue.py").read_bytes() != (
        package_source / "desync/monitor_queue.py"
    ).read_bytes()

    def compile_stage(argv, *, timeout):
        staging = package.with_name("xgw.new")
        assert argv == [
            sys.executable, "-I", "-m", "compileall", "-q",
            "-s", str(staging), "-p", str(package), str(staging),
        ]
        subprocess.run(argv, check=True, timeout=timeout)

    runner = install.Installer(config.Config(), paths, runner=compile_stage,
                               source_root=release, out=lambda _: None)
    return runner, package, protected


installer, package, protected = prepare("update")
installer._code()
for name in changed:
    assert (package / name).read_bytes() == (package_source / name).read_bytes(), name
assert (installer.paths.opt / "config.example.toml").read_bytes() == (
    release / "config.example.toml"
).read_bytes()
assert (installer.paths.opt / "packaging/xgw.service").read_bytes() == (
    release / "packaging/xgw.service"
).read_bytes()
for name, origin in install.gui_bundle.source_files(release / "vpn_ui").items():
    assert (package / "_desktop/vpn_ui" / name).read_bytes() == origin.read_bytes(), name
launcher = installer.paths.launcher
assert launcher.read_text(encoding="utf-8") == install.LAUNCHER.format(
    lib=installer.paths.lib_dir.as_posix()
)
assert os.access(launcher, os.X_OK)
assert all(path.read_bytes() == b"preserve\n" for path in protected)
assert not installer._code_pending().exists()
print("UPDATE=PASS", flush=True)

installer, package, _ = prepare("rollback")
paths = installer.paths
lock = paths.opt / ".install-code.lock"
lock.touch(mode=0o600)
before = inventory(paths.root)
write = install.atomic_write_text


def fail_after_launcher(path, value, *, mode):
    assert path == paths.launcher
    assert (package / "desync/monitor_queue.py").read_bytes() == (
        package_source / "desync/monitor_queue.py"
    ).read_bytes()
    write(path, value, mode=mode)
    raise OSError("injected after launcher replacement")


try:
    with patch.object(install, "atomic_write_text", fail_after_launcher):
        installer._code()
except OSError as error:
    assert str(error) == "injected after launcher replacement", type(error).__name__
else:
    raise AssertionError("injected error did not propagate")

assert inventory(paths.root) == before
assert not installer._code_pending().exists()
print("ROLLBACK=PASS", flush=True)
PYTHON
~~~

`UPDATE=PASS` означает, что шесть файлов с изменениями, пример конфига, шаблон службы, комплект Proton UI и launcher совпали с архивом или ожидаемым результатом штатного установщика. Контрольные файлы в каталогах конфига, состояния и zapret2 сохранились. `ROLLBACK=PASS` означает совпадение дерева прежней версии побайтно и по режимам доступа после ошибки сразу после замены launcher. Службы, рабочий API и профильные замеры находятся за пределами репетиции.

## Публикация результата

При любом исходе опубликовать один Markdown `docs/reports/<UTC>_p1-nfqueue-update-rehearsal.md` в `docs/thinkcentre-updates`. Записать ID `P1-NFQUEUE-UPDATE-REHEARSAL-THINKCENTRE-2026-12-02`, SHA задания, кандидата `f761785cdce0cdc9d3fbfa7efc36d9b4c66546d8`, SHA-256 бандла и архива, ОС, архитектуру, исходы `PIN`, `ARCHIVE`, `UPDATE`, `ROLLBACK` и первое проверяемое расхождение. Отметить пройденные фазы по маркерам, сбойную фазу как `FAIL`, последующие как `NOT_RUN`. Для `RUNTIME_API` и `COMPARE` указать `NOT_RUN`. Первый рабочий замер разрешён после согласования окна, проверки текущей базы, подтверждённого плана отката и проверки наличия нового поля в рабочем API. [ТЗ сравнения профилей](https://github.com/1521572-lang/xgw/blob/dc446fff412f85717ced3c42dae1f24cdec1f407/docs/handoff/P1-NFQUEUE-PROFILE-WINDOW-THINKCENTRE-2026-12-02.md)
