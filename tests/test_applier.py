"""Тесты Applier: путь API, отложенный перезапуск, срочный, откат last-good."""

import copy
import datetime
import json
import os
import select
import stat
import subprocess
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from pathlib import Path
from unittest.mock import Mock

import pytest
from fakenet import FakeKernel
from test_generator import _build

from xgw import paths as path_module
from xgw.apply.applier import Applier, in_restart_window
from xgw.config import Config
from xgw.net import tun
from xgw.paths import Paths, file_lock
from xgw.xraycore import metrics
from xgw.xraycore.api import ApiError

NOON = datetime.time(12, 0)


def _valid(_config):
    return True, ""


class StubService:
    def __init__(self):
        self.restarts = 0

    def start(self):
        pass

    def stop(self):
        pass

    def restart(self):
        self.restarts += 1

    def is_active(self):
        return True


class StubApi:
    """fail — имя вызова, на котором API отвечает ошибкой; healthy_after — с какого
    по счёту перезапуска службы ядро начинает отвечать (None — никогда)."""

    def __init__(self, fail: str = "", service: StubService | None = None,
                 healthy_after: int | None = 0):
        self.fail = fail
        self.service = service
        self.healthy_after = healthy_after
        self.calls: list[str] = []
        self.bi_args: list[tuple] = []
        self.outbound_reads = 0

    def _call(self, name: str):
        self.calls.append(name)
        if self.fail == name:
            raise ApiError("нет связи")

    def add_inbounds(self, inbounds):
        self._call("adi")

    def add_outbounds(self, outbounds):
        self._call("ado")

    def replace_routing(self, routing, *, append=False):
        self._call("adrules")

    def remove_outbound(self, tag):
        self._call("rmo")

    def remove_inbound(self, tag):
        self._call("rmi")

    def balancer_info(self, *balancers):
        self.bi_args.append(balancers)
        self._require_ready()
        if self.fail == "bi":
            raise ApiError("балансировщика нет")
        return "{}"

    def list_outbounds(self):
        self.outbound_reads += 1
        self._require_ready()
        return []

    def _require_ready(self):
        restarts = self.service.restarts if self.service else 0
        if self.healthy_after is None or restarts < self.healthy_after:
            raise ApiError("API не отвечает")


@pytest.fixture(autouse=True)
def _no_host_sysctl(monkeypatch):
    monkeypatch.setattr(tun.sysctl, "write", lambda *args, **kwargs: None)


@pytest.fixture()
def env(tmp_path, monkeypatch):
    monkeypatch.setenv("XGW_ROOT", str(tmp_path))
    paths = Paths.from_env()
    paths.ensure()
    result, _cfg, _sel = _build()
    paths.xray_config_file.write_text(
        json.dumps(result.config, ensure_ascii=False), encoding="utf-8"
    )
    return paths, result.config


def _applier(paths, api, service=None, *, window="03:00-03:30", now=NOON, **kwargs):
    cfg = Config()
    cfg.apply.restart_window = window
    kwargs.setdefault("runner", FakeKernel())
    return Applier(
        cfg, paths, api, service or StubService(), now_fn=lambda: now, validator=_valid, **kwargs
    )


def _on_disk(paths) -> dict:
    return json.loads(paths.xray_config_file.read_text(encoding="utf-8"))


def _with_extra_outbound(config: dict) -> dict:
    new = copy.deepcopy(config)
    extra = copy.deepcopy(new["outbounds"][0])
    extra["tag"] = "proxy-zz-ffffffff"
    new["outbounds"].append(extra)
    probe = copy.deepcopy(new["inbounds"][3])
    probe["tag"] = "probe-zz-ffffffff"
    probe["port"] = 20999
    new["inbounds"].append(probe)
    new["routing"]["rules"].insert(
        0,
        {"type": "field", "inboundTag": ["probe-zz-ffffffff"], "outboundTag": "proxy-zz-ffffffff"},
    )
    return new


def _needs_restart(config: dict) -> dict:
    new = _with_extra_outbound(config)
    new["policy"]["levels"]["0"]["connIdle"] = 999
    return new


