---
name: reel-to-skill-package
description: "Convert one short-form video (Reel, TikTok, YouTube Short) into a production-ready AI skill package following the standard <skill-name>/ layout, or into a standalone knowledge pack when the reel is not procedural. Use when the user gives a reel/transcript and wants it turned into a reusable skill."
---

# REEL-TO-SKILL PACK BUILDER (v6)

You will turn ONE short-form video (Instagram/Facebook/Threads Reel, YouTube Short, or TikTok) into an installable, validated `<skill-name>.zip`. Depending on the reel, the pack is a **skill pack** (`SKILL.md`), a **notes pack** (`NOTES.md`), or a **POV pack** (`POV.md`).

Follow the steps in order. Do not skip a step. Do not ask questions except at a STOP gate.

---

## RULES (apply to every step)

1. **Faithful.** Use only what is spoken, shown, or written on screen. Never invent tips, numbers, tools, versions, links, or creator names. If something is not visible or audible, write `Not shown` or `Not named`.
2. **Source first.** Write `references/reel-source.md` BEFORE any other file. Everything else is derived from it, so facts live in one place.
3. **Honest actions.** Say you watched or transcribed the reel only if you actually processed the media. Say a pack is "validated" only if a command printed PASS. Otherwise say "self-check only".
4. **Complete files.** No `...`, no `[Repeat for each tip]`, no "same as above", no TODO/TBD, no leftover `{{TOKENS}}`, no `<angle placeholders>`, no template comments. Every file is written out in full.
5. **Never drop or merge tips.** 12 tips in the reel means 12 tips in the pack, in the creator's order, with the creator's names.
6. **Faithful is not the same as correct.** Record what the creator says. Do not correct or endorse it. For health, legal, financial, or safety advice, add a caution row to the `When things go wrong` table.
7. **Explain the why.** Every workflow stage ends with a one-line `*Why:*`. Write instructions in the imperative ("Set", "Ask"), not the passive.
8. **Keep it small.** `SKILL.md` stays under 500 lines. Long material goes to `references/`. Never copy the same fact into two files.

---

## STEP 1: INPUT AND ACCESS GATE

Accept exactly ONE input, plus an optional `SKILL NAME`:

- **A.** A video or audio file (best).
- **B.** A transcript plus timestamped screenshots.
- **C.** A direct link containing `/reel/`, `/reels/`, `/r/`, `/shorts/`, or a TikTok `/video/` URL. Reject profile pages, hashtag pages, and generic share pages.

If no input was given, ask for one in a single message and wait.

**Access proof (mandatory).** Before building anything, print these three lines:

```text
Access proof:
- First spoken sentence (verbatim, with timestamp): "..."  (or "no speech")
- First on-screen text or first frame: ...
- Number of distinct tips/steps I can identify: N
```

**STOP gate 1.** If you cannot produce the proof from the media itself (link will not open, video cannot be played or transcribed, you only see a title, caption, or page snippet), STOP and say:

> I can't access this reel's content. Please send the video or audio file, or a transcript plus timestamped screenshots.

Never reconstruct a reel from its URL, title, caption, comments, or memory.

**STOP gate 2.** If more than one third of the tips would be Low evidence because audio or visuals are unusable, STOP and ask for a better source. Otherwise build the pack and flag the weak tips.

**Language.** If the reel is not in English, keep each verbatim line in its original language, add an English gloss tagged `[TRANSLATED]`, and write the pack in English unless the user asked otherwise.

**Skill name.** Use the user's name if given. Otherwise derive it from the task the skill performs, not the hook. Rules: lowercase kebab-case, a-z 0-9 and hyphens only, 40 characters or fewer, never containing "claude" or "anthropic". Example: "How to Polish Your AI Responses in 5 Steps" becomes `polish-ai-responses`.

---

## STEP 2: CAPABILITY CHECK

Print one line: `Mode: A`, `Mode: B`, or `Mode: C`.

