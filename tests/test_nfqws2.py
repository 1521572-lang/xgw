import dataclasses
import json
import tempfile
import threading
import unittest
from contextlib import ExitStack
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from xgw import nfqws2
from xgw.config import Config
from xgw.generator import fragment, profiles
from xgw.generator.builder import build, select_nodes
from xgw.model import ServerNode
from xgw.net import nft, sysctl
from xgw.net.cmd import CommandError
from xgw.nfqws2 import find_installation


class WorkerHost:
    """systemd уже active, но очередь появляется только после нескольких опросов."""

    def __init__(self):
        self.active = False
        self.starts = self.stops = self.polls = 0
        self.now = 0.0
        self.flags = dict.fromkeys(nfqws2.OFFLOADS, True)
        self.flags["tcp-segmentation-offload"] = False
        self.fixed = {"tcp-segmentation-offload"}
        self.initial_flags = dict(self.flags)
        self.never_ready = False
        self.ignore_offload_writes = False
        self.offload_writes = []

    def sleep(self, seconds):
        self.now += seconds

    def occupied(self, queue):
        self.polls += 1
        return self.active and self.polls >= 3 and not self.never_ready

    def run(self, args, **kwargs):
        if args[:2] == ["systemctl", "is-active"]:
            return "active" if self.active else "inactive"
        if args[:2] == ["systemctl", "stop"]:
            self.stops += 1
            self.active = False
        elif args[0] == "systemd-run":
            self.starts += 1
            self.active, self.polls = True, 0
        elif args[:2] == ["ethtool", "-k"]:
            return "Features for test0:\nrx-checksumming: on\n\n" + "\n".join(
                f"\t{name}: {'on' if value else 'off'}"
                + (" [fixed]" if name in self.fixed else "")
                for name, value in self.flags.items()
            )
        elif args[:2] == ["ethtool", "-K"]:
            changes = {args[i]: args[i + 1] == "on" for i in range(3, len(args), 2)}
            self.offload_writes.append(changes)
            if self.fixed & changes.keys():
                raise CommandError("fixed feature")
            if not self.ignore_offload_writes:
                # Групповая настройка TSO меняет и его дочерний флаг.
                tso = "tcp-segmentation-offload"
                child = "tx-tcp-mangleid-segmentation"
                if tso in changes and child in self.flags and child not in self.fixed:
                    self.flags[child] = changes[tso]
                self.flags.update(changes)
        return ""


class GeneratorTests(unittest.TestCase):
    def test_micro_fragment_and_noise(self):
        cfg = Config()
        self.assertEqual(fragment.outbound(cfg)["settings"]["fragment"], {
            "packets": "tlshello", "length": "5-20", "interval": "5-15",
        })
        self.assertEqual(fragment.split_outbound(cfg)["settings"]["fragment"], {
            "packets": "1-3", "length": "10-30", "interval": "5-10",
        })
        noise = fragment.noise_outbound(cfg)
        self.assertEqual(noise["settings"]["noises"], [
            {"type": "rand", "packet": "64-1200", "delay": "5-15"},
        ] * 3)

    def test_noise_and_cloudflare_routes(self):
        cfg = Config()
        cfg.network.quic_mode = "noise"
        node = ServerNode(
            "0123abcd", "test", "de", "vless", "203.0.113.1", 443,
            {"protocol": "vless", "settings": {}}, "test",
        )
        config = build(cfg, select_nodes([node], cfg), hosts={}).config
        rules = config["routing"]["rules"]
        cloudflare = next(rule for rule in rules if rule.get("network") == "tcp")
        self.assertEqual(cloudflare, {
            "type": "field", "network": "tcp", "port": "2053,2083,2087,2096,8443",
            "balancerTag": "auto",
        })
        noise = next(rule for rule in rules if rule.get("outboundTag") == "direct-noise")
        self.assertEqual(noise["port"], "443,19294-19344,50000-50100,19302,3478")
        self.assertEqual(rules[-1], {
            "type": "field", "network": "tcp,udp", "balancerTag": "auto",
        })


