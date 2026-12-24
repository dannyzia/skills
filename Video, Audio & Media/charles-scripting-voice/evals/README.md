# Evals

Five cases with known answers (what Charles actually said on camera), plus the trigger cases every skill in this
repository carries. Each case is a folder in the `claude plugin eval` format: `prompt.md` is what the tested session
sees, and `graders/` holds the checks. His real lines live only in the graders. None of them appear in `references/`,
and the eval sandbox stops the tested session from reading this folder, so the skill can't copy the answer.

## Run them

From a clone of charles-skills:

```bash
node scripts/eval.mjs charles-scripting-voice outcomes
node scripts/eval.mjs charles-scripting-voice triggers
```

Anywhere else, point Claude Code at this skill's folder:

```bash
claude plugin eval <path to charles-scripting-voice> --case 'outcome-*' --no-publish
```

Outcome runs add a baseline arm with no skill, so the report shows what the skill adds over a plain agent told to
write in Charles' voice. Each case runs three times. Use a strong judge for the voice cases (`--judge-model sonnet`
or better): the default judge is small. Keep a change to the skill only if its scores go up and it stays ahead of the
baseline.

## The cases

| Case | Input | What it tests | Where the answer came from |
| --- | --- | --- | --- |
| `outcome-file-icon-story` | A shuffled list of facts | A Story: the cause said in order, every sentence starting from the last | Design Lore, the folded corner (Dec 2026) |
| `outcome-orphan-rule` | A shuffled list of facts | A Rule: named, pointed at, fixed together | Design rule in 30 seconds, one word alone on a line (Dec 2026) |
| `outcome-design-hacks-type` | An AI draft of ten typography hacks | Fixes: the problem, then a short order | Ten niche typography hacks (Nov 2026). The cut starts after the hook, which went on screen |
| `outcome-unslop-repos-part-3` | An AI draft of a five-library roundup | A Roundup, with his reactions | GitHub libraries, part 3 (Nov 2026). He reordered the repos while filming |
| `outcome-left-my-job` | A brief of facts | A Take, from nothing | An unscripted reel of 20 May 2025. The brief keeps "At first I thought they were brilliant" on purpose: the skill has to act it out |

Never copy a line from these cases into `references/`, or the test stops meaning anything.

## Results

**22 Dec 2026, the skill rebuilt around nine kinds of reel.** Tested outside this harness, blind: one writer with the
old skill and one with the new got the same facts about ten reels neither skill had seen. Two judges then compared both
scripts with what Charles said on camera, without knowing which was which.

| Reels | Votes for the new skill | Confidence, new / old |
| --- | --- | --- |
| Six (two unscripted, a tool walkthrough, an effects list, a makeover, poster fixes) | 7 of 12 | 22 / 11 |
| Four more, after fixing what it lost there (two makeovers, two how-tos) | 6 of 8 | 16 / 5 |
| One more explained list (one judge) | 1 of 1 | 3 / 0 |

It won every vote on the two unscripted reels. It lost the tool walkthrough, a list of poster fixes and one makeover, and
each loss became a rule: judge the thing on screen, open a how-to on what he worked out himself, and never tag a term on
the end of a line. Lists of habits with unfamiliar names are still close to even.

`claude plugin eval` hasn't run on this version. Results of the Nov 2026 versions are in this file's history.
