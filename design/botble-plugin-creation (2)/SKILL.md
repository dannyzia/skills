---
name: botble-plugin-creation
description: Guide for creating and managing Botble CMS plugins. Use this skill whenever creating a new plugin, setting up plugin.json manifest, implementing plugin lifecycle (activate/deactivate/remove), structuring plugins, or troubleshooting missing artisan commands. Covers the cms:plugin:create command, directory layout, and plugin.json configuration.
---

# Botble Plugin Creation Guide

## Creating a Plugin

Use the artisan command:
```bash
php artisan cms:plugin:create <plugin-name>
```

Example:
```bash
php artisan cms:plugin:create foo
```

This generates the standard structure in `platform/plugins/<plugin-name>/`.

### Troubleshooting

If you get command not found errors, delete the `/vendor` folder and run:
```bash
composer install
```

Dev tools are removed in download packages. Reinstalling vendor restores artisan commands.

## Plugin Structure

### Directory Layout

```
platform/plugins/foo/
├── config/
│   └── permissions.php       # Admin permissions
├── database/
│   ├── migrations/           # Database migrations
│   └── seeders/              # Database seeders
├── helpers/                  # Utility functions and constants
├── resources/
│   ├── assets/               # CSS, JS, images
│   ├── lang/                 # Translations
│   └── views/                # Plugin views
├── routes/                   # Web and API routes
│   └── web.php
├── src/
│   ├── Forms/                # Form builders
│   ├── Http/
│   │   ├── Controllers/      # Admin and public controllers
│   │   └── Requests/         # Form request validation
│   ├── Models/               # Eloquent models
│   ├── Providers/
│   │   └── FooServiceProvider.php
│   ├── Repositories/         # Data access layer
│   └── Plugin.php            # Plugin lifecycle
└── plugin.json               # Plugin manifest
```

### plugin.json (Required)

Every plugin requires a `plugin.json` file as its manifest:

```json
{
    "name": "Foo",
    "namespace": "Botble\\Foo\\",
    "provider": "Botble\\Foo\\Providers\\FooServiceProvider",
    "author": "Your Name",
    "url": "https://yourwebsite.com",
    "version": "1.0",
    "description": "A simple foo plugin for Botble CMS",
    "minimum_core_version": "7.3.0"
}
```

**Fields:**
- `name`: Display name (use PascalCase, e.g., `Foo`, `Ecommerce`)
- `namespace`: PHP namespace (must end with double backslash `\\`)
- `provider`: Fully qualified service provider class name
- `author`: Plugin author name
- `url`: Website URL
- `version`: Version number
- `description`: Brief description
- `minimum_core_version`: Minimum Botble CMS version required

### Plugin.php Lifecycle

The `Plugin.php` class handles activation, deactivation, and removal:

```php
<?php

namespace Botble\Foo;

use Botble\PluginManagement\Abstracts\PluginOperationAbstract;
use Illuminate\Support\Facades\Schema;
use Botble\Setting\Facades\Setting;

class Plugin extends PluginOperationAbstract
{
    public static function activate(): void
    {
        // Run when plugin is activated
        // Set default settings, create tables, etc.
        Setting::set('foo_items_per_page', 10)->save();
    }

    public static function deactivate(): void
    {
        // Run when plugin is deactivated
        // Temporarily disable functionality
    }

    public static function remove(): void
    {
        // Run when plugin is completely removed
        // Clean up tables, settings, data
        Schema::dropIfExists('foo_items');
        Schema::dropIfExists('foo_categories');
        Setting::delete(['foo_items_per_page', 'foo_display_author']);
    }
}
```

**Methods:**
- `activate()`: Initialize settings, run migrations, set up data
- `deactivate()`: Temporarily disable (keep data intact)
- `remove()`: Full cleanup - drop tables, delete settings, remove data

## Configuration Files

### permissions.php

Define admin permissions in `config/permissions.php`:

```php
return [
    [
        'name' => 'Foo',
        'flag' => 'foo.index',
    ],
    [
        'name' => 'Create',
        'flag' => 'foo.create',
        'parent_flag' => 'foo.index',
    ],
    [
        'name' => 'Edit',
        'flag' => 'foo.edit',
        'parent_flag' => 'foo.index',
    ],
    [
        'name' => 'Delete',
        'flag' => 'foo.destroy',
        'parent_flag' => 'foo.index',
    ],
];
```

**Fields:**
- `name`: Display name of the permission
- `flag`: Unique permission identifier (format: `plugin.action`)
- `parent_flag`: Optional parent for hierarchical permissions

## Naming Conventions

- **Plugin Name**: PascalCase (e.g., `Foo`, `Ecommerce`)
- **Database Tables**: Prefix with plugin name (e.g., `foo_items`, `foo_categories`)
- **Routes**: kebab-case route names (e.g., `foo.items.create`)
- **Translation Keys**: dot notation, lowercase (e.g., `plugins/foo::items.create`)
- **Constants**: SCREAMING_SNAKE_CASE (e.g., `FOO_MODULE_SCREEN_NAME`)
- **Classes**: PascalCase (e.g., `ItemController`, `FooServiceProvider`)
- **Methods**: camelCase (e.g., `getItems()`, `createItem()`)
- **Variables**: snake_case (e.g., `$item_count`, `$user_id`)
