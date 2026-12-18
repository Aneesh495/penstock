import unittest
import subprocess
import sys
import tempfile
import os

class TestCLIWorkflows(unittest.TestCase):
    def test_cli_without_command_prints_usage_outside_the_checkout(self):
        repo_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
        cli_file = os.path.join(repo_dir, "python", "penstock", "cli.py")
        with tempfile.TemporaryDirectory() as directory:
            result = subprocess.run([sys.executable, cli_file], cwd=directory,
                                    capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("usage:", result.stdout)
        self.assertIn("demo", result.stdout)
        self.assertEqual(result.stderr, "")

    def test_cli_demo_water_hammer(self):
        repo_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
        cmd = [sys.executable, "python/penstock/cli.py", "demo", "--scenario", "water-hammer"]
        res = subprocess.run(cmd, cwd=repo_dir, capture_output=True, text=True)
        self.assertEqual(res.returncode, 0)
        self.assertIn("PROTECTED: AIR VESSEL DAMPING", res.stdout)
        self.assertIn("UNPROTECTED: WATER HAMMER OVERPRESSURE", res.stdout)

    def test_cli_surge_flags_select_only_the_requested_trace(self):
        repo_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
        base = [sys.executable, "python/penstock/cli.py", "demo", "--scenario", "water-hammer"]
        for flag, expected, omitted in (
            ("--surge-protection", "PROTECTED: AIR VESSEL DAMPING", "UNPROTECTED: WATER HAMMER OVERPRESSURE"),
            ("--no-surge-protection", "UNPROTECTED: WATER HAMMER OVERPRESSURE", "PROTECTED: AIR VESSEL DAMPING"),
        ):
            with self.subTest(flag=flag):
                result = subprocess.run(base + [flag], cwd=repo_dir, capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn(expected, result.stdout)
                # Match the plot heading, not the shared PROTECTED substring.
                headings = [line.strip() for line in result.stdout.splitlines()]
                self.assertNotIn(omitted, headings)

    def test_cli_rejects_water_hammer_only_flags_in_dma_leak_demo(self):
        repo_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
        base = [sys.executable, "python/penstock/cli.py", "demo", "--scenario", "dma-leak"]
        for flag in ("--surge-protection", "--no-surge-protection"):
            with self.subTest(flag=flag):
                result = subprocess.run(base + [flag], cwd=repo_dir, capture_output=True, text=True)
                self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
                self.assertIn("requires --scenario water-hammer", result.stderr)
                self.assertEqual(result.stdout, "")

    def test_cli_solve_never_reports_success_without_solving(self):
        repo_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
        cmd = [sys.executable, "python/penstock/cli.py", "solve",
               "--network", "examples/two_reservoir_gravity.inp"]
        res = subprocess.run(cmd, cwd=repo_dir, capture_output=True, text=True)
        self.assertEqual(res.returncode, 2, res.stdout + res.stderr)
        self.assertIn("solve is not implemented", res.stderr)

    def test_cli_demo_dma_leak(self):
        repo_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
        cmd = [sys.executable, "python/penstock/cli.py", "demo", "--scenario", "dma-leak"]
        res = subprocess.run(cmd, cwd=repo_dir, capture_output=True, text=True)
        self.assertEqual(res.returncode, 0)
        self.assertIn("LEAK LOCALIZED ACCURATELY", res.stdout)

if __name__ == "__main__":
    unittest.main()
