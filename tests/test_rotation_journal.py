import json
import sys
from io import StringIO

import pytest

from docs.helpers import rotation_journal as check

INVOCATION = "a" * 32


def _row(message, **changes):
    return json.dumps({"_SYSTEMD_UNIT": "xgw.service", "_SYSTEMD_INVOCATION_ID": INVOCATION,
                       "__REALTIME_TIMESTAMP": "4000000", "MESSAGE": message, **changes})


def test_apply_sources_are_opt_in_scoped_and_do_not_expose_unknown_text():
    api = "применено через API без перезапуска"
    subscription = f"apply: обновление подписки: {api} (private)"
    rows = [
        _row(subscription), _row(subscription),
        _row("apply: изменение настроек: private"),
        _row("apply: private: " + api),
        _row("apply: профиль обхода: " + api),
        _row("apply: YouTube: выход для видео: " + api),
        _row("rotation: в работу — private"),
        _row(subscription, _SYSTEMD_INVOCATION_ID="b" * 32),
        _row(subscription, _SYSTEMD_UNIT="xgw-xray.service"),
        _row(subscription, __REALTIME_TIMESTAMP="5000000"),
    ]
    options = {"window": (4_000_000, 5_000_000), "include_related_changes": True}
    legacy = check.summarize(rows, INVOCATION, **options)
    result = check.summarize(rows, INVOCATION, include_apply_sources=True, **options)
    assert "private" not in json.dumps(result)
    assert result.pop("apply_sources") == {
        "subscription": {"api": 2}, "settings": {"unknown": 1}, "other": {"unknown": 1},
        "profile_apply": {"api": 1}, "youtube_route": {"api": 1},
    }
    assert result == legacy


def test_timeline_contains_only_classified_events_in_window():
    rows = [
        _row("rotation: в работу — private"),
        _row("apply: перестановка по рейтингу: применено через API без перезапуска (private)",
             __REALTIME_TIMESTAMP="4000001"),
        _row("rotation: замена участников: private", __REALTIME_TIMESTAMP="4000002"),
        _row("apply: private: ignored", __REALTIME_TIMESTAMP="4000003"),
        _row("private", __REALTIME_TIMESTAMP="4000004"),
        _row("apply: замена участника: private", _SYSTEMD_INVOCATION_ID="b" * 32),
        _row("rotation: замена участников: private", __REALTIME_TIMESTAMP="5000000"),
    ]
    options = {"window": (4_000_000, 5_000_000), "include_apply_sources": True}
    result = check.summarize(rows, INVOCATION, include_timeline=True, **options)
    assert "private" not in json.dumps(result) and INVOCATION not in json.dumps(result)
    assert result.pop("timeline") == [
        {"offset_us": 0, "event": "rating_rebalance_proposed"},
        {"offset_us": 1, "event": "apply", "source": "rating_rebalance_apply", "outcome": "api"},
        {"offset_us": 2, "event": "rotation_committed"},
        {"offset_us": 3, "event": "apply", "source": "other", "outcome": "unknown"},
    ]
    assert result == check.summarize(rows, INVOCATION, **options)


def test_failure_timeline_links_restart_sections_to_health_changes_without_details():
    required = check.PREPARE_WARNING + check.XRAY_RESTART_REQUIRED
    rows = [
        _row(required + ": секция dns, секция dns, private"),
        _row("2026-12-29 08:27:34,000 WARNING xgw.watch: DEGRADED: HEALTHY → DEGRADED: private",
             __REALTIME_TIMESTAMP="4000001"),
        _row(required + ": секция metrics, секция dns", __REALTIME_TIMESTAMP="4000002"),
        _row("HEALTHY: DEGRADED → HEALTHY: private", __REALTIME_TIMESTAMP="4999999"),
    ]
    result = check.summarize(rows, INVOCATION, window=(4_000_000, 5_000_000),
                             include_timeline=True, include_restart_sections=True)
    assert "private" not in json.dumps(result)
    assert result["failure_timeline"] == [
        {"offset_us": 0, "event": "generation_prepare_failed", "reason": "xray_restart_required",
         "sections": ["dns"], "unclassified_section": True},
        {"offset_us": 1, "event": "health_transition", "previous": "HEALTHY",
         "current": "DEGRADED"},
        {"offset_us": 2, "event": "generation_prepare_failed", "reason": "xray_restart_required",
         "sections": ["dns", "metrics"], "unclassified_section": False},
        {"offset_us": 999999, "event": "health_transition", "previous": "DEGRADED",
         "current": "HEALTHY"},
    ]
    assert result["xray_restart_required_sections"]["counts"]["dns"] == 2
    assert result["xray_restart_required_sections"]["unclassified_records"] == 1
    assert [row["offset_us"] for row in result["timeline"]] == [0, 2]


