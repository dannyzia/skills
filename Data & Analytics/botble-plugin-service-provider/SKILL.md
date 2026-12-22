---
name: botble-plugin-service-provider
description: Guide for Botble CMS plugin service providers. Use this skill when setting up a plugin's FooServiceProvider, loading helpers/constants, configuring the LoadAndPublishDataTrait (views, translations, migrations, configs, routes), registering admin dashboard menu items, or adding booted hooks and filters. Covers both register() and boot() methods.
---

# Botble Plugin Service Provider Guide

## Service Provider Overview

The service provider (`src/Providers/FooServiceProvider.php`) is the main entry point of a plugin. It registers routes, views, translations, and other resources.

A plugin must have this file. It extends Laravel's `ServiceProvider` and uses the `LoadAndPublishDataTrait`.

```php
<?php

namespace Botble\Foo\Providers;

use Botble\Base\Traits\LoadAndPublishDataTrait;
use Botble\Base\Facades\DashboardMenu;
use Botble\Foo\Models\Item;
use Illuminate\Support\ServiceProvider;

class FooServiceProvider extends ServiceProvider
{
    use LoadAndPublishDataTrait;

    public function register(): void
    {
        // Load helpers
        $this->app->make('files')->requireOnce(__DIR__ . '/../../helpers/constants.php');
        $this->app->make('files')->requireOnce(__DIR__ . '/../../helpers/helpers.php');
    }

    public function boot(): void
    {
        $this
            ->setNamespace('plugins/foo')
            ->loadHelpers()
            ->loadAndPublishConfigurations(['permissions'])
            ->loadMigrations()
            ->loadAndPublishTranslations()
            ->loadAndPublishViews()
            ->loadRoutes(['web']);

        // Register admin menu
        DashboardMenu::default()->beforeRetrieving(function (): void {
            DashboardMenu::make()
                ->registerItem([
                    'id' => 'cms-plugins-foo',
                    'priority' => 5,
                    'parent_id' => null,
                    'name' => 'plugins/foo::foo.name',
                    'icon' => 'ti ti-box',
                    'url' => route('foo.index'),
                    'permissions' => ['foo.index'],
                ]);
        });

        $this->app->booted(function () {
            // Code to run after application is fully booted
        });
    }
}
```

## register() Method

Use `register()` to bind implementations to the service container. This is where you:
- Register repositories
- Register services
- Load helper files

```php
public function register(): void
{
    // Load constants and helper functions
    $this->app->make('files')->requireOnce(__DIR__ . '/../../helpers/constants.php');
    $this->app->make('files')->requireOnce(__DIR__ . '/../../helpers/helpers.php');
}
```

## boot() Method

Use `boot()` for everything that runs after all providers are registered. This is where you:
- Load and publish assets
- Register routes
- Add menu items
- Add hooks, filters, actions

## LoadAndPublishDataTrait Methods

### setNamespace()

Set the namespace for views, translations, and other assets:

```php
$this->setNamespace('plugins/foo');
```

This makes views accessible as `plugins/foo::view-name` and translations as `plugins/foo::key`.

### loadHelpers()

Load all PHP files from the helpers directory:

```php
$this->loadHelpers();
```

### loadAndPublishConfigurations()

Load and publish configuration files (like permissions.php):

```php
$this->loadAndPublishConfigurations(['permissions']);
```

### loadMigrations()

Load database migrations from `database/migrations/`:

```php
$this->loadMigrations();
```

Migrations run automatically when the plugin is activated.

### loadAndPublishTranslations()

Load and publish translation files from `resources/lang/`:

```php
$this->loadAndPublishTranslations();
```

### loadAndPublishViews()

Load and publish view files from `resources/views/`:

```php
$this->loadAndPublishViews();
```

### loadRoutes()

Load route files with specified middleware:

```php
$this->loadRoutes(['web']);
```

## Dashboard Menu Registration

Register admin menu items using `DashboardMenu`:

```php
DashboardMenu::default()->beforeRetrieving(function (): void {
    DashboardMenu::make()
        ->registerItem([
            'id' => 'cms-plugins-foo',
            'priority' => 5,
            'parent_id' => null,
            'name' => 'plugins/foo::foo.name',
            'icon' => 'ti ti-box',
            'url' => route('foo.index'),
            'permissions' => ['foo.index'],
        ]);
});
```

**Menu item properties:**
- `id`: Unique menu item ID
- `priority`: Position in menu (lower = higher)
- `parent_id`: Parent ID for submenu items (null for top-level)
- `name`: Translation key for menu name
- `icon`: CSS icon class (e.g., `ti ti-box`)
- `url`: Route URL
- `permissions`: Array of required permission flags

## Booted Hooks

Run code after the application is fully booted:

```php
$this->app->booted(function () {
    // Register assets, add filters, etc.
});
```

Example: Registering assets after boot:
```php
$this->app->booted(function () {
    add_action(BASE_ACTION_ENQUEUE_SCRIPTS, [$this, 'registerAssets'], 99);
});
```

## Adding Settings Page to CMS Menu

To add a settings page:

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
