"""Command-line interface for AXM-NET-CLI."""

from __future__ import annotations

import argparse
import os
import platform
import shutil
import subprocess
import sys
import time
from dataclasses import dataclass
from ipaddress import ip_address

from . import center
from . import dashboard
from . import policy
from . import animations
from . import config as app_config
from . import diagnostics
from . import firewall
from . import logs
from . import monitor

CYAN = "\033[36m"
GREEN = "\033[32m"
YELLOW = "\033[33m"
RED = "\033[31m"
RESET = "\033[0m"


@dataclass(frozen=True)
class CommandResult:
    command: list[str]
    returncode: int
    output: str


def run_command(command: list[str], timeout: float = 5.0) -> CommandResult:
    """Run a read-only system command and return its output."""
    try:
        completed = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
    except (FileNotFoundError, subprocess.TimeoutExpired) as exc:
        return CommandResult(command, 127, str(exc))
    return CommandResult(command, completed.returncode, completed.stdout or completed.stderr)


def animate(message: str, frames: int = 8, delay: float = 0.06) -> None:
    """Show a small terminal animation without requiring external packages."""
    if not sys.stdout.isatty():
        return
    for index in range(frames):
        print(f"\r{CYAN}{message} {'.' * (index % 4):<3}{RESET}", end="", flush=True)
        time.sleep(delay)
    print("\r" + " " * (len(message) + 5) + "\r", end="")


def print_section(title: str) -> None:
    print(f"\n{CYAN}== {title} =={RESET}")


def interactive_menu() -> int:
    """Run a numbered menu for common defensive operations."""
    animations.banner()
    while True:
        print(
            f"""
{CYAN}AXM-NET-CLI Command Center{RESET}
  1. Local status
  2. Local health
  3. Network configuration
  4. Active connections
  5. List managed hosts
  6. Fleet status
  7. Run an approved fleet check
  8. Block an IP (dry-run or approved apply)
  9. Show recent command audit
  0. Exit
"""
        )
        choice = input("Select an option: ").strip()
        if choice == "0":
            return 0
        if choice == "1":
            animations.category_intro("LOCAL STATUS", "◉")
            animate("Collecting local status")
            health()
            local_config()
        elif choice == "2":
            animations.category_intro("SYSTEM HEALTH", "♥")
            health()
        elif choice == "3":
            animations.category_intro("NETWORK CONFIGURATION", "⌁")
            local_config()
        elif choice == "4":
            animations.category_intro("ACTIVE CONNECTIONS", "⇄")
            connections()
        elif choice == "5":
            animations.category_intro("MANAGED HOSTS", "▦")
            center.list_hosts()
        elif choice == "6":
            animations.category_intro("FLEET STATUS", "✦")
            center.fleet_status()
        elif choice == "7":
            animations.category_intro("APPROVED FLEET CHECK", "⚙")
            print("Approved checks:", ", ".join(sorted(center.CHECKS)))
            check = input("Check name: ").strip()
            host = input("Host name (blank for all): ").strip() or None
            try:
                center.run_check(check, host)
            except ValueError as exc:
                print(f"{RED}{exc}{RESET}")
        elif choice == "8":
            animations.category_intro("DEFENSIVE FIREWALL", "⬢")
            value = input("IP address: ").strip()
            apply = input("Type APPLY to change the local firewall: ").strip() == "APPLY"
            block_ip(value, apply)
        elif choice == "9":
            animations.category_intro("COMMAND AUDIT", "≡")
            center.show_audit()
        else:
            print("Choose a listed number.")


def local_config() -> None:
    print_section("Network configuration")
    commands = [["ip", "-brief", "address"], ["ip", "route"], ["cat", "/etc/resolv.conf"]]
    for command in commands:
        result = run_command(command)
        print(f"$ {' '.join(command)}")
        print(result.output.rstrip() or f"(unavailable: exit {result.returncode})")


def connections() -> None:
    print_section("Active connections")
    command = ["ss", "-tunap"] if shutil.which("ss") else ["netstat", "-tunap"]
    result = run_command(command)
    print(f"$ {' '.join(command)}")
    print(result.output.rstrip() or f"(unavailable: exit {result.returncode})")


def health() -> None:
    print_section("System health")
    print(f"{GREEN}OS:{RESET} {platform.platform()}")
    print(f"{GREEN}Hostname:{RESET} {platform.node()}")
    load = os.getloadavg()
    print(f"{GREEN}Load average:{RESET} {load[0]:.2f}, {load[1]:.2f}, {load[2]:.2f}")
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
            print(f"{GREEN}Memory used:{RESET} {used:.1f}%")


