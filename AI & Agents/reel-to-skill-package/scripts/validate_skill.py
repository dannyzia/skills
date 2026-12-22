#!/usr/bin/env python3
"""
validate_skill.py (v6) - deterministic validator for Reel-to-Skill packs.

Validates a generated skill pack (SKILL.md), or a knowledge pack (NOTES.md / POV.md).
Accepts an unzipped folder OR the final <skill-name>.zip. No dependencies required
(uses PyYAML if installed, otherwise a strict built-in fallback parser).

Usage:
    python3 validate_skill.py path/to/<skill-name>        # folder
    python3 validate_skill.py path/to/<skill-name>.zip    # zip (also checks zip layout)
    python3 validate_skill.py path/to/<skill-name> --strict   # warnings count as failures

Exit codes: 0 = passed, 1 = one or more FAIL (or WARN with --strict).
"""

import argparse
import json
import os
import re
import sys
import tempfile
import zipfile

try:
    import yaml  # type: ignore
except ImportError:
    yaml = None

# --------------------------------------------------------------------------- #
# Constants
# --------------------------------------------------------------------------- #
KEBAB_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
PLACEHOLDER_RE = re.compile(r"\{\{[A-Z0-9_]+\}\}")
ANGLE_PLACEHOLDER_RE = re.compile(r"<[A-Z][^<>\n]*\s[^<>\n]*>")  # e.g. <Concrete Before state>
HTML_COMMENT_RE = re.compile(r"<!--.*?-->", re.S)
FILLER_CI_RE = re.compile(r"\[\s*repeat\b|\(\s*same as above\s*\)|lorem ipsum", re.I)
FILLER_CS_RE = re.compile(r"\bTODO\b|\bTBD\b")
XML_TAG_RE = re.compile(r"</?[A-Za-z][^<>]*>")
FENCE_RE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")

FORBIDDEN_SCAFFOLD_FILES = {"writing-guide.md", "example-reference.md", "validate_template.py"}
JUNK_FILES = {".DS_Store", "Thumbs.db"}
JUNK_DIRS = {"__MACOSX", "__pycache__", ".git"}
TEXT_EXTS = (".md", ".json", ".txt", ".yaml", ".yml")
ALLOWED_FM_KEYS = {"name", "description", "compatibility", "license", "metadata", "allowed-tools"}
RESERVED_NAME_WORDS = ("claude", "anthropic")
NEGATIVE_SCOPE_PATTERNS = ("do not use", "don't use", "not for ", "exclude ", "avoid using")

# Evidence -> actionability levels that are allowed (safety rule from PROMPT.md).
ALLOWED_ACTIONABILITY = {
    "High": {"Auto-Apply", "Default + Confirm", "Human Only"},
    "Medium": {"Default + Confirm", "Human Only"},
    "Low": {"Human Only"},
}

SKILL_REQUIRED_HEADINGS = ["when to use this skill", "workflow"]
SKILL_RECOMMENDED_HEADINGS = [
    "before you start",
    "when things go wrong",
    "output format",
    "verification",
    "bundled resources",
    "examples",
    "notes for future editors",
]
SOURCE_REQUIRED_HEADINGS = ["source metadata", "full transcript", "provenance notes"]
NOTES_EXPECTED = ["key takeaways", "what to apply", "what not to copy"]
POV_EXPECTED = ["core claim", "arguments for", "practical verdict"]


class Report:
    def __init__(self):
        self.fails = []
        self.warns = []

    def fail(self, msg):
        self.fails.append(msg)
        print(f"FAIL: {msg}")

    def warn(self, msg):
        self.warns.append(msg)
        print(f"WARN: {msg}")

    @staticmethod
    def ok(msg):
        print(f"  OK  {msg}")


# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #
def read_text(path):
    with open(path, encoding="utf-8-sig") as fh:
        return fh.read()


