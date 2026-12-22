---
name: botble-plugin-frontend
description: Guide for Botble CMS plugin frontend integration. Use this skill when creating public controllers, building theme views for plugin content, adding custom shortcodes, creating dashboard/admin widgets, registering widget areas, adding SEO metadata, enqueueing CSS/JS assets, or handling plugin dependencies. Covers Theme::scope(), SeoHelper, shortcode registration, and widget integration.
---

# Botble Plugin Frontend Guide

## Public Controllers

Display plugin content on the frontend. Located in `src/Http/Controllers/PublicController.php`:

```php
<?php

namespace Botble\Foo\Http\Controllers;

use Botble\Base\Facades\BaseHelper;
use Botble\Foo\Models\Item;
use Botble\SeoHelper\Facades\SeoHelper;
use Botble\Theme\Facades\Theme;
use Illuminate\Http\Request;
use Illuminate\Routing\Controller;

class PublicController extends Controller
{
    public function index(Request $request)
    {
        SeoHelper::setTitle(trans('plugins/foo::foo.name'));

        $items = Item::query()
            ->where('status', 'published')
            ->orderBy('created_at', 'DESC')
            ->paginate(10, ['*'], 'page', $request->integer('page', 1));

        Theme::breadcrumb()
            ->add(trans('plugins/foo::foo.name'), route('public.foo.index'));

        return Theme::scope('foo.index', compact('items'))->render();
    }

    public function detail($slug)
    {
        $item = Item::query()
            ->where([
                'slug' => $slug,
                'status' => 'published',
            ])
            ->first();

        if (!$item) {
            abort(404);
        }

        SeoHelper::setTitle($item->name)
            ->setDescription($item->description);

        Theme::breadcrumb()
            ->add(trans('plugins/foo::foo.name'), route('public.foo.index'))
            ->add($item->name, route('public.foo.detail', $item->slug));

        return Theme::scope('foo.detail', compact('item'))->render();
    }
}
```

**Key patterns:**
- Use `SeoHelper::setTitle()` and `setDescription()` for SEO
- Use `Theme::breadcrumb()` for navigation trails
- Use `Theme::scope()` to render theme views with data
- Handle 404s with `abort(404)`

## Theme Views

Views for displaying plugin content in the theme. Located in `platform/themes/your-theme/views/foo/`:

```
platform/themes/your-theme/views/foo/
├── index.blade.php
└── detail.blade.php
```

### Index View

```blade
@php
    Theme::set('page', 'foo-items');
@endphp

{!! Theme::partial('page-header', ['title' => __('plugins/foo::foo.name')]) !!}

<div class="container">
    <div class="row">
        <div class="col-md-9">
            @if ($items->count() > 0)
                <div class="row">
                    @foreach ($items as $item)
                        <div class="col-md-4 mb-4">
                            <div class="card h-100">
                                <a href="{{ route('public.foo.detail', $item->slug) }}">
                                    <img src="{{ RvMedia::getImageUrl($item->image, 'medium', false, RvMedia::getDefaultImage()) }}" class="card-img-top" alt="{{ $item->name }}">
                                </a>
                                <div class="card-body">
                                    <h5 class="card-title">
                                        <a href="{{ route('public.foo.detail', $item->slug) }}">{{ $item->name }}</a>
                                    </h5>
                                    <p class="card-text">{{ Str::limit($item->description, 100) }}</p>
                                </div>
                                <div class="card-footer">
                                    <small class="text-muted">{{ $item->created_at->diffForHumans() }}</small>
                                </div>
                            </div>
                        </div>
                    @endforeach
                </div>
                {!! $items->links() !!}
            @else
                <div class="alert alert-info">
                    {{ __('No items found') }}
                </div>
            @endif
        </div>
        <div class="col-md-3">
            {!! Theme::partial('sidebar') !!}
        </div>
    </div>
</div>
```

## Assets

### Adding Assets

Place assets in `public/vendor/your-plugin/` and register in service provider:

```php
public function boot(): void
{
    $this->app->booted(function () {
        add_action(BASE_ACTION_ENQUEUE_SCRIPTS, [$this, 'registerAssets'], 99);
    });
}

public function registerAssets(): void
{
    Assets::addStylesDirectly([
        'vendor/core/plugins/foo/css/foo.css',
    ])
    ->addScriptsDirectly([
        'vendor/core/plugins/foo/js/foo.js',
    ]);
}
```

### Publishing Assets

```php
$this->publishes([
    __DIR__.'/../../resources/assets' => resource_path('vendor/core/plugins/foo'),
    __DIR__.'/../../public' => public_path('vendor/core/plugins/foo'),
], 'public');
```

