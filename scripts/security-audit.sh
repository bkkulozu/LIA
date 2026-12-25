#!/usr/bin/env bash

set -uo pipefail
export LC_ALL=C

section() {
    printf '\n========== %s ==========\n' "$1"
}

section "SECURITY AUDIT INFORMATION"
echo "Hostname : $(hostname)"
echo "Date     : $(date '+%Y-%m-%d %H:%M:%S')"

section "SELINUX STATUS"
getenforce
sestatus

section "SSH SECURITY CONFIGURATION"
if command -v sshd >/dev/null 2>&1; then
    sshd -T | grep -E \
    '^(permitrootlogin|passwordauthentication|pubkeyauthentication|maxauthtries|permitemptypasswords|x11forwarding|logingracetime) '
else
    echo "SSH server not installed"
fi

section "FIREWALL STATUS"
systemctl is-enabled firewalld
systemctl is-active firewalld

if systemctl is-active --quiet firewalld; then
    firewall-cmd --list-all
fi

section "AUDIT SERVICE"
systemctl is-enabled auditd
systemctl is-active auditd

section "PRIVILEGED ACCOUNTS"
awk -F: '$3 == 0 {print $1}' /etc/passwd

section "PASSWORD POLICY"
grep -E '^[[:space:]]*(PASS_MAX_DAYS|PASS_MIN_DAYS|PASS_WARN_AGE)' \
    /etc/login.defs

section "CRITICAL FILE PERMISSIONS"
for file in \
    /etc/passwd \
    /etc/shadow \
    /etc/group \
    /etc/gshadow \
    /etc/ssh/sshd_config \
    /etc/sudoers
do
    if [[ -e "$file" ]]; then
        stat -c '%a %U:%G %n' "$file"
    fi
done

section "FAILED LOGIN ATTEMPTS"
if command -v lastb >/dev/null 2>&1; then
    lastb -n 5
fi

section "LISTENING NETWORK PORTS"
ss -tuln

section "SECURITY AUDIT COMPLETED"