def strip_fences(text):
    """Blank out fenced code blocks (handles 4-backtick outer fences). Returns (text, unclosed)."""
    out, marker = [], None
    for line in text.splitlines():
        m = FENCE_RE.match(line)
        if marker is None:
            if m and not (m.group(1)[0] == "`" and "`" in m.group(2)):
                marker = m.group(1)
                out.append("")
            else:
                out.append(line)
        else:
            if m and m.group(1)[0] == marker[0] and len(m.group(1)) >= len(marker) and not m.group(2).strip():
                marker = None
            out.append("")
    return "\n".join(out), marker is not None


def headings_of(stripped_text):
    return [h.strip() for h in re.findall(r"^#{1,6}\s+(.*?)\s*#*\s*$", stripped_text, re.M)]


def slug_variants(heading):
    s = re.sub(r"[^\w\s-]", "", heading.strip().lower())
    return {re.sub(r"\s", "-", s), re.sub(r"\s+", "-", s)}  # GitHub-style and collapsed style


def parse_frontmatter(raw):
    if yaml is not None:
        return yaml.safe_load(raw)
    result, lines, i = {}, raw.splitlines(), 0
    while i < len(lines):
        line = lines[i]
        if not line.strip() or line.strip().startswith("#"):
            i += 1
            continue
        if ":" not in line or line[0].isspace():
            raise ValueError(f"Invalid YAML frontmatter line: {line!r}")
        key, rest = line.split(":", 1)
        key, val = key.strip(), rest.strip()
        if val in ("|", "|-", "|+", ">", ">-", ">+"):
            block = []
            i += 1
            while i < len(lines):
                nxt = lines[i]
                if not nxt.strip():
                    block.append("")
                    i += 1
                elif nxt[0].isspace():
                    block.append(nxt.strip())
                    i += 1
                else:
                    break
            result[key] = ("\n" if val.startswith("|") else " ").join(block).strip()
            continue
        if len(val) >= 2 and val[0] == val[-1] and val[0] in "\"'":
            val = val[1:-1]
        result[key] = val
        i += 1
    return result


# --------------------------------------------------------------------------- #
# Checks shared by every pack type
# --------------------------------------------------------------------------- #
def scan_hygiene(root, rep):
    for dirpath, dirnames, filenames in os.walk(root):
        for d in list(dirnames):
            if d in JUNK_DIRS:
                rep.warn(f"Junk directory should not be shipped: {os.path.relpath(os.path.join(dirpath, d), root)}")
        for fn in sorted(filenames):
            full = os.path.join(dirpath, fn)
            rel = os.path.relpath(full, root).replace(os.sep, "/")
            if fn in FORBIDDEN_SCAFFOLD_FILES:
                rep.fail(f"Authoring-kit scaffold file must not be bundled: {rel}")
            if fn in JUNK_FILES:
                rep.warn(f"Junk file should not be shipped: {rel}")
            if os.path.getsize(full) == 0:
                rep.fail(f"Empty file: {rel}")
            if not fn.endswith(TEXT_EXTS):
                continue
            try:
                content = read_text(full)
            except UnicodeDecodeError:
                rep.fail(f"{rel}: not valid UTF-8")
                continue
            tokens = sorted(set(PLACEHOLDER_RE.findall(content)))
            if tokens:
                rep.fail(f"{rel}: leftover placeholder(s): {', '.join(tokens)}")
            if not fn.endswith(".md"):
                continue
            outside, unclosed = strip_fences(content)
            if unclosed:
                rep.fail(f"{rel}: unclosed code fence (a fence opened and never closed)")
            if HTML_COMMENT_RE.search(outside):
                rep.fail(f"{rel}: leftover HTML comment (template notes must be deleted)")
            if FILLER_CI_RE.search(outside) or FILLER_CS_RE.search(outside):
                rep.fail(f"{rel}: filler text found ([Repeat...], 'same as above', TODO, TBD, lorem ipsum)")
            angle = ANGLE_PLACEHOLDER_RE.findall(outside)
            if angle:
                rep.warn(f"{rel}: possible unfilled <angle-bracket> placeholder: {angle[0]}")
            if re.search(r"^\s*\.\.\.\s*$", outside, re.M):
                rep.warn(f"{rel}: a line contains only '...' (content elided?)")


