# HOMEEASE: Product Showcase and Lead-Generation Website — Main Plan

## Context

Dad (Sunilkumar) designs and builds home products: **Eco Anant Vastra** (a washing system), **Eco Dish Mate** (a dishwasher) and **Smart Water Systems**. A ChatGPT chat settled the site's goals:

- **Main job:** turn visitors into enquiries. The path is *understand the product → get interested → trust the company → contact (WhatsApp or Enquire Now)*.
- **Not in v1:** e-commerce. That means no cart, payments, inventory or customer accounts.
- **Customers must be able to find it:** SEO is a core requirement.
- **Trust comes from real things:** prototype photos, demo videos, factual specs, and the development story.
- **Name:** **HOMEEASE**, tagline "Innovation for Better Living / Smart Products. Easier Living." Tapan maintains the site.

`dad_project/` is empty apart from `hi.txt`. Everything below is new work.

## Recommended stack (and why)

- **Django 5.2 with server-rendered templates, not a React SPA.** Search engines index full HTML pages most reliably. The Django admin also lets Dad or Tapan add products, photos and specs without touching code. This is the stack already used in `../ticket_booking_api`.
- **Postgres** for the database, **Tailwind CSS** through the standalone CLI (no Node needed), and **Pillow** with `django-imagekit` for resized WebP images.
- **Docker Compose** for development and production, **Caddy** for automatic HTTPS, and **whitenoise** for static files. Hosted on **AWS EC2 + S3** (Mumbai); product photos stored in S3 via `django-storages[s3]` + `boto3`.
- **No Celery and no Redis.** Enquiry emails are sent directly when the form is submitted, which keeps the system small.
- **Patterns to reuse** from `../ticket_booking_api`:
  - split settings `config/settings/{base,dev,test,prod}.py`
  - django-environ `.env` handling
  - `apps/` layout with short app labels, and `common/TimeStampedModel`
  - ruff and pre-commit config
  - `deploy/` scripts (`caddy/`, `compose.sh`, `release.sh`, `backup.sh`)
  - `.github/workflows/ci.yml`
- **Plans:** this file (`main_plan.md`) is the roadmap. Before starting each phase, write a `plan/plan_<n>_<name>.md` sub-plan and link it from the index at the bottom of this file.

## Project layout (target)

```
dad_project/
├── config/settings/{base,dev,test,prod}.py
├── apps/
│   ├── catalog/     Product, ProductImage, ProductSpec, ProductFeature
│   ├── pages/       Home, Technology, About, Gallery views; SiteSettings; GalleryItem
│   ├── enquiries/   Enquiry model, form, email notification
│   └── seo/         sitemaps, robots.txt, JSON-LD template tags
├── common/          TimeStampedModel, test helpers
├── templates/       base.html, partials (header, footer, WhatsApp button), page templates
├── static/          tailwind input css, logo, favicon
├── deploy/  plan/  docs/
└── docker-compose.yml, Dockerfile, requirements*.txt, pyproject.toml, CLAUDE.md
```

---

## Part A: Non-code track (runs alongside the code; Dad and Tapan own it)

Real content is what makes the site convincing, so start this first.

1. **Name and domain:** check that `homeease.in` and `homeease.com` are available, and run a trademark search on the IP India site. Buy the domain.
2. **Business email:** set up `info@homeease.in` with Zoho Mail (free tier) or Google Workspace.
3. **WhatsApp Business:** set up a dedicated business number.
4. **Photos for each product:** front, side/rear, internal mechanism, control panel, product in operation, and close-ups.
5. **Videos:** a 60–90 second demo per product. For Eco Anant Vastra: load clothes → fill water → drum movement → washing → heating → rinsing → result. Upload to YouTube; the site embeds them.
6. **Copy for each product, in this order:** Problem → Solution → How it works → Features → Specs. Use only factual claims, with no "world's best" wording.
7. **Other copy:** the About Us story (design, development and testing journey), the address, and a PDF brochure if one exists.

---

## Part B: Code phases

### Phase 0: Skeleton
- `git init`, Django project, Compose stack (`web`, `db`, and `mailpit` for the dev inbox), split settings, `.env.example`, ruff, pytest with pytest-django, and pre-commit.
- Tailwind standalone CLI wired into the Dockerfile build, plus a watch command for dev.
- `README.md`, and update `CLAUDE.md` with the real commands.
- **Done when:** `docker compose up` serves a "Hello HOMEEASE" page and `pytest` and `ruff` pass.

