---
name: martfury-admin-panel
description: Operate the Botble Martfury (Laravel 13.x e-commerce, Botble CMS) admin panel. Use when configuring or troubleshooting a Martfury site: homepage demos, theme options (colors, header/footer styles), UI blocks/shortcodes, menus and widget areas, custom CSS/JS, translations and RTL, multi-language, Google Analytics/website tracking, media storage (Amazon S3, BunnyCDN, Wasabi), email sending, currencies, social login, location data, invoice templates, cronjobs, newsletter, and backups. Triggers on Martfury, Botble, or "admin panel" requests for these features.
---

# Martfury Admin Panel

Guide for administering a Martfury (Botble CMS) site from its admin panel. Martfury ships
12 homepage demos, 12 header styles, 4 footer styles, UI blocks (shortcodes), multi-language
with RTL, and multi-currency. Admin URL is typically `https://&lt;domain&gt;/admin` (demo site:
martfury.botble.com/admin, `admin` / `12345678`).

## How to use this skill

Read only the reference file matching the user's request:

| Topic | Reference |
|---|---|
| Homepage demos, switching looks, seeding, theme options (colors/typography, header, footer) | [references/appearance.md](references/appearance.md) |
| UI blocks / shortcodes, block styles, `ecommerce-*` blocks | [references/ui-blocks.md](references/ui-blocks.md) |
| Menus, menu locations, widgets, widget areas, footer columns | [references/menus-widgets.md](references/menus-widgets.md) |
| Theme translations, RTL, multi-language, cloned menus, language settings | [references/localization.md](references/localization.md) |
| Google Analytics, S3/BunnyCDN/Wasabi, email, currencies, social login, location, invoice template, cronjob, newsletter, backup | [references/configuration.md](references/configuration.md) |

## Universal rules

- After changing CSS/JS, theme options, or settings, clear cache at **Platform Administration → Cache Management** and purge the CDN if one is used.
- Importing a demo or running a demo seeder **replaces all existing database content, including the admin account**. Back up first; never seed a live site.
- Never edit files inside `public/themes/{theme}/` — they are build artifacts overwritten on every rebuild/update.
- Blocks that display data (products, categories, brands, flash sales, testimonials, posts) need that data created first in the admin panel.