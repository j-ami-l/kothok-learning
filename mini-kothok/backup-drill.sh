#!/usr/bin/env bash
# Back up the database, restore it into a second database, and compare: bash backup-drill.sh
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p backups
file="backups/mini-$(date +%Y%m%d-%H%M%S).dump"
db() { docker compose exec -T db "$@"; }
count() { db psql -U admin -d "$1" -Atc "SELECT 'sources ' || (SELECT count(*) FROM source) || ', facts ' || (SELECT count(*) FROM fact) || ', versions ' || (SELECT count(*) FROM agent_version)"; }

echo "1. Back up"
db pg_dump -U admin -Fc mini > "$file"
ls -lh "$file" | awk '{print "   " $5, $9}'

echo "2. Restore into a new, empty database"
db dropdb -U admin --if-exists mini_restored
db createdb -U admin mini_restored
db pg_restore -U admin -d mini_restored --exit-on-error < "$file"

echo "3. Compare"
real=$(count mini); copy=$(count mini_restored)
echo "   real: $real"
echo "   copy: $copy"
db dropdb -U admin mini_restored
[ "$real" = "$copy" ] && echo "The backup works." || { echo "The backup is NOT complete."; exit 1; }
