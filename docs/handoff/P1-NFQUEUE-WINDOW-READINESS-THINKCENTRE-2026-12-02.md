# ThinkCentre · P2-OBS-14 · проверка поставки и рабочей базы перед окном NFQUEUE

Повторная приёмка подтвердила откат для трёх режимов `lib`. Перед рабочим окном обнаружено, что нативный архив этого кандидата пропускает `freepool/selection.py`, который импортирует демон. Новый кандидат добавляет модуль в обязательный состав поставки. Проверить реальный импорт демона из пересобранного архива, переход между двумя полными поставками в приватном префиксе и установленное дерево чтением. [Отчёт повторной приёмки](https://github.com/1521572-lang/xgw/blob/520870d02ac9a45c0d36ef0154a80737033002ad/docs/reports/2026-12-02T202000Z_p1-nfqueue-rollback-mode.md)

Один ручной прогон DeepSeek Harness на Ubuntu 24.04 LTS amd64 от обычной учётной записи в приватном каталоге. Бандл лежит в коммите публикации. Автозапуск зависит от регистрации на ThinkCentre рецептуры нативной сборки, изолированного перехода и чтения рабочего дерева. Источник ожидаемой рабочей базы `b508a1b8e255a9af0d0515879bf337a3f8db9f2d` — [отчёт последнего подтверждённого обновления](https://github.com/1521572-lang/xgw/blob/d27e88e5609f2cbef780c2619bec829881856375/docs/reports/2026-12-01T022905Z_p2-xray-balancer-window.md).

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
card=docs/handoff/P1-NFQUEUE-WINDOW-READINESS-THINKCENTRE-2026-12-02.md
TASK=$(git -C "$REPO" log -1 --format=%H "$HEAD_SHA" -- "$card")
test -n "$TASK"
bundle=docs/handoff/artifacts/xgw-p1-nfqueue-window-readiness.bundle
git -C "$REPO" show "$TASK:$bundle" >"$D/candidate.bundle"
printf '%s  %s\n' c8b3b8a0f717d220e37ecef19fd1c224242e10aad451ddad6e321af9e35174de "$D/candidate.bundle" | sha256sum -c -
git clone -q --bare --no-hardlinks --no-local "$REPO" "$D/git"
git -C "$D/git" cat-file -e 'ef0ef9da5ce458479697fcce419c212f8d4854b0^{commit}' ||
    git -C "$D/git" fetch -q https://github.com/1521572-lang/xgw.git refs/heads/test/xgw-hosted-ci-node24-20261130
git -C "$D/git" bundle verify "$D/candidate.bundle"
git -C "$D/git" fetch -q "$D/candidate.bundle" refs/heads/test/nfqueue-window-readiness-20261202
SHA=$(git -C "$D/git" rev-parse FETCH_HEAD)
PARENT=$(git -C "$D/git" rev-parse "$SHA^")
test "$SHA" = 29b3a5f223474be995aad90dc5e554e20623b728
test "$PARENT" = 86db5be091af462393e9b3496347e7fc0cdebc02
git -C "$D/git" archive "$SHA" | tar -xf - -C "$TREE"
WORKING_BASE=b508a1b8e255a9af0d0515879bf337a3f8db9f2d
git -C "$D/git" merge-base --is-ancestor "$WORKING_BASE" "$SHA"
git -C "$D/git" archive "$WORKING_BASE" | tar -xf - -C "$BASELINE"
printf 'TASK=%s\nPIN=PASS\n' "$TASK"
~~~

## Сборка

В той же оболочке собрать Linux-архив штатным сборщиком. Инструменты сборки должны быть установлены заранее. Журнал и готовый архив остаются у исполнителя. При ошибке распаковки записать `PAYLOAD=FAIL`, продолжить контракты.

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
if [[ -n "$A" ]]; then
    /usr/bin/python3 -I -B - "$A" "$D" <<'PY'
import sys
import tarfile
from pathlib import Path

archive, work = map(Path, sys.argv[1:])
with tarfile.open(archive, "r:gz") as stream:
    stream.extractall(work / "unpacked", filter="data")
(work / "unpacked/xgw").rename(work / "staged-candidate")
PY
fi
~~~

## Поставка, чтение рабочих файлов и переход в приватном префиксе

~~~bash
cat >"$D/check.py" <<'PY'
import json
import runpy
import subprocess
import sys
from pathlib import Path

from docs.helpers import install_code_live as host
from docs.helpers import install_code_readiness as check
from xgw.config import Config
from xgw.install import Installer, UNIT_FILES
from xgw.paths import Paths
from xgw import zapret2_bundle

mode, work = sys.argv[1], Path(sys.argv[2]).resolve(strict=True)
old, new = work / "staged-baseline", work / "staged-candidate"
package = Path("opt/xgw/lib/xgw")
if mode == "stage":
    source = work / "baseline"
    build = runpy.run_path(str(source / "packaging/build_release.py"))
    build["stage_sources"](source, old)
    before, after = check.manifest(old), check.manifest(new)
    added, removed = after.keys() - before.keys(), before.keys() - after.keys()
    modified = {path for path in after.keys() & before.keys() if after[path] != before[path]}
    assert len(before) == 627 and len(after) == 628
    assert added == {package / "freepool/selection.py"} and not removed
    assert len(modified) == 35
    expected_nonpackage = {
        Path("opt/xgw/config.example.toml"),
        Path("opt/xgw/packaging/build_release.py"),
        Path("opt/xgw/packaging/release-files.txt"),
    }
    assert {path for path in added | removed | modified if not path.is_relative_to(
        package
    )} == expected_nonpackage
    assert not any(path.is_relative_to(package / "_desktop") for path in added | removed | modified)
    assert package / "install.py" in modified
    subprocess.run(
        [sys.executable, "-I", "-B", "-c",
         "import sys; sys.path.insert(0, sys.argv[1]); import xgw.daemon",
         str(new / "src")],
        check=True, timeout=20,
    )
    print("DAEMON_IMPORT=PASS")
    print(json.dumps({"phase": "PAYLOAD", "baseline_paths": len(before),
                      "candidate_paths": len(after), "added": len(added),
                      "removed": len(removed), "modified": len(modified)}))
elif mode == "installed":
    root = Path("/")
    try:
        before_units = host.units()
    except (OSError, host.WindowError, subprocess.SubprocessError):
        before_units = None
    try:
        view = check.readiness(old, new, root)
        units = check.registered_units(old, root, list(UNIT_FILES))
        print(json.dumps({"phase": "INSTALLED", **view,
                          "units_expected": units["expected"], "units_matched": units["matched"]}))
    except PermissionError:
        print("INSTALLED=BLOCKED_ACCESS")
    try:
        host.entrypoint()
    except PermissionError:
        print("LAUNCHER=BLOCKED_ACCESS")
    except (OSError, host.WindowError, subprocess.SubprocessError):
        print("LAUNCHER=UNVERIFIED")
    else:
        print("LAUNCHER=MATCH")
    manifest = zapret2_bundle.validate(new / zapret2_bundle.RELATIVE)
    try:
        match = zapret2_bundle.check_install_target(root / "opt/xgw", manifest)
    except PermissionError:
        print("NATIVE=BLOCKED_ACCESS")
    except (OSError, ValueError):
        print("NATIVE=UNVERIFIED")
    else:
        print("NATIVE=MATCH" if match else "NATIVE=ABSENT")
    try:
        after_units = host.units()
    except (OSError, host.WindowError, subprocess.SubprocessError):
        after_units = None
    if before_units is None or after_units is None:
        print("HOST_FIELDS=UNAVAILABLE")
    else:
        print("HOST_FIELDS=MATCH" if before_units == after_units else "HOST_FIELDS=DIFFER")
elif mode == "switch":
    stage = {"baseline": old, "candidate": new}[sys.argv[3]]
    paths = Paths(root=work / "prefix")
    assert paths.root.is_dir() and paths.root.resolve() == paths.root and paths.root != Path("/")
    assert Path(sys.modules["xgw.install"].__file__).resolve().is_relative_to((stage / "src").resolve())
    target = paths.lib_dir / "xgw"

    def compile_stage(argv, *, timeout):
        pending = target.with_name("xgw.new")
        assert argv == [sys.executable, "-I", "-m", "compileall", "-q",
                        "-s", str(pending), "-p", str(target), str(pending)]
        subprocess.run(argv, timeout=timeout, check=True)

    Installer(Config(), paths, runner=compile_stage, source_root=stage, out=lambda _: None)._code()
    expected = "BASELINE" if stage == old else "CANDIDATE"
    view = check.readiness(old, new, paths.root)
    assert view["state"] == expected and not any(view[key] for key in ("missing", "extra", "drift"))
    launcher = subprocess.check_output([sys.executable, "-I", "-B", str(paths.launcher), "--version"],
                                       text=True, timeout=10)
    assert "0.2.0" in launcher
    assert paths.config_file.read_bytes() == b"# fixture\n"
    assert (paths.var / "sentinel").read_bytes() == b"private fixture\n"
    assert (paths.opt / zapret2_bundle.RELATIVE / "bundle.json").read_bytes() == b"private fixture\n"
    print(json.dumps({"phase": "PRIVATE_SWITCH", "state": expected, "paths": view["expected"]}))
else:
    raise SystemExit("unknown phase")
PY
if [[ -n "$A" ]]; then
    rc=0
    env PYTHONPATH="$TREE:$D/staged-candidate/src" timeout -k 5s 120 \
        /usr/bin/python3 -B -P "$D/check.py" stage "$D" >"$D/payload.log" 2>&1 || rc=$?
    if (( rc == 0 )); then
        cat "$D/payload.log"
        echo PAYLOAD=PASS
        rc=0
        env PYTHONPATH="$TREE:$D/staged-candidate/src" timeout -k 5s 120 \
            /usr/bin/python3 -B -P "$D/check.py" installed "$D" >"$D/installed.log" 2>&1 || rc=$?
        if (( rc == 0 )); then cat "$D/installed.log"; else echo INSTALLED=UNVERIFIED; fi
        (
            set -e
            mkdir -p "$D/prefix/etc/xgw" "$D/prefix/var/lib/xgw" "$D/prefix/opt/xgw/zapret2/1.0.7"
            printf '%s\n' '# fixture' >"$D/prefix/etc/xgw/config.toml"
            printf '%s\n' 'private fixture' >"$D/prefix/var/lib/xgw/sentinel"
            printf '%s\n' 'private fixture' >"$D/prefix/opt/xgw/zapret2/1.0.7/bundle.json"
            for release in baseline candidate baseline; do
                env PYTHONPATH="$TREE:$D/staged-$release/src" \
                    timeout -k 5s 120 /usr/bin/python3 -B -P "$D/check.py" switch "$D" "$release"
            done
        )
    else
        echo PAYLOAD=FAIL
        echo INSTALLED=NOT_RUN
        echo PRIVATE_SWITCH=NOT_RUN
    fi
else
    echo PAYLOAD=NOT_RUN
    echo INSTALLED=NOT_RUN
    echo PRIVATE_SWITCH=NOT_RUN
fi
~~~

- `PAYLOAD=PASS` требует успешного импорта `xgw.daemon` из распакованного архива и сверки двух манифестов. Ожидается 627 файлов базы и 628 файлов кандидата. Изменены 35 файлов, добавлен один, удалений нет. Среди изменений есть пример TOML и файлы сборки, поэтому прежнее рабочее ТЗ с проверкой девяти файлов нельзя применять к этой поставке.
- `INSTALLED=PASS` требует `BASELINE`, 627 совпадений, нулевых `missing/extra/drift`, совпадающих управляемых юнитов, `LAUNCHER=MATCH`, `NATIVE=MATCH` и `HOST_FIELDS=MATCH`. При расхождении вывести фактический статус и агрегаты. Если доступ закрыт, записать `BLOCKED_ACCESS`. Чтение состава поставки и `systemctl show` не требуют согласования рабочего окна.
- `PRIVATE_SWITCH=PASS` требует последовательности `BASELINE → CANDIDATE → BASELINE`, рабочего `--version` в префиксе и сохранения контрольных файлов. При неуспехе указать, на каком переходе возникло расхождение.

## Контракты

После успешного закрепления выполнить независимо от исхода нативной сборки. При наличии отдельного Python с pytest 8 или новее задать `XGW_TEST_PYTHON`. При отсутствии доступного pytest 8 или новее записать `CONTRACTS=BLOCKED_PYTEST`.

~~~bash
cd "$TREE"
TEST_PY=${XGW_TEST_PYTHON:-/usr/bin/python3}
env PYTHONDONTWRITEBYTECODE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONPATH="$TREE/src:$TREE" \
    timeout -k 5s 180 "$TEST_PY" -m pytest -q -o addopts= -p no:cacheprovider \
    tests/test_build_release.py tests/test_install_code_readiness.py \
    tests/test_install_code_runtime.py tests/test_install_code_live.py tests/test_freepool_exit_selection.py
~~~

## Публикация результата

При любом исходе опубликовать один Markdown `docs/reports/<UTC>_p1-nfqueue-window-readiness.md` в `docs/thinkcentre-updates`. Записать ID `P1-NFQUEUE-WINDOW-READINESS-THINKCENTRE-2026-12-02`, SHA задания, кандидата `29b3a5f223474be995aad90dc5e554e20623b728`, рабочей базы и SHA-256 бандла. Указать ОС, SHA-256 и размер архива, исходы `PIN`, `BUILD`, `PAYLOAD`, `DAEMON_IMPORT`, `INSTALLED`, `LAUNCHER`, `NATIVE`, `HOST_FIELDS`, `PRIVATE_SWITCH` и `CONTRACTS`. Для сбоя добавить первую фазу с расхождением. Публиковать только агрегаты и обезличенные причины. Рабочая установка и A/B — `NOT_RUN`. Для них нужны проверенный фактический состав рабочей базы и согласованное окно с процедурой обновления и возврата для этого кандидата. [ТЗ сравнения профилей](https://github.com/1521572-lang/xgw/blob/dc446fff412f85717ced3c42dae1f24cdec1f407/docs/handoff/P1-NFQUEUE-PROFILE-WINDOW-THINKCENTRE-2026-12-02.md)
