---
name: "polish"
description: "Polish AI-generated / vibe-coded websites from looking AI-generated to professional - use this skill whenever the user asks to polish, clean up, fix, review, or publish a vibe-coded website, Claude-generated site, landing page, dashboard, or UI, even if they do not explicitly ask for polish. Covers alignment lines, meta tags and preview image, frame rate, color hue, buttons on one line, eased gradients, slashed zeros, fading overlaps as a group, highlights, design system, focus ring, sideways scrolling, thin small text, urgency in words, svh viewport units, tinted shadows, and hanging quote marks. Do not use for building a site from scratch, for backend logic, or for copywriting from zero."
---
# Design Polish - 17 Tips to Give Claude Before You Publish

Apply these 17 polish checks to any vibe-coded website before publishing so it does not look AI-generated. The reel this skill is based on is by Charles Liu — "17 Design Polish Tips to Give Claude (Before you publish)" — https://www.facebook.com/share/r/1AE72ugysJ/ — where he says: "I really don't want my vibe-coded website to look vibe-coded, so please give Claude these 17 tips." For every tip, fix the Before state to the After state. Do not ship until all 17 pass.

## When to use this skill

- User says their vibe-coded / Claude-generated / AI-generated website looks AI-generated, off, cheap, or unpolished
- User asks to polish, clean up, fix, review, or improve a landing page, dashboard, app UI, or marketing site
- User asks to prepare a site for publish / launch / sharing in Google or group chats
- User pastes a Claude / AI-generated site and says "make it look professional"

Do not use this skill for building a new site from scratch, because this skill is a polish pass on an existing design, not a design system or layout generator. Do not use it for backend logic, database, or API work.

## Prerequisites

- An existing page / component to polish (URL, screenshot, code, or Figma)
- Access to the site code so Claude can edit CSS / layout / meta tags
- The project's design system tokens, if any — if none exist, use the existing palette as the system

## Workflow

Work in order. Audit first, then fix layout, then fix visual / motion, then fix content / accessibility. Explain WHY a fix matters in one line — a model that understands the reason recovers better when the design is an edge case.

### 1. Audit Against All 17 Checks

Run the full checklist before changing anything. Mark each tip as Pass / Fail. Do not skip a tip because it looks small — one stray edge is what looks off.

Checklist:
1. Fewer alignment lines
2. Meta tags + preview image
3. 24 fps or more
4. All shades the same hue
5. Buttons on one line
6. Eased gradients
7. Slashed zeros in code
8. Fade overlaps as a group
9. Highlights stick out
10. Use my design system
11. Keep the focus ring
12. Nothing scrolls sideways
13. No thin small text
14. Urgency in words
15. Full screens in svh
16. Tint shadows on color
17. Hang quote marks

Why this matters: Polish fails are small and cumulative. Auditing first stops you fixing one tip and missing the other sixteen.

### 2. Fix Layout and Structure

Fix these first, because they change layout and spacing.

**1. Fewer alignment lines — One stray edge is what looks off.**
Before: Pilcrow 2.4 card — "Out today on Mac and iPad / Offline boards / Exports in 1.4 s / 38 bug fixes / Update" with misaligned edges.
After: Same card with all edges aligned to one grid.
Fix: Remove stray alignment lines. Snap every card, text block, and button to the same grid. Check left, right, and center edges.

**5. Buttons on one line — Long labels break on small phones.**
Before: "Meet Pilcrow 2.4" — "Start free trial" wraps / breaks on mobile.
After: "Start free trial" + "Demo" stay on one line.
Fix: Shorten button labels, reduce padding / font size on mobile, use `white-space: nowrap` or flex with no wrap where needed. Test at 360px width.

**9. Highlights stick out — Or the active row jumps sideways.**
Before: Sidebar — Home / Inbox / Files — active row highlight shifts layout when selected.
After: Highlight sticks out / stays stable, active row does not jump sideways.
Fix: Draw the active highlight with `outline`, `box-shadow`, or an absolutely positioned indicator. Do not change padding, border, or width on active state.

