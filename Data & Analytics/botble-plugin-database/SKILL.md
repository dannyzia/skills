---
name: botble-plugin-database
description: Guide for Botble CMS plugin database layer. Use this skill when creating migrations, seeders, helper files (constants.php, helpers.php), models with relationships, and custom validation rules. Covers migration structure, seeding, Eloquent models extending BaseModel, and one-to-many/many-to-many relationships.
---

# Botble Plugin Database Guide

## Migrations

Migrations create and modify database tables. Located in `database/migrations/`.

```php
<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class () extends Migration {
    public function up(): void
    {
        Schema::create('foo_items', function (Blueprint $table) {
            $table->id();
            $table->string('name', 255);
            $table->string('description', 400)->nullable();
            $table->longText('content')->nullable();
            $table->string('status', 60)->default('published');
            $table->integer('user_id')->unsigned();
            $table->string('image', 255)->nullable();
            $table->timestamps();
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('foo_items');
    }
};
```

**Guidelines:**
- Give migrations descriptive names
- Include both `up()` and `down()` methods
- Use Schema builder for creating/modifying tables
- Follow Laravel migration conventions
- Modify the initial migration before activating the plugin

## Seeders

Seeders populate the database with test data. Located in `database/seeders/`.

```php
<?php

namespace Botble\Foo\Database\Seeders;

use Botble\Base\Supports\BaseSeeder;
use Botble\Foo\Models\Item;

class FooSeeder extends BaseSeeder
{
    public function run(): void
    {
        Item::truncate();

        for ($i = 1; $i <= 20; $i++) {
            Item::create([
                'name' => 'Sample Item ' . $i,
                'description' => 'This is a sample item',
                'content' => 'Detailed content for sample item ' . $i,
                'status' => 'published',
                'user_id' => 1,
            ]);
        }
    }
}
```

## Helpers

### constants.php

Define PHP constants for your plugin. Must include a screen name constant.

```php
if (!defined('FOO_MODULE_SCREEN_NAME')) {
    define('FOO_MODULE_SCREEN_NAME', 'foo');
}
```

The module screen name constant identifies your plugin for custom fields, hooks, etc.

### helpers.php

Utility functions specific to your plugin:

```php
if (!function_exists('foo_get_items')) {
    /**
     * Get a list of items
     *
     * @param int $limit
     * @param array $with
     * @return \Illuminate\Database\Eloquent\Collection
     */
    function foo_get_items(int $limit = 10, array $with = [])
    {
        return Item::query()
            ->where('status', 'published')
            ->orderBy('created_at', 'DESC')
            ->with($with)
            ->limit($limit)
            ->get();
    }
}
```

**Guidelines:**
- Wrap in `!function_exists()` check to avoid conflicts
- Prefix function names with plugin name
- Include proper PHPDoc comments
- Use dependency injection through service container when possible

## Models

Models represent database tables and define relationships. Located in `src/Models/`.

### Basic Model

```php
<?php

namespace Botble\Foo\Models;

use Botble\Base\Casts\SafeContent;
use Botble\Base\Enums\BaseStatusEnum;
use Botble\Base\Models\BaseModel;
use Illuminate\Database\Eloquent\Relations\BelongsTo;

class Item extends BaseModel
{
    protected $table = 'foo_items';

    protected $fillable = [
        'name',
        'description',
        'content',
        'status',
        'user_id',
        'image',
    ];

    protected $casts = [
        'status' => BaseStatusEnum::class,
        'name' => SafeContent::class,
        'description' => SafeContent::class,
    ];

    public function user(): BelongsTo
    {
        return $this->belongsTo(\Botble\ACL\Models\User::class, 'user_id');
    }
}
```

**Key properties:**
- `$table`: Table name (prefix with plugin name)
- `$fillable`: Mass-assignable attributes
- `$casts`: Attribute type casting (status, safe content, dates, etc.)

## Relationships

### One-to-Many

**Migration:**
```php
Schema::create('foo_categories', function (Blueprint $table) {
    $table->id();
    $table->string('name', 255);
    $table->string('slug', 255)->unique();
    $table->string('status', 60)->default('published');
    $table->timestamps();
});

Schema::create('foo_items', function (Blueprint $table) {
    $table->id();
    $table->string('name', 255);
    $table->foreignId('category_id')->nullable()->references('id')->on('foo_categories')->onDelete('set null');
    $table->timestamps();
});
```

**Category Model:**
```php
public function items(): HasMany
{
    return $this->hasMany(Item::class, 'category_id');
}
```

**Item Model:**
```php
public function category(): BelongsTo
{
    return $this->belongsTo(Category::class, 'category_id');
}
```

## Custom Validation Rules

Create rule classes in `src/Rules/`:

```php
<?php

namespace Botble\Foo\Rules;

use Botble\Foo\Models\Item;
use Illuminate\Contracts\Validation\Rule;

class UniqueItemSlug implements Rule
{
    protected int $itemId;

    public function __construct(int $itemId = 0)
    {
        $this->itemId = $itemId;
    }

    public function passes($attribute, $value): bool
    {
        $item = Item::query()->where('slug', $value)->first();

        if (!$item) {
            return true;
        }

        if ($item->id === $this->itemId) {
            return true;
        }

        return false;
    }

    public function message(): string
    {
        return trans('plugins/foo::validation.slug_unique');
    }
}
```

Usage in request class:
```php
public function rules(): array
{
    return [
        'slug' => ['required', 'string', 'max:255', new UniqueItemSlug($this->route('item'))],
    ];
}
```
