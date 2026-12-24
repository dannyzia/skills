# Hooks, Events, Filters & Admin Bar

Sources: https://docs.botble.com/cms/theme-development/theme-hooks-events.html ·
https://docs.botble.com/cms/theme-development/theme-admin-bar.html

## config.php events

```php
'events' => [
    'before' => function (Theme $theme): void { /* inherited setup: meta, title */ },
    'beforeRenderTheme' => function (Theme $theme): void { /* add assets, composers, breadcrumbs */ },
    'beforeRenderLayout' => [
        'default' => function (Theme $theme): void { /* assets for this layout only */ },
    ],
    'after' => function (Theme $theme): void { /* final adjustments */ },
],
```

Lifecycle order on a typical request:
`ThemeRoutingBeforeEvent` → `ThemeRoutingAfterEvent` → `before` → `beforeRenderTheme` →
`RenderingTheme` → `beforeRenderLayout` → (`RenderingHomePageEvent` | `RenderingSingleEvent`) →
`after` → `RenderingAdminBar`.

## Laravel event classes (listen in functions/functions.php or a provider)

| Event (`Botble\Theme\Events\…`) | Use for |
|---|---|
| `RenderingThemeOptionSettings` | register theme option fields |
| `RenderingTheme` | assets on every page (fired by `fireEventGlobalAssets()`) |
| `RenderingHomePageEvent` | homepage-only data/assets |
| `RenderingSingleEvent` | per-content tweaks; carries `$event->slug` (a Slug model) |
| `RenderingSiteMapEvent` | add sitemap URLs (`$event->key`) |
| `RenderingAdminBar` | add admin-bar links |
| `ThemeRoutingBeforeEvent` / `ThemeRoutingAfterEvent` | wrap route registration; carries `$event->router` |
| `ThemeRemoveEvent` | cleanup when a theme is removed; `$event->theme` |

```php
app('events')->listen(RenderingSingleEvent::class, function (RenderingSingleEvent $event): void {
    if ($event->slug->reference_type === \Botble\Blog\Models\Post::class) {
        // this is a blog post page
    }
});
```

Custom hooks: `add_action('theme_custom_event', fn ($p) => ...)` inside `app()->booted(...)`,
trigger with `do_action('theme_custom_event', 'param')`.

## Frontend output filters

Register with `add_filter()` in functions or a provider's `boot()`. Lower priority runs
first (default 20; docs examples use 120 to run late). Always return the value.

```php
add_filter(THEME_FRONT_HEADER, fn (?string $html): string => $html . '<meta name="x" content="y">', 120);
add_filter(THEME_FRONT_BODY,   fn (?string $html): string => $html . '<div id="banner"></div>', 120);
add_filter(THEME_FRONT_FOOTER, fn (?string $html): string => $html . '<script>...</script>', 120);
add_filter(BASE_FILTER_GROUP_PUBLIC_ROUTE, function ($attributes) {
    $attributes['middleware'][] = 'custom.middleware';
    return $attributes;
}, 120);
```

`THEME_FRONT_HEADER` output appears where the layout calls `Theme::header()`;
`THEME_FRONT_FOOTER` where it calls `Theme::footer()`.

### Body / HTML attributes

`theme_body_attributes` and `theme_html_attributes` receive and return **one serialized
attribute string** (RTL/lang already included). For dynamic values prefer the structured
API so values are escaped:

```php
Theme::addBodyAttributes(['data-section' => 'news']);
Theme::addHtmlAttributes(['data-brand' => 'main']);
```

The layout must render `<html {!! Theme::htmlAttributes() !!}>` and
`<body {!! Theme::bodyAttributes() !!}>` for any of this to take effect.

### Branding filters

`theme_logo`, `theme_favicon`, `theme_site_title` each receive one nullable option value
and return a nullable string. They only affect `Theme::getLogo()` / `getFavicon()` /
`getSiteTitle()` — a direct `theme_option('logo')` read bypasses them.

`FILTER_THEME_STYLE_INTEGRATION_PATH` relocates the Custom CSS file (absolute path; keep
it inside the theme's published CSS directory or the public URL breaks).

### Checking the current page

```php
Route::currentRouteName() === 'public.index' || BaseHelper::isHomepage(); // homepage
request()->segment(1) === 'products';                                    // URL segment
// content type: RenderingSingleEvent + $event->slug->reference_type (above)
```

## Admin bar (frontend toolbar for logged-in admins)

```php
app('events')->listen(RenderingAdminBar::class, function (): void {
    admin_bar()->registerLink(
        title: __('Edit Theme'),
        url: route('theme.options'),
        group: 'appearance',          // default groups: 'appearance', 'add-new'; null = top-level
        permission: 'theme.options',  // link hidden without this permission
    );

    admin_bar()->registerGroup(slug: 'my-tools', title: __('My Tools'), link: route('my-tools.index'));
    admin_bar()->registerLink(__('Tool A'), route('tool-a'), 'my-tools');
});

admin_bar()->setIsDisplay(false);   // hide entirely
admin_bar()->isDisplay();
admin_bar()->getGroups(); admin_bar()->getLinksNoGroup();
```