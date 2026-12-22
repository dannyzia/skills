# Reel source — Charles Liu: "20 Ways to Make Beautiful AI Animations (in under 60 seconds)"

Read this file when you need exact creator wording, visual Before/After descriptions, timestamps, or provenance evidence.

**Contents**
- [Source Metadata](#source-metadata)
- [Full Transcript](#full-transcript)
- [Tip Reference](#tip-reference)
- [Copy-Paste Checklist](#copy-paste-checklist)
- [Provenance Notes](#provenance-notes)

## Source Metadata

| Field | Value |
|---|---|
| Creator | Charles Liu |
| Reel title / hook | 20 Ways to Make Beautiful AI Animations (in under 60 seconds) |
| Platform | Facebook |
| Date posted | 2026-11-05 |
| Source | https://www.facebook.com/share/r/1XTYeebv63/ |
| Format tag | Talking-head + Before/After |
| Classification | Tip List. Primary Purpose Test: The reel promises 20 repeatable UI animation rules and spends the full runtime on Before/After fixes. |
| Tip count | 20 |
| Transcript quality | Medium: On-screen text is clear with exact values for most tips, audio was not available as a verbatim transcript in this view. |
| Language | English |

**Detected dependencies**

| Tool | Cue | Confidence | Version | Fallback |
|---|---|---|---|---|
| None detected | No library, framework, or tool is named on screen or in on-screen text | High | Not named | Apply the rules to any UI code or design spec |

## Full Transcript

Chronological transcript of on-screen text and visible timer. Spoken audio was not available as a verbatim transcript in this view, so every spoken line is marked [UNCLEAR]. On-screen list items and Before/After labels are quoted from the frames.

- [00:00] On-screen title: "20 Ways to Make Beautiful AI Animations (in under 60 seconds)"
- [00:00] On-screen timer: "00:00"
- [00:00] On-screen list item 1: "Ease-out for entrances"
- [00:00] Spoken line: [UNCLEAR] - audio not transcribed verbatim in this view
- [00:00] Before label: "ease-in - 250ms" - After label: "ease-out - 250ms" - Control: "Options" - Menu: "Edit project", "Duplicate", "Archive"
- [00:02] On-screen list item 2: "Dropdowns at 150-250ms"
- [00:02] Before label: "600ms" - After label: "200ms" - Control: "Options"
- [00:05] On-screen list item 3: "Stagger list rows by 30ms"
- [00:05] Before label: "200ms between rows" - After label: "30ms between rows" - Rows: "Overview", "Activity", "Members", "Settings"
- [00:07] On-screen list item 4: "Scale to 0.97 on press"
- [00:07] Before label: "No press feedback" - After label: "scale(0.97) - 150ms" - Control: "Save changes" - Hint: "Press -> release"
- [00:10] On-screen list item 5: "Stretch moving knobs 12%"
- [00:10] Before label: "Rigid circle" - After label: "Area-preserving stretch" - Control: toggle knob
- [00:12] On-screen list item 6: "Stagger as details settle"
- [00:12] Before label: "Rigid, synchronized stop" - After label: "Badge trails 50ms" - Card: "New message" with badge "1"
- [00:14] On-screen list item 7: "Arcs for object movement"
- [00:14] Before label: "Straight line" - After label: "32px arc" - Chip: "File" moving "From" to "To"
- [00:16] On-screen list item 8: "Pulse to confirm success"
- [00:16] Before label: "Success label only" - After label: "Success label + single pulse" - Control: "Saved" - Hint: "Save -> saved"
- [00:18] On-screen list item 9: "Ease-in-out for moves"
- [00:18] Before label: "linear - 300ms" - After label: "ease-in-out - 300ms" - Control: "Move"
- [00:21] On-screen list item 10: "Start popovers at 0.95"
- [00:21] Before label: "scale(0) -> 1" - After label: "scale(0.95) -> 1" - Control: "Options"
- [00:24] On-screen list item 11: "Enter from the trigger"
- [00:24] Before label: "transform-origin: center" - After label: "transform-origin: top right" - Control: "Options"
- [00:28] On-screen list item 12: "Exit to the trigger"
- [00:28] Before label: "Center-origin fade" - After label: "Exits toward trigger" - Control: "Close"
- [00:31] On-screen list item 13: "No bounce on everyday UI"
- [00:31] Before label: "Underdamped wobble" - After label: "No overshoot" - Panel: "Project settings"
- [00:34] On-screen list item 14: "Do not tween while held"
- [00:34] Before label: "Tween while held" - After label: "Direct pointer tracking" - Control: slider dot
- [00:37] On-screen list item 15: "Make exits 20% shorter"
- [00:37] Before label: "250ms in / 250ms out" - After label: "250ms in / 200ms out" - Control: "Open" then "Close"
- [00:39] On-screen list item 16: "Overlap old and new states"
- [00:39] Before label: "Out -> blank beat -> in" - After label: "Enter and exit overlap" - Control: "Saved"
- [00:42] On-screen list item 17: "Masks for reveals and colour"
- [00:42] Before label: "Fade content / crossfade text" - After label: "Clip content / mask text" - Tabs: "Notes", "Files" - Card: "Project brief"
- [00:45] On-screen list item 18: "Crossfade icons + blur"
- [00:45] Before label: "A hard icon replacement" - After label: "Scale + opacity + blur" - Icon: copy icon changes to check icon
- [00:47] On-screen list item 19: "Rubber band past bounds"
- [00:47] Before label: "Hard stop at the edge" - After label: "Diminishing resistance" - Control: "Drag" - Limit label: "Limit"
- [00:50] On-screen list item 20: "Reuse same layout"
- [00:50] Before label: "A disconnected replacement" - After label: "The same object expands" - Card: "Project brief"
- [00:53] On-screen timer: "53:66" - Creator still on screen, no on-screen call to action shown

## Tip Reference

How the reel is shot: Creator speaks directly to camera in a fast-paced instructional style in an indoor room with framed artwork behind him. A digital timer counts up in the lower left. A two-column numbered list at the top fills in as he progresses. The lower half shows a split Before and After UI demo for each tip. The tone is educational and energetic, aimed at designers and developers.

### Tip 1: Ease-out for entrances
- **Timestamp:** 00:00
- **Spoken line:** "[UNCLEAR] - audio not transcribed verbatim in this view"
- **Evidence:** High — Exact easing values are shown as on-screen Before/After labels.
- **Actionability:** Auto-Apply — Objective rule with exact values shown.
- **Before:** ease-in - 250ms, Options dropdown opens with ease-in.
- **After:** ease-out - 250ms, Options dropdown opens with ease-out.
- **Creator's fix:** Use ease-out for entrances.
- **Tags:** easing, entrances
- **If evidence is low:** Not applicable

### Tip 2: Dropdowns at 150-250ms
- **Timestamp:** 00:02
- **Spoken line:** "[UNCLEAR] - audio not transcribed verbatim in this view"
- **Evidence:** High — Range and demo duration are shown on screen.
- **Actionability:** Auto-Apply — Objective range with a demo value inside it.
- **Before:** 600ms, Options dropdown opens slowly.
- **After:** 200ms, Options dropdown opens inside the 150 to 250ms range.
- **Creator's fix:** Keep dropdowns at 150 to 250ms.
- **Tags:** timing, dropdowns
- **If evidence is low:** Not applicable

### Tip 3: Stagger list rows by 30ms
- **Timestamp:** 00:05
- **Spoken line:** "[UNCLEAR] - audio not transcribed verbatim in this view"
- **Evidence:** High — Exact stagger values are shown on screen.
- **Actionability:** Auto-Apply — Objective stagger value shown.
- **Before:** 200ms between rows, Overview, Activity, Members, Settings appear with a long gap.
- **After:** 30ms between rows, Overview, Activity, Members, Settings appear with a short stagger.
- **Creator's fix:** Stagger list rows by 30ms.
- **Tags:** stagger, lists
- **If evidence is low:** Not applicable

### Tip 4: Scale to 0.97 on press
- **Timestamp:** 00:07
- **Spoken line:** "[UNCLEAR] - audio not transcribed verbatim in this view"
- **Evidence:** High — Exact scale and duration are shown on screen.
- **Actionability:** Auto-Apply — Objective press values shown.
- **Before:** No press feedback, Save changes button does not respond to press.
- **After:** scale(0.97) - 150ms, Save changes button scales to 0.97 on press and releases.
- **Creator's fix:** Scale to 0.97 on press.
- **Tags:** press, feedback
- **If evidence is low:** Not applicable

### Tip 5: Stretch moving knobs 12%
- **Timestamp:** 00:10
- **Spoken line:** "[UNCLEAR] - audio not transcribed verbatim in this view"
- **Evidence:** High — 12 percent value is shown in the on-screen list, area-preserving stretch is shown in the demo.
- **Actionability:** Auto-Apply — Objective stretch value shown.
- **Before:** Rigid circle, toggle knob stays a rigid circle while moving.
- **After:** Area-preserving stretch, toggle knob stretches while moving and preserves area.
- **Creator's fix:** Stretch moving knobs by 12 percent.
- **Tags:** drag, squash and stretch
- **If evidence is low:** Not applicable

### Tip 6: Stagger as details settle
- **Timestamp:** 00:12
- **Spoken line:** "[UNCLEAR] - audio not transcribed verbatim in this view"
- **Evidence:** High — 50ms trail value is shown on screen.
- **Actionability:** Default + Confirm — Exact trail value shown, but which detail trails needs confirmation for a new component.
- **Before:** Rigid, synchronized stop, New message card and badge 1 stop together.
- **After:** Badge trails 50ms, New message card settles first and badge 1 trails by 50ms.
- **Creator's fix:** Let details stagger as they settle, with the badge trailing by 50ms.
- **Tags:** stagger, settle
- **If evidence is low:** Not applicable

### Tip 7: Arcs for object movement
- **Timestamp:** 00:14
- **Spoken line:** "[UNCLEAR] - audio not transcribed verbatim in this view"
- **Evidence:** High — 32px arc value is shown on screen.
- **Actionability:** Default + Confirm — Exact arc height shown, but arc height needs confirmation for a new layout.
- **Before:** Straight line, File chip moves in a straight line from From to To.
- **After:** 32px arc, File chip moves along a 32px arc from From to To.
- **Creator's fix:** Move objects along arcs, using a 32px arc in the demo.
- **Tags:** movement, arcs
- **If evidence is low:** Not applicable

### Tip 8: Pulse to confirm success
- **Timestamp:** 00:16
- **Spoken line:** "[UNCLEAR] - audio not transcribed verbatim in this view"
- **Evidence:** Medium — Single pulse rule is shown, no pulse duration is shown.
- **Actionability:** Default + Confirm — Apply one pulse and confirm it reads clearly.
- **Before:** Success label only, Save changes to Saved with label only.
- **After:** Success label + single pulse, Saved button shows one pulse with the label.
- **Creator's fix:** Add a single pulse to confirm success.
- **Tags:** confirmation, success
- **If evidence is low:** Ask the user whether the single pulse reads clearly before adding a second pulse.

### Tip 9: Ease-in-out for moves
- **Timestamp:** 00:18
- **Spoken line:** "[UNCLEAR] - audio not transcribed verbatim in this view"
- **Evidence:** High — Exact easing and duration are shown on screen.
- **Actionability:** Auto-Apply — Objective easing and duration shown.
- **Before:** linear - 300ms, Move control moves with linear easing.
- **After:** ease-in-out - 300ms, Move control moves with ease-in-out easing.
- **Creator's fix:** Use ease-in-out for moves.
- **Tags:** easing, movement
- **If evidence is low:** Not applicable

### Tip 10: Start popovers at 0.95
- **Timestamp:** 00:21
- **Spoken line:** "[UNCLEAR] - audio not transcribed verbatim in this view"
- **Evidence:** High — Exact start scale is shown on screen.
- **Actionability:** Auto-Apply — Objective start scale shown.
- **Before:** scale(0) -> 1, Options popover starts at scale 0 with Edit project, Duplicate, Archive.
- **After:** scale(0.95) -> 1, Options popover starts at scale 0.95 with Edit project, Duplicate, Archive.
- **Creator's fix:** Start popovers at 0.95 scale.
- **Tags:** popovers, scale
- **If evidence is low:** Not applicable

### Tip 11: Enter from the trigger
- **Timestamp:** 00:24
- **Spoken line:** "[UNCLEAR] - audio not transcribed verbatim in this view"
- **Evidence:** High — Exact transform origins are shown on screen.
- **Actionability:** Auto-Apply — Objective origin rule shown.
- **Before:** transform-origin: center, Options popover grows from the center.
- **After:** transform-origin: top right, Options popover grows from the trigger at top right.
- **Creator's fix:** Enter from the trigger.
- **Tags:** popovers, origin
- **If evidence is low:** Not applicable

### Tip 12: Exit to the trigger
- **Timestamp:** 00:28
- **Spoken line:** "[UNCLEAR] - audio not transcribed verbatim in this view"
- **Evidence:** Medium — Exit direction is shown, no exit duration is shown.
- **Actionability:** Default + Confirm — Direction is clear, exit duration needs confirmation.
- **Before:** Center-origin fade, Close popover fades from the center.
- **After:** Exits toward trigger, Close popover shrinks back toward the trigger point.
- **Creator's fix:** Exit to the trigger.
- **Tags:** popovers, exit
- **If evidence is low:** Ask the user to confirm the trigger point before applying the exit.

### Tip 13: No bounce on everyday UI
- **Timestamp:** 00:31
- **Spoken line:** "[UNCLEAR] - audio not transcribed verbatim in this view"
- **Evidence:** Medium — No overshoot rule is shown, no numeric spring value is shown.
- **Actionability:** Human Only — Deciding what counts as everyday UI is a context and taste choice.
- **Before:** Underdamped wobble, Project settings panel wobbles past its resting place.
- **After:** No overshoot, Project settings panel settles with no overshoot.
- **Creator's fix:** Use no bounce on everyday UI.
- **Tags:** bounce, overshoot
- **If evidence is low:** Ask the user whether this panel is everyday UI or a playful moment.

### Tip 14: Do not tween while held
- **Timestamp:** 00:34
- **Spoken line:** "[UNCLEAR] - audio not transcribed verbatim in this view"
- **Evidence:** Medium — Direct tracking rule is shown, no numeric value is shown.
- **Actionability:** Default + Confirm — Rule is clear, confirm the held control follows the pointer with no lag.
- **Before:** Tween while held, slider dot lags behind the pointer while held.
- **After:** Direct pointer tracking, slider dot follows the pointer directly while held.
- **Creator's fix:** Do not tween while held.
- **Tags:** drag, pointer
- **If evidence is low:** Ask the user to confirm the control still feels direct while held.

### Tip 15: Make exits 20% shorter
- **Timestamp:** 00:37
- **Spoken line:** "[UNCLEAR] - audio not transcribed verbatim in this view"
- **Evidence:** High — Exact enter and exit durations are shown on screen.
- **Actionability:** Auto-Apply — Objective ratio and values shown.
- **Before:** 250ms in / 250ms out, Open then Close takes the same time in and out.
- **After:** 250ms in / 200ms out, Open takes 250ms in and Close takes 200ms out, which is 20 percent shorter.
- **Creator's fix:** Make exits 20 percent shorter than entrances.
- **Tags:** timing, exits
- **If evidence is low:** Not applicable

### Tip 16: Overlap old and new states
- **Timestamp:** 00:39
- **Spoken line:** "[UNCLEAR] - audio not transcribed verbatim in this view"
- **Evidence:** Medium — Overlap rule is shown, no overlap duration is shown.
- **Actionability:** Default + Confirm — Overlap rule is clear, overlap amount needs confirmation.
- **Before:** Out -> blank beat -> in, Saved state leaves a blank beat between out and in.
- **After:** Enter and exit overlap, Saved state overlaps enter and exit with no blank beat.
- **Creator's fix:** Overlap old and new states.
- **Tags:** state change, overlap
- **If evidence is low:** Ask the user to confirm the overlap does not look cluttered.

### Tip 17: Masks for reveals and colour
- **Timestamp:** 00:42
- **Spoken line:** "[UNCLEAR] - audio not transcribed verbatim in this view"
- **Evidence:** Medium — Mask rule is shown, no numeric value is shown.
- **Actionability:** Human Only — Choosing mask versus fade depends on the content and layout.
- **Before:** Fade content / crossfade text, Notes and Files tabs and Project brief fade and crossfade text.
- **After:** Clip content / mask text, Notes and Files tabs and Project brief clip content and mask text.
- **Creator's fix:** Use masks for reveals and colour.
- **Tags:** masks, reveals
- **If evidence is low:** Ask the user whether to use a mask or a fade for this content.

### Tip 18: Crossfade icons + blur
- **Timestamp:** 00:45
- **Spoken line:** "[UNCLEAR] - audio not transcribed verbatim in this view"
- **Evidence:** Medium — Crossfade ingredients are shown, no duration or blur amount is shown.
- **Actionability:** Default + Confirm — Ingredients are clear, amounts need confirmation.
- **Before:** A hard icon replacement, copy icon swaps instantly to check icon.
- **After:** Scale + opacity + blur, copy icon crossfades to check icon with scale, opacity, and blur.
- **Creator's fix:** Crossfade icons with blur.
- **Tags:** icons, crossfade
- **If evidence is low:** Ask the user to confirm the blur still reads clearly at small sizes.

### Tip 19: Rubber band past bounds
- **Timestamp:** 00:47
- **Spoken line:** "[UNCLEAR] - audio not transcribed verbatim in this view"
- **Evidence:** Medium — Diminishing resistance rule is shown, no resistance amount is shown.
- **Actionability:** Default + Confirm — Rule is clear, resistance strength needs confirmation.
- **Before:** Hard stop at the edge, Drag control stops hard at the Limit.
- **After:** Diminishing resistance, Drag control moves past the Limit with diminishing resistance.
- **Creator's fix:** Rubber band past bounds.
- **Tags:** drag, bounds
- **If evidence is low:** Ask the user to confirm the resistance strength feels right.

### Tip 20: Reuse same layout
- **Timestamp:** 00:50
- **Spoken line:** "[UNCLEAR] - audio not transcribed verbatim in this view"
- **Evidence:** Medium — Same object expands rule is shown, no numeric value is shown.
- **Actionability:** Human Only — Whether the same object can expand depends on layout and context.
- **Before:** A disconnected replacement, Project brief card is replaced by a disconnected card.
- **After:** The same object expands, Project brief card expands as the same object.
- **Creator's fix:** Reuse the same layout.
- **Tags:** continuity, layout
- **If evidence is low:** Ask the user whether the same card can expand in this layout.

## Copy-Paste Checklist

A standalone numbered list, one line per tip, usable without loading the skill.

1. Ease-out for entrances - use ease-out, not ease-in, for entrances.
2. Dropdowns at 150-250ms - keep dropdowns at 150 to 250ms, 200ms in the demo.
3. Stagger list rows by 30ms - stagger list rows by 30ms, not 200ms.
4. Scale to 0.97 on press - scale to 0.97 for 150ms on press.
5. Stretch moving knobs 12% - stretch moving knobs by 12 percent with area-preserving stretch.
6. Stagger as details settle - let details stagger as they settle, badge trails by 50ms.
7. Arcs for object movement - move objects along arcs, 32px arc in the demo.
8. Pulse to confirm success - add a single pulse with the success label.
9. Ease-in-out for moves - use ease-in-out for moves, 300ms in the demo.
10. Start popovers at 0.95 - start popovers at scale 0.95, not scale 0.
11. Enter from the trigger - enter from the trigger, set transform origin to the trigger.
12. Exit to the trigger - exit toward the trigger, not a center-origin fade.
13. No bounce on everyday UI - use no overshoot on everyday UI.
14. Do not tween while held - use direct pointer tracking while held, no tween.
15. Make exits 20% shorter - make exits 20 percent shorter than entrances, 250ms in and 200ms out in the demo.
16. Overlap old and new states - overlap enter and exit, no blank beat between states.
17. Masks for reveals and colour - use masks for reveals and colour, clip content and mask text.
18. Crossfade icons + blur - crossfade icons with scale, opacity, and blur.
19. Rubber band past bounds - rubber band past bounds with diminishing resistance.
20. Reuse same layout - reuse the same layout, let the same object expand.

## Provenance Notes

- Exact CTA: "Not shown"
- [UNCLEAR]: All spoken lines - audio was not available as a verbatim transcript in this view. All values in this file come from on-screen list items and Before/After labels.
- [INFERRED]: None
- [IMPLIED]: None
