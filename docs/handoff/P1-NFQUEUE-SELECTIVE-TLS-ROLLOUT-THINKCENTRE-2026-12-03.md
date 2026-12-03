# ThinkCentre · поставка телеметрии TLS для Selective

Задание `P1-NFQUEUE-SELECTIVE-TLS-ROLLOUT-THINKCENTRE-2026-12-03`. ThinkCentre подтвердил 12 изолированных проверок таймаута TLS и экспорта измерений для `8b3a39a669537737d0625a9c0d2171070e2890d6`. Рабочий `seqovl` остаётся непроверенным. Закреплённая поставка меняет три файла с телеметрией. [Отчёт ThinkCentre](https://github.com/1521572-lang/xgw/blob/79f01bd2586c08ca70076ca87b0e099ac1746ad4/docs/reports/2026-12-03T100500Z_p1-nfqueue-selective-tls-wait.md)

Один ручной прогон DeepSeek Harness на Ubuntu 24.04 LTS amd64. Соберите архив и проведите подготовку от обычной учётной записи. Переход на рабочем шлюзе и перезапуск `xgw.service` проводятся только в согласованном владельцем окне с явным разрешением на этот кандидат и контрольный HTTPS-запрос помощника. Для автозапуска требуется регистрация рецептуры установки телеметрии TLS на ThinkCentre. При отсутствии окна выполните доступную подготовку и опубликуйте `WINDOW=BLOCKED_WINDOW`.

## A. Закрепление, сборка и репетиция

В полном клоне выполните закрепление. При ошибке запишите `PIN=FAIL` и отметьте последующие фазы `NOT_RUN`.

~~~bash
set -euo pipefail
umask 077
D=$(mktemp -d /tmp/xgw-selective-tls-release.XXXXXXXX)
TREE=$D/candidate
BASELINE=$D/baseline
mkdir "$TREE" "$BASELINE"
REPO=$(git rev-parse --show-toplevel)
git -C "$REPO" fetch origin refs/heads/docs/thinkcentre-updates
HEAD_SHA=$(git -C "$REPO" rev-parse FETCH_HEAD)
card=docs/handoff/P1-NFQUEUE-SELECTIVE-TLS-ROLLOUT-THINKCENTRE-2026-12-03.md
TASK=$(git -C "$REPO" log -1 --format=%H "$HEAD_SHA" -- "$card")
test -n "$TASK"
git -C "$REPO" show "$TASK:docs/handoff/artifacts/xgw-p1-nfqueue-selective-tls-rollout.bundle" >"$D/candidate.bundle"
printf '%s  %s\n' 8291ce1fa0fa8da15a7af4e7410f8335719a8a0b649c1e201935764ba47cfa5b "$D/candidate.bundle" | sha256sum -c -
git clone -q --bare --no-hardlinks --no-local "$REPO" "$D/git"
git -C "$D/git" cat-file -e 'ef0ef9da5ce458479697fcce419c212f8d4854b0^{commit}' ||
    git -C "$D/git" fetch -q https://github.com/1521572-lang/xgw.git refs/heads/test/xgw-hosted-ci-node24-20261130
git -C "$D/git" bundle verify "$D/candidate.bundle"
git -C "$D/git" fetch -q "$D/candidate.bundle" refs/heads/test/nfqueue-selective-tls-rollout-20261203
SHA=$(git -C "$D/git" rev-parse FETCH_HEAD)
PARENT=$(git -C "$D/git" rev-parse "$SHA^")
test "$SHA" = eff172623763099b25565eb1affedb802134ffea
test "$PARENT" = 8b3a39a669537737d0625a9c0d2171070e2890d6
git -C "$D/git" diff --exit-code "$PARENT" "$SHA" -- src packaging third_party vpn_ui config.example.toml
BASE_SHA=29b3a5f223474be995aad90dc5e554e20623b728
git -C "$D/git" merge-base --is-ancestor "$BASE_SHA" "$SHA"
git -C "$D/git" archive "$SHA" | tar -xf - -C "$TREE"
git -C "$D/git" archive "$BASE_SHA" | tar -xf - -C "$BASELINE"
printf 'TASK=%s\nPIN=PASS\n' "$TASK"
~~~

В той же оболочке проверьте наличие зависимостей сборки и pytest. При их отсутствии запишите `BUILD=BLOCKED_TOOLCHAIN` или `CONTRACTS=BLOCKED_TEST_ENV` с указанием зависимости. Логи и архив хранятся в приватном каталоге.

~~~bash
test "$(id -u)" -ne 0
command -v cc make pkg-config >/dev/null
pkg-config --exists lua5.4 libnetfilter_queue libnfnetlink libmnl zlib
mkdir "$D/dist" "$D/build-tmp"
env TMPDIR="$D/build-tmp" LC_ALL=C.UTF-8 timeout -k 10s 8m /usr/bin/python3 -I -B \
    "$TREE/packaging/build_release.py" --output "$D/dist" >"$D/build.log" 2>&1
A="$D/dist/xgw-0.2.0-linux-x86_64-zapret2.tar.gz"
(cd "$D/dist" && sha256sum -c "${A##*/}.sha256")
echo BUILD=PASS

export PYTHONPATH="$TREE:$TREE/src"
env PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONDONTWRITEBYTECODE=1 \
    timeout -k 5s 120 "${XGW_TEST_PYTHON:-/usr/bin/python3}" -m pytest -q -o addopts= \
    -p no:cacheprovider "$TREE/tests/test_install_code_live.py" \
    "$TREE/tests/test_install_code_readiness.py" "$TREE/tests/test_install_code_runtime.py" \
    "$TREE/tests/test_build_release.py"
echo CONTRACTS=PASS

/usr/bin/python3 -B -P - "$D" "$A" <<'PY'
import runpy
import subprocess
import sys
import tarfile
from pathlib import Path

from docs.helpers import install_code_live as live
from xgw import zapret2_bundle

work, archive = map(Path, sys.argv[1:])
source = work / "baseline"
old, new = work / "staged-baseline", work / "staged-candidate"
runpy.run_path(str(source / "packaging/build_release.py"))["stage_sources"](source, old)
with tarfile.open(archive, "r:gz") as stream:
    stream.extractall(work / "unpacked", filter="data")
(work / "unpacked/xgw").rename(new)
baseline, candidate = live.attestation.manifest(old), live.attestation.manifest(new)
assert len(baseline) == len(candidate) == 628
assert baseline.keys() == candidate.keys()
changed = {path for path in baseline if baseline[path] != candidate[path]}
assert changed == live.SELECTIVE_TLS_FILES
for path in changed:
    relative = path.relative_to(live.attestation.PACKAGE)
    assert (new / "src/xgw" / relative).read_bytes() == (
        work / "candidate/src/xgw" / relative).read_bytes()
zapret2_bundle.validate(new / zapret2_bundle.RELATIVE)
subprocess.run(
    [sys.executable, "-I", "-B", "-c",
     "import sys; sys.path.insert(0, sys.argv[1]); import xgw.daemon",
     str(new / "src")], check=True, timeout=20,
)
print("PAYLOAD=PASS PATHS=628 CHANGED=3 DAEMON_IMPORT=PASS")
PY

cat >"$D/switch.py" <<'PY'
import subprocess
import sys
from pathlib import Path

from docs.helpers import install_code_live as live
from xgw.config import Config
from xgw.install import Installer
from xgw.paths import Paths

work = Path(sys.argv[1]).resolve(strict=True)
old, new = work / "staged-baseline", work / "staged-candidate"
release = sys.argv[2]
stage = {"BASELINE": old, "CANDIDATE": new}[release]
prefix = work / "prefix"
assert prefix.is_dir() and prefix.resolve() == prefix and prefix != Path("/")
paths = Paths(root=prefix)
assert Path(sys.modules["xgw.install"].__file__).is_relative_to(stage / "src")

def compile_stage(argv, *, timeout):
    target = paths.lib_dir / "xgw"
    pending = target.with_name("xgw.new")
    assert argv == [sys.executable, "-I", "-m", "compileall", "-q",
                    "-s", str(pending), "-p", str(target), str(pending)]
    subprocess.run(argv, timeout=timeout, check=True)

Installer(Config(), paths, runner=compile_stage, source_root=stage, out=lambda _: None)._code()
live.ROOT = prefix
live.disk(old, new, release, selective_tls_layout=True)
assert paths.config_file.read_bytes() == b"# TLS private fixture\n"
assert (paths.var / "sentinel").read_bytes() == b"private fixture\n"
launcher = subprocess.check_output(
    [sys.executable, "-I", "-B", str(paths.launcher), "--version"], text=True, timeout=10,
)
assert "0.2.0" in launcher
print(f"PRIVATE_TREE={release}")
PY

mkdir -p "$D/prefix/etc/xgw" "$D/prefix/var/lib/xgw"
printf '%s\n' '# TLS private fixture' >"$D/prefix/etc/xgw/config.toml"
printf '%s\n' 'private fixture' >"$D/prefix/var/lib/xgw/sentinel"
for step in BASELINE CANDIDATE BASELINE; do
    case "$step" in
        BASELINE) stage="$D/staged-baseline" ;;
        CANDIDATE) stage="$D/staged-candidate" ;;
    esac
    PYTHONPATH="$TREE:$stage/src" timeout -k 5s 90 /usr/bin/python3 -B -P "$D/switch.py" "$D" "$step"
