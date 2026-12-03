"""Use private marked-socket samples to classify one Selective HTTPS probe."""
from __future__ import annotations

from itertools import pairwise

from docs.helpers.cdn_tcp_observation import summarize
from docs.helpers.selective_media_evidence import number

BASELINE_SECONDS = 3


def correlate(rows, *, peers, pid, started, finished, tls_timeout):
    if (not peers or type(pid) is not int or pid <= 0 or not number(started)
            or not number(finished) or not 0 < finished - started <= 60):
        raise ValueError("invalid_scope")
    baseline = []
    observations = []
    for row in rows:
        left, right = row.get("socket_start_unix"), row.get("socket_unix")
        if not (number(left) and number(right) and left <= right):
            continue
        if started - BASELINE_SECONDS <= left <= right < started:
            baseline.append(row)
        elif started <= left <= right <= finished:
            observations.append((right, row))
    if not baseline:
        return {"state": "baseline_unobserved"}
    if any(row.get("state") != "read" for row in baseline) or any(
        row.get("state") != "read" for _, row in observations
    ):
        return {"state": "socket_stats_unavailable"}
    if not observations:
        return {"state": "socket_unobserved"}
    if any(first[0] >= last[0] for first, last in pairwise(observations)):
        return {"state": "uncomparable"}
    before = {"state": "read", "sockets": [sock for row in baseline for sock in row["sockets"]]}
    results = [
        summarize(before, observations, peer=peer, pid=pid, started=started, finished=finished,
                  tls_timeout=tls_timeout)
        for peer in sorted(peers)
    ]
    matches = [result for result in results if result["state"] != "socket_unobserved"]
    if len(matches) > 1:
        return {"state": "ambiguous"}
    return matches[0] if matches else {"state": "socket_unobserved"}
