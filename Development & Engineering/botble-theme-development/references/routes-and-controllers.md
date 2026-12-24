# Theme Routes & Controllers (MVC)

Sources: https://docs.botble.com/cms/theme-development/theme-routes.html ·
https://docs.botble.com/cms/theme-development/theme-mvc-pattern.html

Routes live in `platform/themes/{theme}/routes/web.php` and load automatically when the
theme is active. Controllers/models live in `src/` under the theme's namespace.

## Register routes (recommended)

`Theme::registerRoutes()` applies the web + core middleware and the
`BASE_FILTER_GROUP_PUBLIC_ROUTE` filter for you:

```php
<?php

use Botble\Base\Http\Middleware\RequiresJsonRequestMiddleware;
use Botble\Theme\Facades\Theme;
use Illuminate\Support\Facades\Route;
use Theme\YourTheme\Http\Controllers\YourThemeController;

Theme::registerRoutes(function (): void {
    Route::group(['controller' => YourThemeController::class], function (): void {
        Route::get('custom-page', 'getCustomPage')->name('public.custom-page');

        Route::middleware(RequiresJsonRequestMiddleware::class)->group(function (): void {
            Route::get('ajax/search', 'getSearch')->name('public.ajax.search');
        });
    });
});

Theme::routes(); // loads default theme routes — keep it LAST
```

Custom routes must come **before** `Theme::routes()` or default catch-all routes shadow them.

## Conventions

- Route names: `public.` prefix (`public.ajax.load-more` for AJAX).
- Controller methods: `get*` for GET, `post*` for POST.
- URLs in kebab-case (`product-category`), parameter variables in camelCase (`{productCategory}`).
- AJAX endpoints returning JSON: wrap in `RequiresJsonRequestMiddleware`.

## Route patterns

```php
Route::get('category/{slug}', 'getCategory')->name('public.category');
Route::get('products/{category}/{product}', 'getProduct')->name('public.product');
Route::get('blog/{slug?}', 'getBlog')->name('public.blog');            // optional param
Route::get('products/{id}', 'getProduct')->where('id', '[0-9]+');     // constraint
Route::get('contact', 'getContact')->name('public.contact');
Route::post('contact', 'postContact')->name('public.contact.post');   // form submit
```

Legacy style (still works, not recommended): `Route::group(['namespace' => ..., 'middleware' => 'web'], ...)`
wrapping `apply_filters(BASE_FILTER_GROUP_PUBLIC_ROUTE, [])`.

## Controllers

```php
namespace Theme\YourTheme\Http\Controllers;

use Botble\Base\Http\Controllers\BaseController;
use Botble\Theme\Facades\Theme;

class YourThemeController extends BaseController
{
    public function getCustomPage()
    {
        return Theme::layout('no-sidebar')
            ->scope('custom-page', ['data' => 123])
            ->render(); // views/custom-page.blade.php
    }
}
```

Useful variants:

```php
$theme = Theme::uses('default')->layout('mobile');   // pick theme + layout
$theme->of('home.index')->content();                 // rendered content only, no layout
$theme->scope('home.index')->location();             // theme::views.home.index
$theme->scope('home.index')->location(true);         // real file path
```

Shared setup via constructor injection:

```php
use Botble\Theme\Contracts\Theme;

public function __construct(Theme $theme)
{
    $this->theme = $theme->uses('default')->layout('ipad');
}
// later: $this->theme->layout('desktop'); $this->theme->of('somewhere.index')->render();
```