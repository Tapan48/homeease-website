from .base import *  # noqa: F403

DEBUG = False

PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]

EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"

# collectstatic never runs in tests; don't make whitenoise scan a missing STATIC_ROOT.
WHITENOISE_AUTOREFRESH = True

# Each test gets a fresh MEDIA_ROOT (conftest.py), so imagekit must not remember
# "this WebP file already exists" from an earlier test.
CACHES = {"default": {"BACKEND": "django.core.cache.backends.dummy.DummyCache"}}
# django-ratelimit needs a cache that actually counts; keep it separate from the dummy default.
CACHES["ratelimit"] = {"BACKEND": "django.core.cache.backends.locmem.LocMemCache"}
RATELIMIT_USE_CACHE = "ratelimit"
