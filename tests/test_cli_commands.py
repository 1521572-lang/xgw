"""Команды этапа 2: apply, status, servers, probe, pin/unpin, run — на подменённом ядре."""

import json
import sqlite3
import time
from contextlib import closing

import links
import pytest
from fakenet import FakeKernel

from xgw import actions, cli, config, engine, usage
from xgw.apply.applier import ApplyOutcome
from xgw.cli import main
from xgw.paths import Paths, atomic_write_json
from xgw.store import Store
from xgw.watch.scan import ScanResult
from xgw.xraycore.api import ApiError, BalancerInfo


class FakeApi:
    def __init__(self):
        self.calls: list[tuple] = []
        self.fail = False
        self.state = BalancerInfo(override=None, selects=())

    def pin(self, balancer, tag):
        if self.fail:
            raise ApiError("нет связи с ядром")
        self.calls.append(("pin", balancer, tag))

    def unpin(self, balancer):
        self.calls.append(("unpin", balancer))

    def balancer_state(self, balancer):
        return self.state


class FakeApplier:
    def __init__(self, api, mode="api"):
        self.api = api
        self.mode = mode
        self.calls: list[tuple[dict, bool]] = []

    def apply(self, config, *, urgent=False, force_now=False):
        self.calls.append((config, force_now))
        return ApplyOutcome(self.mode, ops=["ado: spare-xx-0000"] if self.mode == "api" else [])


@pytest.fixture()
def gateway(tmp_path, monkeypatch):
    """Шлюз с применённым конфигом; Xray, API и метрики подменены."""
    monkeypatch.setenv("XGW_ROOT", str(tmp_path / "root"))
    monkeypatch.delenv("XGW_XRAY_BIN", raising=False)
    config = tmp_path / "config.toml"
    config.write_text(
        "[manual]\nlinks = [" + ", ".join(f'"{link}"' for link in links.FULL_LINKS) + "]\n"
        '[filters]\nexclude_regex = ""\nmax_members = 2\n[dns]\nbootstrap = []\n',
        encoding="utf-8",
    )
    paths = Paths.from_env()
    assert main(["generate", "--config", str(config), "--no-validate",
                 "--out", str(paths.xray_config_file)]) == 0

    api = FakeApi()
    applier = FakeApplier(api)
    monkeypatch.setattr(cli.validate, "find_xray", lambda *_args: tmp_path / "xray")
    monkeypatch.setattr(cli.validate, "validate_config", lambda *_args: (True, "OK"))
    monkeypatch.setattr(cli.engine, "make_api", lambda *_args: api)
    monkeypatch.setattr(cli.engine, "make_applier", lambda *_args: applier)
    monkeypatch.setattr(cli.binary, "installed_version", lambda *_args: (26, 3, 27))

    def no_metrics(_port, **_kwargs):
        raise OSError("connection refused")

    monkeypatch.setattr(cli.metrics, "fetch_metrics", no_metrics)

    # Сеть: вместо nft и ip — подменённое ядро, вместо /proc/sys — каталог теста.
    kernel = FakeKernel()
    proc = tmp_path / "proc"
    (proc / "net/ipv4").mkdir(parents=True)
    (proc / "net/ipv4/ip_forward").write_text("0\n")
    real_capture = cli.capture_for
    monkeypatch.setattr(
        cli, "capture_for",
        lambda cfg, paths, **kwargs: real_capture(
            cfg, paths, runner=kernel, proc_sys=proc, time_uids=(), **kwargs
        ),
    )

    class Gateway:
        pass

    gw = Gateway()
    gw.config, gw.paths, gw.api, gw.applier, gw.tmp = config, paths, api, applier, tmp_path
    gw.kernel = kernel
    gw.run = lambda *args: main([*args, "--config", str(config)])
    gw.applied = lambda: json.loads(paths.xray_config_file.read_text(encoding="utf-8"))
    gw.tags = lambda role: [o["tag"] for o in gw.applied()["outbounds"]
                            if o["tag"].startswith(role + "-")]
    return gw


def _alive(gateway, monkeypatch, dead=()):
    observatory = {
        tag: ({"outbound_tag": tag} if tag in dead else {"alive": True, "delay": 42})
        for tag in gateway.tags("proxy")
    }
    payload = {"observatory": observatory}
    monkeypatch.setattr(cli.metrics, "fetch_metrics", lambda *_args, **_kwargs: payload)


def test_priority_is_set_by_tag_fingerprint_or_name(gateway, capsys):
    """`xgw priority` пишет то же, что выбор в панели (panel.json); демон перечитает."""
    cfg, _warnings = config.load(gateway.config)
    engine.save_inventory(gateway.paths, cfg, engine.collect(
        cfg, gateway.paths, mark=None, logger=cli.log.get_logger("test"), via_xray=False))
    member = gateway.tags("proxy")[0]
    assert gateway.run("priority", member, "high") == 0
    assert "приоритет сервера" in capsys.readouterr().out
    saved = config.load(gateway.config)[0].managed.priority
    (fingerprint,) = saved
    assert saved == {fingerprint: "high"} and fingerprint.startswith(member.rsplit("-", 1)[1])
    assert gateway.run("priority", fingerprint, "high") == 0
    assert "уже высокий" in capsys.readouterr().out
    name = next(item["name"] for item in cli.engine.load_inventory(gateway.paths)
                if item["fingerprint"] == fingerprint)
    assert gateway.run("priority", name, "medium") == 0
    assert config.load(gateway.config)[0].managed.priority == {}
    assert gateway.run("priority", "proxy-zz-0000", "low") == 2
    assert "не найден" in capsys.readouterr().err


# --- apply ---------------------------------------------------------------------


def test_apply_reports_api_path(gateway, capsys):
    assert gateway.run("apply") == 0
    assert "применено через API без перезапуска" in capsys.readouterr().out
    assert len(gateway.applier.calls) == 1 and gateway.applier.calls[0][1] is False
    store = Store(gateway.paths.db_file)
    assert any(event["kind"] == "apply" for event in store.recent_events())
    store.close()


def test_apply_now_forces_restart(gateway):
    assert gateway.run("apply", "--now") == 0
    assert gateway.applier.calls[0][1] is True


def test_apply_deferred_explains_how_to_force(gateway, capsys):
    gateway.applier.mode = "restart_deferred"
    assert gateway.run("apply") == 0
    out = capsys.readouterr().out
    assert "отложен" in out and "xgw apply --now" in out


@pytest.mark.parametrize("mode", ["rejected", "rollback", "failed"])
def test_apply_failure_exit_code(gateway, mode):
    gateway.applier.mode = mode
    assert gateway.run("apply") == 1


def test_apply_without_xray(gateway, monkeypatch, capsys):
    monkeypatch.setattr(cli.validate, "find_xray", lambda *_args: None)
    assert gateway.run("apply") == 1
    assert "xray не найден" in capsys.readouterr().err
    assert gateway.applier.calls == []


