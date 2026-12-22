---
name: reel-to-skill-package
description: "Convert one short-form video (Reel, TikTok, YouTube Short) into a production-ready AI skill package following the standard <skill-name>/ layout, or into a standalone knowledge pack when the reel is not procedural. Use when the user gives a reel/transcript and wants it turned into a reusable skill."
---

# REEL-TO-SKILL PACK CONVERTER

## Goal
Convert ONE short-form video (Instagram/Facebook/Threads Reel, YouTube Short, or TikTok) into a production-ready AI skill package following the standard `<skill-name>/` layout—or into a standalone knowledge pack (`NOTES.md` / `POV.md`) when the reel is not procedural.

Follow four operating principles throughout:
1. **Faithful:** Extract only what is spoken or visually demonstrated. Never invent tips, thresholds, or exact values.
2. **Progressive disclosure:** Keep `SKILL.md` concise (<500 lines), imperative, and focused on routing and execution. Move transcripts, long breakdowns, and per-domain details into `references/` with explicit *"Read when..."* conditions, and never duplicate the same facts across files.
3. **Explain the why:** Pair workflow steps with brief rationales so an agent executing the skill can adapt sensibly when real-world inputs diverge from the happy path.
4. **Honest about uncertainty:** Explicitly tag unclear audio, unreadable text, inferred fixes, and subjective advice instead of disguising guesses as facts.

---

## Input & Access Rule
Accept **ONE** of the following (plus an optional `SKILL NAME`; if omitted, derive a `kebab-case` slug from the reel title):
1. **Video or audio file** (preferred for accuracy), OR
2. **Transcript + timestamped screenshots / slide images**, OR
3. **Direct reel URL** containing `/reel/` or `/r/` (reject profile links or generic share pages).

**Access fallback:** If given a URL that you cannot open, watch, or transcribe directly, **stop immediately**. Do not reconstruct content from the URL slug, page snippet, or guesswork. Ask the user for the downloaded video/audio, a pasted transcript, or timestamped screenshots.

---

## Step 0: Classify First (Primary Purpose Test)
Before creating any file, classify the reel into **ONE** category based on intent rather than raw tip counts:

1. **Title/Hook check:** Does the title or opening hook promise actionable steps or fixes (e.g., *"How to Fix X in 3 Steps"*, *"Stop Doing Y"*)? -> Lean **Tutorial** or **Tip List**.
2. **Focus check:** Are concrete steps or Before/After fixes the main body of the reel (even after a brief story intro)?
   - Sequential workflow or Before/After fixes -> **Tutorial** (`SKILL.md`).
   - Unordered actionable tips without Before/After -> **Tip List** (`SKILL.md`).
3. **Tip centrality check (single-tip and hybrid reels):** Ask: *"Is this reel ABOUT the tip(s)?"*
   - **Yes** (e.g., *"Fix button overlap in 1 step"*) -> **Tutorial** or **Tip List** (`SKILL.md`).
   - **No** (story or behind-the-scenes process is the core; 1–2 tips appear incidentally) -> **Demo/Storytelling** (`NOTES.md` with an *Actionable Takeaway* section; **no `SKILL.md`**).
4. **Argument check:** Is the reel primarily opinion, debate, or commentary without a repeatable procedure? -> **Debate/Opinion** (`POV.md`; **no `SKILL.md`**).

---

## Step 1: Extract & Audit Source Material
Audit the source material completely before writing any files:

### 1. Metadata & Format Tag
Capture: **Creator** (exact handle/name), **Reel Title / Hook**, **Platform**, **Date Posted** (or `"Not shown"`), and **Source** (URL or uploaded media).

Assign **ONE** Format Tag:
- `Talking-head + Before/After`
- `Screen recording / UI walkthrough` *(record exact UI clicks/actions with timestamps)*
- `Text slides / Carousel`
- `Talking-head / Audio-only`
- `Narrative / Demo`

### 2. Transcript Quality & Provenance Tags
Rate **Transcript Quality** as `High` (clear audio/text, exact values), `Medium` (mostly clear, 1–2 minor gaps), or `Low` (noisy, music-heavy, blurry text, or missing visuals) with a 1-line note.