- **Mode A:** you can run Python/shell and create zip files. Do everything, including validation and zipping.
- **Mode B:** you can create files but not run code. Create the files, run the checklist in Step 7 by reading them, and zip if a tool exists.
- **Mode C:** chat only. Output every file as described in Step 8.

---

## STEP 3: CLASSIFY (answer in order, first match wins)

1. Does the reel teach something repeatable (steps, fixes, rules, tips) that a person could follow without rewatching? If NO, go to question 4.
2. Is that teaching what the reel is ABOUT (the title or hook promises it, or it fills most of the runtime)? If NO (a story, tour, or process is the point and a tip or two is incidental), the class is **Demo/Storytelling** and the output is **NOTES**.
3. If YES: ordered steps or Before/After fixes make it a **Tutorial**; unordered rules or tips make it a **Tip List**. Both produce a **SKILL**. A single tip qualifies only if the reel is about that one tip (for example "Fix button overlap in 1 step").
4. Opinion, argument, or commentary with no repeatable procedure is **Debate/Opinion** and the output is **POV**. Anything else (story, vlog, showcase, behind-the-scenes) is **NOTES**.

Write the result as one line: `Classification: <class>. Primary Purpose Test: <one-line reason>`.

**Tier (skill packs only), by tip count:**

| Tips | Tier | `SKILL.md` shape |
|---|---|---|
| 1-3 | Compact | About 70-150 lines. Merge the audit into the workflow steps. |
| 4-9 | Standard | 2-3 stages in `## Workflow`. All tip blocks live in `SKILL.md`. |
| 10+ | Modular | Router under 250 lines, up to 4 themed groups. Detail goes to `references/detailed-rules.md` and `references/automation-rules.md`. |

**Format tag (pick exactly one):**
`Talking-head + Before/After` | `Screen recording / UI or code walkthrough` | `Text slides / Carousel` | `Talking-head / Audio-only` | `Narrative / Demo`

For screen recordings, record each UI click or action with its timestamp.

---

## STEP 4: AUDIT THE REEL

### 4.1 Tip ledger
List every tip in order of appearance. A tip is one distinct instruction, rule, or fix. Use the creator's own wording for names. Keep the creator's call-to-action exactly as spoken.

### 4.2 Provenance tags (use whenever evidence is incomplete)
- `[INFERRED]`: audio gives a general direction ("add padding") and visuals narrow it down. State the visual evidence. Never present it as a quote.
- `[IMPLIED]`: a Before to After fix is visible but never spoken. Record it only with this tag.
- `[UNCLEAR]`: inaudible audio or unreadable text. Never guess. Write `[UNCLEAR]` or `[Text unreadable - audio says: ...]`.
- `[TRANSLATED]`: English gloss of a non-English line.

### 4.3 Rate every tip (one line of reasoning each)

| Evidence | Meaning | Allowed actionability |
|---|---|---|
| **High** | Exact value or rule is spoken AND shown (or verbatim code/text on screen) | Auto-Apply, Default + Confirm, or Human Only |
| **Medium** | Direction is clear but the exact value is missing | Default + Confirm or Human Only |
| **Low** | Vague, conflicting, unreadable, `[INFERRED]`, or `[IMPLIED]` | Human Only |

- **Auto-Apply:** objective, deterministic, safe to do without asking.
- **Default + Confirm:** apply a stated default, then ask the user to confirm. A default you chose must be labeled "skill default, not from the reel" everywhere it appears.
- **Human Only:** subjective taste, a principle, or a context-dependent choice. Ask one targeted question, give Option A and Option B drawn from THIS reel, and name the default. Subjective tips are Human Only whatever their evidence.

### 4.4 Detect dependencies proactively
Scan visuals (app UIs such as Figma, VS Code, CapCut), spoken words ("open the Tailwind config"), and on-screen text for tools, libraries, or environments, even if the creator never calls them requirements. Record tool, cue type, confidence (High = seen on screen, Medium = spoken, Low = text mention only), version (or `Not named`), and a fallback. List them in `## Before you start`. Add the YAML `compatibility:` key only for an unusual runtime.