class EngineTests(unittest.TestCase):
    def setUp(self):
        self.enterContext(mock.patch.object(nfqws2, "xray_user_uid", return_value=991))
        self.installation = nfqws2.Installation(
            Path("/opt/xgw/zapret2/1.0.7/nfqws2"),
            Path("/opt/xgw/zapret2/1.0.7/lua"),
            {name: None for name in nfqws2.BLOBS},
        )

    def worker(self):
        host = WorkerHost()
        runtime = nfqws2.Runtime(host.run)
        patches = self.enterContext(ExitStack())
        patches.enter_context(mock.patch.object(sysctl, "conntrack_accounting", return_value=True))
        patches.enter_context(mock.patch("xgw.nfqws2.find_installation",
                                         return_value=self.installation))
        patches.enter_context(mock.patch.object(runtime, "occupied", host.occupied))
        patches.enter_context(mock.patch("xgw.desync.worker.owner_sample",
                                         return_value=nfqws2.worker.QueueOwner("test-socket", None)))
        patches.enter_context(mock.patch("xgw.nfqws2.preflight.check", side_effect=lambda a, _: a))
        patches.enter_context(mock.patch.object(nfqws2, "time", SimpleNamespace(
            monotonic=lambda: host.now, sleep=host.sleep,
        )))
        cfg = Config()
        cfg.zapret2.engine = "auto"
        cfg.network.wan_if = "test0"
        return cfg, nfqws2.Controller(runtime), host

    def test_no_selected_profile_leaves_engine_idle_until_a_server_selects_it(self):
        cfg, controller, host = self.worker()
        cfg.zapret2.engine_profile = "disorder-badseq"
        idle = {"state": "off", "reason": "no_selected_profile"}
        with mock.patch.object(nfqws2, "find_installation") as find:
            for applied in ([], [profiles.XRAY_DEFAULT, profiles.SB_DEFAULT],
                            ["nfqws2:unknown", "disorder-badseq"]):
                with self.subTest(applied=applied):
                    controller.step(cfg, applied, active=True)
                    self.assertEqual(controller.view, idle)
                    self.assertIsNone(controller.runtime.slot.lease)
            find.assert_not_called()
        self.assertEqual((host.starts, host.stops, host.polls), (0, 0, 0))
        self.assertEqual(host.offload_writes, [])

        node = ServerNode("a", "test", "de", "vless", "203.0.113.1", 443,
                          {"protocol": "vless", "settings": {}}, "test")
        self.assertIn(profiles.NFQ_SEQOVL, profiles.available(node, cfg, ()))
        controller.step(cfg, [profiles.XRAY_DEFAULT, profiles.NFQ_SEQOVL], active=True)
        self.assertEqual(controller.view["profile"], "seqovl")
        self.assertEqual(host.offload_writes, [])

        controller.step(cfg, [profiles.NFQ_DISORDER], active=True)
        self.assertEqual(controller.view["profile"], "disorder-badseq")
        self.assertNotEqual(host.flags, host.initial_flags)
        for applied in ([profiles.XRAY_DEFAULT], []):
            controller.step(cfg, applied, active=True)
            self.assertEqual(controller.view, idle)
            self.assertIsNone(controller.runtime.slot.lease)
            self.assertEqual(host.flags, host.initial_flags)
        self.assertEqual((host.starts, host.stops), (2, 2))

    def test_conflicting_profiles_release_queue_and_resume_on_one_profile(self):
        cfg, controller, host = self.worker()
        shared = [profiles.NFQ_DISORDER, profiles.NFQ_DISORDER]
        controller.step(cfg, shared, active=True)
        self.assertEqual(controller.view["profile"], "disorder-badseq")
        self.assertNotEqual(host.flags, host.initial_flags)

        mixed = [profiles.NFQ_DISORDER, profiles.NFQ_SEQOVL]
        controller.step(cfg, mixed, active=True)
        self.assertEqual(controller.view, {"state": "off", "reason": "conflicting_profiles"})
        self.assertIsNone(controller.runtime.slot.lease)
        self.assertEqual(host.flags, host.initial_flags)
        controller.step(cfg, list(reversed(mixed)), active=True)
        self.assertEqual((host.starts, host.stops), (1, 1))

        controller.step(cfg, [profiles.NFQ_SEQOVL], active=True)
        self.assertEqual(controller.view["profile"], "seqovl")
        self.assertEqual((host.starts, host.stops), (2, 1))
        self.assertEqual(host.flags, host.initial_flags)

    def test_missing_dedicated_xray_identity_keeps_worker_and_queue_off(self):
        cfg, controller, host = self.worker()
        with mock.patch.object(nfqws2, "xray_user_uid", return_value=None):
            controller.step(cfg, [profiles.NFQ_DISORDER], active=True)
            rules, warnings = nft.build_rules(cfg, capture=True, time_uids=())
        self.assertEqual(controller.view, {"state": "off", "reason": "xray_identity_missing"})
        self.assertIsNone(rules.engine_queue)
        self.assertNotIn("chain nfq_output", nft.render_guard(rules))
        self.assertTrue(any("учётная запись xray" in warning for warning in warnings))
        self.assertEqual(host.starts, 0)
        self.assertEqual(host.offload_writes, [])

    def test_empty_selection_retries_failed_worker_stop_and_restores_offload(self):
        cfg, controller, host = self.worker()
        controller.step(cfg, [profiles.NFQ_DISORDER], active=True)
        lease = controller.runtime.lease
        with mock.patch.object(controller.runtime, "runner", side_effect=CommandError("timeout")):
            controller.step(cfg, [], active=True)
        self.assertEqual(controller.view, {"state": "fallback", "reason": "worker_stop_failed"})
        self.assertIs(controller.runtime.slot.lease, lease)
        self.assertTrue(host.active)
        controller.step(cfg, [], active=True)
        self.assertEqual(controller.view, {"state": "off", "reason": "no_selected_profile"})
        self.assertIsNone(controller.runtime.slot.lease)
        self.assertEqual(host.flags, host.initial_flags)
        self.assertEqual((host.starts, host.stops), (1, 1))

    def test_delayed_queue_and_profile_switch_preserve_offload(self):
        cfg, controller, host = self.worker()
        controller.step(cfg, [profiles.NFQ_SEQOVL], active=True)
        self.assertEqual(controller.view["state"], "active")
        self.assertEqual((host.starts, host.stops), (1, 0))
        self.assertGreaterEqual(host.now, 2 * nfqws2.READY_POLL)
        cfg.notify.min_interval_min = 7
        controller.step(cfg, [profiles.NFQ_SEQOVL], active=True)
        self.assertEqual((host.starts, host.stops), (1, 0))
        for index, profile in enumerate(("hostfakesplit", "disorder-badseq",
                                         "hostfakesplit-md5", "fakedsplit-md5", "seqovl"), 2):
            cfg.zapret2.engine_profile = profile
            self.assertEqual(nfqws2.validate(cfg), [])
            controller.step(cfg, [f"nfqws2:{profile}"], active=True)
            self.assertEqual(controller.view["profile"], profile)
            self.assertEqual((host.starts, host.stops), (index, index - 1))
            expected = dict.fromkeys(nfqws2.OFFLOADS, False) if profile == "disorder-badseq" \
                else host.initial_flags
            self.assertEqual(host.flags, expected)
        cfg.zapret2.engine = "off"
        controller.step(cfg, [profiles.NFQ_SEQOVL], active=True)
        self.assertFalse(host.active)
        self.assertEqual(host.flags, host.initial_flags)

    def test_reloaded_worker_arguments_and_offload_trigger_restart(self):
        cfg, controller, host = self.worker()
        controller.step(cfg, [profiles.NFQ_DISORDER], active=True)
        cfg.zapret2.engine_offload = False
        controller.step(cfg, [profiles.NFQ_DISORDER], active=True)
        self.assertEqual(host.starts, 2)
        self.assertEqual(host.flags, host.initial_flags)
        cfg.routing.cloudflare_tcp_ports.append("9443")
        controller.step(cfg, [profiles.NFQ_DISORDER], active=True)
        self.assertEqual(host.starts, 3)
        other = dataclasses.replace(self.installation, lua_dir=Path("/opt/new-lua"))
        with mock.patch("xgw.nfqws2.find_installation", return_value=other):
            controller.step(cfg, [profiles.NFQ_DISORDER], active=True)
        self.assertEqual(host.starts, 4)
        controller.close()

    def test_queue_timeout_stops_worker_and_restores_offload(self):
        cfg, controller, host = self.worker()
        host.never_ready = True
        controller.step(cfg, [profiles.NFQ_DISORDER], active=True)
        self.assertEqual(controller.view["reason"], "worker_start_timeout")
        self.assertEqual((host.starts, host.stops), (1, 1))
        self.assertAlmostEqual(host.now, nfqws2.READY_TIMEOUT)
        self.assertEqual(host.flags, host.initial_flags)

    def test_stop_interrupts_queue_wait_and_prevents_next_start(self):
        cfg, controller, host = self.worker()
        host.never_ready = True
        stop = threading.Event()
        with mock.patch.object(stop, "wait", side_effect=lambda _seconds: stop.set()):
            controller.step(cfg, [profiles.NFQ_SEQOVL], active=True, cancel=stop)
        self.assertEqual(controller.view, {"state": "off", "reason": "stopping"})
        controller.step(cfg, [profiles.NFQ_SEQOVL], active=True, cancel=stop)
        self.assertEqual((host.starts, host.stops), (1, 1))
        self.assertEqual(host.now, 0)

    def test_partial_offload_failure_is_restored(self):
        cfg, controller, host = self.worker()

        def run(args, **kwargs):
            result = host.run(args, **kwargs)
            if args[:2] == ["ethtool", "-K"] and "off" in args[3:]:
                raise CommandError("partially applied")
            return result

        controller.runtime.offload.runner = run
        controller.step(cfg, [profiles.NFQ_DISORDER], active=True)
        self.assertEqual(controller.view["reason"], "offload_apply")
        self.assertEqual((host.starts, host.stops), (0, 0))
        self.assertEqual(host.flags, host.initial_flags)

    def test_real_ethtool_layout_distinguishes_fixed_and_requested_flags(self):
        listing = """Features for test0:
rx-checksumming: on
tx-checksumming: on
    tx-checksum-ipv4: off [fixed]
    tx-checksum-ip-generic: on
tcp-segmentation-offload: off [fixed]
    tx-tcp-ecn-segmentation: off [fixed]
generic-segmentation-offload: on [requested off]
generic-receive-offload: on
rx-udp-gro-forwarding: on
rx-gro-list: off [fixed]

unrelated-empty-field:
"""
        flags = nfqws2.Offload.parse(listing)
        self.assertEqual(set(flags), set(nfqws2.OFFLOADS))
        self.assertEqual(flags["tcp-segmentation-offload"], nfqws2.OffloadFlag(False, True))
        self.assertEqual(flags["generic-segmentation-offload"], nfqws2.OffloadFlag(True, False))
        runner = mock.Mock(return_value=listing)
        self.assertEqual(nfqws2.Offload(runner).read_udp_gro("test0"), {
            "generic-receive-offload": nfqws2.OffloadFlag(True, False),
            "rx-udp-gro-forwarding": nfqws2.OffloadFlag(True, False),
            "rx-gro-list": nfqws2.OffloadFlag(False, True),
        })
        runner.assert_called_once_with(["ethtool", "-k", "test0"], timeout=10)

    def test_restoring_tso_does_not_leave_mangleid_enabled(self):
        host = WorkerHost()
        tso = "tcp-segmentation-offload"
        child = "tx-tcp-mangleid-segmentation"
        host.fixed.remove(tso)
        host.flags.update({tso: True, child: False})
        before = dict(host.flags)
        offload = nfqws2.Offload(host.run)

        offload.disable("test0")
        self.assertFalse(host.flags[tso])
        self.assertNotIn(child, host.offload_writes[0])
        offload.restore()

        self.assertEqual(host.flags, before)
        self.assertTrue(host.offload_writes[-2][tso])
        self.assertEqual(host.offload_writes[-1], {child: False})
        self.assertEqual(offload.saved, {})

    def test_mangleid_restore_retries_without_cycling_tso_again(self):
        host = WorkerHost()
        tso = "tcp-segmentation-offload"
        child = "tx-tcp-mangleid-segmentation"
        host.fixed.remove(tso)
        host.flags.update({tso: True, child: False})
        before = dict(host.flags)

        def run(args, **kwargs):
            if child in args and host.flags[tso]:
                raise CommandError("driver refused mangleid change")
            return host.run(args, **kwargs)

        offload = nfqws2.Offload(run)
        offload.disable("test0")
        with self.assertRaisesRegex(nfqws2.OffloadError, "offload_restore"):
            offload.restore()
        self.assertEqual(offload.saved, before)
        self.assertTrue(host.flags[child])

        offload.runner = host.run
        writes = len(host.offload_writes)
        offload.restore()
        self.assertEqual(host.offload_writes[writes:], [{child: False}])
        self.assertEqual(host.flags, before)

    def test_fixed_mangleid_is_unchanged_when_driver_preserves_it(self):
        host = WorkerHost()
        tso = "tcp-segmentation-offload"
        child = "tx-tcp-mangleid-segmentation"
        host.fixed.remove(tso)
        host.flags.update({tso: True, child: False})
        host.fixed.add(child)
        before = dict(host.flags)
        offload = nfqws2.Offload(host.run)

        offload.disable("test0")
        offload.restore()

        self.assertEqual(host.flags, before)
        self.assertTrue(all(child not in changes for changes in host.offload_writes))

    def test_unknown_offload_state_is_not_assumed_disabled(self):
        for listing in ("Features for test0:\n", "generic-receive-offload:\n",
                        "generic-receive-offload: unknown\n",
                        "generic-receive-offload: off\ngeneric-receive-offload: on\n"):
            with self.subTest(listing=listing), self.assertRaisesRegex(
                nfqws2.OffloadError, "offload_state",
            ):
                nfqws2.Offload.parse(listing)

    def test_fixed_on_prevents_profile_without_changing_interface(self):
        cfg, controller, host = self.worker()
        host.fixed.add("generic-receive-offload")
        controller.step(cfg, [profiles.NFQ_DISORDER], active=True)
        self.assertEqual(controller.view["reason"], "offload_fixed")
        self.assertEqual((host.starts, host.stops), (0, 0))
        self.assertEqual(host.offload_writes, [])
        self.assertEqual(host.flags, host.initial_flags)

    def test_successful_command_with_unchanged_flags_is_not_active(self):
        cfg, controller, host = self.worker()
        host.ignore_offload_writes = True
        controller.step(cfg, [profiles.NFQ_DISORDER], active=True)
        self.assertEqual(controller.view["reason"], "offload_apply")
        self.assertEqual((host.starts, host.stops), (0, 0))
        self.assertEqual(host.flags, host.initial_flags)
        self.assertEqual(controller.runtime.offload.saved, {})

    def test_failed_restore_keeps_snapshot_blocks_start_and_retries_when_off(self):
        cfg, controller, host = self.worker()
        controller.step(cfg, [profiles.NFQ_DISORDER], active=True)
        saved = dict(controller.runtime.offload.saved)
        self.assertEqual(saved, host.initial_flags)
        host.ignore_offload_writes = True
        cfg.zapret2.engine = "off"
        controller.step(cfg, [profiles.NFQ_SEQOVL], active=True)
        self.assertEqual(controller.view, {"state": "fallback", "reason": "offload_restore"})
        self.assertEqual(controller.runtime.offload.saved, saved)
        cfg.zapret2.engine = "auto"
        controller.step(cfg, [profiles.NFQ_SEQOVL], active=True)
        self.assertEqual(controller.view["reason"], "offload_restore")
        self.assertEqual((host.starts, host.stops), (1, 1))
        self.assertEqual(controller.runtime.offload.saved, saved)
        host.ignore_offload_writes = False
        cfg.zapret2.engine = "off"
        controller.step(cfg, [profiles.NFQ_SEQOVL], active=True)
        self.assertEqual(controller.view, {"state": "off", "reason": "disabled"})
        self.assertEqual(host.flags, host.initial_flags)
        self.assertEqual(controller.runtime.offload.saved, {})
        self.assertTrue(all(not (host.fixed & change.keys()) for change in host.offload_writes))

    def test_dead_worker_is_not_waited_for(self):
        cfg, controller, host = self.worker()
        with mock.patch.object(controller.runtime, "occupied", return_value=False):
            # Процесс успел завершиться ещё до первого опроса готовности.
            original = host.run

            def run(args, **kwargs):
                result = original(args, **kwargs)
                if args[0] == "systemd-run":
                    host.active = False
                return result

            controller.runtime.runner = run
            controller.step(cfg, [profiles.NFQ_SEQOVL], active=True)
        self.assertEqual(controller.view["reason"], "worker_down")
        self.assertEqual(host.now, 0)

    def test_inaccessible_lua_and_blobs_do_not_break_discovery(self):
        cfg = Config()
        cfg.zapret2.lua_dir = "/private/lua"

        def is_file(path):
            if str(path).startswith("/private/") or path.suffix == ".bin":
                raise PermissionError("unreadable")
            return path.name in ("zapret-lib.lua", "zapret-antidpi.lua")

        with (mock.patch("xgw.nfqws2.find_binary", return_value=self.installation.binary),
              mock.patch.object(Path, "is_file", is_file)):
            found = find_installation(cfg)
        self.assertEqual(found.lua_dir, self.installation.lua_dir)
        self.assertEqual(found.blobs, dict.fromkeys(nfqws2.BLOBS))
        with (mock.patch("xgw.nfqws2.find_binary", return_value=self.installation.binary),
              mock.patch.object(Path, "is_file", side_effect=PermissionError("unreadable"))):
            self.assertIsNone(find_installation(cfg))

    def test_unreadable_search_root_keeps_explicit_binary(self):
        cfg = Config()
        cfg.zapret2.binary = str(self.installation.binary)
        with (mock.patch.object(Path, "glob", side_effect=PermissionError("unreadable")),
              mock.patch.object(Path, "is_file", return_value=True),
              mock.patch("xgw.nfqws2.os.access", return_value=True),
              mock.patch("xgw.nfqws2.shutil.which", return_value=None)):
            self.assertEqual(nfqws2.find_binary(cfg), self.installation.binary)

    def test_protocol_filters_do_not_overwrite_tls_or_each_other(self):
        # nfqws2 меняет filter-l7 в текущем профиле; только --new начинает другой.
        for voice in ([], ["50000-50100"]):
            for stun in ([], ["stun.example:3478"]):
                for blob in (None, Path("/opt/xgw/stun.bin")):
                    with self.subTest(voice=voice, stun=stun, blob=blob):
                        cfg = Config()
                        cfg.routing.discord_udp_ports = voice
                        cfg.network.stun_servers = stun
                        installation = dataclasses.replace(
                            self.installation,
                            blobs={**self.installation.blobs, "stun.bin": blob},
                        )
                        args = nfqws2.arguments(cfg, installation, "hostfakesplit")
                        blocks = [[]]
                        for arg in args:
                            if arg == "--new":
                                blocks.append([])
                            else:
                                blocks[-1].append(arg)
                        expected = [
                            ("tls", "tls_client_hello", 2, "--filter-tcp="),
                            ("quic", "quic_initial", 1, "--filter-udp="),
                        ]
                        if voice:
                            expected.append(("discord,stun", "discord_ip_discovery,stun",
                                             1, "--filter-udp="))
                        if stun and blob:
                            expected.append(("stun", "stun", 1, "--filter-udp="))
                        self.assertEqual(len(blocks), len(expected))
                        for block, (l7, payload, calls, transport) in zip(
                            blocks, expected, strict=True,
                        ):
                            self.assertEqual(
                                [a for a in block if a.startswith("--filter-l7=")],
                                [f"--filter-l7={l7}"],
                            )
                            self.assertEqual(
                                [a for a in block if a.startswith("--payload=")],
                                [f"--payload={payload}"],
                            )
                            ports = [a for a in block if a.startswith(
                                ("--filter-tcp=", "--filter-udp="),
                            )]
                            self.assertEqual(len(ports), 1)
                            self.assertTrue(ports[0].startswith(transport))
                            self.assertEqual(
                                sum(a.startswith("--lua-desync=") for a in block), calls,
                            )

    def test_profiles_arguments_and_ladder(self):
        expected = {
            "seqovl": "--lua-desync=multisplit:pos=2,sniext+1:seqovl=679",
            "hostfakesplit": (
                "--lua-desync=hostfakesplit:host=www.google.com:tcp_ts=+100"
            ),
            "disorder-badseq": "--lua-desync=multidisorder:pos=1,midsld",
            "hostfakesplit-md5": "--lua-desync=hostfakesplit:midhost=midsld:tcp_md5",
            "fakedsplit-md5": "--lua-desync=fakedsplit:pos=midsld:tcp_md5",
        }
        for profile, argument in expected.items():
            with self.subTest(profile=profile):
                args = nfqws2.arguments(Config(), self.installation, profile)
                self.assertIn("--qnum=200", args)
                self.assertIn("--fwmark=0x40000000", args)
                self.assertIn(argument, args)
                if profile.endswith("-md5"):
                    self.assertNotIn("nfqws2:" + profile, profiles.ALL)
                    self.assertEqual(
                        [a for a in args[:args.index("--new")]
                         if a.startswith("--lua-desync=")], [argument],
                    )
        steps = profiles.ladder(
            "FROZEN", profiles.XRAY_DEFAULT, profiles.XRAY_DEFAULT, list(profiles.ALL),
        )
        self.assertEqual([step for step in steps if step in profiles.NFQ_PROFILES],
                         list(profiles.NFQ_PROFILES))
        self.assertLess(steps.index(profiles.NFQ_DISORDER), steps.index(profiles.SB_DEFAULT))
        without = [step for step in profiles.ALL if step not in profiles.NFQ_PROFILES]
        self.assertFalse(set(profiles.ladder("FROZEN", profiles.XRAY_DEFAULT,
                                             profiles.XRAY_DEFAULT, without))
                         & set(profiles.NFQ_PROFILES))

    def test_nfqueue_is_bounded_fail_open_and_loop_free(self):
        cfg = Config()
        cfg.zapret2.engine = "off"
        rules, _warnings = nft.build_rules(cfg, capture=True, time_uids=())
        rules = dataclasses.replace(rules, engine_queue=200, singbox_uid=990, engine_xray_uid=991)
        text = nft.render_guard(rules)
        self.assertIn("queue num 200 bypass", text)
        self.assertIn("meta mark & 0x40000000 == 0x40000000 return", text)
        self.assertIn("meta mark & 0x40000000 == 0x40000000 accept", text)
        queue = text.split("chain nfq_output {", 1)[1].split("\n    }", 1)[0]
        excluded = queue.index("meta skuid 990 return")
        for proto, limit in (("tcp", 8), ("udp", 4)):
            queued = (f"meta skuid 991 meta mark 0x2 meta l4proto {proto} "
                      f"ct original packets 1-{limit} "
                      "counter queue num 200 bypass")
            self.assertGreater(queue.index(queued), excluded)
        self.assertEqual(queue.count("queue num"), 2)
        output = text.split("chain output {", 1)[1].split("\n    }", 1)[0]
        self.assertIn("meta skuid 990 accept", output)
        self.assertIn("meta skuid 990 ct direction original ip daddr 127.0.0.0/8 counter drop",
                      output)
        self.assertIn("meta skuid 990 ct direction original ip6 daddr ::1 counter drop", output)

    def test_accounting_controls_engine_rules_and_warnings(self):
        cfg = Config()
        cfg.zapret2.engine = "auto"
        with (tempfile.TemporaryDirectory() as directory,
              mock.patch.object(nfqws2, "find_installation", return_value=self.installation)):
            root = Path(directory)
            acct = root / sysctl.CONNTRACK_ACCT
            acct.parent.mkdir(parents=True)
            for value in (None, "0", "1", "0"):
                with self.subTest(value=value):
                    if value is not None:
                        acct.write_text(value, encoding="ascii")
                    rules, warnings = nft.build_rules(
                        cfg, capture=True, time_uids=(), proc_sys=root)
                    self.assertEqual(rules.engine_queue, 200 if value == "1" else None)
                    self.assertEqual("chain nfq_output" in nft.render_guard(rules), value == "1")
                    self.assertEqual(any("nf_conntrack_acct" in w for w in warnings), value != "1")
                    self.assertEqual(sysctl.read(sysctl.CONNTRACK_ACCT, root), value)

    def test_accounting_loss_stops_worker_and_skips_engine_profiles(self):
        cfg = Config()
        cfg.zapret2.engine = "auto"
        node = ServerNode("a", "test", "de", "vless", "203.0.113.1", 443,
                          {"protocol": "vless", "settings": {}}, "test")
        runtime = mock.Mock()
        runtime.wait_ready.return_value = True
        controller = nfqws2.Controller(runtime)
        with (mock.patch.object(nfqws2, "find_installation", return_value=self.installation),
              mock.patch.object(sysctl, "conntrack_accounting") as accounting):
            for value in (False, True, False, True):
                accounting.return_value = value
                controller.step(cfg, [profiles.NFQ_SEQOVL], active=True)
                choices = profiles.available(node, cfg, ())
                self.assertIn(profiles.XRAY_DEFAULT, choices)
                self.assertEqual(profiles.NFQ_SEQOVL in choices, value)
                if value:
                    self.assertEqual(controller.view["state"], "active")
                else:
                    self.assertEqual(controller.view, {
                        "state": "fallback", "reason": "conntrack_accounting_required"})
                    self.assertIsNone(controller.installation)
            self.assertEqual(runtime.stop.call_count, 2)
            self.assertEqual(runtime.start.call_count, 2)

    def test_generated_packets_skip_capture_before_marks_are_rewritten(self):
        skip = "meta mark & 0x40000000 == 0x40000000 return"
        for method in ("tproxy", "tun"):
            for enabled in (False, True):
                with self.subTest(method=method, enabled=enabled):
                    cfg = Config()
                    cfg.capture.method = method
                    cfg.network.ipv6 = "proxy"
                    rules, _ = nft.build_rules(cfg, capture=True, time_uids=())
                    rules = dataclasses.replace(
                        rules, engine_queue=200 if enabled else None,
                        direct4=("203.0.113.0/24",), direct_local=True,
                    )
                    for text in (nft.render(rules), nft.render6(rules)):
                        chain = text.split("chain output {", 1)[1].split("\n    }", 1)[0]
                        if enabled:
                            self.assertIn(skip, chain)
                            self.assertLess(chain.index(skip), chain.index("meta mark set"))
                            if "ct mark set" in chain:
                                self.assertLess(chain.index(skip), chain.index("ct mark set"))
                        else:
                            self.assertNotIn(skip, chain)
                        self.assertIn("meta mark 0x2 return", chain)
                        self.assertIn("meta mark set 0x1", chain)

    def test_ipv6_guard_permits_generated_packets_only_while_engine_is_enabled(self):
        permit = "meta mark & 0x40000000 == 0x40000000 accept"
        cfg = Config()
        cfg.network.ipv6 = "off"
        for enabled in (False, True):
            with self.subTest(enabled=enabled):
                rules, _ = nft.build_rules(cfg, capture=True, time_uids=())
                rules = dataclasses.replace(rules, engine_queue=200 if enabled else None)
                chain = nft.render6(rules).split("chain v6_guard {", 1)[1].split("\n    }", 1)[0]
                if enabled:
                    self.assertIn(permit, chain)
                    self.assertLess(chain.index(permit), chain.index("reject with tcp reset"))
                else:
                    self.assertNotIn(permit, chain)
                self.assertIn("meta mark 0x2 ip6 daddr ::1 counter reject", chain)
                self.assertIn("meta l4proto tcp counter reject with tcp reset", chain)
        cfg.zapret2.engine = "auto"
        with mock.patch("xgw.nfqws2.find_installation", return_value=self.installation):
            blocked, _ = nft.build_rules(cfg, capture=True, blocked=True, time_uids=())
        self.assertIsNone(blocked.engine_queue)
        self.assertNotIn(permit, nft.render6(blocked))

    def test_failed_worker_has_explicit_fallback(self):
        class BrokenRuntime:
            key = None

            def __init__(self):
                self.stopped = 0

            def start(self, cfg, installation, profile):
                raise ValueError("unsafe_files")

            def stop(self):
                self.stopped += 1

        runtime = BrokenRuntime()
        controller = nfqws2.Controller(runtime)
        cfg = Config()
        cfg.zapret2.engine = "auto"
        with (mock.patch("xgw.nfqws2.find_installation", return_value=self.installation),
              mock.patch.object(sysctl, "conntrack_accounting", return_value=True)):
            controller.step(cfg, [profiles.NFQ_SEQOVL], active=True)
        self.assertEqual(controller.view, {
            "state": "fallback", "reason": "unsafe_files", "profile": "seqovl",
        })
        self.assertEqual(runtime.stopped, 1)

    def test_disabled_engine_does_not_touch_runtime(self):
        runner = mock.Mock(return_value="inactive")
        controller = nfqws2.Controller(nfqws2.Runtime(runner))
        cfg = Config()
        self.assertEqual(cfg.zapret2.engine, "off")
        with mock.patch("xgw.nfqws2.find_installation", return_value=self.installation) as find:
            controller.step(cfg, [], active=True)
            controller.close()
        find.assert_not_called()
        runner.assert_not_called()

    def test_failed_preflight_does_not_stop_service(self):
        runner = mock.Mock(return_value="inactive")
        runtime = nfqws2.Runtime(runner)
        controller = nfqws2.Controller(runtime)
        cfg = Config()
        cfg.zapret2.engine = "auto"
        with (mock.patch("xgw.nfqws2.find_installation", return_value=self.installation),
              mock.patch.object(sysctl, "conntrack_accounting", return_value=True),
              mock.patch.object(runtime, "occupied", return_value=False),
              mock.patch("xgw.nfqws2.preflight.check", side_effect=ValueError("unsafe_files"))):
            controller.step(cfg, [profiles.NFQ_SEQOVL], active=True)
            self.assertEqual(controller.view["reason"], "unsafe_files")
            controller.close()
        self.assertEqual(controller.view, {"state": "off", "reason": "off"})
        runner.assert_called_once_with(
            ["systemctl", "is-active", nfqws2.UNIT], check=False, timeout=5,
        )

    def test_runtime_stops_started_worker_once(self):
        runner = mock.Mock(return_value="inactive")
        runtime = nfqws2.Runtime(runner)
        with (mock.patch.object(runtime, "occupied", return_value=False),
              mock.patch("xgw.nfqws2.preflight.check", side_effect=lambda a, _: a)):
            runtime.start(Config(), self.installation, "seqovl")
        runner.reset_mock()
        controller = nfqws2.Controller(runtime)
        controller.close()
        controller.close()
        self.assertEqual(runner.call_args_list, [
            mock.call(["systemctl", "stop", nfqws2.UNIT], check=False, timeout=10),
            mock.call(["systemctl", "is-active", nfqws2.UNIT], check=False, timeout=5),
        ])
        self.assertIsNone(runtime.key)

    def test_failed_start_and_stop_keep_cleanup_pending(self):
        def run(argv, **kwargs):
            if argv[0] == "systemd-run":
                raise CommandError("start timed out after unit creation")
            return "inactive"

        runner = mock.Mock(side_effect=run)
        runtime = nfqws2.Runtime(runner)
        with (mock.patch.object(runtime, "occupied", return_value=False),
              mock.patch("xgw.nfqws2.preflight.check", side_effect=lambda a, _: a),
              self.assertRaises(CommandError)):
            runtime.start(Config(), self.installation, "seqovl")
        runner.side_effect = CommandError("stop timed out")
        controller = nfqws2.Controller(runtime)
        with self.assertRaises(CommandError):
            controller.close()
        self.assertIsNotNone(runtime.key)
        runner.reset_mock()
        runner.side_effect = None
        runner.return_value = "inactive"
        controller.close()
        runner.assert_any_call(["systemctl", "stop", nfqws2.UNIT], check=False, timeout=10)
        self.assertIsNone(runtime.key)


