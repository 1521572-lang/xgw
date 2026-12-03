"""Export one Selective HTTPS attempt from a private monitor journal."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from docs.helpers.selective_media_evidence import read_log
from xgw.desync.monitor_probes import matched_policy
from xgw.desync.monitor_recovery import valid_status_time
from xgw.watch.zapret2_control import transport_probes


def _attempt(row: dict, key: str, start: float, end: float) -> tuple | None:
    if (row.get("mode") != "selective" or row.get("config_key") != key
            or not matched_policy(row, row)):
        return None
    at, observed = row.get("at"), row.get("observed_at")
    if not valid_status_time(at, end) or not valid_status_time(observed, at):
        return None
    probes = transport_probes(row.get("probes"), now=observed)
    page, cdn = probes.get("page", {}), probes.get("cdn", {})
    started = page.get("started_at")
    if started is None or started < start:
        return None
    cdn_started = cdn.get("started_at")
    cdn_observed = cdn_started is not None and cdn_started >= started
    for fields in (page, cdn):
        fields.pop("started_at", None)
        fields.pop("page_kind", None)
    return started, at, page, cdn if cdn_observed else None


def summarize(rows: list[dict], key: str, start: float, end: float) -> dict:
    if not key or not 0 <= start < end or end - start > 300:
        raise ValueError("invalid_scope")
    attempts: dict[float, tuple] = {}
    for row in rows:
        attempt = _attempt(row, key, start, end)
        if attempt is None:
            continue
        stamp, at, page, cdn = attempt
        prior = attempts.get(stamp)
        if prior is None or at >= prior[0]:
            attempts[stamp] = at, page, cdn
    if len(attempts) != 1:
        return {"result": "AMBIGUOUS" if attempts else "NOT_OBSERVED", "attempts": len(attempts)}

    _, page, cdn = next(iter(attempts.values()))
    if (page["phase"], page["kind"]) == ("tls", "timeout"):
        result = "TLS_TIMEOUT" if page.get("tls_wait") and page["ok"] is False else "PARTIAL"
    else:
        result = "PAGE_PASS" if page["ok"] else "OTHER_FAILURE"
    return {"result": result, "attempts": 1, "page": page, "cdn": cdn}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("journal", type=Path)
    parser.add_argument("--key-file", required=True, type=Path)
    parser.add_argument("--start", required=True, type=float)
    parser.add_argument("--end", required=True, type=float)
    args = parser.parse_args()
    try:
        result = summarize(read_log(args.journal), args.key_file.read_text().strip(),
                           args.start, args.end)
    except (OSError, ValueError, RecursionError):
        print('{"result": "INVALID_INPUT"}')
        return 2
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