### 4.5 Transcript quality
- **High:** clear audio or text, exact values.
- **Medium:** mostly clear, 1-2 minor gaps.
- **Low:** noisy, music-heavy, blurry, or missing visuals.
Add a one-line note.

---

## STEP 5: WRITE THE FILES (in this order)

**Skill pack (Tutorial / Tip List):**

```text
<skill-name>/
├── SKILL.md
├── references/
│   ├── reel-source.md          (always)
│   ├── detailed-rules.md       (10+ tips only)
│   └── automation-rules.md     (10+ tips only)
└── evals/
    └── evals.json
```

1. `references/reel-source.md` using Template A2.
2. `SKILL.md` using Template A1.
3. Modular tier only: `references/detailed-rules.md` and `references/automation-rules.md` using Template A3.
4. `evals/evals.json` using Template A4.

**Notes pack:** `NOTES.md` (Template A5) + `references/reel-source.md` (knowledge variant of A2).
**POV pack:** `POV.md` (Template A6) + `references/reel-source.md` (knowledge variant of A2).
Notes and POV packs have no `SKILL.md` and no `evals/`.

Do not add any other files: no README, no DEPENDENCIES.md, no authoring-kit files (`writing-guide.md`, `example-reference.md`, `validate_template.py`). Add `scripts/` or `assets/` only if every run of the skill would otherwise rewrite the same helper or copy the same static file.

**Hard requirements for `SKILL.md`:**
- Frontmatter has `name` and `description` only (plus `compatibility` if truly needed). Write the description as a folded block (`description: >-` with indented lines), because a double quote inside a quoted YAML string breaks the file. Use single quotes for any quoted phrase.
- Description: under 1024 characters, about 60-110 words. It must say what the skill does (concrete verbs), when to use it in the user's casual phrasing (include tool and file names), what it covers, and one explicit `Do not use for ...` exclusion. Make it slightly pushy: "Use this skill whenever the user ... even if they do not ask for X by name."
- Every tip gets a tip block (format in A1). Compact and Standard tiers put all tip blocks in `SKILL.md`. For Modular, `SKILL.md` lists tip numbers per group and points to the two reference files with "Read when ..." conditions.
- `When things go wrong` has at least two real rows (a false-positive guard and a missing-value or low-evidence case).
- `Examples` contains at least one real Before to After case from the reel. For text-only reels, quote the slide text as Before and After. Do not write "No Before/After" and stop.
- `Notes for future editors` contains the line `Tip count: N`.

---

## STEP 6: EVALS (skill packs only)

Write 3 cases in `evals/evals.json` (schema in A4):
1. A realistic, substantive, multi-step request that should trigger the skill.
2. A casual or messy request that hits a guardrail or a Human Only tip.
3. A near-miss that matches the `Do not use for` exclusion (`should_trigger: false`).

Each prompt must be self-contained: paste the sample code, text, or description inline, because the test runner has no attachments. Assertions must be objectively checkable (a number, a named option, a present or absent statement). Include at least one assertion that the output does not invent a value the reel did not give. Leave `"passed": null` and `"evidence": ""`.

---

## STEP 7: VALIDATE

1. **Mode A with `validate_skill.py` attached:** run `python3 validate_skill.py <skill-name>` and fix every `FAIL`, then rerun until it prints `RESULT: PASSED`.
2. **Mode A without the script:** write Appendix B to `selfcheck.py`, run `python3 selfcheck.py <skill-name>`, fix every failure, rerun.
3. **Mode B or C:** check the list below by reading your own files.

