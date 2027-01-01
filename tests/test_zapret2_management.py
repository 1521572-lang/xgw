"""Policy commands. Windows mocks only flock; Ubuntu exercises the real lock."""

import json
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager

import pytest

from xgw import config, managed
from xgw.desync import schema
from xgw.watch import zapret2_management as management


@pytest.fixture
def store(tmp_path, monkeypatch):
    if sys.platform == "win32":
        lock = threading.Lock()

        @contextmanager
        def locked(*args, **kwargs):
            with lock:
                yield

        monkeypatch.setattr(managed, "file_lock", locked)
    cfg = tmp_path / "config.toml"
    cfg.write_text('[capture]\nlocal=true\nfail_mode="closed"\nhold="block"\n'
                   '[network]\nquic_mode="reject"\n', encoding="utf-8")
    panel = managed.path_for(cfg)
    panel.write_text(json.dumps({"links": [], "extension": {"keep": [1, 2]},
                                "zapret2": {"engine": "auto"}}), encoding="utf-8")
    return cfg, panel


def key(cfg):
    return schema.fingerprint(config.load(cfg)[0].desync)


def send(cfg, patch, *, expected=None, action="settings", **kwargs):
    return management.command(cfg, action, {
        "expected": key(cfg) if expected is None else expected,
        "mode" if action == "mode" else "settings": patch,
    }, ready=kwargs.get("ready", True), capture={"mode": kwargs.get("capture", "on")},
       budget_reader=kwargs.get("budget_reader", lambda proposed:
           management.zapret2.read_probe_budget(None, proposed.zapret2.daily_probe_mb, now=0)))


def test_atomic_edit_preserves_unrelated_engine_and_toml(store):
    cfg, panel = store
    original = cfg.read_bytes()
    result = send(cfg, {"retry_seconds": 120})
    assert result["ok"] and result["changed"]
    assert result["config_key"] == key(cfg)
    actual = json.loads(panel.read_text())
    assert actual["extension"] == {"keep": [1, 2]}
    assert actual["desync"]["engine"]["engine"] == "auto"
    assert cfg.read_bytes() == original


def test_noop_and_stale_never_rewrite(store):
    cfg, panel = store
    old = key(cfg)
    before = panel.read_bytes(), panel.stat().st_mtime_ns
    assert send(cfg, {"retry_seconds": 300})["code"] == "unchanged"
    assert (panel.read_bytes(), panel.stat().st_mtime_ns) == before
    assert send(cfg, {"retry_seconds": 120})["ok"]
    before = panel.read_bytes(), panel.stat().st_mtime_ns
    assert send(cfg, {"retry_seconds": 120}, expected=old)["code"] == "conflict"
    assert (panel.read_bytes(), panel.stat().st_mtime_ns) == before


@pytest.mark.parametrize("patch", [
    {"engine": "off"}, {"mode": "standalone"}, {"binary": "/tmp/tool"},
    {"queue_num": 201}, {"strategy": schema.LIVE_STRATEGY},
    {"retry_seconds": True}, {"daily_probe_mb": 0}, {"domains": []},
    {"probe_urls": ["https://elsewhere.test/?private-token"]},
    {"probe_urls": ["https://youtube.com/?bad\nprivate-token"]},
])
def test_invalid_edit_is_private_and_never_writes(store, patch):
    cfg, panel = store
    before = panel.read_bytes()
    result = send(cfg, patch)
    assert not result["ok"]
    assert "private-token" not in json.dumps(result)
    assert panel.read_bytes() == before

