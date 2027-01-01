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

Open the site and create the owner account on the first page. Setup closes as soon as
that account exists. `python manage.py bootstrap_owner` does the same from a terminal.

## Port contract

`LAN_PORT=8097` is the reserved LAN port for the future application service.
The Compose app service binds `${LAN_PORT:-8097}` and checks `/health/`.

## Verified status

Docker Compose is for local use. The hosted version runs on Vercel; see the README.
ECS, EKS/Kubernetes and bare-metal runtimes are not verified.
