import json
import sys

from docs.helpers import xray_restart_sections as check
from xgw.config import load
from xgw.paths import Paths


def _runtime(tmp_path, monkeypatch):
    paths = Paths(tmp_path)
    paths.xray_config_dir.mkdir(parents=True)
    paths.config_file.write_text("", encoding="utf-8")
    monkeypatch.setattr(check.engine, "containers_tun", lambda _cfg: False)
    return paths


def test_projection_reports_only_fixed_changes_and_observatory_field_names(
        tmp_path, monkeypatch, capsys):
    paths = _runtime(tmp_path, monkeypatch)
    applied = check._project(paths, load(paths.config_file)[0])
    applied["burstObservatory"]["pingConfig"]["destination"] = "https://private.example/probe"
    applied["policy"]["levels"]["0"]["connIdle"] += 1
    applied["dns"]["hosts"]["private.example"] = ["192.0.2.42"]
    applied["outbounds"].append({"tag": "private-custom-chain", "protocol": "freedom"})
    paths.xray_config_file.write_text(json.dumps(applied), encoding="utf-8")
    before = paths.xray_config_file.read_bytes()
    monkeypatch.setattr(sys, "argv", ["xray_restart_sections", "--root", str(tmp_path)])
    assert check.main() == 0
    output = capsys.readouterr().out
    assert json.loads(output) == {
        "restart_reasons": ["секция policy", "секция burstObservatory"],
        "observatory_fields": ["destination"],
    }
    assert "private" not in output and paths.xray_config_file.read_bytes() == before


def test_projection_matches_unchanged_sections(tmp_path, monkeypatch):
    paths = _runtime(tmp_path, monkeypatch)
    projected = check._project(paths, load(paths.config_file)[0])
    paths.xray_config_file.write_text(json.dumps(projected), encoding="utf-8")
    assert check.compare(paths) == {"restart_reasons": [], "observatory_fields": []}


def test_projection_stops_if_applied_configuration_changes(tmp_path, monkeypatch, capsys):
    paths = _runtime(tmp_path, monkeypatch)
    project = check._project
    cfg, _warnings = load(paths.config_file)
    paths.xray_config_file.write_text(json.dumps(project(paths, cfg)), encoding="utf-8")

    def replace_applied(paths, cfg):
        paths.xray_config_file.write_text("{}", encoding="utf-8")
        return project(paths, cfg)

    monkeypatch.setattr(check, "_project", replace_applied)
    monkeypatch.setattr(sys, "argv", ["xray_restart_sections", "--root", str(tmp_path)])
    assert check.main() == 2
    result = capsys.readouterr()
    assert not result.out and result.err.strip() == "INPUTS_CHANGED"
