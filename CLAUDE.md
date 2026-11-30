# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project status

HOMEEASE: a product showcase and lead-generation website for home products. The goal is to turn visitors into enquiries (WhatsApp / Enquire Now form) and to be found on Google. It is **not** an e-commerce site: no cart, payments or customer accounts unless a later phase adds them.

**No code exists yet.** `main_plan.md` is the roadmap: stack, target layout, models, page structure, phases and verification. Read it before starting work. Before each phase, write a `plan/plan_<n>_<name>.md` sub-plan and link it from the index at the bottom of `main_plan.md`. Follow the phase order there.

There are no build, lint or test commands yet. Phase 0 creates them, and this file should then be updated with the real commands, such as running a single test.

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

- Conventional Commits, as in `../ticket_booking_api`: `feat(catalog): add Product model and admin`, `fix(enquiries): …`, `test: …`, `docs: …`, `ci: …`, `deploy: …`. Imperative, lowercase, no trailing period.
- One branch per phase (`phase-<n>-<name>`, e.g. `phase-1-content-models`), merged into `main` through a pull request once CI passes and the phase's "done when" is met. Mark the phase done in `main_plan.md` in the same merge. `main` must always work, because after Phase 5 every push to `main` deploys to production.
- Small commits, one logical step each. Tests and `ruff check`/`ruff format --check` must pass before every commit (pre-commit enforces this once Phase 0 sets it up).
- Never commit `.env`, `media/`, backups, or any AWS or SMTP credentials.
- Commit as you go without asking. Push, or create a GitHub remote, only when the user asks.
