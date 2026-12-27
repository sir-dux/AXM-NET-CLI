# AXM-NET-CLI

AXM-NET-CLI is a Linux command center for **defensive administration of your
own devices and explicitly authorized hosts**. It combines animated terminal
controls, local system diagnostics, network inspection, controlled SSH fleet
checks, monitoring, audit logging, and approval-gated firewall actions.

It is not an unrestricted remote shell, attack platform, credential collector,
stealth tool, or replacement for administrator judgment.

## 1. Beginner quick start

### Requirements

- Linux
- Python 3.10 or newer
- A terminal
- Optional: `ip`, `ss`, `systemctl`, `journalctl`, `nft`, and `ssh`

Check Python:

```bash
python3 --version
```

Open the numbered command center:

```bash
cd ~/Desktop/AXM-NET-CLI
python3 -m network_guard menu
```

The Desktop shortcut is:

```text
~/Desktop/AXM-NET-CLI.desktop
```

It opens the safe menu. It does not apply firewall changes automatically.

### First useful commands

```bash
cd ~/Desktop/AXM-NET-CLI

# Animated dashboard
python3 -m network_guard dashboard

# Continuously refresh the dashboard
python3 -m network_guard dashboard --watch --interval 3

# Basic local status
python3 -m network_guard status

# Advanced local diagnostics
python3 -m network_guard diagnostics
```

Commands are shown before execution with a `$` prefix. This lets you see
exactly what the tool is doing.

## 2. Command reference

| Command | Purpose |
| --- | --- |
| `menu` | Numbered interactive command center |
| `dashboard` | Animated local and fleet status view |
| `status` | Health plus network configuration |
| `health` | OS, hostname, load, and memory summary |
| `config` | Addresses, routes, and DNS configuration |
| `connections` | Active local sockets |
| `diagnostics` | Disk, processes, failed services, memory, and load |
| `firewall list` | Read-only nftables ruleset inspection |
| `logs` | Bounded local journal output |
| `monitor` | Threshold-based local monitoring |
| `fleet` | Authorized inventory and SSH checks |
| `block` | Dry-run or approved local IP blocking |
| `settings` | Local AXM-NET-CLI configuration |
| `policy` | Display operating and safety policy |

Most inspection commands support machine-readable output:

```bash
python3 -m network_guard diagnostics --output json
python3 -m network_guard firewall list --output json
python3 -m network_guard logs --output json
```

## 3. Local diagnostics

Run a readable report:

```bash
python3 -m network_guard diagnostics
```

The report includes:

- Hostname and operating-system identity
- Load averages
- Memory usage when available
- Root filesystem usage
- Top processes
- Failed systemd services

Read-only network inspection:

```bash
python3 -m network_guard config
python3 -m network_guard connections
python3 -m network_guard firewall list
python3 -m network_guard logs --lines 50
python3 -m network_guard logs --unit ssh.service --lines 100
```

Unavailable tools or permissions are reported explicitly as unavailable; they
are not silently treated as successful.

## 4. Authorized Kali/Linux fleet

AXM-NET-CLI does not discover or control arbitrary machines. Add only devices
you own or are authorized to administer.

Create the private inventory:

```bash
python3 -m network_guard fleet init
```

Edit:

```text
~/.network-guard/inventory.json
```

Example:

```json
{
  "hosts": [
    {
      "name": "local",
      "address": "local",
      "transport": "local",
      "user": ""
    },
    {
      "name": "kali-lab",
      "address": "192.168.1.50",
      "transport": "ssh",
      "user": "operator"
    }
  ]
}
```

Use existing SSH keys:

```bash
python3 -m network_guard fleet hosts
python3 -m network_guard fleet status
python3 -m network_guard fleet run interfaces --host kali-lab
```

Available fixed, read-only checks:

```text
identity
interfaces
routes
sockets
uptime
failed-services
```

Run checks across the inventory with bounded parallelism and retries:

```bash
python3 -m network_guard fleet run interfaces --parallel 4 --retries 1
```

Limits are intentional: parallelism is capped at 16 workers and retries at 3.
Remote arbitrary shell commands are not supported.

## 5. Monitoring

Run one local health check:

```bash
python3 -m network_guard monitor --once
```

Run continuously with thresholds:

```bash
python3 -m network_guard monitor \
  --interval 60 \
  --load-threshold 4.0 \
  --memory-threshold 90
```

Monitoring records events in:

```text
~/.network-guard/audit.jsonl
```

An optional systemd user-service template is provided at:

```text
systemd/axm-net-cli-monitor.service
```

Review it before installing. A typical user-service setup is:

```bash
mkdir -p ~/.config/systemd/user
cp systemd/axm-net-cli-monitor.service ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable --now axm-net-cli-monitor.service
```

## 6. Defensive firewall action

Blocking is always a dry run unless `--apply` is explicitly supplied:

```bash
python3 -m network_guard block 203.0.113.10
```

The command prints the planned rule and undo command. To apply it:

```bash
sudo python3 -m network_guard block 203.0.113.10 --apply
```

Requirements:

- Linux
- `nft` installed
- Root privileges
- An existing compatible nftables input chain

Review firewall state first:

```bash
sudo python3 -m network_guard firewall list
```

Do not block your own management address, gateway, loopback address, or an
address whose ownership you have not verified.

## 7. Settings and private state

Initialize settings:

```bash
python3 -m network_guard settings init
python3 -m network_guard settings show
python3 -m network_guard settings show --output json
```

Files are stored under:

```text
~/.config/axm-net-cli/config.json
~/.network-guard/inventory.json
~/.network-guard/audit.jsonl
```

The tool creates private directories and restrictive file permissions where it
creates these files. Do not place passwords, private keys, or tokens in the
inventory or audit log.

## 8. Safety and operating boundaries

- Work only on the local device and explicitly inventoried authorized hosts.
- Read-only checks are the default.
- State changes require a visible command and explicit approval.
- Commands use argument arrays rather than shell strings.
- Fleet operations use fixed allowlists.
- Audit records separate observed command output from interpretation.
- Missing capabilities are reported as unavailable or “not supplied”.
- The tool does not grant permissions or override administrator decisions.

Read the full project policy:

```bash
python3 -m network_guard policy
```

See `docs/assistant-guidance.md` for the evidence and administrative review
framework.

## 9. Installation and development

Run directly without installation:

```bash
python3 -m network_guard --help
```

Optional editable install:

```bash
python3 -m pip install --user -e .
axm-net-cli dashboard
```

Run validation:

```bash
python3 -m compileall -q network_guard
python3 -m unittest discover -s tests -v
```

The project currently uses Python's standard library and does not require
third-party packages for its core features.

## 10. Troubleshooting

### `python3: No module named network_guard`

Run the command from the project directory:

```bash
cd ~/Desktop/AXM-NET-CLI
python3 -m network_guard menu
```

Or install it with the editable-install command above.

### SSH checks fail

Verify the host is reachable and your existing key works:

```bash
ssh -o BatchMode=yes operator@192.168.1.50 -- uname -a
```

Check the inventory name, address, user, and SSH key configuration. AXM-NET-CLI
does not ask for passwords interactively.

### `nft` reports permission errors

Firewall inspection or changes may require root or network-administration
capabilities:

```bash
sudo python3 -m network_guard firewall list
```

Do not use `sudo` for routine read-only commands unless required by the
specific system command.

### A command is unavailable

The dashboard and reports identify unavailable tools. Install the relevant
Linux package using your distribution's package manager, then rerun the
command. No unavailable feature should be treated as verified.