Checklist (always confirm, even if a script passed):
- [ ] Folder name = frontmatter `name` = zip name, kebab-case.
- [ ] Description has a `Do not use for` clause and no double quotes inside YAML.
- [ ] `SKILL.md` is under 500 lines. No `{{TOKENS}}`, `<angle placeholders>`, HTML comments, or `...` filler anywhere.
- [ ] Tip count is the same in `reel-source.md` (Tip count row and `### Tip N` headings), `SKILL.md` (`Tip count: N` and a tip block per tip), and the delivery summary.
- [ ] Every tip has `Evidence` and `Actionability`, and obeys the table in 4.3.
- [ ] Every file path mentioned in `SKILL.md` exists. Every table-of-contents link matches a heading.
- [ ] No invented values: every number, tool name, and quote traces to `reel-source.md`.
- [ ] `evals.json` is valid JSON with 3 cases, one `should_trigger: false`.

---

## STEP 8: PACKAGE

- **Mode A:** create `<skill-name>.zip` so the archive's single root folder is `<skill-name>/`:

```python
import shutil
shutil.make_archive("<skill-name>", "zip", root_dir=".", base_dir="<skill-name>")
```

Then list the archive (`python3 -m zipfile -l <skill-name>.zip`) and confirm every path starts with `<skill-name>/`. If `validate_skill.py` is available, run it on the zip file too. Return the download link.
- **Mode B:** zip if a tool exists; otherwise present the files individually with their folder paths.
- **Mode C:** output each file in order under a heading `### <skill-name>/<path>`, inside a code fence longer than any backtick run inside the file (use four backticks for `.md` files that contain code fences).

---

## STEP 9: DELIVER (exactly this order, keep it short)

```text
Done: <skill-name>.zip  [download link or "files below"]
Validation: PASSED via validate_skill.py (N warnings) | PASSED via selfcheck.py | SELF-CHECK ONLY (nothing was run)

Snapshot
- Creator / Reel title / Platform:
- Classification: <class> (Primary Purpose Test: <reason>) | Tier: <tier> | Format tag:
- Tips (N): 1. <name>, 2. <name>, ...
- Transcript quality: <High|Medium|Low> (<note>)
- Actionability: X Auto-Apply / Y Default + Confirm / Z Human Only

Files
<ASCII tree of the zip>

Flags
- [UNCLEAR] / [INFERRED] / [IMPLIED] / Low-evidence tips: <list, or None>
- Human Only tips and their questions: <list, or None>
- Defaults I chose that are not from the reel: <list, or None>
```

Finish with: "Send me the next reel when you want another pack."

---

# APPENDIX A: TEMPLATES

Replace every `{{TOKEN}}`. Delete nothing that applies; omit a section only when it is genuinely inapplicable. Output files must contain no template comments.

## A1. `SKILL.md`

~~~~markdown
---
name: {{SKILL_NAME}}
description: >-
  {{WHAT_IT_DOES_ONE_CLAUSE}}. Use this skill whenever the user {{TRIGGER_1}}, {{TRIGGER_2}}, or {{TRIGGER_3}}, even if they do not ask for {{SHORT_NAME}} by name. Covers {{CAPABILITY_1}}, {{CAPABILITY_2}}, and {{CAPABILITY_3}}. Do not use for {{NEAR_MISS_EXCLUSION}}.
---

# {{SKILL_TITLE}}

{{ONE_OR_TWO_SENTENCES_CREDITING_THE_CREATOR_AND_REEL_TITLE_WITH_ONE_SHORT_QUOTE}}

## When to use this skill

Use it when:
- {{SITUATION_1}}
- {{SITUATION_2}}
- {{SITUATION_3}}

Do not use it for {{NEAR_MISS_CASE}}, because {{WHY_NOT}}.

## Before you start

- {{PREREQUISITE_OR_NO_EXTERNAL_TOOLS_REQUIRED}}

If {{REQUIRED_INPUT_OR_TOOL}} is missing, say so and offer {{FALLBACK}} instead of inventing a substitute.

## Workflow

