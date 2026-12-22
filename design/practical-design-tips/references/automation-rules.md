# Automation rules — 20 Practical Design Tips

Read this file when running checks automatically. It covers only Auto-Apply and Default + Confirm tips. Excluded Human Only tips: 14, 19.

### Tip 1: Left-align long text
- **Check:** Find a long paragraph that uses text-align center.
- **Fix:** Change it to p { text-align: left; }.
- **Guard:** Skip short centered headlines.
- **Confirm first:** NO

### Tip 2: Text fills half the button
- **Check:** Find a button where text fills most of the button height.
- **Fix:** Set .btn { padding: 16px 20px; }.
- **Guard:** Skip buttons that would lose a usable tap target.
- **Confirm first:** YES - Ask: "Should this button use the demo padding?"

### Tip 3: Keep body text regular
- **Check:** Find body text that uses font-weight 600.
- **Fix:** Change it to p { font-weight: 400; }.
- **Guard:** Skip text that must stand out as a warning.
- **Confirm first:** NO

### Tip 4: Tint your grays blue
- **Check:** Find a pure gray such as #f4f4f4 in use.
- **Fix:** Tint it to #e8eef2 for the lightest gray.
- **Guard:** Skip grays that must stay neutral for data or charts.
- **Confirm first:** YES - Ask: "Which gray should be tinted blue, and should it use the demo tint?"

### Tip 5: Keep Delete far from Save
- **Check:** Find a row where Delete sits next to Cancel and Save.
- **Fix:** Set .delete { margin-right: auto; }.
- **Guard:** Skip dialogs with no Save action.
- **Confirm first:** NO

### Tip 6: Tight headline line height
- **Check:** Find a headline that uses line-height 1.5.
- **Fix:** Change it to h1 { line-height: 1.1; }.
- **Guard:** Skip body text.
- **Confirm first:** NO

### Tip 7: Layer your shadows
- **Check:** Find a card that uses one big shadow.
- **Fix:** Layer a few small shadows instead.
- **Guard:** Skip cards that must look flat.
- **Confirm first:** YES - Ask: "Should this card use layered small shadows?"

### Tip 8: Use sentence case
- **Check:** Find labels in title case such as Email Notifications.
- **Fix:** Change them to sentence case such as Email notifications.
- **Guard:** Skip proper nouns and brand names.
- **Confirm first:** YES - Ask: "Which labels should change to sentence case?"

### Tip 9: Tint text on color
- **Check:** Find pure black text on a colored background.
- **Fix:** Tint the text, as in color: #92400e; for the yellow trial card.
- **Guard:** Skip text where tinting would drop contrast.
- **Confirm first:** YES - Ask: "What background color is this text on, and should the text be tinted for it?"

### Tip 10: Align text on the baseline
- **Check:** Find mixed-size text that aligns with align-items center.
- **Fix:** Change it to align-items baseline.
- **Guard:** Skip non-text items.
- **Confirm first:** NO

### Tip 11: Labels, not placeholders
- **Check:** Find a field that uses only a placeholder and no label.
- **Fix:** Add a persistent label above the field.
- **Guard:** Skip fields where a label is already present.
- **Confirm first:** YES - Ask: "Which fields need persistent labels above them?"

### Tip 12: One hue per color
- **Check:** Find a color family where shades use different hues.
- **Fix:** Set all shades to hue 222, as in hsl(222 80% 56%) and hsl(222 80% 70%) in the demo.
- **Guard:** Skip shades that are meant to stand apart as an exception.
- **Confirm first:** YES - Ask: "Which color family should use one hue, and should it use hue 222?"

### Tip 13: More padding on the sides
- **Check:** Find a toast that uses equal padding.
- **Fix:** Set .toast { padding: 12px 24px; }.
- **Guard:** Skip toasts that must stay compact.
- **Confirm first:** NO

### Tip 15: More space above headings
- **Check:** Find a heading with equal margin above and below.
- **Fix:** Set h2 { margin: 48px 0 8px; }.
- **Guard:** Skip a heading at the very top of a page.
- **Confirm first:** NO

### Tip 16: Mute colors in dark mode
- **Check:** Find a saturated brand color such as #0000ff in dark mode.
- **Fix:** Mute it to #8ab4f8 in dark mode.
- **Guard:** Skip colors that must stay saturated for meaning.
- **Confirm first:** YES - Ask: "Which brand color should be muted in dark mode, and should it use the demo muted value?"

### Tip 17: Right-align numbers
- **Check:** Find table numbers that use text-align left.
- **Fix:** Set td.amount { text-align: right; }.
- **Guard:** Skip text labels in the same table.
- **Confirm first:** NO

### Tip 18: Gap = small text height
- **Check:** Find stacked text with no gap between number and label.
- **Fix:** Set the gap to the small text height, 17px in the demo.
- **Guard:** Skip stacked text where the small text height is different and 17px would be wrong.
- **Confirm first:** YES - Ask: "What is the small text height here, and should the gap equal it?"

### Tip 20: Bigger landing page CTAs
- **Check:** Find a landing CTA that uses font-size 20px.
- **Fix:** Set .cta { font-size: 24px; }.
- **Guard:** Skip secondary CTAs that must stay smaller.
- **Confirm first:** YES - Ask: "Should this landing CTA use the demo size?"
