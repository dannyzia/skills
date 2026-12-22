---
name: accent-from-product
description: >-
  Builds a cohesive color palette by starting with two calm muted bases and taking the accent color from the product itself, using the paint, fabric, or light in the product. Use this skill whenever the user asks to pick a color palette, choose an accent color, make a design feel authentic, or fix a palette that looks dull or generic, even if they do not ask for an accent from the product by name. Covers calm bases, accent from the product, and sparing accent use for HANARE, KALDA, and VELLUTO style cases. Do not use for 3D character animation, full video editing, marketing video effects, or general brand logo design.
---

# Accent From the Product

From Charles Liu — a color palette method shown through three case studies: HANARE, a Kyoto inn, KALDA, a glacier tour, and VELLUTO, a furniture brand. Each case starts calm and muted, then gains one accent taken from the product itself.

## When to use this skill

Use it when:
- The user wants a color palette for a website, landing page, or brand that feels authentic, not generic
- The user has product photos, fabric, paint, or light to pull color from
- The user says a design looks dull, flat, or disconnected from the product

Do not use it for 3D character animation, full video editing, marketing video effects, or general brand logo design, because this pack only covers the palette method shown in the three case studies.

## Before you start

- No external tools are required. Apply the method to any web, mobile, or desktop design.
- Ask the user for the product itself: a photo, a fabric swatch, a paint color, or a description of the light in the scene. If no product detail is available, say so and offer to use a described product detail instead of inventing an accent.
- Hex values for the demo colors were not readable in the frames, so this pack uses color names only. Do not invent hex values for Stone Grey, Deep Indigo, Vermilion, Black Basalt, Bone, Glacier Blue, Lilac, Deep Plum, or Velvet Green.

## Workflow

### 1. Start with two calm bases

**Tip 1 — Start with two calm muted bases** · Evidence: High · Default + Confirm
- Creator says: "Stone grey and deep indigo." (00:00)
- Before → After: HANARE with Stone Grey and Deep Indigo only looks calm but muted. KALDA with Black Basalt and Bone only looks pretty dark. VELLUTO with Lilac and Deep Plum only looks soft but muted.
- Do: Ask: "Which two calm muted colors should be the bases, and do they feel calm for this product?" Option A: Two muted neutrals or darks, as in the three demos. Option B: One muted base and one brighter base. Default to Option A if the user has no preference.
- Guard: Do not pick two loud bases. The bases must stay calm so the accent can stand out.

*Why:* Two calm bases give the design room to breathe before the accent arrives.

### 2. Take the accent from the product itself

**Tip 2 — Take your accent from the product itself** · Evidence: High · Human Only
- Creator says: "Take your accent from the product itself." (00:14)
- Before → After: HANARE without Vermilion does not feel like Kyoto. KALDA without Glacier Blue does not feel worth the trip. VELLUTO without Velvet Green does not make you want to sit down.
- Do: Ask: "What part of the product should the accent come from?" Option A: The paint, as in the Vermilion umbrella for HANARE. Option B: The fabric or the light, as in the Velvet Green sofa for VELLUTO or the Glacier Blue ice for KALDA. Default to Option A if the user has no preference.
- Guard: Do not pick an accent from a generic palette. The accent must come from the product itself.

*Why:* An accent taken from the product makes the design feel authentic instead of decorated.

### 3. Use the accent sparingly for the focal point

**Tip 3 — Use the accent sparingly for the focal point** · Evidence: Medium · Human Only
- Creator says: "[UNCLEAR] - accent placement is shown visually, not stated as a rule"
- Before → After: HANARE uses Vermilion for the umbrella and the Book a night button only. KALDA uses Glacier Blue for the ice and the Book a tour button only. VELLUTO uses Velvet Green for the sofa only.
- Do: Ask: "Where should the accent appear?" Option A: Only on the focal point and the main call to action, as in the three demos. Option B: Across large backgrounds and many elements. Default to Option A if the user has no preference.
- Guard: Do not flood the design with accent. If the accent is everywhere, it stops being an accent.

*Why:* A sparing accent keeps the focal point clear and the calm bases calm.

## When things go wrong

| Situation | What to do |
|---|---|
| A generic palette is picked because no product detail was given | Stop and ask for the product detail: paint, fabric, or light. Do not invent an accent from a generic palette |
| The accent is used everywhere and the design looks loud | Remove accent from large backgrounds and keep it only on the focal point and the main call to action |
| The two bases are both loud and the accent has nowhere to stand out | Mute both bases until they feel calm, then reintroduce the accent |
| A hex value for a demo color is requested | Say the hex was not readable in the frames and use the color name instead of inventing a hex value |

## Output format

Use the Guide shape when walking someone through making a palette.

```text
## Palette Plan — [Product name]
### Steps
1. Bases: [Base 1] and [Base 2], calm and muted
2. Accent: [Accent color] taken from [paint, fabric, or light detail]
3. Accent use: [Focal point and call to action only]
### Defaults I Assumed
- None, all colors confirmed with the user
### Questions For You
- What part of the product should the accent come from?
```

## Verification

- [ ] The palette has two calm muted bases and one accent
- [ ] The accent can be traced to a specific paint, fabric, or light detail in the product
- [ ] The accent appears only on the focal point and the main call to action, not across large backgrounds

## Bundled resources

Read these only when the task needs them.

- `references/reel-source.md` — full transcript of on-screen text and captions, visual notes, timestamps, and provenance. Read when a tip wording, visual context, or confidence is unclear.

## Examples

**Example 1 — HANARE Kyoto inn**

Input:
```text
Before: HANARE palette uses Stone Grey and Deep Indigo only. The design feels calm but does not feel like Kyoto.
```

Output:
```text
After: HANARE palette uses Stone Grey and Deep Indigo as calm bases, plus Vermilion taken from the umbrella paint as the accent for the umbrella and the Book a night button. The design now feels like Kyoto.
Fix: Take Vermilion from the product paint and use it sparingly on the focal point and call to action.
```

## Notes for future editors

- Source: Charles Liu — color accent method, HANARE, KALDA, VELLUTO cases (Facebook, 2026-11-22, https://www.facebook.com/share/r/1CSBCpwxJH/).
- Classification: Tutorial (Compact). Transcript Quality: High.
- Tip count: 3
- Provenance flags: Hex values are [Text unreadable] in the frames, color names only. Tip 3 placement is [IMPLIED] from visuals. Human Only tips: 2, 3.
