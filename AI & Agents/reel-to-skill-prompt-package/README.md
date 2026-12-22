# Reel-to-Skill Prompt Package

One complete package for converting any short-form video (Instagram/Facebook/Threads Reel, YouTube Short, or TikTok) into a standard, validated AI skill pack (`<skill-name>/`)—or a standalone `NOTES.md` / `POV.md` knowledge pack when the reel is narrative or opinion-based.

## Package Contents

```text
reel-to-skill-prompt-package/
├── PROMPT.md                  # Self-contained prompt (works in any chat UI or AI IDE/CLI)
├── scripts/
│   └── validate_skill.py      # Deterministic validator for any generated pack
└── README.md                  # This quick-start guide
```

## How to Use

### 1. Generate a Skill Pack
1. Copy the contents of `PROMPT.md` into your AI chat, IDE agent, or CLI agent.
2. Provide **one** input below it:
   - The downloaded reel video/audio file *(most reliable)*, OR
   - A transcript + timestamped screenshots/slides, OR
   - A direct `/reel/` or `/r/` link *(only if your AI environment can access and play it)*.
3. Optionally specify a `SKILL NAME` (kebab-case).

### 2. Validate the Generated Pack
Run the validator against the generated folder before installing it into your skills directory:

```bash
python3 scripts/validate_skill.py path/to/<skill-name>
```

The script verifies:
- Valid YAML frontmatter (`name`, `description`), kebab-case folder match, and negative scope exclusion
- `SKILL.md` line budget (`< 500` lines)
- Zero leftover `{{PLACEHOLDER}}` tokens, template notes, or starter-kit scaffold files
- Every file pointer in `SKILL.md` exists on disk (and flags unreferenced files in `references/`)
- Every Markdown TOC/internal anchor link resolves to a real heading
- `evals/evals.json` parses cleanly with at least 2 test cases and objective assertions
- Clean support for non-skill `NOTES.md` and `POV.md` packs

### 3. Install & Test
1. Copy the validated `<skill-name>/` folder into your workspace skills directory (e.g., `/workspace/.skills/<skill-name>/`).
2. Run the prompts inside `evals/evals.json` with and without the skill loaded to verify real improvement over baseline.
