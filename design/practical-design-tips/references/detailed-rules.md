# Detailed rules — 20 Practical Design Tips

Read this file when applying a tip in depth, handling an edge case, or troubleshooting. Creator quotes live in `references/reel-source.md`; do not repeat them here.

### Tip 1: Left-align long text
- **Do:** Change long paragraph alignment to left. Use p { text-align: left; }.
- **Guard:** Do not left-align a short centered headline or a single centered line that is meant as a display element.
- **Troubleshooting:** If the paragraph still looks centered, check that the paragraph style was not overridden by a parent center alignment.

### Tip 2: Text fills half the button
- **Do:** Ask: "Should this button use the demo padding?" Option A: .btn { padding: 16px 20px; } so text fills about half the button height. Option B: Keep the current padding. Default to Option A if the user has no preference.
- **Guard:** Do not shrink a button so far that its touch target becomes hard to tap.
- **Troubleshooting:** If text still fills most of the button, check for a larger font size or a taller line height inside the button.

### Tip 3: Keep body text regular
- **Do:** Change body font weight to 400. Use p { font-weight: 400; }.
- **Guard:** Do not remove bold from text that must stand out, such as a warning or a key term.
- **Troubleshooting:** If nothing stands out after the change, check that only true emphasis uses bold.

### Tip 4: Tint your grays blue
- **Do:** Ask: "Which gray should be tinted blue, and should it use the demo tint?" Option A: --gray-100: #e8eef2; for the lightest gray. Option B: Keep the pure gray. Default to Option A if the user has no preference.
- **Guard:** Do not tint every gray the same amount. Keep the scale readable.
- **Troubleshooting:** If grays still look dull, check that the tint was applied to the gray in use and not only to an unused token.

### Tip 5: Keep Delete far from Save
- **Do:** Push Delete away from Save. Use .delete { margin-right: auto; } in a row with Delete, Cancel, and Save.
- **Guard:** Do not place Delete next to Save, even if space is tight.
- **Troubleshooting:** If Delete still sits next to Save, check that the container is a flex row where margin-right auto can push it away.

### Tip 6: Tight headline line height
- **Do:** Change headline line height to 1.1. Use h1 { line-height: 1.1; }.
- **Guard:** Do not use 1.1 for body text or for a headline with long descenders that would collide.
- **Troubleshooting:** If headline lines collide, check the font and confirm 1.1 still leaves room for descenders.

### Tip 7: Layer your shadows
- **Do:** Ask: "Should this card use layered small shadows?" Option A: Yes, layer a few small shadows, as in the Design review demo. Option B: Keep one big shadow. Default to Option A if the user has no preference.
- **Guard:** Do not add so many layers that the shadow looks heavy.
- **Troubleshooting:** If the card still looks flat or fake, check that the layers use different blur and offset values.

### Tip 8: Use sentence case
- **Do:** Ask: "Which labels should change to sentence case?" Option A: Change all labels to sentence case, as in Email notifications and Save changes. Option B: Keep title case. Default to Option A if the user has no preference.
- **Guard:** Do not change proper nouns or brand names to lower case.
- **Troubleshooting:** If labels still read as title case, check for a text transform that forces capitalization.

### Tip 9: Tint text on color
- **Do:** Ask: "What background color is this text on, and should the text be tinted for it?" Option A: Tint the text, as in color: #92400e; for the yellow trial card. Option B: Keep pure black text. Default to Option A if the user has no preference.
- **Guard:** Do not use a tint that drops contrast below a readable level.
- **Troubleshooting:** If tinted text is hard to read, check contrast against the actual background color.

### Tip 10: Align text on the baseline
- **Do:** Change mixed-size alignment to baseline. Use align-items: baseline; for the price row.
- **Guard:** Do not use baseline alignment for items that are not text.
- **Troubleshooting:** If the small text still floats, check that the container aligns items and not only the text itself.

