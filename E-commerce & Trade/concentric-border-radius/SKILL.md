---
name: concentric-border-radius
description: >-
  Fixes nested rounded corners with concentric border radius, using card radius minus padding, minus border width if present, with a floor at half the card radius, so card and button corners share the same center. Use this skill whenever the user asks to fix border radius, rounded corners, a card and button, nested corners that look off, or an AI design that looks like slop, even if they do not ask for concentric border radius by name. Covers card radius, padding, border width, and the half radius floor. Do not use for 3D character animation, full video editing, marketing video effects, or general brand logo design.
---

# Concentric Border Radius

From Charles Liu — 'unslop the design' — a border radius fix shown on art cards for The Great Wave, Wheat Field with Cypresses, and The Dance Class. When card and button share the same radius, the corner gap grows. Shrinking the button radius until both share the same center keeps the gap even.

## When to use this skill

Use it when:
- The user says nested rounded corners look off, uneven, or like AI slop
- The user is building or fixing a card with an inner button, image, or panel
- The user asks for a border radius formula, padding math, or concentric corners

Do not use it for 3D character animation, full video editing, marketing video effects, or general brand logo design, because this pack only covers the nested corner formula shown on the art card demo.

## Before you start

- No external tools are required. Apply the formula to any web, mobile, or desktop UI code or design spec.
- Ask for three numbers before applying: card radius, padding, and border width if present. If any number is unknown, ask for it instead of guessing.
- Demo numbers from the reel are card radius 12, padding 4, border width 1. Use them only as a worked example, not as defaults for a new design.

## Workflow

### 1. Button radius equals card radius minus padding

**Tip 1 — Button radius equals card radius minus padding** · Evidence: High · Auto-Apply
- Creator says: "The math is just a card radius minus a padding." (00:23)
- Before → After: Card radius 12 and button radius 12 with 4 pixels of padding makes the corner gap almost 6, shown as 5.7. Button radius 8, from 12 minus 4 equals 8, keeps the gap at 4 all the way around.
- Do: Set button radius to card radius minus padding. In the demo, 12 minus 4 equals 8.
- Guard: Do not keep button radius equal to card radius when there is padding. Equal radii have different centers and an uneven gap.

*Why:* Every rounded corner is part of a circle. Sharing the same center keeps the gap even.

### 2. Subtract border width too

**Tip 2 — Subtract border width too** · Evidence: High · Auto-Apply
- Creator says: "And if there is a border, subtract that too." (00:27)
- Before → After: Card radius 12, padding 4, and border width 1 with button radius 8 leaves the gap uneven. Button radius 7, from 12 minus 1 minus 4 equals 7, keeps the gap even.
- Do: If the card has a border, subtract border width as well. In the demo, 12 minus 1 minus 4 equals 7.
- Guard: Do not subtract border width when there is no border. Only subtract it when a border is present.

*Why:* Border width sits between the card edge and the padding, so it is part of the distance the radius must shrink.

### 3. Never drop below half the card radius

**Tip 3 — Never drop below half the card radius** · Evidence: High · Default + Confirm
- Creator says: "So never let the button radius drop below half that of the card." (00:36)
- Before → After: Card radius 12, border width 1, and padding 11 gives 12 minus 1 minus 11 equals 0, and the corners go square. Clamping to half the card radius, 12 divided by 2 equals 6, keeps the corners rounded.
- Do: Ask: "The formula drops below half the card radius. Should the button radius clamp to half?" Option A: Clamp to half the card radius, 6 in the demo. Option B: Keep the formula result even if corners go square. Default to Option A if the user has no preference.
- Guard: Do not let button radius drop below half the card radius. Below half, corners look square.

*Why:* A radius at or near zero reads as a square corner, not a rounded one.

## When things go wrong

| Situation | What to do |
|---|---|
| Card and button both use radius 12 and the corner gap looks bigger than the padding | Shrink button radius to card radius minus padding, 8 in the demo |
| A border is present but the gap is still uneven after subtracting padding | Subtract border width too, 12 minus 1 minus 4 equals 7 in the demo |
| Padding is so large that the formula reaches zero and corners go square | Clamp button radius to half the card radius, 6 in the demo, and confirm with the user |
| Card radius, padding, or border width is unknown | Ask for the missing number instead of guessing a radius |

## Output format

Use the Guide shape when walking someone through fixing nested corners.

```text
## Concentric Border Radius — [Component name]
### Steps
1. Card radius: [Value], Padding: [Value], Border width: [Value or none]
2. Button radius: [Card radius] minus [Border width] minus [Padding] equals [Result]
3. Floor check: Half card radius equals [Value], Button radius stays at or above floor
### Defaults I Assumed
- None, all numbers confirmed with the user
### Questions For You
- What are the card radius, padding, and border width?
```

## Verification

- [ ] Button radius equals card radius minus padding, minus border width if present
- [ ] Button radius does not drop below half the card radius
- [ ] Card and button corners share the same center, so the gap stays even

## Bundled resources

Read these only when the task needs them.

- `references/reel-source.md` — full transcript of on-screen text and captions, visual notes, timestamps, and provenance. Read when a tip wording, visual context, or confidence is unclear.

## Examples

**Example 1 — Wheat Field with Cypresses card**

Input:
```text
Before: Wheat Field with Cypresses card uses card radius 12 and Add to tour button radius 12, with 4 pixels of padding. The corner gap becomes almost 6.
```

Output:
```text
After: Wheat Field with Cypresses card uses card radius 12 and Add to tour button radius 8, from 12 minus 4 equals 8. The gap stays at 4 all the way around.
Fix: Shrink button radius until card and button corners share the same center.
```

## Notes for future editors

- Source: Charles Liu — 'unslop the design' on concentric border radius (Facebook, 2026-12-04, https://www.facebook.com/share/r/1UkskMRmhE/).
- Classification: Tutorial (Compact). Transcript Quality: High.
- Tip count: 3
- Provenance flags: No Low-evidence tips. Human Only tips: None.
