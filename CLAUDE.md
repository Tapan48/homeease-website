# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project status

HOMEEASE: a product showcase and lead-generation website for home products. The goal is to turn visitors into enquiries (WhatsApp / Enquire Now form) and to be found on Google. It is **not** an e-commerce site: no cart, payments or customer accounts unless a later phase adds them.

Phase 0 (skeleton) is done: a "Hello HOMEEASE" page, `/health/`, Docker, Tailwind, tests and CI. `main_plan.md` is the roadmap: stack, target layout, models, page structure, phases and verification. Read it before starting work. Before each phase, write a `plan/plan_<n>_<name>.md` sub-plan and link it from the index at the bottom of `main_plan.md`. Follow the phase order there.

## Commands (Docker Compose is the dev environment)

```bash
cp .env.example .env                                     # first time only
docker compose up                                        # web :8000, db (host port 5435), tailwind watcher, mailpit :8025
docker compose run --rm web python manage.py migrate
docker compose run --rm web python manage.py makemigrations --check --dry-run   # drift check
docker compose run --rm web pytest --cov                 # full suite; fails under 90% coverage
docker compose run --rm web pytest apps/pages/tests/test_views.py::test_home_renders
docker compose run --rm web sh -c 'ruff check . && ruff format --check .'
docker build --target production -t homeease .           # production image (gunicorn, non-root)
```

- Settings are split `config/settings/{base,dev,test,prod}.py`; env comes from `.env`. `manage.py` defaults to dev, `wsgi.py`/`asgi.py` to prod. pytest forces `--ds=config.settings.test` via `addopts`; don't put `DJANGO_SETTINGS_MODULE` in `.env`.
- Tests need Postgres (the `db` service), so run them through Compose. CI does the same with a Postgres service.
- Tailwind v4 standalone CLI, no Node. The source is `assets/tailwind/input.css`, which must stay **outside** `static/` or `collectstatic` breaks on its `@import`. The output `static/css/site.css` is git-ignored: the `tailwind` Compose service rebuilds it in dev, and the Dockerfile's `tailwind` stage builds it for production. The `@source` lines in `input.css` list which folders are scanned for class names; add new template locations there.
- Pre-commit hooks (ruff, whitespace, YAML) are installed from `.venv` (`.venv/bin/pre-commit run --all-files`).
- New dependencies go in `requirements.txt` (runtime) or `requirements-dev.txt`, pinned. Then rebuild with `docker compose build`.

## Decisions to keep (ask before changing)

- **Stack:** Django with **server-rendered templates**, not a React SPA, because SEO is a core requirement. **No Celery/Redis**: send enquiry emails synchronously, always *after* the enquiry is saved, so a mail failure never loses a lead.
- **Conventions:** follow `../ticket_booking_api` (see its `CLAUDE.md`). That means split settings `config/settings/{base,dev,test,prod}.py`, `apps/` with short app labels, `common/`, Docker Compose as the dev environment, ruff + pre-commit, and its `deploy/` and CI setup as the template.
- **Who edits the content:** non-developers (the product owner and the site maintainer) manage all content through the Django admin. Admin usability is part of every content feature.
- **Content rules:**
  - product pages use the fixed sequence defined in `main_plan.md`
  - only factual product claims, no superlatives
  - alt text on every image
  - no autoplay or heavy animation
  - mobile-first design (375px)

## Git workflow

- Conventional Commits, as in `../ticket_booking_api`: `feat(catalog): add Product model and admin`, `fix(enquiries): …`, `test: …`, `docs: …`, `ci: …`, `deploy: …`. Imperative, lowercase, no trailing period. No `Co-Authored-By` or other AI attribution trailers.
- One branch per phase (`phase-<n>-<name>`, e.g. `phase-1-content-models`), merged into `main` through a pull request once CI passes and the phase's "done when" is met. Mark the phase done in `main_plan.md` in the same merge. `main` must always work, because after Phase 5 every push to `main` deploys to production.
- Small commits, one logical step each. Tests and `ruff check`/`ruff format --check` must pass before every commit (pre-commit enforces this once Phase 0 sets it up).
- Never commit `.env`, `media/`, backups, or any AWS or SMTP credentials.
- Commit as you go without asking. Push, or create a GitHub remote, only when the user asks.