def test_probes_are_write_only_preserved_when_omitted_and_explicitly_cleared(store):
    cfg, panel = store
    urls = ["https://www.youtube.com/watch?v=private-token",
            "https://r1.googlevideo.com/videoplayback?sig=private-token"]
    result = send(cfg, {"probe_urls": urls, "youtube_transport_probe": True})
    assert result["ok"] and "private-token" not in json.dumps(result)
    assert send(cfg, {"retry_seconds": 120})["ok"]
    assert config.load(cfg)[0].zapret2.probe_urls == urls
    assert send(cfg, {"probe_urls": []})["ok"]
    cleared = config.load(cfg)[0].zapret2
    assert cleared.probe_urls == [] and cleared.youtube_transport_probe and cleared.mode == "off"
    before = panel.read_bytes()
    assert b"private-token" not in before
    assert send(cfg, {"probe_urls": [], "youtube_transport_probe": True})["code"] == "unchanged"
    assert send(cfg, "selective", action="mode")["code"] == "invalid"
    assert panel.read_bytes() == before
    assert send(cfg, {"retry_seconds": 180})["ok"]
    assert send(cfg, {"probe_urls": urls})["ok"]
    assert send(cfg, "selective", action="mode")["ok"]


def test_modes_require_prerequisites_and_do_not_change_engine(store):
    cfg, panel = store
    before = panel.read_bytes()
    assert send(cfg, "selective", action="mode")["code"] == "blocked"
    assert send(cfg, "compare", action="mode")["code"] == "invalid"
    assert send(cfg, "standalone", action="mode", ready=False)["code"] == "blocked"
    assert send(cfg, "standalone", action="mode", capture="off")["code"] == "blocked"
    assert panel.read_bytes() == before
    assert send(cfg, "standalone", action="mode")["ok"]
    assert config.load(cfg)[0].zapret2.engine == "auto"
    assert send(cfg, "off", action="mode", ready=False, capture="off")["ok"]
    assert config.load(cfg)[0].zapret2.engine == "auto"


def test_replacing_only_the_cdn_retains_the_page_and_checks_the_revision(store, monkeypatch):
    cfg, panel = store
    page = "https://www.youtube.com/t/terms"
    old_cdn = "https://r1.googlevideo.com/videoplayback?expire=1&sig=previous"
    assert send(cfg, {"youtube_transport_probe": True, "probe_urls": [page, old_cdn]})["ok"]
    old_key = key(cfg)
    cdn = "https://r2.googlevideo.com/videoplayback?expire=2000000000&sig=secret"
    result = send(cfg, {"cdn_probe_url": cdn})
    assert result["ok"] and result["config_key"] != old_key and "secret" not in str(result)
    assert config.load(cfg)[0].zapret2.probe_urls == [page, cdn]
    assert "cdn_probe_url" not in panel.read_text()
    before = panel.read_bytes(), panel.stat().st_mtime_ns
    assert send(cfg, {"cdn_probe_url": old_cdn}, expected=old_key)["code"] == "conflict"
    assert send(cfg, {"cdn_probe_url": cdn})["code"] == "unchanged"
    assert (panel.read_bytes(), panel.stat().st_mtime_ns) == before
    assert send(cfg, "selective", action="mode")["ok"]
    assert send(cfg, {"cdn_probe_url": old_cdn})["code"] == "blocked"
    assert config.load(cfg)[0].zapret2.probe_urls == [page, cdn]
    monkeypatch.setattr(management.time, "time", lambda: 2000000001)
    refreshed = "https://r3.googlevideo.com/videoplayback?expire=2000000600&sig=new"
    assert send(cfg, {"cdn_probe_url": refreshed})["code"] == "saved"
    active = config.load(cfg)[0].zapret2
    assert active.mode == "selective" and active.probe_urls == [page, refreshed]


def test_cdn_only_requires_saved_pair_and_rejects_conflicting_or_invalid_inputs(store):
    cfg, panel = store
    cdn = "https://r1.googlevideo.com/generate_204"
    before = panel.read_bytes()
    assert send(cfg, {"cdn_probe_url": cdn})["code"] == "blocked"
    assert panel.read_bytes() == before
    assert send(cfg, {"youtube_transport_probe": True, "probe_urls": [
        "https://www.youtube.com/t/terms", cdn,
    ]})["ok"]
    before = panel.read_bytes()
    for patch in (
        {"cdn_probe_url": None},
        {"cdn_probe_url": cdn, "probe_urls": []},
        {"cdn_probe_url": cdn, "youtube_transport_probe": False},
        {"cdn_probe_url": "https://other.test/videoplayback?secret"},
    ):
        result = send(cfg, patch)
        assert not result["ok"] and "secret" not in str(result)
        assert panel.read_bytes() == before


