# boothconnect
White-label event and trade show lead capture

## Local delivery

The pilot is a Django application with PostgreSQL configuration and a SQLite
fallback for local tests. It provides Django admin event/workspace/lead review,
the mobile inquiry route `/e/<event-slug>/`, and `/health/`.

```sh
cp .env.example .env
docker compose up -d --build
docker compose ps
docker compose logs --tail=50 app
```

The database must report `healthy` before an application service connects.
See [docs/LOCAL_DELIVERY.md](docs/LOCAL_DELIVERY.md) for verified scope and
runtime limitations.
