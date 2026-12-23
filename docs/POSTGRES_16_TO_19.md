# PostgreSQL 16 → 19: controlled upgrade and rollback

**Do not deploy PostgreSQL 19 directly against a PostgreSQL 16 data volume.** PostgreSQL major versions cannot read each other's database clusters. PostgreSQL 19 officially stores versioned clusters underneath `/var/lib/postgresql`; the old PostgreSQL 16 image mounted `/var/lib/postgresql/data`. Changing the mount does not convert or back up an existing cluster.

## Preconditions before PR approval

- Keep the existing PostgreSQL 16 container, image, volume and backup untouched. Never run the changed Compose file against the existing project before a separately approved cutover.
- For an existing installation, migrate to a **new named PostgreSQL 19 volume** using verified logical backup/restore. Do not directly reuse the previous volume, even after moving the mount.
- Verify free disk space, extension compatibility, credentials, application migrations, app driver support, backup storage permissions and expected record counts. Preserve the backup outside Docker volumes, not in Git or CI logs.
- Plan a maintenance window and stop writes before a final consistent backup. A synthetic test is not permission to move actual customer data.

## Synthetic migration rehearsal

Run from the repository root:

```sh
bash scripts/pg19-synthetic-migration-test.sh
```

The test uses a unique temporary Compose project, private fresh PostgreSQL 16 and PostgreSQL 19 volumes, and no published ports. It creates fictional event/workspace data and three synthetic leads, creates a custom-format PostgreSQL 16 `pg_dump`, restores it on the new PostgreSQL 19 volume with `pg_restore`, compares lead counts and deterministic hashes, removes/recreates only the isolated PostgreSQL 19 container, and verifies persistence. The test deletes its synthetic containers/volumes on exit. It never connects to the existing BoothConnect database or volume.

Observed on 2026-12-17 with Docker Engine 29.10.1:

```text
Synthetic PostgreSQL 16 source: 3 leads checksum=8b20b77c01fe06decd2691a9dab84608
Synthetic PostgreSQL 19 restore: 3 leads checksum=8b20b77c01fe06decd2691a9dab84608
PostgreSQL 19 recreation: 3 leads persisted checksum=8b20b77c01fe06decd2691a9dab84608
PASS: mount=/var/lib/postgresql, synthetic pg_dump/pg_restore, checksum, lead count, container recreation.
```

Limit: this test proves synthetic data preservation and the PG19 volume mount contract. It does not prove that all real BoothConnect application data, schema, users, extensions, or customer records will migrate successfully.

## Production upgrade runbook (not executed by this PR)

1. Record the existing PostgreSQL 16 image/digest, Compose project, volume name, table counts, migration state and recovery point. Take and verify a backup before any changes.
2. Stop new BoothConnect writes. Take a final consistent logical PostgreSQL 16 application database backup using `pg_dump -Fc`. Capture `pg_dumpall --globals-only` if additional roles/grants need migration. Secure the backup outside Docker volumes and record its checksum.
3. Initialize an **empty, independently named** PostgreSQL 19 volume in a **separate** Compose project on isolated ports. Mount it at `/var/lib/postgresql`. Never mount the existing 16 volume to PostgreSQL 19.
4. Restore with `pg_restore --exit-on-error` and role/grant flags appropriate for the environment. Check every table's row count, lead relationships and important values, roles, permissions, indexes, sequences, extensions and application migration state. Run `ANALYZE` as appropriate.
5. With writes still frozen, test the full app against the restored 19 instance: admin login, events/workspaces, public QR inquiry and lead review. Schedule cutover only when restoration and functional checks pass.
6. Switch the app's database connection at an approved maintenance time, re-enable writes, monitor health and verify fresh backups. Retain the PostgreSQL 16 backup and volume throughout the rollback window.

## Rollback

- **Before any new writes on 19:** stop the app and reconnect the app to the unchanged original PostgreSQL 16 image and volume with the old Compose configuration. Verify 16 health and records before reopening writes.
- **After new writes on 19:** reverting to the original 16 volume would lose new transactions. Freeze writes and evaluate recovery and reconciliation; never attempt an automatic PG19→PG16 volume downgrade. Escalate unless there is a proven way to preserve post-cutover writes.
- Do not run `docker compose down -v` on the existing BoothConnect project: it deletes its data volume.

## Image mount contract

| PostgreSQL image | Official data volume mount |
|---|---|
| `postgres:16-alpine` | `/var/lib/postgresql/data` |
| `postgres:19-alpine` | `/var/lib/postgresql` |

The Compose volume's logical name is retained to support *new* PostgreSQL 19 deployments. Existing 16 users must migrate into a separate fresh PostgreSQL 19 volume and only connect the application after validation. Do not treat this PR as an in-place upgrade.
