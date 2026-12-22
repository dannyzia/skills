# Automation rules — 20 Ways to Make Beautiful AI Animations

Read this file when running checks automatically. It covers only Auto-Apply and Default + Confirm tips. Excluded Human Only tips: 13, 17, 20.

### Tip 1: Ease-out for entrances
- **Check:** Find an entrance animation that uses ease-in.
- **Fix:** Change the entrance easing to ease-out at 250ms.
- **Guard:** Skip moves that are already in progress.
- **Confirm first:** NO

### Tip 2: Dropdowns at 150-250ms
- **Check:** Find a dropdown with an open duration outside 150 to 250ms.
- **Fix:** Set the dropdown duration to 200ms.
- **Guard:** Skip full page transitions.
- **Confirm first:** NO

### Tip 3: Stagger list rows by 30ms
- **Check:** Find a list where rows enter together or with 200ms between rows.
- **Fix:** Set 30ms between rows.
- **Guard:** Skip urgent alert lists that must be read at once.
- **Confirm first:** NO

### Tip 4: Scale to 0.97 on press
- **Check:** Find a button with no press feedback.
- **Fix:** Set press scale to 0.97 over 150ms, then release to scale 1.
- **Guard:** Skip disabled buttons.
- **Confirm first:** NO

### Tip 5: Stretch moving knobs 12%
- **Check:** Find a moving knob that stays a rigid circle while moving.
- **Fix:** Apply 12 percent area-preserving stretch while moving.
- **Guard:** Skip knobs that are not moving.
- **Confirm first:** NO

### Tip 6: Stagger as details settle
- **Check:** Find a card where a badge and its card stop at the same time.
- **Fix:** Let the badge trail by 50ms.
- **Guard:** Trail only the secondary detail.
- **Confirm first:** YES - Ask: "Which detail should trail, and should it trail by 50ms?"

### Tip 7: Arcs for object movement
- **Check:** Find an object that moves in a straight line between two points.
- **Fix:** Move it along a 32px arc.
- **Guard:** Skip tiny nudges where an arc would look like a wobble.
- **Confirm first:** YES - Ask: "Should this object move along an arc, and should the arc be 32px?"

### Tip 8: Pulse to confirm success
- **Check:** Find a success state that shows a label only.
- **Fix:** Add a single pulse with the success label.
- **Guard:** Do not loop the pulse.
- **Confirm first:** YES - Ask: "Should the Saved state show one pulse with the success label?"

### Tip 9: Ease-in-out for moves
- **Check:** Find a move that uses linear easing.
- **Fix:** Change the move easing to ease-in-out at 300ms.
- **Guard:** Skip entrances.
- **Confirm first:** NO

### Tip 10: Start popovers at 0.95
- **Check:** Find a popover that starts at scale 0.
- **Fix:** Start the popover at scale 0.95 and animate to scale 1.
- **Guard:** Skip popovers with no scale change.
- **Confirm first:** NO

### Tip 11: Enter from the trigger
- **Check:** Find a popover that uses transform-origin center.
- **Fix:** Set the transform origin to the trigger control.
- **Guard:** Skip popovers with no clear trigger.
- **Confirm first:** NO

### Tip 12: Exit to the trigger
- **Check:** Find a popover that exits with a center-origin fade.
- **Fix:** Make the exit shrink toward the trigger point.
- **Guard:** Skip popovers that entered from the center.
- **Confirm first:** YES - Ask: "Which control is the trigger, and should the exit shrink back toward it?"

### Tip 14: Do not tween while held
- **Check:** Find a slider or drag control that tweens while held.
- **Fix:** Use direct pointer tracking while held, with no tween.
- **Guard:** Skip controls that are not held by the pointer.
- **Confirm first:** YES - Ask: "Should this slider dot follow the pointer directly while held, with no tween?"

### Tip 15: Make exits 20% shorter
- **Check:** Find a component where exit duration equals entrance duration.
- **Fix:** Set the exit duration to 80 percent of the entrance duration, 250ms in and 200ms out in the demo.
- **Guard:** Skip components with no entrance duration.
- **Confirm first:** NO

### Tip 16: Overlap old and new states
- **Check:** Find a state change with a blank beat between out and in.
- **Fix:** Overlap enter and exit with no blank beat.
- **Guard:** Skip changes where overlap would show conflicting text.
- **Confirm first:** YES - Ask: "Should the old state exit and the new state enter at the same time, with no blank beat?"

### Tip 18: Crossfade icons + blur
- **Check:** Find an icon that swaps instantly to a new icon.
- **Fix:** Crossfade with scale, opacity, and blur together.
- **Guard:** Skip icon changes that must be instant for accessibility.
- **Confirm first:** YES - Ask: "Should this icon change use scale, opacity, and blur together?"

### Tip 19: Rubber band past bounds
- **Check:** Find a drag control that stops hard at its limit.
- **Fix:** Allow movement past the limit with diminishing resistance.
- **Guard:** Do not allow free movement past the limit.
- **Confirm first:** YES - Ask: "Should dragging past the limit show diminishing resistance?"
