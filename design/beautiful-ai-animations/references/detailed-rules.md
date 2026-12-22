# Detailed rules — 20 Ways to Make Beautiful AI Animations

Read this file when applying a tip in depth, handling an edge case, or troubleshooting. Creator quotes live in `references/reel-source.md`; do not repeat them here.

### Tip 1: Ease-out for entrances
- **Do:** Change entrance easing to ease-out. Keep the entrance duration at 250ms unless the component already uses a different entrance duration from this reel.
- **Guard:** Do not use ease-out for a move that is already in progress. Tip 9 covers moves.
- **Troubleshooting:** If the entrance still feels abrupt, check that the easing was actually changed and not left at ease-in.

### Tip 2: Dropdowns at 150-250ms
- **Do:** Set a dropdown open duration inside 150 to 250ms. Use 200ms as the demo value and confirm it with the user for a new dropdown.
- **Guard:** Do not use 600ms for a dropdown. Do not apply this range to a full page transition.
- **Troubleshooting:** If the dropdown still feels slow, check for a separate delay or a second animation on the menu items.

### Tip 3: Stagger list rows by 30ms
- **Do:** Stagger list rows by 30ms between rows, so Overview, Activity, Members, and Settings enter one after another.
- **Guard:** Do not use 200ms between rows. Do not stagger a list that the user must read at once for an urgent alert.
- **Troubleshooting:** If rows still appear together, check that each row has its own delay and not one shared delay.

### Tip 4: Scale to 0.97 on press
- **Do:** On press, scale the button to 0.97 over 150ms, then release back to scale 1.
- **Guard:** Do not apply press scale to a disabled button. Do not keep the button at 0.97 after release.
- **Troubleshooting:** If no feedback is felt, check that the press handler runs and that the scale is not overridden by another style.

### Tip 5: Stretch moving knobs 12%
- **Do:** While a knob moves, stretch it by 12 percent with area-preserving stretch, then return it to a circle at rest.
- **Guard:** Do not stretch a knob that is not moving. Do not change the knob area.
- **Troubleshooting:** If the knob looks squashed, check that the stretch preserves area and that it returns to a circle at rest.

### Tip 6: Stagger as details settle
- **Do:** Ask: "Which detail should trail, and should it trail by 50ms?" Option A: Badge trails by 50ms, as in the New message demo. Option B: No trail, all details settle together. Default to Option A if the user has no preference.
- **Guard:** Do not trail every detail. Trail only the secondary detail, such as a badge.
- **Troubleshooting:** If the settle feels messy, reduce the trail to one detail only.

### Tip 7: Arcs for object movement
- **Do:** Ask: "Should this object move along an arc, and should the arc be 32px?" Option A: 32px arc, as in the File chip demo. Option B: Straight line, no arc. Default to Option A if the user has no preference.
- **Guard:** Do not use an arc for a tiny nudge where an arc would look like a wobble.
- **Troubleshooting:** If the arc looks too high, confirm the arc height fits the distance between From and To.

### Tip 8: Pulse to confirm success
- **Do:** Ask: "Should the Saved state show one pulse with the success label?" Option A: Yes, one pulse with the label. Option B: Label only, no pulse. Default to Option A if the user has no preference.
- **Guard:** Do not loop the pulse. Use a single pulse only.
- **Troubleshooting:** If the pulse is missed, check that it runs after the label changes to Saved and not before.

### Tip 9: Ease-in-out for moves
- **Do:** Change move easing to ease-in-out. Keep the move duration at 300ms unless the component already uses a different move duration from this reel.
- **Guard:** Do not use ease-in-out for an entrance. Tip 1 covers entrances.
- **Troubleshooting:** If the move still feels mechanical, check that the easing was not left at linear.

### Tip 10: Start popovers at 0.95
- **Do:** Start a popover at scale 0.95 and animate to scale 1.
- **Guard:** Do not start at scale 0. Do not start at scale 1 with no scale change.
- **Troubleshooting:** If the popover pops in, check that the start scale is 0.95 and not 0.

