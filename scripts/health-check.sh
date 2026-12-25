#!/usr/bin/env bash

set -euo pipefail

section() {
    printf '\n========== %s ==========\n' "$1"
}

section "SYSTEM INFORMATION"
echo "Hostname : $(hostname)"
echo "Date     : $(date '+%Y-%m-%d %H:%M:%S')"
echo "Kernel   : $(uname -r)"
echo "OS       : $(cat /etc/redhat-release)"
echo "Uptime   : $(uptime -p)"

section "CPU INFORMATION"
lscpu | grep -E '^CPU\(s\):|^Model name:|^Architecture:'

section "SYSTEM LOAD"
uptime

section "MEMORY USAGE"
free -h

section "DISK USAGE"
df -hT -x tmpfs -x devtmpfs

section "INODE USAGE"
df -i -x tmpfs -x devtmpfs

section "SELINUX STATUS"
if command -v getenforce >/dev/null 2>&1; then
    getenforce
else
    echo "SELinux tools not installed"
fi

section "FAILED SERVICES"
systemctl --failed --no-pager

section "NETWORK INTERFACES"
ip -br addr

section "LISTENING PORTS"
ss -tuln

section "HEALTH CHECK COMPLETED"