## Shortcodes

### Registering Shortcodes

In your service provider:

```php
use Botble\Base\Facades\Shortcode;

Shortcode::register('foo-items', trans('plugins/foo::shortcodes.foo_items.name'), trans('plugins/foo::shortcodes.foo_items.description'), function ($shortcode) {
    $limit = $shortcode->limit ?: 6;
    $category = $shortcode->category;

    $items = Item::query()
        ->where('status', BaseStatusEnum::PUBLISHED)
        ->with('slugable')
        ->orderBy('created_at', 'DESC')
        ->limit($limit)
        ->withCount('comments')
        ->get();

    return view('plugins/foo::shortcodes.items', compact('items', 'shortcode'))->render();
}, [
    'name' => [
        'title' => trans('plugins/foo::shortcodes.foo_items.name'),
        'type' => 'text',
        'tab' => trans('core/base::forms.content'),
    ],
    'limit' => [
        'title' => trans('core/base::forms.limit'),
        'type' => 'number',
        'default_value' => 6,
        'tab' => trans('core/base::forms.content'),
    ],
    'category' => [
        'title' => trans('plugins/foo::shortcodes.foo_items.category'),
        'type' => 'customSelect',
        'source' => route('foo.categories.list'),
        'tab' => trans('core/base::forms.content'),
    ],
]);
```

### Shortcode View

```blade
<div class="foo-items">
    <h2>{{ $shortcode->name ?: trans('plugins/foo::foo.items') }}</h2>
    <div class="row">
        @foreach ($items as $item)
            <div class="col-md-4 mb-4">
                <div class="card h-100">
                    <a href="{{ route('public.foo.detail', $item->slug) }}">
                        <img src="{{ RvMedia::getImageUrl($item->image, 'medium', false, RvMedia::getDefaultImage()) }}" class="card-img-top" alt="{{ $item->name }}">
                    </a>
                    <div class="card-body">
                        <h5 class="card-title">
                            <a href="{{ route('public.foo.detail', $item->slug) }}">{{ $item->name }}</a>
                        </h5>
                        <p class="card-text">{{ Str::limit($item->description, 100) }}</p>
                    </div>
                </div>
            </div>
        @endforeach
    </div>
</div>
```

## Widgets

### Dashboard Widgets

Create in `src/Widgets/`:

```php
<?php

namespace Botble\Foo\Widgets;

use Botble\Base\Widgets\Card;
use Botble\Foo\Models\Item;

class RecentItemsWidget extends Card
{
    public function __construct()
    {
        parent::__construct();
        $this->setTitle(trans('plugins/foo::foo.recent_items'));
        $this->setIcon('ti ti-box');
        $this->setColor('#f3c200');
        $this->setRoute(route('foo.index'));
        $this->setPermission('foo.index');
    }

    public function getStats(): int
    {
        return Item::query()->where('status', 'published')->count();
    }
}
```

Register in service provider:
```php
add_filter(DASHBOARD_FILTER_ADMIN_LIST, function ($widgets) {
    return (new RecentItemsWidget())
        ->setColumn('col-md-3 col-sm-6')
        ->init($widgets);
}, 9, 1);
```

### Widget Areas

Register custom widget areas:

```php
if (is_plugin_active('widget')) {
    app(WidgetInterface::class)->registerSidebar([
        'id' => 'foo_sidebar',
        'name' => trans('plugins/foo::foo.widgets.sidebar_name'),
        'description' => trans('plugins/foo::foo.widgets.sidebar_description'),
    ]);
}
```

Display in theme:
```blade
{!! dynamic_sidebar('foo_sidebar') !!}
```

## SEO Metadata

### In Controllers

```php
SeoHelper::setTitle($item->name)
    ->setDescription($item->description)
    ->setImage(RvMedia::getImageUrl($item->image))
    ->setUrl($item->url);
```

### In Forms

Add SEO meta box to forms:
```php
->add('seo_meta', 'seoMeta', [
    'label' => trans('packages/seo-helper::seo-helper.meta_box_header'),
])
```

## Plugin Dependencies

Check for dependencies in service provider:

```php
public function register(): void
{
    if (!is_plugin_active('other-plugin')) {
        return;
    }
    // Register services that depend on the other plugin
}
```

## Adding to Settings Menu

```php
if (defined('SETTING_MODULE_SCREEN_NAME')) {
    add_filter('cms_settings_pages', function ($pages) {
        return array_merge($pages, [
            'foo' => [
                'name' => 'plugins/foo::foo.settings',
                'icon' => 'ti ti-box',
                'view' => 'plugins/foo::settings',
                'route' => 'foo.settings',
            ],
        ]);
    });
}
```