def check_anchors(path, rel, rep):
    outside, _ = strip_fences(read_text(path))
    valid, seen = set(), {}
    for h in headings_of(outside):
        for v in slug_variants(h):
            n = seen.get(v, 0)
            valid.add(v if n == 0 else f"{v}-{n}")
        for v in slug_variants(h):
            seen[v] = seen.get(v, 0) + 1
    anchors = re.findall(r"\]\(#([^)]+)\)", outside)
    broken = [a for a in anchors if a not in valid]
    for a in broken:
        rep.fail(f"{rel}: broken anchor link `#{a}` (no matching heading)")
    if anchors and not broken:
        rep.ok(f"{rel}: {len(anchors)} anchor link(s) resolve")


def check_all_anchors(root, rep):
    for dirpath, _, filenames in os.walk(root):
        for fn in sorted(filenames):
            if fn.endswith(".md"):
                full = os.path.join(dirpath, fn)
                check_anchors(full, os.path.relpath(full, root).replace(os.sep, "/"), rep)


# --------------------------------------------------------------------------- #
# reel-source.md
# --------------------------------------------------------------------------- #
def check_reel_source(root, rep, is_skill):
    """Returns (tip_count_declared, [tip numbers found]) or (None, [])."""
    path = os.path.join(root, "references", "reel-source.md")
    if not os.path.exists(path):
        rep.fail("Missing required provenance file: references/reel-source.md")
        return None, []
    raw = read_text(path)
    outside, _ = strip_fences(raw)
    heads = [h.lower() for h in headings_of(outside)]

    needed = list(SOURCE_REQUIRED_HEADINGS) + (["tip reference"] if is_skill else [])
    for req in needed:
        if req not in heads:
            rep.fail(f"references/reel-source.md: missing section heading `{req.title()}`")
    if is_skill and "copy-paste checklist" not in heads:
        rep.warn("references/reel-source.md: missing `Copy-Paste Checklist` section")
    if not is_skill and "key moments" not in heads:
        rep.warn("references/reel-source.md: knowledge packs should have a `Key Moments` section")
    if "**contents**" not in raw.lower():
        rep.fail("references/reel-source.md: missing `**Contents**` table of contents")

    for field in ("creator", "platform", "source", "format tag", "classification", "transcript quality"):
        if not re.search(rf"(?im)^\|\s*\**{re.escape(field)}\**\s*\|\s*\S", outside):
            rep.warn(f"references/reel-source.md: Source Metadata row `{field}` missing or empty")

    if not is_skill:
        return None, []

    m = re.search(r"(?im)^\s*(?:\|\s*)?\**tip count\**\s*(?:\||:)\s*\**\s*(\d+)", outside)
    declared = int(m.group(1)) if m else None
    if declared is None:
        rep.fail("references/reel-source.md: Source Metadata must contain a `Tip count` row with a number")

    tip_heads = list(re.finditer(r"(?m)^###\s+Tip\s+(\d+)\b", outside))
    numbers = [int(t.group(1)) for t in tip_heads]
    if not numbers:
        rep.fail("references/reel-source.md: no `### Tip N: ...` headings found under Tip Reference")
        return declared, []
    if numbers != list(range(1, len(numbers) + 1)):
        rep.fail(f"references/reel-source.md: tip headings must be numbered 1..N in order, got {numbers}")
    if declared is not None and declared != len(numbers):
        rep.fail(f"Tip count mismatch: Source Metadata says {declared}, but {len(numbers)} tip heading(s) exist")

    boundaries = [m_.start() for m_ in re.finditer(r"(?m)^#{1,3}\s", outside)]
    for t in tip_heads:
        end = min([b for b in boundaries if b > t.start()] or [len(outside)])
        block = outside[t.start():end]
        n = t.group(1)
        ev = re.search(r"(?i)\*{0,2}Evidence\*{0,2}\s*:\s*\*{0,2}\s*(High|Medium|Low)\b", block)
        ac = re.search(
            r"(?i)\*{0,2}Actionability\*{0,2}\s*:\s*\*{0,2}\s*(Auto-Apply|Default \+ Confirm|Human Only)\b", block
        )
        if not ev:
            rep.fail(f"Tip {n}: missing `Evidence: High|Medium|Low`")
        if not ac:
            rep.fail(f"Tip {n}: missing `Actionability: Auto-Apply|Default + Confirm|Human Only`")
        if ev and ac:
            e = ev.group(1).capitalize()
            a = {"auto-apply": "Auto-Apply", "default + confirm": "Default + Confirm", "human only": "Human Only"}[
                ac.group(1).lower()
            ]
            if a not in ALLOWED_ACTIONABILITY[e]:
                rep.fail(f"Tip {n}: Evidence {e} cannot be {a} (Auto-Apply needs High; Low must be Human Only)")
    rep.ok(f"references/reel-source.md: {len(numbers)} tip(s), evidence/actionability rules satisfied")
    return declared, numbers


