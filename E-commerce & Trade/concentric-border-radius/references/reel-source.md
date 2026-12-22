# Reel source — Charles Liu: "unslop the design" on concentric border radius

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
| Reel title / hook | unslop the design |
| Platform | Facebook |
| Date posted | 2026-12-04 |
| Source | https://www.facebook.com/share/r/1UkskMRmhE/ |
| Format tag | Talking-head + Before/After |
| Classification | Tutorial. Primary Purpose Test: The reel teaches one repeatable concentric border radius formula in ordered steps with Before/After diagrams. |
| Tip count | 3 |
| Transcript quality | High: Clear captions, art card demos, corner diagrams, and exact numbers for radius, padding, border, and floor. |
| Language | English |

**Detected dependencies**

| Tool | Cue | Confidence | Version | Fallback |
|---|---|---|---|---|
| None detected | No library, framework, or tool is named on screen or in on-screen text | High | Not named | Apply the formula to any UI code or design spec |

## Full Transcript

Chronological transcript from on-screen captions, art card demos, and corner diagrams.

- [00:00] Caption: "Here is how to"
- [00:00] Demo cards: "The Great Wave 1831", "Wheat Field with Cypresses Vincent van Gogh 1889 Add to tour", "The Dance Class Edgar Degas 1874 Add to tour"
- [00:01] Caption: "unslop the design"
- [00:02] Caption: "AI gives you"
- [00:03] Caption: "You might"
- [00:03] Caption: "notice that"
- [00:04] Caption: "the border radius"
- [00:04] Caption: "on the corners"
- [00:05] Caption: "here might look"
- [00:06] Caption: "a bit off"
- [00:06] Caption: "This card"
- [00:07] Caption: "and its button"
- [00:08] Caption: "have a radius"
- [00:08] Caption: "of 12"
- [00:08] Diagram labels: Card radius 12, Button radius 12
- [00:09] Caption: "with 4 pixels"
- [00:10] Caption: "of padding"
- [00:10] Diagram labels: Padding 4 on the side, Padding 4 on the bottom
- [00:11] Caption: "but that gap"
- [00:12] Caption: "becomes almost 6"
- [00:12] Diagram label: Corner gap 5.7
- [00:13] Caption: "at the corner"
- [00:13] Caption: "Every rounded corner"
- [00:14] Caption: "is actually part"
- [00:15] Caption: "of a circle"
- [00:15] Caption: "and these two"
- [00:16] Caption: "circles have"
- [00:17] Caption: "different centers"
- [00:18] Caption: "So if"
- [00:18] Caption: "you shrink"
- [00:19] Caption: "the button radius"
- [00:19] Diagram label: Button radius shrinks from 12 to 10 to 8
- [00:20] Caption: "until they share"
- [00:20] Caption: "the same center"
- [00:21] Caption: "the gap"
- [00:21] Caption: "is 4"
- [00:22] Caption: "all the way"
- [00:23] Caption: "The math"
- [00:23] Caption: "is just"
- [00:24] Caption: "a card radius"
- [00:25] Caption: "minus a padding"
- [00:26] Caption: "12"
- [00:26] Caption: "minus 4"
- [00:26] Diagram equation: 12 minus 4 equals 8
- [00:27] Caption: "is 8"
- [00:27] Caption: "And if"
- [00:28] Caption: "there is"
- [00:28] Caption: "a border"
- [00:29] Caption: "subtract that too"
- [00:29] Caption: "so 12"
- [00:30] Caption: "minus 1"
- [00:31] Caption: "minus 4"
- [00:31] Diagram equation: 12 minus 1 minus 4 equals 7
- [00:32] Caption: "is 7"
- [00:32] Caption: "With a lot"
- [00:33] Caption: "of padding"
- [00:33] Caption: "the math"
- [00:34] Caption: "goes to 0"
- [00:34] Diagram equation: 12 minus 1 minus 11 equals 0, Padding 11
- [00:34] Caption: "and the corners"
- [00:35] Caption: "go square"
- [00:36] Caption: "so never let"
- [00:36] Caption: "the button radius"
- [00:37] Caption: "drop below"
- [00:38] Caption: "half that"
- [00:38] Caption: "of the card"
- [00:38] Diagram equation: 12 divided by 2 equals 6
- [00:39] Caption: "This is called"
- [00:40] Caption: "concentric border radius"
- [00:41] Caption: "because"
- [00:41] Caption: "the corners share"
- [00:42] Caption: "the same center"
- [00:43] Caption: "Follow for"
- [00:43] Caption: "more design tips"

## Tip Reference

How the reel is shot: Creator speaks directly to camera in a black t-shirt in an indoor room, using hand gestures. Art cards appear at the bottom, then a zoomed corner diagram shows card radius, button radius, padding, border, and circle centers. The tone is educational and enthusiastic, aimed at designers.

### Tip 1: Button radius equals card radius minus padding
- **Timestamp:** 00:23
- **Spoken line:** "The math is just a card radius minus a padding."
- **Evidence:** High — Formula and numbers are spoken and shown as 12 minus 4 equals 8.
- **Actionability:** Auto-Apply — Objective formula with exact numbers shown.
- **Before:** Card radius 12 and button radius 12 with 4 pixels of padding, corner gap becomes almost 6, shown as 5.7.
- **After:** Card radius 12 and button radius 8, gap is 4 all the way around.
- **Creator's fix:** Shrink button radius until card and button corners share the same center.
- **Tags:** border radius, padding
- **If evidence is low:** Not applicable

### Tip 2: Subtract border width too
- **Timestamp:** 00:27
- **Spoken line:** "And if there is a border, subtract that too."
- **Evidence:** High — Formula and numbers are spoken and shown as 12 minus 1 minus 4 equals 7.
- **Actionability:** Auto-Apply — Objective formula with exact numbers shown.
- **Before:** Card radius 12, padding 4, border width 1, button radius 8, gap uneven.
- **After:** Card radius 12, padding 4, border width 1, button radius 7, gap even.
- **Creator's fix:** Subtract border width as well when a border is present.
- **Tags:** border radius, border width
- **If evidence is low:** Not applicable

### Tip 3: Never drop below half the card radius
- **Timestamp:** 00:36
- **Spoken line:** "So never let the button radius drop below half that of the card."
- **Evidence:** High — Floor rule and numbers are spoken and shown as 12 divided by 2 equals 6, and 12 minus 1 minus 11 equals 0.
- **Actionability:** Default + Confirm — Floor is clear, clamping needs confirmation when padding is large.
- **Before:** Card radius 12, border width 1, padding 11, button radius 0, corners go square.
- **After:** Button radius clamped to half the card radius, 6 in the demo, corners stay rounded.
- **Creator's fix:** Never let button radius drop below half the card radius.
- **Tags:** border radius, floor
- **If evidence is low:** Not applicable

## Copy-Paste Checklist

A standalone numbered list, one line per tip, usable without loading the skill.

1. Button radius equals card radius minus padding - use 12 minus 4 equals 8 in the demo.
2. Subtract border width too - use 12 minus 1 minus 4 equals 7 in the demo when a border is present.
3. Never drop below half the card radius - clamp to 12 divided by 2 equals 6 in the demo.

## Provenance Notes

- Exact CTA: "Follow for more design tips"
- [UNCLEAR]: None
- [INFERRED]: None
- [IMPLIED]: None
