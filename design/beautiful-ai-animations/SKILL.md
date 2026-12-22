---
name: beautiful-ai-animations
description: >-
  Audits and fixes UI animations using 20 Before/After rules for easing, timing, stagger, press feedback, entrances, exits, and state changes. Use this skill whenever the user asks to make an app, website, dropdown, button, modal, toggle, list, or interface animation feel smoother, more polished, or more beautiful, even if they do not ask for beautiful AI animations by name. Covers dropdown timing, list stagger, press scale, knob stretch, arc movement, popover origin, exit timing, overlap, masks, icon crossfades, rubber-banding, and layout reuse. Do not use for 3D character animation, full video editing, marketing video effects, or general color-palette work.
---

# 20 Ways to Make Beautiful AI Animations

From Charles Liu — '20 Ways to Make Beautiful AI Animations (in under 60 seconds)' — a fast Before/After rundown of 20 small UI motion fixes. The reel shows each fix side by side so the After version reads as calmer, faster, and more intentional.

## When to use this skill

Use it when:
- The user wants an existing UI animation to feel smoother, faster, or more polished
- The user is building or fixing a dropdown, button, modal, popover, toggle, list, slider, tab, or card transition
- The user asks for animation values, easing, durations, stagger, press feedback, or enter and exit behavior

Do not use it for 3D character animation, full video editing, marketing video effects, or general color-palette work, because this pack only covers small interface motion rules shown as UI Before/After demos.

## Before you start

- No external tools are required. Apply the rules to any web, mobile, or desktop UI code or design spec.
- No library, framework, or tool is named in the reel. The demos use generic UI controls such as Options, Save changes, and Project brief.
- If the user has no specific component, screen, or animation to fix, ask which component to audit instead of inventing a substitute.

## Workflow

### 1. Timing and easing

Theme: Set the base feel with the right easing and durations so entrances feel quick and moves feel settled. Covers Tips 1, 2, 3, 9, 15. Read `references/detailed-rules.md` when applying these tips in depth. Read `references/automation-rules.md` when running them as automatic checks.

*Why:* Timing and easing decide whether the whole interface feels sluggish or responsive before any detail is noticed.

### 2. Press, drag, and physical feel

Theme: Make direct manipulation feel alive without wobble or lag. Covers Tips 4, 5, 7, 13, 14, 19. Read `references/detailed-rules.md` when applying these tips in depth. Read `references/automation-rules.md` when running them as automatic checks.

*Why:* Press and drag are the moments the user is touching the interface, so lag, bounce, or stiffness is felt at once.

### 3. Enter, exit, and origin

Theme: Make popovers and panels grow from and return to the control that opened them, with exits that leave faster than entrances. Covers Tips 10, 11, 12, 16. Read `references/detailed-rules.md` when applying these tips in depth. Read `references/automation-rules.md` when running them as automatic checks.

*Why:* A clear origin keeps the user oriented, and a shorter, overlapping exit avoids a dead pause between states.

### 4. Details, state change, and continuity

Theme: Confirm changes and switch states without hard cuts or disconnected replacements. Covers Tips 6, 8, 17, 18, 20. Read `references/detailed-rules.md` when applying these tips in depth. Read `references/automation-rules.md` when running them as automatic checks.

*Why:* Small confirmations and continuous objects tell the user what just happened without forcing a re-scan of the screen.

## When things go wrong

| Situation | What to do |
|---|---|
| A playful moment is mistaken for everyday UI and bounce is removed everywhere | Keep the no-bounce rule for everyday controls such as settings panels and menus, and ask the user whether a celebratory or playful moment should keep a bounce before removing it |
| A tip has no exact duration in the reel, such as the single pulse or the exit toward the trigger | Apply the rule as written, use the Default + Confirm question in `references/detailed-rules.md`, and do not invent a millisecond value |
| A component has no clear trigger point for a popover or panel | Ask which control opened it, then set the transform origin to that control instead of defaulting to center |
| A drag feels laggy even after removing the tween | Check that the knob follows the pointer directly while held, with no easing or delay applied during the hold |

## Output format

Use the Audit shape when checking or fixing an animation that already exists.

```text
## Animation Audit — [Component name]
### Audit
- [x] 1. Ease-out for entrances — Pass / Fixed / N/A
- [x] 2. Dropdowns at 150-250ms — Pass / Fixed / N/A
- [x] 3. Stagger list rows by 30ms — Pass / Fixed / N/A
- [x] 4. Scale to 0.97 on press — Pass / Fixed / N/A
- [x] 5. Stretch moving knobs 12 percent — Pass / Fixed / N/A
- [x] 6. Stagger as details settle — Pass / Fixed / N/A
- [x] 7. Arcs for object movement — Pass / Fixed / N/A
- [x] 8. Pulse to confirm success — Pass / Fixed / N/A
- [x] 9. Ease-in-out for moves — Pass / Fixed / N/A
- [x] 10. Start popovers at 0.95 — Pass / Fixed / N/A
- [x] 11. Enter from the trigger — Pass / Fixed / N/A
- [x] 12. Exit to the trigger — Pass / Fixed / N/A
- [x] 13. No bounce on everyday UI — Pass / Fixed / N/A
- [x] 14. Do not tween while held — Pass / Fixed / N/A
- [x] 15. Make exits 20 percent shorter — Pass / Fixed / N/A
- [x] 16. Overlap old and new states — Pass / Fixed / N/A
- [x] 17. Masks for reveals and colour — Pass / Fixed / N/A
- [x] 18. Crossfade icons plus blur — Pass / Fixed / N/A
- [x] 19. Rubber band past bounds — Pass / Fixed / N/A
- [x] 20. Reuse same layout — Pass / Fixed / N/A
### Changes Applied
- Tip [N]: [Before] -> [After] ([Location])
### Needs Your Input
- Tip [N]: [Question or Option A vs Option B]
```

## Verification

- [ ] Every dropdown in the audit uses ease-out and a duration inside 150 to 250ms
- [ ] Every press, drag, enter, and exit rule lists its exact value from the reel or a confirmed user choice, with no invented duration
- [ ] Every Human Only tip has a question with Option A and Option B from this reel

## Bundled resources

Read these only when the task needs them.

- `references/reel-source.md` — full transcript of on-screen text, visual notes, timestamps, and provenance. Read when a tip wording, visual context, or confidence is unclear.
- `references/detailed-rules.md` — full Do, Guard, and Troubleshooting for all 20 tips. Read when applying a tip in depth, handling an edge case, or troubleshooting.
- `references/automation-rules.md` — automatic checks for Auto-Apply and Default + Confirm tips only. Read when running checks automatically.

## Examples

**Example 1 — Options dropdown**

Input:
```text
Before: Options dropdown opens with ease-in 250ms and takes 600ms to open.
```

Output:
```text
After: Options dropdown opens with ease-out 250ms and takes 200ms to open.
Fix: Change the entrance easing to ease-out and set the dropdown duration to 200ms, inside the 150 to 250ms range.
```

## Notes for future editors

- Source: Charles Liu — '20 Ways to Make Beautiful AI Animations (in under 60 seconds)' (Facebook, 2026-11-05, https://www.facebook.com/share/r/1XTYeebv63/).
- Classification: Tip List (Modular). Transcript Quality: Medium.
- Tip count: 20
- Provenance flags: Spoken lines are [UNCLEAR] because no verbatim audio transcript was available in this view, on-screen text carries the values. No defaults were invented. Low-evidence tips: None. Human Only tips: 13, 17, 20.
