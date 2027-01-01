# boothconnect
White-label event and trade show lead capture

## Run it on Vercel

1. Import this repository in Vercel.
2. Under **Storage**, connect a Postgres database such as Neon. Vercel sets `DATABASE_URL`.
3. Deploy, open the site, and create the owner account straight away: setup is open to
   whoever visits first, and closes after that.

There are no other settings. Production builds run the database migrations; preview builds have no
database unless you connect one, and say so. The session
key is derived from `DATABASE_URL` unless you set `DJANGO_SECRET_KEY`. For a custom domain,
add it to `ALLOWED_HOSTS` and set `PUBLIC_HOST` so new QR codes use it.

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
