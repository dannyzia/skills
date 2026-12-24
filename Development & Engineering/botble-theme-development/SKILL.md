---
name: botble-theme-development
description: Build, customize, and debug themes for Botble CMS (a Laravel CMS). Covers theme scaffolding and child themes, Blade layouts and partials, theme routes and MVC controllers, asset management, menus, widgets, breadcrumbs, theme options, typography, hooks and events, frontend forms, the Custom Field and Contact Form plugins, SEO, and performance. Use this skill whenever the user mentions Botble, platform/themes, public/themes, the Theme:: facade, theme.json, or cms:theme / cms:widget artisan commands, or wants to create, edit, rename, or troubleshoot a Botble theme, widget, menu, theme option, shortcode, or frontend form — even if they never say the words "theme development".
---

# Botble Theme Development

## Where things live

Two directories, one source of truth:

| Directory | Role |
|---|---|
| `platform/themes/{name}/` | **Source.** All development happens here: views, functions, widgets, and a `public/` subfolder holding the theme's assets. |
| `public/themes/{name}/` | **Published assets.** Auto-generated from the theme's `public/` folder. Never edit files here — they are overwritten on every publish. |

Assets are republished when a theme is activated, when theme options are saved, or on
`php artisan cms:theme:assets:publish [name]`. Older themes (e.g. Ripple) keep assets in
`assets/` rather than `public/`; both publish to `public/themes/{name}/`.

If `cms:theme:*` commands are missing: the download package ships without dev tools.
Delete `/vendor`, run `composer install`, then retry.

## Choose the approach first

- **Child theme** — small/medium changes to an existing theme (restyle, override a few
  views, extra CSS/JS). The parent stays updatable without losing customizations.
  Read `references/child-themes.md`.
- **New theme** — a new design or heavy structural work:
  `php artisan cms:theme:create my-theme`. Read `references/theme-setup.md`.
- **Edit in place** — the user owns the theme and wants direct changes. Keep the
  conventions below so future updates and other developers are not surprised.

## Theme structure

```
platform/themes/my-theme/
├── assets/            # Sources (SCSS/JS before compilation) — optional
├── functions/         # functions.php, shortcodes.php, theme-options.php
├── lang/              # JSON translations (vi.json, fr.json, ...)
├── layouts/           # default.blade.php, ...
├── partials/          # header, footer, reusable components
├── public/            # Assets published to public/themes/my-theme/
├── routes/web.php     # Theme routes (auto-loaded when the theme is active)
├── src/               # PHP classes: Http/Controllers, Models, Forms, ...
├── views/             # Page templates
├── widgets/           # Theme widgets
├── config.php         # Events: assets, partial composers, per-layout hooks
├── theme.json         # Metadata: id, name, namespace, required_plugins
└── vite.build.mjs     # Asset build descriptor (optional)
```