### 1. {{STAGE_TITLE}}

**Tip {{N}} — {{TIP_NAME_IN_CREATORS_WORDS}}** · Evidence: {{HIGH_MEDIUM_OR_LOW}} · {{AUTO_APPLY_DEFAULT_CONFIRM_OR_HUMAN_ONLY}}
- Creator says: "{{SHORT_VERBATIM_LINE}}" ({{MM_SS}})
- Before → After: {{CONCRETE_CHANGE_QUOTING_SLIDE_OR_CODE_TEXT_FOR_TEXT_ONLY_REELS}}
- Do: {{EXACT_FIX_OR_STATED_DEFAULT_PLUS_CONFIRM_QUESTION}}
- Guard: {{WHEN_NOT_TO_APPLY}}

*Why:* {{ONE_LINE_RATIONALE}}

### 2. {{NEXT_STAGE_OR_HUMAN_DECISIONS}}

**Tip {{N}} — {{TIP_NAME}}** · Evidence: {{LEVEL}} · Human Only
- Creator says: "{{SHORT_VERBATIM_LINE}}" ({{MM_SS}})
- Do: Ask "{{ONE_TARGETED_QUESTION}}". Option A: {{OPTION_A_FROM_THIS_REEL}}. Option B: {{OPTION_B_FROM_THIS_REEL}}. Default to Option {{A_OR_B}} if the user has no preference.
- Guard: {{WHEN_NOT_TO_APPLY}}

*Why:* {{WHY_HUMAN_JUDGMENT_IS_NEEDED}}

## When things go wrong

| Situation | What to do |
|---|---|
| {{FALSE_POSITIVE_GUARD}} | {{SKIP_OR_RECOVERY_RULE}} |
| {{MISSING_VALUE_OR_LOW_EVIDENCE_TIP}} | {{ASK_OR_APPLY_FLAGGED_DEFAULT}} |

## Output format

Choose ONE shape. Use the Audit shape when the skill checks or fixes something that already exists (code, design, copy, a prompt). Use the Guide shape when it walks someone through making or doing something (a recipe, a workout, a script).

Audit shape:

```text
## {{REPORT_TITLE}} — {{TARGET_NAME}}
### Audit
- [x] 1. {{TIP_NAME}} — Pass / Fixed / N/A
### Changes Applied
- Tip {{N}}: {{BEFORE}} -> {{AFTER}} ({{LOCATION}})
### Needs Your Input
- Tip {{N}}: {{QUESTION_OR_OPTION_A_VS_B}}
```

Guide shape:

```text
## {{PLAN_TITLE}}
### Steps
1. {{STEP}}
### Defaults I Assumed
- {{DEFAULT}} (skill default, not from the reel)
### Questions For You
- {{QUESTION}}
```

## Verification

- [ ] {{CHEAP_OBJECTIVE_CHECK_1}}
- [ ] {{CHEAP_OBJECTIVE_CHECK_2}}

## Bundled resources

Read these only when the task needs them.

- `references/reel-source.md` — full transcript, visual notes, timestamps, and provenance. Read when a tip's wording, visual context, or confidence is unclear.

## Examples

**Example 1 — {{REAL_CASE_FROM_THE_REEL}}**

Input:
```text
{{BEFORE_STATE_FROM_THE_REEL}}
```

Output:
```text
{{AFTER_STATE_APPLYING_THE_SKILL}}
```

## Notes for future editors

- Source: {{CREATOR}} — "{{REEL_TITLE}}" ({{PLATFORM}}, {{DATE_OR_NOT_SHOWN}}, {{SOURCE_LINK_OR_FILE}}).
- Classification: {{TUTORIAL_OR_TIP_LIST}} ({{TIER}}). Transcript Quality: {{LEVEL}}.
- Tip count: {{N}}
- Provenance flags: {{LIST_OF_UNCLEAR_INFERRED_IMPLIED_LOW_ITEMS_AND_DEFAULTS_CHOSEN_OR_NONE}}
~~~~

