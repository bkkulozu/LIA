#!/usr/bin/env bash

set -euo pipefail
umask 077

BASE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CONFIG_FILE="$BASE_DIR/config/backup-files.conf"
BACKUP_DIR="$BASE_DIR/backups/$(date +%F)"
TIMESTAMP="$(date +%Y%m%d_%H%M%S_%N)"
ARCHIVE="config-backup_${TIMESTAMP}.tar.gz"

mkdir -p "$BACKUP_DIR"
chmod 700 "$BACKUP_DIR"

FILES=()

echo "========== CONFIGURATION BACKUP =========="
echo "Hostname : $(hostname)"
echo "Date     : $(date '+%Y-%m-%d %H:%M:%S')"

while IFS= read -r file || [[ -n "$file" ]]; do

    [[ -z "$file" || "$file" == \#* ]] && continue

    if [[ "$file" != /etc/* ]]; then
        echo "[SKIP] Unsupported path: $file"
        continue
    fi

    if [[ -f "$file" && ! -L "$file" ]]; then
        FILES+=("${file#/}")
        echo "[OK] Selected: $file"
    else
        echo "[SKIP] Missing or unsupported: $file"
    fi

done < "$CONFIG_FILE"

if [[ ${#FILES[@]} -eq 0 ]]; then
    echo "[ERROR] No configuration files found"
    exit 1
fi

tar -czf "$BACKUP_DIR/$ARCHIVE" -C / "${FILES[@]}"

cd "$BACKUP_DIR"

sha256sum "$ARCHIVE" > "$ARCHIVE.sha256"

echo
echo "========== INTEGRITY VERIFICATION =========="

sha256sum -c "$ARCHIVE.sha256"
tar -tzf "$ARCHIVE" > /dev/null

echo
echo "========== BACKUP SUMMARY =========="
echo "Files backed up : ${#FILES[@]}"
echo "Archive         : $BACKUP_DIR/$ARCHIVE"
echo "Archive size    : $(du -h "$ARCHIVE" | cut -f1)"
echo "Permissions     : $(stat -c '%a' "$ARCHIVE")"
echo "[OK] Configuration backup completed"