**Namespace:** PHP classes in `src/` use the theme's own namespace. Older themes declare
`Theme\{PascalName}\` in `composer.json`; newer themes declare a `namespace` in
`theme.json` (e.g. `ThemeMyTheme`). Match whatever the theme you are working in already
uses — inspect its `composer.json` / `theme.json` and existing controllers before adding classes.

## Conventions that prevent breakage

- Register custom routes **before** `Theme::routes()` in `routes/web.php`. The default
  routes include catch-alls that would otherwise shadow yours.
- Name public routes with the `public.` prefix and controller methods `get*` / `post*`.
  Core and plugins rely on these conventions when filtering and generating URLs.
- Wrap every user-facing string in `__('...')` and ship `lang/*.json`. Themes are
  translated from the admin UI; hardcoded English breaks that workflow. Use `trans()`
  only for plugin/package/core namespaces from theme code.
- **Media paths go through RvMedia**: `RvMedia::getImageUrl($image, 'thumb')` — never
  hand-build asset/media URLs. Pass editor-controlled images through RvMedia in shortcodes.
- Prefer `ThemeSupport` helpers (`registerSocialLinks()`, `registerPreloader()`, …) over
  duplicating those theme options by hand; use `Theme::getSiteTitle()` / `getLogo()` /
  `getSiteCopyright()` instead of custom globals.
- No CDN assets and no inline `<script>`/`<style>` blocks — declare everything in the
  theme's asset pipeline (see `references/assets.md`). Split Blade views approaching
  ~150 lines into partials; avoid DB queries in header/footer partials (use composers).
- Print admin/user HTML with `{!! BaseHelper::clean($html) !!}`; escape everything else
  with `{{ }}`. This allows rich text without opening an XSS hole.
- Guard plugin-dependent code with `is_plugin_active('blog')` etc. A theme must not
  fatal when a plugin is deactivated.
- After changing assets, publish them. A 404 on a new CSS/JS file is almost always
  "not published yet" (or the file was edited in `public/themes/` instead of the source).
- `Theme::content()` / `Theme::place('content')` is a reserved region for the sub-view.
  Never store other data under the key `content`.

## Task router

Read only the reference that matches the task:

| Task | Read |
|---|---|
| Create / rename / remove / activate a theme, `theme.json`, installer presets | `references/theme-setup.md` |
| Child themes: override parent views & assets safely | `references/child-themes.md` |
| Custom URLs, controllers, AJAX endpoints, MVC | `references/routes-and-controllers.md` |
| Add/remove CSS & JS, dependencies, inline code, builds | `references/assets.md` |
| Layouts, page templates, partials, sharing data, 404/500/503 pages | `references/layouts-and-partials.md` |
| Menus, menu locations, breadcrumbs | `references/menus-and-breadcrumbs.md` |
| Sidebars and widgets (admin-configurable blocks) | `references/widgets.md` |
| Theme options (admin settings fields) | `references/theme-options.md` |
| Events, filters, admin bar, injecting head/body HTML | `references/hooks-and-events.md` |
| ThemeSupport helpers, logo/site info, typography, translations | `references/helpers-and-styling.md` |
| SeoHelper, meta/OG tags, JSON-LD, sitemap, speed | `references/seo-and-performance.md` |
| Frontend forms (FormFront) and the Contact Form plugin | `references/frontend-forms.md` |
| Custom Field plugin (`get_field`, repeaters) | `references/custom-fields.md` |

Each reference links to its official docs page for exhaustive detail.

## Minimal end-to-end example

```bash
php artisan cms:theme:create my-theme
```

`platform/themes/my-theme/routes/web.php`:

```php
<?php

use Botble\Theme\Facades\Theme;
use Illuminate\Support\Facades\Route;
use Theme\MyTheme\Http\Controllers\MyThemeController;

Theme::registerRoutes(function (): void {
    Route::group(['controller' => MyThemeController::class], function (): void {
        Route::get('about-us', 'getAboutUs')->name('public.about-us');
    });
});

Theme::routes(); // always last
```

`src/Http/Controllers/MyThemeController.php`:

```php
namespace Theme\MyTheme\Http\Controllers;

use Botble\Base\Http\Controllers\BaseController;
use Botble\Theme\Facades\Theme;

class MyThemeController extends BaseController
{
    public function getAboutUs()
    {
        return Theme::layout('default')
            ->scope('about', ['title' => __('About us')])
            ->render(); // renders views/about.blade.php
    }
}
```

Then publish assets and activate the theme in Admin → Appearance → Themes.

## Troubleshooting quick table

| Symptom | First checks |
|---|---|
| `cms:theme:*` command not found | Delete `/vendor`, run `composer install` |
| New/edited CSS/JS not visible | `cms:theme:assets:publish`; edited `public/themes/` instead of source? Browser cache |
| Child-theme override ignored | Exact case-sensitive path; `php artisan view:clear`; `'inherit'` set in config.php |
| Custom route 404s | Registered after `Theme::routes()`? Theme active? `php artisan route:clear` |
| Theme missing in admin list | `theme.json` valid JSON; file permissions; `php artisan cache:clear` |
| Widget missing in admin | `register_widget()` / `registration.php` loaded; theme active; check `/admin/widgets` |

## Working checklist

1. Pick the approach (child / new / in-place) and read the matching reference.
2. Make all changes under `platform/themes/` only, following the conventions above.
3. Publish assets and clear caches as needed; tell the user exactly which commands to run.
4. Verify: page loads, route resolves, strings are translatable, no hard plugin dependency.