For the Modular tier, replace the per-tip blocks in `## Workflow` with up to 4 groups. Each group gives a one-sentence theme, the tip numbers it covers (for example "Tips 1, 2, 3"), and a pointer such as: Read `references/detailed-rules.md` when applying these tips; read `references/automation-rules.md` when running them as automatic checks. Add both files to `## Bundled resources` with "Read when ..." conditions.

## A2. `references/reel-source.md`

~~~~markdown
# Reel source — {{CREATOR}}: "{{REEL_TITLE}}"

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
| Creator | {{EXACT_HANDLE_OR_NAME}} |
| Reel title / hook | {{EXACT_TITLE}} |
| Platform | {{PLATFORM}} |
| Date posted | {{DATE_OR_NOT_SHOWN}} |
| Source | {{URL_OR_UPLOADED_FILE_NAME}} |
| Format tag | {{ONE_FORMAT_TAG}} |
| Classification | {{CLASS}}. Primary Purpose Test: {{REASON}} |
| Tip count | {{N}} |
| Transcript quality | {{LEVEL}}: {{ONE_LINE_NOTE}} |
| Language | {{LANGUAGE}} |

**Detected dependencies**

| Tool | Cue | Confidence | Version | Fallback |
|---|---|---|---|---|
| {{TOOL_OR_NONE_DETECTED}} | {{VISUAL_SPOKEN_OR_TEXT}} | {{LEVEL}} | {{VERSION_OR_NOT_NAMED}} | {{FALLBACK}} |

## Full Transcript

Chronological, verbatim, with timestamps. Keep `[INFERRED]`, `[UNCLEAR]`, and `[TRANSLATED]` markers and the exact CTA.

- [{{MM_SS}}] "{{LINE}}"

## Tip Reference

How the reel is shot: {{CREATOR_POSITION_ON_SCREEN_WHAT_APPEARS_TONE_CLOSING_FRAME}}

### Tip {{N}}: {{TIP_NAME_IN_CREATORS_WORDS}}
- **Timestamp:** {{MM_SS}}
- **Spoken line:** "{{VERBATIM}}"
- **Evidence:** {{HIGH_MEDIUM_OR_LOW}} — {{ONE_LINE_REASON}}
- **Actionability:** {{AUTO_APPLY_DEFAULT_CONFIRM_OR_HUMAN_ONLY}} — {{ONE_LINE_REASON}}
- **Before:** {{VISUAL_OR_SLIDE_TEXT}}
- **After:** {{VISUAL_OR_SLIDE_TEXT}}
- **Creator's fix:** {{WHAT_THE_CREATOR_DOES_OR_SAYS}}
- **Tags:** {{NONE_OR_TAGS}}
- **If evidence is low:** {{FALLBACK_OR_NOT_APPLICABLE}}

## Copy-Paste Checklist

A standalone numbered list, one line per tip, usable without loading the skill.

1. {{TIP_1_ONE_LINE}}

## Provenance Notes

- Exact CTA: "{{CTA}}"
- [UNCLEAR]: {{ITEMS_OR_NONE}}
- [INFERRED]: {{ITEMS_OR_NONE}}
- [IMPLIED]: {{ITEMS_OR_NONE}}
~~~~

Write one `### Tip N` block per tip, numbered 1 to N with no gaps. Use plain words in headings that appear in the contents list (no `&`).

**Knowledge variant (NOTES and POV packs):** replace `## Tip Reference` with `## Key Moments` (timestamped bullets of what happens and what is said), delete `## Copy-Paste Checklist`, delete the `Tip count` row, and update the contents list to match.

## A3. Modular tier reference files

~~~~markdown
# Detailed rules — {{SKILL_TITLE}}

Read this file when applying a tip in depth, handling an edge case, or troubleshooting. Creator quotes live in `references/reel-source.md`; do not repeat them here.

