"""Check that disk errors remain visible even after the guest's power-down line."""

import json

from docs.helpers.noble_vm_shutdown import main, shutdown_evidence

POWER_DOWN = "[  155.036022] reboot: Power down"


def test_clean_guest_power_down():
    assert shutdown_evidence(["[  145.011111] systemd-shutdown[1]: Syncing filesystems.",
                              POWER_DOWN], 0, 0) == {
        "state": "PASS",
        "reasons": [],
        "guest_power_down": True,
        "disk_io_errors_before_power_down": 0,
        "disk_io_errors_after_power_down": 0,
        "qemu_exit": 0,
        "image_check_exit": 0,
    }


def test_disk_errors_before_and_after_power_down():
    result = shutdown_evidence([
        "[  154.900000] Buffer I/O error on dev vda1, logical block 37, lost async page write",
        POWER_DOWN,
        "[  155.036577] I/O error, dev vda, sector 3334128 op 0x1:(WRITE)",
        "[  155.036721] blk_update_request: I/O error, dev vda, sector 3334130",
    ], 0, 0)
    assert result["state"] == "FAIL"
    assert result["reasons"] == ["GUEST_DISK_IO_ERROR"]
    assert result["disk_io_errors_before_power_down"] == 1
    assert result["disk_io_errors_after_power_down"] == 2


def test_host_exit_codes_do_not_replace_guest_evidence():
    result = shutdown_evidence(["[  155.036022] reboot: Restarting system"], 1, 2)
    assert not result["guest_power_down"]
    assert result["reasons"] == ["POWER_DOWN_MISSING", "QEMU_EXIT_FAILED", "IMAGE_CHECK_FAILED"]


def test_cli_reports_missing_log_and_disk_error(tmp_path, capsys):
    log = tmp_path / "noble-serial.log"
    args = ["--serial-log", str(log), "--qemu-exit", "0", "--image-check-exit", "0"]
    assert main(args) == 2
    assert json.loads(capsys.readouterr().out)["reasons"] == ["SERIAL_LOG_UNREADABLE"]
    log.write_text(f"{POWER_DOWN}\nI/O error, dev vda, sector 3334128\n")
    assert main(args) == 1
    assert json.loads(capsys.readouterr().out)["disk_io_errors_after_power_down"] == 1
