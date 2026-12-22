---
name: dark-mode-layers
description: >-
  Fixes dark mode by making front layers brighter, using Apple dark mode layer order: Background darkest, Cards lighter, Pop-ups lightest, so elements above look closer to the light. Use this skill whenever the user asks to fix dark mode, make a dark mode look less flat, build a Settings screen, card, pop-up, or sheet, or check layer colors, even if they do not ask for dark mode layers by name. Covers background, cards, pop-ups, sheets, and the light source metaphor. Do not use for 3D character animation, full video editing, marketing video effects, or general brand logo design.
---

# Dark Mode Layers

From Charles Liu — 'Design rule in 10 seconds' — a fast dark mode rule shown on an iPhone Settings screen. In dark mode, what is in front should be lighter, because elements above are closer to the metaphorical light source.

## When to use this skill

Use it when:
- The user says dark mode looks flat, flipped, or wrong
- The user is building or fixing a dark mode background, card, pop-up, or sheet
- The user asks for Apple dark mode colors, layer order, or dark mode contrast

Do not use it for 3D character animation, full video editing, marketing video effects, or general brand logo design, because this pack only covers the dark mode layer rule shown on the Settings demo.

## Before you start

- No external tools are required. Apply the rule to any web, mobile, or desktop UI.
- Apple color values for each layer were not shown in the reel frames. The caption says the prompt has Apple colors for each layer, but no hex values appear on screen. Do not invent Apple hex values. Use color names and relative order only, and ask the user for their palette.
- If the user has no specific screen or component to fix, ask which screen to audit instead of inventing a substitute.

## Workflow

### 1. Background is darkest

**Tip 1 — Background is darkest** · Evidence: High · Default + Confirm
- Creator says: "The background is darkest." (00:03)
- Before → After: Settings screen with a background as light as the cards looks flat. Settings screen with the darkest background lets cards stand out.
- Do: Ask: "Which color is the darkest background in this design, and should it stay darkest?" Option A: Keep the background darkest, as in the Settings demo. Option B: Keep the background as light as the cards. Default to Option A if the user has no preference.
- Guard: Do not make the background lighter than the cards. The background must stay darkest.

*Why:* The background sits farthest from the light, so it must be darkest for depth to read.

### 2. Cards are lighter

**Tip 2 — Cards are lighter** · Evidence: High · Default + Confirm
- Creator says: "Cards are lighter." (00:05)
- Before → After: Settings cards at the same brightness as the background blend in. Settings cards lighter than the background, as in Airplane Mode, Wi-Fi, and Bluetooth rows, stand out.
- Do: Ask: "Which color should the cards use, and should it be lighter than the background?" Option A: Cards lighter than the background, as in the Settings demo. Option B: Cards the same brightness as the background. Default to Option A if the user has no preference.
- Guard: Do not make cards as dark as the background or as light as the pop-ups.

*Why:* Cards sit above the background, so they are closer to the light and must be lighter.

### 3. Pop-ups are lightest

**Tip 3 — Pop-ups are lightest** · Evidence: High · Default + Confirm
- Creator says: "And pop-ups are the lightest." (00:06)
- Before → After: A Software Update pop-up at the same brightness as the cards blends in. A Software Update pop-up lightest, as in the Later and Install Now sheet, stands out as closest.
- Do: Ask: "Which color should pop-ups and sheets use, and should it be lightest?" Option A: Pop-ups and sheets lightest, as in the Software Update demo. Option B: Pop-ups the same brightness as the cards. Default to Option A if the user has no preference.
- Guard: Do not make a pop-up darker than the cards. A pop-up or sheet in front must be lightest.

*Why:* Pop-ups and sheets sit in front, so they are closest to the light and must be lightest.

## When things go wrong

| Situation | What to do |
|---|---|
| Dark mode is just light mode flipped, with no layer order | Rebuild the layers in order: background darkest, cards lighter, pop-ups lightest |
| A pop-up is darker than the cards and looks sunken | Lighten the pop-up until it is lightest, then check that text still reads clearly |
| An Apple color value for a layer is requested | Say the hex values were not shown in the reel frames and use relative order and color names instead of inventing a hex value |
| A card is as light as a pop-up and the hierarchy collapses | Darken the card until it sits between background and pop-up |

## Output format

Use the Guide shape when walking someone through fixing dark mode layers.

```text
## Dark Mode Layers — [Screen name]
### Steps
1. Background: [Color name], darkest
2. Cards: [Color name], lighter than background
3. Pop-ups: [Color name], lightest
### Defaults I Assumed
- None, all layer colors confirmed with the user
### Questions For You
- Which colors should each layer use?
```

## Verification

- [ ] The background is darkest, cards are lighter, and pop-ups are lightest
- [ ] Every pop-up and sheet in front is lighter than the cards behind it
- [ ] No Apple hex value is invented for any layer

## Bundled resources

Read these only when the task needs them.

- `references/reel-source.md` — full transcript of on-screen text and captions, visual notes, timestamps, and provenance. Read when a tip wording, visual context, or confidence is unclear.

## Examples

**Example 1 — iPhone Settings screen**

Input:
```text
Before: Settings screen in dark mode uses the same brightness for background, cards, and the Software Update pop-up. The layers look flat.
```

Output:
```text
After: Settings screen uses the darkest background, cards lighter than the background for Airplane Mode, Wi-Fi, and Bluetooth, and the Software Update pop-up lightest for Later and Install Now.
Fix: Reorder the layers so front layers are brighter, because elements above are closer to the light.
```

## Notes for future editors

- Source: Charles Liu — 'Design rule in 10 seconds' on dark mode layers (Facebook, 2026-12-13, https://www.facebook.com/share/r/1F1xwWi7J5/).
- Classification: Tutorial (Compact). Transcript Quality: High.
- Tip count: 3
- Provenance flags: Apple color values Not shown in the frames. No Low-evidence tips. Human Only tips: None.
