import json
import shutil

from pathlib import Path
from datetime import datetime, timedelta


BASE_DIR = Path(__file__).resolve().parent.parent
REPORT_DIR = BASE_DIR / "reports"
ARCHIVE_DIR = REPORT_DIR / "archive"
CONFIG_FILE = BASE_DIR / "config" / "reporting.json"


def archive_reports(json_path, html_path):

    config = json.loads(CONFIG_FILE.read_text())

    if not config.get("archive_enabled", True):
        print("[INFO] Report archiving disabled")
        return

    retention = config.get("retention_days", 30)

    if type(retention) is not int or retention < 1:
        raise ValueError("retention_days must be a positive integer")

    now = datetime.now().astimezone()

    date_dir = ARCHIVE_DIR / now.strftime("%Y-%m-%d")
    date_dir.mkdir(parents=True, exist_ok=True)

    timestamp = now.strftime("%H%M%S_%f")

    for source in (json_path, html_path):
        destination = date_dir / (
            f"system-report_{timestamp}{source.suffix}"
        )

        shutil.copy2(source, destination)
        print(f"[OK] Archived: {destination}")

    cutoff = now.date() - timedelta(days=retention - 1)
    removed = 0

    for folder in ARCHIVE_DIR.iterdir():

        if folder.is_symlink() or not folder.is_dir():
            continue

        try:
            folder_date = datetime.strptime(
                folder.name, "%Y-%m-%d"
            ).date()
        except ValueError:
            continue

        if folder_date < cutoff:
            for file in folder.glob("system-report_*"):
                if file.is_file() and file.suffix in (".json", ".html"):
                    file.unlink()
                    removed += 1

            if not any(folder.iterdir()):
                folder.rmdir()

    print(f"[OK] Retention policy: {retention} days")
    print(f"[OK] Expired reports removed: {removed}")
