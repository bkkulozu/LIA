import json
import subprocess

from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
POLICY_FILE = BASE_DIR / "config" / "security-policy.json"


def run(command):
    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=15
        )
        return result.stdout.strip()
    except (OSError, subprocess.TimeoutExpired):
        return ""


def collect_security():

    policy = json.loads(POLICY_FILE.read_text())
    checks = []

    def add(name, current, passed, recommendation):

        if not current or current == "Unknown":
            state = "REVIEW"
            recommendation = "Verify configuration manually"
        elif passed:
            state = "PASS"
            recommendation = "No action required"
        else:
            state = "WARNING"

        checks.append({
            "check": name,
            "current": current or "Unknown",
            "status": state,
            "recommendation": recommendation
        })

    def number_check(name, current, maximum, recommendation):
        try:
            passed = 0 < int(current) <= maximum
        except (ValueError, TypeError):
            current = "Unknown"
            passed = False

        add(name, current, passed, recommendation)

    selinux = run(["getenforce"])

    add(
        "SELinux Enforcement",
        selinux,
        selinux == policy["selinux_expected"],
        "Review SELinux enforcement policy"
    )

    firewall = run(["systemctl", "is-active", "firewalld"])

    add(
        "Firewall Protection",
        firewall,
        firewall == policy["firewall_expected"],
        "Review firewall service and network protection"
    )

    auditd = run(["systemctl", "is-active", "auditd"])

    add(
        "Audit Logging",
        auditd,
        auditd == policy["auditd_expected"],
        "Consider enabling system audit logging"
    )

    ssh = {}

    for line in run(["/usr/sbin/sshd", "-T"]).splitlines():
        fields = line.split(maxsplit=1)
        if len(fields) == 2:
            ssh[fields[0]] = fields[1]

    ssh_checks = [
        (
            "SSH Root Login",
            "permitrootlogin",
            "ssh_permit_root_login",
            "Consider disabling direct root login after verifying alternative access"
        ),
        (
            "SSH Password Authentication",
            "passwordauthentication",
            "ssh_password_authentication",
            "Consider SSH key-based authentication after testing access"
        ),
        (
            "SSH Empty Passwords",
            "permitemptypasswords",
            "ssh_permit_empty_passwords",
            "Consider disabling empty password authentication"
        ),
        (
            "SSH X11 Forwarding",
            "x11forwarding",
            "ssh_x11_forwarding",
            "Consider disabling X11 forwarding if not required"
        )
    ]

    for name, key, expected, recommendation in ssh_checks:
        current = ssh.get(key, "Unknown")
        add(
            name,
            current,
            current == policy[expected],
            recommendation
        )

    number_check(
        "SSH Max Authentication Attempts",
        ssh.get("maxauthtries", "Unknown"),
        policy["ssh_max_auth_tries"],
        "Review maximum SSH authentication attempts"
    )

    login_defs = {}

    try:
        for line in Path("/etc/login.defs").read_text().splitlines():
            line = line.strip()

            if not line or line.startswith("#"):
                continue

            fields = line.split()

            if len(fields) >= 2:
                login_defs[fields[0]] = fields[1]

    except OSError:
        pass

    number_check(
        "Default Password Maximum Age",
        login_defs.get("PASS_MAX_DAYS", "Unknown"),
        policy["password_max_days"],
        "Review password aging against organizational policy"
    )

    summary = {
        "total": len(checks),
        "passed": sum(c["status"] == "PASS" for c in checks),
        "warnings": sum(c["status"] == "WARNING" for c in checks),
        "review": sum(c["status"] == "REVIEW" for c in checks)
    }

    return {
        "mode": "read-only",
        "summary": summary,
        "checks": checks
    }


if __name__ == "__main__":
    print(json.dumps(collect_security(), indent=4))