### Phase 1: Content models and admin (the content-management layer)
- **`catalog.Product`:** `name`, `slug`, `tagline`, `summary`, `problem`, `solution`, `how_it_works`, `hero_image`, `video_url` (YouTube), `brochure` (FileField, PDF), `is_featured`, `is_published`, `sort_order`, `seo_title`, `seo_description`.
- **`ProductImage`** (`image`, `alt_text`, `caption`, `order`), **`ProductFeature`** (`title`, `text`, `order`) and **`ProductSpec`** (`label`, `value`, `order`). All are admin inlines on Product.
- **`pages.SiteSettings`** (a single editable record): `phone`, `whatsapp_number`, `email`, `address`, map embed, and social links. It is available to every page through a context processor.
- **`pages.GalleryItem`** (`image`, `title`, `category`: prototype / testing / installation) and **`Testimonial`** (hidden until real ones exist).
- **`enquiries.Enquiry`:** `name`, `phone`, `email`, `city`, `product` (optional FK), `message`, `source_page`, `status` (new / contacted / closed), and `notes`.
- **Admin polish:** image thumbnails, drag ordering via `sort_order`, list filters, and enquiry status filtering and CSV export.
- **`seed_demo` command** (idempotent): creates the three products with placeholder text, so pages render before real content arrives.
- **Done when:** a product with images, specs and features can be created fully in the admin.

### Phase 2: Public pages (mobile-first)
- **`base.html`:**
  - sticky header (logo and nav: Home, Products, Technology, Gallery, About, Contact)
  - a floating **WhatsApp button** on every page (`https://wa.me/<number>?text=...`)
  - an **Enquire Now** button in the header
  - footer with contact details
- **Home:**
  - hero with the tagline and two buttons ("Explore Our Products" and "Contact Us")
  - featured products
  - a "Why HOMEEASE" block with three or four factual points
  - a short development-story teaser
  - a final call to action
- **Products list:** product cards.
- **Product detail**, following the sequence from the chat: Hero → Problem → Solution → How it works → Features → Specifications table → Photo gallery → Video → Brochure download → inline enquiry form with this product preselected. The WhatsApp link is pre-filled with "I'm interested in <product>".
- **Other pages:** Technology (design and development, control systems, innovation), Gallery (filtered by category), About, Contact (form, map and details), and custom 404 and 500 pages.
- **Images:** responsive WebP versions generated by imagekit, `loading="lazy"`, and alt text on every image.
- **Done when:** every page looks right at 375px, tablet and desktop widths, with no animation clutter and no autoplay.

### Phase 3: Enquiry flow
- A Django `EnquiryForm` used on Contact and on each product page.
- **Spam protection:** a honeypot field, `django-ratelimit` (for example 5 per hour per IP), and server-side validation of Indian phone numbers.
- **On a valid submit:**
  - save the `Enquiry`
  - send a notification email to the owner (`EMAIL_URL` via SMTP: Zoho or Brevo)
  - redirect to a thank-you page that offers "Chat on WhatsApp now"
- A failed email must not lose the enquiry: save first, and log any email error.
- **Done when:** a submission appears in the admin and the email arrives in mailpit.

### Phase 4: SEO and performance
- **Per-page tags:** `<title>` and meta description (from `seo_*` fields, with fallbacks), canonical URL, and OpenGraph/Twitter tags (so WhatsApp link previews show a product image).
- **Discovery:** `sitemap.xml` (`django.contrib.sitemaps`: static pages and published products) and `robots.txt`.
- **Structured data:** JSON-LD for `Organization`/`LocalBusiness` on every page and `Product` on product pages.
- **Content:** keyword-aware headings and slugs (`/products/eco-anant-vastra/`), using the search terms from the chat: "water-saving washing machine India", "compact dishwasher India", and so on.
- **Performance:** gzip/brotli through Caddy, long cache headers on static files, and compressed images.
- **Done when:** Lighthouse (mobile) scores at least 90 on Performance, SEO and Accessibility.

### Phase 5: Deploy on AWS (EC2 + S3), starting small
- **Cost at start:** only the domain (~₹700–900/year). AWS runs on new-account credits (~6 months), then ~$10–13/month. Set an **AWS Budget alert at $15/month** on day one.
- **AWS services used:**
  - **EC2** t4g.micro (ARM, 1 GB + 2 GB swap), Ubuntu 24.04, Mumbai (`ap-south-1`): runs Compose (`caddy` + `web` + `db`).
  - **Elastic IP:** a fixed address for the server.
  - **S3:** `homeease-media` (product photos/PDFs, public-read on `media/*` only) and `homeease-backups` (private, nightly `pg_dump`, deleted after 30 days).
  - **ECR:** stores the app's Docker image (built for arm64 on GitHub Actions, not on the server).
  - **IAM:** an EC2 instance role (S3, ECR pull, SSM) and a GitHub OIDC role (ECR push, SSM run). **No AWS keys stored anywhere.**
  - **SSM:** server login and deploys. The security group opens only ports 80 and 443, with **no SSH**.
  - **CloudWatch + Budgets:** an alarm if the server goes down, and a bill alert.
