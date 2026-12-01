"""Контракты выбора активного выхода FreePool без состояния демона."""

import pytest

from xgw.freepool.selection import ExitChoice, choose_exit
from xgw.watch.speed import Candidate

FIRST = Candidate("first", "a", mbps=100, delay_ms=20, country="NL")
SAME_COUNTRY = Candidate("same", "b", mbps=80, delay_ms=30, country="NL")
FASTER = Candidate("fast", "c", mbps=125, delay_ms=10, country="DE")
UNKNOWN = Candidate("unknown", "d", delay_ms=5, country="SE")
BELOW_GAIN = Candidate("below", "e", mbps=124, delay_ms=8, country="NL")


@pytest.mark.parametrize(("candidates", "wanted", "basis", "held_s", "expected"), [
    ([], "", "speed", 0, ExitChoice("", "")),
    ([FASTER], FIRST.tag, "delay", 0, ExitChoice(FIRST.tag, "manual")),
    ([FASTER, SAME_COUNTRY], "", "speed", 0, ExitChoice(SAME_COUNTRY.tag, "speed")),
    ([FASTER, UNKNOWN], "", "speed", 0, ExitChoice(FASTER.tag, "delay")),
    ([FIRST, FASTER], "", "speed", 59, ExitChoice(FIRST.tag, "speed")),
    ([FIRST, FASTER], "", "speed", 60, ExitChoice(FASTER.tag, "speed", FIRST)),
    ([FIRST, BELOW_GAIN], "", "speed", 60, ExitChoice(FIRST.tag, "speed")),
    ([FIRST, FASTER, UNKNOWN], "", "delay", 0, ExitChoice(FASTER.tag, "delay", FIRST)),
    ([FIRST, SAME_COUNTRY], "", "delay", 0, ExitChoice(FIRST.tag, "speed")),
    ([FIRST, UNKNOWN], "", "delay", 60, ExitChoice(FIRST.tag, "delay")),
], ids=[
    "empty", "manual_survives_filter", "same_country", "fallback_with_pending",
    "hold_before_deadline", "replace_at_deadline", "below_gain", "provisional_replacement",
    "measurements_complete", "measurements_pending",
])
def test_choose_freepool_exit(candidates, wanted, basis, held_s, expected):
    assert choose_exit(
        candidates, wanted=wanted, previous=FIRST.tag, previous_country=FIRST.country,
        basis=basis, held_s=held_s, hold_s=60.0, gain_pct=25,
    ) == expected