def test_failure_timeline_ignores_invalid_transitions_and_rows_outside_invocation():
    transition = "DEGRADED: HEALTHY → DEGRADED: private"
    rows = [
        _row("DEGRADED: private → DEGRADED: private"),
        _row("DEGRADED: HEALTHY → HEALTHY: private"),
        _row("DEGRADED: DEGRADED → DEGRADED: private"),
        _row("private: " + transition),
        _row(transition, _SYSTEMD_UNIT="xgw-xray.service"),
        _row(transition, _SYSTEMD_INVOCATION_ID="b" * 32),
        _row(transition, __REALTIME_TIMESTAMP="3999999"),
        _row(transition, __REALTIME_TIMESTAMP="5000000"),
        _row(transition, __REALTIME_TIMESTAMP="invalid"),
        _row(check.PREPARE_WARNING + "private"),
    ]
    result = check.summarize(rows, INVOCATION, window=(4_000_000, 5_000_000),
                             include_timeline=True, include_restart_sections=True)
    assert result["failure_timeline"] == [
        {"offset_us": 0, "event": "generation_prepare_failed", "reason": "other"},
    ]
    assert "private" not in json.dumps(result)


def test_failure_timeline_requires_both_options():
    rows = [_row("DEGRADED: HEALTHY → DEGRADED: private")]
    for options in ({"include_timeline": True}, {"include_restart_sections": True}):
        result = check.summarize(rows, INVOCATION, window=(4_000_000, 5_000_000), **options)
        assert "failure_timeline" not in result


def test_timeline_requires_fixed_window():
    with pytest.raises(ValueError, match="timeline requires a fixed window"):
        check.summarize([], INVOCATION, include_timeline=True)


def _assembly(event, seconds, **fields):
    return _row(check.EVENTS[event] + " private", __REALTIME_TIMESTAMP=str(seconds * 1_000_000),
                **fields)


def test_profile_history_counts_actions_without_private_text():
    rows = [
        _row("profile: «private» (hidden) не отвечает на профиле «A» — пробую «B»"),
        _row(
            "profile: «private» (hidden) не отвечает ни на одном профиле — "
            "возвращён «A», следующая попытка через 6 ч"
        ),
        _row("profile: «private» (hidden) отвечает на профиле «B» — он закреплён (был «A»)"),
        _row("profile: «private» (hidden) на профиле «A» не отвечает — возвращён «B»"),
        _row("fragment: «private» (hidden) отвечает и без дробления ClientHello — оно выключено"),
        _row("fragment: «private» (hidden) не отвечает и с дроблением ClientHello — оно выключено"),
        _row("fragment: «private» (hidden) в работе не отвечает — пробую «A»"),
        _row("profile: private"),
        _row("apply: профиль обхода: private"),
    ]
    result = check.summarize(rows, INVOCATION, window=(0, 5_000_000), include_profile_history=True)
    assert result["profile_history"]["notices"] == {
        "next_trial": 1, "exhausted": 1, "kept": 1, "failed_recheck": 1,
        "base_restored": 1, "fragment_return": 1, "member_failure": 1, "other": 1,
    }
    assert all(value not in json.dumps(result) for value in ("private", "hidden", INVOCATION))


def test_profile_history_respects_invocation_and_end_boundary():
    notice = "profile: «private» (hidden) не отвечает ни на одном профиле — возвращён «A»"
    rows = [_row(notice), _row(notice, _SYSTEMD_UNIT="other.service"),
            _row(notice, _SYSTEMD_INVOCATION_ID="b" * 32),
            _row(notice, __REALTIME_TIMESTAMP="5000000")]
    result = check.summarize(
        rows, INVOCATION, window=(4_000_000, 5_000_000), include_profile_history=True
    )
    assert result["profile_history"]["notices"] == {"exhausted": 1}