**12. Nothing scrolls sideways — Otherwise the page wiggles on phones.**
Before: "Further reading" — `en.wikipedia.org/wiki/...` long link overflows, page wiggles / scrolls sideways.
After: Same section wraps, no sideways scroll.
Fix: Add `overflow-wrap: break-word`, `min-width: 0` on flex / grid children, `overflow-x: hidden` on the page only as a last resort, and fix the overflowing element itself. Test by scrolling horizontally on a phone width.

**15. Full screens in svh — Hiding the address bar moves nothing.**
Before: Hero — "Plan less. / Start free / How it works" — `100dvh` — layout jumps when browser address bar hides.
After: Same hero — `100svh` — layout stays stable.
Fix: Use `height: 100svh` for full screens, not `100dvh`. `svh` is stable when the address bar hides.

**17. Hang quote marks — Then every line starts on one edge.**
Before: Quote — "“Not a pixel off." — opening quote pushes first line inward, lines misaligned.
After: Same quote with hanging punctuation — quote hangs outside, every line starts on one edge.
Fix: Use `hanging-punctuation: first` on blockquotes / large quotes.

### 3. Fix Visual Polish and Motion

Fix color, gradient, shadow, type, and motion next, because they change how expensive the design feels.

**3. 24 fps or more — Below that, motion looks choppy.**
Before: "Frame rate 10 fps" — "Fresh bread every morning / Order ahead" — choppy motion.
After: "Frame rate 60 fps" — same hero, smooth motion.
Fix: Keep all animations at 24 fps or more, prefer 60 fps. Use `transform` / `opacity` only, avoid animating layout properties. Keep durations smooth and consistent.

**4. All shades the same hue — Muted grays look small / washed out.**
Before: Toast / card — "Roasted Tuesdays, shipped Thursday / Order by Sunday" — muted gray tones look dull and disconnected.
After: Same card with all shades kept within the same hue — richer, cohesive color.
Fix: Derive all shades from the same hue. Do not drop in neutral grays that wash out a colored palette.

**6. Eased gradients — Straight fades leave a hard line.**
Before: "Autumn in the Catskills" image with a straight linear fade — visible hard line where the fade ends.
After: Same image with an eased gradient — smooth fade, no hard edge.
Fix: Use an eased gradient (multi-stop, eased alpha) instead of a straight `linear-gradient` from 0 to 1. The fade should disappear gradually.

**13. No thin small text — Thin strokes vanish at small sizes.**
Before: "Free shipping" in Thin weight — strokes disappear at small size.
After: "Free shipping" in Regular weight — readable at small size.
Fix: Never use Thin / Light weight for small text. Use Regular weight or larger size for small labels.

**16. Tint shadows on color — Gray shadows look dirty on color.**
Before: Product card on orange — "Clementines / 1.4 kg - $6.80" with pure gray shadow that looks dirty.
After: Same card with shadow tinted to match the orange background — clean shadow.
Fix: Tint shadows to the background color. On a colored background, use a shadow color with the same hue as the background, not neutral gray.

### 4. Fix Content, Code, and Accessibility

Fix these last, because they affect meaning, sharing, and keyboard users.

**2. Meta tags + preview image — It's what Google and group chats show.**
Before: Link preview for `maree-hotel.com` — generic "Create Next App" / "Generated by create next app" with empty image.
After: Link preview for "Marée" — "Marée: rooms by the sea" / "Twelve rooms, every one facing the sea." with a real photo.
Fix: Add `og:title`, `og:description`, `og:image`, `twitter:card`, and `<title>` + `<meta name="description">`. Use a real preview image, not a placeholder.

**7. Slashed zeros in code — So nobody mixes up O and 0.**
Before: "Access code" — "000" with plain zeros that look like letter O.
After: "Access code" — "000" with slashed zeros.
Fix: For codes, OTPs, and monospace numbers, use a font with slashed zero or enable `font-feature-settings: "zero"` where available.

