import json
import subprocess

import pytest

from docs.helpers import release_integration_preflight as check


def _git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args], stderr=subprocess.PIPE)


def _write(repo, name, content):
    path = repo / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content)


def _commit(repo):
    _git(repo, "add", ".")
    _git(repo, "-c", "user.name=Tests", "-c", "user.email=tests@example.test",
         "commit", "-m", "fixture", "--no-gpg-sign")
    return _git(repo, "rev-parse", "HEAD").decode().strip()


@pytest.fixture
def release_repo(tmp_path):
    _git(tmp_path, "init", "--object-format=sha1")
    _write(tmp_path, check.RELEASE, "README.md\nconfig.example.toml\n")
    _write(tmp_path, check.GUI, "window.py\n")
    _write(tmp_path, check.UPSTREAM, json.dumps({"files": {"payload.c": "fixture"}}))
    for path in ("README.md", "config.example.toml", "vpn_ui/window.py",
                 "third_party/zapret2/payload.c"):
        _write(tmp_path, path, "baseline\n")
    return tmp_path, _commit(tmp_path)


def test_integration_accepts_identical_delivery_with_diagnostic_changes(release_repo):
    repo, accepted = release_repo
    _write(repo, "docs/helpers/runtime.py", "diagnostic\n")
    candidate = _commit(repo)
    result = check.preflight(repo, accepted, candidate, [accepted, candidate])
    assert result["ok"] is True
    assert result["release_inputs"] == {
        "accepted_count": 7, "candidate_count": 7, "added": [], "removed": [], "changed": [],
    }
    assert result["targets"] == [
        {"target": accepted, "target_only": 0, "candidate_only": 1},
        {"target": candidate, "target_only": 0, "candidate_only": 0},
    ]


def test_integration_reports_input_drift_and_target_only_commits(release_repo):
    repo, accepted = release_repo
    _write(repo, "docs/target.md", "target only\n")
    target = _commit(repo)
    _git(repo, "switch", "--detach", accepted)
    _write(repo, check.RELEASE, "README.md\nbin/readme\n")
    _write(repo, "bin/readme", "new delivery input\n")
    _write(repo, "vpn_ui/window.py", "changed window\n")
    candidate = _commit(repo)
    result = check.preflight(repo, accepted, candidate, [target])
    assert result["ok"] is False
    assert result["targets"] == [{"target": target, "target_only": 1, "candidate_only": 1}]
    assert result["release_inputs"] == {
        "accepted_count": 7, "candidate_count": 7, "added": ["bin/readme"],
        "removed": ["config.example.toml"], "changed": [check.RELEASE, "vpn_ui/window.py"],
    }


@pytest.mark.parametrize(("payload", "reason"), [
    ("README.md\n../outside\n", "invalid_release_input_path"),
    ("README.md\nREADME.md\n", "duplicate_release_input"),
    ("README.md\nmissing.txt\n", "missing_regular_release_input"),
])
def test_integration_rejects_invalid_manifests(release_repo, capsys, payload, reason):
    repo, accepted = release_repo
    _write(repo, check.RELEASE, payload)
    candidate = _commit(repo)
    assert check.main(["--repo", str(repo), "--accepted", accepted, "--candidate", candidate,
                       "--target", accepted]) == 2
    assert json.loads(capsys.readouterr().out) == {"ok": False, "reason": reason}