def test_profile_history_separates_closed_and_discarded_durations():
    rows = [_assembly("build_started", 1), _assembly("build_finished", 4),
            _assembly("build_started", 10), _assembly("build_discarded", 15),
            _assembly("build_started", 15), _assembly("build_finished", 20)]
    result = check.summarize(rows, INVOCATION, window=(0, 30_000_000), include_profile_history=True)
    activity = result["profile_history"]
    assert activity["durations"] == {
        "build_finished": {"count": 2, "total_us": 8_000_000,
                          "min_us": 3_000_000, "max_us": 5_000_000},
        "build_discarded": {"count": 1, "total_us": 5_000_000,
                          "min_us": 5_000_000, "max_us": 5_000_000},
    }
    assert activity["after_discard"] == {"count": 1, "max_gap_us": 0}


def test_profile_history_gap_buckets_include_exact_boundaries():
    rows = [_assembly("build_started", 1), _assembly("build_finished", 2),
            _assembly("build_started", 61), _assembly("build_finished", 62),
            _assembly("build_started", 122), _assembly("build_discarded", 123),
            _assembly("build_started", 423)]
    result = check.summarize(
        rows, INVOCATION, window=(0, 500_000_000), include_profile_history=True
    )
    assert result["profile_history"]["gap_buckets"] == {
        "under_60s": 1, "from_60_to_under_300s": 1, "at_least_300s": 1,
    }
    assert result["assembly_intervals"]["open_at_end"]
    assert result["profile_history"]["after_discard"]["max_gap_us"] == 300_000_000


def test_profile_history_does_not_infer_missing_boundaries_or_negative_time():
    rows = [_assembly("build_finished", 1), _assembly("build_started", 5),
            _assembly("build_discarded", 3), _assembly("build_started", 10)]
    result = check.summarize(rows, INVOCATION, window=(0, 11_000_000), include_profile_history=True)
    assert result["assembly_intervals"]["clock_regressions"] == 1
    assert result["assembly_intervals"]["unpaired_boundaries"] == 2
    assert result["assembly_intervals"]["gaps"] == 0
    assert all(row["count"] == 0 for row in result["profile_history"]["durations"].values())


def test_profile_history_keeps_legacy_output_separate():
    rows = [_assembly("build_started", 1), _assembly("build_finished", 5)]
    options = dict(window=(0, 10_000_000), include_assembly_intervals=True)
    regular = check.summarize(rows, INVOCATION, **options)
    extended = check.summarize(rows, INVOCATION, include_profile_history=True, **options)
    assert "profile_history" not in regular
    assert extended.pop("profile_history")["notices"] == {}
    assert extended == regular


def test_profile_history_requires_fixed_bounds():
    with pytest.raises(ValueError, match="fixed window"):
        check.summarize([], INVOCATION, include_profile_history=True)


def test_assembly_intervals_count_finished_sources_and_gaps():
    rows = [
        _assembly("build_started", 10),
        _row(
            "apply: профиль обхода: применено через API без перезапуска",
            __REALTIME_TIMESTAMP="12000000",
        ),
        _assembly("build_finished", 15),
        _assembly("build_started", 25),
        _assembly("build_discarded", 30),
        _assembly("build_started", 330),
        _assembly("build_finished", 335),
    ]
    options = {"window": (0, 360_000_000), "include_apply_sources": True}
    result = check.summarize(rows, INVOCATION, include_assembly_intervals=True, **options)
    assert result.pop("assembly_intervals") == {
        "finished_by_source": {"profile_apply": 1, "unknown": 1},
        "unpaired_boundaries": 0, "open_at_end": False, "ambiguous_applies": 0,
        "clock_regressions": 0, "gaps": 2, "gaps_at_least_300s": 1,
        "min_gap_us": 10_000_000, "max_gap_us": 300_000_000,
    }
    assert result == check.summarize(rows, INVOCATION, **options)
    assert "private" not in json.dumps(result)


