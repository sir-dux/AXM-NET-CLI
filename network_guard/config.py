"""Configuration and policy loading for AXM-NET-CLI."""

from __future__ import annotations

import json
from dataclasses import dataclass, asdict
from pathlib import Path


BASE = Path.home() / ".config" / "axm-net-cli"
CONFIG_PATH = BASE / "config.json"


@dataclass(frozen=True)
class Config:
    command_timeout: float = 8.0
    ssh_timeout: float = 10.0
    retry_count: int = 0
    require_approval: bool = True
    reduced_motion: bool = False


def load() -> Config:
    if not CONFIG_PATH.exists():
        return Config()
    data = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    defaults = asdict(Config())
    for key, value in data.items():
        if key in defaults:
            defaults[key] = value
    return Config(**defaults)


def init() -> Path:
    BASE.mkdir(mode=0o700, parents=True, exist_ok=True)
    if not CONFIG_PATH.exists():
        CONFIG_PATH.write_text(json.dumps(asdict(Config()), indent=2) + "\n", encoding="utf-8")
        CONFIG_PATH.chmod(0o600)
    return CONFIG_PATH


def show(output: str = "text") -> int:
    config = asdict(load())
    if output == "json":
        print(json.dumps(config, indent=2))
    else:
        print(f"Configuration: {CONFIG_PATH}")
        for key, value in config.items():
            print(f"{key:<20} {value}")
    return 0
