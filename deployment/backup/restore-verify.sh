#!/usr/bin/env bash
set -euo pipefail
FILE="${1:?Usage: restore-verify.sh /backups/file.dump}"
pg_restore --list "$FILE" >/dev/null
echo "Backup archive is readable: $FILE"