def test_assembly_intervals_ignore_other_invocations_and_boundaries():
    rows = [
        _assembly("build_started", 9),
        _assembly("build_finished", 10),
        _assembly("build_started", 20, _SYSTEMD_INVOCATION_ID="b" * 32),
        _assembly("build_started", 30),
        _assembly("build_finished", 40),
    ]
    result = check.summarize(rows, INVOCATION, window=(10_000_000, 40_000_000),
                             include_assembly_intervals=True)
    intervals = result["assembly_intervals"]
    assert intervals["open_at_end"] and intervals["unpaired_boundaries"] == 1
    assert intervals["gaps"] == 0 and intervals["max_gap_us"] is None
    assert intervals["finished_by_source"] == {}


def test_assembly_intervals_do_not_guess_source_when_multiple_applies():
    rows = [
        _assembly("build_started", 1),
        _row("apply: профиль обхода: private", __REALTIME_TIMESTAMP="2000000"),
        _row("apply: private", __REALTIME_TIMESTAMP="3000000"),
        _assembly("build_finished", 4),
    ]
    result = check.summarize(rows, INVOCATION, window=(0, 5_000_000),
                             include_assembly_intervals=True)
    assert result["assembly_intervals"]["finished_by_source"] == {"ambiguous": 1}
    assert result["assembly_intervals"]["ambiguous_applies"] == 1
    assert "private" not in json.dumps(result)


def test_assembly_intervals_break_on_clock_regression_and_missing_finish():
    rows = [_assembly("build_started", 1), _assembly("build_finished", 10),
            _assembly("build_started", 2), _assembly("build_started", 12),
            _assembly("build_finished", 13)]
    result = check.summarize(rows, INVOCATION, window=(0, 20_000_000),
                             include_assembly_intervals=True)
    intervals = result["assembly_intervals"]
    assert intervals["clock_regressions"] == intervals["unpaired_boundaries"] == 1
    assert intervals["gaps"] == 0 and intervals["min_gap_us"] is None


def test_assembly_intervals_require_bounds():
    with pytest.raises(ValueError, match="fixed window"):
        check.summarize([], INVOCATION, include_assembly_intervals=True)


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


def test_related_changes_separate_proposals_outcomes_and_failure_driven_rotation():
    rating = "apply: перестановка по рейтингу: "
    profile = "apply: профиль обхода: "
    api = "применено через API без перезапуска"
    proposal = "rotation: в работу — «private winner» вместо «private previous»"
    rows = [
        _row(proposal),
        _row(proposal),  # A proposal need not result in a separate apply.
        _row(rating + api + ": private route detail"),
        _row(rating + "изменений нет"),
        _row(profile + "конфиг отклонён, Xray работает на прежнем (private error)"),
        _row(profile + api + " private unknown outcome"),
        *[_row(profile + api) for _ in range(12)],
        _row("rotation: замена участников: private"),
        _row("apply: замена участника: " + api),
        _row("provider included: " + profile + api),
        _row(rating + api, _SYSTEMD_UNIT="xgw-xray.service"),
        _row(rating + api, _SYSTEMD_INVOCATION_ID="b" * 32),
        _row(profile + api, __REALTIME_TIMESTAMP="7000000"),
        _row(profile + api, __REALTIME_TIMESTAMP=None),
    ]
    opts = {"window": (4_000_000, 7_000_000), "include_event_ages": True}
    old = check.summarize(rows, INVOCATION, **opts)
    result = check.summarize(rows, INVOCATION, include_related_changes=True, **opts)
    assert "private" not in json.dumps(result) and INVOCATION not in json.dumps(result)
    related = result.pop("related_changes")
    assert result == old
    assert result["events"]["rotation_committed"] == result["rotation_apply"]["api"] == 1
    assert result["last_recognized_event"] == "rotation_apply_api"
    assert related["rating_rebalance_proposals"] == 2
    assert {key: count for key, count in related["rating_rebalance_apply"].items() if count} == {
        "api": 1, "unchanged": 1,
    }
    assert {key: count for key, count in related["profile_apply"].items() if count} == {
        "api": 12, "rejected": 1, "unknown": 1,
    }


