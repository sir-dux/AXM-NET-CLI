"""Dependency-free terminal animations and dashboard rendering."""

from __future__ import annotations

import itertools
import shutil
import sys
import time
from collections.abc import Iterable

RESET = "\033[0m"
CYAN = "\033[36m"
BLUE = "\033[34m"
GREEN = "\033[32m"
YELLOW = "\033[33m"
RED = "\033[31m"
DIM = "\033[2m"


def enabled() -> bool:
    return sys.stdout.isatty()


def spinner(message: str, seconds: float = 0.6) -> None:
    if not enabled():
        return
    frames = itertools.cycle(("◐", "◓", "◑", "◒"))
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        print(f"\r{CYAN}{next(frames)} {message}{RESET}", end="", flush=True)
        time.sleep(0.08)
    print("\r" + " " * (len(message) + 4) + "\r", end="")


def progress(label: str, steps: int = 18, delay: float = 0.02) -> None:
    if not enabled():
        return
    for current in range(steps + 1):
        filled = "█" * current
        empty = "·" * (steps - current)
        print(f"\r{CYAN}{label} [{filled}{empty}]{RESET}", end="", flush=True)
        time.sleep(delay)
    print()


def banner() -> None:
    """Render the animated command-center identity banner."""
    if not enabled():
        print("AXM-NET-CLI // DEFENSIVE COMMAND CENTER")
        return
    frames = ("·", "•", "●", "•")
    for frame in frames:
        print(f"\r{CYAN}◆ AXM-NET-CLI {frame} DEFENSIVE COMMAND CENTER{RESET}", end="", flush=True)
        time.sleep(0.08)
    print()


def category_intro(label: str, icon: str = "◆") -> None:
    """Animate entry into a command-center control category."""
    if not enabled():
        print(f"[{label}]")
        return
    frames = ("▱", "▰", "▣", "◆")
    for frame in frames:
        print(f"\r{CYAN}{icon} {label} {frame}{RESET}", end="", flush=True)
        time.sleep(0.07)
    print()


def _line(text: str, width: int, color: str = "") -> str:
    clipped = text[: max(0, width - 2)]
    return f"{color}│ {clipped:<{width - 2}} │{RESET}"


def panel(title: str, rows: Iterable[str], color: str = BLUE) -> str:
    width = min(max(shutil.get_terminal_size((90, 24)).columns, 50), 110)
    inner = width - 2
    output = [f"{color}┌{'─' * inner}┐{RESET}"]
    output.append(_line(f" {title}", inner, color))
    output.append(f"{color}├{'─' * inner}┤{RESET}")
    output.extend(_line(row, inner) for row in rows)
    output.append(f"{color}└{'─' * inner}┘{RESET}")
    return "\n".join(output)


def dashboard(title: str, sections: Iterable[tuple[str, Iterable[str]]]) -> None:
    print(f"{CYAN}╔{'═' * 58}╗{RESET}")
    print(f"{CYAN}║{RESET} {title:<56}{CYAN}║{RESET}")
    print(f"{CYAN}╚{'═' * 58}╝{RESET}")
    for section_title, rows in sections:
        print(panel(section_title, rows))