done
echo PRIVATE_SWITCH=PASS
~~~

Проверьте допуск рабочего префикса чтением. При недоступности чтения или расхождении укажите первый блокер `PREP` и не переходите к B. Выполните эту сверку повторно после согласования окна, если менялось состояние хоста.

~~~bash
/usr/bin/python3 -B -P - "$D" <<'PY'
import sys
from pathlib import Path

from docs.helpers import install_code_live as live
from xgw import zapret2_bundle
from xgw.install import UNIT_FILES

work = Path(sys.argv[1])
old, new = work / "staged-baseline", work / "staged-candidate"
live.disk(old, new, "BASELINE", selective_tls_layout=True)
units = live.attestation.registered_units(old, Path("/"), list(UNIT_FILES))
assert units["expected"] == units["matched"] == 10
live.entrypoint()
manifest = zapret2_bundle.validate(new / zapret2_bundle.RELATIVE)
assert zapret2_bundle.check_install_target(Path("/opt/xgw"), manifest) is not None
assert (Path("/opt/xgw/lib").stat().st_mode & 0o7777) == 0o755
print("PREP=PASS")
PY
~~~

## B. Переход в согласованном окне

Запускайте B только при успешных `PIN`, `BUILD`, `PAYLOAD`, `CONTRACTS`, `PRIVATE_SWITCH` и `PREP`. Исключите параллельное обслуживание и задайте `XGW_LIVE_CODE_CONSENT` полным SHA кандидата только после согласия владельца. Согласуйте доступ к точным командам `sudo -n` в окне. Совпадение базы и состав перехода повторно проверяет помощник до изменения файлов.

