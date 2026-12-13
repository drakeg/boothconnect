# boothconnect
White-label event and trade show lead capture

## Local delivery

The repository currently contains the local PostgreSQL dependency required by
the application. It uses a named Docker volume for persistence and exposes the
database on `POSTGRES_PORT` (default `5432`). The application LAN port is
reserved as `LAN_PORT=8097` in `.env.example`; an application service will be
added when the application runtime is present.

```sh
cp .env.example .env
docker compose up -d db
docker compose ps
docker compose logs --tail=50 db
```

The database must report `healthy` before an application service connects.
See [docs/LOCAL_DELIVERY.md](docs/LOCAL_DELIVERY.md) for verified scope and
runtime limitations.
