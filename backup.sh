#!/usr/bin/env bash
set -euo pipefail
mkdir -p backups
stamp=$(date -u +%Y%m%dT%H%M%SZ)
docker compose exec -T db sh -c 'pg_dump -U "$POSTGRES_USER" -d "$POSTGRES_DB" -Fc' > "backups/ccxc-${stamp}.dump"
sha256sum "backups/ccxc-${stamp}.dump" > "backups/ccxc-${stamp}.dump.sha256"
echo "Created backups/ccxc-${stamp}.dump — copy it off this computer and test a restore."
