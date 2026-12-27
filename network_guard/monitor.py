"""Scheduled, local-only health monitoring."""

from __future__ import annotations

import time

from . import center, diagnostics


def check(load_threshold: float, memory_threshold: float) -> int:
    snapshot = diagnostics.collect()
    alerts: list[str] = []
    if snapshot.load[0] > load_threshold:
        alerts.append(f"load {snapshot.load[0]:.2f} > {load_threshold:.2f}")
    if snapshot.memory_used_percent is not None and snapshot.memory_used_percent > memory_threshold:
        alerts.append(f"memory {snapshot.memory_used_percent:.1f}% > {memory_threshold:.1f}%")
    event = {
        "type": "monitor",
        "load": snapshot.load,
        "memory_used_percent": snapshot.memory_used_percent,
        "alerts": alerts,
    }
    center.record(event)
    if alerts:
        print("ALERT: " + "; ".join(alerts))
        return 1
    print(f"OK: load={snapshot.load[0]:.2f}, memory={snapshot.memory_used_percent}%")
    return 0


def run(interval: float, load_threshold: float, memory_threshold: float, once: bool) -> int:
    try:
        while True:
            code = check(load_threshold, memory_threshold)
            if once:
                return code
            time.sleep(max(1.0, interval))
    except KeyboardInterrupt:
        print("\nMonitor stopped.")
        return 0
