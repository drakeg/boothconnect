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

`db` uses PostgreSQL 16 Alpine, a named volume (`boothconnect-postgres`),
and a `pg_isready` health check. The values in `.env` are local-only settings;
do not commit `.env` or place real credentials in documentation.

To stop the service while preserving data:

```sh
docker compose stop
```

To remove the container but preserve the named volume:

```sh
docker compose down
```

## Port contract

`LAN_PORT=8097` is the reserved LAN port for the future application service.
This repository does not yet contain an application entrypoint or HTTP health
endpoint, so no application runtime claim is made here. Once Alex adds the
runtime, the Compose service should bind `${LAN_PORT:-8097}` and expose a
container health check against its documented health endpoint.

## Verified status

At task intake, the authorized repository contained only `README.md` at commit
`ebf4e04`. This delivery layer therefore verifies the PostgreSQL dependency and
documents the application handoff contract; it does not claim Vercel, ECS,
EKS/Kubernetes, or bare-metal runtime compatibility.
