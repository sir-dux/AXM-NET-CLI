"""Local system diagnostics using bounded, read-only probes."""

from __future__ import annotations

import json
import os
import platform
from dataclasses import asdict, dataclass

from . import executor


@dataclass(frozen=True)
class Snapshot:
    hostname: str
    platform: str
    load: list[float]
    memory_used_percent: float | None
    disk: str
    processes: str
    failed_services: str

    def as_dict(self) -> dict[str, object]:
        return asdict(self)


def memory_percent() -> float | None:
    values: dict[str, int] = {}
    try:
        with open("/proc/meminfo", encoding="utf-8") as stream:
            for line in stream:
                key, _, value = line.partition(":")
                if key in {"MemTotal", "MemAvailable"}:
                    values[key] = int(value.strip().split()[0])
    except OSError:
        return None
    if not values.get("MemTotal"):
        return None
    return round(100 * (1 - values.get("MemAvailable", 0) / values["MemTotal"]), 1)


def collect() -> Snapshot:
    disk = executor.run(["df", "-h", "/"]).output.strip()
    processes = executor.run(["ps", "-eo", "pid,comm,%cpu,%mem", "--sort=-%cpu"]).output.strip()
    failed = executor.run(["systemctl", "--failed", "--no-pager"]).output.strip()
    return Snapshot(
        hostname=platform.node(),
        platform=platform.platform(),
        load=[round(value, 2) for value in os.getloadavg()],
        memory_used_percent=memory_percent(),
        disk=disk,
        processes=processes,
        failed_services=failed,
    )


def show(output: str = "text") -> int:
    snapshot = collect()
    if output == "json":
        print(json.dumps(snapshot.as_dict(), indent=2))
        return 0
    print("AXM-NET-CLI diagnostics")
    print(f"hostname       {snapshot.hostname}")
    print(f"platform       {snapshot.platform}")
    print(f"load           {' / '.join(map(str, snapshot.load))}")
    print(f"memory         {snapshot.memory_used_percent if snapshot.memory_used_percent is not None else 'not supplied'}% used")
    print("\nDISK\n" + snapshot.disk)
    print("\nTOP PROCESSES\n" + snapshot.processes)
    print("\nFAILED SERVICES\n" + snapshot.failed_services)
    return 0
