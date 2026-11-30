# Phase 0: Skeleton

**Goal:** an empty but complete project. `docker compose up` serves a "Hello HOMEEASE" page styled with Tailwind, and `pytest` and `ruff` pass.

## What gets built
- **Git:** `main` holds the docs. This phase is built on branch `phase-0-skeleton`.
- **Django 5.2** project, copying the layout of `../ticket_booking_api`:
  - `config/settings/{base,dev,test,prod}.py`, with env loaded by django-environ from `.env`
  - `manage.py` defaults to dev settings, `wsgi.py` and `asgi.py` to prod
  - `common/`: `TimeStampedModel` and the `/health/` check (database reachability)
  - `apps/pages`: the home view and template (the real pages come in Phase 2)
  - `templates/base.html` loads the built Tailwind CSS
- **Tailwind v4 standalone CLI** (no Node):
  - source `assets/tailwind/input.css`, output `static/css/site.css` (git-ignored, always built)
  - a `tailwind` service in Compose watches templates in dev
  - the production Docker image builds the CSS
- **Docker Compose (dev):**
  - `db`: Postgres 17, host port 5435, so it doesn't clash with `ticket_booking_api` on 5434
  - `web`: runserver on port 8000
  - `tailwind`: CSS watcher
  - `mailpit`: dev inbox at http://localhost:8025
- **Dockerfile** with `base`, `tailwind`, `development` and `production` stages. The production stage runs gunicorn as a non-root user, with static files collected and served by whitenoise.
- **Quality tools:**
  - ruff for lint and format, with the same rules as `ticket_booking_api` (no Django-REST rules)
  - pytest + pytest-django, forced to test settings; coverage must stay at 90% or above
  - pre-commit hooks
- **CI:** `.github/workflows/ci.yml` runs ruff, a migrations check, pytest against Postgres, and a production image build.
- **Docs:** `README.md`, and real commands added to `CLAUDE.md`.

## Not in this phase
- No models besides the abstract `TimeStampedModel`.
- No real page content.
- No S3 or AWS settings; those come in Phase 5.

## Done when
- `docker compose up` serves the styled "Hello HOMEEASE" page at http://localhost:8000.
- `/health/` returns `{"status": "ok"}`.
- `pytest --cov` passes at 90% or above, and `ruff check .` and `ruff format --check .` are clean.
- `docker build --target production .` succeeds, and the image runs as non-root with `staticfiles.json` present.