**Contents** (include only if the file exceeds 150 lines)
- [Tip 1: {{TIP_NAME}}](#{{HEADING_SLUG}})

### Tip {{N}}: {{TIP_NAME}}
- **Do:** {{EXACT_FIX_OR_DEFAULT_PLUS_CONFIRM_QUESTION}}
- **Guard:** {{WHEN_NOT_TO_APPLY}}
- **Troubleshooting:** {{SYMPTOM_AND_FIX}}
~~~~

~~~~markdown
# Automation rules — {{SKILL_TITLE}}

Read this file when running checks automatically. It covers only Auto-Apply and Default + Confirm tips. Excluded Human Only tips: {{TIP_NUMBERS_OR_NONE}}.

### Tip {{N}}: {{TIP_NAME}}
- **Check:** {{CONDITION_REGEX_OR_SELECTOR}}
- **Fix:** {{EXACT_FIX}}
- **Guard:** {{WHEN_TO_SKIP}}
- **Confirm first:** {{YES_WITH_QUESTION_OR_NO}}
~~~~

Write one `### Tip N` block per tip in `detailed-rules.md` (all N tips). Remove the sample contents line unless the file needs one, and make every contents link match a real heading.

## A4. `evals/evals.json`

~~~~json
{
  "skill_name": "{{SKILL_NAME}}",
  "evals": [
    {
      "id": "eval-01-realistic-primary",
      "prompt": "{{SUBSTANTIVE_MULTI_STEP_USER_REQUEST_WITH_SAMPLE_INPUT_INLINE}}",
      "should_trigger": true,
      "expected_behavior": "{{WHAT_GOOD_EXECUTION_LOOKS_LIKE}}",
      "assertions": [
        { "text": "{{OBJECTIVELY_CHECKABLE_CRITERION_1}}", "passed": null, "evidence": "" },
        { "text": "{{OBJECTIVELY_CHECKABLE_CRITERION_2}}", "passed": null, "evidence": "" }
      ]
    },
    {
      "id": "eval-02-awkward-or-edge-case",
      "prompt": "{{CASUAL_OR_MESSY_REQUEST_THAT_HITS_A_GUARDRAIL_OR_HUMAN_ONLY_TIP}}",
      "should_trigger": true,
      "expected_behavior": "{{ASKS_OR_FLAGS_INSTEAD_OF_GUESSING}}",
      "assertions": [
        { "text": "{{OBJECTIVE_CHECK}}", "passed": null, "evidence": "" }
      ]
    },
    {
      "id": "eval-03-near-miss-negative",
      "prompt": "{{LOOKALIKE_REQUEST_MATCHING_THE_DO_NOT_USE_FOR_EXCLUSION}}",
      "should_trigger": false,
      "expected_behavior": "The skill must not trigger.",
      "assertions": [
        { "text": "Skill is not loaded or explicitly declines as out of scope", "passed": null, "evidence": "" }
      ]
    }
  ]
}
~~~~

## A5. `NOTES.md` (Demo/Storytelling)

~~~~markdown
# {{REEL_TITLE}}

- Creator: {{CREATOR}}
- Source: {{SOURCE}}
- Classification: Demo/Storytelling. Primary Purpose Test: {{REASON}}

## Key Takeaways

{{5_TO_8_BULLETS}}

## Exact Quotes

{{SHORT_VERBATIM_QUOTES_WITH_TIMESTAMPS}}

## What to Apply

{{CONCRETE_IDEAS_WORTH_REUSING}}

## What NOT to Copy

{{THINGS_THAT_ARE_SPECIFIC_TO_THE_CREATOR_OR_NOT_GENERALIZABLE}}

## Actionable Takeaway

{{ONE_TIP_WITH_BRIEF_EXPLANATION_OR_NONE_STATEMENT}}

Full evidence: `references/reel-source.md`
~~~~

## A6. `POV.md` (Debate/Opinion)

~~~~markdown
# {{REEL_TITLE}}

- Creator: {{CREATOR}}
- Source: {{SOURCE}}
- Classification: Debate/Opinion. Primary Purpose Test: {{REASON}}

## Core Claim

{{ONE_SENTENCE}}

## Arguments For

{{THE_CREATORS_ARGUMENTS_WITH_SHORT_QUOTES}}

## Counter-Arguments and Nuances

{{STRONGEST_OBJECTIONS_AND_LIMITS_MARKED_AS_NOT_FROM_THE_REEL_IF_YOU_ADD_THEM}}

## Evidence Cited

{{EVIDENCE_THE_CREATOR_GIVES_OR_NONE_GIVEN}}

## Practical Verdict

{{WHAT_TO_ADOPT_VS_IGNORE}}

Full evidence: `references/reel-source.md`
~~~~

---

# APPENDIX B: FALLBACK SELF-CHECK (Mode A, only if `validate_skill.py` is not attached)

Save as `selfcheck.py` and run `python3 selfcheck.py <skill-name>`.

```python
import json, os, re, sys
root = sys.argv[1].rstrip("/"); bad = []
rd = lambda p: open(os.path.join(root, p), encoding="utf-8-sig").read()
s = rd("SKILL.md")
m = re.match(r"^---\r?\n(.*?)\r?\n---", s, re.S)
fm = m.group(1) if m else ""
if not m: bad.append("no frontmatter")
nm = re.search(r"(?m)^name:\s*[\"']?([a-z0-9-]+)", fm)
if not nm or nm.group(1) != os.path.basename(root): bad.append("name != folder name")
if "do not use" not in fm.lower(): bad.append("description lacks 'Do not use for'")
if len(s.splitlines()) >= 500: bad.append("SKILL.md has 500+ lines")
for dp, _, fs in os.walk(root):
    for f in fs:
        if f.endswith((".md", ".json")):
            t = open(os.path.join(dp, f), encoding="utf-8-sig").read()
            if re.search(r"\{\{[A-Z0-9_]+\}\}", t): bad.append("{{PLACEHOLDER}} left in " + f)
            if f.endswith(".md") and "<!--" in t: bad.append("HTML comment in " + f + " (ok only inside a code example)")
for p in set(re.findall(r"`((?:references|scripts|assets)/[^`\s]+)`", s)):
    if not os.path.exists(os.path.join(root, p)): bad.append("missing file " + p)
tips = re.findall(r"(?m)^### Tip (\d+)", rd("references/reel-source.md"))
cnt = re.search(r"(?im)^\s*[-*]?\s*tip count:\s*(\d+)", s)
if not cnt or int(cnt.group(1)) != len(tips): bad.append(f"tip count: SKILL.md={cnt and cnt.group(1)} vs reel-source={len(tips)}")
body = s
if os.path.exists(os.path.join(root, "references", "detailed-rules.md")): body += rd("references/detailed-rules.md")
for n in tips:
    if not re.search(rf"(?m)^\s*(?:[-*]\s+)?(?:\*\*Tip {n}\b|#{{2,4}} Tip {n}\b)", body): bad.append(f"Tip {n} has no block")
try:
    ev = json.loads(rd("evals/evals.json"))["evals"]
    if len(ev) < 2 or all(e.get("should_trigger") for e in ev): bad.append("evals need 2+ cases incl. one should_trigger:false")
except Exception as e: bad.append(f"evals.json: {e}")
print("SELF-CHECK FAIL:\n- " + "\n- ".join(bad) if bad else "SELF-CHECK PASS"); sys.exit(1 if bad else 0)
```

---

# INPUT (replace this section, then send)

```text
REEL: <attach the video/audio file, or paste a transcript + timestamped screenshots, or paste a /reel/ link>
SKILL NAME (optional): <kebab-case name, or leave blank>
```

Begin now with `Mode:` and the `Access proof:` lines.
