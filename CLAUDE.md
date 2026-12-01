# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project status

HOMEEASE: a product showcase and lead-generation website for home products. The goal is to turn visitors into enquiries (WhatsApp / Enquire Now form) and to be found on Google. It is **not** an e-commerce site: no cart, payments or customer accounts unless a later phase adds them.

Phases 0 (skeleton), 1 (content models + admin, themed with Django Unfold) and 2 (public pages) are done. Next is Phase 3, the enquiry form. `main_plan.md` is the roadmap: stack, target layout, models, page structure, phases and verification. Read it before starting work. Before each phase, write a `plan/plan_<n>_<name>.md` sub-plan and link it from the index at the bottom of `main_plan.md`. Follow the phase order there.

## Commands (Docker Compose is the dev environment)

```bash
cp .env.example .env                                     # first time only
docker compose up                                        # web :8000, db (host port 5435), tailwind watcher, mailpit :8025
docker compose run --rm web python manage.py migrate
docker compose run --rm web python manage.py seed_demo   # 3 placeholder products; idempotent; refuses when DEBUG is off
docker compose run --rm web python manage.py createsuperuser   # admin at /admin/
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

## Architecture

- Apps live under `apps/` with short labels (`name = "apps.catalog"`, `label = "catalog"`). `common/` is a plain package (not an installed app) holding `TimeStampedModel`, `MaxFileSizeValidator` (`MAX_IMAGE_MB`/`MAX_PDF_MB`), the `/health/` view, and admin helpers (`BaseModelAdmin`, `thumbnail()`).
  - `catalog`: `Product` with ordered inlines `ProductImage`, `ProductFeature` and `ProductSpec` (`related_name` `images`/`features`/`specs`). A product only shows on the site when `is_published`. `youtube_video_id()` parses and validates `video_url`, and `Product.youtube_id` feeds the embed. Public views: `/products/` and `/products/<slug>/` (drafts 404). `seed_demo` lives here and also seeds placeholder page sections and home text.
  - `pages`: `SiteSettings` is a single row (always `pk=1`; use `SiteSettings.load()`, never `.objects.create`). The `site_settings` context processor exposes it to every template as `site`, so any view that renders a template hits the DB, and its tests need `django_db`. `GalleryItem` (published by default) and `Testimonial` (hidden by default; only real customer feedback). `PageSection` holds the admin-editable text of the Home "Why HOMEEASE" block, About and Technology (`page` = `why`/`about`/`technology`); `SiteSettings.hero_text`/`story_teaser` hold the home intro and story. Views: home, technology, gallery (`?category=`), about, contact.
  - `enquiries`: `Enquiry`, newest first, status new/contacted/closed. In the admin, the customer's fields are read-only on existing rows, and the CSV export escapes formula-like cells (`csv_safe`). `DayRangeFilter` wraps Unfold's `RangeDateFilter` so the "to" date includes that whole day (`__date` lookups); `new_enquiry_badge` feeds the sidebar count of New enquiries.
- **Every image field has a required alt-text field** (`ProductImage.alt_text`, `GalleryItem.alt_text`; `Product.clean()` requires `hero_image_alt` when `hero_image` is set). Keep this for any new image field.
- **Admin uses Django Unfold** (`UNFOLD` in `config/settings/base.py`; `unfold` apps must stay before `django.contrib.admin`).
  - Every ModelAdmin subclasses `common.admin.BaseModelAdmin` (an Unfold `ModelAdmin` with `warn_unsaved_form` and URL fields assuming `https`), and every inline subclasses `unfold.admin.TabularInline`/`StackedInline`. Plain `django.contrib.admin` classes render unstyled.
  - Unfold merges a class's `formfield_overrides` into its own widget overrides at init, so overriding one key (e.g. `URLField`) keeps the styled widgets.
  - The sidebar is hand-written in `UNFOLD["SIDEBAR"]["navigation"]` (`show_all_applications` is off), so **add every new admin model there**.
  - Ordering is drag-and-drop: `ordering_field = "sort_order"` + `hide_ordering_field = True` on lists and inlines (`catalog.admin.SortableInline`). Unfold adds the field to `list_display`/`list_editable` itself, so don't list it.
  - `User`/`Group` are re-registered in `apps/pages/admin.py` with Unfold's forms.
- Admin copy is for non-developers: plain verbose names and help text.
- After `docker compose build`, run `docker compose up -d web` to recreate the container. `restart` keeps the old image.
- **Public templates** (`templates/`): `base.html` (sticky header, `<details>` mobile menu with no JS, footer, floating WhatsApp button), `includes/` (nav, product card, page header, `enquiry_cta.html`), `icons/` (inline SVG; pass `cls`). Tags in `apps/pages/templatetags/site_tags.py`: `{% main_nav %}`, `{% whatsapp_href [product_name] as var %}` (returns "" when no number is set; views pass `whatsapp_product` so the floating button names the product), and `|tel_href`. Product pages must keep the fixed section order (a test checks it). **`includes/enquiry_cta.html` is the placeholder that Phase 3 replaces with the enquiry form.** `500.html` is standalone: no `base.html`, no `site`, no DB.
- Tailwind class names must appear whole in templates or Python. Don't build them across template tags (write `{% if x %}lg:grid-cols-4{% else %}lg:grid-cols-3{% endif %}`). Shared component classes (`btn`, `btn-primary`, `page-container`, `section-title`, `eyebrow`, `richtext`) live in `assets/tailwind/input.css`. Admin text is rendered with `|linebreaks` inside `.richtext`.
- **Images:** `common/images.py` `webp(source, width)` gives imagekit `ImageSpecField` renditions (auto-rotated, RGB, WebP, no upscaling): `Product.hero_card`/`hero_large`, `ProductImage.card`/`large`, `GalleryItem.card`/`large`, `PageSection.image_web`. Always guard with `{% if obj.image %}` before touching a rendition. Renditions are generated on first request under `media/CACHE/`.
- Media: `MEDIA_ROOT=media/` is served by `config/urls.py` only when `DEBUG` is on. Production moves media to S3 in Phase 5 (imagekit will then need a shared cache, so it doesn't check S3 on every request).
- Tests: test settings use a dummy cache, because imagekit otherwise remembers rendition files from an earlier test's tmp media folder. The root `conftest.py` has an autouse fixture that sends uploads to a tmp `MEDIA_ROOT`, plus `image_file()` (a tiny PNG) and `admin_client_logged_in`. Import `Testimonial` under another name in tests (e.g. `as Quote`), because pytest tries to collect any `Test*` name.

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
