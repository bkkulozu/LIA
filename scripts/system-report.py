#!/usr/bin/env python3

import json
from security_audit import collect_security
import platform
import socket
import subprocess
import shutil
import os

from datetime import datetime
from pathlib import Path
from jinja2 import Environment, FileSystemLoader, select_autoescape


os.umask(0o077)

BASE_DIR = Path(__file__).resolve().parent.parent
REPORT_DIR = BASE_DIR / "reports"
REPORT_DIR.mkdir(exist_ok=True)


def run(command):
    result = subprocess.run(
        command,
        capture_output=True,
        text=True
    )
    return result.stdout.strip()


def status(percent):
    if percent >= 90:
        return "CRITICAL"
    if percent >= 80:
        return "WARNING"
    return "OK"


def memory_info():
    values = {}

    with open("/proc/meminfo") as file:
        for line in file:
            key, value = line.split(":", 1)
            values[key] = int(value.split()[0])

    total = values["MemTotal"]
    available = values["MemAvailable"]
    used = total - available
    percent = round(used / total * 100, 1)

    return {
        "total_mb": round(total / 1024),
        "available_mb": round(available / 1024),
        "used_mb": round(used / 1024),
        "usage_percent": percent,
        "status": status(percent)
    }


def disk_info():
    disks = []

    output = run([
        "df", "-PT", "-x", "tmpfs", "-x", "devtmpfs"
    ])

    for line in output.splitlines()[1:]:
        fields = line.split(maxsplit=6)

        if len(fields) != 7:
            continue

        device, fs_type, total, used, free, usage, mount = fields
        percent = int(usage.rstrip("%"))

        disks.append({
            "device": device,
            "filesystem": fs_type,
            "mount": mount,
            "total_mb": round(int(total) / 1024),
            "available_mb": round(int(free) / 1024),
            "usage_percent": percent,
            "status": (
                "READ-ONLY"
                if fs_type in ("iso9660", "squashfs")
                else status(percent)
            )
        })

    return disks


def inode_info():
    return run(["df", "-i", "-x", "tmpfs", "-x", "devtmpfs"])


report = {
    "timestamp": datetime.now().astimezone().isoformat(),
    "hostname": socket.gethostname(),
    "os": platform.freedesktop_os_release().get("PRETTY_NAME"),
    "kernel": platform.release(),
    "architecture": platform.machine(),
    "cpu_count": os.cpu_count(),
    "uptime": run(["uptime", "-p"]),
    "load_average": list(os.getloadavg()),
    "memory": memory_info(),
    "disks": disk_info(),
    "inodes": inode_info(),
    "selinux": run(["getenforce"]) if shutil.which("getenforce") else "Unavailable",
    "failed_services": run([
        "systemctl", "--failed", "--no-legend",
        "--plain", "--no-pager"
    ]).splitlines(),
    "network_interfaces": run(["ip", "-br", "addr"]),
    "listening_ports": run(["ss", "-tuln"])
}


report["security"] = collect_security()

json_path = REPORT_DIR / "system-report.json"

json_path.write_text(
    json.dumps(report, indent=4),
    encoding="utf-8"
)



env = Environment(
    loader=FileSystemLoader([
        str(BASE_DIR / "templates"),
        str(BASE_DIR / "static")
    ]),
    autoescape=select_autoescape(
        enabled_extensions=("html", "xml", "j2")
    )
)

template = env.get_template("dashboard.html.j2")
html = template.render(report=report)

html_path = REPORT_DIR / "system-report.html"
html_path.write_text(html, encoding="utf-8")

print("[OK] System information collected")
print(f"[OK] JSON report: {json_path}")
print(f"[OK] HTML report: {html_path}")
print("[OK] Jinja2 report generation completed")

from report_archive import archive_reports

json_path.chmod(0o600)
html_path.chmod(0o600)
archive_reports(json_path, html_path)
