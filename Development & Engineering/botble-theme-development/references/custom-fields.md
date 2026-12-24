# Custom Field Plugin

Source: https://docs.botble.com/cms/plugin-custom-field.html

Adds admin-defined fields to content types (Pages and Blog by default). Activate in
Admin → Plugins; build field groups under Custom Fields with rules controlling where
they appear. Types: text, textarea, number, email, password, select, radio, checkbox,
image, file, repeater, WYSIWYG editor, date, time, date-time. Groups can be
exported/imported as JSON between sites.

## Reading values in theme templates

```php
get_field($model, $alias, $default = null);  // value or default
has_field($model, $alias);                   // existence check
```

```blade
@if (has_field($page, 'hero_enabled') && get_field($page, 'hero_enabled'))
    <h1>{{ get_field($page, 'hero_title') }}</h1>
    <p>{{ get_field($page, 'hero_subtitle', 'Fallback subtitle') }}</p>
@endif
```

Always guard with `has_field()` (or rely on the default) — fields may be absent on some
records or when the plugin is off.

## Repeater fields

```php
get_sub_field(array $item, $alias, $default = null);
has_sub_field(array $item, $alias);
```

```blade
@foreach (get_field($page, 'faq_items', []) as $item)
    <h3>{{ get_sub_field($item, 'question') }}</h3>
    <div>{!! BaseHelper::clean(get_sub_field($item, 'answer')) !!}</div>
@endforeach
```

Repeaters fit genuinely repeatable content: FAQs, team members, testimonials. The docs
include a full FAQ + FAQPage JSON-LD example (build JSON-LD in PHP — see
`seo-and-performance.md` for the escaping rules).

## Support custom fields on your own plugin's models

In the plugin service provider's `boot()`:

```php
use Botble\CustomField\Facades\CustomField;

$this->app->booted(function () {
    if (defined('CUSTOM_FIELD_MODULE_SCREEN_NAME')) {
        CustomField::registerModule(YourModel::class)
            ->registerRule('basic', __('Your plugin'), YourModel::class, function () {
                return YourModel::query()->pluck('name', 'id')->all();
            })
            ->expandRule('other', trans('plugins/custom-field::rules.model_name'), 'model_name', function () {
                return [YourModel::class => __('Your plugin')];
            });
    }
});
```

## Saving / deleting programmatically

```php
CustomField::saveCustomFields($request, $model);  // after creating/updating the model
CustomField::deleteCustomFields($model);          // before deleting the model
```

## Practices

Descriptive field names; several focused groups rather than one giant group; tight
location rules; defaults via the third `get_field()` argument; check existence before
rendering.