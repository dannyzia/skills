# Child Themes

Source: https://docs.botble.com/cms/child-theme-development.html

A child theme inherits everything from its parent; you add only the files you want to
change. This keeps the parent updatable without losing customizations.

## Create one

```
platform/themes/shofy-custom/
├── config.php       # required — 'inherit' => parent folder name
├── theme.json       # required — unique id/name/namespace
├── public/          # your own assets, e.g. public/css/custom.css
├── partials/        # only partials you override
├── views/           # only views you override
└── screenshot.png   # optional, 1200x900 recommended
```

**Do not copy the whole parent.** The parent's `functions/`, `src/`, `routes/` and
`widgets/` already load for the child; copying them loads code twice and causes
`Cannot redeclare function` errors. Copy only individual files you change.

`config.php`:

```php
<?php

use Botble\Theme\Theme;

return [
    'inherit' => 'shofy',
    'events' => [
        'beforeRenderTheme' => function (Theme $theme): void {
            $theme->asset()->usePath()->add('custom-theme', 'css/custom.css');
        },
    ],
];
```

`theme.json`: same shape as any theme, but with a unique `id`, `name`, `namespace`
(e.g. `ThemeShofyCustom`) and the parent's `required_plugins`.

Activate in Admin → Appearance → Themes or `php artisan cms:theme:activate shofy-custom`.
Theme Options and widget content are copied from the previously active theme automatically.

## What is inherited

| Part | Behavior |
|---|---|
| `views/`, `partials/`, `layouts/` | Child file wins; falls back to parent. Page templates from both are listed. |
| `functions/*.php` | Parent loads first, then child. Parent shortcodes/options/hooks keep working. |
| `src/` | Both namespaces registered (parent's + child's). |
| `routes/web.php` | Routes from both themes load. |
| `widgets/`, `lang/*.json` | Both load; child translations override parent strings. |
| config.php events | Parent events run first, then child's. |
| `public/` assets | On publish, parent files are copied into the child's public folder, then child files added. |

## Overriding

- Partial/view: create the **same relative path** in the child, e.g.
  `platform/themes/shofy-custom/partials/header.blade.php`. Paths are case-sensitive.
- Shortcode templates: `partials/shortcodes/{shortcode-name}/{style}.blade.php`.
- Replace a parent asset: `remove()` its handle, then `add()` yours under the same handle.

```php
'beforeRenderTheme' => function (Theme $theme): void {
    $theme->asset()->remove('parent-style');
    $theme->asset()->usePath()->add('parent-style', 'css/my-version.css');
},
```

- Include a parent partial from an overridden view:

```blade
{!! Theme::partial('footer.style-2') !!}
@include(Theme::getThemeNamespace('partials.section-title-inner'))
```

## Two pitfalls worth memorizing

1. **Asset name collisions:** a child file does *not* replace a parent file with the same
   path — the parent's version is served. Name your files uniquely (`css/custom.css`).
2. **Custom CSS is per-theme:** Appearance → Custom CSS is stored in
   `public/themes/{theme}/css/style.integration.css` and is *not* carried over on switch.
   Copy it before activating the child, paste it again after.

## Building assets

Ship a `vite.build.mjs` in the child theme; the project-wide runner discovers it:

```js
export default {
    js:   [{ src: 'assets/js/custom.js',     out: 'custom.js' }],
    sass: [{ src: 'assets/sass/custom.scss', out: 'custom.css' }],
}
```

Run `npm run dev` (unminified) or `npm run production` (minified, output into the
theme's `public/` folder) from the project root, then publish theme assets.

## Troubleshooting

- Override ignored: exact path/case, `php artisan view:clear`, verify `'inherit'`.
- Assets missing: `php artisan cms:theme:assets:publish`, inspect URLs in devtools.
- After a parent update: diff your overridden files against the new parent versions
  and test in staging. Prefer hooks over view overrides when possible.