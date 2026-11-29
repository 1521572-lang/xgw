# ThinkCentre · P1 · остановка демона при сбоях очистки

Проверить `e20685d021c84c1b1be9c632bd450db6e62cd456` на ThinkCentre с Ubuntu 24.04 LTS amd64. Один проход охватывает регрессии, пять остановок временного юнита, сохранность SQLite и точность итогового кода и списка failed_phases. [Бандл кандидата](https://github.com/1521572-lang/xgw/blob/6d6f1db86e6582204c2f1383897b3ee0343f33bf/docs/handoff/artifacts/xgw-p1-daemon-shutdown-failures.bundle) · [Предыдущий отчёт](https://github.com/1521572-lang/xgw/blob/f424f57356cc33b9b20b0bef85d79396c256acba/docs/reports/2026-11-29T220335Z_p1-daemon-shutdown-timing.md)

Flash выполняет доступные фазы, запрашивает терминал при необходимости и публикует один обезличенный отчёт при любом исходе. Каждая остановка относится только к временному пользовательскому юниту с отдельной базой. Штатный шлюз используется для чтения контрольных полей. Команды выполняются без sudo.

## Подготовка и контракты

Выполнять в Bash из полного клона XGW, обычной учётной записью. Если pytest имеется в другой среде, задать XGW_TEST_PYTHON абсолютным путём к её Python.

~~~bash
set -euo pipefail
umask 077
. /etc/os-release
[[ $ID == ubuntu && $VERSION_ID == 24.04 && $EUID != 0 ]]
REPO=$(git rev-parse --show-toplevel)
D=$(mktemp -d /var/tmp/xgw-shutdown-errors.XXXXXXXX)
printf 'PRIVATE_ARTIFACTS %s\n' "$D"
CODE=e20685d021c84c1b1be9c632bd450db6e62cd456
ART=6d6f1db86e6582204c2f1383897b3ee0343f33bf
BASE=9e4c025efb5404086ae601f3dc535a9e881521dd
PY=/usr/bin/python3
TEST_PY=${XGW_TEST_PYTHON:-$PY}
git -C "$REPO" fetch --no-tags origin "$ART"
git -C "$REPO" show "$ART:docs/handoff/artifacts/xgw-p1-daemon-shutdown-failures.bundle" >"$D/code.bundle"
printf '%s  %s\n' '66501ec6bb4b9e0a95cefbebbd772a94cecf13396b60a7b28dcb1f4a69e5021c' "$D/code.bundle" | sha256sum -c -
git -C "$REPO" cat-file -e "$BASE^{commit}" || git -C "$REPO" fetch --no-tags origin "$BASE"
git -C "$REPO" bundle verify "$D/code.bundle"
git -C "$REPO" fetch --no-tags "$D/code.bundle" refs/heads/feat/reproducible-proton-ui-and-manifest
[[ $(git -C "$REPO" rev-parse FETCH_HEAD) == "$CODE" ]]
mkdir -p "$D"/{tree,home,shutdown}
git -C "$REPO" archive "$CODE" | tar -xf - -C "$D/tree"
cd "$D/tree"

host_fields() {
    local unit info
    for unit in xgw.service xgw-xray.service xgw-singbox.service xgw-singbox-blue.service xgw-singbox-green.service; do
        info=$(timeout 5 systemctl show "$unit" -p LoadState -p ActiveState -p MainPID) ||
            [[ $info == *LoadState=not-found* ]] || return 1
        [[ $info == *LoadState=* && $info == *ActiveState=* && $info == *MainPID=* ]] || return 1
        printf '%s\n%s\n' "$unit" "$info"
    done
}
before=0
host_fields >"$D/before" && before=1

contracts=0
env HOME="$D/home" XGW_ROOT="$D/test-root" PYTHONPATH=.:src:tests PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
    timeout -k 5s 18m "$TEST_PY" -B -P -m pytest -o addopts= -p no:cacheprovider \
    -q -rfEs --tb=short --junitxml="$D/contracts.xml" \
    tests/test_daemon.py tests/test_daemon_main.py tests/test_ops.py tests/test_cli_commands.py tests/test_watchdog_progress_gate.py tests/test_freepool_stats.py \
    >"$D/contracts.log" 2>&1 || contracts=$?
printf 'CONTRACTS_RC=%s\n' "$contracts"
tail -n 14 "$D/contracts.log"
~~~

## Временные юниты

В сценариях idle и busy проверяется штатный выход. В cleanup_error отказывает панель. В early_error отказывают первоначальная остановка обработчика перехвата и запись дневника. В status_error отказывают страница статуса и обработчик сетевых событий. При ошибке должны быть измерены все девять фаз, завершены независимые шаги и записан код процесса 1. Для каждого сценария проверить PRAGMA quick_check.

~~~bash
cat >"$D/lab.py" <<'PYTHON'
import json
import logging
import os
import sqlite3
import subprocess
import sys
import threading
import time
from pathlib import Path
from types import SimpleNamespace

FAILURES = {
    "cleanup_error": ["panel"],
    "early_error": ["retire_desync", "diary"],
    "status_error": ["status_page", "net_events"],
}

workspace = Path(sys.argv[1])
sys.path.insert(0, str(workspace / "tree" / "src"))

def daemon_process(case):
    from xgw import cli, config, daemon
    from xgw.paths import Paths
    from xgw.watch import events, notify, status_page

    case_dir = workspace / "shutdown" / case
    paths = Paths(case_dir / "root")
    os.environ["XGW_ROOT"] = str(paths.root)
    paths.ensure()
    paths.config_file.write_text("", encoding="utf-8")
    cfg = config.Config()
    cfg.free_pool.mode = "off"
    cfg.watchdog.interval_s = 30
    logging.basicConfig(level=logging.INFO, format="%(message)s")

    class LabDaemon(daemon.Daemon):
        def tick(self):
            if case in {"busy", "early_error"}:
                def work():
                    if self._stop.wait(12):
                        time.sleep(1.5)

                self._freepool_thread = threading.Thread(target=work, daemon=True)
                self._freepool_thread.start()
            if case == "early_error":
                def fail_write(*_args):
                    raise sqlite3.OperationalError("private database detail")

                self.diary.days()
                self.diary._dirty = True
                self.diary.store.set_meta = fail_write
            (case_dir / "ready").touch()
            if case in {"busy", "early_error"} and self._stop.wait(12):
                time.sleep(0.55)
            return self.machine.state

        def close_desync(self, *, keep_engine=False):
            time.sleep(0.06)
            if case == "early_error" and not getattr(self, "first_close_seen", False):
                self.first_close_seen = True
                raise RuntimeError("private retirement detail")

    class NoNetwork:
        def __init__(self, *args, **kwargs):
            pass

        def start(self):
            pass

        def stop(self):
            time.sleep(0.06)

    class Page(NoNetwork):
        def stop(self):
            super().stop()
            if case == "status_error":
                raise RuntimeError("private status page detail")

    class Events(NoNetwork):
        def stop(self):
            super().stop()
            if case == "status_error":
                raise RuntimeError("private event detail")

    class Panel(NoNetwork):
        def stop(self):
            super().stop()
            if case == "cleanup_error":
                raise RuntimeError("fixture panel stop")

    daemon.Daemon = LabDaemon
    events.NetEvents = Events
    notify.build_sinks = lambda *args, **kwargs: ()
    status_page.StatusPage.from_config = lambda *args: Page()
    cli._sync_panel = lambda *args: Panel()
    cli._require_xray = lambda _paths: paths.opt / "fixture-xray"
    cli._root_problem = lambda *_args: None
    cli._lan_devices = lambda *_args: []
    cli.capture_for = lambda *_args: SimpleNamespace(configured=True, up=lambda: None)
    cli.engine.bypass_mark = lambda *args: None
    cli.engine.make_applier = lambda *args: SimpleNamespace(api=None, service=None)
    cli.engine.make_singbox = lambda *args: None
    args = SimpleNamespace(config_path=paths.config_file, once=False)
    code = cli._cmd_run(args, cfg, paths, logging.getLogger("shutdown-lab"))
    (case_dir / "exit-code").write_text(str(code), encoding="ascii")
    return code

def unit_command(*args, check=True, timeout=25):
    return subprocess.run(args, check=check, timeout=timeout, capture_output=True, text=True)

def inspect_shutdown(case, external, case_dir):
    log = (case_dir / "unit.log").read_text(encoding="utf-8")
    rows = [json.loads(line.split("shutdown=", 1)[1])
            for line in log.splitlines() if "shutdown=" in line]
    assert len(rows) == 1, ("summary count", len(rows))
    entry = rows[0]
    failures = FAILURES.get(case, [])
    assert entry["result"] == ("error" if failures else "complete"), entry
    assert entry["failed_phases"] == failures, entry
    code = int((case_dir / "exit-code").read_text(encoding="ascii"))
    assert code == int(bool(failures)), (case, code)
    assert "private " not in log and "Traceback" not in log, case
    phases = entry["phases_s"]
    assert set(phases) == {
        "finish_tick", "retire_desync", "background", "diary", "store",
        "status_page", "final_desync", "net_events", "panel",
    }, entry
    assert all(value >= 0 for value in phases.values()), entry
    assert sum(phases.values()) <= entry["total_s"] + 0.03, entry
    assert entry["total_s"] <= external + 0.15, (entry, external)
    if case in {"busy", "early_error"}:
        assert phases["finish_tick"] >= 0.5 and phases["background"] >= 0.5, entry
    else:
        assert phases["background"] <= 0.2, entry
    from xgw.paths import Paths
    database = Paths(case_dir / "root").db_file
    with sqlite3.connect(database.as_uri() + "?mode=ro", uri=True) as connection:
        assert connection.execute("PRAGMA quick_check").fetchall() == [("ok",)]
    print(f"{case} SHUTDOWN=PASS process_rc={code} systemctl_s={external:.3f} {json.dumps(entry)}", flush=True)

def run_systemd():
    if "XDG_RUNTIME_DIR" not in os.environ or unit_command(
        "systemctl", "--user", "show-environment", check=False, timeout=5,
    ).returncode:
        print("SHUTDOWN_SYSTEMD=BLOCKED_USER_MANAGER", flush=True)
        return 2
    failed = False
    for case in ("idle", "busy", *FAILURES):
        case_dir = workspace / "shutdown" / case
        case_dir.mkdir()
        unit = f"xgw-shutdown-{workspace.name.rsplit('.', 1)[-1]}-{case}.service"
        log = case_dir / "unit.log"
        try:
            unit_command(
                "systemd-run", "--user", "--quiet", "--service-type=exec", "--unit", unit,
                "--property=TimeoutStopSec=15s", "--property=RuntimeMaxSec=50s",
                f"--property=StandardOutput=append:{log}", f"--property=StandardError=append:{log}",
                sys.executable, "-I", "-B", __file__, str(workspace), case,
            )
            deadline = time.monotonic() + 16
            while not (case_dir / "ready").exists() and time.monotonic() < deadline:
                time.sleep(0.05)
            assert (case_dir / "ready").exists(), "daemon did not enter its first step"
            start = time.monotonic()
            unit_command("systemctl", "--user", "stop", unit)
            elapsed = time.monotonic() - start
            assert elapsed < 15, ("external stop exceeded lab timeout", elapsed)
            assert unit_command("systemctl", "--user", "is-active", "--quiet", unit,
                                check=False).returncode != 0
            inspect_shutdown(case, elapsed, case_dir)
        except (AssertionError, OSError, ValueError, subprocess.SubprocessError) as error:
            print(f"{case} SHUTDOWN=FAIL {type(error).__name__}: {error}", flush=True)
            failed = True
        finally:
            unit_command("systemctl", "--user", "stop", unit, check=False)
            unit_command("systemctl", "--user", "reset-failed", unit, check=False)
    return int(failed)

raise SystemExit(daemon_process(sys.argv[2]) if len(sys.argv) == 3 else run_systemd())
PYTHON
systemd_rc=0
timeout -k 5s 7m "$PY" -I -B "$D/lab.py" "$D" \
    >"$D/shutdown-lab.log" 2>&1 || systemd_rc=$?
printf 'SHUTDOWN_SYSTEMD_RC=%s\n' "$systemd_rc"
cat "$D/shutdown-lab.log"
printf 'HOST_TIMEOUT_STOP=%s\n' "$(systemctl show -p TimeoutStopUSec --value xgw.service)"
if host_fields >"$D/after" && (( before )) && cmp -s "$D/before" "$D/after"; then
    echo HOST_FIELDS=MATCH
else
    echo HOST_FIELDS=DRIFT_OR_UNKNOWN
fi
~~~

| Фаза | Что включить в отчёт |
|---|---|
| PREP | Кандидат, SHA бандла, Ubuntu, Python, pytest и systemd. |
| CONTRACTS | Код, время и passed/failed/skipped. Отдельно сверить продолжение очистки после ошибок, запись дневника, закрытие базы и сохранение прежнего поведения при reload. |
| SYSTEMD | Для каждого из пяти сценариев записать код процесса, failed_phases, total_s и systemctl_s. Подтвердить полный набор фаз и результат SQLite quick_check. |
| HOST_FIELDS | Совпадение состояний до и после, завершение временных юнитов. |

Публиковать агрегаты и первую обезличенную причину при сбое. Если пользовательский менеджер недоступен, отметить фазу BLOCKED и опубликовать результаты контрактов. Приёмка остановки рабочего шлюза ведётся отдельно.

## Публикация

Flash публикует один обезличенный отчёт при любом исходе. Включить SHA карточки и кандидата, UTC, версии Ubuntu, Python, pytest и GitHub CLI, исходы фаз и агрегаты. Задать абсолютный путь к подготовленному Markdown в `REPORT_SRC`. Выполнить из полного клона XGW. При недостатке прав записи запросить доступ и повторить с тем же отчётом.

~~~bash
(
    set -euo pipefail
    umask 077
    [[ $REPORT_SRC == /* && -s $REPORT_SRC ]]
    ref=refs/heads/docs/thinkcentre-updates
    repo=$(git rev-parse --show-toplevel)
    pub=$(mktemp -d)
    file=docs/reports/$(date -u -r "$REPORT_SRC" +%Y-%m-%dT%H%M%SZ)_p1-daemon-shutdown-failures.md
    export GIT_INDEX_FILE="$pub/index"
    local_ref=refs/xgw-report/$(basename "$pub")
    cleanup() {
        git -C "$repo" update-ref -d "$local_ref"
        rm -f -- "$GIT_INDEX_FILE"
        rmdir -- "$pub"
    }
    trap cleanup EXIT
    blob=$(git -C "$repo" hash-object -w -- "$REPORT_SRC")
    for i in 1 2 3; do
        git -C "$repo" fetch --quiet --no-tags --no-write-fetch-head origin "$ref:$local_ref"
        tip=$(git -C "$repo" rev-parse "$local_ref")
        if prev=$(git -C "$repo" rev-parse --verify "$tip:$file" 2>/dev/null); then
            [[ $prev == "$blob" ]] || exit 1
            printf 'PUBLISHED %s %s\n' "$tip" "$file"
            exit 0
        fi
        git -C "$repo" read-tree "$tip"
        git -C "$repo" update-index --add --cacheinfo "100644,$blob,$file"
        tree=$(git -C "$repo" write-tree)
        commit=$(git -C "$repo" -c user.name='XGW acceptance' \
            -c user.email='1521572-lang@users.noreply.github.com' \
            commit-tree "$tree" -p "$tip" -m 'docs: report ThinkCentre P1 daemon shutdown cleanup failures')
        if git -C "$repo" push origin "$commit:$ref"; then
            printf 'PUBLISHED %s %s\n' "$commit" "$file"
            exit 0
        fi
    done
    exit 1
)
~~~

Вернуть ссылку на опубликованный коммит.