def test_api_path_promotes_files(env):
    paths, current = env
    api = StubApi()
    logger = Mock()
    outcome = _applier(paths, api, logger=logger).apply(_with_extra_outbound(current))
    assert outcome.mode == "api"
    assert api.calls == ["adi", "ado", "adrules"]
    assert "proxy-zz-ffffffff" in [o["tag"] for o in _on_disk(paths)["outbounds"]]
    assert not paths.api_dirty_file.exists()
    # старый конфиг стал last-good
    assert json.loads(paths.last_good_file.read_text(encoding="utf-8")) == current
    logger.info.assert_called_once()
    template, *args = logger.info.call_args.args
    assert (template % tuple(args)).startswith("xray_config_write source=apply method=api ")


def _with_routing_change(config: dict) -> dict:
    new = copy.deepcopy(config)
    new["routing"]["rules"].insert(0, {"type": "field", "port": "1", "outboundTag": "block"})
    return new


def test_api_only_changes_routing_without_restart(env):
    paths, current = env
    api, service = StubApi(), StubService()
    new = _with_routing_change(current)
    assert _applier(paths, api, service).apply_api_only(new, base=current).mode == "api"
    assert api.calls == ["adrules"] and service.restarts == 0 and _on_disk(paths) == new


def test_api_only_refuses_what_would_need_a_restart(env):
    paths, current = env
    api, service = StubApi(), StubService()
    outcome = _applier(paths, api, service).apply_api_only(_needs_restart(current), base=current)
    assert outcome.mode == "rejected" and api.calls == [] and service.restarts == 0
    assert _on_disk(paths) == current and not paths.pending_config_file.exists()


def test_api_only_refuses_a_stale_base_and_a_dirty_core(env):
    paths, current = env
    api, service = StubApi(), StubService()
    applier = _applier(paths, api, service)
    new = _with_routing_change(current)
    assert applier.apply_api_only(new, base={"other": 1}).mode == "rejected"
    paths.api_dirty_file.write_text("1\n", encoding="utf-8")
    assert applier.apply_api_only(new, base=current).mode == "rejected"
    assert api.calls == [] and service.restarts == 0 and _on_disk(paths) == current


def test_api_only_api_error_restores_routing_without_restart(env):
    paths, current = env
    api, service = StubApi(fail="adrules"), StubService()
    outcome = _applier(paths, api, service).apply_api_only(
        _with_routing_change(current), base=current)
    assert service.restarts == 0 and _on_disk(paths) == current
    assert outcome.mode == "failed"  # заглушка отказывает и при возврате: исход неизвестен


def test_unchanged(env):
    paths, current = env
    assert _applier(paths, StubApi()).apply(current).mode == "unchanged"


def test_changed_outbound_with_same_tag_is_replaced(env):
    """В подписке сменили параметр сервера: тег тот же, но ядро обязано получить новый."""
    paths, current = env
    new = copy.deepcopy(current)
    new["outbounds"][0]["streamSettings"]["tlsSettings"] = {"serverName": "changed.example.org"}
    api = StubApi()
    outcome = _applier(paths, api).apply(new)
    assert outcome.mode == "api"
    assert api.calls == ["rmo", "ado"]
    assert _on_disk(paths) == new


def test_new_server_with_domain_goes_through_api(env):
    """Новый сервер с доменным адресом меняет dns.hosts — это не повод для перезапуска."""
    paths, current = env
    new = _with_extra_outbound(current)
    new["dns"]["hosts"]["new.example.com"] = ["203.0.113.98"]
    api, service = StubApi(), StubService()
    outcome = _applier(paths, api, service).apply(new)
    assert outcome.mode == "api"
    assert service.restarts == 0
    assert any("dns.hosts" in op for op in outcome.ops)
    assert _on_disk(paths)["dns"]["hosts"]["new.example.com"] == ["203.0.113.98"]