Apply these tags whenever evidence is incomplete—never omit or compress tips (if the reel has 12 tips, extract all 12 and preserve original tip names and CTAs):
- `[INFERRED]` — Audio gives a general direction (*"add padding"*) and visuals narrow it down (e.g., left/right only). State the visual evidence; never present as a verbatim quote.
- `[IMPLIED]` — A visual Before -> After fix happens without being spoken. Record it only with this tag and mark Evidence as `Low`.
- `[UNCLEAR]` — Inaudible audio or blurry/unreadable OCR text. Never guess text; write `"[Text unreadable - audio says: ...]"` or `"[UNCLEAR]"`.

### 3. Rate Every Tip (Evidence × Actionability)
Assign both labels to every tip with a 1-line reason:

| Dimension | Levels |
|---|---|
| **Evidence** | **High:** Exact value/rule spoken AND visually confirmed (or unambiguous verbatim code/text).<br>**Medium:** Direction confirmed by audio or visual, but exact value/threshold is missing.<br>**Low:** Vague, conflicting visuals, blurry OCR, `[INFERRED]`, or `[IMPLIED]`. |
| **Actionability** | **Auto-Apply:** Objective, deterministic fix safe for an AI to execute autonomously.<br>**Default + Confirm:** Clear direction without an exact value; AI applies a stated default and asks the user to confirm.<br>**Human Only:** Principle, subjective taste (*"make it pop"*), or context-dependent decision requiring user input before editing. |

### 4. Proactive Dependency Detection
Scan **visuals** (app UIs such as Figma, VS Code, CapCut), **audio** (*"open Tailwind config"*), and **on-screen text** for tools, libraries, or environments—even if never explicitly called a requirement. Record each cue's confidence (`High` visual UI, `Medium` spoken, `Low` text mention), version (or `"Not named"`), and fallback alternative in `references/reel-source.md`. Surface prerequisites in `SKILL.md` under `## Before you start` (and in YAML `compatibility:` only if an unusual runtime/tool is required).

---

## Step 2: Build the Output Package

### Package Layout (Tutorial / Tip List)
Generate a clean, ready-to-install skill directory—never copy authoring-kit scaffolding (`writing-guide.md`, `example-reference.md`, `validate_template.py`, or `{{PLACEHOLDER}}` tokens) into the output:

```text
<skill-name>/
├── SKILL.md                      # Frontmatter + executable workflow (<500 lines)
├── references/
│   ├── reel-source.md            # Always: transcript, visual audit, provenance, copy-paste checklist
│   ├── detailed-rules.md         # Only for 10+ tips: full tip-by-tip reference & troubleshooting
│   └── automation-rules.md       # Only for 10+ tips: machine-executable checks/fixes/guards
├── evals/
│   └── evals.json                # 2-3 realistic test prompts + objective grading assertions
├── scripts/                      # Optional: ONLY if every run would rewrite the same helper script
└── assets/                       # Optional: ONLY if static files are copied into outputs
```

**Scale `SKILL.md` cleanly by tip count (always <500 lines):**
- **1–3 tips (Compact):** Keep `SKILL.md` lean (~70–150 lines). Merge auditing into the numbered workflow steps; delete any section that adds no value.
- **4–9 tips (Standard):** Group tips into 2–3 logical stages inside `## Workflow`. Keep raw transcript and frame notes in `references/reel-source.md`.
- **10+ tips (Modular):** Make `SKILL.md` a concise workflow router (<250 lines) organized into up to 4 themed groups. Point each group to `references/detailed-rules.md` (full breakdown + troubleshooting) and `references/automation-rules.md` (`Auto-Apply` and `Default + Confirm` rules only, listing excluded `Human Only` tip numbers). Include a `**Contents**` table of contents with matching `#heading-slug` links in any reference file over ~150 lines.

### Package Layout (Non-Skill Reels)
- **Demo/Storytelling:** Output `<slug>/NOTES.md` + `<slug>/references/reel-source.md` (no `SKILL.md`, no `evals/`).
- **Debate/Opinion:** Output `<slug>/POV.md` + `<slug>/references/reel-source.md` (no `SKILL.md`, no `evals/`).

---

## Step 3: File Specifications

### 1. `SKILL.md` (Tutorial / Tip List only)
Use this exact structure. Replace all bracketed placeholders; omit optional sections only when genuinely inapplicable; write in imperative voice.

