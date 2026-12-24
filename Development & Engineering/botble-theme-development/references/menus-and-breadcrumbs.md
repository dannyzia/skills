# Menus & Breadcrumbs

Sources: https://docs.botble.com/cms/theme-development/menu.html ·
https://docs.botble.com/cms/theme-development/theme-breadcrumb.html

## Menus

Default locations (from `platform/packages/menu/config/general.php`):
`header-menu`, `main-menu`, `footer-menu`.

Render a location (usually in a header/footer partial):

```blade
{!! Menu::renderMenuLocation('main-menu', [
    'options' => ['id' => 'menu-header-main-menu', 'class' => 'menu'], // <ul> attributes
    'theme'   => true,
    'view'    => 'custom-menu', // optional: partials/custom-menu.blade.php
]) !!}
```

Manage locations in `functions/functions.php`:

```php
Menu::addMenuLocation('menu-location-key', __('Description'));
Menu::removeMenuLocation('menu-location-key');
```

Custom menu view (`partials/custom-menu.blade.php`) receives `$menu`, `$menu_nodes`, `$options`:

```blade
<ul {!! $options !!}>
    @foreach ($menu_nodes as $row)
        <li class="{{ $row->css_class }} @if ($row->url == Request::url()) current @endif">
            <a href="{{ $row->url }}" target="{{ $row->target }}">
                <i class="{{ trim($row->icon_font) }}"></i> <span>{{ $row->name }}</span>
            </a>
            @if ($row->has_child)
                {!! Menu::generateMenu(['slug' => $menu->slug, 'parent_id' => $row->id]) !!}
            @endif
        </li>
    @endforeach
</ul>
```

API:

```php
Menu::hasMenu('main-menu');
Menu::isLocationHasMenu('header-menu');
Menu::generateMenu(['slug' => 'main-menu', 'theme' => true, 'view' => 'custom-menu']);
Menu::registerMenuOptions(YourModel::class, __('Your Model'));  // add content type to builder
Menu::useMenuItemIconImage();  // in service provider: image icons
Menu::useMenuItemBadge();      // in service provider: "New"/"Hot" badges
```

Caching: enable "Cache front menu" in Admin → Settings → Cache; clear with
`php artisan cms:menu:clear-cache`. Keep hierarchies to 2–3 levels.

## Breadcrumbs

"Home" is added automatically. Add items (view or controller):

```php
Theme::breadcrumb()->add('Category', route('category.index'))
    ->add('Post Title', route('post.show', ['id' => 1]));

// or several at once
Theme::breadcrumb()->add([
    ['label' => 'Category', 'url' => route('category.index')],
    ['label' => 'Post Title', 'url' => route('post.show', ['id' => 1])],
]);
```

Render:

```blade
{!! Theme::breadcrumb()->render() !!}                                   {{-- default template --}}
{!! Theme::breadcrumb()->render(Theme::getThemeNamespace('partials.breadcrumbs')) !!} {{-- own partial --}}
```

There is no breadcrumb filter — customize by rendering `getCrumbs()` in your own
partial (`partials/breadcrumbs.blade.php`): loop crumbs, link all but the last, mark the
last `active` with `aria-current="page"`.

- Enabled state: `Theme::breadcrumb()->enabled()`; controlled by the
  `theme_breadcrumb_enabled` theme option (default on).
- BreadcrumbList JSON-LD is generated automatically — don't duplicate it.
- Admin controllers: use the `HasBreadcrumb` trait and override
  `breadcrumb(): Breadcrumb` with `parent::breadcrumb()->add(...)`.