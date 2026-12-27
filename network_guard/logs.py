"""Bounded, read-only system log access."""

from __future__ import annotations

import json
import re

from . import executor

UNIT = re.compile(r"^[A-Za-z0-9_.@:-]+$")


def show(lines: int = 50, unit: str | None = None, output: str = "text") -> int:
    if lines < 1 or lines > 500:
        raise ValueError("lines must be between 1 and 500")
    command = ["journalctl", "--no-pager", "-n", str(lines)]
    if unit:
        if not UNIT.fullmatch(unit):
            raise ValueError("invalid systemd unit name")
        command.extend(["-u", unit])
    result = executor.run(command)
    if output == "json":
        print(json.dumps(result.as_dict(), indent=2))
    else:
        print(result.output.rstrip() or "(no log output)")
    return result.returncode
