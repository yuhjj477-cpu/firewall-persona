from __future__ import annotations

from dataclasses import asdict, dataclass
from hashlib import sha256
from ipaddress import ip_network
from typing import Any


VALID_ACTIONS = {"allow", "block"}
VALID_DIRECTIONS = {"in", "out", "both"}
VALID_PROTOCOLS = {"tcp", "udp", "any"}


@dataclass(frozen=True)
class FirewallRule:
    """A persisted firewall rule independent of a specific OS backend."""

    id: str
    action: str
    direction: str
    protocol: str = "any"
    remote_ip: str | None = None
    local_port: int | None = None
    remote_port: int | None = None
    description: str = ""
    enabled: bool = True

    def __post_init__(self) -> None:
        object.__setattr__(self, "action", self.action.lower())
        object.__setattr__(self, "direction", self.direction.lower())
        object.__setattr__(self, "protocol", self.protocol.lower())
        self.validate()

    def validate(self) -> None:
        if not self.id.strip():
            raise ValueError("rule id must not be empty")
        if self.action not in VALID_ACTIONS:
            raise ValueError(f"action must be one of: {sorted(VALID_ACTIONS)}")
        if self.direction not in VALID_DIRECTIONS:
            raise ValueError(f"direction must be one of: {sorted(VALID_DIRECTIONS)}")
        if self.protocol not in VALID_PROTOCOLS:
            raise ValueError(f"protocol must be one of: {sorted(VALID_PROTOCOLS)}")
        if self.remote_ip:
            ip_network(self.remote_ip, strict=False)
        if self.protocol == "any" and (self.local_port is not None or self.remote_port is not None):
            raise ValueError("local_port and remote_port require protocol tcp or udp")
        for field_name, value in (
            ("local_port", self.local_port),
            ("remote_port", self.remote_port),
        ):
            if value is not None and not 1 <= int(value) <= 65535:
                raise ValueError(f"{field_name} must be between 1 and 65535")

    @property
    def backend_action(self) -> str:
        return "allow" if self.action == "allow" else "block"

    @property
    def directions(self) -> tuple[str, ...]:
        if self.direction == "both":
            return ("in", "out")
        return (self.direction,)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "FirewallRule":
        return cls(**data)


def make_rule_id(
    action: str,
    direction: str,
    protocol: str = "any",
    remote_ip: str | None = None,
    local_port: int | None = None,
    remote_port: int | None = None,
) -> str:
    """Create a stable, readable id for a firewall rule."""

    parts = [
        action.lower(),
        direction.lower(),
        protocol.lower(),
        remote_ip or "any",
        str(local_port or "any"),
        str(remote_port or "any"),
    ]
    digest = sha256("|".join(parts).encode("utf-8")).hexdigest()[:8]
    readable = "-".join(part.replace("/", "_").replace(":", "_") for part in parts[:4])
    return f"{readable}-{digest}"
