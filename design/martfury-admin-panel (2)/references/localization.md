# Translation, RTL & Multi-language

## Theme translations & admin translations

- Static theme strings ("Read more", "Contact", "Search"): **Settings → Theme Translations**.
- Admin panel strings: **Settings → Other Translations** (use "Import group" after updates
  to pull in new keys).

## RTL

Add the RTL language under **Settings → Languages** and set its **Text direction** to
"Right to left" — the theme renders RTL layouts for RTL locales automatically. No code or
separate theme needed.

## Multi-language (`Settings → Languages`)

Add languages (name, Laravel locale e.g. `en`, ISO 639-1 code e.g. `en`, text direction,
flag, order), then click the **Is default?** star to change the default.

Settings tab: **Hide default language in URL** (on = default at `/about-us`, others at
`/vi/about-us`), **Language display** (flag+name / flag / name), **Switcher display**
(dropdown / inline), **Hide languages**, **Auto-detect user language**.

⚠ Auto-detect reads the browser's `Accept-Language` header, not location — if visitors land
on English despite a non-English default, turn it off.

### Translating content

Each language has its own content record: open a page/post, switch the language tab in the
editor, fill that language's fields. Slugs are NOT auto-translated — edit the slug per
language tab for localized URLs. Most settings are per-language; visual fields (colors,
logos, layout) can be marked `-&gt;shared()` in theme options config. Widgets fall back to the
default language when no locale-specific config exists.

### Reducing to one language

Adding a language clones every menu for that locale (slugs like `main-menu-vi`). WARNING:
never deactivate the Language plugin to hide the switcher — the location then renders all
cloned menus stacked. Correct order:
1. `Settings → Languages` — delete extra languages.
2. `Appearance → Menus` — delete leftover cloned menus (deleting a language does not).
3. Keep the Language plugin active — with one language the switcher disappears on its own.
4. `Platform Administration → Cache Management` — clear caches.

### Disabling multi-language entirely

Only if no extra language was ever added: `Plugins → Installed Plugins` → deactivate
**Language** and **Language Advanced**. Otherwise follow the reduction steps above first.