def test_can_enable_transport_and_replace_cdn_of_saved_pair_in_one_edit(store):
    cfg, panel = store
    page = "https://www.youtube.com/t/terms"
    cdn = "https://r1.googlevideo.com/generate_204"
    assert send(cfg, {"youtube_transport_probe": False, "probe_urls": [page, cdn]})["ok"]
    old_key = key(cfg)
    before = panel.read_bytes()
    replacement = "https://r2.googlevideo.com/videoplayback?expire=2000000000&sig=private"
    assert send(cfg, {"cdn_probe_url": replacement})["code"] == "blocked"
    assert panel.read_bytes() == before

    payload = {"youtube_transport_probe": True, "cdn_probe_url": replacement}
    assert send(cfg, payload, expected="old")["code"] == "conflict"
    assert panel.read_bytes() == before
    result = send(cfg, payload, expected=old_key)
    assert result["ok"] and result["config_key"] != old_key
    assert "sig=private" not in str(result)
    actual = config.load(cfg)[0].zapret2
    assert actual.youtube_transport_probe and actual.probe_urls == [page, replacement]
    assert actual.mode == "off"


def test_youtube_gate_validates_merged_mode_domains_and_urls(store):
    cfg, panel = store
    before = panel.read_bytes()
    missing = send(cfg, {"youtube_transport_probe": True})
    assert missing["code"] == "invalid" and "/videoplayback" in missing["text"]
    assert not send(cfg, "selective", action="mode")["ok"]
    assert panel.read_bytes() == before
    valid = {"youtube_transport_probe": True, "probe_urls": [
        "https://www.youtube.com/t/terms", "https://r1.googlevideo.com/videoplayback?sig=fixture"]}
    domains = [*schema.YOUTUBE_DOMAINS, "domain:other.example"]
    rejected = send(cfg, {**valid, "domains": domains})
    assert rejected["code"] == "invalid" and "domain:googlevideo.com" in rejected["text"]
    assert "fixture" not in json.dumps(rejected) and panel.read_bytes() == before
    assert send(cfg, {**valid, "domains": list(schema.YOUTUBE_DOMAINS[:2])})["ok"]
    assert config.load(cfg)[0].zapret2.mode == "off"
    assert not send(cfg, "standalone", action="mode")["ok"]
    assert send(cfg, "selective", action="mode")["ok"]
    before = panel.read_bytes()
    assert not send(cfg, {"probe_urls": []})["ok"]
    assert not send(cfg, {"domains": ["domain:example.org"]})["ok"]
    assert panel.read_bytes() == before
    assert config.load(cfg)[0].zapret2.mode == "selective"
    assert send(cfg, "off", action="mode", ready=False)["ok"]
    assert send(cfg, {"youtube_transport_probe": False, "domains": domains, "probe_urls": []})["ok"]