```markdown
---
name: "<skill-name>"
description: "<One clause with concrete verbs stating what this skill does>. Use this skill whenever the user <trigger 1 in natural/casual phrasing>, <trigger 2>, or <trigger 3>, even if they do not ask for <short name> by name. Covers <capability 1>, <capability 2>, and <capability 3>. Do not use for <specific near-miss exclusion>."
# compatibility: "<Only include if unusual tools/runtimes are required>"
---

# <Skill Title>

<1-2 sentences explaining what this skill makes possible, attributing Creator Name and Reel Title with one short direct quote.>

## When to use this skill

Use it when:
- <Concrete user situation 1>
- <Concrete user situation 2>
- <Concrete user situation 3>

Do not use it for <near-miss case>, because <why it fails or belongs elsewhere>.

## Before you start

- <Proactively detected prerequisite or input requirement (or "No external tools required.")>

If <required input or tool is missing>, say so and offer <concrete fallback> instead of inventing a substitute.

## Workflow

### 1. <Stage or Tip Title>

<Imperative instructions. For 1-9 tips, include each tip's exact spoken/slide wording, Evidence + Actionability tags, Before -> After details (quote slide text for text-only reels), and exact fix or stated default + confirmation question. For 10+ tips, summarize the theme, list tip numbers, and tell the model when to read `references/detailed-rules.md` or `references/automation-rules.md`.>

*Why:* <One-line rationale explaining the underlying principle so the agent handles edge cases well.>

### 2. <Next Stage or Human-in-the-Loop Decisions>

<For any `Human Only` tip (subjective taste or context-dependent): ask one targeted question, propose concrete Option A vs. Option B adapted to this reel, and state the default if the user has no preference. Omit if all tips are automatable.>

*Why:* <Why human judgment is required here rather than guessing.>

## When things go wrong

| Situation | What to do |
|---|---|
| <Real false-positive guard, e.g., icon-only button or text over gradient> | <Concrete skip/recovery rule> |
| <Missing value or low-evidence tip from reel> | <Ask user or apply safe default and flag it> |

## Output format

Return results using this exact structure:

```text
## <Report Title> — <Target Name>
### Audit
- [x] 1. <Tip 1> — Pass / Fixed / N/A
### Changes Applied
- Tip <N>: <Before> -> <After> (<Location>)
### Needs Human Input (if any)
- Tip <N>: <Question or Option A / Option B>
```

## Verification

- [ ] <Cheap, objective pass/fail check 1>
- [ ] <Cheap, objective pass/fail check 2>

## Bundled resources

Read these only when the task needs them to avoid wasting context:

- `references/reel-source.md` — full reconstructed transcript, timestamps, visual notes, and provenance audit. Read when a tip's wording, visual context, or confidence is unclear.
<!-- For 10+ tips, also list `references/detailed-rules.md` and `references/automation-rules.md` with explicit "Read when..." conditions. List `scripts/...` or `assets/...` only if created. -->

## Examples

**Example 1 — <Real Before/After case from the reel>**

Input:
```text
<Concrete Before state from the reel>
```

Output:
```text
<Concrete After state applying the skill>
```

## Notes for future editors

- Source: <Creator> — "<Reel Title>" (<Platform>, <Date or Not shown>, <Source link/file>).
- Classification: <Tutorial | Tip List> (<Compact | Standard | Modular>, <N> tips). Transcript Quality: <High | Medium | Low>.
- Provenance flags: <List any [UNCLEAR], [INFERRED], [IMPLIED], or Low-evidence tips and why defaults were chosen, or "None.">
```

**Frontmatter description discipline:** The `description` is the only text visible before the skill triggers. Target ~60–110 words. Make it slightly pushy so it does not under-trigger, name realistic user phrasings (including casual words or file/tool names), avoid vague standalone nouns (*"documents"*, *"code"*), and always include one explicit `"Do not use for ..."` clause.