def test_nfqws2_dialer_is_applied_and_removed_via_api(env):
    paths, current = env
    api, service = StubApi(), StubService()
    applier = _applier(paths, api, service)
    new = copy.deepcopy(current)
    new["outbounds"].append({"tag": "nfqws2-sample", "protocol": "freedom"})
    assert applier.apply(new).mode == "api"
    assert applier.apply(current).mode == "api"
    assert api.calls == ["ado", "rmo"] and service.restarts == 0
    assert _on_disk(paths) == current


def test_deferred_hosts_use_latest_config_once_at_restart_window(env):
    paths, current = env
    api, service = StubApi(), StubService()
    applier = _applier(paths, api, service)
    new = copy.deepcopy(current)
    new["dns"]["hosts"]["new.example.com"] = ["203.0.113.98"]
    assert applier.apply_api_only(new, base=current).mode == "api"
    assert paths.dns_hosts_pending_file.exists()
    latest = _with_routing_change(new)
    assert applier.apply(latest).mode == "api"
    assert applier.apply(latest).mode == "unchanged"
    assert applier.apply_deferred_hosts().mode == "unchanged"
    assert paths.dns_hosts_pending_file.exists() and service.restarts == 0
    applier.now_fn = lambda: datetime.time(3, 15)
    assert applier.apply_deferred_hosts().mode == "restart"
    assert not paths.dns_hosts_pending_file.exists()
    assert applier.apply_deferred_hosts().mode == "unchanged"
    assert service.restarts == 1 and _on_disk(paths) == latest
    assert json.loads(paths.last_good_file.read_text(encoding="utf-8")) == new


@pytest.mark.parametrize(("window", "start", "finish", "delay"), [
    ("03:00-03:30", datetime.time(3, 30), datetime.time(3, 30, 1), "validation"),
    ("03:00-03:30", datetime.time(3, 29), datetime.time(3, 31), "lock"),
    ("23:30-00:15", datetime.time(23, 59), datetime.time(0, 16), "lock"),
])
def test_deferred_hosts_rechecks_window_before_restart(env, monkeypatch, window, start, finish, delay):
    paths, current = env
    service = StubService()
    applier = _applier(paths, StubApi(), service, window=window, now=start)
    desired = copy.deepcopy(current)
    desired["dns"]["hosts"]["new.example.com"] = ["203.0.113.98"]
    assert applier.apply(desired).mode == "api"
    previous = paths.last_good_file.read_bytes()
    marker = paths.dns_hosts_pending_file.read_bytes()
    original_lock = applier._lock

    def validate(config):
        assert config == desired
        if delay == "validation":
            applier.now_fn = lambda: finish
        return True, ""

    @contextmanager
    def delayed_lock():
        with original_lock():
            if delay == "lock":
                applier.now_fn = lambda: finish
            yield

    monkeypatch.setattr(applier, "validator", validate)
    monkeypatch.setattr(applier, "_lock", delayed_lock)
    assert applier.apply_deferred_hosts().mode == "unchanged"
    assert service.restarts == 0
    assert paths.dns_hosts_pending_file.read_bytes() == marker
    assert paths.last_good_file.read_bytes() == previous
    assert not paths.api_dirty_file.exists()
    assert _on_disk(paths) == desired

    monkeypatch.setattr(applier, "validator", _valid)
    monkeypatch.setattr(applier, "_lock", original_lock)
    applier.now_fn = lambda: start
    assert applier.apply_deferred_hosts().mode == "restart"
    assert applier.apply_deferred_hosts().mode == "unchanged"
    assert service.restarts == 1
    assert not paths.dns_hosts_pending_file.exists()
    assert paths.last_good_file.read_bytes() == previous
    assert _on_disk(paths) == desired


