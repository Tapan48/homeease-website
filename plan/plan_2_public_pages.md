# Phase 2: Public pages

**Goal:** the real website. Visitors can browse every page on a phone, tablet or desktop, and every piece of text and every photo comes from the admin.

## Pages and URLs
| URL | Page |
|---|---|
| `/` | Home: hero (tagline, intro text, "Explore our products" and "Contact us" buttons), featured products, "Why HOMEEASE" points, development-story teaser, testimonials (only if any are published), final call to action |
| `/products/` | Product cards (published only, in admin order) |
| `/products/<slug>/` | Product detail in the fixed order: Hero → Problem → Solution → How it works → Features → Specifications table → Photos → Video → Brochure → Enquire. Unpublished products return 404. |
| `/technology/` | Sections from the admin (design and development, control systems, innovation, …) |
| `/gallery/` | Photos with category tabs (`?category=prototype`); an unknown category shows all |
| `/about/` | Sections from the admin (our story) |
| `/contact/` | Phone, WhatsApp, email, address, Google Maps link, and the enquiry area |
| 404 / 500 | Custom pages. The 500 page is standalone and uses no database or `site` context, because it must render even when the database is down. |

## Content the admin now controls (new in this phase)
- **`pages.PageSection`:**
  - `page` (Home "Why HOMEEASE" / About / Technology), `heading`, `text`
  - optional `image` + required `image_alt` when there's an image
  - `is_published`, `sort_order`
  - drag-sortable in the admin, filterable by page, with its own sidebar entry
- **`SiteSettings`** gains `hero_text` (the line under the tagline) and `story_teaser` (the home-page story blurb).
- `seed_demo` adds clearly marked placeholder sections for each page, only when a page has none.

## Shared layout (`templates/base.html`)
- **Sticky header:** HOMEEASE wordmark, nav (Home, Products, Technology, Gallery, About, Contact) with the current page highlighted, and an **Enquire now** button. On phones the nav is a `<details>` menu, so it needs no JavaScript.
- **Floating WhatsApp button** on every page, shown only when a WhatsApp number is set. The `{% whatsapp_href %}` tag builds `https://wa.me/<number>?text=…`; product pages pre-fill "Hi, I'm interested in <product>."
- **Footer:** contact details, quick links, social links (only those that are filled in), and the year.
- Mobile-first Tailwind, brand teal, system fonts (fast, no font download). No animation beyond hover colour changes, and no autoplay.

## Images
- `django-imagekit` generates **WebP** versions on demand: cards about 640px wide, large images about 1400px. Templates use `srcset`/`sizes`, `loading="lazy"` (except the first hero image) and the admin-entered alt text.
- YouTube videos embed through `youtube-nocookie.com` with `loading="lazy"` and no autoplay.

## The enquiry form
The form itself is Phase 3. This phase puts an `includes/enquiry_cta.html` block where the form will go, on product pages and the contact page, with WhatsApp and call buttons. Phase 3 replaces that include with the real form.

## Not in this phase
- The enquiry form and emails (Phase 3)
- SEO tags, sitemap and JSON-LD (Phase 4; this phase only sets `<title>` and meta description from the `seo_*` fields)
- A blog (Phase 7)

## Done when
- Every page renders with seeded placeholder content and with empty content (no products or photos yet) without errors.
- Draft products return 404.
- Specs and features render in admin order.
- The WhatsApp links are correct.
- Pages look right at 375px, tablet and desktop widths.
- Tests stay at 90% or more coverage, and lint is clean.
