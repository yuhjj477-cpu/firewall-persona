import unittest

from personal_firewall.models import FirewallRule, make_rule_id


class RuleModelTests(unittest.TestCase):
    def test_rule_id_is_stable(self):
        first = make_rule_id("block", "out", "tcp", "203.0.113.10", None, 443)
        second = make_rule_id("block", "out", "tcp", "203.0.113.10", None, 443)

        self.assertEqual(first, second)

    def test_rejects_invalid_port(self):
        with self.assertRaises(ValueError):
            FirewallRule(
                id="bad",
                action="block",
                direction="out",
                protocol="tcp",
                remote_port=70000,
            )

    def test_accepts_cidr_remote_ip(self):
        rule = FirewallRule(
            id="cidr",
            action="allow",
            direction="in",
            protocol="tcp",
            remote_ip="192.0.2.0/24",
        )

        self.assertEqual(rule.remote_ip, "192.0.2.0/24")

    def test_ports_require_tcp_or_udp(self):
        with self.assertRaises(ValueError):
            FirewallRule(
                id="bad-port-protocol",
                action="block",
                direction="out",
                protocol="any",
                remote_port=443,
            )


if __name__ == "__main__":
    unittest.main()
