# Phase 3: Enquiry form

**Goal:** a visitor can send an enquiry from any product page or the contact page. It is saved, the owner gets an email, and the visitor sees a thank-you page with a WhatsApp button.

## Flow
1. The form appears on every product page (with that product preselected), on the contact page, and on a dedicated `/enquire/` page that the header's **Enquire now** button links to. `/enquire/?product=<slug>` preselects a product.
2. The form posts to `POST /enquire/` (`enquiries:submit`):
   - **Invalid:** the `/enquire/` page re-renders with the visitor's answers and plain-language errors.
   - **Honeypot filled** (a hidden "website" field that bots fill in): pretend it succeeded and save nothing.
   - **Rate limit hit** (5 per hour per IP, via `django-ratelimit`): show a friendly error suggesting WhatsApp or a call instead. Nothing is saved.
   - **Valid:** **save the `Enquiry` first**, then email the owner. If the email fails, log the error; the enquiry is already safe. Then redirect to the thank-you page.
3. **`/enquire/thanks/`:** "Thank you, <name>", what happens next, a **Chat on WhatsApp now** button (pre-filled with the product name when there is one), and a link back to the products. The name and product travel through the session, never in the URL.

## Form fields
| Field | Rules |
|---|---|
| Name | required, at most 100 characters |
| Phone | required, **Indian number**: accepts `+91`, `91`, `0` or no prefix with spaces or dashes; must leave 10 digits (mobiles start 6–9; landlines with STD code are allowed). Stored as `+91XXXXXXXXXX`. |
| Email | optional |
| City | optional |
| Product | optional; published products only; empty means "General enquiry" |
| Message | optional, at most 2000 characters |
| `source_page` | hidden; kept only if it is a local path on this site, otherwise blank |
| `website` | hidden honeypot |

## Email to the owner
- **Recipient:** the new `SiteSettings.enquiry_email` ("Send new enquiries to"), which falls back to `SiteSettings.email`. If neither is set, the enquiry is still saved and a warning is logged.
- **Subject:** `New enquiry: <product or General> – <name>`, with whitespace collapsed so it can't be used to inject email headers.
- **Body:** every field, the time in IST, and a link to the enquiry in the admin.
- **Reply-To** is the customer's email when they gave one, so the owner can just hit Reply.
- Sent synchronously (no Celery, as decided). `EMAIL_TIMEOUT` already caps it at 15 seconds in production.

## Rate-limit storage
`django-ratelimit` needs a cache that supports counting. Dev and production use Django's default local-memory cache, counted per gunicorn worker, which is fine at this scale. Test settings get a separate local-memory cache just for rate limiting, because the default cache in tests is a dummy (needed for imagekit). Behind Caddy, the client IP comes from `X-Forwarded-For`; that's configured in Phase 5 through `RATELIMIT_IP_META_KEY`.

## Templates
- `includes/enquiry_form.html` replaces the `enquiry_cta.html` placeholder: the form, plus "Prefer WhatsApp or a call?" buttons underneath.
- The `{% enquiry_form product %}` inclusion tag builds the unbound form with the product and the current path, so the product and contact views don't change.

## Done when
- A submission from a product page appears in the admin as **New** (with the badge count) and the notification email arrives in **mailpit**.
- An email failure, a missing recipient, the honeypot and the rate limit all behave as described above, with tests.
- Coverage stays at 90% or more, lint is clean, and the pages still fit at 375px.
