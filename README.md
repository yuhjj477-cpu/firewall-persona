# Personal Firewall

A small defensive firewall manager and connection monitor written in Python.

The project stores rules in JSON, shows active TCP/UDP sockets, and can apply rules through the host firewall:

- Windows: `netsh advfirewall`
- Linux: `iptables`
- Other platforms: dry-run command preview only

This is a learning-oriented personal firewall prototype. It does not replace kernel packet filtering. Instead, it gives you a clear Python control plane for creating, reviewing, and applying host firewall rules.

## Features

- Monitor active TCP/UDP connections with process names and PIDs.
- Save allow/block rules with direction, protocol, remote IP/CIDR, and ports.
- Preview OS firewall commands before applying them.
- Apply rules on Windows or Linux from an elevated shell.
- Unit-tested command generation for both supported backends.

## Setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e .
```

On Linux/macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

## Quick Start

Show the selected backend:

```powershell
pfw backend --check-admin
```

Take one connection snapshot:

```powershell
pfw monitor --once
```

Print JSON for scripting:

```powershell
pfw monitor --once --json
```

Save a rule that blocks outbound HTTPS traffic to an example network:

```powershell
pfw rules add --action block --direction out --protocol tcp --remote-ip 203.0.113.0/24 --remote-port 443 --description "Block example HTTPS range"
```

Preview the backend command:

```powershell
pfw rules add --action block --direction out --protocol tcp --remote-ip 203.0.113.0/24 --remote-port 443 --dry-run
```

Apply saved enabled rules:

```powershell
pfw rules apply
```

Use `--dry-run` first if you want to inspect commands:

```powershell
pfw rules apply --dry-run
```

Remove a saved rule:

```powershell
pfw rules remove RULE_ID
```

Remove it from the OS firewall too:

```powershell
pfw rules remove RULE_ID --apply
```

## Rule Storage

By default, rules are stored at:

- Windows: `%APPDATA%\personal-firewall\rules.json`
- Linux/macOS: `~/.config/personal-firewall/rules.json`

You can override this per command:

```powershell
pfw --rules-file .\rules.json rules list
```

## Notes and Limits

- Applying firewall changes requires an elevated shell.
- `monitor` uses `psutil`, so some process names may be unavailable without admin privileges.
- `iptables` support targets the classic iptables interface. Modern Linux distributions may prefer nftables.
- Existing connections may remain alive until the OS firewall or application closes them.
- This app is intended for defensive, local administration and education.

## Tests

```powershell
python -m unittest discover
```