@pytest.mark.parametrize(("ports", "pool_available", "media"), [
    pytest.param(["443"], True, False, id="single"),
    pytest.param(["2053", "440-450", "8443"], False, True, id="inside"),
    pytest.param(["443-449"], True, True, id="lower"),
    pytest.param(["80-443"], False, False, id="upper"),
    pytest.param(["2053", "8443"], True, True, id="other-ports"),
    pytest.param([], False, False, id="no-ports"),
])
def test_selective_youtube_client_priority(store, ports, pool_available, media):
    """Follow a saved panel command through the generated client rules and worker loss."""
    from test_generator import _build
    from test_zapret2 import Harness

    from xgw import zapret2
    from xgw.generator import builder
    from xgw.watch.checks import DownloadResult

    path, _ = store
    with path.open("a", encoding="utf-8") as stream:
        stream.write(f"[routing]\ncloudflare_tcp_ports={json.dumps(ports)}\n")
    urls = ["https://www.youtube.com/t/terms", "https://r1.googlevideo.com/generate_204"]
    assert send(path, {"youtube_transport_probe": True, "probe_urls": urls})["ok"]
    assert send(path, "selective", action="mode")["ok"]
    cfg, _ = config.load(path)
    assert cfg.zapret2.mode == "selective" and cfg.routing.cloudflare_tcp_ports == ports
    plain, _, nodes = _build()
    selection = builder.Selection(members=nodes.members)
    personal, pooled = "192.168.50.120", "192.168.50.121"
    cfg.managed.routes = {personal: nodes.members[0].fingerprint}
    cfg.routing.direct_domains = ["full:assets.youtube.com"]
    plan = builder.MediaPlan((plain.nodes[0].tag,), ("domain:googlevideo.com",))
    result = builder.build(
        cfg, selection, hosts={}, probe_password="P" * 32,
        pool=nodes.spares[:1] if pool_available else [], pool_devices=[pooled],
        media=plan if media else None,
    )
    initial = result.config
    h = Harness()
    h.cfg, h.current = cfg, initial
    requests = []

    def request(url, *_args, **_kwargs):
        assert not zapret2.active(h.current)
        requests.append(url)
        if url == urls[0]:
            return DownloadResult(True, status=200, downloaded=32768, phase="body")
        return DownloadResult(True, status=204, phase="body")

    h.controller.probe = zapret2.Controller.probe.__get__(h.controller)
    h.controller._request = request
    h.step(0)  # The full build already has the probe inbound.
    assert not zapret2.active(h.current) and not requests
    h.step(1)
    assert requests == urls and h.controller.view["reason"] == "youtube_transport_ok"
    assert not zapret2.standalone(h.current)
    rules = h.current["routing"]["rules"]
    assert {"domain:youtube.com", "domain:googlevideo.com"} <= set(cfg.zapret2.domains)
    client = {
        "type": "field", "network": "tcp", "port": "443",
        "inboundTag": ["tproxy-in", "tproxy-in6", "tun-in"],
        "domain": cfg.zapret2.domains, "outboundTag": zapret2.OUT,
    }
    at = rules.index(client)
    assert rules[:at] + rules[at + 1:] == initial["routing"]["rules"]
    assert rules[-1] == {"type": "field", "network": "tcp,udp", "balancerTag": "auto"}
    assert all(i < at for i, rule in enumerate(rules) if rule.get("outboundTag") == "direct")
    devices = {r["source"][0]: r for r in rules[:at] if r.get("source")}
    assert devices[personal]["outboundTag"] == result.nodes[0].tag
    if pool_available:
        assert devices[pooled]["balancerTag"] == "pool"
    else:
        assert devices[pooled]["outboundTag"] == "block"
    if media:
        assert builder.applied_media(h.current) == plan.outbound_tags
        assert at < next(i for i, r in enumerate(rules) if r.get("balancerTag") == "youtube")
    if ports:
        port_rule = {"type": "field", "network": "tcp", "port": ",".join(ports),
                     "balancerTag": "auto"}
        port_index = rules.index(port_rule)
        for span in ports:
            low, _, high = span.partition("-")
            if int(low) <= 443 <= int(high or low):
                assert at < port_index, "subscription ports shadow selected HTTPS"
    assert zapret2.patch(h.current, cfg, enabled=True) == h.current
    h.runtime.up = False
    h.step(2)
    assert h.controller.view["state"] == "fallback" and h.current == initial
    # Worker loss keeps the selective policy. Explicit off must remove it,
    # including both transports for the two devices and the default route.
    fallback = zapret2.patch(initial, cfg, probe=False)
    routes = fallback["routing"]["rules"]
    service = [r for r in routes if r.get("ruleTag", "").startswith("xgw-rustdesk-")]
    assert len(service) == 6
    for source, target in (
        ([personal], {"outboundTag": result.nodes[0].tag}),
        ([pooled], {"balancerTag": "pool"} if pool_available else {"outboundTag": "block"}),
        (None, {"balancerTag": "auto"}),
    ):
        pair = [r for r in service if r.get("source") == source]
        assert [(r["network"], r["port"]) for r in pair] == [
            ("tcp", "21115-21119"), ("udp", "21116"),
        ]
        assert all({k: r[k] for k in ("outboundTag", "balancerTag") if k in r} == target
                   for r in pair)
    assert send(path, "off", action="mode")["ok"]
    h.cfg, _ = config.load(path)
    assert h.cfg.zapret2.mode == "off"
    h.step(3)
    fallback["routing"]["rules"] = [r for r in routes if r not in service]
    assert h.current == fallback