# --------------------------------------------------------------------------- #
# evals.json
# --------------------------------------------------------------------------- #
def validate_evals(root, skill_name, rep):
    path = os.path.join(root, "evals", "evals.json")
    if not os.path.exists(path):
        rep.fail("Missing required file: evals/evals.json")
        return
    try:
        with open(path, encoding="utf-8-sig") as fh:
            data = json.load(fh)
    except json.JSONDecodeError as exc:
        rep.fail(f"evals/evals.json is invalid JSON: {exc}")
        return

    if isinstance(data, dict):
        if skill_name and data.get("skill_name") != skill_name:
            rep.fail(f"evals/evals.json skill_name `{data.get('skill_name')}` != SKILL.md name `{skill_name}`")
        items = data.get("evals")
    else:
        items = data
    if not isinstance(items, list) or not (2 <= len(items) <= 6):
        rep.fail("evals/evals.json must contain an `evals` array with 2-6 test cases (target: 3)")
        return

    ids, pos, neg = set(), 0, 0
    for idx, item in enumerate(items, 1):
        if not isinstance(item, dict):
            rep.fail(f"evals item #{idx} must be an object")
            continue
        for req in ("id", "prompt", "assertions", "should_trigger"):
            if req not in item or item[req] in ("", None, []):
                if req == "should_trigger" and item.get("should_trigger") is False:
                    continue
                rep.fail(f"evals item #{idx} missing/empty `{req}`")
        if item.get("id") in ids:
            rep.fail(f"evals item #{idx}: duplicate id `{item.get('id')}`")
        ids.add(item.get("id"))
        if item.get("should_trigger") is True:
            pos += 1
            if len(str(item.get("prompt", "")).split()) < 12:
                rep.warn(f"evals item #{idx}: positive prompt is very short; make it substantive")
        elif item.get("should_trigger") is False:
            neg += 1
        else:
            rep.fail(f"evals item #{idx}: `should_trigger` must be true or false")
        for a_idx, a in enumerate(item.get("assertions") or [], 1):
            text = a.get("text") if isinstance(a, dict) else a
            if not str(text or "").strip():
                rep.fail(f"evals item #{idx} assertion #{a_idx} has no text")
            if isinstance(a, dict) and a.get("passed") not in (None, True, False):
                rep.fail(f"evals item #{idx} assertion #{a_idx}: `passed` must be null/true/false")
    if pos == 0:
        rep.fail("evals/evals.json needs at least one positive case (`should_trigger: true`)")
    if neg == 0:
        rep.fail("evals/evals.json needs at least one near-miss negative case (`should_trigger: false`)")
    rep.ok(f"evals/evals.json: {len(items)} case(s) ({pos} positive, {neg} negative)")


