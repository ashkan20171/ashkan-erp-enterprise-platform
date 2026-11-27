#!/usr/bin/env bash
set -euo pipefail
mkdir -p /backups
while true; do
  stamp=$(date -u +%Y%m%dT%H%M%SZ)
  file="/backups/ashkanerp-${stamp}.dump"
  pg_dump -Fc -f "$file"
  sha256sum "$file" > "${file}.sha256"
  find /backups -type f -name 'ashkanerp-*.dump' -mtime +"${BACKUP_RETENTION_DAYS:-14}" -delete
  find /backups -type f -name 'ashkanerp-*.sha256' -mtime +"${BACKUP_RETENTION_DAYS:-14}" -delete
  sleep 21600
done