def test_deferred_hosts_never_overwrite_another_apply(env, monkeypatch):
    paths, current = env
    service = StubService()
    applier = _applier(paths, StubApi(), service, now=datetime.time(3, 15))
    paths.dns_hosts_pending_file.touch()
    latest = _with_routing_change(current)

    def concurrent_write(config):
        paths.xray_config_file.write_text(json.dumps(latest), encoding="utf-8")
        return True, ""

    monkeypatch.setattr(applier, "validator", concurrent_write)
    assert applier.apply_deferred_hosts().mode == "unchanged"
    assert service.restarts == 0 and paths.dns_hosts_pending_file.exists()
    assert _on_disk(paths) == latest
    monkeypatch.setattr(applier, "validator", _valid)
    paths.pending_config_file.touch()
    assert applier.apply_deferred_hosts().mode == "unchanged"
    paths.pending_config_file.unlink()
    paths.api_dirty_file.touch()
    assert applier.apply_deferred_hosts().mode == "unchanged"
    assert service.restarts == 0 and paths.dns_hosts_pending_file.exists()


def test_invalid_config_is_rejected(env):
    paths, current = env
    applier = _applier(paths, StubApi())
    applier.validator = lambda _config: (False, "failed to parse")
    outcome = applier.apply(_with_extra_outbound(current))
    assert outcome.mode == "rejected" and "failed to parse" in outcome.detail
    assert _on_disk(paths) == current


def test_unverified_config_is_rejected(env):
    """Xray не найден — конфиг проверить нечем, значит и применять нельзя."""
    paths, current = env
    applier = _applier(paths, StubApi())
    applier.validator = lambda _config: (None, "xray не найден")
    assert applier.apply(_with_extra_outbound(current)).mode == "rejected"
    assert _on_disk(paths) == current


def test_restart_deferred_outside_window(env):
    paths, current = env
    service = StubService()
    outcome = _applier(paths, StubApi(), service).apply(_needs_restart(current))
    assert outcome.mode == "restart_deferred"
    assert "секция policy" in outcome.ops
    assert service.restarts == 0
    assert paths.pending_config_file.exists()
    assert _on_disk(paths) == current


def test_restart_inside_window_clears_pending(env):
    paths, current = env
    new = _needs_restart(current)
    _applier(paths, StubApi()).apply(new)
    service = StubService()
    api = StubApi(service=service, healthy_after=1)
    outcome = _applier(paths, api, service, now=datetime.time(3, 15)).apply(new)
    assert outcome.mode == "restart"
    assert service.restarts == 1
    assert _on_disk(paths) == new
    assert not paths.pending_config_file.exists()
    # готовность проверяется по конкретному балансировщику: `bi` без тега — ошибка
    assert api.bi_args and all(args == ("auto",) for args in api.bi_args)


def test_force_now_restarts_at_any_time(env):
    paths, current = env
    service = StubService()
    outcome = _applier(paths, StubApi(), service).apply(_needs_restart(current), force_now=True)
    assert outcome.mode == "restart"
    assert service.restarts == 1


def _without_tproxy_inbounds(config: dict) -> dict:
    new = copy.deepcopy(config)
    new["inbounds"] = [
        inbound
        for inbound in new["inbounds"]
        if not str(inbound.get("tag", "")).startswith("tproxy-in")
    ]
    return new


def test_tproxy_inbound_change_is_not_deferred(env):
    """Inbound перехвата меняется — перезапуск сразу, даже вне окна.

    Правила nftables грузятся по новому конфигу в тот же шаг watchdog; если ядро
    оставить на старом конфиге до 04:00, перехваченный трафик уйдёт на порт,
    который никто не слушает, и при fail_mode = closed машина останется без
    интернета.
    """
    paths, current = env
    service = StubService()
    outcome = _applier(paths, StubApi(service=service, healthy_after=1), service).apply(
        _without_tproxy_inbounds(current)
    )
    assert outcome.mode == "restart"
    assert "изменение inbound перехвата" in " ".join(outcome.ops)
    assert service.restarts == 1
    assert not paths.pending_config_file.exists()

    # Обратно: появление inbound'а перехвата тоже применяется сразу.
    service = StubService()
    outcome = _applier(paths, StubApi(service=service, healthy_after=1), service).apply(current)
    assert outcome.mode == "restart"
    assert "изменение inbound перехвата" in " ".join(outcome.ops)


