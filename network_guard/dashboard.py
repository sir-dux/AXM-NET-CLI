"""Animated command-center dashboard."""

from __future__ import annotations

import os
import platform
import time

from . import animations, center


def local_rows() -> list[str]:
    load = os.getloadavg()
    rows = [
        f"host       {platform.node()}",
        f"platform   {platform.system()} {platform.release()}",
        f"load       {load[0]:.2f} / {load[1]:.2f} / {load[2]:.2f}",
    ]
    meminfo = "/proc/meminfo"
    if os.path.exists(meminfo):
        values: dict[str, int] = {}
        with open(meminfo, encoding="utf-8") as stream:
            for line in stream:
                key, _, value = line.partition(":")
                if key in {"MemTotal", "MemAvailable"}:
                    values[key] = int(value.strip().split()[0])
        if values.get("MemTotal"):
            used = 100 * (1 - values.get("MemAvailable", 0) / values["MemTotal"])
            rows.append(f"memory     {used:.1f}% used")
    return rows


def fleet_rows() -> list[str]:
    rows: list[str] = []
    for host in center.load_hosts():
        code, output = center.host_command(host, "identity")
        state = f"{animations.GREEN}ONLINE{animations.RESET}" if code == 0 else f"{animations.RED}ERROR{animations.RESET}"
        detail = output.splitlines()[0][:42] if output else "no response"
        rows.append(f"{host['name']:<12} {state}  {detail}")
    return rows or ["No hosts configured"]


def render_once() -> None:
    animations.banner()
    animations.spinner("Collecting dashboard telemetry")
    animations.dashboard(
        "AXM-NET-CLI // DEFENSIVE COMMAND CENTER",
        [
            ("LOCAL DEVICE", local_rows()),
            ("AUTHORIZED FLEET", fleet_rows()),
            (
                "OPERATING MODE",
                [
                    "read-only checks: allowlisted",
                    "remote shell: disabled",
                    "changes: approval required",
                    "audit log: ~/.network-guard/audit.jsonl",
                ],
            ),
        ],
    )


def watch(interval: float) -> int:
    try:
        while True:
            print("\033[2J\033[H", end="")
            render_once()
            time.sleep(max(interval, 0.5))
    except KeyboardInterrupt:
        print("\nDashboard stopped.")
    return 0
