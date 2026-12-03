# Phase 4: SEO and performance

**Goal:** Google can find, understand and show every public page, and shared links (WhatsApp, Facebook) show a proper preview. Lighthouse (mobile) scores at least 90 for Performance, Accessibility and SEO.

## Meta tags (`templates/base.html` + a new `apps/seo` app)
- **Every page:**
  - `<title>`, meta description
  - `<link rel="canonical">`: the page's own absolute URL with the query string removed, so `/gallery/?category=testing` points to `/gallery/`
  - Open Graph: `og:type`, `og:title`, `og:description`, `og:url`, `og:site_name`, `og:locale=en_IN`, `og:image` with width, height and alt
  - Twitter `summary_large_image`
- **Pages that shouldn't be in Google:** `<meta name="robots" content="noindex">` on the thank-you page. robots.txt also blocks `/admin/` and `/enquire/thanks/`.
- **Product pages:** `og:type=product`. The title and description come from `seo_title`/`seo_description`, then the summary or tagline, as Phase 2 already does.
- **Share image:**
  - `Product.hero_image`, cropped to **1200×630 JPEG** by a new imagekit rendition (`og_image` in `common/images.py`). It's JPEG because WhatsApp and Facebook previews handle JPEG reliably, unlike WebP.
  - Every other page uses a new optional **Site settings → "Image shown when the website is shared"** (`share_image` + `share_image_alt`), with the same 1200×630 JPEG rendition.
  - With neither set, there's no `og:image`; previews still show the title and description.

## Discovery
- **`/sitemap.xml`** (`django.contrib.sitemaps`): home, products, technology, gallery, about, contact and enquire, plus every **published** product with `lastmod = updated_at`. Drafts are left out.
- **`/robots.txt`:** allow everything except `/admin/` and `/enquire/thanks/`, and point to the sitemap's absolute URL.
- Absolute URLs come from the request (scheme and host). In production, `SECURE_PROXY_SSL_HEADER` (already set) makes them `https://`, and `ALLOWED_HOSTS` plus the Caddy redirect (Phase 5) keep a single host.

## Structured data (JSON-LD)
- **Every page:** `Organization` with name, url, telephone, email, address (`PostalAddress`, country IN) and `sameAs` social links, all from Site settings. Empty fields are left out.
- **Product pages:**
  - `Product` with name, description, image, url, and brand HOMEEASE
  - **No offers, prices or ratings**: we don't publish them, and we won't invent them
  - plus a `BreadcrumbList` (Products › <name>)
- One `{% jsonld data %}` tag outputs the JSON and escapes `<`, `>` and `&` (like Django's `json_script`), so admin text can't break out of the `<script>` tag.

## Performance
- Static files are already hashed and served by whitenoise with far-future cache headers in production. Photos are already WebP, lazy-loaded, and have width and height set.
- Add an SVG favicon, so browsers stop requesting a missing `/favicon.ico`.
- Text compression (gzip/brotli) for HTML is Caddy's job in Phase 5. If the local Lighthouse run (without Caddy) flags it, that's expected.
- Fix whatever Lighthouse flags for Accessibility: contrast, labels, link names.

## Not in this phase
- Search Console, Analytics and Google Business Profile (Phase 6)
- A blog or FAQ (Phase 7)

## Done when
- Tests cover:
  - the meta tags on every page
  - the product `og:image` as a 1200×630 JPEG
  - the sitemap (published only) and robots.txt
  - JSON-LD that parses and is escaped
  - noindex on the thank-you page
- Lighthouse 13.6 (mobile) against the **production image** scores at least 90 for Performance, Accessibility and SEO on the home, product and contact pages.
- Coverage stays at 90% or more, and lint is clean.

## Result
Lighthouse 13.6 (mobile) against the production image, with placeholder content:

| Page | Performance | Accessibility | Best practices | SEO |
|---|---|---|---|---|
| Home | 100 (96 on a first, cold run) | 100 | 100 | 100 |
| Product | 100 | 100 | 100 | 100 |
| Contact | 100 | 100 | 100 | 100 |

Re-run it once real photos are uploaded. Large photos are the most likely thing to lower Performance.