if __name__ == "__main__":
    unittest.main()

class OffloadJournalTests(unittest.TestCase):
    def setUp(self):
        self.journal = Path(self.enterContext(tempfile.TemporaryDirectory())) / "offload.json"
        self.host = WorkerHost()
        self.index = 7
        self.address = "02:00:00:00:00:07"

    def run_command(self, args, **kwargs):
        if args[:5] == ["ip", "-j", "link", "show", "dev"]:
            return json.dumps([{
                "ifname": args[5], "ifindex": self.index, "address": self.address,
            }])
        if args[:2] == ["ethtool", "-K"]:
            self.assertTrue(self.journal.exists())
            self.assertEqual(args[2], "test0")
        return self.host.run(args, **kwargs)

    def test_partial_change_can_be_recovered_by_the_next_runtime(self):
        def partial(args, **kwargs):
            if args[:2] == ["ethtool", "-K"]:
                self.run_command(args[:5], **kwargs)
                raise CommandError("interrupted after one flag")
            return self.run_command(args, **kwargs)

        with self.assertRaisesRegex(nfqws2.OffloadError, "offload_apply"):
            nfqws2.Offload(partial, journal=self.journal).disable("test0")
        self.assertNotEqual(self.host.flags, self.host.initial_flags)

        runtime = nfqws2.Runtime(self.run_command, offload_journal=self.journal)
        self.host.active = True
        writes = len(self.host.offload_writes)
        with self.assertRaisesRegex(nfqws2.OffloadError, "offload_restore"):
            runtime.stop()
        self.assertEqual(len(self.host.offload_writes), writes)
        self.assertTrue(self.journal.exists())

        self.host.active = False
        runtime.stop()
        self.assertEqual(self.host.flags, self.host.initial_flags)
        self.assertFalse(self.journal.exists())
        runtime.stop()
        self.assertEqual(len(self.host.offload_writes), writes + 1)

    def test_recovery_refuses_a_replacement_with_the_same_name(self):
        nfqws2.Offload(self.run_command, journal=self.journal).disable("test0")
        snapshot = self.journal.read_bytes()
        writes = list(self.host.offload_writes)
        for index, address in [(8, self.address), (7, "02:00:00:00:00:08")]:
            with self.subTest(index=index, address=address):
                self.index, self.address = index, address
                fresh = nfqws2.Offload(self.run_command, journal=self.journal)
                with self.assertRaisesRegex(nfqws2.OffloadError, "offload_restore"):
                    fresh.restore()
                self.assertEqual(self.host.offload_writes, writes)
                self.assertEqual(self.journal.read_bytes(), snapshot)
        self.index, self.address = 7, "02:00:00:00:00:07"
        nfqws2.Offload(self.run_command, journal=self.journal).restore()
        self.assertFalse(self.journal.exists())

    def test_unwritable_or_corrupt_snapshot_blocks_the_first_change(self):
        offload = nfqws2.Offload(self.run_command, journal=self.journal)
        with (mock.patch.object(nfqws2, "atomic_write_json", side_effect=OSError("no space")),
              self.assertRaisesRegex(nfqws2.OffloadError, "offload_snapshot")):
            offload.disable("test0")
        self.assertEqual(self.host.flags, self.host.initial_flags)

        self.journal.write_text('{"schema": 1}', encoding="utf-8")
        with self.assertRaisesRegex(nfqws2.OffloadError, "offload_restore"):
            offload.disable("test0")
        self.assertEqual(self.host.offload_writes, [])
        self.assertTrue(self.journal.exists())

    def test_failed_restore_retains_the_original_snapshot_for_retry(self):
        nfqws2.Offload(self.run_command, journal=self.journal).disable("test0")
        snapshot = self.journal.read_bytes()
        self.host.ignore_offload_writes = True
        fresh = nfqws2.Offload(self.run_command, journal=self.journal)
        with self.assertRaisesRegex(nfqws2.OffloadError, "offload_restore"):
            fresh.restore()
        self.assertEqual(self.journal.read_bytes(), snapshot)

        self.host.ignore_offload_writes = False
        nfqws2.Offload(self.run_command, journal=self.journal).restore()
        self.assertEqual(self.host.flags, self.host.initial_flags)
        self.assertFalse(self.journal.exists())
