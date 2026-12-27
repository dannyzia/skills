# Site Configuration

Covers the remaining Usage-section features. Sections marked ⚠ VERIFY follow standard
Botble CMS admin patterns — confirm exact field names against the live admin panel or
docs.botble.com/martfury before advising precise values.

## Google Analytics / website tracking

Do NOT paste GA4/GTM/AdSense snippets into **Appearance → Custom HTML** — it strips
`&lt;script&gt;`, `&lt;style&gt;` and `&lt;iframe&gt;` tags on save and the snippet silently disappears.
Use **Settings → Website Tracking** for Google Analytics, GTM and similar marketing tags.
⚠ VERIFY: exact section name/location in Settings.

## Media — Amazon S3 / BunnyCDN / Wasabi ⚠ VERIFY

Botble CMS supports remote storage drivers configured from **Settings → Media** (driver
dropdown + credentials fields) with matching `.env` keys, e.g. `AWS_ACCESS_KEY_ID`,
`AWS_SECRET_ACCESS_KEY`, `AWS_DEFAULT_REGION`, `AWS_BUCKET`, `AWS_URL` for S3; equivalent
BunnyCDN (storage zone, API key, pull zone URL) and Wasabi (endpoint, key, secret, bucket)
keys. After switching drivers, existing files are NOT migrated automatically — plan a
migration and purge CDN cache.

## Email ⚠ VERIFY

**Settings → Email**: choose mail driver (SMTP recommended for production), fill host, port,
encryption (tls/ssl), username, password, from name/address. Send a test email from that
page. Set credentials in `.env` (`MAIL_MAILER`, `MAIL_HOST`, `MAIL_PORT`, `MAIL_USERNAME`,
`MAIL_PASSWORD`, `MAIL_ENCRYPTION`, `MAIL_FROM_ADDRESS`, `MAIL_FROM_NAME`) and run
`php artisan optimize:clear` after changes. Watch spam: use SPF/DKIM on the sending domain.

## Currencies ⚠ VERIFY

Managed under the Ecommerce settings (**Ecommerce → Currencies**): add a currency (title,
symbol, ISO code, exchange rate, position/formatting, is default, order). The header
currency switcher lists enabled currencies; prices convert using the set exchange rates
(decide whether prices are entered per-currency or converted). ⚠ VERIFY exact page path.

## Social login ⚠ VERIFY

Activate the Social Login plugin, then open its settings page: enable providers (Facebook,
Google, etc.), paste app ID/secret from each provider's developer console, and set the
callback URL shown in the settings on the provider side. Missing callback URLs are the most
common failure. ⚠ VERIFY provider list and settings path.

## Location ⚠ VERIFY

Location plugin manages countries/states/cities used by shipping address forms and shipping
calculations. Activate it, then import/populate locations from its admin section
(Countries → States → Cities). ⚠ VERIFY exact menu path.

## Invoice template ⚠ VERIFY

**Ecommerce settings → Invoice**: customize invoice logo, company name/address, phone,
email, and footer text shown on order invoices; preview before saving. ⚠ VERIFY path.

## Cronjob

Botble/Laravel scheduling requires a system cron entry running the scheduler every minute:
