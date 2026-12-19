"""Verify the remaining native cases and the complete original skip inventory."""

from .core_boot_native_vm import SANDBOX_TEST, TRANSITION_TEST
from .noble_platform_inventory import GROUPS as PLATFORM_GROUPS
from .noble_xray_inventory import GROUPS as XRAY_GROUPS
from .noble_xray_inventory import main

GROUPS = {
    "BOOT": ((f"tests/test_cores.py::{SANDBOX_TEST}", 4),),
    "TRANSITION": ((f"tests/test_cores.py::{TRANSITION_TEST}", 4),),
    "SINGBOX": (("tests/test_singbox_live.py", 9),),
    "SHADOW_ROOT": (("tests/test_shadow.py::test_live_shadow_systemd_identity_and_packet_mark", 1),),
    "ROOT": (
        ("tests/test_events.py::test_monitor_events_arrive_while_process_runs", 1),
        ("tests/test_ops.py::test_logs_export_command_under_sudo_hands_the_archive_over", 1),
    ),
    "DNSMASQ": (("tests/test_net.py::test_real_dnsmasq_accepts_config", 1),),
}
ALL_GROUPS = XRAY_GROUPS | PLATFORM_GROUPS | GROUPS


if __name__ == "__main__":
    raise SystemExit(main(GROUPS, __doc__, all_groups=ALL_GROUPS))
