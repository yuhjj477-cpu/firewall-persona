from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .backends import apply_commands, detect_backend, is_admin
from .config import RuleStore, default_rules_path
from .models import FirewallRule, make_rule_id
from .monitor import render_json, render_table, watch_connections


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="pfw",
        description="Personal firewall manager and connection monitor.",
    )
    _add_rules_file_arg(parser, suppress_default=False)
    subparsers = parser.add_subparsers(dest="command", required=True)

    monitor = subparsers.add_parser("monitor", help="Show active TCP/UDP connections.")
    _add_rules_file_arg(monitor)
    monitor.add_argument("--interval", type=float, default=2.0, help="Refresh interval in seconds.")
    monitor.add_argument("--once", action="store_true", help="Collect one snapshot and exit.")
    monitor.add_argument("--json", action="store_true", help="Print JSON instead of a table.")

    backend = subparsers.add_parser("backend", help="Show selected firewall backend.")
    backend.add_argument("--check-admin", action="store_true", help="Check whether this shell is elevated.")

    rules = subparsers.add_parser("rules", help="Manage firewall rules.")
    _add_rules_file_arg(rules)
    rule_subparsers = rules.add_subparsers(dest="rules_command", required=True)

    list_rule = rule_subparsers.add_parser("list", help="List saved rules.")
    _add_rules_file_arg(list_rule)

    add_rule = rule_subparsers.add_parser("add", help="Create or update a saved rule.")
    _add_rules_file_arg(add_rule)
    add_rule.add_argument("--action", choices=["allow", "block"], required=True)
    add_rule.add_argument("--direction", choices=["in", "out", "both"], required=True)
    add_rule.add_argument("--protocol", choices=["tcp", "udp", "any"], default="any")
    add_rule.add_argument("--remote-ip", help="Remote IPv4/IPv6 address or CIDR network.")
    add_rule.add_argument("--local-port", type=int, help="Local port to match.")
    add_rule.add_argument("--remote-port", type=int, help="Remote port to match.")
    add_rule.add_argument("--description", default="", help="Human readable rule note.")
    add_rule.add_argument("--id", help="Optional stable rule id.")
    add_rule.add_argument("--disabled", action="store_true", help="Save the rule disabled.")
    add_rule.add_argument("--apply", action="store_true", help="Apply the rule to the OS firewall now.")
    add_rule.add_argument("--dry-run", action="store_true", help="Print backend commands without executing them.")

    remove_rule = rule_subparsers.add_parser("remove", help="Remove a saved rule.")
    _add_rules_file_arg(remove_rule)
    remove_rule.add_argument("id", help="Saved rule id.")
    remove_rule.add_argument("--apply", action="store_true", help="Remove the OS firewall rule too.")
    remove_rule.add_argument("--dry-run", action="store_true", help="Print backend commands without executing them.")

    apply_rule = rule_subparsers.add_parser("apply", help="Apply all enabled saved rules to the OS firewall.")
    _add_rules_file_arg(apply_rule)
    apply_rule.add_argument("--dry-run", action="store_true", help="Print backend commands without executing them.")

    return parser


def _add_rules_file_arg(parser: argparse.ArgumentParser, suppress_default: bool = True) -> None:
    parser.add_argument(
        "--rules-file",
        type=Path,
        default=argparse.SUPPRESS if suppress_default else default_rules_path(),
        help="Path to the JSON rule store.",
    )


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    store = RuleStore(args.rules_file)

    if args.command == "monitor":
        rules = store.load()
        for snapshot in watch_connections(rules=rules, interval=args.interval, once=args.once):
            output = render_json(snapshot) if args.json else render_table(snapshot)
            print(output)
            if not args.once:
                print()
        return 0

    if args.command == "backend":
        backend = detect_backend()
        print(f"backend: {backend.name}")
        print(f"requires_admin: {backend.requires_admin()}")
        if args.check_admin:
            print(f"current_shell_is_admin: {is_admin()}")
        return 0

    if args.command == "rules":
        return handle_rules(args, store)

    parser.print_help()
    return 1


