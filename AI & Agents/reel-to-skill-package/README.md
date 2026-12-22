# Reel-to-Skill Prompt Package (v6)

Turns ONE short-form video (Instagram/Facebook/Threads Reel, YouTube Short, TikTok) into an installable `<skill-name>.zip`, or into a `NOTES.md` / `POV.md` knowledge pack when the reel is a story or an opinion.

## Files

```text
reel-to-skill-package/
├── PROMPT.md                      # Paste this into Meta AI. Self-contained.
├── scripts/validate_skill.py      # Optional but recommended. Checks the generated pack or zip.
├── examples/fix-mobile-buttons/   # Synthetic sample pack (fictional reel). Passes the validator.
├── tests/test_validator.py        # Regression tests for the validator (29 cases).
└── README.md
```

## Quick start

1. Open a new Meta AI chat. Paste all of `PROMPT.md`.
2. Replace the `INPUT` block at the bottom with ONE of: the reel video/audio file (best), a transcript plus timestamped screenshots, or a direct `/reel/` link. Optionally add a skill name. Attach `validate_skill.py` in the same message if Meta AI can run code.
3. Send. Meta AI must start with `Mode:` and `Access proof:` lines. **Check the proof yourself:** the quoted first spoken sentence must match the real reel. If it does not, or it looks generic, the model did not watch the reel. Stop and send a transcript instead.
4. When it delivers the zip, validate it yourself (30 seconds, does not trust the model's word):

```bash
python3 scripts/validate_skill.py path/to/<skill-name>.zip
```

5. Unzip into your skills folder. Run the 3 prompts in `evals/evals.json` with and without the skill loaded to confirm it helps.

## What the validator enforces

- Frontmatter parses; `name` is kebab-case, up to 64 characters, matches the folder; description is at most 1024 characters, has a `Do not use for` clause, no XML tags.
- `SKILL.md` under 500 lines; required sections present.
- Zero leftover `{{TOKENS}}`, HTML comments, `[Repeat...]` filler, TODO/TBD, unclosed code fences, or scaffold files.
- Every file path in `SKILL.md` exists; every table-of-contents link resolves.
- Tip integrity: tip count agrees across files, tips are numbered 1..N, and each tip has a block in the executable instructions (catches dropped tips).
- Safety rule: Auto-Apply requires High evidence; Low evidence must be Human Only.
- `evals.json` parses, has unique ids, at least one positive and one negative case.
- Zip layout: exactly one root folder.

## If Meta AI misbehaves

| Symptom | Fix |
|---|---|
| Access proof is missing or generic | Reply: "Quote the first spoken sentence with its timestamp, or stop." If it cannot, send a transcript. |
| Validator prints FAIL | Paste the FAIL lines back: "Fix every FAIL, rerun, show the final RESULT line." |
| It says "validated" but no command output is shown | Ask it to run the validator and paste the output. Otherwise treat it as unvalidated. |
| Zip has no root folder | Reply: "Rebuild the zip with `shutil.make_archive` exactly as in Step 8." |
| Tips are missing or merged | Say: "The reel has N tips. Rebuild reel-source.md first, then SKILL.md." |
| It cannot run code | Fine. It switches to Mode B or C. Run the validator yourself on what it delivers. |

## What changed from the Gemini version

Real defects fixed:

- **Broken template rendering.** The `SKILL.md` template sat inside a ```` ```markdown ```` fence that contained its own code fences, so it closed early. Templates now use `~~~~` outer fences.
- **Unchecked placeholders.** The template used `<angle>` placeholders but the validator only looked for `{{TOKENS}}`, so leftovers shipped silently. Everything is now UPPER_CASE `{{TOKENS}}`, and the validator also warns on angle placeholders and HTML comments.
- **YAML trap.** A quoted `description` containing quotes is invalid YAML. The prompt now mandates a `>-` block.
- **Wrong write order.** Writing `SKILL.md` first let facts drift. Now `reel-source.md` is written first and everything derives from it.
- **Dropped tips went undetected.** The old validator never checked tip counts. Now it does.
- **Rating labels were decorative.** Nothing stopped "Auto-Apply" on a vague tip. Now an Evidence to Actionability table is enforced.
- **Zip layout never checked.** Now it is.
- **No plan B.** If the model cannot run code, the old prompt just assumed it could. Now there are Modes A/B/C and a bundled self-check script.
- **Hallucinated transcripts.** Added a mandatory Access Proof and two STOP gates.
- **Duplicated facts.** `Exact Fix` appeared in both `reel-source.md` and `SKILL.md`, and `detailed-rules.md` repeated `reel-source.md`. Each fact now lives in one place.

Deliberately cut from the older v5 prompt: transcript checksums, `is_up_to_date` flags, and false-positive/false-negative percentages (all fabricated numbers a model cannot actually compute), extra frontmatter keys, `README.md` and `DEPENDENCIES.md` inside the pack, and the "merge a follow-up reel" offer (no merge procedure ever existed).

## Known limits

- A prompt cannot make a model watch a video. If Meta AI cannot process video from your input, the Access Proof gate stops it; supply a transcript.
- The validator checks structure, not truth. It cannot tell whether a quote is real, so spot-check 2-3 tips against the reel.
- The validator is strict about `{{UPPER_CASE}}` tokens. A reel about templating syntax that contains such tokens in its own code will need a manual look.
- Reel content belongs to its creator. Packs keep their wording for fidelity, so treat them as personal-use notes unless you have permission to share.
- The example pack is synthetic. Do not attach it to the chat unless you must: a weaker model may copy its facts instead of its structure.
