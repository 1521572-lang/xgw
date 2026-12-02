# ThinkCentre · P2-OBS-14 · восстановление режима lib при откате

Репетиция показала, что после сбоя возвращаются файлы прежней версии, а режим `opt/xgw/lib` становится `0755` при исходном `0700` или `0775`. Кандидат сохраняет исходный режим в журнале транзакции и восстанавливает его при откате. Успешная установка устанавливает `0755`. [Отчёт репетиции](https://github.com/1521572-lang/xgw/blob/222aea17a99e1dba68c5f2cc3fd56573970d489f/docs/reports/2026-12-02T200600Z_p1-nfqueue-update-rehearsal.md)

Один ручной прогон DeepSeek Harness на Ubuntu 24.04 LTS amd64 от обычной учётной записи в приватном каталоге. Бандл лежит рядом с заданием в коммите публикации. Автозапуск зависит от регистрации на ThinkCentre рецептуры нативной сборки и файловой репетиции. Рабочий шлюз и его службы остаются вне этого прогона. Для обновления рабочего API и замеров A/B нужно согласованное окно.

## Закрепление

Выполнить из полного клона. При ошибке записать `PIN=FAIL` и прекратить прогон.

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
card=docs/handoff/P1-NFQUEUE-ROLLBACK-MODE-THINKCENTRE-2026-12-02.md
TASK=$(git -C "$REPO" log -1 --format=%H "$HEAD_SHA" -- "$card")
test -n "$TASK"
bundle=docs/handoff/artifacts/xgw-p1-nfqueue-update-rollback-mode.bundle
git -C "$REPO" show "$TASK:$bundle" >"$D/candidate.bundle"
printf '%s  %s\n' 952112dd442fe6fe84a4d71c7dd98e4db92a19fe3e3cedd68df9e8c17ccbbf16 "$D/candidate.bundle" | sha256sum -c -
git clone -q --bare --no-hardlinks --no-local "$REPO" "$D/git"
git -C "$D/git" cat-file -e 'ef0ef9da5ce458479697fcce419c212f8d4854b0^{commit}' ||
    git -C "$D/git" fetch -q https://github.com/1521572-lang/xgw.git refs/heads/test/xgw-hosted-ci-node24-20261130
git -C "$D/git" bundle verify "$D/candidate.bundle"
git -C "$D/git" fetch -q "$D/candidate.bundle" refs/heads/test/nfqueue-update-rollback-mode-20261202
SHA=$(git -C "$D/git" rev-parse FETCH_HEAD)
PARENT=$(git -C "$D/git" rev-parse "$SHA^")
test "$SHA" = 86db5be091af462393e9b3496347e7fc0cdebc02
test "$PARENT" = f761785cdce0cdc9d3fbfa7efc36d9b4c66546d8
git -C "$D/git" archive "$SHA" | tar -xf - -C "$TREE"
git -C "$D/git" archive "$PARENT" | tar -xf - -C "$BASELINE"
printf 'TASK=%s\nPIN=PASS\n' "$TASK"
~~~

## Сборка

В той же оболочке собрать новый Linux-архив штатным сборщиком. Инструменты сборки должны быть установлены заранее. При их отсутствии записать `BUILD=BLOCKED_TOOLCHAIN`. При ошибке сборки записать `BUILD=FAIL`. В обоих случаях архивную репетицию отметить `NOT_RUN`. Журнал сборки и архив хранить в приватном каталоге.

~~~bash
A=
if ! command -v cc >/dev/null || ! command -v make >/dev/null ||
   ! command -v pkg-config >/dev/null ||
   ! pkg-config --exists lua5.4 libnetfilter_queue libnfnetlink libmnl zlib; then
    echo BUILD=BLOCKED_TOOLCHAIN
else
    mkdir "$D/dist" "$D/build-tmp"
    target=xgw-0.2.0-linux-x86_64-zapret2.tar.gz
    if env TMPDIR="$D/build-tmp" LC_ALL=C.UTF-8 timeout -k 10s 8m \
        /usr/bin/python3 -I -B "$TREE/packaging/build_release.py" --output "$D/dist" >"$D/build.log" 2>&1 &&
        (cd "$D/dist" && sha256sum -c -- "$target.sha256"); then
        A="$D/dist/$target"
        echo BUILD=PASS
        printf 'ARCHIVE_BYTES=%s\n' "$(stat -c %s -- "$A")"
        sha256sum -- "$A" | cut -d' ' -f1
    else
        echo BUILD=FAIL
    fi
fi
~~~

## Проверка обновления и отката для трёх исходных режимов

Для каждого исходного режима `0700`, `0755` и `0775` проверить обычное обновление и откат после ошибки сразу после замены launcher. Сверить файлы, режимы, контрольные данные и остатки транзакции. Во время файловой репетиции дочерний процесс ограничен компиляцией Python внутри стенда.

~~~bash
cat >"$D/rehearsal.py" <<'PYTHON'
import os
import shutil
import stat
import subprocess
import sys
import tarfile
from pathlib import Path
from unittest.mock import patch

source, baseline, archive, work = map(Path, sys.argv[1:5])
prior_mode = int(sys.argv[5], 8)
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
    "watch/panel.py", "watch/zapret2_control.py", "ui/zapret2.js", "install.py",
)
for name in changed:
    assert (package_source / name).read_bytes() == (source / "src/xgw" / name).read_bytes(), name
