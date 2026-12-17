#!/usr/bin/env bash
set -Eeuo pipefail

# This test creates only temporary synthetic fixtures under a uniquely named
# Compose project; it never connects to BoothConnect's existing database.
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
project="boothconnect_pg19_ci_$$_$(date +%s)"
workdir="$(mktemp -d)"
compose_file="$workdir/compose.yaml"
pg_password="synthetic-test-only-$project"
cleanup() {
  docker compose -p "$project" -f "$compose_file" down --volumes --remove-orphans >/dev/null 2>&1 || true
  rm -rf "$workdir"
}
trap cleanup EXIT

cat >"$compose_file" <<'YAML'
services:
  source16:
    image: postgres:16-alpine
    environment:
      POSTGRES_USER: boothconnect
      POSTGRES_DB: boothconnect
      POSTGRES_PASSWORD: synthetic-only
    volumes:
      - source16:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U boothconnect -d boothconnect"]
      interval: 2s
      timeout: 3s
      retries: 30
  target19:
    image: postgres:19-alpine
    environment:
      POSTGRES_USER: boothconnect
      POSTGRES_DB: boothconnect
      POSTGRES_PASSWORD: synthetic-only
    volumes:
      - target19:/var/lib/postgresql
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U boothconnect -d boothconnect"]
      interval: 2s
      timeout: 3s
      retries: 30
volumes:
  source16:
  target19:
YAML

run() { docker compose -p "$project" -f "$compose_file" "$@"; }
query16() { run exec -T source16 psql -v ON_ERROR_STOP=1 -U boothconnect -d boothconnect "$@"; }
query19() { run exec -T target19 psql -v ON_ERROR_STOP=1 -U boothconnect -d boothconnect "$@"; }

echo "Synthetic test Compose project: $project"
run up -d --wait source16
query16 <<'SQL'
CREATE TABLE synthetic_events (id integer PRIMARY KEY, name text NOT NULL);
CREATE TABLE synthetic_workspaces (id integer PRIMARY KEY, event_id integer NOT NULL REFERENCES synthetic_events(id), name text NOT NULL);
CREATE TABLE synthetic_leads (id integer PRIMARY KEY, workspace_id integer NOT NULL REFERENCES synthetic_workspaces(id), name text NOT NULL, email text NOT NULL, phone text NOT NULL, message text NOT NULL, reviewed boolean NOT NULL);
INSERT INTO synthetic_events VALUES (1,'Fictional Tampa Expo');
INSERT INTO synthetic_workspaces VALUES (10,1,'Demo Booth');
INSERT INTO synthetic_leads VALUES
(101,10,'Ada Example','ada@example.test','5550101','Interested in a travel trailer',false),
(102,10,'Grace Example','grace@example.test','5550102','Request a product brochure',true),
(103,10,'Lin Example','lin@example.test','5550103','Follow up at a fictional event',false);
SQL
before="$(query16 -At -c "SELECT md5(string_agg(concat_ws('|', id, workspace_id, name, email, phone, message, reviewed), E'\\n' ORDER BY id)) FROM synthetic_leads")"
test "$(query16 -At -c 'SELECT count(*) FROM synthetic_leads')" = "3"
echo "Synthetic PostgreSQL 16 source: 3 leads checksum=$before"
run exec -T source16 pg_dump -U boothconnect -d boothconnect -Fc -f /tmp/synthetic.dump
run exec -T source16 cat /tmp/synthetic.dump >"$workdir/synthetic.dump"
test -s "$workdir/synthetic.dump"
# Validate archive before restoring. All data is fictional and isolated.
run up -d --wait target19
cat "$workdir/synthetic.dump" | run exec -T target19 pg_restore -U boothconnect -d boothconnect --no-owner --no-privileges --exit-on-error
after="$(query19 -At -c "SELECT md5(string_agg(concat_ws('|', id, workspace_id, name, email, phone, message, reviewed), E'\\n' ORDER BY id)) FROM synthetic_leads")"
test "$before" = "$after"
test "$(query19 -At -c 'SELECT count(*) FROM synthetic_leads')" = "3"
echo "Synthetic PostgreSQL 19 restore: 3 leads checksum=$after"
# Explicitly destroy and recreate only the isolated PostgreSQL 19 container.
run rm -sf target19
run up -d --wait target19
persisted="$(query19 -At -c "SELECT md5(string_agg(concat_ws('|', id, workspace_id, name, email, phone, message, reviewed), E'\\n' ORDER BY id)) FROM synthetic_leads")"
test "$before" = "$persisted"
test "$(query19 -At -c 'SELECT count(*) FROM synthetic_leads')" = "3"
echo "PostgreSQL 19 recreation: 3 leads persisted checksum=$persisted"
target_mount="$(run config --format json | python3 -c 'import json,sys; d=json.load(sys.stdin); print(d["services"]["target19"]["volumes"][0]["target"])')"
test "$target_mount" = "/var/lib/postgresql"
echo "PASS: mount=$target_mount, synthetic pg_dump/pg_restore, checksum, lead count, container recreation."
