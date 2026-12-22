# Filling and submitting web forms over CDP

## Survey before filling

- Enumerate ALL fields first via one `js()` pass: tag/type/name/id plus nearby label text for every input/select/textarea. The name/id is the stable handle; label text is what you match the user's field table against.
- For SELECTs, read the option TEXT list before choosing and match exact text ("Metric Ton", not "MT") — option values are often opaque IDs. When the user's wording has no exact option ("Per Metric Ton (MT)"), pick the closest option text; never free-text into a select.

## Setting values so site scripts see them

- Plain `el.value =` fires no events, so framework validation/serialization misses the change. Use the native prototype setter, then dispatch:

```js
const proto = el.tagName === 'TEXTAREA' ? HTMLTextAreaElement.prototype
            : el.tagName === 'SELECT'    ? HTMLSelectElement.prototype
            : HTMLInputElement.prototype;
Object.getOwnPropertyDescriptor(proto, 'value').set.call(el, val);
el.dispatchEvent(new Event('input',  {bubbles: true}));
el.dispatchEvent(new Event('change', {bubbles: true}));
```

- Radios/checkboxes: `el.click()`, not value writes.
- After filling, verify with a readback pass: value + `selectedOptions[0].text` + radio `checked` for every field, diffed against the requested entries. One round-trip; catches mapping mistakes before they are submitted.

## Undocumented server-side length limits

- Forms routinely omit `maxlength` on short fields while the server still rejects them ("This value is too long. It should have N characters or less") — and only after submit. Keep spec/advantage-style fields under ~80 chars and pure duration fields ("7-10 days") under ~10 unless the form itself allows more.
- After a rejected submit, map each error element to its field by walking up from the error to the nearest ancestor container that holds an input — do not guess from field order.
- Stale error markup stays in the DOM after the values are fixed; it clears only on the next POST. Judge readiness by field lengths, not by error elements disappearing.

## Submitting through JS confirm dialogs (bootbox)

- Click the submit button via JS `.click()`, not `click_at_xy` — the confirm modal that opens can cover the button area, so a repeat coordinate click lands on the overlay and does nothing visible.
- After the submit click, POLL (~0.5 s interval, up to ~6 s) for a visible modal (`.bootbox.modal`, `.modal.in`, `[role=dialog]`) and click its confirm button ("Yes"/"Save") via JS in the same pass. A fixed sleep plus one check misses slow-opening dialogs.
- Editorially reviewed listing sites word the confirm as "no further changes until approved" — that is the normal submit path, not a reason to stop, when the request was an explicit add/update.

## Timeouts right after a successful submit

- `Runtime.evaluate` / `Page.captureScreenshot` IPC calls time out while the page navigates post-submit. Treat a timeout immediately after a confirmed click as probable SUCCESS: wait 5–10 s, then re-probe `page_info()` and the URL before assuming failure.

## Attaching to a tab the user already has open

- List tabs with `cdp('Target.getTargets')['targetInfos']` (key is `targetInfos`), filter `type === 'page'`.
- `new_tab(url)` reuses an existing tab whose URL matches — that is how the harness attaches to the user's open tab without opening a duplicate. `Target.activateTarget` only raises the window; it does not move the harness's page pointer.

## Verify the effect, not the navigation

- A URL change after submit is not proof. Navigate to the management/list page and confirm the record's text is present (TreeWalker over text nodes, walk up a few parents for the containing block) and spot-check the fields that matter (name, price, status badges).

## Screenshots

- Use the path `capture_screenshot()` returns (under `~/.config/browser-harness/tmp/`); do not guess a workspace `screenshots/` path.
