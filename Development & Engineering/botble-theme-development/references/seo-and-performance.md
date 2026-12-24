# SEO & Performance

Sources: https://docs.botble.com/cms/theme-development/theme-seo-optimization.html ·
https://docs.botble.com/cms/theme-development/theme-performance-optimization.html ·
https://docs.botble.com/cms/theme-development/theme-customization-best-practices.html

## SeoHelper

Set in controllers or at the top of views; render once in the layout `<head>` with
`{!! SeoHelper::render() !!}` (modern layouts get it via `Theme::header()`).

```php
SeoHelper::setTitle('Page Title');
SeoHelper::setDescription('Under 160 characters.');
SeoHelper::meta()->setUrl(url()->current());              // canonical
SeoHelper::openGraph()->setTitle('OG Title');
SeoHelper::openGraph()->setDescription('OG description');
SeoHelper::openGraph()->setImage(RvMedia::getImageUrl($post->image));
SeoHelper::openGraph()->setType('article');
SeoHelper::twitter()->setTitle('Card title');
SeoHelper::twitter()->addImage(RvMedia::getImageUrl($post->image));
```

`openGraph()` always prefixes `og:` — for `article:*` use property metas instead:

```php
SeoHelper::meta()->addPropertyMetas([
    'article:published_time' => $post->created_at->toIso8601String(),
    'article:tag' => $post->tags->pluck('name')->implode(', '),
]);
```

Empty values are skipped; metas are keyed by name, so adding the same key twice
**replaces** (join multiple values into one string). The blog plugin already emits these
on single posts. Canonical can be adjusted globally via `add_filter('core_seo_canonical', ...)`.

## Structured data (JSON-LD) — two traps

1. **Don't duplicate core schema.** Blog posts already emit Article JSON-LD
   (Settings → Blog: enable + type; `NewsArticle` only for timely news). Write your own
   only for content types core doesn't cover. BreadcrumbList is also automatic.
2. **Blade escaping breaks JSON-LD.** `{{ $post->name }}` HTML-escapes (`&` → `&amp;`),
   producing invalid JSON. Build the payload in PHP instead:

```php
$headline = html_entity_decode(strip_tags($post->name), ENT_QUOTES | ENT_HTML5, 'UTF-8');
$json = json_encode($schema, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES | JSON_HEX_TAG);
// JSON_HEX_TAG escapes < > so a title can't break out of the <script> block
```

## Sitemap & robots

```php
use Botble\Theme\Events\RenderingSiteMapEvent;
use Botble\Theme\Facades\SiteMapManager;

app('events')->listen(RenderingSiteMapEvent::class, function (): void {
    SiteMapManager::add(route('custom.route'), '2026-01-01', '0.8', 'daily');
});
```

robots.txt: edit via Appearance → Robots.txt Editor; AI-crawler rules via
Settings → Sitemap → AI crawler policy (owns only its `# BEGIN/# END` marker block).
Relocate the file with the `FILTER_ROBOTS_TXT_PATH` filter if needed.

Multilingual: hreflang alternates via `Language::getSupportedLocales()`. Images: descriptive
`alt`, explicit `width`/`height`. Proper H1→H2→H3 hierarchy; semantic HTML; pagination
with `{!! $posts->links() !!}`.

## Performance

- **Assets:** serve minified builds in production (`app()->environment('production')`
  switch in `beforeRenderTheme`), or build with Vite (`vite.build.mjs` + `npm run production`;
  output has no `.min` suffix). Defer non-critical JS (`['defer' => true]`), inline critical CSS.
- **Images:** enable "Convert image to WebP" in media settings for new uploads and use
  `RvMedia::getImageUrl(...)` — appending `.webp` to a URL does NOT convert anything.
  Lazy-load below-the-fold images (`data-src` + IntersectionObserver, or
  `ThemeSupport::registerLazyLoadImages()`).
- **Queries:** eager-load relations (`Post::query()->with('category')->get()`) to avoid
  N+1; paginate large lists; cache expensive reads:

```php
$categories = cache()->remember('categories', 3600, fn () => Category::query()->where('status', 'published')->get());
```

- **Page cache:** use the CMS page cache for eligible public pages only. Respect its
  exclusions (authenticated sessions, carts, checkout) — a shared key like `home-page`
  does not vary by user, language or currency and will serve wrong content.
- **Server:** GZIP + browser caching headers, CDN via `ASSET_URL` (S3/Wasabi/BunnyCDN
  configurable in Settings → Media).
- **Measure:** Lighthouse / PageSpeed Insights; watch LCP, INP, CLS.

## General customization practices

Child theme for minor changes; new theme for major ones. MVC separation; partials for
reusable UI; purpose-specific layouts. Mobile-first responsive CSS; semantic HTML + ARIA;
sufficient contrast. `BaseHelper::clean()` for rich HTML, `@csrf` on forms, server-side
validation. Version-control the theme; document options and overrides.