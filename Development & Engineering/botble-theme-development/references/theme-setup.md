# Theme Setup: Create, Configure, Rename, Remove

Source: https://docs.botble.com/cms/theme-development/theme.html

## Commands

```bash
php artisan cms:theme:create demo        # scaffold a new theme
php artisan cms:theme:remove demo        # delete a theme
php artisan cms:theme:activate demo      # activate
php artisan cms:theme:rename old new     # rename incl. database entries
php artisan cms:theme:assets:publish [name]  # publish assets (all themes if omitted)
```

Missing dev commands? Delete `/vendor` and run `composer install` — the download
package ships without dev tools.

## Source vs published

Develop only in `platform/themes/{name}/`. Its `public/` subfolder is copied to
`public/themes/{name}/` on activation, on saving theme options, and on
`cms:theme:assets:publish`. Installing a theme package = extract to `platform/themes/`;
the public folder is generated automatically. Never edit `public/themes/` directly.

## theme.json

```json
{
    "id": "botble/my-theme",
    "name": "My Theme",
    "namespace": "ThemeMyTheme",
    "author": "Your Name",
    "url": "https://yoursite.com",
    "description": "My Theme description",
    "required_plugins": []
}
```

- `id` must be unique; `namespace` is PascalCase without hyphens.
- `required_plugins` lists plugins the installer must activate (e.g. `["ecommerce"]`).

### Installer presets (multi-home demos)

```json
{
    "presets": [
        {"id": "home-1", "name": "Home 1", "screenshot": "screenshot-home-1.png", "database": "database.sql"},
        {"id": "home-2", "name": "Home 2", "screenshot": "screenshot-home-2.png", "database": "database-home2.sql"}
    ]
}
```

Each preset must be an **object** — a plain string list is filtered out and no picker
appears. `database` is relative to the project root; when omitted the installer falls
back to `database-{themeId}-{presetId}.sql`, then `database/sample/database-{presetId}.sql`,
then `database/sample/database.sql`, then `database.sql`.

## config.php

Returns an array whose `events` key wires the rendering lifecycle (full details in
`hooks-and-events.md`):

```php
<?php

use Botble\Theme\Theme;

return [
    'events' => [
        'before' => function (Theme $theme): void {
            $theme->setTitle('My site');
        },
        'beforeRenderTheme' => function (Theme $theme): void {
            $theme->asset()->usePath()->add('main-css', 'css/style.css');
            $theme->asset()->container('footer')->usePath()->add('main-js', 'js/app.js');
        },
        'beforeRenderLayout' => [
            'default' => function (Theme $theme): void {
                // layout-specific assets
            },
        ],
    ],
];
```

## Renaming

Prefer `php artisan cms:theme:rename old new` — it handles folders and database.

Manually:
1. Rename `platform/themes/old` → `platform/themes/new`.
2. Delete `public/themes/old` (it is regenerated; no need to copy it).
3. In table `settings`: replace keys `theme-old` → `theme-new`; set setting `theme` to `new`.
4. In table `widgets`: replace `theme` column values `old` → `new`.
5. Run `php artisan cms:theme:assets:publish new`.

## Troubleshooting

- Theme not listed in admin: validate `theme.json` JSON syntax, check permissions
  (755 dirs / 644 files), `php artisan cache:clear`.
- After renaming, stale assets: delete the old public folder and republish.