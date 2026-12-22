---
name: unslop-ui
description: "Audit and fix AI-slop UI. Use when a UI looks generic/AI-made, when building any new screen, or when a user asks to improve or redesign an interface. Direction-first process: audit the current screen, derive a design direction from what the product is, apply the nine passes (spacing, color, icons, copy, type, layout, details, visuals, motion), then render and check."
license: CC-BY-4.0
metadata:
  author: Damir Sokolovsky (heydamir)
  source: https://github.com/heydamir/unslop-ui
---

# Unslop UI — fix AI-generated design

Full guide: `SKILL.htm` (saved GitHub render) and `references/` (tokens,
signs, effects, visuals, RTL/CJK notes, worked examples).

## The problem

"AI slop design" = the default output every model converges on: purple-blue
gradients, glassmorphism, Inter 800 uppercase hero, three equal feature cards,
floating pills, `#7C3AED to #EC4899` buttons. It reads as fake and destroys
trust. It happens because models average; you must give it a direction
instead.

## Process (follow in order)

1. **Look at the screen.** Open it. First read, no scrolling yet. Gut feel:
   does anything pull you in, or is it a chore?
2. **Audit against `references/signs.htm`.** Check spacing consistency, color
   roles, icons, copy quality, type hierarchy, component logic, motion,
   broken details. Score 1-10 on the slop checklist.
3. **Set a direction** (the actual fix — never "make it better"):
   - **Product:** what is this, concretely, in one sentence?
   - **Character:** what should it feel like?
   - **World:** what real-world thing behaves like this?
   - **Moments:** which two or three states or actions matter most?
   - **Signature:** one detail someone would remember.
   - **Type/color pair** from the world's logic.
4. **Show the audit and the direction. Wait for the user's answer** before
   editing (skip only when they already said "just do it").
5. **Apply the nine passes in one go:** 1 spacing · 2 color · 3 icons ·
   4 copy · 5 type · 6 layout · 7 details · 8 visuals · 9 motion. One
   direction per screen; the primary moment must stand out; never ship a
   gradient you didn't pick from the world.
6. **Render and check.** Screenshot, look with fresh eyes, fix what fights
   the direction. Then the template check: swap the product name — if the
   screen still makes sense, direction failed.
7. **Report per pass** what changed and why, in one line each.

## Hard rules (any order violation or skip = failed run)

- Never start editing before the direction exists.
- Spacing first, motion last, one pass at a time.
- max-width 640-760px for reading text; one text-width system per screen.
- Muted text stays near 4.5:1 contrast; focus ring always visible.
- Copy: no exclamation marks, no double spaces, no orphan words.
- Apps keep neutral surfaces; the world lives in content and accents.
- One accent. Accent = the moment, not decoration.

## License

CC BY 4.0 — Damir Sokolovsky. Keep the credit in any adaptation.
