---
name: fix-mobile-buttons
description: >-
  Audits and fixes mobile button layouts: tap-target height, spacing between stacked buttons, and primary-button emphasis. Use this skill whenever the user says their app buttons feel cramped, are hard to tap on a phone, look cluttered, or asks to review a mobile screen, CSS, or component before shipping, even if they do not ask for a button audit by name. Covers minimum tap-target size, stacked-button spacing, and a guided choice for making the main action stand out. Do not use for desktop-only layouts, icon design, or general color-palette work.
---

# Fix Mobile Buttons

Applies the three-step method from @example.designer's reel "Fix Your Mobile Buttons in 3 Steps" (synthetic documentation example, not a real reel). The creator's core rule: "Anything you tap needs to be at least forty-four pixels tall."

## When to use this skill

Use it when:
- A user shares mobile UI code, CSS, or a screenshot and says buttons feel tiny, cramped, or easy to mis-tap.
- A user asks for a pre-launch review of a phone screen.
- A user asks how to make the main call-to-action stand out on mobile.

Do not use it for desktop-only layouts, because the 44 px rule in this reel is about finger taps, not mouse pointers.

## Before you start

- You need the actual button code or a screenshot. No external tools required.

If neither is provided, ask for one instead of guessing sizes. A plausible audit of imaginary buttons is worse than a question.

## Workflow

### 1. Fix size and spacing (Tips 1-2)

**Tip 1 — Tap targets at least 44 px tall** · Evidence: High · Auto-Apply
- Creator says: "at least forty-four pixels tall" (00:08)
- Before → After: button height 32 px → 44 px.
- Do: set `min-height: 44px` on every tappable button; keep the visible label size unchanged.
- Guard: skip inline text links inside paragraphs and non-interactive badges.

**Tip 2 — Space stacked buttons** · Evidence: Medium · Default + Confirm
- Creator says: "Give stacked buttons some breathing room." (00:21)
- Before → After: buttons touching → a visible gap; the reel shows no number.
- Do: apply a 12 px gap (skill default, NOT from the reel), then ask: "I used 12 px between stacked buttons. Keep it or change it?"
- Guard: do not add a gap between buttons that are deliberately joined as a segmented control.

*Why:* Small or touching targets cause mis-taps, and these two fixes are objective enough to apply directly or with one confirmation.

### 2. Decide emphasis with the user (Tip 3)

**Tip 3 — Make the main button pop** · Evidence: Medium · Human Only
- Creator says: "Make the main button pop." (00:34)
- Before → After: grey fill → saturated blue fill. The exact color is unreadable in the reel [UNCLEAR].
- Do: ask "Should the main action be bolder or more subtle than the rest of the screen?" Then offer Option A: high-contrast filled button (`font-weight: 700`, brand accent fill). Option B: outlined button with heavier label (`font-weight: 600`). Default to Option A if the user has no preference.
- Guard: do not change brand colors without asking.

*Why:* "Pop" is a matter of taste and brand, so guessing would overwrite a decision that belongs to the user.

## When things go wrong

| Situation | What to do |
|---|---|
| Icon-only button with no label | Apply Tip 1 to the hit area (padding), not to the icon size. |
| Only a screenshot, no code | Report findings as measurements and suggestions; do not claim a fix was applied. |
| User wants a different tap size | Use their value and note it differs from the reel's 44 px. |

## Output format

```text
## Mobile Button Audit — {screen or component name}
### Audit
- [x] 1. Tap targets >= 44 px — Pass / Fixed / N/A
- [x] 2. Stacked button spacing — Pass / Fixed / N/A
- [x] 3. Primary emphasis — Needs your input
### Changes Applied
- Tip 1: height 32 px -> 44 px ({location})
### Needs Your Input
- Tip 3: Option A (filled) or Option B (outlined)?
```

## Verification

- [ ] Every tappable button has a height of at least 44 px (or a documented exception).
- [ ] Any default value (such as the 12 px gap) is labeled as a default, not as the creator's number.
- [ ] Tip 3 was asked, not silently applied.

## Bundled resources

- `references/reel-source.md` — full transcript, visual notes, and provenance. Read when a tip's wording or evidence is unclear.

## Examples

**Example 1 — Undersized button from the reel's Before frame**

Input:
```css
.cta { height: 32px; margin-bottom: 0; }
```

Output:
```css
.cta { min-height: 44px; margin-bottom: 12px; } /* 44px = Tip 1; 12px = default for Tip 2, confirm with user */
```

## Notes for future editors

- Source: @example.designer — "Fix Your Mobile Buttons in 3 Steps" (Instagram Reel, date not shown, synthetic example).
- Classification: Tip List (Compact, 3 tips). Transcript Quality: Medium.
- Tip count: 3
- Provenance flags: Tip 3 color value [UNCLEAR]; Tip 2 gap is a skill default, not a reel value.
