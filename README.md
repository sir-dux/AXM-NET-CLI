# AXM-NET-CLI

AXM-NET-CLI is a local defensive network command center for Linux. It provides
animated terminal controls, system diagnostics, network inspection, a
controlled SSH fleet, visible command tracing, audit logging, and
approval-gated firewall actions.

It operates only on the local device and hosts explicitly listed in the
authorized inventory. It does not provide unrestricted remote shells,
credential collection, stealth, retaliation, or offensive automation.

## Start

```bash
cd ~/Desktop/AXM-NET-CLI
python3 -m network_guard menu
python3 -m network_guard dashboard --watch --interval 3
```

The Desktop shortcut is `~/Desktop/AXM-NET-CLI.desktop`.

## Core controls

```bash
python3 -m network_guard status
python3 -m network_guard health
python3 -m network_guard config
python3 -m network_guard connections
python3 -m network_guard diagnostics
python3 -m network_guard diagnostics --output json
python3 -m network_guard firewall list
python3 -m network_guard logs --lines 50
python3 -m network_guard logs --unit ssh.service --lines 100
python3 -m network_guard monitor --once
python3 -m network_guard monitor --interval 60
python3 -m network_guard settings init
python3 -m network_guard settings show
python3 -m network_guard policy
```

Every command executed by the tool is printed with a `$` prefix. Read-only
fleet activity is recorded in `~/.network-guard/audit.jsonl`.

## Authorized fleet

Initialize and edit the private inventory:

```bash
python3 -m network_guard fleet init
python3 -m network_guard fleet hosts
python3 -m network_guard fleet status
python3 -m network_guard fleet run interfaces --host local
```

SSH uses existing keys and `BatchMode=yes`. Remote commands are fixed,
allowlisted, and read-only.

## Defensive firewall action

Blocking is dry-run by default:

```bash
python3 -m network_guard block 203.0.113.10
python3 -m network_guard block 203.0.113.10 --apply
```

Applying requires Linux, root privileges, and `nft`. The exact command and
undo command are displayed before any change.

## Development

```bash
python3 -m unittest discover -s tests -v
python3 -m compileall -q network_guard
```

Optional editable install:

```bash
python3 -m pip install --user -e .
axm-net-cli dashboard
```

See `docs/assistant-guidance.md` for evidence boundaries, approval rules, and
the administrative review format.

## Fleet concurrency and monitoring

Fleet checks support bounded concurrency and retries:

```bash
python3 -m network_guard fleet run interfaces --parallel 4 --retries 1
```

Monitoring is local-only, threshold-based, and writes events to the audit log.
The optional user-service template is in
`systemd/axm-net-cli-monitor.service`; install it only after reviewing the
unit and running `systemctl --user daemon-reload`.