def block_ip(value: str, apply: bool) -> int:
    try:
        address = ip_address(value)
    except ValueError:
        print(f"{RED}Invalid IP address:{RESET} {value}", file=sys.stderr)
        return 2
    if address.is_unspecified or address.is_multicast or address.is_loopback:
        print(f"{RED}Refusing to block special/loopback address:{RESET} {value}", file=sys.stderr)
        return 2

    add = ["nft", "add", "rule", "inet", "filter", "input", "ip", "saddr", str(address), "drop"]
    delete = ["nft", "delete", "rule", "inet", "filter", "input", "ip", "saddr", str(address), "drop"]
    print(f"{YELLOW}Planned defensive action:{RESET} {' '.join(add)}")
    print(f"{YELLOW}Undo command:{RESET} {' '.join(delete)}")
    if not apply:
        print("Dry run only. Re-run with --apply to execute.")
        return 0
    if os.name != "posix" or not shutil.which("nft"):
        print(f"{RED}Cannot apply: Linux nftables is required.{RESET}", file=sys.stderr)
        return 1
    if os.geteuid() != 0:
        print(f"{RED}Cannot apply: root privileges are required.{RESET}", file=sys.stderr)
        return 1
    result = run_command(add)
    if result.returncode:
        print(f"{RED}Firewall update failed:{RESET} {result.output.strip()}", file=sys.stderr)
        return result.returncode
    print(f"{GREEN}Blocked {address} on the local input chain.{RESET}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Local defensive network operations CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("menu", help="Open the numbered interactive command center")
    subparsers.add_parser("policy", help="Show the command-center operating policy")
    cfg = subparsers.add_parser("settings", help="Manage AXM-NET-CLI configuration")
    cfg_sub = cfg.add_subparsers(dest="config_command", required=True)
    cfg_sub.add_parser("init", help="Create a private default configuration")
    cfg_show = cfg_sub.add_parser("show", help="Show current configuration")
    cfg_show.add_argument("--output", choices=("text", "json"), default="text")
    diag = subparsers.add_parser("diagnostics", help="Run advanced local read-only diagnostics")
    diag.add_argument("--output", choices=("text", "json"), default="text")
    fw = subparsers.add_parser("firewall", help="Inspect the local nftables ruleset")
    fw_sub = fw.add_subparsers(dest="firewall_command", required=True)
    fw_list = fw_sub.add_parser("list", help="List the current ruleset")
    fw_list.add_argument("--output", choices=("text", "json"), default="text")
    log_parser = subparsers.add_parser("logs", help="Read a bounded local journal slice")
    log_parser.add_argument("--lines", type=int, default=50)
    log_parser.add_argument("--unit")
    log_parser.add_argument("--output", choices=("text", "json"), default="text")
    mon = subparsers.add_parser("monitor", help="Monitor local health with threshold alerts")
    mon.add_argument("--interval", type=float, default=30.0)
    mon.add_argument("--load-threshold", type=float, default=4.0)
    mon.add_argument("--memory-threshold", type=float, default=90.0)
    mon.add_argument("--once", action="store_true")
    dash = subparsers.add_parser("dashboard", help="Show the animated command-center dashboard")
    dash.add_argument("--watch", action="store_true", help="Refresh continuously")
    dash.add_argument("--interval", type=float, default=3.0, help="Refresh interval in seconds")
    subparsers.add_parser("status", help="Show animated health and network status")
    subparsers.add_parser("health", help="Show local system health")
    subparsers.add_parser("config", help="Show local addresses, routes, and DNS")
    subparsers.add_parser("connections", help="Show local socket connections")
    block = subparsers.add_parser("block", help="Dry-run or apply a local nftables block")
    block.add_argument("ip", help="Exact IPv4 or IPv6 address to block")
    block.add_argument("--apply", action="store_true", help="Apply the change instead of dry-running")
    watch = subparsers.add_parser("watch", help="Refresh local status repeatedly")
    watch.add_argument("--interval", type=float, default=3.0, help="Refresh interval in seconds")
    fleet = subparsers.add_parser("fleet", help="Manage an authorized Kali/Linux host inventory")
    fleet_sub = fleet.add_subparsers(dest="fleet_command", required=True)
    fleet_sub.add_parser("init", help="Create a private inventory template")
    fleet_sub.add_parser("hosts", help="List configured hosts")
    fleet_sub.add_parser("status", help="Run an identity check on every host")
    run = fleet_sub.add_parser("run", help="Run one fixed, read-only check")
    run.add_argument("check", choices=sorted(center.CHECKS))
    run.add_argument("--host", help="Limit the check to one inventory name")
    run.add_argument("--parallel", type=int, default=1, help="Maximum concurrent hosts (1-16)")
    run.add_argument("--retries", type=int, default=0, help="Retries per host (0-3)")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "health":
        health()
    elif args.command == "config":
        local_config()
    elif args.command == "connections":
        connections()
    elif args.command == "block":
        return block_ip(args.ip, args.apply)
    elif args.command == "status":
        animate("Collecting local status")
        health()
        local_config()
    elif args.command == "watch":
        try:
            while True:
                print("\033[2J\033[H", end="")
                animate("Refreshing")
                health()
                connections()
                time.sleep(max(args.interval, 0.2))
        except KeyboardInterrupt:
            print("\nStopped.")
    elif args.command == "fleet":
        if args.fleet_command == "init":
            print(f"Inventory ready: {center.init_inventory()}")
        elif args.fleet_command == "hosts":
            return center.list_hosts()
        elif args.fleet_command == "status":
            return center.fleet_status(parallel=1, retries=0)
        elif args.fleet_command == "run":
            return center.run_check(args.check, args.host, args.parallel, args.retries)
    elif args.command == "menu":
        return interactive_menu()
    elif args.command == "policy":
        return policy.show()
    elif args.command == "settings":
        if args.config_command == "init":
            print(f"Configuration ready: {app_config.init()}")
        else:
            return app_config.show(args.output)
    elif args.command == "diagnostics":
        return diagnostics.show(args.output)
    elif args.command == "firewall":
        return firewall.inspect_rules(args.output)
    elif args.command == "logs":
        try:
            return logs.show(args.lines, args.unit, args.output)
        except ValueError as exc:
            print(f"{RED}{exc}{RESET}", file=sys.stderr)
            return 2
    elif args.command == "monitor":
        return monitor.run(args.interval, args.load_threshold, args.memory_threshold, args.once)
    elif args.command == "dashboard":
        return dashboard.watch(args.interval) if args.watch else (dashboard.render_once() or 0)
    return 0