@pytest.mark.parametrize("enabled", [False, True])
def test_journal_cli_related_changes_opt_in(monkeypatch, capsys, enabled):
    argv = ["rotation_journal", "--invocation", INVOCATION]
    if enabled:
        argv.append("--include-related-changes")
    monkeypatch.setattr(sys, "argv", argv)
    monkeypatch.setattr(sys, "stdin", StringIO(_row("apply: профиль обхода: изменений нет")))
    assert check.main() == 0
    result = json.loads(capsys.readouterr().out)
    if enabled:
        assert result["related_changes"]["profile_apply"]["unchanged"] == 1
    else:
        assert "related_changes" not in result


def _preparation_rows(*messages):
    rows = [_row(message, __REALTIME_TIMESTAMP=str(4_000_000 + i))
            for i, message in enumerate(messages)]
    return check.summarize(rows, INVOCATION, window=(4_000_000, 5_000_000),
                           include_preparation_history=True, include_timeline=True,
                           include_restart_sections=True)


def test_preparation_history_pairs_terminal_reason_instead_of_rating_proposal():
    result = _preparation_rows(
        "rotation: в работу — private",
        check.EVENTS["build_started"],
        check.PREPARE_WARNING + check.XRAY_RESTART_REQUIRED + ": секция dns",
        "config: профиль обхода: " + check.PREPARE_ABORT,
        check.EVENTS["build_started"],
        check.PREPARE_WARNING + check.XRAY_RESTART_REQUIRED + ": секция dns",
        "config: перестановка по рейтингу: " + check.PREPARE_ABORT,
    )
    assert result["preparation_history"] == {
        "status": "OBSERVED", "by_source": {"profile_apply": 1, "rating_rebalance_apply": 1},
        "attempts": [
            {"start_us": 1, "failed_us": 2, "terminal_us": 3, "source": "profile_apply",
             "outcome": "aborted"},
            {"start_us": 4, "failed_us": 5, "terminal_us": 6, "source": "rating_rebalance_apply",
             "outcome": "aborted"},
        ],
    }
    assert "private" not in json.dumps(result)
    assert result["generation_prepare_failures"]["xray_restart_required"] == 2


def test_preparation_history_rejects_unknown_labels_and_missing_boundaries():
    warning = check.PREPARE_WARNING + "private"
    started = check.EVENTS["build_started"]
    abort = "config: замена участника: " + check.PREPARE_ABORT
    result = _preparation_rows(
        warning, abort, started, warning, "config: private: " + check.PREPARE_ABORT,
        started, warning, started, abort, started, warning,
    )
    history = result["preparation_history"]
    assert not history["by_source"]
    assert [item["outcome"] for item in history["attempts"]] == ["unconfirmed"] * 4
    assert [item["terminal_us"] for item in history["attempts"]] == [None, 4, None, None]
    assert "private" not in json.dumps(result)


def test_preparation_history_keeps_discarded_and_finished_builds_distinct():
    warning = check.PREPARE_WARNING + "private"
    started = check.EVENTS["build_started"]
    result = _preparation_rows(
        started, warning, check.EVENTS["build_discarded"], started, warning,
        "apply: замена участника: применено через API без перезапуска",
        check.EVENTS["build_finished"],
    )
    history = result["preparation_history"]
    assert [item["outcome"] for item in history["attempts"]] == ["discarded", "finished"]
    assert history["by_source"] == {}
    assert result["rotation_apply"]["api"] == 1


def test_preparation_history_does_not_assign_overlapping_failures_or_mixed_outcomes():
    warning = check.PREPARE_WARNING + "private"
    started = check.EVENTS["build_started"]
    abort = "config: замена участника: " + check.PREPARE_ABORT
    history = _preparation_rows(
        started, warning, warning, abort, started, warning, "apply: private", abort,
    )["preparation_history"]
    assert not history["by_source"]
    assert [item["source"] for item in history["attempts"]] == [None, None, None]


def test_preparation_history_rejects_regressing_clock():
    rows = [_row(check.EVENTS["build_started"], __REALTIME_TIMESTAMP="4000001"),
            _row(check.PREPARE_WARNING + "private")]
    result = check.summarize(rows, INVOCATION, window=(4_000_000, 5_000_000),
                             include_preparation_history=True)
    assert result["preparation_history"] == {
        "status": "CLOCK_REGRESSION", "attempts": [], "by_source": {},
    }


