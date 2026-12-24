# charles-scripting-voice
<!-- text-only -->

Writes the words you say on camera so you can film them without changing a line.

```bash
npx skills add LemonFace0309/charles-skills --skill charles-scripting-voice
```

Add `-g` to install it for every project, or copy this folder into `~/.claude/skills/` (Claude Code) or
`~/.agents/skills/` (Codex).

## Why AI scripts sound like AI

This skill comes from every line an AI wrote for me next to what I actually said on camera, about 1,700 lines, plus
every note I sent back. You'd expect my changes to make a script more casual. They don't.

When I change a line I make it more exact. I make it longer almost twice as often as I make it shorter. I put the
reason back in, say the proper term, and point at the thing on screen. What I take out is the clever stuff: the
slogans, the pictures, the neat little endings.

| AI draft | What I said |
| --- | --- |
| This sidebar has six, which is a lot for your eye to follow. | You can see here that this sidebar has 6, which makes it chaotic and ugly. |
| That space belongs to the list, not to a link. | The gap causes your cursor to blink while hovering between navigation items. |
| Put a real sky behind it. Now it belongs somewhere. | It's a flight tracker so let's add a sky background. Now it feels immersive. |
| HSL lies about lightness. | Our eyes perceive brightness differently, so HSL isn't optimal. |

## What it does

- Picks who you're being first. A fast list is robotic on purpose, a story isn't, and they need different sentences.
  There are nine kinds, each with its own recipe and whole scripts to read
- Explains the thing in full, then cuts whole parts to fit the time. It never squeezes a sentence
- Makes the changes I'd make while filming, before I film
- Asks five questions of every line: can they follow it, could they use it, would I defend it, would I say it, does it
  earn the next one

## Try it

```text
/charles-scripting-voice a 30 s script for these 10 font tips
/charles-scripting-voice this script sounds AI, rewrite it in my voice: script.md
```

## Make it yours

It's tuned to me. To make it sound like you, swap the three files in `references/` for your own: `scripts.md` (whole
scripts as you said them), `edits.md` (lines an AI wrote for you and what you said instead) and `lines.md` (your openers,
turns and sign-offs). Then swap the known-answer cases in `evals/` for reels of your own and test the change.

## Test a change

`evals/` holds reels of mine with known answers: a brief as the input, and what I actually said on camera, which only the
graders see. Run them before keeping a change to the skill:

```bash
node scripts/eval.mjs charles-scripting-voice outcomes
```

That's from a clone of this repo. `evals/README.md` has the command for anywhere else, where each case came from, and
the results so far. Never copy their lines into `references/`, or the test stops meaning anything.

## Pairs with

[charles-reel-plans](../charles-reel-plans/), which calls it for every script, and
[charles-claude-editing](../charles-claude-editing/).
