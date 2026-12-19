"""Shared qcow2 sealing and disposable-overlay checks for Noble test guests."""

import hashlib
import json
import subprocess
from pathlib import Path

from .noble_vm_shutdown import shutdown_evidence


def digest(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def qemu_image(*args: str | Path, timeout: int = 120) -> str:
    return subprocess.check_output(
        ["qemu-img", *map(str, args)], text=True, timeout=timeout,
    )


def information(path: Path) -> dict:
    details = json.loads(qemu_image("info", "-f", "qcow2", "--output=json", path))
    if details.get("format") != "qcow2":
        raise ValueError(f"Expected a qcow2 image: {path}")
    return details


def seal_image(
    accepted: Path, accepted_sha: str, prepared: Path, image: Path,
    serial: Path, qemu_exit: int,
) -> str:
    if digest(accepted) != accepted_sha:
        raise ValueError("Accepted Noble image digest differs")
    if information(accepted).get("backing-filename"):
        raise ValueError("The accepted image must be self-contained")
    source = information(prepared)
    if (source.get("full-backing-filename") != str(accepted)
            or source.get("backing-filename-format") != "qcow2"):
        raise ValueError("The prepared image must directly use the accepted image")
    qemu_image("check", "-f", "qcow2", prepared)
    with serial.open(encoding="utf-8", errors="replace") as stream:
        shutdown = shutdown_evidence(stream, qemu_exit, 0)
    if shutdown["state"] != "PASS":
        raise ValueError("The prepared guest did not shut down cleanly")

    image.parent.mkdir(mode=0o700)
    qemu_image("convert", "-f", "qcow2", "-O", "qcow2", prepared, image, timeout=600)
    qemu_image("check", "-f", "qcow2", image)
    if information(image).get("backing-filename") or digest(accepted) != accepted_sha:
        raise ValueError("The sealed image is not independent or the accepted image changed")
    image.chmod(0o400)
    return digest(image)


def create_overlay(image: Path, image_sha: str, work: Path) -> Path:
    if image.is_symlink() or digest(image) != image_sha:
        raise ValueError("Cached image digest differs")
    if information(image).get("backing-filename"):
        raise ValueError("Cached image has a backing file")
    work.mkdir(mode=0o700)
    trial = work / "trial.qcow2"
    qemu_image("create", "-f", "qcow2", "-F", "qcow2", "-b", image, trial)
    return trial
