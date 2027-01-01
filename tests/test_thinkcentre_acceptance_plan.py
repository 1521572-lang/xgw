import subprocess
from pathlib import Path

import pytest

from docs.helpers import thinkcentre_acceptance_plan as plan


def job(steps, **fields):
    return dict({"schema": 1, "recipe": "xgw-acceptance-v1", "target": "thinkcentre",
                 "mode": "isolated", "timeout_s": 2100, "plan": steps}, **fields)


def test_two_plans_share_one_recipe_with_fixed_argv():
    one = plan.commands(job([{"type": "pytest", "group": "journal"},
                             {"type": "journal-invocation"}]), "/venv/python")
    two = plan.commands(job([{"type": "pytest", "group": "watchdog"}]), "/venv/python")
    assert [step[0] for step in one] == ["pytest-journal", "journal-invocation"]
    assert one[1][2] == [
        "/venv/python", "-B", "-P", "docs/helpers/shutdown_invocation_acceptance.py",
    ]
    assert two[0][0] == "pytest-watchdog"
    assert two[0][2][-1] == "tests/test_watchdog_progress_gate.py"


@pytest.mark.parametrize("steps, fields", [
    ([{"type": "pytest", "group": "../tests"}], {}),
    ([{"type": "journal-invocation", "argv": ["custom program"]}], {}),
    ([{"type": "unknown"}], {}),
    ([{"type": "archive-gui", "argv": ["/bin/bash"]}], {}),
    ([{"type": "archive-gui"}], {"timeout_s": 364}),
    ([{"type": "daemon-contracts"}], {"timeout_s": 30}),
    ([{"type": "pytest", "group": "journal"}], {"mode": "production"}),
    ([{"type": "pytest", "group": "journal"}], {"schema": True}),
])
def test_unsupported_steps_and_scopes_are_rejected(steps, fields):
    with pytest.raises(ValueError):
        plan.commands(job(steps, **fields), "/venv/python")


def test_runner_keeps_first_exit_and_private_logs_separate(monkeypatch, tmp_path):
    monkeypatch.setenv("GITHUB_TOKEN", "private-token")
    monkeypatch.setenv("XDG_RUNTIME_DIR", "/run/user/1234")
    observed = []

    def run(argv, **kwargs):
        observed.append((argv, kwargs["env"]))
        assert "GITHUB_TOKEN" not in kwargs["env"]
        kwargs["stdout"].write(b"private fixture output")
        return subprocess.CompletedProcess(argv, 1 if len(observed) == 1 else 0)

    monkeypatch.setattr(plan.subprocess, "run", run)
    steps = plan.commands(job([{"type": "pytest", "group": "journal"},
                               {"type": "journal-invocation"}]), "/venv/python")
    result = plan.run_plan(steps, tmp_path, tmp_path / "results")
    assert result["status"] == "FAIL"
    assert result["phases"]["01-pytest-journal"]["rc"] == 1
    assert result["phases"]["02-journal-invocation"]["rc"] == 0
    assert observed[0][1]["XDG_RUNTIME_DIR"] != "/run/user/1234"
    assert observed[1][1]["XDG_RUNTIME_DIR"] == "/run/user/1234"
    assert all(argv[:2] == ["/usr/bin/timeout", "--kill-after=5s"] for argv, _ in observed)
    assert all(
        Path(tmp_path, "results", phase, "output.log").is_file() for phase in result["phases"]
    )
    assert b"private fixture output" not in Path(tmp_path, "results", "summary.json").read_bytes()


def test_archive_gui_has_fixed_runner_and_private_evidence(monkeypatch, tmp_path):
    steps = plan.commands(job([{"type": "archive-gui"}], timeout_s=365), "/venv/python")
    assert steps == [
        ("archive-gui", 360, ["/bin/bash", "tests/run_archive_gui.sh", "/venv/python"])
    ]

    def run(argv, **kwargs):
        assert kwargs["env"]["XGW_ROOT"] != "/"
        assert argv[-3:] == [
            "tests/run_archive_gui.sh", "/venv/python", str(tmp_path / "results/01-archive-gui"),
        ]
        return subprocess.CompletedProcess(argv, 1)

    monkeypatch.setattr(plan.subprocess, "run", run)
    result = plan.run_plan(steps, tmp_path, tmp_path / "results")
    assert result["status"] == "FAIL"
    assert result["phases"]["01-archive-gui"]["rc"] == 1
