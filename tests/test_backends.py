import unittest

from personal_firewall.backends import LinuxIptablesBackend, WindowsNetshBackend
from personal_firewall.models import FirewallRule


class BackendCommandTests(unittest.TestCase):
    def test_windows_builds_two_commands_for_both_directions(self):
        rule = FirewallRule(
            id="block-web",
            action="block",
            direction="both",
            protocol="tcp",
            remote_ip="203.0.113.10",
            remote_port=443,
        )

        commands = WindowsNetshBackend().add_commands(rule)

        self.assertEqual(len(commands), 2)
        self.assertIn("dir=in", commands[0])
        self.assertIn("dir=out", commands[1])
        self.assertIn("remoteip=203.0.113.10", commands[0])
        self.assertIn("remoteport=443", commands[1])

    def test_linux_output_rule_maps_remote_ip_to_destination(self):
        rule = FirewallRule(
            id="block-web",
            action="block",
            direction="out",
            protocol="tcp",
            remote_ip="203.0.113.0/24",
            remote_port=443,
        )

        command = LinuxIptablesBackend().add_commands(rule)[0]

        self.assertEqual(command[:4], ("iptables", "-A", "OUTPUT", "-p"))
        self.assertIn("-d", command)
        self.assertIn("203.0.113.0/24", command)
        self.assertIn("--dport", command)
        self.assertIn("443", command)
        self.assertEqual(command[-2:], ("-j", "DROP"))


if __name__ == "__main__":
    unittest.main()
