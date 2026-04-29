"""Latency monitoring utility — tracks per-tool and per-node execution times."""

import time
import structlog
from contextlib import asynccontextmanager

logger = structlog.get_logger()

_latency_log: list[dict] = []


class LatencyTracker:
    """Context manager for tracking operation latency."""

    def __init__(self, operation: str, node: str = ""):
        self.operation = operation
        self.node = node
        self.start: float = 0
        self.elapsed_ms: float = 0

    def __enter__(self):
        self.start = time.perf_counter()
        return self

    def __exit__(self, *args):
        self.elapsed_ms = (time.perf_counter() - self.start) * 1000

        _latency_log.append({
            "operation": self.operation,
            "node": self.node,
            "latency_ms": round(self.elapsed_ms, 1),
            "timestamp": time.time(),
        })

        if len(_latency_log) > 200:
            _latency_log.pop(0)

        logger.info(
            "latency_tracked",
            operation=self.operation,
            node=self.node,
            latency_ms=round(self.elapsed_ms, 1),
        )


def get_latency_stats() -> dict:
    """Return aggregated latency statistics."""
    if not _latency_log:
        return {"avg_ms": 0, "operations": {}}

    by_operation: dict[str, list[float]] = {}
    for entry in _latency_log:
        op = entry["operation"]
        by_operation.setdefault(op, []).append(entry["latency_ms"])

    stats = {}
    for op, latencies in by_operation.items():
        stats[op] = {
            "avg_ms": round(sum(latencies) / len(latencies), 1),
            "min_ms": round(min(latencies), 1),
            "max_ms": round(max(latencies), 1),
            "count": len(latencies),
        }

    all_latencies = [e["latency_ms"] for e in _latency_log]

    return {
        "avg_ms": round(sum(all_latencies) / len(all_latencies), 1) if all_latencies else 0,
        "operations": stats,
        "total_tracked": len(_latency_log),
    }
