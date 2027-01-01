import os
from pathlib import Path
from django.core.exceptions import ImproperlyConfigured
BASE_DIR = Path(__file__).resolve().parent.parent
ON_VERCEL = bool(os.getenv("VERCEL"))
SECRET_KEY = os.getenv("DJANGO_SECRET_KEY")
if not SECRET_KEY and ON_VERCEL:
    # Nothing to configure by hand: derive a stable key from the private database
    # URL that Vercel injects. Without a database nothing is stored, so a
    # throwaway key is enough to build and to show the "connect a database" page.
    import hashlib, hmac, secrets
    _seed = os.getenv("DATABASE_URL")
    SECRET_KEY = hmac.new(_seed.encode(), b"boothconnect.django.secret-key", hashlib.sha512).hexdigest() if _seed else secrets.token_hex(64)
if not SECRET_KEY or len(SECRET_KEY) < 50:
    raise ImproperlyConfigured("DJANGO_SECRET_KEY must be set to a real secret of at least 50 characters")
DEBUG = os.getenv("DEBUG", "0").lower() in {"1", "true", "yes"}
ALLOWED_HOSTS = [h.strip() for h in os.getenv("ALLOWED_HOSTS", "localhost,127.0.0.1").split(",") if h.strip()]
if ON_VERCEL:
    ALLOWED_HOSTS += [os.environ[k] for k in ("VERCEL_URL", "VERCEL_BRANCH_URL", "VERCEL_PROJECT_PRODUCTION_URL") if os.getenv(k)]
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SECURE_HSTS_SECONDS = 31536000
PUBLIC_HOST = os.getenv("PUBLIC_HOST") or os.getenv("VERCEL_PROJECT_PRODUCTION_URL", "")
INSTALLED_APPS = ["django.contrib.admin", "django.contrib.auth", "django.contrib.contenttypes", "django.contrib.sessions", "django.contrib.messages", "django.contrib.staticfiles", "leads"]
MIDDLEWARE = ["django.middleware.security.SecurityMiddleware", "whitenoise.middleware.WhiteNoiseMiddleware", "django.contrib.sessions.middleware.SessionMiddleware", "django.middleware.common.CommonMiddleware", "django.middleware.csrf.CsrfViewMiddleware", "django.middleware.clickjacking.XFrameOptionsMiddleware", "django.contrib.auth.middleware.AuthenticationMiddleware", "django.contrib.messages.middleware.MessageMiddleware"]
ROOT_URLCONF = "boothconnect.urls"
TEMPLATES = [{"BACKEND":"django.template.backends.django.DjangoTemplates","DIRS":[BASE_DIR / "templates"],"APP_DIRS":True,"OPTIONS":{"context_processors":["django.template.context_processors.request","django.contrib.auth.context_processors.auth","django.contrib.messages.context_processors.messages"]}}]
WSGI_APPLICATION = "boothconnect.wsgi.application"
if os.getenv("DATABASE_URL"):
    import urllib.parse
    u = urllib.parse.urlparse(os.environ["DATABASE_URL"])
    DATABASES = {"default": {"ENGINE":"django.db.backends.postgresql","NAME":u.path[1:],"USER":u.username,"PASSWORD":urllib.parse.unquote(u.password or ""),"HOST":u.hostname,"PORT":u.port or 5432,"OPTIONS":{k:v[0] for k,v in urllib.parse.parse_qs(u.query).items() if k in {"sslmode","channel_binding"}},"DISABLE_SERVER_SIDE_CURSORS":True}}
else:
    DATABASES = {"default": {"ENGINE":"django.db.backends.sqlite3","NAME":BASE_DIR / "db.sqlite3"}}
LANGUAGE_CODE="en-us"; TIME_ZONE="UTC"; USE_I18N=True; USE_TZ=True
STATIC_URL="static/"; STATIC_ROOT = BASE_DIR / "staticfiles"; DEFAULT_AUTO_FIELD="django.db.models.BigAutoField"
LOGIN_URL="/login/"; LOGIN_REDIRECT_URL="/"; LOGOUT_REDIRECT_URL="/login/"
DATABASE_MISSING = ON_VERCEL and not os.getenv("DATABASE_URL")
AUTH_PASSWORD_VALIDATORS = [{"NAME":"django.contrib.auth.password_validation."+n} for n in ("UserAttributeSimilarityValidator","CommonPasswordValidator","NumericPasswordValidator")] + [{"NAME":"django.contrib.auth.password_validation.MinimumLengthValidator","OPTIONS":{"min_length":12}}]
LOCAL_NETWORK_HTTP = os.getenv("LOCAL_NETWORK_HTTP", "0").lower() in {"1", "true", "yes"}
SESSION_COOKIE_SECURE = not LOCAL_NETWORK_HTTP
CSRF_COOKIE_SECURE = not LOCAL_NETWORK_HTTP
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = "same-origin"
X_FRAME_OPTIONS = "DENY"

