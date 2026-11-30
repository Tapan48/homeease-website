# syntax=docker/dockerfile:1

# --- Tailwind standalone CLI (no Node). Also used as the dev CSS watcher service. ---
FROM python:3.13-slim AS tailwind
ARG TAILWIND_VERSION=4.1.11
ARG TARGETARCH
RUN case "$TARGETARCH" in arm64) tw=arm64 ;; *) tw=x64 ;; esac \
    && python -c "import urllib.request; urllib.request.urlretrieve('https://github.com/tailwindlabs/tailwindcss/releases/download/v${TAILWIND_VERSION}/tailwindcss-linux-${tw}', '/usr/local/bin/tailwindcss')" \
    && chmod +x /usr/local/bin/tailwindcss
WORKDIR /app
COPY assets/tailwind ./assets/tailwind
COPY templates ./templates
COPY apps ./apps
RUN tailwindcss -i assets/tailwind/input.css -o static/css/site.css --minify

# --- Python app ---
FROM python:3.13-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

RUN groupadd --gid 10001 app && useradd --uid 10001 --gid app --create-home app
COPY requirements.txt ./
RUN pip install -r requirements.txt
COPY --chown=app:app apps ./apps
COPY --chown=app:app common ./common
COPY --chown=app:app config ./config
COPY --chown=app:app templates ./templates
COPY --chown=app:app static ./static
COPY --chown=app:app manage.py ./

FROM base AS development
COPY requirements-dev.txt pyproject.toml conftest.py ./
RUN pip install -r requirements-dev.txt
USER app
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]

FROM base AS production
COPY --from=tailwind --chown=app:app /app/static/css/site.css ./static/css/site.css
# collectstatic does not connect to the database. These are build-only placeholders,
# never runtime credentials; secrets are injected only when containers are started.
RUN DJANGO_SETTINGS_MODULE=config.settings.prod \
    SECRET_KEY=build-only-placeholder-not-a-runtime-signing-key-0000000000 \
    DATABASE_URL=postgres://build:build@localhost/build ALLOWED_HOSTS=localhost \
    python manage.py collectstatic --noinput
USER app
EXPOSE 8000
CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "2", "--access-logfile", "-", "--error-logfile", "-"]