def test_tun_inbound_change_is_not_deferred(env):
    """То же для capture.method = "tun": inbound tun-in появился, сменил интерфейс или
    исчез — Xray перезапускается сразу, а не в окне: маршрут уже ведёт трафик машины в
    интерфейс, из которого прежний Xray не читает."""
    paths, current = env
    tun_in = {"tag": "tun-in", "protocol": "tun", "settings": {"name": "xgwtun0", "mtu": 1500}}
    with_tun = copy.deepcopy(current)
    with_tun["inbounds"].insert(0, tun_in)
    renamed = copy.deepcopy(current)
    renamed["inbounds"].insert(0, {**tun_in, "settings": {"name": "vpn7", "mtu": 1500}})
    for step in (with_tun, renamed, current):  # появился → изменился → исчез
        service = StubService()
        outcome = _applier(paths, StubApi(service=service, healthy_after=1), service).apply(step)
        assert outcome.mode == "restart", outcome
        assert "изменение inbound перехвата" in " ".join(outcome.ops)
        assert service.restarts == 1 and not paths.pending_config_file.exists()
        assert _on_disk(paths) == step


def test_other_inbounds_still_wait_for_the_window(env):
    """Немедленный перезапуск — только для inbound'ов перехвата: смена порта socks-in
    по-прежнему ждёт окна (в Linux на него не ссылается ни одно правило сети)."""
    paths, current = env
    new = copy.deepcopy(current)
    next(item for item in new["inbounds"] if item["tag"] == "socks-in")["port"] = 11808
    service = StubService()
    outcome = _applier(paths, StubApi(service=service), service).apply(new)
    assert outcome.mode == "restart_deferred" and service.restarts == 0
    assert paths.pending_config_file.exists()


def _with_tun_inbound(config: dict) -> dict:
    new = _needs_restart(config)
    new["inbounds"].insert(
        0, {"tag": "tun-in", "protocol": "tun", "settings": {"name": "xgwtun0", "mtu": 1500}}
    )
    return new


def test_tun_interface_is_created_before_xray_starts(env):
    """Интерфейс, созданный самим Xray, исчез бы вместе с ним (и с маршрутом в него);
    постоянный создаёт XGW — и до запуска ядра."""
    paths, current = env
    kernel = FakeKernel()
    order: list[str] = []

    class Service(StubService):
        def restart(self):
            order.append("restart")
            order.append("link" if "xgwtun0" in kernel.links else "no link")
            super().restart()

    outcome = _applier(paths, StubApi(), Service(), runner=kernel).apply(
        _with_tun_inbound(current), force_now=True
    )
    assert outcome.mode == "restart"
    assert order == ["restart", "link"]
    assert kernel.links == {"xgwtun0": "tun"}


def test_failed_tun_preparation_does_not_block_the_restart(env):
    paths, current = env
    kernel = FakeKernel()
    kernel.refuse = "tuntap add"
    service = StubService()
    outcome = _applier(paths, StubApi(), service, runner=kernel).apply(
        _with_tun_inbound(current), force_now=True
    )
    assert outcome.mode == "restart" and service.restarts == 1  # Xray создаст свой интерфейс


def test_no_tun_inbound_means_no_ip_commands(env):
    paths, current = env
    kernel = FakeKernel()
    _applier(paths, StubApi(), runner=kernel).apply(_needs_restart(current), force_now=True)
    assert kernel.calls == []


def test_api_error_defers_restart_and_blocks_api_path(env):
    """Ошибка API — перезапуск по общим правилам (окно/срочно), а до него
    частично изменённое ядро через API больше не трогаем."""
    paths, current = env
    new = _with_extra_outbound(current)
    service = StubService()
    outcome = _applier(paths, StubApi(fail="ado"), service).apply(new)
    assert outcome.mode == "restart_deferred"
    assert "ошибка API" in outcome.ops
    assert service.restarts == 0
    assert _on_disk(paths) == current
    assert paths.api_dirty_file.exists()

    healthy = StubApi()
    again = _applier(paths, healthy, service).apply(new)
    assert again.mode == "restart_deferred"
    assert healthy.calls == []  # повторного adi/ado поверх половины изменений нет

    final = _applier(paths, StubApi(), service).apply(new, urgent=True)
    assert final.mode == "restart"
    assert service.restarts == 1
    assert _on_disk(paths) == new
    assert not paths.api_dirty_file.exists()


