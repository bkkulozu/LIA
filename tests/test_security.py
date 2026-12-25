import sys
import unittest

from pathlib import Path
from unittest.mock import patch

sys.path.insert(
    0, str(Path(__file__).resolve().parents[1] / "scripts")
)

from security_audit import collect_security


class SecurityAuditTests(unittest.TestCase):

    @patch("security_audit.run")
    def test_security_summary(self, mock_run):

        def command_output(command):
            if command[0] == "getenforce":
                return "Enforcing"

            if command[0] == "systemctl":
                return "active"

            if command[0].endswith("sshd"):
                return (
                    "permitrootlogin no\n"
                    "passwordauthentication no\n"
                    "permitemptypasswords no\n"
                    "x11forwarding no\n"
                    "maxauthtries 4\n"
                )

            return ""

        mock_run.side_effect = command_output

        report = collect_security()
        summary = report["summary"]

        self.assertEqual(report["mode"], "read-only")
        self.assertEqual(summary["total"], 9)

        self.assertEqual(
            summary["total"],
            summary["passed"]
            + summary["warnings"]
            + summary["review"]
        )

    @patch("security_audit.run", return_value="")
    def test_missing_command_output(self, mock_run):

        report = collect_security()

        self.assertGreater(
            report["summary"]["review"], 0
        )

        self.assertEqual(report["mode"], "read-only")


if __name__ == "__main__":
    unittest.main()
