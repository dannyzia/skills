# Layouts, Partials & Data Sharing

Sources: https://docs.botble.com/cms/theme-development/theme-layout.html ·
https://docs.botble.com/cms/theme-development/theme-partials.html ·
https://docs.botble.com/cms/theme-development/theme-error-pages.html

## Layouts

`layouts/default.blade.php` wraps every page:

```blade
<!DOCTYPE html>
<html {!! Theme::htmlAttributes() !!}>
<head>
    {!! Theme::header() !!}   {{-- meta, SEO, CSS, head JS --}}
</head>
<body {!! Theme::bodyAttributes() !!}>
    {!! Theme::partial('header') !!}
    {!! Theme::content() !!}  {{-- reserved: renders the page's sub-view --}}
    {!! Theme::partial('footer') !!}
    {!! Theme::footer() !!}   {{-- footer-container JS --}}
</body>
</html>
```

Custom layout: create `layouts/no-sidebar.blade.php`, then optionally expose it as a
page template in `functions/functions.php`:

```php
register_page_template(['no-sidebar' => __('No sidebar')]);
```

Select it per page in the editor's Template dropdown, or force it:

```blade
@php Theme::layout('no-sidebar'); @endphp   {{-- in a view --}}
```
```php
return Theme::layout('no-sidebar')->scope('example', $data)->render(); // in a controller
```

## Sharing data between views and layouts

```php
Theme::set('page', $page);            // or magic: Theme::setPage($page)
Theme::get('page');                   // or Theme::getPage() / Theme::place('page')
Theme::place('foo', 'default');       // with fallback
Theme::has('title');                  // or Theme::hasTitle()
Theme::appendTitle(' | Site'); Theme::prependTitle('Hello: ');
Theme::bind('heavy', fn () => expensive());  // lazy — computed only when read
Theme::getContentArgument('name'); Theme::hasContentArgument('name');
```

`content` is reserved for the sub-view — never `Theme::set('content', ...)`.

Composers attach data whenever a view/partial renders (register in `functions/functions.php`):

```php
Theme::composer(['index', 'page'], fn ($view) => $view->with('categories', get_categories()));
Theme::composer('blog.*', fn ($view) => $view->with('popularPosts', get_popular_posts(5)));
Theme::partialComposer('header', fn ($view) => $view->with('auth', Sentinel::user()));
```

## Partials

Live in `partials/`, organized in subdirectories (`components/`, `home/`, `blog/`...).

```blade
{!! Theme::partial('header') !!}
{!! Theme::partial('components.alert', ['type' => 'success']) !!}
{!! Theme::partial('blog.post-card', ['post' => $post]) !!}
{!! Theme::partialWithLayout('header') !!}      {{-- partials/{CURRENT_LAYOUT}/header --}}
{!! Theme::watchPartial('header') !!}           {{-- theme partials, then application partials --}}
```

Dynamic style switching via theme options:

```blade
@php echo Theme::partial('headers.' . theme_option('header_style', 'default')); @endphp
```

Conditional on plugins/options — keeps the theme safe when plugins are off:

```blade
@if (is_plugin_active('blog'))
    {!! Theme::partial('blog.recent-posts') !!}
@endif
```

Plugin partials can be overridden by creating the same relative path in your theme's
`partials/` directory (e.g. `partials/blog/post.blade.php`).

Keep partials focused, pass only the data they need, and avoid heavy queries inside
frequently rendered partials (use composers + caching instead).

## Error pages (404 / 500 / 503)

Create `views/404.blade.php`, `views/500.blade.php`, `views/503.blade.php`. Key ingredients:

```blade
@php
    SeoHelper::setTitle(__('404 - Not found'));
    Theme::fireEventGlobalAssets();          // loads the theme's CSS/JS on error pages
    Theme::breadcrumb()->add(SeoHelper::getTitle());
@endphp
{!! Theme::partial('header') !!}
{{-- your error markup: code, explanation, link home via BaseHelper::getHomepageUrl() --}}
{!! Theme::partial('footer') !!}
```

Or reuse the package defaults: `@include('packages/theme::errors.404')` (also 500, 503).

Test: visit a bogus URL (404); `php artisan down` (503). Check responsiveness too.