def test_preparation_history_is_opt_in_and_requires_a_window():
    rows = [
        _row("config: замена участника: " + check.PREPARE_ABORT),
        _row("config: профиль обхода: " + check.PREPARE_ABORT, __REALTIME_TIMESTAMP="4000001"),
    ]
    with pytest.raises(ValueError):
        check.summarize(rows, INVOCATION, include_preparation_history=True)
    options = {"window": (0, 5_000_000), "include_timeline": True}
    result = check.summarize(rows, INVOCATION, **options)
    assert "preparation_history" not in result
    assert result["timeline"] == [{"offset_us": 4_000_000, "event": "rotation_build_error"}]
    extended = check.summarize(rows, INVOCATION, include_preparation_history=True, **options)
    assert extended["timeline"] == [
        {"offset_us": 4_000_000, "event": "preparation_aborted", "source": "rotation"},
        {"offset_us": 4_000_001, "event": "preparation_aborted", "source": "profile_apply"},
    ]
    assert extended["preparation_history"]["attempts"] == []
    assert result["events"] == extended["events"]
    assert result["events"]["rotation_build_error"] == 1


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


def test_window_counts_only_timestamped_records_inside_its_bounds():
    failed = check.PREPARE_WARNING + "смена поколения потребовала бы перезапуска Xray"
    rotation = "rotation: замена участников: private"
    rows = [
        _row(rotation, __REALTIME_TIMESTAMP="3999999"),
        _row(failed, __REALTIME_TIMESTAMP="4000000"),
        _row(rotation, __REALTIME_TIMESTAMP="6999999"),
        _row(failed, __REALTIME_TIMESTAMP="7000000"),
        _row(rotation, __REALTIME_TIMESTAMP=None),
        _row(rotation, _SYSTEMD_INVOCATION_ID="b" * 32, __REALTIME_TIMESTAMP=None),
    ]
    result = check.summarize(rows, INVOCATION, window=(4_000_000, 7_000_000))
    assert result["records"] == result["timestamped_records"] == 2
    assert result["events"]["rotation_committed"] == 1
    assert result["generation_prepare_failures"]["xray_restart_required"] == 1
    assert result["window"] == {
        "duration_s": 3, "outside_records": 2, "records_without_timestamp": 1,
    }
    assert "private" not in json.dumps(result)

    legacy = check.summarize(rows, INVOCATION)
    assert "window" not in legacy and legacy["records"] == 5
    assert legacy["events"]["rotation_committed"] == 3


def test_cli_accepts_a_fixed_window_and_preserves_no_records_exit(monkeypatch, capsys):
    args = ["rotation_journal", "--invocation", INVOCATION,
            "--window-seconds", "3", "--end-unix", "7"]
    monkeypatch.setattr(sys, "argv", args)
    monkeypatch.setattr(sys, "stdin", StringIO(_row("rotation: замена участников: private")))
    assert check.main() == 0
    assert json.loads(capsys.readouterr().out)["records"] == 1

    monkeypatch.setattr(sys, "stdin", StringIO(_row(
        "rotation: замена участников: private", __REALTIME_TIMESTAMP="7000000",
    )))
    assert check.main() == 2
    result = json.loads(capsys.readouterr().out)
    assert result["records"] == 0 and result["window"]["outside_records"] == 1

    monkeypatch.setattr(sys, "argv", args[:-2])
    with pytest.raises(SystemExit) as error:
        check.main()
    assert error.value.code == 2


def test_cli_distinguishes_empty_current_journal(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["rotation_journal", "--invocation", INVOCATION])
    monkeypatch.setattr(sys, "stdin", StringIO(""))
    assert check.main() == 2
    assert json.loads(capsys.readouterr().out)["records"] == 0

    monkeypatch.setattr(sys, "argv", ["rotation_journal", "--invocation", "0" * 32])
    with pytest.raises(SystemExit) as error:
        check.main()
    assert error.value.code == 2


BOOT = "c" * 32


def _rotation_error(stamp, *, boot=BOOT, **changes):
    return _row("config: замена участника: private details", _BOOT_ID=boot,
                __MONOTONIC_TIMESTAMP=stamp, **changes)