### Tip 11: Enter from the trigger
- **Do:** Set the popover transform origin to the trigger control. In the demo the trigger is at top right, so use transform-origin top right for that layout.
- **Guard:** Do not use transform-origin center for a popover opened from a corner control.
- **Troubleshooting:** If the popover still grows from the center, check that the origin matches the actual trigger position.

### Tip 12: Exit to the trigger
- **Do:** Ask: "Which control is the trigger, and should the exit shrink back toward it?" Option A: Exit toward the trigger, as in the Close demo. Option B: Center-origin fade. Default to Option A if the user has no preference.
- **Guard:** Do not use a center-origin fade for a popover that entered from a trigger.
- **Troubleshooting:** If the exit looks disconnected, check that the exit origin matches the enter origin.

### Tip 13: No bounce on everyday UI
- **Do:** Ask: "Is this an everyday control or a playful moment?" Option A: Everyday UI, use no overshoot, as in the Project settings demo. Option B: Playful moment, keep a bounce. Default to Option A if the user has no preference.
- **Guard:** Do not remove bounce from a moment the user explicitly wants to feel playful.
- **Troubleshooting:** If the panel still wobbles, check for an underdamped spring or overshoot in the animation settings.

### Tip 14: Do not tween while held
- **Do:** Ask: "Should this slider dot follow the pointer directly while held, with no tween?" Option A: Yes, direct pointer tracking. Option B: Tween while held. Default to Option A if the user has no preference.
- **Guard:** Do not apply easing or delay to a control while the pointer is down.
- **Troubleshooting:** If the dot still lags, check for a tween, transition, or smoothing applied during the hold.

### Tip 15: Make exits 20% shorter
- **Do:** Set the exit duration to 80 percent of the entrance duration. In the demo, use 250ms in and 200ms out.
- **Guard:** Do not make the exit the same length as the entrance. Do not make the exit longer than the entrance.
- **Troubleshooting:** If the exit still feels slow, check that the exit duration was recalculated from the entrance duration.

### Tip 16: Overlap old and new states
- **Do:** Ask: "Should the old state exit and the new state enter at the same time, with no blank beat?" Option A: Yes, overlap enter and exit, as in the Saved demo. Option B: Out, then blank beat, then in. Default to Option A if the user has no preference.
- **Guard:** Do not overlap if the two states would show conflicting text at once and confuse the user.
- **Troubleshooting:** If the change looks cluttered, check that the overlap is short and that only one state is fully visible at the end.

### Tip 17: Masks for reveals and colour
- **Do:** Ask: "Should this reveal use a mask or a fade?" Option A: Mask, clip content and mask text, as in the Notes and Files demo. Option B: Fade content and crossfade text. Default to Option A if the user has no preference.
- **Guard:** Do not crossfade text when a mask would keep the text readable during the reveal.
- **Troubleshooting:** If text looks smeared during the change, check that the mask is clipping the content instead of crossfading it.

### Tip 18: Crossfade icons + blur
- **Do:** Ask: "Should this icon change use scale, opacity, and blur together?" Option A: Yes, crossfade with scale, opacity, and blur, as in the copy to check demo. Option B: Hard icon replacement. Default to Option A if the user has no preference.
- **Guard:** Do not swap icons instantly. Do not use blur alone without scale and opacity.
- **Troubleshooting:** If the icon still pops, check that all three, scale, opacity, and blur, are animated together.

### Tip 19: Rubber band past bounds
- **Do:** Ask: "Should dragging past the limit show diminishing resistance?" Option A: Yes, rubber band past bounds with diminishing resistance, as in the Drag demo. Option B: Hard stop at the edge. Default to Option A if the user has no preference.
- **Guard:** Do not let the control move freely past the limit. Resistance must increase as it moves further past the bound.
- **Troubleshooting:** If the drag feels stuck at the edge, check that resistance is diminishing and not a hard stop.

### Tip 20: Reuse same layout
- **Do:** Ask: "Can the same card expand in this layout, or must it be replaced?" Option A: Same object expands, as in the Project brief demo. Option B: Disconnected replacement with a new card. Default to Option A if the user has no preference.
- **Guard:** Do not reuse the same layout if the new state has a different size or structure that cannot expand from the old card.
- **Troubleshooting:** If the change looks disconnected, check whether the same object can grow from its old position instead of being replaced.