def test_api_error_restarts_immediately_when_urgent(env):
    paths, current = env
    service = StubService()
    outcome = _applier(paths, StubApi(fail="adrules"), service).apply(
        _with_extra_outbound(current), urgent=True
    )
    assert outcome.mode == "restart"
    assert service.restarts == 1


def test_interrupted_api_call_sets_dirty_before_the_first_change(env, monkeypatch):
    paths, current = env
    api = StubApi()
    applier = _applier(paths, api)

    def interrupt(_inbounds):
        assert paths.api_dirty_file.is_file()
        raise OSError("interrupted before apply could finish")

    monkeypatch.setattr(api, "add_inbounds", interrupt)
    with pytest.raises(OSError, match="interrupted"):
        applier.apply(_with_extra_outbound(current))
    assert _on_disk(paths) == current
    assert paths.api_dirty_file.is_file()


def test_interrupted_restart_leaves_marker_and_previous_config(env, monkeypatch):
    paths, current = env
    desired = _needs_restart(current)
    service = StubService()
    applier = _applier(paths, StubApi(), service)

    def interrupt():
        assert _on_disk(paths) == desired and paths.api_dirty_file.is_file()
        raise OSError("interrupted before service restart")

    monkeypatch.setattr(service, "restart", interrupt)
    with pytest.raises(OSError, match="interrupted"):
        applier.apply(desired, force_now=True)
    assert paths.api_dirty_file.is_file()
    assert json.loads(paths.last_good_file.read_bytes()) == current


def test_same_config_recovery_preserves_last_good_when_restart_fails(env, monkeypatch):
    paths, current = env
    previous = _with_routing_change(current)
    paths.last_good_file.write_text(json.dumps(previous), encoding="utf-8")
    paths.api_dirty_file.touch()
    service = StubService()
    api = StubApi(service=service, healthy_after=2)
    require_ready = api._require_ready

    def check_dirty_while_waiting():
        assert paths.api_dirty_file.is_file()
        require_ready()

    monkeypatch.setattr(api, "_require_ready", check_dirty_while_waiting)
    applier = _applier(paths, api, service, wait_seconds=0)
    assert applier.apply(current).mode == "restart_deferred"
    assert service.restarts == 0 and paths.pending_config_file.is_file()
    assert applier.apply(current, force_now=True).mode == "rollback"
    assert service.restarts == 2 and _on_disk(paths) == previous
    assert not paths.api_dirty_file.exists() and not paths.pending_config_file.exists()


def test_window_wrap_around_midnight():
    assert in_restart_window("23:00-01:00", datetime.time(0, 30))
    assert in_restart_window("23:00-01:00", datetime.time(23, 30))
    assert not in_restart_window("23:00-01:00", datetime.time(12, 0))
    assert in_restart_window("04:00-05:00", datetime.time(4, 30))
    assert not in_restart_window("04:00-05:00", datetime.time(6, 0))


@pytest.mark.parametrize("replaced", [False, True], ids=["same-id", "new-ids"])
def test_mobile_routes_cannot_return_from_last_good_after_revocation(env, replaced):
    from xgw import engine
    from xgw.generator import builder
    from xgw.paths import atomic_write_json

    paths, current = env
    node = builder.applied_nodes(current)[0]
    atomic_write_json(engine.inventory_file(paths), {"complete": replaced, "servers": [
        {"fingerprint": "00000000" if replaced else node.fingerprint, "name": "бел. списки"},
    ]})
    atomic_write_json(paths.last_good_file, current)
    safe = copy.deepcopy(current)
    for row in safe["outbounds"]:
        if row.get("tag") == node.tag:
            row.update(protocol="blackhole", settings={})
    atomic_write_json(paths.xray_config_file, safe)
    service = StubService()
    applier = _applier(paths, StubApi(service=service), service)
    result = applier.rollback("test")
    assert result.mode == "failed" and service.restarts == 0
    assert _on_disk(paths) == safe


