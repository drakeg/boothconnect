"""Vercel build step: bring the production database up to date. Previews never touch it."""
import os, subprocess, sys
if os.getenv("VERCEL_ENV") == "production" and os.getenv("DATABASE_URL"):
    # Migrations need a direct connection, not the pooled one, when there is a choice.
    env = {**os.environ, "DJANGO_SECRET_KEY": "b" * 64, "DATABASE_URL": os.getenv("DATABASE_URL_UNPOOLED") or os.environ["DATABASE_URL"]}
    subprocess.run([sys.executable, "manage.py", "migrate", "--noinput"], check=True, env=env)
else:
    print("No production database on this build; migrations skipped.")
