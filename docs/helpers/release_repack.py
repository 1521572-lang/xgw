"""Rehearse a Linux update with the exact native component from signed XGW v0.2.0."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import io
import platform
import shutil
import tarfile
import tempfile
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE_SHA256 = "ae5c6b30ab83ce998d526874e0103f3a1c29096369d8920078f9496fa0221236"
BASE_BYTES = 2_210_773


def stage_bundle(baseline: Path, tree: Path, release) -> None:
    """Keep the original manifest, licenses and executable together, without rebuilding."""
    with baseline.open("rb") as stream:
        raw = stream.read(BASE_BYTES + 1)
    if len(raw) != BASE_BYTES or hashlib.sha256(raw).hexdigest() != BASE_SHA256:
        raise ValueError("expected the signed Linux x86_64 v0.2.0 archive")
    dest = tree / release.bundle.RELATIVE
    if dest.exists() or dest.is_symlink():
        raise ValueError("native bundle already staged")
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:gz") as payload:
        # stage_sources verifies all vendored files against this manifest.
        with payload.extractfile("xgw/" + release.UPSTREAM_MANIFEST) as manifest:
            if manifest.read() != (tree / release.UPSTREAM_MANIFEST).read_bytes():
                raise ValueError("upstream inputs changed, a native build is required")
        prefix = "xgw/" + release.bundle.RELATIVE.as_posix() + "/"
        for member in payload:
            if not member.name.startswith(prefix) or member.isdir():
                continue
            name = Path(member.name.removeprefix(prefix))
            if not member.isfile() or name.is_absolute() or ".." in name.parts:
                raise ValueError("invalid native bundle member")
            path = dest / name
            path.parent.mkdir(parents=True, exist_ok=True)
            with payload.extractfile(member) as data, path.open("xb") as output:
                shutil.copyfileobj(data, output)
            path.chmod(0o755 if name == Path("nfqws2") else 0o644)
    release.bundle.validate(dest)


def build(baseline: Path, output: Path) -> Path:
    if platform.system() != "Linux" or platform.machine() != "x86_64":
        raise ValueError("requires Linux x86_64")
    script = ROOT / "packaging/build_release.py"
    spec = importlib.util.spec_from_file_location("build_release", script)
    release = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(release)
    with tempfile.TemporaryDirectory(prefix="xgw-repack-") as temp:
        tree = Path(temp) / "xgw"
        release.stage_sources(ROOT, tree)
        stage_bundle(baseline, tree, release)
        version = tomllib.loads((tree / "pyproject.toml").read_text())["project"]["version"]
        if version != "0.2.0":
            raise ValueError("only for v0.2.0 update rehearsals")
        output.mkdir(parents=True, exist_ok=False)
        archive = output / f"xgw-{version}-linux-x86_64-zapret2.tar.gz"
        release.publish_archive(tree, archive, check_runtime=True)
        return archive


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    print(build(args.baseline, args.output))