def test_apply_refuses_incomplete_subscriptions(gateway, capsys):
    """Подписка недоступна и кэша нет — её серверы из работающего ядра не убираем."""
    gateway.config.write_text(
        gateway.config.read_text(encoding="utf-8")
        + f'[[subscriptions]]\nname = "gone"\nurl = "{(gateway.tmp / "missing.txt").as_uri()}"\n',
        encoding="utf-8",
    )
    assert gateway.run("apply") == 1
    assert "не все подписки получены" in capsys.readouterr().err
    assert gateway.applier.calls == []


def test_apply_restores_active_pin(gateway):
    target = gateway.tags("proxy")[0]
    store = Store(gateway.paths.db_file)
    store.set_meta("pin", json.dumps({"tag": target, "until": time.time() + 600}))
    store.close()
    assert gateway.run("apply") == 0
    assert gateway.api.calls == [("pin", "auto", target)]  # adrules сбросил закрепление в ядре


def test_apply_restores_the_choice_by_server_not_by_stale_tag(gateway):
    """Запасной стал участником (spare-… → proxy-…), а в записи прежний тег: закрепляется
    тот же сервер под новым тегом — закрепление на тег, которого нет, остановило бы трафик.
    Выбранный не отвечает (down) — не закрепляется: трафик ведёт автовыбор."""
    target = gateway.tags("proxy")[0]
    stale = "spare-" + target.split("-", 1)[1]
    store = Store(gateway.paths.db_file)
    store.set_meta("pin", json.dumps({"tag": stale, "until": None}))
    store.close()
    assert gateway.run("apply") == 0
    assert gateway.api.calls == [("pin", "auto", target)]
    store = Store(gateway.paths.db_file)
    store.set_meta("pin", json.dumps({"tag": target, "until": None, "down": time.time()}))
    store.close()
    gateway.api.calls.clear()
    assert gateway.run("apply") == 0
    assert gateway.api.calls == []


def test_lock_timeout_is_reported(gateway, monkeypatch, capsys):
    from xgw.paths import LockTimeout

    def busy(*_args, **_kwargs):
        raise LockTimeout("блокировка занята дольше 60 с")

    gateway.applier.apply = busy
    assert gateway.run("apply") == 1
    assert "идёт другое применение" in capsys.readouterr().err


# --- status / servers ----------------------------------------------------------


def test_traffic_prints_counters_with_a_damaged_subscription_quota(gateway, capsys):
    with closing(Store(gateway.paths.db_file)) as writer:
        writer.add_usage(usage.today(), [(usage.SUB, "main", 3000, 5000, 8000)])
        writer.set_meta("quota", json.dumps({"main": {"total": 10000, "upload": "broken"}}))
    before = gateway.paths.db_file.read_bytes()
    assert gateway.run("traffic") == 0
    text = capsys.readouterr().out
    assert "main: ↓ 5 КБ, ↑ 3 КБ" in text
    assert "по данным подписки" not in text
    assert gateway.paths.db_file.read_bytes() == before


def test_traffic_json_reports_invalid_period_and_database_errors(gateway, capsys):
    assert gateway.run("traffic", "--days", "1000000000000", "--json") == 2
    bad_period = capsys.readouterr()
    assert bad_period.out == "" and "выходит за пределы календаря" in bad_period.err

    gateway.paths.db_file.write_bytes(b"damaged sqlite")
    assert gateway.run("traffic", "--json") == 1
    bad_database = capsys.readouterr()
    assert bad_database.out == "" and "учёт трафика не прочитан" in bad_database.err
    assert gateway.paths.db_file.read_bytes() == b"damaged sqlite"


