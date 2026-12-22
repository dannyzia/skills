# Evals

Run them from the repository root, in a terminal signed in to Claude Code:

```bash
node scripts/eval.mjs charles-cinematic-grade --with-drops            # the trigger cases
node scripts/eval.mjs charles-cinematic-grade outcomes --with-drops   # the overcast photo, against a run without the skill
```

- `trigger-film-still`, `trigger-prism-rainbow`: people asking for a film look on their photo in their own words.
- `no-trigger-glass-tile`: a glass tile with rainbow edges on a landing page's hero, which is a web page, not a photo.
- `outcome-overcast`: an evenly lit photo with nothing bright in it. What a good answer does is in its `graders/`,
  never in the prompt or the skill.

Not run yet: written on 15 Dec 2026 with the skill.
