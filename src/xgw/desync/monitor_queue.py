"""Summarize kernel queue depths and loss counters from monitor observations."""

from collections import Counter, defaultdict

from . import schema
from .monitor_policy import policy_label
from .monitor_probes import MAX_SAMPLE_GAP_SECONDS, matched_policy
from .worker import monitor_queue_sample


def queue_strategy(row: dict) -> str | None:
    """Return the effective queue profile from a confirmed active policy."""
    strategy = row.get("strategy")
    if (not isinstance(strategy, str) or row.get("state") != "active"
            or not matched_policy(row, row)):
        return None
    if row.get("mode") in ("selective", "standalone"):
        allowed = schema.SELECTED_PROFILES
    elif row.get("mode") == "off" and row.get("engine_mode") == "auto":
        allowed = schema.ENGINE_PROFILES
    else:
        return None
    return strategy if strategy in allowed else None


def _delivery_summary(counts: Counter) -> dict:
    assigned = counts["assigned_ids"]
    return {**counts, "loss_fraction": counts["failed_delivery"] / assigned if assigned else None}


def queue_losses(rows: list[dict]) -> dict:
    by_policy = defaultdict(Counter)
    delivery_by_policy = defaultdict(Counter)
    delivery_by_strategy = defaultdict(lambda: defaultdict(Counter))
    by_strategy = defaultdict(dict)
    peak_pending_by_policy: dict[str, int] = {}
    latest_at = -1
    previous_row = previous_sample = previous_strategy = None
    samples = 0
    for row in rows:
        at = row["at"]
        if at <= latest_at:
            previous_row = previous_sample = None
            continue
        latest_at = at
        label = policy_label(row)
        sample = (monitor_queue_sample(row.get("queue_loss_sample"), at)
                  if label and row.get("state") == "active" and matched_policy(row, row) else None)
        strategy = queue_strategy(row) if sample is not None else None
        strategy_stats = None
        if strategy is not None:
            strategy_stats = by_strategy[label].setdefault(strategy, Counter())
            strategy_stats["samples_with_counters"] += 1
        if sample is not None:
            samples += 1
            if "pending_packets" in sample:
                peak_pending_by_policy[label] = max(
                    peak_pending_by_policy.get(label, 0), sample["pending_packets"],
                )
                if strategy_stats is not None:
                    strategy_stats["peak_pending_packets"] = max(
                        strategy_stats["peak_pending_packets"], sample["pending_packets"],
                    )
        if (sample is not None and previous_sample is not None
                and at - previous_row["at"] <= MAX_SAMPLE_GAP_SECONDS
                and label == policy_label(previous_row) and matched_policy(previous_row, row)
                and (sample["epoch"], sample["series"]) ==
                (previous_sample["epoch"], previous_sample["series"])):
            seconds = sample["at"] - previous_sample["at"]
            overflow = sample["overflow"] - previous_sample["overflow"]
            netlink = sample["netlink"] - previous_sample["netlink"]
            if 0 < seconds <= MAX_SAMPLE_GAP_SECONDS and overflow >= 0 and netlink >= 0:
                loss = {"intervals": 1, "seconds": seconds,
                        "overflow_delta": overflow, "netlink_delta": netlink}
                by_policy[label].update(loss)
                if strategy_stats is not None and strategy == previous_strategy:
                    strategy_stats.update(loss)
                    if (previous_sample.get("pending_packets", 0) > 0
                            and sample.get("pending_packets") == 0):
                        # Bounds between observed depths, not packet delivery time.
                        strategy_stats["observed_drains"] += 1
                        strategy_stats["max_drain_sample_gap_s"] = max(
                            strategy_stats["max_drain_sample_gap_s"], seconds,
                        )
                if "packet_ids" in previous_sample and "packet_ids" in sample:
                    assigned = sample["packet_ids"] - previous_sample["packet_ids"]
                    # A delivery failure already has an ID. Queue overflow can occur earlier.
                    if assigned >= netlink:
                        delivery = {"intervals": 1, "seconds": seconds,
                                    "assigned_ids": assigned, "failed_delivery": netlink}
                        delivery_by_policy[label].update(delivery)
                        if strategy_stats is not None and strategy == previous_strategy:
                            delivery_by_strategy[label][strategy].update(delivery)
        previous_row, previous_sample, previous_strategy = row, sample, strategy
    result = {"samples_with_counters": samples,
              "by_policy": {label: dict(counts) for label, counts in by_policy.items()}}
    if by_strategy:
        result["by_strategy"] = {
            label: {strategy: dict(counts) for strategy, counts in strategies.items()}
            for label, strategies in by_strategy.items()
        }
    if peak_pending_by_policy:
        result["peak_pending_packets_by_policy"] = peak_pending_by_policy
    if delivery_by_policy:
        result["netlink_delivery_by_policy"] = {
            label: _delivery_summary(counts) for label, counts in delivery_by_policy.items()
        }
    if delivery_by_strategy:
        result["netlink_delivery_by_strategy"] = {
            label: {strategy: _delivery_summary(counts) for strategy, counts in strategies.items()}
            for label, strategies in delivery_by_strategy.items()
        }
    return result
