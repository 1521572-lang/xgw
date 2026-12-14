import json
import sys
from io import StringIO

import pytest

from docs.helpers import rotation_journal as check

INVOCATION = "a" * 32


def _row(message, **changes):
    return json.dumps({"_SYSTEMD_UNIT": "xgw.service", "_SYSTEMD_INVOCATION_ID": INVOCATION,
                       "__REALTIME_TIMESTAMP": "4000000", "MESSAGE": message, **changes})


def test_counts_only_current_assembly_and_rotation_without_copying_messages():
    rows = [
        _row("<6>2026-12-14 08:00:00,000 INFO xgw.daemon: сборка конфига начата — private"),
        _row("устаревшая сборка конфига отброшена без применения"),
        _row("конфиг собран в фоне за 3.0 с, применён в шаге за 1.0 с"),
        _row("подготовка поколения sing-box не выполнена: private"),
        _row("config: замена участника: private"),
        _row("apply: замена участника: нужен перезапуск Xray — отложен (private)"),
        _row("apply: обновление подписок: применено через API без перезапуска"),
        _row("apply: замена участника: применено через API без перезапуска: private"),
        _row("rotation: замена участников: private", __REALTIME_TIMESTAMP="6500000"),
        _row("rotation: замена участников: wrong run", _SYSTEMD_INVOCATION_ID="b" * 32),
        _row("rotation: замена участников: wrong unit", _SYSTEMD_UNIT="xgw-xray.service"),
        "broken json",
    ]
    result = check.summarize(rows, INVOCATION)
    assert result["records"] == result["timestamped_records"] == 9
    assert result["invalid_json"] == 1 and result["record_span_s"] == 2.5
    assert all(result["events"][kind] == 1 for kind in (
        "build_started", "build_discarded", "build_finished", "generation_prepare_failed",
        "rotation_build_error", "rotation_committed",
    ))
    assert result["rotation_apply"]["api"] == result["rotation_apply"]["restart_deferred"] == 1
    assert sum(result["rotation_apply"].values()) == 2
    assert result["last_recognized_event"] == "rotation_committed"
    assert "private" not in json.dumps(result) and INVOCATION not in json.dumps(result)


def test_ignores_nested_status_words_and_reports_no_observed_span():
    rows = [
        _row("provider included: rotation: замена участников: private", __REALTIME_TIMESTAMP=[]),
        _row("apply: замена участника: применено через API без перезапуска fake",
             __REALTIME_TIMESTAMP="x"),
    ]
    result = check.summarize(rows, INVOCATION)
    assert result["records"] == 2 and result["timestamped_records"] == 0
    assert result["record_span_s"] is None and result["last_recognized_event"] is None
    assert not any(result["rotation_apply"].values())


def test_prepare_failures_report_fixed_categories_without_details():
    rows = [
        _row(check.PREPARE_WARNING + "новое поколение не прошло настоящий запрос через мост: "
             "sing-box не готов"),
        _row(check.PREPARE_WARNING + "новое поколение не прошло настоящий запрос через мост "
             "(private host and port)"),
        _row(check.PREPARE_WARNING + "новый sing-box не прошёл check"),
        _row(check.PREPARE_WARNING + "private error text"),
    ]
    result = check.summarize(rows, INVOCATION)
    failures = result["generation_prepare_failures"]
    assert {key: value for key, value in failures.items() if value} == {
        "core_unready": 1, "bridge_probe_failed": 1, "config_check_failed": 1, "other": 1,
    }
    assert sum(failures.values()) == result["events"]["generation_prepare_failed"]
    assert "private" not in json.dumps(result)


def test_cli_distinguishes_empty_current_journal(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["rotation_journal", "--invocation", INVOCATION])
    monkeypatch.setattr(sys, "stdin", StringIO(""))
    assert check.main() == 2
    assert json.loads(capsys.readouterr().out)["records"] == 0

    monkeypatch.setattr(sys, "argv", ["rotation_journal", "--invocation", "0" * 32])
    with pytest.raises(SystemExit) as error:
        check.main()
    assert error.value.code == 2