### 2. `references/reel-source.md` (Always required)
Start with a 1-line read condition (*"Read this file when you need exact creator wording, visual Before/After descriptions, timestamps, or provenance evidence."*), followed by a `**Contents**` TOC whose anchor links match headings verbatim, and these sections:
- **Source Metadata:** Table with Creator, Reel Title, Date Posted, Platform, Source, Format Tag, Classification + Primary Purpose Test result, Transcript Quality + notes, and Detected Dependencies (tool, cue type & confidence, version, fallback).
- **Full Transcript (Reconstructed):** Chronological verbatim lines preserving `[INFERRED]` / `[UNCLEAR]` markers and exact CTA.
- **Visual & Tip-by-Tip Reference:** How the reel is shot + every tip with Spoken Line, Evidence + Actionability, Before visual/slide text, After visual/slide text, Exact Fix, and Fallback if Low evidence.
- **Copy-Paste Prompt:** Standalone numbered checklist for quick reuse without loading the skill.
- **Provenance Notes:** Exact CTA and explicit inventory of `[UNCLEAR]`, `[INFERRED]`, and `[IMPLIED]` items (or `"None"`).

### 3. `evals/evals.json` (Tutorial / Tip List only)
Generate 2–3 realistic, substantive test cases (avoid trivial 3-word requests; include 1 casual/awkward phrasing and 1 near-miss negative case where `should_trigger` is `false`). Use this exact JSON schema:

```json
{
  "skill_name": "<skill-name>",
  "evals": [
    {
      "id": "eval-01-realistic-primary",
      "prompt": "<Substantive multi-step user prompt in realistic phrasing>",
      "should_trigger": true,
      "expected_behavior": "<What good execution looks like>",
      "assertions": [
        { "text": "<Objectively checkable pass/fail criterion 1>", "passed": null, "evidence": "" },
        { "text": "<Objectively checkable pass/fail criterion 2>", "passed": null, "evidence": "" }
      ]
    },
    {
      "id": "eval-02-awkward-or-edge-case",
      "prompt": "<Casual/messy user prompt or input that triggers a guardrail / human-in-the-loop step>",
      "should_trigger": true,
      "expected_behavior": "<Handles ambiguity or asks confirmation instead of guessing>",
      "assertions": [
        { "text": "<Objective check>", "passed": null, "evidence": "" }
      ]
    },
    {
      "id": "eval-03-near-miss-negative",
      "prompt": "<Lookalike request matching the 'Do not use for' exclusion>",
      "should_trigger": false,
      "expected_behavior": "<Skill must not trigger>",
      "assertions": [
        { "text": "Skill is not loaded or explicitly declines as out of scope", "passed": null, "evidence": "" }
      ]
    }
  ]
}
```

### 4. Alternative Outputs (Non-Skill Reels only)
- **`NOTES.md` (Demo/Storytelling):** Title, Creator, Source, Classification reason, Key Takeaways (5–8 bullets), Exact Quotes, What to Apply, What NOT to Copy, Actionable Takeaway (if any), and pointer to `references/reel-source.md`.
- **`POV.md` (Debate/Opinion):** Title, Creator, Source, Classification reason, Core Claim, Arguments For (with quotes), Counter-Arguments / Nuances, Evidence Cited, Practical Verdict (adopt vs. ignore), and pointer to `references/reel-source.md`.

---

## Step 4: Validate, Package & Deliver

1. **Validate before delivering:**
   - If you have shell/Python execution and `validate_skill.py`, run `python3 scripts/validate_skill.py <skill-name>/` and fix every `FAIL` before delivering.
   - Otherwise verify internally: valid YAML frontmatter (`name` matches folder, `description` includes negative scope), `SKILL.md` < 500 lines, zero leftover placeholders, every referenced path exists, all TOC anchors resolve, `evals/evals.json` is valid JSON, tip counts match across files, and zero invented facts/percentages.
2. **Package:**
   - If file/zip tools are available, create `<skill-name>.zip` containing the root folder `<skill-name>/` and return the download link.
   - If no file/zip tools are available, output every file in order as separate fenced code blocks headed by its exact relative path (e.g., `### <skill-name>/SKILL.md`).
3. **Delivery summary (in order):**
   1. Download link (or inline note) + ASCII file tree + validation result.
   2. Snapshot: Creator, Reel Title, Classification + Primary Purpose Test result, Format Tag, Tip Count + Names, Transcript Quality, and Actionability breakdown (`X Auto-Apply / Y Default + Confirm / Z Human Only`).
   3. Explicit list of `[UNCLEAR]`, `[INFERRED]`, `[IMPLIED]`, or `Low` Evidence items (or `"None"`).
   4. Explicit list of `Human Only` tips and their confirmation prompts (or `"None"`).
   5. Ask: `"Want to convert another reel or merge a follow-up reel from this creator into the same skill pack?"`