def test_legacy_off_settings_can_be_corrected_without_activating(store):
    cfg, panel = store
    raw = json.loads(panel.read_text(encoding="utf-8"))
    raw["zapret2"].update(youtube_transport_probe=True, domains=schema.FREEPOOL_DOMAINS,
                         probe_urls=["https://www.youtube.com/t/terms",
                                     "https://r1.googlevideo.com/videoplayback?sig=fixture"])
    panel.write_text(json.dumps(raw), encoding="utf-8")
    before = panel.read_bytes()
    rejected = send(cfg, "selective", action="mode")
    assert "подставьте список" in rejected["text"] and panel.read_bytes() == before
    assert send(cfg, {"probe_urls": [], "domains": schema.FREEPOOL_DOMAINS,
                      "youtube_transport_probe": True})["code"] == "saved"
    assert not send(cfg, {"domains": [*schema.FREEPOOL_DOMAINS, "domain:other.example"]})["ok"]
    assert not send(cfg, "selective", action="mode")["ok"]
    assert send(cfg, {"youtube_transport_probe": False})["ok"]
    actual = config.load(cfg)[0].zapret2
    assert actual.mode == "off" and actual.domains == schema.FREEPOOL_DOMAINS


def test_two_writers_with_same_expected_have_one_winner(store):
    cfg, _panel = store
    expected = key(cfg)
    barrier = threading.Barrier(2)

    def write(seconds):
        barrier.wait(timeout=5)
        return send(cfg, {"retry_seconds": seconds}, expected=expected)["code"]

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(write, [120, 180]))
    assert sorted(results) == ["conflict", "saved"]


def test_parallel_managed_writer_is_not_lost(store):
    cfg, panel = store
    expected = key(cfg)
    barrier = threading.Barrier(2)

    def ordinary():
        barrier.wait(timeout=5)

        def change(data):
            data["sticky"] = True
            return True

        managed._update(panel, change)

    def selected():
        barrier.wait(timeout=5)
        assert send(cfg, {"retry_seconds": 120}, expected=expected)["ok"]

    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(ordinary), pool.submit(selected)]
        for future in futures:
            future.result(timeout=10)
    actual = config.load(cfg)[0]
    assert actual.speed.sticky is True
    assert actual.zapret2.retry_seconds == 120


def test_error_does_not_save_or_leak_config(store, monkeypatch):
    cfg, panel = store
    before = panel.read_bytes()

    def failed(*args, **kwargs):
        raise OSError("private-token")

    monkeypatch.setattr(managed, "save", failed)
    result = send(cfg, {"retry_seconds": 120})
    assert result["code"] == "storage_error" and "private-token" not in json.dumps(result)
    assert panel.read_bytes() == before

@pytest.mark.parametrize("assets_ready", [False, True])
def test_alt9_entry_requires_import_even_when_assets_are_present(store, monkeypatch, assets_ready):
    from unittest.mock import Mock

    from xgw.desync import flowseal

    cfg, panel = store
    verify = Mock(return_value=[], side_effect=None if assets_ready else OSError("private-token"))
    monkeypatch.setattr(flowseal, "live_arguments", verify)
    before = panel.read_bytes(), panel.stat().st_mtime_ns
    result = send(cfg, {"strategy": schema.LIVE_STRATEGY})
    assert result["code"] == "invalid" and "Flowseal" in result["text"]
    assert "private-token" not in json.dumps(result)
    assert (panel.read_bytes(), panel.stat().st_mtime_ns) == before
    verify.assert_not_called()