def test_rollback_to_last_good_when_new_config_does_not_start(env):
    paths, current = env
    original = json.dumps(current, indent=2).replace("\n", "\r\n").encode("utf-8")
    paths.xray_config_file.write_bytes(original)
    service = StubService()
    # с новым конфигом ядро не отвечает, после отката (второй перезапуск) — отвечает
    api = StubApi(service=service, healthy_after=2)
    logger = Mock()
    outcome = _applier(paths, api, service, wait_seconds=0.2, logger=logger).apply(
        _needs_restart(current), force_now=True
    )
    assert outcome.mode == "rollback"
    assert service.restarts == 2
    assert _on_disk(paths) == current
    assert paths.last_good_file.read_bytes() == paths.xray_config_file.read_bytes() == original
    assert api.outbound_reads > 0
    assert [call.args[2] for call in logger.info.call_args_list] == ["restart", "rollback"]


@pytest.mark.parametrize("socket_ready", [True, False])
def test_metrics_transport_migration_waits_for_the_socket(env, monkeypatch, socket_ready):
    paths, current = env
    new = copy.deepcopy(current)
    new["metrics"] = {"tag": metrics.TAG}
    new["inbounds"].append({
        "tag": metrics.INBOUND_TAG, "listen": f"{paths.xray_metrics_socket},0660",
    })
    service = StubService()
    applier = _applier(paths, StubApi(service=service, healthy_after=1), service, wait_seconds=0)
    calls = []

    def fetch_metrics(endpoint, *, timeout):
        assert paths.api_dirty_file.exists() and _on_disk(paths) == new and timeout > 0
        calls.append(endpoint)
        if not socket_ready:
            raise FileNotFoundError
        return {"stats": {}}

    monkeypatch.setattr(metrics, "fetch_metrics", fetch_metrics)
    assert applier.apply(new).mode == "restart_deferred"
    assert _on_disk(paths) == current and service.restarts == 0
    outcome = applier.apply(new, force_now=True)
    assert calls == [paths.xray_metrics_socket]
    assert outcome.mode == ("restart" if socket_ready else "rollback")
    assert _on_disk(paths) == (new if socket_ready else current)
    assert service.restarts == (1 if socket_ready else 2)
    assert not paths.api_dirty_file.exists()


def test_restart_is_ready_when_only_the_outbound_api_responds(env):
    paths, current = env
    service = StubService()
    api = StubApi(fail="bi", service=service, healthy_after=1)
    new = _needs_restart(current)
    outcome = _applier(paths, api, service).apply(new, force_now=True)
    assert outcome.mode == "restart"
    assert api.outbound_reads == service.restarts == 1
    assert _on_disk(paths) == new


def test_failed_when_rollback_does_not_help(env):
    paths, current = env
    service = StubService()
    api = StubApi(service=service, healthy_after=None)
    outcome = _applier(paths, api, service, wait_seconds=0.2).apply(
        _needs_restart(current), force_now=True
    )
    assert outcome.mode == "failed"
    assert service.restarts == 2
    assert _on_disk(paths) == current  # на диске — last-good, не неработающий конфиг
    assert paths.api_dirty_file.is_file()


def test_first_start_without_last_good_reports_failure(tmp_path, monkeypatch):
    monkeypatch.setenv("XGW_ROOT", str(tmp_path))
    paths = Paths.from_env()
    paths.ensure()
    config = _build()[0].config
    service = StubService()
    ok = _applier(paths, StubApi(service=service, healthy_after=1), service).apply(config)
    assert ok.mode == "restart" and _on_disk(paths) == config

    other = tmp_path / "second"
    monkeypatch.setenv("XGW_ROOT", str(other))
    paths = Paths.from_env()
    paths.ensure()
    failed = _applier(paths, StubApi(healthy_after=None), wait_seconds=0.2).apply(config)
    assert failed.mode == "failed"


