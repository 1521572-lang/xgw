# ThinkCentre · P2-OBS-14 · поля NFQUEUE в HTTP API из архива

Рабочий XGW 0.2.0 не отдаёт глубину очереди. Временно собрать архив исходников поставки из закреплённого кандидата и проверить `GET /api/state` на loopback штатным тестом панели. Системные вызовы и состояние воркера в тесте подменены. Тестовый HTTP-сервер использует свободный порт и приватный каталог. Архив не устанавливается на шлюз. [Результат проверки рабочей версии](https://github.com/1521572-lang/xgw/blob/6a8a75d508f8541c66dd373ee5426967cdc7bef0/docs/reports/2026-12-02T192500Z_p1-nfqueue-profile-preflight.md)

DeepSeek Harness запускает задание вручную на ThinkCentre с Ubuntu 24.04 LTS от обычной учётной записи. Для автоматической очереди требуется регистрация этой рецептуры. Используется [закреплённый бандл](https://github.com/1521572-lang/xgw/blob/d4f72c68169ed9744390cbb59e3bd2c70effe1d2/docs/handoff/artifacts/xgw-p1-nfqueue-profile-delivery.bundle), SHA-256 `ac0188cad95533d9b31f9a2523ee3ff6694ef22c162dec1e21a3c7a86ab68054`.

## Закрепление

Выполнить из полного клона. Если `PIN` не проходит, остальные фазы отметить `NOT_RUN`.

~~~bash
set -euo pipefail
umask 077
D=$(mktemp -d /tmp/xgw-nfqueue.XXXXXXXX)
TREE=$D/candidate
mkdir "$TREE"
REPO=$(git rev-parse --show-toplevel)
git -C "$REPO" fetch origin refs/heads/docs/thinkcentre-updates
HEAD_SHA=$(git -C "$REPO" rev-parse FETCH_HEAD)
card=docs/handoff/P1-NFQUEUE-ARCHIVE-API-THINKCENTRE-2026-12-02.md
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

## Архив и HTTP

Выполнить с Python 3.12. Для HTTP нужен pytest. Если его нет, всё равно выполнить `ARCHIVE`.

~~~bash
PY=${XGW_TEST_PYTHON:-/usr/bin/python3}
archive_rc=0
timeout -k 3s 100s "$PY" -I -B - "$TREE" "$D" >"$D/archive.log" 2>&1 <<'PYTHON' || archive_rc=$?
import runpy
import sys
import tarfile
from pathlib import Path

source, work = map(Path, sys.argv[1:])
builder = runpy.run_path(str(source / "packaging/build_release.py"))
stage = work / "staged"
archive = work / "xgw-api-sources.tar.gz"
builder["stage_sources"](source, stage)
builder["write_archive"](stage, archive)
with tarfile.open(archive) as stream:
    stream.extractall(work / "unpacked", filter="data")
for path in ("src/xgw/desync/client.py", "src/xgw/desync/monitor_queue.py",
             "src/xgw/desync/worker.py", "src/xgw/watch/panel.py",
             "src/xgw/watch/zapret2_control.py", "src/xgw/ui/zapret2.js"):
    assert (work / "unpacked" / "xgw" / path).read_bytes() == (source / path).read_bytes()
print("ARCHIVE=PASS")
PYTHON
printf 'ARCHIVE_RC=%s\n' "$archive_rc"
if (( archive_rc != 0 )); then
    echo HTTP=NOT_RUN
elif ! "$PY" -B -P -c 'import pytest'; then
    echo HTTP=BLOCKED_DEPENDENCY
else
    cat >"$D/test_archive_nfqueue_api.py" <<'PYTHON'
import json
import os
from dataclasses import asdict
from pathlib import Path

from xgw.desync import schema, worker
from xgw.watch import panel, status

pytest_plugins = ("test_panel",)


def test_archive_queue_fields_through_an_authenticated_get(rig, user):
    from test_panel import _snapshot

    expected = Path(os.environ["XGW_TEST_ARCHIVE_SRC"]).resolve()
    for module in (panel, worker):
        assert Path(module.__file__).resolve().is_relative_to(expected)

    cfg = rig.panel.cfg
    cfg.zapret2.mode = "off"
    cfg.zapret2.engine = "off"
    cfg.desync = schema.migrate(vars(cfg.zapret2))
    snapshot = _snapshot()
    snapshot["zapret2_policy_key"] = schema.fingerprint(cfg.desync)
    status.write_status(rig.paths, snapshot)
    off = user.state()["zapret2"]
    assert off["state"] == "off"
    assert off["counters"]["queue_pending_packets"] is None
    assert off["evidence"]["queue_loss_sample"] is None

    cfg.zapret2.engine = "auto"
    cfg.desync = schema.migrate(vars(cfg.zapret2))
    key = schema.fingerprint(cfg.desync)
    slot = worker.WorkerSlot()
    lease = slot.reserve(worker.ENGINE_UNIT, 200, policy_key=key)
    slot.observe_owner(lease, True, worker.QueueOwner("socket:[private]", (0, 0, 12), 0))
    snapshot["zapret2_policy_key"] = key
    snapshot["capture"]["nfqws2"] = {"state": "active", "queue": 200, "profile": "seqovl"}
    snapshot["zapret2_reservation"] = asdict(lease)
    snapshot["zapret2_worker_events"] = slot.snapshot()[1]
    status.write_status(rig.paths, snapshot)
    active = user.state()["zapret2"]
    assert active["state"] == "active" and active["strategy"] == "seqovl"
    assert active["counters"]["queue_pending_packets"] == 0
    sample = active["evidence"]["queue_loss_sample"]
    assert sample["packet_ids"] == 12 and sample["pending_packets"] == 0
    assert "socket:[private]" not in json.dumps(active)

    snapshot["zapret2_reservation"]["generation"] += 1
    status.write_status(rig.paths, snapshot)
    mismatch = user.state()["zapret2"]
    assert mismatch["counters"]["queue_pending_packets"] is None
    assert mismatch["evidence"]["queue_loss_sample"] is None
PYTHON
    src="$D/unpacked/xgw/src"
    http_rc=0
    mkdir -p "$D/home" "$D/runtime"
    chmod 0700 "$D/runtime"
    cd "$D"
    env HOME="$D/home" XDG_RUNTIME_DIR="$D/runtime" PYTHONPATH="$src:$TREE/tests" XGW_TEST_ARCHIVE_SRC="$src" PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
        timeout -k 3s 90s "$PY" -B -P -m pytest -o addopts= -o pythonpath= -p no:cacheprovider \
        -q -rs --junitxml="$D/http.xml" "$D/test_archive_nfqueue_api.py" >"$D/http.log" 2>&1 || http_rc=$?
    printf 'HTTP_RC=%s\n' "$http_rc"
fi
~~~

`ARCHIVE=PASS` означает, что архив исходников сформирован штатным манифестом и шесть указанных файлов совпадают с закреплённым деревом. `HTTP=PASS` означает, что тест прошёл через реальный HTTP-обработчик из распакованного архива. Подтверждены поля с пустыми значениями при выключенной очереди, глубина 0 и число ID при подтверждённом владельце и исчезновение измерения при несовпадении поколения. Нативный бинарник в этой фазе не собирается.

## Сравнение профилей и отчёт

Сравнение A/B остаётся по [исходному ТЗ](https://github.com/1521572-lang/xgw/blob/dc446fff412f85717ced3c42dae1f24cdec1f407/docs/handoff/P1-NFQUEUE-PROFILE-WINDOW-THINKCENTRE-2026-12-02.md) после согласования окна и появления нужных полей на рабочем API. Этот прогон подтверждает поведение архива, поэтому приёмку рабочего API указать отдельно как `NOT_RUN`.

При любом исходе опубликовать Markdown `docs/reports/<UTC>_p1-nfqueue-archive-api.md` в `docs/thinkcentre-updates`. Указать ID `P1-NFQUEUE-ARCHIVE-API-THINKCENTRE-2026-12-02`, SHA задания, кандидата `f761785cdce0cdc9d3fbfa7efc36d9b4c66546d8`, SHA-256 бандла, ОС, исходы `PIN`, `ARCHIVE` и `HTTP`, число тестов и первое расхождение. Ответы API, сессию, JUnit и логи оставить у исполнителя.
