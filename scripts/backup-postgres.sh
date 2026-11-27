#!/usr/bin/env bash
set -euo pipefail
: "${POSTGRES_PASSWORD:?Set POSTGRES_PASSWORD}"
BACKUP_DIR="${BACKUP_DIR:-./backups}"
mkdir -p "$BACKUP_DIR"
STAMP="$(date -u +%Y%m%dT%H%M%SZ)"
FILE="$BACKUP_DIR/ashkanerp_${STAMP}.sql.gz"
export PGPASSWORD="$POSTGRES_PASSWORD"
pg_dump -h "${POSTGRES_HOST:-localhost}" -p "${POSTGRES_PORT:-5432}" -U "${POSTGRES_USER:-ashkanerp}" -d "${POSTGRES_DB:-ashkanerp}" | gzip > "$FILE"
echo "Backup created: $FILE"
