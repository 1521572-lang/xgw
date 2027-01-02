"""Guest-only acceptance of the four pinned Linux archives. Never start the cores."""

import json
import subprocess
import sys
from pathlib import Path

COMMITS = {
    "1.14.7": "36c518d82febfc36a2ce65ab5557ab14948e9afa",
    "1.14.9": "45705f2fd5aaece9b64ee55802b5ec04e658c6a0",
}
EXPECTED_SCOPE = {
    "GO-2026-7037": "in_range",
    "GO-2026-7038": "outside_range",
    "GO-2026-7039": "in_range",
    "GO-2026-7049": "in_range",
    "GO-2026-7051": "in_range",
    "GO-2026-7052": "in_range",
}


def inspect_archive(go, inputs, version, arch, digest):
    archive = inputs / f"sing-box-{version}-linux-{arch}.tar.gz"
    command = [
        sys.executable, "-B", "-P", "-m", "docs.helpers.singbox_go_inventory",
        "--go", str(go), version, arch, str(archive), "--december-scope",
    ]
    try:
        process = subprocess.run(command, capture_output=True, timeout=90, check=False)
    except subprocess.TimeoutExpired:
        return {"status": "FAIL", "reason": "timeout", "rc": None}
    result = {"status": "FAIL", "rc": process.returncode}
    if process.returncode:
        result["reason"] = "reader"
        return result
    try:
        actual = json.loads(process.stdout)
    except (UnicodeError, json.JSONDecodeError):
        result["reason"] = "invalid_json"
        return result
    if not isinstance(actual, dict):
        result["reason"] = "invalid_shape"
        return result
    expected = {
        "sing_box_version": version,
        "architecture": arch,
        "archive_sha256": digest,
        "source_commit": COMMITS[version],
        "go_version": "go1.26.11",
        "december_bulletin_status": "below_bulletin_floor",
        "december_advisories": EXPECTED_SCOPE,
    }
    result["mismatches"] = [key for key, value in expected.items() if actual.get(key) != value]
    result["metadata"] = {key: actual.get(key) for key in expected}
    if not result["mismatches"]:
        result["status"] = "PASS"
    return result


def main():
    go = Path(sys.argv[1]).resolve(strict=True)
    inputs = Path(sys.argv[2]).resolve(strict=True)
    pins = {}
    for line in (inputs / "SHA256SUMS").read_text(encoding="ascii").splitlines():
        digest, name = line.split("  ", 1)
        pins[name] = digest

    tool = subprocess.run([str(go), "version"], capture_output=True, timeout=30, check=False)
    ready = tool.returncode == 0 and tool.stdout.strip() == b"go version go1.26.12 linux/amd64"
    results = {"GO_TOOL": {"status": "PASS" if ready else "FAIL", "rc": tool.returncode}}
    for version in COMMITS:
        for arch in ("amd64", "arm64"):
            phase = f"META-{version}-{arch}"
            if not ready:
                results[phase] = {"status": "BLOCKED", "reason": "GO_TOOL", "rc": None}
                continue
            name = f"sing-box-{version}-linux-{arch}.tar.gz"
            results[phase] = inspect_archive(go, inputs, version, arch, pins[name])

    print(json.dumps(results, sort_keys=True, indent=2))
    return 0 if all(row["status"] == "PASS" for row in results.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