**8. Fade overlaps as a group — Fading each one reveals the overlaps.**
Before: Overlapping avatar stack with "+5" — fading each avatar individually reveals dark overlap seams.
After: Same avatar stack faded as a group — clean, no overlap artifacts.
Fix: Wrap overlapping avatars in one container and fade the container (`opacity` on the group), not each avatar. Do not animate opacity per overlapping child.

**10. Use my design system — Keep the meaning, change the shade.**
Before: Checkout — "✅ $48.60 sent" (green) / "❌ Card declined" (red) — shades clash with background.
After: Same checkout states with shades adjusted to the design system while keeping meaning.
Fix: Use design system tokens for success / error / warning. Keep the meaning (green = success, red = error), change the shade to fit the system palette. Do not invent new colors.

**11. Keep the focus ring — Keyboard users lose their place.**
Before: Form — "Charles / Email / tab →" — no visible focus ring when tabbing.
After: Same form with a clear focus ring around the active field.
Fix: Never remove `outline` without a replacement. Keep a visible, high-contrast focus ring (`:focus-visible`) on every interactive element.

**14. Urgency in words — Not everyone can see red.**
Before: Billing — "Pilcrow Team / $87.00 / Due Aug 9 / Pay" — urgency shown only by red color.
After: Billing — "⚠️ Past due / Pay now" — urgency conveyed in words + icon, not just color.
Fix: Convey urgency in words + icon, not color alone. Add "Past due" / "Due today" text and an icon. Do not rely on red alone.

## Output format

After the polish pass, output in this exact format. Copy this template, do not invent a new one.

```
## Polish Report — [Page / Component Name]

### Audit
- [x] 1. Fewer alignment lines — Pass / Fixed
- [x] 2. Meta tags + preview image — Pass / Fixed
- [ ] 3. 24 fps or more — Pass / Fixed
... (list all 17, one line each)

### What Changed
- Tip [N] — [What was Before] → [What is After] — [File / Component changed]

### Still Failing (if any)
- Tip [N] — Why it could not be fixed + what is needed

### Publish Check
- [ ] No sideways scroll on 360px
- [ ] Link preview shows real title + image
- [ ] Focus ring visible on tab
- [ ] No thin small text
- [ ] Full screens use 100svh
```

Output notes: List all 17 tips even if they already passed — a missing line means it was not checked. Keep each change to one line with Before → After. If a tip does not apply (e.g. no quotes, no avatars), write "N/A — no [quotes / avatars / codes] on this page" instead of deleting it.

## Verification

- All 17 tips are listed in the Polish Report, none skipped
- No sideways scroll at 360px, 390px, and 1440px widths
- Link preview in a chat shows real title, description, and image — not "Create Next App"
- Animations run at 24 fps or more — no choppy motion
- Buttons stay on one line on small phones
- Focus ring is visible when tabbing through all interactive elements
- Full-screen sections use `100svh`, not `100dvh`
- Shadows on colored backgrounds are tinted, not pure gray
- Urgency is readable without color — words + icon present

## Reference files

- `references/charles-liu-17-polish-tips.md` — Full transcript + Before / After visuals for each tip from the original reel. Read it when a tip is unclear or you need the exact Before / After example.

## Scripts

- No scripts needed. This skill is a manual audit + code fix pass. Do not create a script to auto-fix polish.

## Examples

**Example 1:**
Input: Landing page for "Meet Pilcrow 2.4" — button "Start free trial" breaks on mobile, card edges misaligned.
Output: Polish Report — Buttons shortened and kept on one line, card edges snapped to one grid. Tip 1 and Tip 5 marked Fixed. Publish Check: No sideways scroll at 360px.

**Example 2:**
Input: Hotel site `maree-hotel.com` — link preview shows "Create Next App" / "Generated by create next app" with empty image. Billing card shows urgency only in red.
Output: Polish Report — Added og:title "Marée: rooms by the sea", og:description "Twelve rooms, every one facing the sea.", og:image with real photo. Billing changed to "⚠️ Past due / Pay now" with words + icon. Tip 2 and Tip 14 marked Fixed.
