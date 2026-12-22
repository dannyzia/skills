---
name: practical-design-tips
description: >-
  Audits and fixes UI typography, color, spacing, and components using 20 Before/After design rules for alignment, font weight, line height, grays, shadows, labels, buttons, headings, dark mode, tables, and empty states. Use this skill whenever the user asks to make a website, app, landing page, form, table, dashboard, or interface look cleaner, more polished, more professional, or more practical, even if they do not ask for practical design tips by name. Covers left alignment, button padding, body weight, tinted grays, Delete placement, headline height, layered shadows, sentence case, tinted text, baseline alignment, labels, single hue, toast padding, button wording, heading space, muted dark mode, right-aligned numbers, stacked text gap, empty state CTAs, and landing CTAs. Do not use for 3D character animation, full video editing, marketing video effects, or general brand logo design.
---

# 20 Practical Design Tips

From Charles Liu — '20 Practical Design Tips (In under 60 seconds)' — a fast Before/After rundown of 20 small design fixes. The reel shows each fix side by side with a code snippet so the After version reads as cleaner and more intentional.

## When to use this skill

Use it when:
- The user wants an existing screen, form, table, landing page, or dashboard to look cleaner or more professional
- The user is building or fixing typography, color, spacing, buttons, labels, headings, toasts, tables, or empty states
- The user asks for design values, alignment, padding, margins, font weight, line height, or button wording

Do not use it for 3D character animation, full video editing, marketing video effects, or general brand logo design, because this pack only covers small interface design rules shown as UI Before/After demos.

## Before you start

- No external tools are required. Apply the rules to any web, mobile, or desktop UI code or design spec.
- No library, framework, or tool is named in the reel. The demos use generic UI controls such as Edit project, Payment, and Projects.
- If the user has no specific component, screen, or design to fix, ask which component to audit instead of inventing a substitute.

## Workflow

### 1. Typography

Theme: Make text easier to read with alignment, weight, height, case, and baseline rules. Covers Tips 1, 3, 6, 8, 10, 18. Read `references/detailed-rules.md` when applying these tips in depth. Read `references/automation-rules.md` when running them as automatic checks.

*Why:* Typography decides whether the interface feels readable before any color or spacing is noticed.

### 2. Color

Theme: Keep grays, text on color, hues, and dark mode calm and consistent. Covers Tips 4, 9, 12, 16. Read `references/detailed-rules.md` when applying these tips in depth. Read `references/automation-rules.md` when running them as automatic checks.

*Why:* A small tint or a single hue keeps color from looking dull, harsh, or disconnected.

### 3. Layout and spacing

Theme: Give buttons, destructive actions, toasts, headings, and numbers the right amount of room. Covers Tips 2, 5, 13, 15, 17. Read `references/detailed-rules.md` when applying these tips in depth. Read `references/automation-rules.md` when running them as automatic checks.

*Why:* Spacing tells the user what belongs together and what must stay apart, especially for Delete and Save.

### 4. Components and actions

Theme: Make shadows, labels, buttons, empty states, and landing CTAs say and do the right thing. Covers Tips 7, 11, 14, 19, 20. Read `references/detailed-rules.md` when applying these tips in depth. Read `references/automation-rules.md` when running them as automatic checks.

*Why:* Components are where the user acts, so a missing label, a vague button, or a dead empty state costs a task.

## When things go wrong

| Situation | What to do |
|---|---|
| A playful headline is forced to a tight line height and looks cramped | Keep the tight headline rule for normal headings, and ask the user whether a display headline should keep more height before applying it |
| A tip has no exact value in the reel, such as layered shadows | Apply the rule as written, use the Default + Confirm question in `references/detailed-rules.md`, and do not invent a shadow value |
| A color value from the demo does not fit the user palette | Ask which color family to tint, use the demo value only as a starting point, and confirm the new value before applying it |
| A button label cannot state an amount because the amount is not known | Ask what the button will actually do, then write the label from that action instead of keeping a generic Submit |

## Output format

Use the Audit shape when checking or fixing a design that already exists.

```text
## Design Audit — [Component name]
### Audit
- [x] 1. Left-align long text — Pass / Fixed / N/A
- [x] 2. Text fills half the button — Pass / Fixed / N/A
- [x] 3. Keep body text regular — Pass / Fixed / N/A
- [x] 4. Tint your grays blue — Pass / Fixed / N/A
- [x] 5. Keep Delete far from Save — Pass / Fixed / N/A
- [x] 6. Tight headline line height — Pass / Fixed / N/A
- [x] 7. Layer your shadows — Pass / Fixed / N/A
- [x] 8. Use sentence case — Pass / Fixed / N/A
- [x] 9. Tint text on color — Pass / Fixed / N/A
- [x] 10. Align text on the baseline — Pass / Fixed / N/A
- [x] 11. Labels, not placeholders — Pass / Fixed / N/A
- [x] 12. One hue per color — Pass / Fixed / N/A
- [x] 13. More padding on the sides — Pass / Fixed / N/A
- [x] 14. Say what buttons do — Pass / Fixed / N/A
- [x] 15. More space above headings — Pass / Fixed / N/A
- [x] 16. Mute colors in dark mode — Pass / Fixed / N/A
- [x] 17. Right-align numbers — Pass / Fixed / N/A
- [x] 18. Gap equals small text height — Pass / Fixed / N/A
- [x] 19. Add a CTA to empty states — Pass / Fixed / N/A
- [x] 20. Bigger landing page CTAs — Pass / Fixed / N/A
### Changes Applied
- Tip [N]: [Before] -> [After] ([Location])
### Needs Your Input
- Tip [N]: [Question or Option A vs Option B]
```

## Verification

- [ ] Every long paragraph in the audit uses left alignment, not center alignment
- [ ] Every body text block uses font weight 400 unless bold is needed for emphasis
- [ ] Every Human Only tip has a question with Option A and Option B from this reel

## Bundled resources

Read these only when the task needs them.

- `references/reel-source.md` — full transcript of on-screen text and captions, visual notes, timestamps, and provenance. Read when a tip wording, visual context, or confidence is unclear.
- `references/detailed-rules.md` — full Do, Guard, and Troubleshooting for all 20 tips. Read when applying a tip in depth, handling an edge case, or troubleshooting.
- `references/automation-rules.md` — automatic checks for Auto-Apply and Default + Confirm tips only. Read when running checks automatically.

## Examples

**Example 1 — Weekly summary paragraph**

Input:
```text
Before: Weekly summary paragraph uses p { font-weight: 600; } so all body text is bold.
```

Output:
```text
After: Weekly summary paragraph uses p { font-weight: 400; } so body text is regular and bold can stand out.
Fix: Change body font weight from 600 to 400.
```

## Notes for future editors

- Source: Charles Liu — '20 Practical Design Tips (In under 60 seconds)' (Facebook, 2026-11-24, https://www.facebook.com/share/r/1DySTmhV3R/).
- Classification: Tip List (Modular). Transcript Quality: High.
- Tip count: 20
- Provenance flags: Captions and on-screen code carry the values. No defaults were invented. Low-evidence tips: None. Human Only tips: 14, 19.
