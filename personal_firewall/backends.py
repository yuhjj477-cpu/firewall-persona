from __future__ import annotations

import os
import platform
import shlex
import subprocess
from dataclasses import dataclass
from typing import Iterable, Protocol

from .models import FirewallRule


RULE_PREFIX = "PersonalFirewall"


@dataclass(frozen=True)
class CommandResult:
    command: tuple[str, ...]
    returncode: int
    stdout: str = ""
    stderr: str = ""
    dry_run: bool = False

    def display_command(self) -> str:
        return " ".join(shlex.quote(part) for part in self.command)


class FirewallBackend(Protocol):
    name: str

    def add_commands(self, rule: FirewallRule) -> list[tuple[str, ...]]:
        ...

    def delete_commands(self, rule: FirewallRule) -> list[tuple[str, ...]]:
        ...

    def requires_admin(self) -> bool:
        ...


def is_admin() -> bool:
    if os.name == "nt":
        try:
            import ctypes

            return bool(ctypes.windll.shell32.IsUserAnAdmin())
        except Exception:
            return False
    return hasattr(os, "geteuid") and os.geteuid() == 0


def run_command(command: tuple[str, ...], dry_run: bool = False) -> CommandResult:
    if dry_run:
        return CommandResult(command=command, returncode=0, dry_run=True)
    completed = subprocess.run(
        command,
        check=False,
        capture_output=True,
        text=True,
    )
    return CommandResult(
        command=command,
        returncode=completed.returncode,
        stdout=completed.stdout,
        stderr=completed.stderr,
    )


def apply_commands(commands: Iterable[tuple[str, ...]], dry_run: bool = False) -> list[CommandResult]:
    return [run_command(command, dry_run=dry_run) for command in commands]


class WindowsNetshBackend:
    name = "windows-netsh"

    def requires_admin(self) -> bool:
        return True

    def add_commands(self, rule: FirewallRule) -> list[tuple[str, ...]]:
        commands: list[tuple[str, ...]] = []
        for direction in rule.directions:
            commands.append(self._build_add_command(rule, direction))
        return commands

    def delete_commands(self, rule: FirewallRule) -> list[tuple[str, ...]]:
        return tupleize(
            (
                "netsh",
                "advfirewall",
                "firewall",
                "delete",
                "rule",
                f"name={self._rule_name(rule, direction)}",
            )
            for direction in rule.directions
        )

    def _build_add_command(self, rule: FirewallRule, direction: str) -> tuple[str, ...]:
        command = [
            "netsh",
            "advfirewall",
            "firewall",
            "add",
            "rule",
            f"name={self._rule_name(rule, direction)}",
            f"dir={'in' if direction == 'in' else 'out'}",
            f"action={'allow' if rule.action == 'allow' else 'block'}",
            "enable=yes" if rule.enabled else "enable=no",
            "profile=any",
        ]
        if rule.protocol != "any":
            command.append(f"protocol={rule.protocol.upper()}")
        else:
            command.append("protocol=any")
        if rule.remote_ip:
            command.append(f"remoteip={rule.remote_ip}")
        if rule.local_port:
            command.append(f"localport={rule.local_port}")
        if rule.remote_port:
            command.append(f"remoteport={rule.remote_port}")
        if rule.description:
            command.append(f"description={rule.description}")
        return tuple(command)

    @staticmethod
    def _rule_name(rule: FirewallRule, direction: str) -> str:
        return f"{RULE_PREFIX}::{rule.id}::{direction}"


class LinuxIptablesBackend:
    name = "linux-iptables"

    def requires_admin(self) -> bool:
        return True

    def add_commands(self, rule: FirewallRule) -> list[tuple[str, ...]]:
        return [self._build_command("-A", rule, direction) for direction in rule.directions]

    def delete_commands(self, rule: FirewallRule) -> list[tuple[str, ...]]:
        return [self._build_command("-D", rule, direction) for direction in rule.directions]

    def _build_command(self, operation: str, rule: FirewallRule, direction: str) -> tuple[str, ...]:
        chain = "INPUT" if direction == "in" else "OUTPUT"
        command = ["iptables", operation, chain]

        if rule.protocol != "any":
            command.extend(["-p", rule.protocol])

        if rule.remote_ip:
            command.extend(["-s" if direction == "in" else "-d", rule.remote_ip])

        if rule.protocol in {"tcp", "udp"}:
            if rule.local_port:
                command.extend(["--dport" if direction == "in" else "--sport", str(rule.local_port)])
            if rule.remote_port:
                command.extend(["--sport" if direction == "in" else "--dport", str(rule.remote_port)])

        command.extend(["-m", "comment", "--comment", f"{RULE_PREFIX}::{rule.id}::{direction}"])
        command.extend(["-j", "ACCEPT" if rule.action == "allow" else "DROP"])
        return tuple(command)


class DryRunBackend:
    """Fallback backend for unsupported platforms."""

    name = "dry-run"

    def requires_admin(self) -> bool:
        return False

    def add_commands(self, rule: FirewallRule) -> list[tuple[str, ...]]:
        return [("unsupported-platform", "add", rule.id)]

    def delete_commands(self, rule: FirewallRule) -> list[tuple[str, ...]]:
        return [("unsupported-platform", "delete", rule.id)]


def tupleize(commands: Iterable[tuple[str, ...]]) -> list[tuple[str, ...]]:
    return [tuple(command) for command in commands]


def detect_backend() -> FirewallBackend:
    system = platform.system().lower()
    if system == "windows":
        return WindowsNetshBackend()
    if system == "linux":
        return LinuxIptablesBackend()
    return DryRunBackend()
