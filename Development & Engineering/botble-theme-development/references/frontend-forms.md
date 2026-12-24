# Frontend Forms (FormFront) & Contact Form Plugin

Sources: https://docs.botble.com/cms/theme-development/theme-frontend-forms.html ·
https://docs.botble.com/cms/plugin-contact-form.html

## FormFront: themed frontend forms

`Botble\Theme\FormFront` is the base class plugins (Contact, Member, Newsletter) use so
forms match the active theme. Build your own in three steps:

**1. Form class** (`src/Forms/ContactForm.php`):

```php
namespace Theme\YourTheme\Forms;

use Botble\Base\Forms\FieldOptions\TextFieldOption;
use Botble\Base\Forms\FieldOptions\TextareaFieldOption;
use Botble\Base\Forms\Fields\EmailField;
use Botble\Base\Forms\Fields\TextField;
use Botble\Base\Forms\Fields\TextareaField;
use Botble\Theme\FormFront;

class ContactForm extends FormFront
{
    public function setup(): void
    {
        $this->setFormInputWrapperClass('mb-3')
            ->setFormInputClass('form-control')
            ->setFormLabelClass('form-label')
            ->addAsteriskToMandatoryFields()
            ->contentOnly()
            ->add('name', TextField::class, TextFieldOption::make()->label(__('Name'))->required())
            ->add('email', EmailField::class, TextFieldOption::make()->label(__('Email'))->required())
            ->add('message', TextareaField::class, TextareaFieldOption::make()->label(__('Message'))->required()->rows(5));
    }
}
```

**2. Validation request** (`src/Http/Requests/ContactRequest.php`): extend
`Botble\Support\Http\Requests\Request`, define `rules()` (e.g.
`'email' => ['required', 'email', 'max:60']`).

**3. Register** in `functions/functions.php`:

```php
use Botble\Theme\FormFrontManager;

FormFrontManager::register(ContactForm::class, ContactRequest::class);
```

Render: `{!! \Theme\YourTheme\Forms\ContactForm::create()->renderForm() !!}`.
Partial rendering: `renderForm(showStart: false, showEnd: false)` (fields only);
`showFields` also available. Styling is applied automatically to inputs, wrappers and
labels; checkbox/radio handled separately.

Filter hooks: `form_front_form_start`, `form_front_form_end`,
`form_front_before_submit_button`.
Manager API: `remove()`, `forms()`, `formRequestOf()`, `formByRequest()`.

## Contact Form plugin

Shortcode (page content or Blade):

```blade
{!! do_shortcode('[contact-form display_fields="name,email,phone,address,subject" mandatory_fields="name,email"][/contact-form]') !!}
```

Defaults: display `phone,email,address,subject`; mandatory `email`. Fields and required
flags are also configurable in the shortcode panel in the page editor.

Custom markup: pass `view="theme.your-theme::partials.contact-form"` and create
`views/partials/contact-form.blade.php`; simplest content: `{!! $form->renderForm() !!}`.

Extra fields without code: Contact → Custom Fields (name, type, required, order) —
they appear in the form automatically.

Programmatic:

```php
use Botble\Contact\Forms\Fronts\ContactForm;

echo ContactForm::createFromArray([
    'display_fields' => 'name,email,phone,subject',
    'mandatory_fields' => 'name,email',
])->renderForm();
```

React to submissions (e.g. CRM sync):

```php
Event::listen(\Botble\Contact\Events\SentContactEvent::class, function ($event): void {
    $contact = $event->contact; // ->name, ->email, ->content, ...
});
```

Admin wiring: recipients in Settings → Contact (blank = admin emails); email templates in
Settings → Email templates → Contact; spam controls: blacklisted keywords (Settings →
Contact), blacklisted email domains (Settings → Email rules), CAPTCHA plugin integration.
Submissions list: Contact → Contacts. Style via the `.contact-form` class; AJAX handling
lives in `contact-public.js` (overridable).