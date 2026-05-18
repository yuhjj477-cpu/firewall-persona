from __future__ import annotations

import json
import socket
import time
from dataclasses import asdict, dataclass
from typing import Iterable, Iterator

from .models import FirewallRule


@dataclass(frozen=True)
class ConnectionInfo:
    protocol: str
    local_address: str
    local_port: int | None
    remote_address: str | None
    remote_port: int | None
    status: str
    pid: int | None
    process: str | None
    rule_matches: tuple[str, ...] = ()

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


def _require_psutil():
    try:
        import psutil

        return psutil
    except ImportError as exc:
        raise RuntimeError("psutil is required for monitoring. Install with: pip install -r requirements.txt") from exc


def collect_connections(rules: Iterable[FirewallRule] = ()) -> list[ConnectionInfo]:
    psutil = _require_psutil()
    active_rules = [rule for rule in rules if rule.enabled]
    connections: list[ConnectionInfo] = []
    for conn in psutil.net_connections(kind="inet"):
        protocol = _protocol_name(conn.type)
        local_address, local_port = _addr_parts(conn.laddr)
        remote_address, remote_port = _addr_parts(conn.raddr)
        process_name = _process_name(psutil, conn.pid)
        info = ConnectionInfo(
            protocol=protocol,
            local_address=local_address,
            local_port=local_port,
            remote_address=remote_address,
            remote_port=remote_port,
            status=conn.status,
            pid=conn.pid,
            process=process_name,
            rule_matches=tuple(rule.id for rule in active_rules if connection_matches_rule(protocol, local_port, remote_address, remote_port, rule)),
        )
        connections.append(info)
    return sorted(
        connections,
        key=lambda item: (
            item.protocol,
            item.local_address,
            item.local_port or 0,
            item.remote_address or "",
            item.remote_port or 0,
        ),
    )


def watch_connections(
    rules: Iterable[FirewallRule] = (),
    interval: float = 2.0,
    once: bool = False,
) -> Iterator[list[ConnectionInfo]]:
    while True:
        yield collect_connections(rules=rules)
        if once:
            return
        time.sleep(interval)


def render_table(connections: Iterable[ConnectionInfo]) -> str:
    rows = [
        [
            "Proto",
            "Local",
            "Remote",
            "Status",
            "PID",
            "Process",
            "Rules",
        ]
    ]
    for conn in connections:
        rows.append(
            [
                conn.protocol.upper(),
                _endpoint(conn.local_address, conn.local_port),
                _endpoint(conn.remote_address, conn.remote_port),
                conn.status or "-",
                str(conn.pid or "-"),
                conn.process or "-",
                ",".join(conn.rule_matches) if conn.rule_matches else "-",
            ]
        )
    widths = [max(len(row[index]) for row in rows) for index in range(len(rows[0]))]
    lines = []
    for row_index, row in enumerate(rows):
        line = "  ".join(value.ljust(widths[index]) for index, value in enumerate(row))
        lines.append(line)
        if row_index == 0:
            lines.append("  ".join("-" * width for width in widths))
    return "\n".join(lines)


def render_json(connections: Iterable[ConnectionInfo]) -> str:
    return json.dumps([connection.to_dict() for connection in connections], indent=2, sort_keys=True)


def connection_matches_rule(
    protocol: str,
    local_port: int | None,
    remote_address: str | None,
    remote_port: int | None,
    rule: FirewallRule,
) -> bool:
    if rule.protocol != "any" and protocol != rule.protocol:
        return False
    if rule.local_port is not None and local_port != rule.local_port:
        return False
    if rule.remote_port is not None and remote_port != rule.remote_port:
        return False
    if rule.remote_ip and remote_address:
        from ipaddress import ip_address, ip_network

        return ip_address(remote_address) in ip_network(rule.remote_ip, strict=False)
    if rule.remote_ip and not remote_address:
        return False
    return True


def _protocol_name(sock_type: int) -> str:
    if sock_type == socket.SOCK_STREAM:
        return "tcp"
    if sock_type == socket.SOCK_DGRAM:
        return "udp"
    return "any"


def _addr_parts(addr: object) -> tuple[str | None, int | None]:
    if not addr:
        return None, None
    try:
        return addr.ip, addr.port
    except AttributeError:
        if isinstance(addr, tuple) and len(addr) >= 2:
            return str(addr[0]), int(addr[1])
    return str(addr), None


def _process_name(psutil, pid: int | None) -> str | None:
    if pid is None:
        return None
    try:
        return psutil.Process(pid).name()
    except Exception:
        return None


def _endpoint(address: str | None, port: int | None) -> str:
    if not address:
        return "-"
    if port is None:
        return address
    if ":" in address and not address.startswith("["):
        return f"[{address}]:{port}"
    return f"{address}:{port}"