native = release / zapret2_bundle.RELATIVE
manifest = zapret2_bundle.validate(native)
assert os.access(native / "nfqws2", os.X_OK)
print("NFQWS2_SHA256=" + manifest["files"]["nfqws2"], flush=True)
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
    paths.lib_dir.chmod(prior_mode)
    assert (package / "install.py").read_bytes() != (
        package_source / "install.py"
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
assert stat.S_IMODE(installer.paths.lib_dir.stat().st_mode) == 0o755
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
    assert (package / "install.py").read_bytes() == (
        package_source / "install.py"
    ).read_bytes()
    assert stat.S_IMODE(paths.lib_dir.stat().st_mode) == 0o755
    write(path, value, mode=mode)
    raise OSError("injected after launcher replacement")


try:
    with patch.object(install, "atomic_write_text", fail_after_launcher):
        installer._code()
except OSError as error:
    assert str(error) == "injected after launcher replacement", type(error).__name__
else:
    raise AssertionError("injected error did not propagate")

assert stat.S_IMODE(paths.lib_dir.stat().st_mode) == prior_mode
assert inventory(paths.root) == before
assert not installer._code_pending().exists()
print("ROLLBACK=PASS", flush=True)
PYTHON
if [[ -n "$A" ]]; then
    for mode in 0700 0755 0775; do
        mkdir "$D/rehearsal-$mode"
        printf 'PRIOR_MODE=%s\n' "$mode"
        rc=0
        timeout -k 5s 3m /usr/bin/python3 -I -B "$D/rehearsal.py" \
            "$TREE" "$BASELINE" "$A" "$D/rehearsal-$mode" "$mode" >"$D/mode-$mode.log" 2>&1 || rc=$?
        sed -nE '/^(ARCHIVE|UPDATE|ROLLBACK)=PASS$|^NFQWS2_SHA256=[0-9a-f]{64}$/p' "$D/mode-$mode.log"
        printf 'REHEARSAL_RC=%s\n' "$rc"
    done
else
    echo ARCHIVE=NOT_RUN
    echo UPDATE=NOT_RUN
    echo ROLLBACK=NOT_RUN
fi
~~~

`ARCHIVE=PASS` означает, что контрольная сумма совпала, файлы соответствуют закреплённому кандидату, а манифест нативного комплекта проверен после распаковки. `UPDATE=PASS` требует итогового `0755`, ожидаемого launcher, новых файлов и сохранённых контрольных данных. `ROLLBACK=PASS` требует точного восстановления файлов и прежних режимов, включая `lib`, а также отсутствия маркера и резервов. Требование действует для каждого из трёх исходных режимов.

## Контракты прерывания

После успешного закрепления выполнить независимо от исхода нативной сборки в той же оболочке. Нужен уже доступный pytest версии 8 или новее. При отсутствии записать `CONTRACTS=BLOCKED_PYTEST`.

~~~bash
cd "$TREE"
env PYTHONDONTWRITEBYTECODE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONPATH="$TREE/src:$TREE" \
    timeout -k 5s 3m python3 -m pytest -q -o addopts= -p no:cacheprovider tests/test_install.py \
    -k 'code_rollback_restores_lib_mode_after_launcher_replacement or retry_recovers_interrupted_code_install_before_new_preparation'
~~~

Ожидаются шесть успешных случаев, включая восстановление при новом запуске и чтение старого журнала. По коду возврата и числу пройденных случаев записать `CONTRACTS=PASS` или `CONTRACTS=FAIL`.

## Публикация результата

При любом исходе опубликовать один Markdown `docs/reports/<UTC>_p1-nfqueue-rollback-mode.md` в `docs/thinkcentre-updates`. Указать ID `P1-NFQUEUE-ROLLBACK-MODE-THINKCENTRE-2026-12-02`, SHA задания, кандидата `86db5be091af462393e9b3496347e7fc0cdebc02`, SHA-256 бандла и архива, ОС, архитектуру, исходы `PIN`, `BUILD`, `ARCHIVE`, `UPDATE`, `ROLLBACK` по режимам и `CONTRACTS`. При сбое указать первую проверку с расхождением, без приватных путей. Рабочий API и A/B указать как `NOT_RUN`.
