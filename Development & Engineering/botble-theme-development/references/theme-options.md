# Theme Options

Source: https://docs.botble.com/cms/theme-development/theme-options.html

Theme options are admin-editable settings (Appearance → Theme Options). Register them in
`functions/theme-options.php` inside a `RenderingThemeOptionSettings` listener.

## Recommended: object-oriented sections & fields

```php
use Botble\Theme\Events\RenderingThemeOptionSettings;
use Botble\Theme\Facades\ThemeOption;
use Botble\Theme\ThemeOption\ThemeOptionSection;
use Botble\Theme\ThemeOption\Fields\TextField;
use Botble\Theme\ThemeOption\Fields\MediaImageField;

app('events')->listen(RenderingThemeOptionSettings::class, function (): void {
    ThemeOption::setSection(
        ThemeOptionSection::make('opt-text-subsection-general')
            ->title(__('General'))->description(__('General settings'))
            ->icon('ti ti-home')->priority(0)
            ->fields([
                TextField::make()->name('copyright')->label(__('Copyright'))
                    ->defaultValue('© ' . now()->year . ' My Company')
                    ->placeholder(__('Change copyright'))->maxLength(120)
                    ->helperText(__('Copyright on footer of site')),
            ])
    );

    ThemeOption::setSection(
        ThemeOptionSection::make('opt-text-subsection-logo')
            ->title(__('Logo'))->icon('ti ti-photo')->priority(1)
            ->fields([MediaImageField::make()->name('logo')->label(__('Logo'))])
    );
});
```

Field classes live in `Botble\Theme\ThemeOption\Fields\`:

| Class | Notes |
|---|---|
| `TextField`, `TextareaField` | `->placeholder()`, `->maxLength()`, `->rows()` |
| `NumberField` | `->min()`, `->max()` |
| `SelectField`, `RadioField`, `CheckboxField` | `->choices(['key' => __('Label')])`; checkbox default is an array |
| `MediaImageField` | media-library picker (logos, banners) |
| `ColorField` | `->defaultValue('#ffffff')` |
| `EditorField` | WYSIWYG HTML |
| `OnOffField` | boolean toggle, `->defaultValue(true)` |
| `CustomHtmlField` | `->html('<p>…</p>')` informational block |
| `RepeaterField` | `->fields([TextField::make()->name('text'), MediaImageField::make()->name('image')])` |

All support `->name()`, `->label()`, `->defaultValue()`, `->helperText()`.

## Legacy array approach (still supported)

```php
theme_option()
    ->setSection(['title' => __('Logo'), 'id' => 'opt-text-subsection-logo', 'subsection' => true, 'icon' => 'ti ti-photo'])
    ->setField([
        'id' => 'logo', 'section_id' => 'opt-text-subsection-logo', 'type' => 'mediaImage',
        'label' => __('Logo'), 'attributes' => ['name' => 'logo', 'value' => null],
    ]);
```

`type` maps to the field classes above (`text`, `textarea`, `number`, `select`, `radio`,
`checkbox`, `mediaImage`, `color`, `editor`, `onOff`, `customHtml`, `repeater`). Match the
style already used by the theme you are editing.

## Reading & writing values

```blade
{{ theme_option('copyright') }}                    {{-- escaped text --}}
{{ theme_option('site_title', 'Default value') }}  {{-- with fallback --}}
{!! theme_option('custom_html') !!}                {{-- HTML you trust/sanitize --}}
```

```php
Theme::setOption('option_name', 'value');
Theme::saveOptions(); // persist to database
```

Image options store a media path — resolve with `RvMedia::getImageUrl(theme_option('logo'))`.

## Practices

Group related options into sections; always set sensible defaults and helper text;
validate user input; don't store large datasets in options (use content types instead).