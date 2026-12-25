import json
import sys
import tempfile
import unittest

from pathlib import Path
from datetime import datetime, timedelta
from unittest.mock import patch

sys.path.insert(
    0, str(Path(__file__).resolve().parents[1] / "scripts")
)

from report_archive import archive_reports


class ArchiveTests(unittest.TestCase):

    def test_archive_and_retention(self):

        with tempfile.TemporaryDirectory() as directory:

            base = Path(directory)
            archive = base / "archive"
            config = base / "reporting.json"

            config.write_text(json.dumps({
                "archive_enabled": True,
                "retention_days": 30
            }))

            json_report = base / "system-report.json"
            html_report = base / "system-report.html"

            json_report.write_text('{"status": "OK"}')
            html_report.write_text("<html>Test</html>")

            expired_date = (
                datetime.now() - timedelta(days=31)
            ).strftime("%Y-%m-%d")

            expired = archive / expired_date
            expired.mkdir(parents=True)

            (expired / "system-report_old.json").write_text("{}")

            with patch("report_archive.ARCHIVE_DIR", archive), \
                 patch("report_archive.CONFIG_FILE", config):

                archive_reports(json_report, html_report)

                self.assertFalse(expired.exists())
                self.assertEqual(
                    len(list(archive.rglob("*.json"))), 1
                )
                self.assertEqual(
                    len(list(archive.rglob("*.html"))), 1
                )

                archive_reports(json_report, html_report)

                self.assertEqual(
                    len(list(archive.rglob("*.json"))), 2
                )
                self.assertEqual(
                    len(list(archive.rglob("*.html"))), 2
                )

                self.assertTrue(json_report.exists())
                self.assertTrue(html_report.exists())


if __name__ == "__main__":
    unittest.main()