def test_spacing_uses_monotonic_time_for_matching_rotation_errors():
    rows = [
        _rotation_error("1000000", __REALTIME_TIMESTAMP="6000000"),
        _row(check.PREPARE_WARNING + "private"),
        _rotation_error("60999999", __REALTIME_TIMESTAMP="4500000"),
        _rotation_error("80000000", _SYSTEMD_UNIT="xgw-xray.service"),
        _rotation_error("90000000", _SYSTEMD_INVOCATION_ID="b" * 32),
        _rotation_error("120999999", __REALTIME_TIMESTAMP="5000000"),
        _rotation_error("180999999", __REALTIME_TIMESTAMP="7000000"),
    ]
    options = {"window": (4_000_000, 7_000_000)}
    legacy = check.summarize(rows, INVOCATION, **options)
    result = check.summarize(rows, INVOCATION, include_spacing=True, **options)
    assert result.pop("rotation_build_error_spacing") == {
        "comparable_gaps": 2, "under_60_seconds": 1, "missing_clock": 0,
        "clock_regressions": 0, "boot_changes": 0, "min_gap_us": 59_999_999,
        "max_gap_us": 60_000_000,
    }
    assert result == legacy


def test_spacing_breaks_on_missing_clocks_different_boots_and_reordered_records():
    rows = [
        _rotation_error("12000000"),
        _rotation_error([]),
        _rotation_error("15000000"),
        _rotation_error("100", boot="d" * 32),
        _rotation_error("50", boot="d" * 32),
        _rotation_error("60", boot="d" * 32),
        _rotation_error("70", boot="d" * 32),
        _rotation_error("80", boot=["d" * 32]),
        _rotation_error("90", boot="d" * 32),
    ]
    result = check.summarize(rows, INVOCATION, include_spacing=True)
    assert result["events"]["rotation_build_error"] == 9
    assert result["rotation_build_error_spacing"] == {
        "comparable_gaps": 1, "under_60_seconds": 1, "missing_clock": 2,
        "clock_regressions": 1, "boot_changes": 1, "min_gap_us": 10, "max_gap_us": 10,
    }
    serialized = json.dumps(result)
    assert all(value not in serialized for value in (BOOT, "d" * 32, "private"))


@pytest.mark.parametrize("data, expected_exit", [("", 2), (_rotation_error("10"), 0)])
def test_spacing_cli_reports_unavailable_bounds(monkeypatch, capsys, data, expected_exit):
    monkeypatch.setattr(
        sys, "argv", ["rotation_journal", "--invocation", INVOCATION, "--include-spacing"],
    )
    monkeypatch.setattr(sys, "stdin", StringIO(data))
    assert check.main() == expected_exit
    output = json.loads(capsys.readouterr().out)["rotation_build_error_spacing"]
    assert output["min_gap_us"] is None and output["max_gap_us"] is None
    assert not any(output[key] for key in ("comparable_gaps", "under_60_seconds", "missing_clock"))


def test_event_ages_use_latest_observed_time_and_preserve_counts():
    committed = "rotation: замена участников: private"
    failed = check.PREPARE_WARNING + "смена поколения потребовала бы перезапуска Xray"
    rows = [
        _row(committed, __REALTIME_TIMESTAMP="6999998"),
        _row(committed, __REALTIME_TIMESTAMP="4400000"),
        _row(committed, __REALTIME_TIMESTAMP="6999999", _SYSTEMD_UNIT="xgw-xray.service"),
        _row(committed, __REALTIME_TIMESTAMP="6999999", _SYSTEMD_INVOCATION_ID="b" * 32),
        _row(committed, __REALTIME_TIMESTAMP="7000000"),
        _row(failed, __REALTIME_TIMESTAMP="6500000"),
        _row(failed, __REALTIME_TIMESTAMP=None),
        _row(check.PREPARE_WARNING + "private", __REALTIME_TIMESTAMP="6700000"),
        _row("private", __REALTIME_TIMESTAMP="6999999"),
        _row("сборка конфига начата — private", __REALTIME_TIMESTAMP="4000000"),
        _row("шаг watchdog завершился ошибкой", __REALTIME_TIMESTAMP="3999999"),
    ]
    options = {"window": (4_000_000, 7_000_000), "include_spacing": True}
    legacy = check.summarize(rows, INVOCATION, **options)
    result = check.summarize(rows, INVOCATION, include_event_ages=True, **options)
    assert "private" not in json.dumps(result) and INVOCATION not in json.dumps(result)
    assert result.pop("last_event_age_us") == dict.fromkeys(check.EVENTS) | {
        "build_started": 3_000_000, "generation_prepare_failed": 300_000,
        "rotation_committed": 2, "xray_restart_required": 500_000,
    }
    assert result["window"].pop("newest_record_age_us") == 1
    assert result["window"].pop("oldest_record_age_us") == 3_000_000
    assert result == legacy