# --------------------------------------------------------------------------- #
# Pack validators
# --------------------------------------------------------------------------- #
def validate_skill_pack(root, rep):
    folder = os.path.basename(os.path.normpath(root))
    raw = read_text(os.path.join(root, "SKILL.md"))

    # 1. Frontmatter
    skill_name = ""
    m = re.match(r"^---\r?\n(.*?)\r?\n---[ \t]*(?:\r?\n|$)", raw, re.S)
    if not m:
        rep.fail("SKILL.md is missing YAML frontmatter (`--- ... ---` at the very top)")
    else:
        try:
            fm = parse_frontmatter(m.group(1))
        except Exception as exc:  # noqa: BLE001
            rep.fail(
                "SKILL.md frontmatter does not parse as YAML "
                f"({str(exc).splitlines()[0]}). Use `description: >-` with an indented block "
                "and avoid double quotes inside it."
            )
            fm = None
        if not isinstance(fm, dict):
            if fm is not None:
                rep.fail("SKILL.md frontmatter must be a key: value mapping")
        else:
            extra = sorted(set(fm) - ALLOWED_FM_KEYS)
            if extra:
                rep.warn(f"Non-standard frontmatter key(s): {', '.join(extra)} (keep it to name + description)")
            for key in ("name", "description"):
                if not str(fm.get(key, "")).strip():
                    rep.fail(f"Missing or empty frontmatter key: `{key}`")
            skill_name = str(fm.get("name", "")).strip()
            if skill_name:
                if not KEBAB_RE.match(skill_name):
                    rep.fail(f"`name` must be kebab-case (a-z, 0-9, hyphens): `{skill_name}`")
                if len(skill_name) > 64:
                    rep.fail(f"`name` is {len(skill_name)} chars (max 64)")
                if any(w in skill_name for w in RESERVED_NAME_WORDS):
                    rep.fail(f"`name` must not contain reserved words {RESERVED_NAME_WORDS}")
                if skill_name != folder:
                    rep.fail(f"Folder name `{folder}` != frontmatter name `{skill_name}`")
            desc = " ".join(str(fm.get("description", "")).split())
            if desc:
                words = len(desc.split())
                print(f"  Description: {words} words, {len(desc)} chars (target 60-110 words, max 1024 chars)")
                if len(desc) > 1024:
                    rep.fail(f"`description` is {len(desc)} chars (max 1024)")
                if XML_TAG_RE.search(desc):
                    rep.fail("`description` must not contain XML/HTML tags")
                if words < 25:
                    rep.warn(f"Description is very short ({words} words): risk of under-triggering")
                elif words > 150:
                    rep.warn(f"Description is long ({words} words): trim toward ~100 words")
                if not any(p in desc.lower() for p in NEGATIVE_SCOPE_PATTERNS):
                    rep.fail("`description` must include an explicit exclusion ('Do not use for ...')")
                if not re.search(r"(?i)use this skill (whenever|when)", desc):
                    rep.warn("Description should be 'pushy': include 'Use this skill whenever the user ...'")

    # 2. Size
    outside, _ = strip_fences(raw)
    n_lines = len(raw.splitlines())
    print(f"  SKILL.md: {n_lines} lines (limit < 500)")
    if n_lines >= 500:
        rep.fail(f"SKILL.md has {n_lines} lines (must be < 500; move detail to references/)")

    # 3. Sections
    heads = [h.lower() for h in headings_of(outside)]
    for req in SKILL_REQUIRED_HEADINGS:
        if req not in heads:
            rep.fail(f"SKILL.md missing required section `## {req.title()}`")
    for rec in SKILL_RECOMMENDED_HEADINGS:
        if rec not in heads:
            rep.warn(f"SKILL.md missing section `## {rec.title()}` (omit only if genuinely inapplicable)")

    # 4. Source file + tips
    declared, numbers = check_reel_source(root, rep, is_skill=True)

    m2 = re.search(r"(?im)^\s*[-*]?\s*\**tip count\**\s*:\s*\**\s*(\d+)", outside)
    if not m2:
        rep.fail("SKILL.md `Notes for future editors` must include a line `Tip count: N`")
    elif declared is not None and int(m2.group(1)) != declared:
        rep.fail(f"Tip count mismatch: SKILL.md says {m2.group(1)}, reel-source.md says {declared}")

    # 5. Pointers
    refs = set()
    for span in re.findall(r"`([^`\n]+)`", outside):
        for p in re.findall(r"(?<![\w/.\-])((?:references|scripts|assets|evals)/[\w.\-/]+)", span):
            refs.add(p.rstrip(".,;:"))
    normalized = set()
    for p in sorted(refs):
        normalized.add(p)
        if os.path.exists(os.path.join(root, p)):
            rep.ok(f"pointer exists: {p}")
        else:
            rep.fail(f"Broken file pointer in SKILL.md: `{p}`")
    ref_dir = os.path.join(root, "references")
    if os.path.isdir(ref_dir):
        for fn in sorted(os.listdir(ref_dir)):
            rel = f"references/{fn}"
            if fn.endswith(".md") and rel not in normalized:
                rep.warn(f"`{rel}` is never referenced from SKILL.md (add a 'Read when ...' pointer)")
            if fn.endswith(".md"):
                with open(os.path.join(ref_dir, fn), encoding="utf-8-sig") as fh:
                    n = len(fh.read().splitlines())
                if n > 150 and fn != "reel-source.md":
                    body = read_text(os.path.join(ref_dir, fn))
                    if "**contents**" not in body.lower():
                        rep.warn(f"{rel} has {n} lines but no `**Contents**` table of contents")

    # 6. Tier rules + tip coverage
    if numbers:
        total = len(numbers)
        modular = total >= 10
        detailed = os.path.join(root, "references", "detailed-rules.md")
        automation = os.path.join(root, "references", "automation-rules.md")
        if modular:
            for need in (detailed, automation):
                if not os.path.exists(need):
                    rep.fail(f"{total} tips = Modular tier: missing references/{os.path.basename(need)}")
            if n_lines >= 250:
                rep.warn(f"Modular SKILL.md should be a router under ~250 lines (has {n_lines})")
        else:
            for extra_file in (detailed, automation):
                if os.path.exists(extra_file):
                    rep.warn(f"references/{os.path.basename(extra_file)} is only for 10+ tips (this pack has {total})")
        searchable = outside
        if modular and os.path.exists(detailed):
            searchable += "\n" + strip_fences(read_text(detailed))[0]
        def has_block(n):
            # A real tip block starts a line: `**Tip N ...` or a `## / ### / #### Tip N` heading.
            return re.search(
                rf"(?m)^\s*(?:[-*]\s+)?(?:\*\*Tip\s+{n}\b|#{{2,4}}\s+Tip\s+{n}\b)", searchable
            )

        missing = [n for n in numbers if not has_block(n)]
        if missing:
            where = "SKILL.md + references/detailed-rules.md" if modular else "SKILL.md"
            rep.fail(
                f"Tip(s) {missing} exist in reel-source.md but have no tip block in {where} "
                "(each needs a line starting `**Tip N — name**` or a `### Tip N` heading)"
            )
        else:
            rep.ok(f"all {total} tip(s) covered in the executable instructions")

    # 7. Evals
    validate_evals(root, skill_name, rep)