def test_status_without_applied_config(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("XGW_ROOT", str(tmp_path / "root"))
    config = tmp_path / "config.toml"
    config.write_text("[manual]\nlinks = []\n", encoding="utf-8")
    assert main(["status", "--config", str(config)]) == 1
    assert "xgw apply" in capsys.readouterr().err


def test_status_one_shot_when_daemon_is_not_running(gateway, monkeypatch, capsys):
    members = gateway.tags("proxy")
    _alive(gateway, monkeypatch, dead=members[1:])
    gateway.api.state = BalancerInfo(override=None, selects=(members[0],))
    assert gateway.run("status") == 0
    out = capsys.readouterr().out
    assert "демон XGW не запущен" in out
    assert "Xray 26.3.27: отвечает" in out
    assert "жив, 42 мс" in out and "МЁРТВ" in out
    assert "← выбран" in out and "Трафик проверок" in out
    assert "NL-1" in out  # имена узлов — из хранилища


def test_status_xray_down(gateway, capsys):
    assert gateway.run("status") == 0
    out = capsys.readouterr().out
    assert "НЕ ОТВЕЧАЕТ" in out and "нет данных" in out


def test_status_prefers_fresh_daemon_snapshot(gateway, capsys):
    snapshot = {
        "updated": time.time(), "daemon": True, "state": "DEGRADED",
        "action": "часть серверов недоступна — замена на запасные", "since": time.time() - 120,
        "xray": {"ok": True, "version": "26.3.27"}, "members": [], "spares": [],
        "selecting": [], "pin": None, "quota": {}, "budget": {}, "pending_restart": True,
        "events": [{"ts": time.time(), "kind": "rotation", "detail": "замена участников"}],
    }
    gateway.paths.status_file.parent.mkdir(parents=True, exist_ok=True)
    gateway.paths.status_file.write_text(json.dumps(snapshot), encoding="utf-8")
    assert gateway.run("status") == 0
    out = capsys.readouterr().out
    assert "Состояние: DEGRADED" in out and "замена на запасные" in out
    assert "Ожидает окна перезапуска" in out and "rotation: замена участников" in out

    snapshot["updated"] = time.time() - 3600  # демон давно не писал статус — он не запущен
    gateway.paths.status_file.write_text(json.dumps(snapshot), encoding="utf-8")
    assert gateway.run("status") == 0
    assert "демон XGW не запущен" in capsys.readouterr().out


@pytest.mark.parametrize(("key", "note"), [
    ("scan_wait", "Проверка запасных ждёт подключения к интернету."),
    ("refresh_wait", "Обновление подписок ждёт подключения к интернету."),
    ("speed_wait", "Замер скорости ждёт подключения к интернету."),
])
def test_status_reads_wait_only_from_a_fresh_daemon_snapshot(gateway, capsys, key, note):
    snapshot = {
        "updated": time.time(), "daemon": True, "state": "WAN_DOWN",
        "xray": {"ok": False}, key: note,
    }
    for offset in (3600, -3600, 0):
        snapshot["updated"] = time.time() + offset
        fresh = offset == 0
        cli.status.write_status(gateway.paths, snapshot)
        before = gateway.paths.status_file.read_bytes()
        assert gateway.run("status") == 0
        assert (note in capsys.readouterr().out) is fresh
        assert gateway.run("status", "--json") == 0
        state = json.loads(capsys.readouterr().out)
        assert state["daemon"] is fresh
        assert state.get(key) == (note if fresh else None)
        assert gateway.paths.status_file.read_bytes() == before


def test_status_one_shot_filters_invalid_sqlite_events(gateway, monkeypatch, capsys):
    monkeypatch.setattr(cli, "_daemon_down", lambda _paths: False)
    gateway.paths.status_file.unlink(missing_ok=True)
    db = gateway.paths.db_file
    with closing(Store(db)) as store:
        previous = store.recent_events()
        store.add_event("apply", "целая строка из базы")
        with store.conn:
            store.conn.executemany("INSERT INTO events (ts, kind, detail) VALUES (?, ?, ?)", [
                (1e30, "apply", "недопустимое время"),
                (None, "apply", "старая строка без времени"),
                (200, "apply", b"invalid blob"),
            ])
    before = db.read_bytes()

    assert gateway.run("status", "--json") == 0
    events = json.loads(capsys.readouterr().out)["events"]
    assert [row["detail"] for row in events[:2]] == [
        "старая строка без времени", "целая строка из базы",
    ]
    assert events[2:] == previous
    assert db.read_bytes() == before


def test_status_preserves_valid_events_when_journal_rows_are_damaged(gateway, capsys):
    events = [
        {"ts": time.time(), "kind": "apply", "detail": "новое событие"},
        {"kind": "rotation", "detail": "старое событие"},
    ]
    damaged = {"ts": 1e30, "kind": "apply", "detail": "повреждённое событие"}
    snapshot = {"updated": time.time(), "daemon": True, "state": "HEALTHY",
                "events": [events[0], damaged, None, events[1]]}
    cli.status.write_status(gateway.paths, snapshot)
    before = gateway.paths.status_file.read_bytes()
    assert gateway.run("status") == 0
    text = capsys.readouterr().out
    assert "Состояние: HEALTHY" in text
    assert text.index(events[0]["detail"]) < text.index(events[1]["detail"])
    assert damaged["detail"] not in text
    assert gateway.run("status", "--json") == 0
    result = json.loads(capsys.readouterr().out)
    assert result["daemon"] is True and result["events"] == events
    assert gateway.paths.status_file.read_bytes() == before


@pytest.mark.parametrize("fields", [
    {"updated": "NaN"}, {"members": ["bad row"]},
    {"capture": "busy"}, {"singbox": ["active"]}, {"quota": {"main": {"total": "100"}}},
    {"subscriptions": [{"name": "main", "cache_reason": "offline", "last_ok_ts": 1e30}]},
])
def test_status_falls_back_when_the_daemon_snapshot_is_invalid(gateway, capsys, fields):
    snapshot = {"updated": time.time(), "daemon": True, "state": "DEGRADED",
                "xray": {"ok": False}, "scan_wait": "Проверка запасных в очереди.", **fields}
    cli.status.write_status(gateway.paths, snapshot)
    before = gateway.paths.status_file.read_bytes()
    assert gateway.run("status", "--json") == 0
    result = json.loads(capsys.readouterr().out)
    assert not result["daemon"] and "scan_wait" not in result
    assert gateway.paths.status_file.read_bytes() == before


def test_status_reads_a_legacy_partial_quota(gateway, capsys):
    quota = {"old": {"download": 1.5e9, "expire": None}}
    cli.status.write_status(gateway.paths, {
        "updated": time.time(), "daemon": True, "state": "HEALTHY", "quota": quota,
    })
    before = gateway.paths.status_file.read_bytes()
    assert gateway.run("status") == 0
    assert "Квота «old»: израсходовано 1.5 ГБ" in capsys.readouterr().out
    assert gateway.run("status", "--json") == 0
    result = json.loads(capsys.readouterr().out)
    assert result["daemon"] is True and result["quota"] == quota
    assert gateway.paths.status_file.read_bytes() == before


def test_status_reads_legacy_subscription_errors_without_a_saved_set(gateway, capsys):
    subscriptions = [{"name": "old", "cache_reason": "провайдер недоступен"}]
    errors = {"old": {"error": "провайдер недоступен"}}
    cli.status.write_status(gateway.paths, {
        "updated": time.time(), "daemon": True, "state": "HEALTHY",
        "subscriptions": subscriptions, "sub_errors": errors,
    })
    before = gateway.paths.status_file.read_bytes()
    assert gateway.run("status") == 0
    assert ("Подписка «old»: не обновилась (провайдер недоступен) — сохранённого набора нет"
            in capsys.readouterr().out)
    assert gateway.run("status", "--json") == 0
    result = json.loads(capsys.readouterr().out)
    assert result["daemon"] is True
    assert result["subscriptions"] == subscriptions and result["sub_errors"] == errors
    assert gateway.paths.status_file.read_bytes() == before


def test_status_reads_scan_ledger_without_a_complete_forecast(gateway, capsys):
    budget = {"total_mb": 10, "scan_actual_24h": {"bytes": 1200, "attempts": 2}}
    cli.status.write_status(gateway.paths, {
        "updated": time.time(), "daemon": True, "state": "HEALTHY", "budget": budget,
    })
    before = gateway.paths.status_file.read_bytes()
    assert gateway.run("status") == 0
    text = capsys.readouterr().out
    assert "Состояние: HEALTHY" in text
    assert "Журнал проверок за 24 ч: 1.2 КБ тела, попыток 2" in text
    assert "Трафик проверок:" not in text
    assert gateway.run("status", "--json") == 0
    assert json.loads(capsys.readouterr().out)["budget"] == budget
    assert gateway.paths.status_file.read_bytes() == before


def test_status_preserves_valid_network_observations(gateway, capsys):
    host = {"host": "old.example", "errors": 1}
    good = {"entry": "tls://192.0.2.1", "ok": True}
    down = {"entry": "tls://192.0.2.2", "ok": False}
    cli.status.write_status(gateway.paths, {
        "updated": time.time(), "daemon": True, "state": "HEALTHY",
        "probe_hosts": {"hosts": [host, {"host": "broken", "paused_until": "bad"}]},
        "resolvers": {"results": [good, None, {"entry": "unknown"}, down]},
    })
    before = gateway.paths.status_file.read_bytes()
    assert gateway.run("status") == 0
    text = capsys.readouterr().out
    assert "Состояние: HEALTHY" in text
    assert "bootstrap-DNS: не отвечают 1 из 2: tls://192.0.2.2" in text
    assert "old.example: удачно 0, ошибок 1" in text and "(активный)" not in text
    assert gateway.run("status", "--json") == 0
    result = json.loads(capsys.readouterr().out)
    assert result["probe_hosts"] == {"hosts": [host]}
    assert result["resolvers"] == {"results": [good, down]}
    assert gateway.paths.status_file.read_bytes() == before


def test_status_identifies_the_active_probe_before_masking_urls(gateway, capsys):
    cfg, _ = config.load(gateway.config)
    first = {"host": "probe.example", "url": "https://probe.example/first", "errors": 2}
    second = {"host": "probe.example", "url": "https://probe.example/second"}
    snapshot = cli.status.collect_status(
        cfg, gateway.paths, [], observatory=None, xray_ok=True, daemon=True,
        state="HEALTHY", probe_hosts={"current": second["url"], "hosts": [first, second]},
    )
    cli.status.write_status(gateway.paths, snapshot)
    before = gateway.paths.status_file.read_bytes()
    assert gateway.run("status") == 0
    text = capsys.readouterr().out
    assert "probe.example: удачно 0, ошибок 2" in text
    assert "probe.example (активный): удачно 0, ошибок 0" in text
    assert text.count("(активный)") == 1
    assert gateway.run("status", "--json") == 0
    probe_hosts = json.loads(capsys.readouterr().out)["probe_hosts"]
    masked_url = "https://probe.example/…"
    assert probe_hosts == {"current": masked_url, "hosts": [
        {**first, "url": masked_url, "active": False},
        {**second, "url": masked_url, "active": True},
    ]}
    assert gateway.paths.status_file.read_bytes() == before

    snapshot["probe_hosts"] = {
        "current": masked_url, "hosts": [
            {**first, "url": masked_url}, {**second, "url": masked_url},
        ],
    }
    cli.status.write_status(gateway.paths, snapshot)
    assert gateway.run("status") == 0
    text = capsys.readouterr().out
    assert "ошибок 2" in text and "(активный)" not in text


def test_one_shot_status_keeps_valid_bootstrap_dns_results(gateway, capsys):
    from xgw.watch.resolvers import META

    failed = {"entry": "tls://192.0.2.2", "ok": False}
    with closing(Store(gateway.paths.db_file)) as store:
        store.set_meta(META, json.dumps({"results": [None, failed, {"entry": "unknown"}]}))
    assert gateway.run("status") == 0
    assert "bootstrap-DNS: не отвечают 1 из 1: tls://192.0.2.2" in capsys.readouterr().out
    assert gateway.run("status", "--json") == 0
    result = json.loads(capsys.readouterr().out)
    assert result["daemon"] is False and result["resolvers"] == {"results": [failed]}


def test_status_falls_back_when_the_snapshot_exceeds_json_nesting(
    gateway, capsys, snapshot_beyond_json_nesting,
):
    payload = snapshot_beyond_json_nesting
    gateway.paths.status_file.parent.mkdir(parents=True, exist_ok=True)
    gateway.paths.status_file.write_bytes(payload)
    assert gateway.run("status", "--json") == 0
    result = json.loads(capsys.readouterr().out)
    assert result["daemon"] is False and "extra" not in result
    assert gateway.paths.status_file.read_bytes() == payload


@pytest.mark.parametrize("singbox", [None, {"mode": "xray", "version": "1.14.3"}])
def test_status_reads_singbox_generations_with_optional_runtime_sections(
    gateway, capsys, monkeypatch, singbox,
):
    from xgw.apply import singbox_process

    generations = {"active": "a", "draining": None}
    monkeypatch.setattr(singbox_process, "summary", lambda paths: generations)
    snapshot = {"updated": time.time(), "daemon": True, "state": "HEALTHY",
                "capture": None, "singbox": singbox}
    cli.status.write_status(gateway.paths, snapshot)
    before = gateway.paths.status_file.read_bytes()
    assert gateway.run("status") == 0
    assert "Состояние: HEALTHY" in capsys.readouterr().out
    assert gateway.run("status", "--json") == 0
    result = json.loads(capsys.readouterr().out)
    assert result["daemon"] is True
    assert result["singbox"] == {**(singbox or {}), "generations": generations}
    assert gateway.paths.status_file.read_bytes() == before


def test_status_reads_a_legacy_snapshot_without_kernel_and_health_fields(gateway, capsys):
    snapshot = {
        "updated": time.time(), "daemon": True, "state": "HEALTHY",
        "members": [{"tag": "proxy-old"}],
        "spares": [{"tag": "spare-old"}, {"tag": "spare-checked", "verdict": "OK", "bytes": 1024}],
    }
    cli.status.write_status(gateway.paths, snapshot)
    before = gateway.paths.status_file.read_bytes()
    assert gateway.run("status") == 0
    out = capsys.readouterr().out
    assert "proxy-old" in out and "нет данных" in out
    assert "spare-old" in out and "не проверялся" in out
    assert "spare-checked" in out and "OK" in out
    assert "Б за" not in out
    assert gateway.run("status", "--json") == 0
    result = json.loads(capsys.readouterr().out)
    assert result["daemon"] and "xray" not in result
    assert result["members"] == snapshot["members"] and result["spares"] == snapshot["spares"]
    assert gateway.paths.status_file.read_bytes() == before


def test_status_preserves_spare_verdict_when_the_measurement_is_damaged(gateway, capsys):
    spare = {"tag": "spare-checked", "verdict": "FROZEN"}
    cli.status.write_status(gateway.paths, {
        "updated": time.time(), "daemon": True, "state": "HEALTHY",
        "spares": [{**spare, "bytes": "bad", "seconds": -1, "scanned": 1e30}],
    })
    before = gateway.paths.status_file.read_bytes()
    assert gateway.run("status") == 0
    text = capsys.readouterr().out
    assert "Состояние: HEALTHY" in text and "FROZEN (—)" in text
    assert "Б за" not in text
    assert gateway.run("status", "--json") == 0
    assert json.loads(capsys.readouterr().out)["spares"] == [spare]
    assert gateway.paths.status_file.read_bytes() == before


def test_status_preserves_member_with_invalid_measurements(gateway, capsys):
    down = {"tag": "proxy-down", "alive": False}
    up = {"tag": "proxy-up", "alive": True, "delay_ms": 0, "speed_mbps": "8.5"}
    cli.status.write_status(gateway.paths, {
        "updated": time.time(), "daemon": True, "state": "HEALTHY",
        "members": [{**down, "dead_since": "bad", "speed_mbps": "bad"}, up],
        "selecting": ["proxy-up", {"tag": "bad"}],
    })
    before = gateway.paths.status_file.read_bytes()
    assert gateway.run("status") == 0
    text = capsys.readouterr().out
    assert "Состояние: HEALTHY" in text and "МЁРТВ" in text and "уже" not in text
    assert "жив, 0 мс, 8,5 Мбит/с" in text and "← выбран" in text
    assert gateway.run("status", "--json") == 0
    result = json.loads(capsys.readouterr().out)
    assert result["members"] == [down, up] and result["selecting"] == ["proxy-up"]
    assert gateway.paths.status_file.read_bytes() == before


def test_status_preserves_main_and_current_pin_when_snapshot_route_summaries_are_damaged(
    gateway, capsys,
):
    cli.status.write_status(gateway.paths, {
        "updated": time.time(), "daemon": True, "state": "HEALTHY",
        "pin": {"tag": "proxy-old", "until": 1e30},
        "main": {"tag": "proxy-main", "mbps": "bad", "since": "bad"},
        "reserve": {"name": "резерв без тега"},
    })
    before = gateway.paths.status_file.read_bytes()
    assert gateway.run("status") == 0
    text = capsys.readouterr().out
    assert "Состояние: HEALTHY" in text and "Основной сервер: proxy-main" in text
    assert "Резервный выход:" not in text and "proxy-old" not in text

    pin = {"tag": "proxy-current", "until": None}
    with closing(Store(gateway.paths.db_file)) as store:
        store.set_meta("pin", json.dumps(pin))
    assert gateway.run("status", "--json") == 0
    result = json.loads(capsys.readouterr().out)
    assert result["daemon"] is True and result["pin"] == pin
    assert result["main"] == {"tag": "proxy-main"} and result["reserve"] is None
    assert gateway.paths.status_file.read_bytes() == before


def test_status_preserves_daemon_state_when_capture_details_are_damaged(gateway, capsys):
    config_text = gateway.config.read_text(encoding="utf-8")
    gateway.config.write_text(
        config_text + "[capture]\nlan = false\nlocal = false\n", encoding="utf-8",
    )
    cli.status.write_status(gateway.paths, {
        "updated": time.time(), "daemon": True, "state": "HEALTHY",
        "capture": {"mode": "on", "lan": True, "bypass": [{}, "bad"]},
    })
    before = gateway.paths.status_file.read_bytes()
    assert gateway.run("status") == 0
    text = capsys.readouterr().out
    assert "Состояние: HEALTHY" in text and "bad" not in text
    assert gateway.run("status", "--json") == 0
    result = json.loads(capsys.readouterr().out)
    assert result["daemon"] is True and result["capture"] is None
    assert gateway.paths.status_file.read_bytes() == before


def test_status_says_the_daemon_service_is_stopped(gateway, monkeypatch, capsys):
    """Службу xgw остановили: свежий файл статуса ещё лежит, но наблюдения больше нет —
    `xgw status` говорит это первой строкой и отвечает кодом 3, а не 0."""
    snapshot = {
        "updated": time.time(), "daemon": True, "state": "DEGRADED", "action": "замена",
        "since": time.time() - 120, "xray": {"ok": True, "version": "26.3.27"},
        "members": [], "spares": [], "selecting": [], "pin": None, "quota": {}, "budget": {},
        "events": [], "scan_wait": "Проверка запасных в очереди.",
    }
    gateway.paths.status_file.parent.mkdir(parents=True, exist_ok=True)
    gateway.paths.status_file.write_text(json.dumps(snapshot), encoding="utf-8")
    unit = gateway.paths.systemd_dir / "xgw.service"
    unit.parent.mkdir(parents=True, exist_ok=True)
    unit.write_text("[Service]\n", encoding="utf-8")
    answers = {"state": "inactive\n"}
    monkeypatch.setattr(cli.cmd, "run", lambda argv, **_kwargs: answers["state"])

    assert gateway.run("status") == cli.DAEMON_DOWN_EXIT
    out = capsys.readouterr().out
    assert out.startswith("Состояние: СЛУЖБА xgw НЕ РАБОТАЕТ") and "DEGRADED" not in out
    assert "sudo systemctl start xgw" in out
    assert snapshot["scan_wait"] not in out
    assert gateway.run("status", "--json") == cli.DAEMON_DOWN_EXIT
    stopped = json.loads(capsys.readouterr().out)
    assert stopped["daemon_down"] is True and "scan_wait" not in stopped

    answers["state"] = "active\n"  # служба работает — статус демона снова в силе
    assert gateway.run("status") == 0
    out = capsys.readouterr().out
    assert "Состояние: DEGRADED" in out and snapshot["scan_wait"] in out


def test_status_json_and_quota(gateway, monkeypatch, capsys):
    _alive(gateway, monkeypatch)
    store = Store(gateway.paths.db_file)
    store.set_meta("quota", json.dumps(
        {"main": {"upload": 10**9, "download": 39 * 10**9, "total": 100 * 10**9,
                  "expire": 1798761600}}))
    store.close()
    assert gateway.run("status", "--json") == 0
    status = json.loads(capsys.readouterr().out)
    assert status["daemon"] is False and status["xray"]["ok"] is True
    assert [member["alive"] for member in status["members"]] == [True, True]
    assert status["budget"]["limit_mb"] == 1024
    assert gateway.run("status") == 0
    assert "израсходовано 40.0 ГБ из 100.0 ГБ" in capsys.readouterr().out


@pytest.mark.parametrize("fresh", [False, True])
def test_status_and_servers_do_not_create_state(gateway, capsys, fresh):
    paths = gateway.paths
    paths.db_file.unlink(missing_ok=True)
    if fresh:
        cli.status.write_status(
            paths, {"updated": time.time(), "daemon": True, "xray": {"ok": False}},
        )
    for command in ("status", "servers"):
        assert gateway.run(command, "--json") == 0
        data = json.loads(capsys.readouterr().out)
        assert data["daemon"] is fresh and data["pin"] is None
        assert not paths.db_file.exists()


def test_one_shot_status_reads_the_legacy_scan_journal_without_migration(gateway, capsys):
    path = gateway.paths.db_file
    tag = gateway.tags("proxy")[0]
    path.unlink(missing_ok=True)
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("CREATE TABLE meta (key, value)")
        db.execute("INSERT INTO meta VALUES ('pin', ?)", (json.dumps({"tag": tag}),))
        db.execute("CREATE TABLE scan_bodies (ts REAL, origin TEXT, bytes INTEGER, "
                   "source TEXT, quota_bytes INTEGER)")
        db.execute("INSERT INTO scan_bodies VALUES (?, 'cli', 220, NULL, NULL)", (time.time(),))
    before = path.read_bytes()

    assert gateway.run("status", "--json") == 0
    data = json.loads(capsys.readouterr().out)
    assert data["pin"]["tag"] == tag
    assert data["budget"]["scan_actual_24h"]["by_purpose"] == {
        "scan": {"bytes": 220, "attempts": 1}
    }
    assert path.read_bytes() == before
    cli.status.write_status(gateway.paths, {**data, "daemon": True, "pin": None})
    assert gateway.run("status", "--json") == 0
    fresh = json.loads(capsys.readouterr().out)
    assert fresh["daemon"] is True and fresh["pin"]["tag"] == tag
    assert path.read_bytes() == before


def test_one_shot_status_reads_pin_and_quota_from_one_snapshot(gateway, monkeypatch, capsys):
    path = gateway.paths.db_file
    first, second = gateway.tags("proxy")
    old_quota = {"main": {"upload": 0, "download": 5, "total": 100}}
    new_quota = {"main": {"upload": 0, "download": 15, "total": 100}}
    read_nodes = Store.all_nodes
    with closing(Store(path)) as writer:
        assert writer.conn.execute("PRAGMA journal_mode = WAL").fetchone()[0] == "wal"
        writer.set_meta("pin", json.dumps({"tag": first}))
        writer.set_meta("quota", json.dumps(old_quota))

        def read_then_update(reader):
            rows = read_nodes(reader)
            assert reader.conn.in_transaction
            with writer.conn:
                writer.conn.execute("UPDATE meta SET value = ? WHERE key = 'pin'",
                                    (json.dumps({"tag": second}),))
                writer.conn.execute("UPDATE meta SET value = ? WHERE key = 'quota'",
                                    (json.dumps(new_quota),))
            return rows

        with monkeypatch.context() as patch:
            patch.setattr(Store, "all_nodes", read_then_update)
            assert gateway.run("status", "--json") == 0
        before = json.loads(capsys.readouterr().out)
        assert gateway.run("status", "--json") == 0
        after = json.loads(capsys.readouterr().out)

    assert (before["pin"]["tag"], before["quota"]) == (first, old_quota)
    assert (after["pin"]["tag"], after["quota"]) == (second, new_quota)


def test_cli_status_leaves_pending_scan_accounting_for_the_watchdog(gateway, capsys):
    paths = gateway.paths
    when = time.time() - 1
    with closing(Store(paths.db_file)) as writer:
        writer.record_scan_body("unused", 11, "cli", None, when)
    pending = paths.db_file.with_name("state.db.scan-pending") / ("a" * 32 + ".json")
    atomic_write_json(pending, [when, "daemon", 7, None, None, "e2e"])
    before = paths.db_file.read_bytes()

    assert gateway.run("status", "--json") == 0
    cli_snapshot = json.loads(capsys.readouterr().out)
    assert cli_snapshot["budget"]["scan_actual_24h"]["bytes"] == 11
    assert pending.exists() and paths.db_file.read_bytes() == before

    cfg = config.load(gateway.config)[0]
    daemon_snapshot = cli.status.collect_status(
        cfg, paths, [], observatory=None, xray_ok=False, daemon=True)
    assert daemon_snapshot["budget"]["scan_actual_24h"]["bytes"] == 18
    assert not pending.exists()
    assert gateway.run("status", "--json") == 0
    after = json.loads(capsys.readouterr().out)
    assert after["budget"]["scan_actual_24h"]["bytes"] == 18


def test_servers_lists_members_and_spares(gateway, monkeypatch, capsys):
    _alive(gateway, monkeypatch)
    assert gateway.run("servers") == 0
    out = capsys.readouterr().out
    assert "Участники балансировщика (2)" in out and "Запасные (2)" in out
    assert all(tag in out for tag in gateway.tags("proxy") + gateway.tags("spare"))
    assert "не проверялся" in out and "Состояние" not in out


# --- probe ---------------------------------------------------------------------


def _fake_scans(monkeypatch, verdicts: dict[str, str]):
    seen: list[tuple[str, str]] = []

    def scan_node(info, _cfg, *, probe_pass, **_kwargs):
        seen.append((info.tag, probe_pass))
        verdict = verdicts.get(info.tag, "OK")
        size = 65536 if verdict == "OK" else 16384
        return ScanResult(info.tag, verdict, size, 0.4, "" if verdict == "OK" else "тишина 5 с")

    monkeypatch.setattr(cli.scan, "scan_node", scan_node)
    return seen


def test_probe_all_saves_results(gateway, monkeypatch, capsys):
    spare = gateway.tags("spare")[0]
    seen = _fake_scans(monkeypatch, {spare: "FROZEN"})
    assert gateway.run("probe", "--all") == 0
    out = capsys.readouterr().out
    assert len(seen) == 4  # два участника и два запасных
    # пароль проб — из применённого конфига: у работающего Xray действует именно он
    probe_in = next(
        item for item in gateway.applied()["inbounds"] if item["tag"].startswith("probe-")
    )
    password = probe_in["settings"]["accounts"][0]["pass"]
    assert {used for _tag, used in seen} == {password}
    assert "FROZEN" in out and "16384 Б" in out and out.count("OK") == 3
    store = Store(gateway.paths.db_file)
    scans = store.scans()
    store.close()
    assert scans[spare.replace("spare-", "probe-")]["verdict"] == "FROZEN"
    assert len(scans) == 4
    capsys.readouterr()
    assert gateway.run("servers") == 0
    assert "FROZEN, 16384 Б" in capsys.readouterr().out  # результат виден в списке запасных


def test_probe_single_tag_exit_code(gateway, monkeypatch, capsys):
    member, spare = gateway.tags("proxy")[0], gateway.tags("spare")[0]
    seen = _fake_scans(monkeypatch, {spare: "STALL_BEFORE_BODY"})
    assert gateway.run("probe", member) == 0
    assert gateway.run("probe", spare) == 1  # узел не прошёл проверку
    assert [tag for tag, _password in seen] == [member, spare]
    capsys.readouterr()
    assert gateway.run("probe", "proxy-zz-0000") == 2
    assert "нет в рабочем конфиге" in capsys.readouterr().err
    # Отчёт audit6: слово без дефиса («нет» вместо тега) проверяло все серверы подряд.
    assert gateway.run("probe", "нет") == 2
    assert gateway.run("probe", member.split("-", 1)[1]) == 0  # общая часть тега «nl-1a2b»
    assert [tag for tag, _password in seen] == [member, spare, member]


# --- pin / unpin ---------------------------------------------------------------


def test_pin_and_unpin(gateway, capsys):
    target = gateway.tags("proxy")[0]
    assert gateway.run("pin", target, "--ttl", "5m") == 0
    out = capsys.readouterr().out
    assert "выбран вручную на 5m: весь трафик идёт через него" in out
    assert "трафик временно поведёт автовыбор" in out
    assert "демон XGW не запущен" in out  # срок и отказы некому отслеживать — предупреждаем
    assert gateway.api.calls == [("pin", "auto", target)]
    store = Store(gateway.paths.db_file)
    pin = json.loads(store.get_meta("pin"))
    assert store.recent_events(1)[0]["detail"].startswith("[cli:set] ")
    store.close()
    assert pin["tag"] == target and 290 < pin["until"] - time.time() <= 300

    assert gateway.run("status") == 0
    assert "Выбран вручную до " in capsys.readouterr().out

    assert gateway.run("unpin") == 0
    assert gateway.api.calls[-1] == ("unpin", "auto")
    assert gateway.run("unpin") == 0  # повторный запрос тоже журналируется как команда
    store = Store(gateway.paths.db_file)
    assert store.get_meta("pin") == ""
    assert [row["detail"] for row in store.recent_events(2)] == [
        "[cli:unpin] команда возврата к автовыбору выполнена",
    ] * 2
    store.close()


@pytest.mark.parametrize("command", ["pin", "unpin"])
def test_pin_event_failure_rolls_back_metadata(gateway, command):
    cfg, _ = config.load(gateway.config)
    target = gateway.tags("proxy")[0]
    with closing(Store(gateway.paths.db_file)) as store:
        store.set_meta("pin", "previous")
        before = store.recent_events()
        store.conn.execute(
            "CREATE TRIGGER reject_pin BEFORE INSERT ON events WHEN NEW.kind = 'pin' "
            "BEGIN SELECT RAISE(ABORT, 'event rejected'); END"
        )
        with pytest.raises(sqlite3.IntegrityError, match="event rejected"):
            if command == "pin":
                actions.pin(cfg, gateway.paths, target, "5m", source="panel")
            else:
                actions.unpin(cfg, gateway.paths, source="panel")
        assert store.get_meta("pin") == "previous"
        assert store.recent_events() == before


def test_pin_validates_arguments(gateway, capsys):
    target = gateway.tags("proxy")[0]
    assert gateway.run("pin", target, "--ttl", "вечно") == 2
    assert gateway.run("pin", target, "--ttl", "48h") == 2  # дольше суток — только бессрочно
    assert gateway.run("pin", "proxy-zz-0000") == 2
    assert "такого сервера нет ни в работе, ни среди запасных" in capsys.readouterr().err
    assert gateway.api.calls == []


def test_any_server_can_be_chosen_for_good(gateway, capsys):
    """Как в клиентах VPN: выбрать можно и запасной, и без срока (--ttl forever)."""
    spare = gateway.tags("spare")[0]
    assert gateway.run("pin", spare, "--ttl", "forever") == 0
    assert "пока не вернёте автовыбор" in capsys.readouterr().out
    assert gateway.api.calls == [("pin", "auto", spare)]
    store = Store(gateway.paths.db_file)
    pin = json.loads(store.get_meta("pin"))
    store.close()
    assert pin["tag"] == spare and pin["until"] is None and pin["down"] is None
    assert gateway.run("status") == 0
    out = capsys.readouterr().out
    assert "Выбран вручную: «" in out and "весь трафик через него" in out


def test_pin_api_error(gateway, capsys):
    gateway.api.fail = True
    assert gateway.run("pin", gateway.tags("proxy")[0]) == 1
    assert "нет связи с ядром" in capsys.readouterr().err
    store = Store(gateway.paths.db_file)
    assert not store.get_meta("pin")
    store.close()


# --- enable / disable / net ----------------------------------------------------


@pytest.fixture()
def network(gateway, monkeypatch):
    """Шлюз с LAN-картой; команда запущена от root, Xray отвечает."""
    text = gateway.config.read_text(encoding="utf-8")
    gateway.config.write_text(text + '[network]\nlan_if = "lan0"\n', encoding="utf-8")
    monkeypatch.setattr(cli, "_root_problem", lambda cfg=None: None)
    monkeypatch.setattr(cli.engine, "healthy_http_in", lambda _cfg: ("127.0.0.1", 10809))
    return gateway


def test_enable_and_disable(network, capsys):
    assert network.run("enable") == 0
    out = capsys.readouterr().out
    assert "перехват включён: сеть lan0 и эта машина — через Xray" in out
    assert "внимание" not in out
    assert "tproxy to 127.0.0.1:12345" in network.kernel.table and network.kernel.rules

    assert network.run("disable") == 0
    out = capsys.readouterr().out
    assert "перехват снят: трафик идёт напрямую" in out and "роутером для сети lan0" in out
    assert "sudo xgw enable" in out  # как вернуть
    assert "tproxy" not in network.kernel.table and "masquerade" in network.kernel.table
    assert network.kernel.rules == []
    store = Store(network.paths.db_file)
    assert [event["kind"] for event in store.recent_events()].count("capture") == 2
    store.close()


def test_enable_warns_when_xray_is_down(network, monkeypatch, capsys):
    monkeypatch.setattr(cli.engine, "healthy_http_in", lambda _cfg: None)
    assert network.run("enable") == 0
    out = capsys.readouterr().out
    # fail-closed: без Xray интернета не будет — команда говорит об этом сразу.
    assert "внимание: Xray не отвечает" in out and "sudo xgw disable" in out


def test_network_commands_need_root(network, monkeypatch, capsys):
    monkeypatch.setattr(cli, "_root_problem", lambda cfg=None: "нужны права root: sudo xgw …")
    for command in (("enable",), ("disable",), ("net", "up"), ("net", "down")):
        assert network.run(*command) == 1
        assert "root" in capsys.readouterr().err
    assert network.kernel.calls == []


def test_enable_with_nothing_to_capture(network, capsys):
    text = network.config.read_text(encoding="utf-8")
    network.config.write_text(text + "[capture]\nlan = false\nlocal = false\n", encoding="utf-8")
    assert network.run("enable") == 2
    assert "нечего перехватывать" in capsys.readouterr().err
    assert network.kernel.calls == []


def test_enable_failure_is_reported(network, capsys):
    network.kernel.refuse = "nft -f"
    assert network.run("enable") == 1
    assert "перехват не включён" in capsys.readouterr().err
    assert network.kernel.table == ""


def test_net_show_works_without_root(network, monkeypatch, capsys):
    monkeypatch.setattr(cli, "_root_problem", lambda cfg=None: "нужны права root")
    assert network.run("net", "show") == 0
    out = capsys.readouterr().out
    assert out.startswith("table ip xgw\ndelete table ip xgw\n") and "table ip6 xgw6 {" in out
    assert network.run("net", "show", "dnsmasq") == 0
    out = capsys.readouterr().out
    assert "port=0" in out and "interface=lan0" in out
    assert network.kernel.calls == []  # показ ничего не трогает


def test_net_up_loads_saved_choice_and_down_removes_all(network, capsys):
    assert network.run("net", "up") == 0  # после перезагрузки: по умолчанию перехват включён
    assert "Перехват: включён — сеть lan0 и эта машина" in capsys.readouterr().out
    assert "tproxy" in network.kernel.table

    assert network.run("disable") == 0
    network.kernel.tables.clear()  # перезагрузка
    assert network.run("net", "up") == 0
    assert "СНЯТ" in capsys.readouterr().out
    assert "tproxy" not in network.kernel.table and "masquerade" in network.kernel.table

    assert network.run("net", "down") == 0
    assert "убраны" in capsys.readouterr().out
    assert network.kernel.tables == {} and network.kernel.rules == []


def test_status_shows_capture(network, capsys):
    assert network.run("status") == 0
    out = capsys.readouterr().out
    assert "Перехват: включён — сеть lan0 и эта машина" in out
    assert "ПРАВИЛА НЕ ЗАГРУЖЕНЫ" in out  # включён в настройках, но в ядре правил нет

    network.run("enable")
    capsys.readouterr()
    assert network.run("status", "--json") == 0
    capture = json.loads(capsys.readouterr().out)["capture"]
    assert capture["mode"] == "on" and capture["loaded"] is True and capture["lan_if"] == "lan0"

    network.run("disable")
    capsys.readouterr()
    assert network.run("status") == 0
    assert "Перехват: СНЯТ (xgw disable)" in capsys.readouterr().out


def test_status_without_capture_in_config(gateway, capsys):
    text = gateway.config.read_text(encoding="utf-8")
    gateway.config.write_text(text + "[capture]\nlan = false\nlocal = false\n", encoding="utf-8")
    assert gateway.run("status") == 0
    assert "Перехват" not in capsys.readouterr().out  # XGW только управляет Xray


# --- run -----------------------------------------------------------------------


def test_run_once(gateway, monkeypatch, capsys):
    import xgw.daemon

    created: list = []

    class FakeDaemon:
        def __init__(self, cfg, paths, *, xray_bin, capture=None, sinks=()):
            self.store = Store(paths.db_file)
            self.ticks = 0
            created.append(self)

        def tick(self):
            self.ticks += 1
            return "HEALTHY"

    monkeypatch.setattr(xgw.daemon, "Daemon", FakeDaemon)
    assert gateway.run("run", "--once") == 0
    assert created[0].ticks == 1 and "HEALTHY" in capsys.readouterr().out


def test_failed_reload_closes_preserved_nfqws2(gateway, monkeypatch):
    from types import SimpleNamespace
    from unittest.mock import Mock

    import xgw.daemon

    close = Mock()

    class FakeDaemon:
        def __init__(self, *args, **kwargs):
            self._nfqws2 = SimpleNamespace(close=close)

        def close_desync(self, *, keep_engine=False):
            if not keep_engine:
                self._nfqws2.close()

        def run(self, stop, changed, *, shutdown=None):
            monkeypatch.setattr(cli.config, "load", Mock(side_effect=RuntimeError("reload failed")))

    monkeypatch.setattr(xgw.daemon, "Daemon", FakeDaemon)
    monkeypatch.setattr(cli, "capture_for", lambda *_args: SimpleNamespace(configured=False))
    monkeypatch.setattr("xgw.watch.status_page.StatusPage.from_config", lambda *_args: None)
    with pytest.raises(RuntimeError, match="reload failed"):
        gateway.run("run")
    close.assert_called_once_with()


def test_describe_outcomes():
    assert engine.describe(ApplyOutcome("unchanged")) == "изменений нет"
    text = engine.describe(ApplyOutcome("restart_deferred", ops=["секция dns"], detail="окно"))
    assert text == "нужен перезапуск Xray — отложен: секция dns (окно)"


def test_enable_before_xray_has_the_capture_inbound(network, capsys):
    """Правилам нужен inbound, которого в применённом конфиге Xray ещё нет: команда не
    рапортует «перехват включён», сеть остаётся прямой, а статус говорит, чего ждём.
    Когда конфиг применён, правила загружаются — выбор «включено» был запомнен."""
    path = network.paths.xray_config_file
    applied = path.read_text(encoding="utf-8")
    stripped = json.loads(applied)
    stripped["inbounds"] = [
        item for item in stripped["inbounds"] if not item["tag"].startswith("tproxy-in")]
    path.write_text(json.dumps(stripped), encoding="utf-8")

    assert network.run("enable") == 1
    err = capsys.readouterr().err
    assert "перехват пока не включён: в применённом конфиге Xray нет inbound tproxy-in" in err
    assert "перехват включится сам" in err and "sudo xgw apply --now" in err
    assert "tproxy" not in network.kernel.table and "masquerade" in network.kernel.table
    assert network.kernel.rules == []

    assert network.run("status") == 0
    out = capsys.readouterr().out
    assert "Перехват: НЕ ВКЛЮЧЁН (ожидание применения inbound в Xray)" in out
    assert "ПРАВИЛА НЕ ЗАГРУЖЕНЫ" not in out

    path.write_text(applied, encoding="utf-8")  # Xray перезапущен с новым конфигом
    assert network.run("net", "up") == 0
    assert "Перехват: включён — сеть lan0 и эта машина" in capsys.readouterr().out
    assert "tproxy to 127.0.0.1:12345" in network.kernel.table


def test_probe_all_points_at_the_probe_url_when_everything_fails_the_same_way(
    gateway, monkeypatch, capsys
):
    """Все серверы отвечают одной и той же ошибкой — так было с адресом пробы, который
    отдавал 403: команда подсказывает, что дело, скорее всего, не в серверах."""
    from xgw.watch.scan import ScanResult

    monkeypatch.setattr(
        cli.scan, "scan_node",
        lambda info, cfg, **kwargs: ScanResult(
            info.tag, "CONNECT_FAIL", 0, 0.2, "HTTP 403", "http", 403),
    )
    assert gateway.run("probe", "--all") == 0
    captured = capsys.readouterr()
    assert captured.out.count("CONNECT_FAIL") == 4
    assert "пробы всех серверов падают — вероятно, недоступны сами проверочные хосты" in (
        captured.err)
    assert "(HTTP 403)" in captured.err and "xgw diag" in captured.err


def test_core_is_pinned_by_tag_and_set_back_to_auto(gateway, capsys):
    """`xgw core` пишет то же, что переключатель ядра в панели (panel.json)."""
    cfg, _warnings = config.load(gateway.config)
    engine.save_inventory(gateway.paths, cfg, engine.collect(
        cfg, gateway.paths, mark=None, logger=cli.log.get_logger("test"), via_xray=False))
    member = gateway.tags("proxy")[0]
    assert gateway.run("core", member, "sing-box") == 0
    assert "только sing-box" in capsys.readouterr().out
    (fingerprint,) = config.load(gateway.config)[0].managed.core
    assert fingerprint.startswith(member.rsplit("-", 1)[1])
    assert gateway.run("core", member, "sing-box") == 0
    assert "уже" in capsys.readouterr().out
    assert gateway.run("core", member, "auto") == 0
    assert config.load(gateway.config)[0].managed.core == {}
    assert gateway.run("core", "proxy-zz-0000", "xray") == 2
    assert "не найден" in capsys.readouterr().err


def test_core_refuses_a_core_the_server_cannot_run_on(gateway, capsys):
    from xgw import actions
    from xgw.model import raw_to_node
    from xgw.parsers.common import parse_links_text

    raws, _meta, _warnings = parse_links_text(
        "\n".join([links.VLESS_XHTTP, "hysteria2://pw@203.0.113.9:443/?sni=h.example#HY"]), "t")
    inventory = engine.Inventory([raw_to_node(raw, "t") for raw in raws])
    cfg, _warnings = config.load(gateway.config)
    engine.save_inventory(gateway.paths, cfg, inventory)
    store = cli.managed.path_for(gateway.config)
    xhttp, hysteria = (raw_to_node(raw, "t").fingerprint for raw in raws)
    only_xray = actions.set_core(gateway.paths, store, xhttp, "sing-box")
    assert only_xray.code == 2 and "умеет только Xray" in only_xray.text
    only_singbox = actions.set_core(gateway.paths, store, hysteria, "xray")
    assert only_singbox.code == 2 and "умеет только sing-box" in only_singbox.text
    assert actions.set_core(gateway.paths, store, hysteria, "sing-box").ok