def handle_rules(args: argparse.Namespace, store: RuleStore) -> int:
    if args.rules_command == "list":
        return list_rules(store)
    if args.rules_command == "add":
        return add_rule(args, store)
    if args.rules_command == "remove":
        return remove_rule(args, store)
    if args.rules_command == "apply":
        return apply_saved_rules(args, store)
    return 1


def list_rules(store: RuleStore) -> int:
    rules = store.load()
    if not rules:
        print(f"No saved rules in {store.path}")
        return 0
    print(_rules_table(rules))
    return 0


def add_rule(args: argparse.Namespace, store: RuleStore) -> int:
    rule_id = args.id or make_rule_id(
        action=args.action,
        direction=args.direction,
        protocol=args.protocol,
        remote_ip=args.remote_ip,
        local_port=args.local_port,
        remote_port=args.remote_port,
    )
    rule = FirewallRule(
        id=rule_id,
        action=args.action,
        direction=args.direction,
        protocol=args.protocol,
        remote_ip=args.remote_ip,
        local_port=args.local_port,
        remote_port=args.remote_port,
        description=args.description,
        enabled=not args.disabled,
    )
    store.upsert(rule)
    print(f"Saved rule {rule.id} to {store.path}")
    if args.apply:
        return apply_rule_to_backend(rule, dry_run=args.dry_run)
    if args.dry_run:
        return print_rule_commands(rule, delete=False)
    return 0


def remove_rule(args: argparse.Namespace, store: RuleStore) -> int:
    removed, _ = store.remove(args.id)
    if removed is None:
        print(f"Rule not found: {args.id}", file=sys.stderr)
        return 2
    print(f"Removed saved rule {removed.id} from {store.path}")
    if args.apply or args.dry_run:
        return apply_rule_to_backend(removed, dry_run=args.dry_run, delete=True)
    return 0


def apply_saved_rules(args: argparse.Namespace, store: RuleStore) -> int:
    rules = [rule for rule in store.load() if rule.enabled]
    if not rules:
        print(f"No enabled rules in {store.path}")
        return 0
    status = 0
    for rule in rules:
        status = max(status, apply_rule_to_backend(rule, dry_run=args.dry_run))
    return status


def print_rule_commands(rule: FirewallRule, delete: bool = False) -> int:
    backend = detect_backend()
    commands = backend.delete_commands(rule) if delete else backend.add_commands(rule)
    for result in apply_commands(commands, dry_run=True):
        print(result.display_command())
    return 0


def apply_rule_to_backend(rule: FirewallRule, dry_run: bool = False, delete: bool = False) -> int:
    backend = detect_backend()
    if backend.requires_admin() and not is_admin() and not dry_run:
        print(
            f"{backend.name} needs an elevated shell. Re-run as administrator/root or use --dry-run.",
            file=sys.stderr,
        )
        return 3
    commands = backend.delete_commands(rule) if delete else backend.add_commands(rule)
    status = 0
    for result in apply_commands(commands, dry_run=dry_run):
        print(result.display_command())
        if result.stdout:
            print(result.stdout.rstrip())
        if result.stderr:
            print(result.stderr.rstrip(), file=sys.stderr)
        status = max(status, result.returncode)
    return status


def _rules_table(rules: list[FirewallRule]) -> str:
    rows = [["ID", "State", "Action", "Dir", "Proto", "Remote IP", "Local", "Remote", "Description"]]
    for rule in rules:
        rows.append(
            [
                rule.id,
                "enabled" if rule.enabled else "disabled",
                rule.action,
                rule.direction,
                rule.protocol,
                rule.remote_ip or "any",
                str(rule.local_port or "any"),
                str(rule.remote_port or "any"),
                rule.description or "-",
            ]
        )
    widths = [max(len(row[index]) for row in rows) for index in range(len(rows[0]))]
    lines = []
    for row_index, row in enumerate(rows):
        lines.append("  ".join(value.ljust(widths[index]) for index, value in enumerate(row)))
        if row_index == 0:
            lines.append("  ".join("-" * width for width in widths))
    return "\n".join(lines)


if __name__ == "__main__":
    raise SystemExit(main())
