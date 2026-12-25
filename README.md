# Linux Infrastructure Automation

A lightweight Linux infrastructure monitoring, automation
and security assessment toolkit developed and tested on
Red Hat Enterprise Linux 8.10.

## Features

- Linux system health checks
- CPU, memory, disk and inode monitoring
- JSON and HTML reporting
- Jinja2-based dashboard
- Timestamped reports with 30-day retention
- Ansible automation
- Hourly reporting with systemd timers
- Read-only security assessment and recommendations
- Configuration backup with SHA-256 verification
- Python unit tests

## Technologies

- Python 3.12
- Bash
- Ansible Core
- Jinja2
- HTML / CSS
- YAML / JSON
- Systemd

## Installation

    python3.12 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt

## Usage

System health check:

    bash scripts/health-check.sh

Generate JSON and HTML reports:

    python scripts/system-report.py

Security assessment:

    python scripts/security_audit.py

Configuration backup:

    bash scripts/config-backup.sh

Ansible automation:

    ansible-playbook playbooks/health-check.yml

## Automated Reporting

Systemd service and timer examples are available in
the systemd directory.

Review installation paths before deploying the units.

Reports are generated hourly when the timer is enabled.
Archived reports are retained for 30 calendar days.

## Testing

    python -m unittest discover -s tests -v

## Security and Operational Notes

Security assessments are read-only and provide
recommendations without modifying system configurations.

Configuration backups do not perform automatic restoration.

Generated reports and backups are excluded from version control.

This project was developed for laboratory, educational
and infrastructure automation purposes.

## Tested Environment

- Red Hat Enterprise Linux 8.10
- Python 3.12
- Ansible Core 2.20
- 2 vCPU
- 2 GB RAM

## Dashboard Preview

### Infrastructure Overview

<img src="docs/screenshots/dashboard.png" width="650" alt="Infrastructure Dashboard">

### Security Assessment

<img src="docs/screenshots/security.png" width="650" alt="Security Assessment">
