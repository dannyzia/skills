# Widgets & Sidebars

Source: https://docs.botble.com/cms/theme-development/theme-widget.html

Widgets are admin-configurable content blocks placed into widget areas (sidebars).

## Widget areas

Register in `functions/functions.php`, render in a layout/partial:

```php
register_sidebar([
    'id' => 'sidebar_name',
    'name' => __('Sidebar Name'),
    'description' => __('Shown in the widgets admin screen'),
]);
```
```blade
{!! dynamic_sidebar('sidebar_name') !!}
```

## Create a widget

```bash
php artisan cms:widget:create my-widget   # into the ACTIVE theme's widgets/ folder
php artisan cms:widget:remove my-widget
```

(Dev commands missing? Delete `/vendor`, `composer install`.) Configure at `/admin/widgets`.
Study the widgets in the default themes (Ripple, NewsTV) as working examples.

Structure: `widgets/my-widget/my-widget.php` (class) + `widgets/my-widget/templates/frontend.blade.php`.

## Widget class (recommended form API)

```php
<?php

use Botble\Base\Forms\FieldOptions\TextFieldOption;
use Botble\Base\Forms\FieldOptions\TextareaFieldOption;
use Botble\Base\Forms\Fields\TextField;
use Botble\Base\Forms\Fields\TextareaField;
use Botble\Widget\AbstractWidget;
use Botble\Widget\Forms\WidgetForm;

class ExampleWidget extends AbstractWidget
{
    public function __construct()
    {
        parent::__construct([
            'name' => __('Example Widget'),
            'description' => __('This is an example widget'),
            'title' => null,      // default config values
            'content' => null,
        ]);
    }

    protected function settingForm(): WidgetForm|string|null
    {
        return WidgetForm::createFromArray($this->getConfig())
            ->add('title', TextField::class, TextFieldOption::make()->label(__('Title')))
            ->add('content', TextareaField::class, TextareaFieldOption::make()->label(__('Content'))->rows(4));
    }

    public function data(): array
    {
        return []; // extra data for the templates
    }
}
```

Register via `widgets/my-widget/registration.php`:

```php
<?php
require_once __DIR__ . '/example-widget.php';
register_widget(ExampleWidget::class);
```

…or call `register_widget(ExampleWidget::class)` in `functions/functions.php`.

Frontend template (`templates/frontend.blade.php`) receives `$config`:

```blade
@if ($config['title'])
    <h3 class="widget-title">{{ $config['title'] }}</h3>
@endif
<div class="widget-content">{!! BaseHelper::clean($config['content']) !!}</div>
```

A `templates/backend.blade.php` form still works (legacy) but `settingForm()` gives
validation, styling and type safety — prefer it.

## Extending plugin widgets

```php
use Botble\Blog\Widgets\Fronts\Categories;

class BlogCategoriesWidget extends Categories
{
    protected function settingForm(): WidgetForm|string|null
    {
        return parent::settingForm()->add('custom_class', TextField::class,
            NameFieldOption::make()->label(__('Custom CSS Class')));
    }
}
```

Override `data()` similarly, merging `parent::data()` with your additions.

## Form fields for settingForm()

`TextField`, `TextareaField`, `EditorField` (WYSIWYG), `NumberField`, `SelectField`
(`->choices([...])`), `OnOffField`, `RadioField`, `CheckboxField` — each with a matching
`*FieldOption::make()->label(...)` builder from `Botble\Base\Forms\FieldOptions`.