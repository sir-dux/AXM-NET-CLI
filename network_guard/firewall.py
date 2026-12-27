"""Read-only firewall inspection helpers."""

from __future__ import annotations

import json
import shutil

from . import executor


def inspect_rules(output: str = "text") -> int:
    if not shutil.which("nft"):
        payload = {"available": False, "reason": "nft not installed"}
        print(json.dumps(payload, indent=2) if output == "json" else "nftables: not supplied")
        return 0
    result = executor.run(["nft", "list", "ruleset"])
    if output == "json":
        print(json.dumps({"available": True, **result.as_dict()}, indent=2))
    else:
        print(result.output.rstrip() or "(no nftables rules)")
    return result.returncode
