# HOMEEASE

Product showcase and enquiry website for HOMEEASE home products. Built with Django using server-rendered pages, Postgres, and Tailwind CSS, running in Docker Compose.

The roadmap is in [main_plan.md](main_plan.md).

## Run it locally

```bash
cp .env.example .env              # first time only
docker compose up                 # site: http://localhost:8000, dev inbox: http://localhost:8025
docker compose run --rm web python manage.py migrate
docker compose run --rm web python manage.py seed_demo       # placeholder products for local work
docker compose run --rm web python manage.py createsuperuser   # admin: http://localhost:8000/admin/
```

The `tailwind` service rebuilds `static/css/site.css` whenever a template changes.

## Checks

```bash
docker compose run --rm web pytest --cov
docker compose run --rm web sh -c 'ruff check . && ruff format --check .'
```