def import_alt9(cfg, *, expected=None):
    return management.command(cfg, "import", {
        "expected": key(cfg) if expected is None else expected, "import": schema.LIVE_STRATEGY,
    }, ready=True, capture={"mode": "on"})


def test_alt9_import_echo_switch_away_and_reimport(store, monkeypatch):
    from unittest.mock import Mock

    from xgw.desync import flowseal

    cfg, panel = store
    verify = Mock(return_value=[])
    monkeypatch.setattr(flowseal, "live_arguments", verify)
    old = key(cfg)
    assert import_alt9(cfg)["code"] == "saved"
    verify.assert_called_once()
    imported = config.load(cfg)[0]
    assert imported.zapret2.mode == "off" and imported.zapret2.engine == "auto"
    assert imported.zapret2.strategy == schema.LIVE_STRATEGY
    assert json.loads(panel.read_text())["extension"] == {"keep": [1, 2]}
    assert import_alt9(cfg, expected=old)["code"] == "conflict"
    verify.assert_called_once()
    assert not management.reasons(imported, "standalone", ready=True, capture={"mode": "on"})
    # Both forms echo the selected strategy when editing an unrelated setting.
    assert send(cfg, {"strategy": schema.LIVE_STRATEGY, "retry_seconds": 120})["ok"]
    verify.assert_called_once()
    before = panel.read_bytes(), panel.stat().st_mtime_ns
    assert send(cfg, {"strategy": schema.LIVE_STRATEGY})["code"] == "unchanged"
    assert (panel.read_bytes(), panel.stat().st_mtime_ns) == before
    assert send(cfg, {"strategy": "multisplit"})["ok"]
    assert not send(cfg, {"strategy": schema.LIVE_STRATEGY})["ok"]
    assert import_alt9(cfg)["ok"]
    assert verify.call_count == 2


def test_alt9_missing_assets_prevent_import_and_activation_but_allow_off(store, monkeypatch):
    from unittest.mock import Mock

    from xgw.desync import flowseal

    cfg, panel = store
    verify = Mock(side_effect=OSError("private-token"))
    monkeypatch.setattr(flowseal, "live_arguments", verify)
    before = panel.read_bytes()
    missing = import_alt9(cfg)
    assert missing["code"] == "blocked" and "private-token" not in json.dumps(missing)
    assert panel.read_bytes() == before
    verify.side_effect = None
    verify.return_value = []
    assert import_alt9(cfg)["ok"]
    assert send(cfg, "standalone", action="mode")["ok"]
    verify.side_effect = ValueError("private-token")
    # Off must work even when the files disappear after a successful start.
    assert send(cfg, "off", action="mode", ready=False, capture="off")["ok"]
    assert send(cfg, {"strategy": schema.LIVE_STRATEGY, "retry_seconds": 120})["ok"]
    before = panel.read_bytes()
    blocked = send(cfg, "standalone", action="mode")
    assert blocked["code"] == "blocked" and "private-token" not in json.dumps(blocked)
    assert panel.read_bytes() == before


