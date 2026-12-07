import importlib.util
from pathlib import Path

import pytest

SPEC = importlib.util.spec_from_file_location(
    "m4a_cake_bench", Path(__file__).resolve().parents[1] / "docs/helpers/m4a_cake_bench.py",
)
bench = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(bench)


def test_calibration_selects_the_first_stable_profile(monkeypatch):
    readings = iter([23.65, 26.42, 23.92, 18.7, 19.3, 19.0])
    configured = []
    monkeypatch.setattr(bench, "traffic", lambda _ns: {"receive_mbps": next(readings)})
    monkeypatch.setattr(bench, "set_bottleneck", lambda _ns, rate: configured.append(rate))

    rate, measured, attempts = bench.calibrate("client", "router")

    assert configured == [40, 20]
    assert rate == 20 and measured == 19.0
    assert [attempt["stable"] for attempt in attempts] == [False, True]


def test_calibration_rejects_all_unstable_profiles(monkeypatch):
    readings = iter([31, 39, 38, 16, 20, 18, 8, 10, 9])
    configured = []
    monkeypatch.setattr(bench, "traffic", lambda _ns: {"receive_mbps": next(readings)})
    monkeypatch.setattr(bench, "set_bottleneck", lambda _ns, rate: configured.append(rate))

    with pytest.raises(RuntimeError, match="No stable synthetic WAN profile"):
        bench.calibrate("client", "router")

    assert configured == [40, 20, 10]
