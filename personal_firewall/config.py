from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Iterable

from .models import FirewallRule


def default_config_dir() -> Path:
    if os.name == "nt":
        base = os.environ.get("APPDATA")
        if base:
            return Path(base) / "personal-firewall"
    return Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config")) / "personal-firewall"


def default_rules_path() -> Path:
    return default_config_dir() / "rules.json"


class RuleStore:
    def __init__(self, path: Path | None = None) -> None:
        self.path = path or default_rules_path()

    def load(self) -> list[FirewallRule]:
        if not self.path.exists():
            return []
        with self.path.open("r", encoding="utf-8") as handle:
            payload = json.load(handle)
        return [FirewallRule.from_dict(item) for item in payload.get("rules", [])]

    def save(self, rules: Iterable[FirewallRule]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "version": 1,
            "rules": [rule.to_dict() for rule in rules],
        }
        with self.path.open("w", encoding="utf-8") as handle:
            json.dump(payload, handle, indent=2, sort_keys=True)
            handle.write("\n")

    def upsert(self, rule: FirewallRule) -> list[FirewallRule]:
        rules = [existing for existing in self.load() if existing.id != rule.id]
        rules.append(rule)
        rules.sort(key=lambda item: item.id)
        self.save(rules)
        return rules

    def remove(self, rule_id: str) -> tuple[FirewallRule | None, list[FirewallRule]]:
        removed: FirewallRule | None = None
        kept: list[FirewallRule] = []
        for rule in self.load():
            if rule.id == rule_id:
                removed = rule
            else:
                kept.append(rule)
        self.save(kept)
        return removed, kept