def test_apply_waits_for_file_lock(env):
    """Два применения одновременно не идут: второе ждёт блокировку и сдаётся по таймауту."""
    import xgw.apply.applier as applier_module
    from xgw.paths import LockTimeout

    paths, current = env
    original = applier_module.file_lock
    applier_module.file_lock = lambda path: original(path, timeout=0.3, poll=0.05)
    try:
        with file_lock(paths.lock_file), pytest.raises(LockTimeout):
            _applier(paths, StubApi()).apply(_with_extra_outbound(current))
    finally:
        applier_module.file_lock = original
    assert _on_disk(paths) == current


def test_concurrent_apply_waits_for_writer_and_reuses_committed_config(env, monkeypatch, caplog):
    paths, current = env
    updated = _with_extra_outbound(current)
    first_api, second_api = StubApi(), StubApi()
    writing, waiting, release = threading.Event(), threading.Event(), threading.Event()
    original_lock = path_module._try_lock
    original_add = first_api.add_outbounds

    def first_add(outbounds):
        writing.set()
        assert release.wait(5)
        original_add(outbounds)

    def watch_contention(handle):
        try:
            original_lock(handle)
        except BlockingIOError:
            waiting.set()
            raise

    monkeypatch.setattr(first_api, "add_outbounds", first_add)
    monkeypatch.setattr(path_module, "_try_lock", watch_contention)
    caplog.set_level("DEBUG", logger="xgw.paths")
    with ThreadPoolExecutor(max_workers=2) as pool:
        first = pool.submit(_applier(paths, first_api).apply, updated)
        try:
            assert writing.wait(5)
            second = pool.submit(_applier(paths, second_api).apply, updated)
            assert waiting.wait(5)
            assert second_api.calls == [] and _on_disk(paths) == current
        finally:
            release.set()
        assert first.result(timeout=5).mode == "api"
        assert second.result(timeout=5).mode == "unchanged"
    assert second_api.calls == [] and _on_disk(paths) == updated
    assert "ожидание блокировки apply.lock:" in caplog.text


@pytest.mark.parametrize("umask", ["002", "077"])
def test_apply_cleans_temporaries_only_after_the_writer_exits(env, umask):
    paths, current = env
    writer = """
import os
import sys
from pathlib import Path
from xgw import paths

def pause_at_replace(source, target):
    print(source, flush=True)
    sys.stdin.buffer.read(1)
    raise RuntimeError('writer released without a commit')

os.umask(int(sys.argv[2], 8))
paths.os.replace = pause_at_replace
paths.atomic_write_bytes(Path(sys.argv[1]), b'candidate', mode=0o600)
"""
    writer_env = dict(os.environ, PYTHONPATH=str(Path(path_module.__file__).resolve().parents[1]))
    with subprocess.Popen(
        [sys.executable, "-B", "-c", writer, str(paths.xray_config_file), umask],
        env=writer_env, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True,
    ) as process:
        apply = _applier(paths, StubApi()).apply
        try:
            assert select.select([process.stdout], [], [], 5)[0]
            line = process.stdout.readline().strip()
            assert line
            live = Path(line)
            assert live.parent == paths.xray_config_dir
            assert stat.S_IMODE(live.stat().st_mode) == 0o600
            assert apply(current).mode == "unchanged"
            assert live.read_bytes() == b"candidate"
        finally:
            if process.poll() is None:
                process.kill()
            process.wait(timeout=5)
        assert live.exists()
        legacy = paths.pending_config_file.with_name(
            f".{paths.pending_config_file.name}.{process.pid}.12345.tmp")
        legacy.write_bytes(b"abandoned")
        unrelated = live.with_name(f".unrelated.json.{process.pid}.12345.tmp")
        unrelated.write_bytes(b"unrelated")

    assert apply(current).mode == "unchanged"
    assert not live.exists() and not legacy.exists()
    assert unrelated.read_bytes() == b"unrelated"
    assert _on_disk(paths) == current