def validate_knowledge_pack(root, doc_name, rep):
    print(f"Detected knowledge pack ({doc_name}, no SKILL.md)")
    raw = read_text(os.path.join(root, doc_name))
    outside, _ = strip_fences(raw)
    heads = [h.lower() for h in headings_of(outside)]
    for exp in NOTES_EXPECTED if doc_name == "NOTES.md" else POV_EXPECTED:
        if exp not in heads:
            rep.warn(f"{doc_name}: expected section `{exp.title()}` not found")
    if "references/reel-source.md" not in raw:
        rep.warn(f"{doc_name} should point to `references/reel-source.md`")
    check_reel_source(root, rep, is_skill=False)
    for extra in ("evals", "scripts"):
        if os.path.isdir(os.path.join(root, extra)):
            rep.warn(f"Knowledge packs should not ship a `{extra}/` directory")


# --------------------------------------------------------------------------- #
# Entry
# --------------------------------------------------------------------------- #
def prepare_target(path, rep):
    """Return the folder to validate (extracting zips into a temp dir)."""
    if os.path.isdir(path):
        return os.path.abspath(path)
    if not (os.path.isfile(path) and path.lower().endswith(".zip")):
        rep.fail(f"Target is neither a directory nor a .zip: {path}")
        return None
    tmp = tempfile.mkdtemp(prefix="validate_skill_")
    with zipfile.ZipFile(path) as zf:
        names = zf.namelist()
        for n in names:
            parts = n.replace("\\", "/").split("/")
            if n.startswith("/") or ".." in parts:
                rep.fail(f"Unsafe path inside zip: {n}")
                return None
        zf.extractall(tmp)
    top = sorted({n.split("/")[0] for n in names if n.split("/")[0] not in ("__MACOSX", "")})
    root_files = [n for n in names if "/" not in n and not n.endswith("/")]
    if root_files or len(top) != 1:
        rep.fail(
            "Zip must contain exactly ONE top-level folder named after the skill "
            f"(found top-level entries: {', '.join(sorted(set(top + root_files))) or 'none'})"
        )
        return None
    stem = os.path.splitext(os.path.basename(path))[0]
    if top[0] != stem:
        rep.warn(f"Zip file name `{stem}.zip` differs from its root folder `{top[0]}/` (expected `{top[0]}.zip`)")
    rep.ok(f"zip layout: single root folder `{top[0]}/`")
    return os.path.join(tmp, top[0])


