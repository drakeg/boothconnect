# BoothConnect local delivery

## Prerequisites

- Docker Engine with the Compose plugin
- A free local TCP port for PostgreSQL (default `5432`)

## Start the local dependency

```sh
cp .env.example .env
docker compose up -d db
docker compose ps
```

`db` uses PostgreSQL 19 Alpine, a named volume (`boothconnect-postgres`)
mounted at `/var/lib/postgresql`, and a `pg_isready` health check.
**Existing PostgreSQL 16 installations must not start this Compose file against the old volume.**
Read [the migration and rollback guide](POSTGRES_16_TO_19.md) and restore a verified
logical backup into a separate PostgreSQL 19 volume before cutover. The values in `.env` are local-only settings;
do not commit `.env` or place real credentials in documentation.

To stop the service while preserving data:

```sh
docker compose stop
```

To remove the container but preserve the named volume:

```sh
docker compose down
```

## Application routes

The app service binds `${LAN_PORT:-8097}` and exposes:

- `/health/` for the container health check.
- `/e/<event-slug>/` for the mobile inquiry form.
- `/e/<event-slug>/qr.png` and `/e/<event-slug>/qr.svg` for event QR codes.
- `/admin/` for authenticated event, workspace, and lead review.

Create the first owner atomically once, inside the app container:

```sh
docker compose exec app python manage.py bootstrap_owner owner@example.test
```

The command refuses to replace an existing user and generates a random password
unless one is supplied through the interactive prompt. Store that password in a
local password manager; it is never printed to repository logs or documentation.

## Port contract

`LAN_PORT=8097` is the reserved LAN port for the future application service.
The Compose app service binds `${LAN_PORT:-8097}` and checks `/health/`.

## Verified status

This delivery verifies the local Docker Compose runtime only. It does not claim
Vercel, ECS, EKS/Kubernetes, or bare-metal runtime compatibility.