~~~bash
(
set -euo pipefail
test "${XGW_LIVE_CODE_CONSENT:-}" = 'eff172623763099b25565eb1affedb802134ffea'
ROOT_STAGE=$(sudo -n /usr/bin/mktemp -d /var/backups/xgw-selective-tls-stage.XXXXXXXX)
sudo -n /usr/bin/cp -R -- "$TREE/docs" "$D/staged-baseline" "$D/staged-candidate" "$ROOT_STAGE/"
unit="xgw-selective-tls-${ROOT_STAGE##*.}.service"
rc=0
sudo -n /usr/bin/systemd-run --unit="$unit" --wait --collect --property=Type=exec \
    --property=RuntimeMaxSec=15min /usr/bin/env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin \
    LANG=C.UTF-8 /usr/bin/python3 -I -B -c \
    'import sys; sys.path.insert(0, sys.argv.pop(1)); from docs.helpers.install_code_live import main; raise SystemExit(main())' \
    "$ROOT_STAGE" --baseline "$ROOT_STAGE/staged-baseline" \
    --candidate "$ROOT_STAGE/staged-candidate" --selective-tls-layout >"$D/maintenance.log" 2>&1 || rc=$?
sudo -n /usr/bin/journalctl --no-pager -o cat -u "$unit" -n 120 >"$D/window.log" 2>&1 || true
grep -E '^(APPLY=(PASS|FAILED REASON=[A-Za-z_]+)|ROLLBACK=(PASS|FAILED)|INSTALLED_LEASES=PASS|HTTPS 200 BYTES [0-9]+|BEFORE_SLOT=(legacy|blue|green)|DAEMON_RESTART=PASS CORES=MATCH SETTINGS=MATCH SLOT=(legacy|blue|green))$' \
    "$D/window.log" || true
printf 'WINDOW_RC=%s\n' "$rc"
)
~~~

Успех требует `WINDOW_RC=0` и `APPLY=PASS`. Помощник проверяет манифест, контрольный HTTPS, восстановление демона, состояние ядер, настройки и слот. При ошибке после начала перехода помощник возвращает базу и повторяет проверки. При `ROLLBACK=FAILED` или неопределённом исходе прекратите выполнение и сообщите владельцу фактическое состояние. Повторный запуск в том же окне требует отдельного согласования. Профили и рабочие HTTPS-пробы Selective рассматриваются в отдельном задании после приёмки поставки.

## Отчёт

При любом исходе опубликуйте один Markdown `docs/reports/<UTC>_p1-nfqueue-selective-tls-rollout.md` в `docs/thinkcentre-updates`. Запишите ID задания, полный SHA ТЗ, SHA кандидата `eff172623763099b25565eb1affedb802134ffea`, принятого исходника `8b3a39a669537737d0625a9c0d2171070e2890d6`, рабочей базы `29b3a5f223474be995aad90dc5e554e20623b728`, SHA-256 бандла и собранного архива, ОС и исходы `PIN`, `BUILD`, `PAYLOAD`, `CONTRACTS`, `PRIVATE_SWITCH`, `PREP`, `WINDOW`, `APPLY`, `ROLLBACK` и `LIVE_SEQOVL=NOT_RUN`. Для каждой пропущенной фазы укажите причину. Опубликуйте только обезличенные агрегаты, включая число проверок и наблюдённый код контрольного HTTPS. Приватные журналы, настройки, адреса и данные сессий остаются на ThinkCentre.
