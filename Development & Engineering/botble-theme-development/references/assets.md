# Theme Assets

Source: https://docs.botble.com/cms/theme-development/theme-assets.html

## Adding assets

```php
// From the project's public/ directory (public/css/style.css)
Theme::asset()->add('core-style', 'css/style.css');

// From the active theme's published assets (public/themes/{theme}/css/custom.css)
Theme::asset()->usePath()->add('custom', 'css/custom.css', ['core-style']); // 3rd arg: dependencies

// JS in the footer container (rendered before </body>)
Theme::asset()->container('footer')->usePath()->add('app', 'js/app.js', ['jquery']);

// Borrow another theme's assets
Theme::asset()->usePath('default')->add('default-style', 'css/style.css');
```

Version (cache busting) and HTML attributes:

```php
Theme::asset()->usePath()->add('style', 'css/style.css', [], [], get_cms_version());
Theme::asset()->container('footer')->add('app-js', 'js/app.js', [], ['defer' => true]);
Theme::asset()->add('mobile-css', 'css/mobile.css', [], ['media' => 'screen and (max-width: 768px)']);
```

Shorthands: `style()`, `script()`, `styleUsingPath()`, `scriptUsingPath()`.

Inline code:

```php
Theme::asset()->writeScript('inline-script', 'console.log("hi");');
Theme::asset()->writeStyle('inline-style', 'h1 { font-size: 2rem; }');
Theme::asset()->writeContent('raw', '<script>...</script>'); // no tag wrapper
```

## Rendering in the layout

```blade
<head>
    {!! Theme::asset()->styles() !!}
    {!! Theme::asset()->scripts() !!}
</head>
<body>
    ...
    {!! Theme::asset()->container('footer')->scripts() !!}
</body>
```

Asset URL (e.g. images): `{{ Theme::asset()->url('images/logo.png') }}`.
(`Theme::header()` / `Theme::footer()` in modern layouts render these for you.)

## Removing & conditional groups

```php
// functions/functions.php — e.g. drop language-plugin assets
app()->booted(function () {
    Theme::asset()->remove('language-css');
    Theme::asset()->container('footer')->remove('language-public-js');
});

// Prepare a group ("cook"), load it only when needed ("serve")
Theme::asset()->cook('slider', function ($asset) {
    $asset->add('owl-css', 'libraries/owl-carousel/owl.carousel.css');
    $asset->add('owl-js', 'libraries/owl-carousel/owl.carousel.js', ['jquery']);
});
Theme::asset()->serve('slider');
```

## Where to register

Global assets go in `config.php` → `events.beforeRenderTheme`; layout-specific assets in
`events.beforeRenderLayout.{layout}`. See `hooks-and-events.md`.

## Publishing

Source assets live in the theme folder (`public/` subfolder in new themes, `assets/` in
older ones). They are copied to `public/themes/{name}/` when the theme is activated,
when theme options are saved, or via:

```bash
php artisan cms:theme:assets:publish          # all themes
php artisan cms:theme:assets:publish my-theme # one theme
```

If a new CSS/JS file 404s, it is almost always unpublished — run the command first.

## Building (Vite)

Declare sources in `platform/themes/{theme}/vite.build.mjs`:

```js
export default {
    js:   [{ src: 'assets/js/app.js',     out: 'app.js' }],
    sass: [{ src: 'assets/sass/app.scss', out: 'app.css' }],
}
```

`npm run dev` / `npm run production` from the project root, then publish. Vite minifies
production output **without** adding a `.min` suffix — reference the `out` filenames.