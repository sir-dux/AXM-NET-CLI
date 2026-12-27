"""Controlled fleet operations for owned or authorized Linux hosts."""

from __future__ import annotations

import json
import os
import shlex
import subprocess
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

BASE = Path.home() / ".network-guard"
INVENTORY = BASE / "inventory.json"
AUDIT = BASE / "audit.jsonl"

CHECKS = {
    "identity": ["uname", "-a"],
    "interfaces": ["ip", "-brief", "address"],
    "routes": ["ip", "route"],
    "sockets": ["ss", "-tunap"],
    "uptime": ["uptime"],
    "failed-services": ["systemctl", "--failed", "--no-pager"],
}


def init_inventory() -> Path:
    BASE.mkdir(mode=0o700, exist_ok=True)
    if not INVENTORY.exists():
        INVENTORY.write_text(
            json.dumps(
                {
                    "hosts": [
                        {
                            "name": "local",
                            "address": "local",
                            "transport": "local",
                            "user": "",
                        }
                    ]
                },
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )
        INVENTORY.chmod(0o600)
    return INVENTORY


def load_hosts() -> list[dict[str, str]]:
    init_inventory()
    data = json.loads(INVENTORY.read_text(encoding="utf-8"))
    hosts = data.get("hosts")
    if not isinstance(hosts, list):
        raise ValueError("inventory.json must contain a hosts list")
    return [host for host in hosts if isinstance(host, dict) and host.get("name")]


def record(event: dict[str, object]) -> None:
    BASE.mkdir(mode=0o700, exist_ok=True)
    payload = {"timestamp": datetime.now(timezone.utc).isoformat(), **event}
    with AUDIT.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(payload, sort_keys=True) + "\n")
    AUDIT.chmod(0o600)


def host_command(host: dict[str, str], check: str, timeout: float | None = None) -> tuple[int, str]:
    if check not in CHECKS:
        raise ValueError(f"unsupported check: {check}")
    command = CHECKS[check]
    if host.get("transport", "ssh") == "local" or host.get("address") == "local":
        argv = command
    else:
        destination = host["address"]
        if host.get("user"):
            destination = f"{host['user']}@{destination}"
        # The remote command comes only from the fixed CHECKS allowlist.
        argv = ["ssh", "-o", "BatchMode=yes", destination, "--", *command]
    print(f"$ {shlex.join(argv)}")
    try:
        result = subprocess.run(
            argv,
            capture_output=True,
            text=True,
            timeout=timeout or 8.0,
            check=False,
        )
    except (FileNotFoundError, subprocess.TimeoutExpired) as exc:
        record({"host": host["name"], "check": check, "command": shlex.join(argv), "exit": 127, "error": str(exc)})
        return 127, str(exc)
    record({"host": host["name"], "check": check, "command": shlex.join(argv), "exit": result.returncode})
    return result.returncode, result.stdout or result.stderr


def list_hosts() -> int:
    print(f"Inventory: {INVENTORY}")
    for host in load_hosts():
        print(f"- {host['name']}: {host.get('transport', 'ssh')} {host.get('address', '')}")
    return 0


def run_check(
    check: str,
    selected: str | None = None,
    parallel: int = 1,
    retries: int = 0,
) -> int:
    hosts = [host for host in load_hosts() if selected is None or host["name"] == selected]
    if not hosts:
        print(f"No matching host: {selected}")
        return 2
    parallel = max(1, min(parallel, 16))
    retries = max(0, min(retries, 3))

    def execute(host: dict[str, str]) -> tuple[dict[str, str], int, str]:
        code, output = 127, ""
        for _ in range(retries + 1):
            code, output = host_command(host, check)
            if code == 0:
                break
        return host, code, output

    results = []
    with ThreadPoolExecutor(max_workers=parallel) as pool:
        futures = [pool.submit(execute, host) for host in hosts]
        for future in as_completed(futures):
            results.append(future.result())

    exit_code = 0
    for host, code, output in sorted(results, key=lambda item: item[0]["name"]):
        state = "OK" if code == 0 else f"FAILED ({code})"
        print(f"\n[{state}] {host['name']} :: {check}")
        print(output.rstrip() or "(no output)")
        exit_code = max(exit_code, code != 0)
    return exit_code


def fleet_status(parallel: int = 1, retries: int = 0) -> int:
    return run_check("identity", parallel=parallel, retries=retries)


def show_audit(limit: int = 20) -> int:
    if not AUDIT.exists():
        print("No audit events recorded yet.")
        return 0
    lines = AUDIT.read_text(encoding="utf-8").splitlines()
    for line in lines[-limit:]:
        print(line)
    return 0
