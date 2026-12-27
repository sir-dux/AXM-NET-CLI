"""Centralized, visible, bounded command execution."""

from __future__ import annotations

import shlex
import subprocess
import sys
from dataclasses import asdict, dataclass

from . import config


@dataclass(frozen=True)
class Result:
    command: list[str]
    returncode: int
    output: str
    timed_out: bool = False

    def as_dict(self) -> dict[str, object]:
        return asdict(self)


def run(command: list[str], timeout: float | None = None) -> Result:
    """Run an argv command without shell expansion."""
    # Keep machine-readable stdout valid while still showing the command in
    # the terminal and in captured stderr.
    print(f"$ {shlex.join(command)}", file=sys.stderr)
    limit = timeout if timeout is not None else config.load().command_timeout
    try:
        completed = subprocess.run(
            command, capture_output=True, text=True, timeout=limit, check=False
        )
    except subprocess.TimeoutExpired as exc:
        return Result(command, 124, str(exc), timed_out=True)
    except FileNotFoundError as exc:
        return Result(command, 127, str(exc))
    return Result(command, completed.returncode, completed.stdout or completed.stderr)
