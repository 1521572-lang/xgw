# ThinkCentre · P2-OBS-14 · сборка поставки с полями NFQUEUE

Собрать полный Linux-архив кандидата на ThinkCentre с Ubuntu 24.04 LTS amd64. Приёмка исходников и HTTP из архива уже прошла. В этой фазе проверяются сборка нативного комплекта, контрольная сумма архива и совпадение шести файлов, содержащих принятые изменения. [Отчёт об архиве исходников и HTTP](https://github.com/1521572-lang/xgw/blob/97a65f2424e4414badf5113cb135da75217fc5f3/docs/reports/2026-12-02T193500Z_p1-nfqueue-archive-api.md)

DeepSeek Harness выполняет один ручной прогон от обычной учётной записи в приватном каталоге. Для автоматической очереди требуется регистрация этой рецептуры. Используется [закреплённый бандл](https://github.com/1521572-lang/xgw/blob/d4f72c68169ed9744390cbb59e3bd2c70effe1d2/docs/handoff/artifacts/xgw-p1-nfqueue-profile-delivery.bundle) с SHA-256 `ac0188cad95533d9b31f9a2523ee3ff6694ef22c162dec1e21a3c7a86ab68054`. Сборка использует установленные зависимости. Для установки пакетов или изменений рабочего шлюза нужно отдельное согласование.

## Закрепление

Выполнить из полного клона. При отказе `PIN` остальные фазы отметить `NOT_RUN`.

~~~bash
set -euo pipefail
umask 077
D=$(mktemp -d /tmp/xgw-nfqueue.XXXXXXXX)
TREE=$D/candidate
mkdir "$TREE"
REPO=$(git rev-parse --show-toplevel)
git -C "$REPO" fetch origin refs/heads/docs/thinkcentre-updates
HEAD_SHA=$(git -C "$REPO" rev-parse FETCH_HEAD)
card=docs/handoff/P1-NFQUEUE-FULL-RELEASE-THINKCENTRE-2026-12-02.md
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
printf 'TASK=%s\nPIN=PASS\n' "$TASK"
~~~

## Сборка и проверка

Запустить в той же оболочке. Штатный сборщик выполняет проверку Lua в режиме без перехвата. Готовый архив оставить в приватном каталоге и хранить вместе с его файлом контрольной суммы.

~~~bash
if ! command -v cc >/dev/null || ! command -v make >/dev/null ||
   ! command -v pkg-config >/dev/null ||
   ! pkg-config --exists lua5.4 libnetfilter_queue libnfnetlink libmnl zlib; then
    echo BUILD=BLOCKED_TOOLCHAIN
    echo VERIFY=NOT_RUN
else
    mkdir -p "$D/build-tmp" "$D/dist"
    build_rc=0
    env TMPDIR="$D/build-tmp" LC_ALL=C.UTF-8 timeout -k 10s 8m \
        /usr/bin/python3 -I -B "$TREE/packaging/build_release.py" --output "$D/dist" \
        >"$D/build.log" 2>&1 || build_rc=$?
    printf 'BUILD_RC=%s\n' "$build_rc"
    if (( build_rc != 0 )); then
        echo VERIFY=NOT_RUN
    else
        archives=("$D/dist/"*.tar.gz)
        if (( ${#archives[@]} != 1 )) || [[ ! -f ${archives[0]} ]]; then
            echo VERIFY=FAIL
        elif (cd "$D/dist" && sha256sum -c -- "$(basename -- "${archives[0]}").sha256"); then
            verify_rc=0
            /usr/bin/python3 -I -B - "$TREE" "${archives[0]}" "$D" <<'PYTHON' || verify_rc=$?
import hashlib
import json
import os
import sys
import tarfile
from pathlib import Path

source, archive, work = map(Path, sys.argv[1:])
unpacked = work / "unpacked"
with tarfile.open(archive, "r:gz") as stream:
    stream.extractall(unpacked, filter="data")
root = unpacked / "xgw"
for name in ("src/xgw/desync/client.py", "src/xgw/desync/monitor_queue.py",
             "src/xgw/desync/worker.py", "src/xgw/watch/panel.py",
             "src/xgw/watch/zapret2_control.py", "src/xgw/ui/zapret2.js"):
    assert (root / name).read_bytes() == (source / name).read_bytes(), name

sys.path.insert(0, str(root / "src"))
from xgw import zapret2_bundle

native = root / zapret2_bundle.RELATIVE
manifest = zapret2_bundle.validate(native)
assert os.access(native / "nfqws2", os.X_OK)
with (native / "nfqws2").open("rb") as binary:
    assert binary.read(20)[0:4] == b"\x7fELF"
with archive.open("rb") as stream:
    digest = hashlib.file_digest(stream, "sha256").hexdigest()
print(json.dumps({"VERIFY": "PASS", "archive_sha256": digest,
                  "archive_bytes": archive.stat().st_size,
                  "nfqws2_sha256": manifest["files"]["nfqws2"]}))

if not os.path.isdir("/opt/xgw"):
    status = "NO_TARGET"
else:
    try:
        matched = zapret2_bundle.check_install_target(Path("/opt/xgw"), manifest)
        status = "MATCH" if matched else "ABSENT"
    except PermissionError:
        status = "BLOCKED_ACCESS"
    except (ValueError, FileNotFoundError):
        status = "DIFFER_OR_INVALID"
    except OSError:
        status = "UNAVAILABLE"
print(json.dumps({"INSTALLED_BUNDLE": status}))
PYTHON
            printf 'VERIFY_RC=%s\n' "$verify_rc"
        else
            echo VERIFY=FAIL
        fi
    fi
fi
~~~

`BUILD=PASS` означает нулевой код штатного сборщика, включая проверку нативного комплекта и Lua. `VERIFY=PASS` означает совпадение SHA-256 архива, шести файлов из исходного дерева и хешей нативного комплекта после распаковки. Маркер `INSTALLED_BUNDLE` сообщает результат чтения стандартного каталога `/opt/xgw` штатной проверкой установщика. Если существующий комплект той же версии отличается, это отдельное ограничение на обновление. Сохранить результат и не заменять комплект в этом прогоне.

## Отчёт и рабочее окно

При любом исходе опубликовать Markdown `docs/reports/<UTC>_p1-nfqueue-full-release.md` в `docs/thinkcentre-updates`. Указать ID `P1-NFQUEUE-FULL-RELEASE-THINKCENTRE-2026-12-02`, SHA задания, кандидата `f761785cdce0cdc9d3fbfa7efc36d9b4c66546d8`, SHA-256 бандла, ОС, архитектуру, исходы `PIN`, `BUILD`, `VERIFY` и `INSTALLED_BUNDLE`. Для готового архива указать SHA-256, размер и SHA-256 нативного бинарника. Добавить первое расхождение или недостающую зависимость. Логи и готовый архив остаются у исполнителя. Приёмку рабочего API и сравнение профилей в этом прогоне указать как `NOT_RUN`. Для обновления рабочего API и [сравнения профилей](https://github.com/1521572-lang/xgw/blob/dc446fff412f85717ced3c42dae1f24cdec1f407/docs/handoff/P1-NFQUEUE-PROFILE-WINDOW-THINKCENTRE-2026-12-02.md) нужно согласованное окно.
