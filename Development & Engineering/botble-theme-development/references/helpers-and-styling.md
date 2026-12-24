# Theme Helpers, Typography & Localization

Sources: https://docs.botble.com/cms/theme-development/theme-helpers.html ·
https://docs.botble.com/cms/theme-development/theme-typography.html ·
https://docs.botble.com/cms/theme-development/theme-localization.html

## ThemeSupport: ready-made option blocks

Register in `functions/functions.php` — each call adds configured fields to Theme Options:

```php
use Botble\Theme\Supports\ThemeSupport;

ThemeSupport::registerSocialLinks();        // repeater: name, url, icon/image, colors
ThemeSupport::registerToastNotification();  // enable + position + alignment
ThemeSupport::registerPreloader();          // enable + version selector
ThemeSupport::registerSiteCopyright();      // textarea; %Y / %y / :year -> current year
ThemeSupport::registerDateFormatOption();   // admin-selectable date format
ThemeSupport::registerLazyLoadImages();     // enable + placeholder image
ThemeSupport::registerSocialSharing();      // FB, X, Pinterest, LinkedIn, WhatsApp, Email
ThemeSupport::registerSiteLogoHeight();     // px number field (defaultValue: 60 to change)
```

Rendering the values:

```blade
@foreach (ThemeSupport::getSocialLinks() as $link)
    @if ($link->getUrl())
        <a {!! $link->getAttributes(['class' => 'social-link']) !!}>
            {!! $link->getIconHtml(['width' => 20, 'height' => 20]) !!}
            <span>{{ $link->getName() }}</span>
        </a>
    @endif
@endforeach

{!! ThemeSupport::getSiteCopyright() !!}
{{ ThemeSupport::formatDate($post->created_at) }}          {{-- admin format, or pass 'M d, Y' --}}
{!! ThemeSupport::renderSocialSharingButtons($post->url, $post->name) !!}
```

More registrars: `registerFacebookIntegration()`, `registerYoutubeShortcode()` /
`registerGoogleMapsShortcode()` (optional custom view arg),
`registerThemeIconFields(icons: [...], css: ['css/icons.css'], js: [...])`.

Extension filters (priority 120 in docs): `theme_preloader_versions`, `theme_date_formats`,
`theme_icon_list_icons`.

Tracking & custom code (configured in admin, read in views):

```php
ThemeSupport::isGoogleTagManagerEnabled();
ThemeSupport::renderGoogleTagManagerScript();    // in <head>
ThemeSupport::renderGoogleTagManagerNoscript();  // after <body>
ThemeSupport::getCustomJS('header');             // or 'footer' — Appearance -> Custom JS
ThemeSupport::getCustomHtml('body');             // or 'header' / 'footer'
```

## Theme facade site-info helpers

```blade
<a href="{{ route('public.index') }}">
    {!! Theme::getLogoImage(['class' => 'logo', 'alt' => Theme::getSiteTitle()]) !!}
</a>
<link rel="icon" href="{{ Theme::getFavicon() }}">
<p>{!! Theme::getSiteCopyright() !!}</p>
{!! Theme::renderSocialSharing($post->url, $post->name) !!}
```

Also: `Theme::getLogo('logo_dark')` (option key variants), `Theme::formatDate($date)`,
`Theme::termAndPrivacyPolicyUrl()`. These honor the branding filters (`theme_logo`, etc.).

## Typography

Register in `functions/functions.php`; fields appear in Theme Options automatically and
CSS variables + Google Fonts imports are generated:

```php
use Botble\Theme\Facades\Theme;
use Botble\Theme\Typography\TypographyItem;

Theme::typography()
    ->registerFontFamilies([
        new TypographyItem('primary', __('Primary'), 'Roboto', ['300', '400', '700']),
        new TypographyItem('system', __('System'), 'system-ui', isGoogleFont: false),
    ])
    ->registerFontSizes([
        new TypographyItem('h1', __('Heading 1'), 36),
        new TypographyItem('body', __('Body'), 16),
    ]);
```

- Constructor: `name, label, default, fontWeights (optional), isGoogleFont (default true)`.
- Use the generated variables in CSS: `font-family: var(--primary-font);`,
  `font-size: var(--body-size, 14px);`.
- Option keys: `tp_{name}_font` / `tp_{name}_size` (families fall back to legacy `{name}_font`).
- Manage: `removeFontFamilies('secondary')` (or array), `removeFontSizes(...)`,
  `getFontFamilies()`, `getFontSizes()`.

## Localization

Wrap all strings: `{{ __('Text you want to translate here') }}` (Blade) / `__('Hello')` (PHP).

Add JSON files in `platform/themes/{theme}/lang/`, e.g. `lang/vi.json`:

```json
{
    "Text you want to translate here": "Đoạn văn bản mà bạn muốn dịch",
    "Hello": "Xin chào"
}
```

Admins can also translate from the UI: Settings → Languages (add language), then
Settings → Theme translations. Full example: the Ripple theme.