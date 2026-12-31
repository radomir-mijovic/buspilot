import sentry_sdk

from .base import *  # noqa: F403

DEBUG = False

sentry_sdk.init(
    dsn=os.environ.get("SENTRY_DSN"),  # noqa: F405
    environment=os.environ.get("SENTRY_ENV", "prod"),  # noqa: F405
    send_default_pii=True,
)

# drop empty entries, so a missing env var doesn't produce [""]
CSRF_TRUSTED_ORIGINS = [
    origin
    for origin in os.environ.get("CSRF_TRUSTED_ORIGINS", "").split(",")  # noqa: F405
    if origin
]

# nginx terminates TLS and sends X-Forwarded-Proto to the backend
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True

# nginx already sends this HSTS header; setting it here keeps Django in agreement
SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True

DJANGO_VITE = {
    "default": {
        "dev_mode": False,
        "manifest_path": BASE_DIR / "static" / "manifest.json",
    },
}
