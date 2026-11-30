# Phase 1: Content models and admin

**Goal:** everything the website shows can be entered in the Django admin by a non-developer. No public pages yet; those come in Phase 2.

## Models
- **Shared (`common/validators.py`):** `MaxFileSizeValidator` limits uploads to 5 MB for images and 10 MB for brochure PDFs.
- **`catalog.Product`:**
  - `name`, `slug` (unique), `tagline`, `summary`
  - `problem`, `solution`, `how_it_works`
  - `hero_image` + `hero_image_alt` (alt is required whenever there's an image)
  - `video_url` (YouTube only, validated; `youtube_id` property for embedding later)
  - `brochure` (PDF only)
  - `is_featured`, `is_published`, `sort_order`
  - `seo_title` (≤ 60 characters), `seo_description` (≤ 160 characters)
- **Inlines on Product:**
  - `ProductImage`: `image`, `alt_text` (required), `caption`, `sort_order`
  - `ProductFeature`: `title`, `text`, `sort_order`
  - `ProductSpec`: `label`, `value`, `sort_order`
- **`pages.SiteSettings`** (a single record, always `pk=1`, loaded with `SiteSettings.load()`):
  - business name and tagline
  - phone, WhatsApp number (digits with country code), email, address
  - Google Maps link, plus Facebook, Instagram and YouTube links
  - a `whatsapp_link` property
  - exposed to every template as `site` by a context processor
- **`pages.GalleryItem`:** `image`, `alt_text`, `title`, `caption`, `category` (prototype / testing / installation), `is_published`, `sort_order`.
- **`pages.Testimonial`:** `name`, `location`, `quote`, optional `product`, `is_published` (default **off**), `sort_order`.
- **`enquiries.Enquiry`** (with timestamps):
  - `name`, `phone`, `email`, `city`, optional `product`, `message`, `source_page`
  - `status` (new / contacted / closed), `notes`

## Admin (built for Dad and Tapan, not developers)
- Plain-language labels and help text on every field.
- Image thumbnails in lists and inlines.
- Ordering is edited as numbers. `sort_order` is editable straight from the list view. Drag-and-drop would need an extra package; we can revisit if numbers are awkward.
- **Product:** slug filled automatically from the name; published and featured toggles in the list; images, features and specs edited on one page.
- **Enquiries:** newest first; filter by status, product and date; search by name, phone or city; status editable from the list; **Export to CSV** action. Fields the customer submitted are read-only.
- **Site settings:** one record only, with no "add another" and no delete.
- Admin header reads "HOMEEASE admin". Uploaded media is served in dev; production uses S3 (Phase 5).

## Seed data
`python manage.py seed_demo` creates the three products (Eco Anant Vastra, Eco Dish Mate, Smart Water Systems) and the site settings, using clearly marked **placeholder** text and no invented claims or specs. It's safe to run repeatedly and never overwrites edits made in the admin.

## Not in this phase
- Public product, gallery and contact pages (Phase 2)
- The enquiry form (Phase 3)
- WebP resizing with imagekit (Phase 2)
- S3 storage (Phase 5)

## Done when
- A product with a hero image, gallery images, features and specs can be created entirely in the admin.
- Every admin list and add page loads.
- CSV export works.
- `seed_demo` is idempotent.
- Tests pass with 90% or more coverage, and lint is clean.

## Follow-up: Unfold admin theme (branch `admin-unfold`)
- The admin is themed with Django Unfold 0.110.1: brand teal colours, sidebar groups (Website / Customers / Access), dark/light toggle, and themed Users/Groups pages.
- Ordering is now **drag-and-drop** on product, gallery and testimonial lists, and on product photos, features and specs. This replaces typing numbers.
- Enquiries: dropdown filters (status, product), a date range filter that includes the whole last day, an Apply button, and a sidebar badge counting New enquiries.
- Left out from the reference screenshot: saved views, column picker, XLSX download (the CSV export covers Excel).