- **DNS:** the domain seller's free DNS: an A record for `homeease.in`/`www` pointing at the Elastic IP, plus Zoho MX/SPF/DKIM. Caddy issues the HTTPS certificates for free.
- **First deploy:** run `migrate`, then `load_catalog` to add the 6 categories and 19 products as drafts. The owner then writes each product's text, uploads photos and publishes. Never run `seed_demo` on the live site.
- **Deploy flow:** push to `main` → GitHub Actions (ruff + pytest) → build image → ECR → SSM command on EC2: pull, migrate, restart.
- **Reuse:** adapt `../ticket_booking_api/deploy/` (`caddy/`, `compose.sh`, `release.sh`, `backup.sh` → uploads to S3) and `../ticket_booking_api/.github/workflows/ci.yml`. Their SSH steps become SSM.
- **Security basics:** MFA on the AWS root account, and a separate admin user for daily work.
- **Document** every console step in `docs/aws-setup.md`.
- **Later, if needed:** t4g.small for more memory, Route 53 for DNS, or moving the same Compose setup to Oracle Cloud's free server when the credits end.
- **Done when:** `https://homeease.in` loads (and `www` redirects), admin-uploaded photos load from S3, a production enquiry reaches the owner's inbox, a push to `main` auto-deploys, last night's backup is in S3 and restores locally, and the budget alert and down alarm are on.

### Phase 6: Launch and marketing setup
- **Google Search Console:** verify the domain, submit `sitemap.xml`, and request indexing.
- **Google Business Profile** (important for local search and Maps).
- **Analytics:** Google Analytics 4 or Plausible, tracking enquiry submits and WhatsApp clicks as conversions.
- Link WhatsApp Business and social profiles to the site.
- Hand over to Tapan: a short `docs/admin-guide.md` on adding a product, replacing photos, and handling enquiries.

### Phase 7: Later, once enquiries start (stretch, from the chat)
- A blog/articles or FAQ app (helps SEO: "how is Eco Anant Vastra different from a front-load machine?").
- Testimonials once real customers exist, a downloadable manuals section, and an online quotation request.
- Dealer login, service registration, and finally e-commerce/payments. **Build these only when there's real demand.**

---

## Verification
- **Automated tests (`pytest`):**
  - every public URL returns 200
  - draft products return 404
  - a product page shows its specs and features in order
  - an enquiry POST creates a row and sends one email (locmem backend)
  - the honeypot or rate limit blocks spam
  - `sitemap.xml` lists the published products
  - JSON-LD renders valid JSON
- **Manual checks:**
  - Chrome DevTools device mode at 375px
  - a real Android and iPhone check
  - the WhatsApp button opens a chat with the pre-filled text
- **External checks:**
  - Lighthouse at 90 or above on mobile
  - Google Rich Results Test on a product page
  - a social link preview (paste the URL into WhatsApp)
- **After deploy:**
  - an HTTPS redirect check
  - a test enquiry from production
  - Search Console reports the sitemap as read
  - photos load from the S3 URL
  - a push to `main` deploys through Actions → ECR → SSM
  - a backup restore test
  - the budget alert and EC2 alarm are active

## Suggested order and rough effort
Part A starts on day 1, alongside the code work.

| Phase | Work | Rough effort |
|---|---|---|
| 0–1 | Skeleton, models, admin | ~2–3 days |
| 2 | Public pages | ~4–5 days, the largest part |
| 3 | Enquiry flow | ~1–2 days |
| 4 | SEO and performance | ~2 days |
| 5–6 | Deploy and launch | ~3 days, plus waiting for DNS and Google verification (first AWS setup) |

The final look depends on real photos and copy from Part A. Placeholder content lets the build go ahead without them.

## Phase sub-plan index

- [Phase 0: Skeleton](plan/plan_0_skeleton.md) (done)
- [Phase 1: Content models and admin](plan/plan_1_content_models.md) (done)
- [Phase 2: Public pages](plan/plan_2_public_pages.md) (done)
- [Phase 3: Enquiry form](plan/plan_3_enquiry_form.md) (done)
- [Phase 4: SEO and performance](plan/plan_4_seo.md) (done)