def test_event_ages_are_unknown_for_an_empty_window(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", [
        "rotation_journal", "--invocation", INVOCATION,
        "--window-seconds", "3", "--end-unix", "7", "--include-event-ages",
    ])
    monkeypatch.setattr(sys, "stdin", StringIO(""))
    assert check.main() == 2
    output = json.loads(capsys.readouterr().out)
    assert output["last_event_age_us"] == dict.fromkeys((*check.EVENTS, "xray_restart_required"))
    assert output["window"]["newest_record_age_us"] is None
    assert output["window"]["oldest_record_age_us"] is None


def test_event_ages_require_an_explicit_window(monkeypatch, capsys):
    monkeypatch.setattr(
        sys, "argv", ["rotation_journal", "--invocation", INVOCATION, "--include-event-ages"],
    )
    with pytest.raises(SystemExit) as error:
        check.main()
    assert error.value.code == 2
    message = "--include-event-ages requires --window-seconds and --end-unix"
    assert message in capsys.readouterr().err
    with pytest.raises(ValueError, match="event ages require a fixed window"):
        check.summarize([], INVOCATION, include_event_ages=True)


def test_restart_sections_count_only_known_labels_once_per_observed_record():
    required = check.PREPARE_WARNING + check.XRAY_RESTART_REQUIRED
    rows = [
        _row(required + ": секция metrics, основные inbounds, секция metrics"),
        _row(required + ": основные outbounds, private value, private second value, секция dns"),
        _row(required + ": секция policy, private value", __REALTIME_TIMESTAMP="7000000"),
        _row(required + ": секция api", _SYSTEMD_UNIT="xgw-xray.service"),
        _row(required + ": секция stats", _SYSTEMD_INVOCATION_ID="b" * 32),
        _row(check.PREPARE_WARNING + "private: секция log"),
    ]
    options = {"window": (4_000_000, 7_000_000), "include_event_ages": True}
    result = check.summarize(rows, INVOCATION, include_restart_sections=True, **options)
    assert "private" not in json.dumps(result) and INVOCATION not in json.dumps(result)
    sections = result.pop("xray_restart_required_sections")
    assert result == check.summarize(rows, INVOCATION, **options)
    assert result["generation_prepare_failures"]["xray_restart_required"] == 2
    assert {name: count for name, count in sections["counts"].items() if count} == {
        "metrics": 1, "inbounds": 1, "outbounds": 1, "dns": 1,
    }
    assert sections["unclassified_records"] == 1


def test_restart_sections_count_missing_or_invalid_suffix_without_copying_it():
    required = check.PREPARE_WARNING + check.XRAY_RESTART_REQUIRED
    result = check.summarize([
        _row(required),
        _row(required + ": "),
        _row(required + " private value: секция metrics"),
    ], INVOCATION, include_restart_sections=True)
    sections = result["xray_restart_required_sections"]
    assert sections["unclassified_records"] == 3
    assert not any(sections["counts"].values())
    assert "private" not in json.dumps(result)


def test_restart_sections_cli_keeps_empty_exit_and_zero_counts(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", [
        "rotation_journal", "--invocation", INVOCATION, "--include-restart-sections",
    ])
    monkeypatch.setattr(sys, "stdin", StringIO(""))
    assert check.main() == 2
    sections = json.loads(capsys.readouterr().out)["xray_restart_required_sections"]
    assert sections["unclassified_records"] == 0
    assert not any(sections["counts"].values())
