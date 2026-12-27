import unittest
from unittest.mock import patch

from network_guard.cli import block_ip, build_parser
from network_guard.center import CHECKS


class CliTests(unittest.TestCase):
    def test_block_defaults_to_dry_run(self):
        with patch("network_guard.cli.run_command") as run:
            self.assertEqual(block_ip("203.0.113.10", apply=False), 0)
            run.assert_not_called()

    def test_block_rejects_invalid_address(self):
        self.assertEqual(block_ip("not-an-ip", apply=False), 2)

    def test_parser_accepts_apply_flag(self):
        args = build_parser().parse_args(["block", "203.0.113.10", "--apply"])
        self.assertTrue(args.apply)

    def test_fleet_checks_are_allowlisted(self):
        self.assertIn("interfaces", CHECKS)
        self.assertNotIn("shell", CHECKS)

    def test_menu_command_is_available(self):
        args = build_parser().parse_args(["menu"])
        self.assertEqual(args.command, "menu")

    def test_policy_command_is_available(self):
        args = build_parser().parse_args(["policy"])
        self.assertEqual(args.command, "policy")

    def test_dashboard_options_are_available(self):
        args = build_parser().parse_args(["dashboard", "--watch", "--interval", "1"])
        self.assertTrue(args.watch)
        self.assertEqual(args.interval, 1)

    def test_axm_net_cli_banner_is_available(self):
        from network_guard.animations import banner

        self.assertTrue(callable(banner))

    def test_category_animation_is_available(self):
        from network_guard.animations import category_intro

        self.assertTrue(callable(category_intro))

    def test_advanced_commands_are_available(self):
        self.assertEqual(build_parser().parse_args(["diagnostics", "--output", "json"]).output, "json")
        self.assertEqual(build_parser().parse_args(["firewall", "list"]).firewall_command, "list")
        self.assertEqual(build_parser().parse_args(["settings", "show"]).config_command, "show")
        args = build_parser().parse_args(["logs", "--unit", "ssh.service", "--lines", "10"])
        self.assertEqual(args.lines, 10)
        args = build_parser().parse_args(["monitor", "--once", "--interval", "5"])
        self.assertTrue(args.once)
        args = build_parser().parse_args(["fleet", "run", "identity", "--parallel", "4", "--retries", "2"])
        self.assertEqual((args.parallel, args.retries), (4, 2))


if __name__ == "__main__":
    unittest.main()