def main():
    ap = argparse.ArgumentParser(description="Validate a Reel-to-Skill pack (folder or .zip).")
    ap.add_argument("target", help="path to <skill-name>/ or <skill-name>.zip")
    ap.add_argument("--strict", action="store_true", help="treat warnings as failures")
    args = ap.parse_args()

    rep = Report()
    print(f"Validating: {os.path.abspath(args.target)}")
    root = prepare_target(args.target, rep)
    if root:
        scan_hygiene(root, rep)
        has_skill = os.path.exists(os.path.join(root, "SKILL.md"))
        has_notes = os.path.exists(os.path.join(root, "NOTES.md"))
        has_pov = os.path.exists(os.path.join(root, "POV.md"))
        if sum([has_skill, has_notes, has_pov]) > 1:
            rep.fail("Pack contains more than one of SKILL.md / NOTES.md / POV.md (choose one output type)")
        elif has_skill:
            validate_skill_pack(root, rep)
        elif has_notes:
            validate_knowledge_pack(root, "NOTES.md", rep)
        elif has_pov:
            validate_knowledge_pack(root, "POV.md", rep)
        else:
            rep.fail("Directory contains none of SKILL.md, NOTES.md, or POV.md")
        check_all_anchors(root, rep)

    print("-" * 56)
    failed = bool(rep.fails) or (args.strict and bool(rep.warns))
    status = "FAILED" if failed else "PASSED"
    print(f"RESULT: {status} ({len(rep.fails)} error(s), {len(rep.warns)} warning(s))")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
