# Homepage Demos & Theme Options

## 1. Homepage demos

Martfury ships 12 homepage demos. Each demo is a complete store: catalog, pages, menus,
theme options and homepage content. Pick one during installation, or switch the look of an
existing site from theme options.

| Demo | Preset ID | Header style | Footer style | Demo URL |
|---|---|---|---|---|
| Home 1 (Multipurpose) | `default` | Default | Default | martfury.botble.com |
| Marketplace 1 | `marketplace` | Marketplace 1 | Default | martfury-marketplace.botble.com |
| Marketplace 2 | `marketplace-2` | Marketplace 2 | Site features + link columns | martfury-marketplace-2.botble.com |
| Marketplace 3 | `marketplace-3` | Marketplace 3 | Site features + link columns | martfury-marketplace-3.botble.com |
| Marketplace 4 | `marketplace-4` | Marketplace 4 | Site features + link columns | martfury-marketplace-4.botble.com |
| Technology | `technology` | Technology | Link columns + newsletter | martfury-technology.botble.com |
| Electronic | `electronic` | Electronic | Default | martfury-electronic.botble.com |
| Furniture | `furniture` | Furniture | Link columns + newsletter | martfury-furniture.botble.com |
| Organic | `organic` | Organic | Link columns + newsletter | martfury-organic.botble.com |
| Auto parts | `autopart` | Auto parts | Link columns + newsletter | martfury-autopart.botble.com |
| Kids | `kids` | Kids | Site features + link columns | martfury-kids.botble.com |
| Medical | `medical` | Medicine | Contact + link columns + newsletter | martfury-medical.botble.com |

### Choose a demo in the installer

The demo is selected during installation, on the theme presets step of the web installer.
Each demo is a database dump: the installer imports `database/sample/database-martfury-&lt;preset id&gt;.sql`
(the default demo uses `database.sql`). WARNING: importing a demo replaces ALL existing
content including the admin account. Demo images are placeholders — replace before going live.

### Switch the look of an existing site (no data reimport)

1. `Appearance → Theme options → Colors and typography`: set **Homepage style** to the demo's name (Default for Home 1) and **Primary color** to the demo's color.
2. `Header`: set **Header style**; leave header colors empty to use the style's colors; copy header texts you want (Header top text, search keywords, promotion strip).
3. `Footer`: set **Footer style**, **Footer newsletter text**, **Footer social links text** and footer colors (footer colors do NOT follow the footer style).
4. Save, rebuild homepage content with UI blocks. Per-demo values live in `database/seeders/Themes/&lt;Demo&gt;/ThemeOptionSeeder.php` in source.
5. Tip: a demo's homepage sections are normal shortcodes inside the **Home** page — open it in the editor to copy block setups.

### Seed a demo from CLI (source code, empty DB after migrate)

| Demo | Command |
|---|---|
| Home 1 | `php artisan db:seed` (or `--class="Database\Seeders\Themes\Main\DatabaseSeeder"`) |
| Marketplace 1–4 | `php artisan db:seed --class="Database\Seeders\Themes\HomeMarketplace[2|3|4]\DatabaseSeeder"` |
| Technology | `...Themes\HomeTechnology\DatabaseSeeder` |
| Electronic | `...Themes\HomeElectronic\DatabaseSeeder` |
| Furniture | `...Themes\HomeFurniture\DatabaseSeeder` |
| Organic | `...Themes\HomeOrganic\DatabaseSeeder` |
| Auto parts | `...Themes\HomeAutopart\DatabaseSeeder` |
| Kids | `...Themes\HomeKids\DatabaseSeeder` |
| Medical | `...Themes\HomeMedical\DatabaseSeeder` |

Or in one step: `php artisan migrate:fresh --seeder="Database\Seeders\Themes\HomeMarketplace\DatabaseSeeder"`.
DANGER: seeding wipes existing data — never on a live site; seed one preset at a time.
Since v1.42.0 default seeders live in `database/seeders/Themes/Main` (namespace `Database\Seeders\Themes\Main`).

### Create your own homepage

1. `Pages → Create`, enter a name (e.g. `Home`), add UI blocks, save.
2. `Appearance → Theme options → Page`: select the page in **Your homepage displays**.

## 2. Theme options (`Appearance → Theme options`)

### Colors and typography

| Field | Default | Purpose |
|---|---|---|
| Homepage style | Default | One of 12 homepage styles; sets color scheme and section styles site-wide; stored as `site_style` |
| Primary font | Work Sans | Site font family |
| Primary color | `#fcb800` | Buttons, links, highlights |
| Secondary color | `#222222` | Secondary color |
| Button text color | `#000` | Button text |

Primary colors per demo: Home 1, Marketplace 1–4, Kids `#fcb800`; Technology `#0071df`;
Electronic, Auto parts `#dd2400`; Furniture `#fb7c00`; Organic `#5fa30f`; Medical `#28afb1`.

### Header (`Header` section)

Styles: Default, Organic, Marketplace 1–4, Technology, Electronic, Furniture, Auto parts,
Kids, Medicine. Marketplace 2 / Technology / Electronic / Auto parts headers render the
**Header category navigation** location — assign a menu there (`Appearance → Menus`); when
empty, the main menu is used.

Key options: **Header style**, **Top bar** (style default/show/hide), **Header top text**
(basic HTML allowed), **Compare/Wishlist/Cart/Account icon** toggles (desktop only),
**Header hotline** + **Hotline** number, **Recently viewed menu** (Default, Organic,
Marketplace 3, Furniture, Kids styles), **Header search keywords** (comma-separated),
**Header promotion image/URL/discount/title/code** (promotion strip), **Enable sticky
header** (+ mobile variant).

Promotion strip: image-only mode = image 1175x80 (+optional URL); image-with-text mode =
title required, background 1920x80, plus discount, code, URL. Empty image + title hides it.

Header colors (all optional; empty = use the style's color): header background, top bar
background, navigation background, navigation text, text, text hover, text accent, button
background, button text.

### Footer (`Footer` section)

Styles: **Default**; **Link columns + newsletter**; **Site features + link columns**;
**Contact + link columns + newsletter** (Medicine). Options: **Footer style**,
**Footer newsletter text**, **Footer social links text**, **Footer site features**
(icon/title/subtitle items; default: Free Delivery, 90 Days Return, Secure Payment, 24/7 Support).

Footer colors have fixed defaults and do NOT follow the footer style: background `#ffffff`,
text `#666`, link `#666`, link hover `#fcb800`, border `#e1e1e1`, heading `#000`, hotline
`#8a6100`; copyright/features icon/button default to text/primary/button colors.

### Other sections

General (preloader, back-to-top, 404 image, newsletter popup, address/email, Sell on
Marketplace link), Logo, Page, Breadcrumb, Product features, Contact info boxes, Bottom Bar
Menu, Ecommerce (payment methods, featured brands, recommended items), Ecommerce URLs,
Ecommerce SEO, Social Links, Social Sharing, Facebook Integration, Marketplace, Blog, Toast
Notification, Cookie Consent.