def test_alt9_local_exclusions_update_atomically_and_survive_reimport(store, monkeypatch):
    from unittest.mock import Mock

    from xgw.desync import flowseal

    cfg, panel = store
    verify = Mock(return_value=[])
    monkeypatch.setattr(flowseal, "live_arguments", verify)
    domains = list(flowseal.YOUTUBE_DOMAINS[:2])
    assert send(cfg, {"domains": ["domain:example.org"]})["ok"]
    incompatible = panel.read_bytes(), panel.stat().st_mtime_ns
    assert import_alt9(cfg)["code"] == "invalid"
    assert (panel.read_bytes(), panel.stat().st_mtime_ns) == incompatible
    verify.assert_not_called()
    assert send(cfg, {"domains": domains})["ok"]
    assert import_alt9(cfg)["ok"]
    old = key(cfg)
    original = ["example.googlevideo.com"]
    patch = {"flowseal_exclude_domains": original}
    assert send(cfg, patch)["code"] == "saved"
    revision = key(cfg)
    assert revision != old
    assert config.load(cfg)[0].zapret2.flowseal_exclude_domains == original
    stored = panel.read_bytes(), panel.stat().st_mtime_ns
    assert send(cfg, patch)["code"] == "unchanged"
    assert send(cfg, {"flowseal_exclude_domains": ["example.org"]})["code"] == "invalid"
    assert (panel.read_bytes(), panel.stat().st_mtime_ns) == stored
    assert send(cfg, {"strategy": "multisplit"})["ok"]
    assert import_alt9(cfg)["ok"]
    verify.assert_called_with(domains, exclusions=original)
    assert config.load(cfg)[0].zapret2.domains == domains
    assert send(cfg, "standalone", action="mode")["ok"]
    stored = panel.read_bytes(), panel.stat().st_mtime_ns
    assert send(cfg, {"flowseal_exclude_domains": []})["code"] == "blocked"
    assert (panel.read_bytes(), panel.stat().st_mtime_ns) == stored
    assert send(cfg, "off", action="mode")["ok"]
    assert send(cfg, {"flowseal_exclude_domains": []})["ok"]
    assert key(cfg) == old


def test_alt9_interrupted_replacement_keeps_the_previous_list(store, monkeypatch):
    from xgw import paths

    cfg, panel = store
    previous = {"flowseal_exclude_domains": ["old.googlevideo.com"]}
    assert send(cfg, previous)["ok"]
    before = panel.read_bytes()
    revision = key(cfg)
    patch = {"flowseal_exclude_domains": ["new.googlevideo.com"]}

    def interrupt(_temporary, destination):
        assert destination == panel
        raise OSError("injected before replace")

    with monkeypatch.context() as operation:
        operation.setattr(paths.os, "replace", interrupt)
        assert send(cfg, patch, expected=revision)["code"] == "storage_error"
    assert panel.read_bytes() == before and key(cfg) == revision
    assert not list(panel.parent.glob(f".{panel.name}.*.tmp"))
    assert send(cfg, patch, expected=revision)["ok"]


@pytest.mark.parametrize(("arguments", "hosts"), [
    (["--domains", "example.googlevideo.com"], ["example.googlevideo.com"]),
    (["--clear"], []),
])
def test_alt9_cli_sends_replacement_using_the_observed_revision(monkeypatch, arguments, hosts):
    from types import SimpleNamespace

    from xgw.desync import client

    def request(path, body=None):
        if path.endswith("/overview"):
            return {"zapret2": {"config_key": "revision"}}
        assert path == "/api/zapret2/settings"
        assert body == {"expected": "revision", "settings": {"flowseal_exclude_domains": hosts}}
        return {"ok": True}

    monkeypatch.setattr(client, "Client", lambda: SimpleNamespace(request=request))
    monkeypatch.setattr(sys, "argv", ["xgw-desync", "flowseal-exclusions", *arguments])
    assert client.main() == 0

@pytest.mark.parametrize("remaining", [None, 0, 262144, 786431, 786432])
def test_selective_admission_is_checked_before_saving(store, remaining):
    cfg, panel = store
    assert send(cfg, {"youtube_transport_probe": True, "domains": list(schema.YOUTUBE_DOMAINS),
                      "probe_urls": ["https://www.youtube.com/t/terms",
                                     "https://r1.googlevideo.com/generate_204"]})["ok"]
    before = panel.read_bytes()
    def budget(proposed):
        return (None if remaining is None else
                management.zapret2.ProbeBudget(0, 1024 ** 2 - remaining, 1024 ** 2))
    result = send(cfg, "selective", action="mode", budget_reader=budget)
    assert result["ok"] is (remaining == 786432)
    if not result["ok"]:
        assert result["code"] in ("probe_budget", "budget_unavailable")
        assert panel.read_bytes() == before