### Tip 11: Labels, not placeholders
- **Do:** Ask: "Which fields need persistent labels above them?" Option A: Add labels above all fields, as in Work email and Password. Option B: Keep placeholders only. Default to Option A if the user has no preference.
- **Guard:** Do not leave a field with no label after typing starts.
- **Troubleshooting:** If the label disappears on typing, check that it is a real label above the field and not a placeholder.

### Tip 12: One hue per color
- **Do:** Ask: "Which color family should use one hue, and should it use hue 222?" Option A: Use hue 222 for all blue shades, hsl(222 80% 56%) and hsl(222 80% 70%) in the demo. Option B: Keep mixed hues. Default to Option A if the user has no preference.
- **Guard:** Do not force one hue when the creator note allows an exception for a shade that is meant to stand apart.
- **Troubleshooting:** If shades still look unrelated, check that every shade in the family uses the same hue value.

### Tip 13: More padding on the sides
- **Do:** Change toast padding to more on the sides. Use .toast { padding: 12px 24px; }.
- **Guard:** Do not use equal padding for a toast that must feel wide and calm.
- **Troubleshooting:** If the toast still feels cramped, check that the side padding was applied and not overridden by a generic padding rule.

### Tip 14: Say what buttons do
- **Do:** Ask: "What will this button actually do?" Option A: Label it with the action and value, as in Pay $48.00. Option B: Keep a generic label such as Submit. Default to Option A if the user has no preference.
- **Guard:** Do not use a generic label when the action and amount are known.
- **Troubleshooting:** If the button still reads as vague, check that the label names the action and not only the step.

### Tip 15: More space above headings
- **Do:** Change heading margin to more above than below. Use h2 { margin: 48px 0 8px; }.
- **Guard:** Do not use this margin for a heading at the very top of a page where top space is not needed.
- **Troubleshooting:** If the heading still blends into the text above, check that the top margin was applied and not collapsed by a parent rule.

### Tip 16: Mute colors in dark mode
- **Do:** Ask: "Which brand color should be muted in dark mode, and should it use the demo muted value?" Option A: --brand: #8ab4f8; for dark mode. Option B: Keep the saturated brand color. Default to Option A if the user has no preference.
- **Guard:** Do not mute a color so far that it loses its brand identity.
- **Troubleshooting:** If dark mode still glares, check that the muted token is used in dark mode and not only in light mode.

### Tip 17: Right-align numbers
- **Do:** Change table number alignment to right. Use td.amount { text-align: right; }.
- **Guard:** Do not right-align text labels in the same table. Right-align numbers only.
- **Troubleshooting:** If digits still do not line up, check that the numbers use the same decimal places and the same font.

### Tip 18: Gap = small text height
- **Do:** Ask: "What is the small text height here, and should the gap equal it?" Option A: Set the gap to the small text height, 17px in the demo with .label { margin-top: 17px; }. Option B: Keep no gap. Default to Option A if the user has no preference.
- **Guard:** Do not use a fixed 17px gap when the small text height in the new layout is different.
- **Troubleshooting:** If the stacked text still looks tight, check that the gap matches the actual small text height in use.

### Tip 19: Add a CTA to empty states
- **Do:** Ask: "What action should this empty state offer?" Option A: Add a New project CTA, as in the No projects yet demo. Option B: Leave the empty state with no action. Default to Option A if the user has no preference.
- **Guard:** Do not add a CTA that leads nowhere or that repeats an action already on the page.
- **Troubleshooting:** If the empty state still feels dead, check that the CTA is visible and that it creates the missing item.

### Tip 20: Bigger landing page CTAs
- **Do:** Ask: "Should this landing CTA use the demo size?" Option A: .cta { font-size: 24px; } for the landing CTA. Option B: Keep the normal 20px size. Default to Option A if the user has no preference.
- **Guard:** Do not make a CTA so big that it crowds the headline or other actions.
- **Troubleshooting:** If the CTA still blends in, check that the larger size was applied to the primary CTA only.
