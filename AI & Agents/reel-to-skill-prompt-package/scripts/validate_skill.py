#!/usr/bin/env python3
"""
Validate a generated Reel-to-Skill package (skill pack or NOTES/POV knowledge pack).
Zero external dependencies required (uses PyYAML when available, with a built-in fallback).

Usage:
    python3 scripts/validate_skill.py path/to/<skill-name>

Exit codes:
    0 - All required checks passed (warnings may still be printed)
    1 - One or more required checks failed
"""

import json
import os
import re
import sys

try:
    import yaml  # type: ignore
except ImportError:
    yaml = None

KEBAB_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
PLACEHOLDER_RE = re.compile(r"\{\{[A-Z0-9_]+\}\}")
TEMPLATE_COMMENT_RE = re.compile(r"<!--\s*TEMPLATE NOTES", re.IGNORECASE)
FORBIDDEN_SCAFFOLD_FILES = {
    "writing-guide.md",
    "example-reference.md",
    "validate_template.py",
}
NEGATIVE_SCOPE_PATTERNS = (
    "do not use",
    "don't use",
    "not for ",
    "exclude ",
    "avoid using",
)


def parse_frontmatter(raw_yaml: str):
    """Parse YAML frontmatter using PyYAML if installed, else a strict stdlib fallback."""
    if yaml is not None:
        return yaml.safe_load(raw_yaml)

    result = {}
    lines = raw_yaml.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            i += 1
            continue
        if ":" not in line or line[0].isspace():
            raise ValueError(f"Invalid YAML frontmatter line: {line!r}")
        key, rest = line.split(":", 1)
        key = key.strip()
        val = rest.strip()
        if val in ("|", "|-", "|+", ">", ">-", ">+"):
            block_lines = []
            i += 1
            while i < len(lines):
                nxt = lines[i]
                if not nxt.strip():
                    block_lines.append("")
                    i += 1
                elif nxt[0].isspace():
                    block_lines.append(nxt.lstrip())
                    i += 1
                else:
                    break
            joiner = "\n" if val.startswith("|") else " "
            result[key] = joiner.join(block_lines).strip()
            continue
        if (val.startswith('"') and val.endswith('"')) or (val.startswith("'") and val.endswith("'")):
            val = val[1:-1]
        result[key] = val
        i += 1
    return result


def slugify(heading: str) -> str:
    s = heading.strip().lower()
    s = re.sub(r"[^\w\s-]", "", s)
    return re.sub(r"\s+", "-", s)


def check_toc_anchors(filepath: str, relpath: str, fail, warn):
    text = open(filepath, encoding="utf-8").read()
    stripped = re.sub(r"```.*?```", "", text, flags=re.S)
    headings = {slugify(h) for h in re.findall(r"^#{1,6}\s+(.*)$", stripped, re.M)}
    anchors = re.findall(r"\]\(#([^)]+)\)", stripped)
    broken = [a for a in anchors if a not in headings]
    for a in broken:
        fail(f"{relpath}: broken anchor link `#{a}` (no matching heading)")
    if anchors and not broken:
        print(f"  OK {relpath}: {len(anchors)} TOC/internal anchor(s) resolve")


def scan_common_hygiene(root: str, fail):
    for dirpath, _, filenames in os.walk(root):
        for fn in sorted(filenames):
            full = os.path.join(dirpath, fn)
            rel = os.path.relpath(full, root).replace(os.sep, "/")
            if fn in FORBIDDEN_SCAFFOLD_FILES:
                fail(f"Starter-kit scaffold file should not be bundled in output: {rel}")
            if fn.endswith((".md", ".json", ".txt", ".yaml", ".yml")):
                content = open(full, encoding="utf-8").read()
                placeholders = sorted(set(PLACEHOLDER_RE.findall(content)))
                if placeholders:
                    fail(f"{rel}: leftover placeholder(s): {', '.join(placeholders)}")
                if TEMPLATE_COMMENT_RE.search(content):
                    fail(f"{rel}: leftover TEMPLATE NOTES HTML comment")


def validate_evals(root: str, expected_skill_name: str, fail, warn):
    evals_path = os.path.join(root, "evals", "evals.json")
    if not os.path.exists(evals_path):
        fail("Missing required file: evals/evals.json")
        return

    try:
        data = json.load(open(evals_path, encoding="utf-8"))
    except json.JSONDecodeError as exc:
        fail(f"evals/evals.json is invalid JSON: {exc}")
        return

    if isinstance(data, dict):
        if expected_skill_name and data.get("skill_name") and data["skill_name"] != expected_skill_name:
            fail(
                f"evals/evals.json skill_name (`{data['skill_name']}`) "
                f"does not match SKILL.md name (`{expected_skill_name}`)"
            )
        items = data.get("evals")
    elif isinstance(data, list):
        items = data
    else:
        fail("evals/evals.json must be an object with an `evals` array or a JSON array")
        return

    if not isinstance(items, list) or len(items) < 2:
        fail("evals/evals.json must contain at least 2 test cases")
        return

    has_positive = False
    has_negative = False
    for idx, item in enumerate(items, 1):
        if not isinstance(item, dict):
            fail(f"evals/evals.json item #{idx} must be an object")
            continue
        for req in ("id", "prompt", "assertions"):
            if req not in item or not item[req]:
                fail(f"evals/evals.json item #{idx} missing required field `{req}`")
        if item.get("should_trigger") is True:
            has_positive = True
        elif item.get("should_trigger") is False:
            has_negative = True
        assertions = item.get("assertions", [])
        if not isinstance(assertions, list) or not assertions:
            fail(f"evals/evals.json item #{idx} must have a non-empty `assertions` list")
        else:
            for a_idx, assertion in enumerate(assertions, 1):
                if isinstance(assertion, dict):
                    if not str(assertion.get("text", "")).strip():
                        fail(f"evals/evals.json item #{idx} assertion #{a_idx} missing `text`")
                elif not isinstance(assertion, str) or not assertion.strip():
                    fail(f"evals/evals.json item #{idx} assertion #{a_idx} is empty")

    if not has_positive:
        warn("evals/evals.json has no positive test case (`should_trigger: true`)")
    if not has_negative:
        warn("evals/evals.json has no near-miss negative test case (`should_trigger: false`)")
    print(f"  OK evals/evals.json: {len(items)} test case(s) parsed")


def validate_skill_pack(root: str, fail, warn):
    folder_name = os.path.basename(os.path.normpath(root))
    skill_path = os.path.join(root, "SKILL.md")
    skill_text = open(skill_path, encoding="utf-8").read()

    # 1. Frontmatter
    m = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n", skill_text, re.S)
    skill_name = ""
    if not m:
        fail("SKILL.md is missing YAML frontmatter (`--- ... ---`)")
    else:
        try:
            fm = parse_frontmatter(m.group(1))
        except Exception as exc:
            fail(f"SKILL.md YAML frontmatter parse error: {exc}")
            fm = None

        if not isinstance(fm, dict):
            fail("SKILL.md YAML frontmatter must parse to a key-value mapping")
        else:
            print("  Frontmatter keys:", list(fm.keys()))
            allowed_keys = {"name", "description", "compatibility"}
            extra_keys = sorted(set(fm.keys()) - allowed_keys)
            if extra_keys:
                warn(f"Non-standard frontmatter key(s): {', '.join(extra_keys)} (keep frontmatter lean)")

            for key in ("name", "description"):
                if key not in fm or not str(fm[key]).strip():
                    fail(f"Missing or empty required frontmatter key: `{key}`")

            skill_name = str(fm.get("name", "")).strip()
            if skill_name:
                if not KEBAB_RE.match(skill_name):
                    fail(f"Frontmatter `name` must be kebab-case, got: `{skill_name}`")
                if skill_name != folder_name:
                    fail(f"Directory name (`{folder_name}`) does not match frontmatter `name` (`{skill_name}`)")

            desc = str(fm.get("description", "")).strip()
            if desc:
                words = len(desc.split())
                print(f"  Description length: {words} words (target ~60-110)")
                if words < 15:
                    warn(f"Description is very short ({words} words); risk of under-triggering")
                elif words > 150:
                    warn(f"Description is long ({words} words); frontmatter budget is ~100 words")
                if not any(pat in desc.lower() for pat in NEGATIVE_SCOPE_PATTERNS):
                    warn("Description lacks an explicit negative scope exclusion (e.g., 'Do not use for ...')")

    # 2. Line budget
    line_count = len(skill_text.splitlines())
    print(f"  SKILL.md lines: {line_count} (limit < 500)")
    if line_count >= 500:
        fail(f"SKILL.md has {line_count} lines (must be < 500; move detail to references/)")

    # 3. Referenced paths exist & orphan reference check
    stripped = re.sub(r"```.*?```", "", skill_text, flags=re.S)
    refs = set(re.findall(r"`([^`\n]*?(?:references|scripts|assets|evals)/[^`\n]+?)`", stripped))
    referenced_norm = set()
    for p in sorted(refs):
        clean_p = p.lstrip("./")
        referenced_norm.add(clean_p)
        full = os.path.join(root, clean_p)
        if os.path.exists(full):
            print(f"  OK pointer exists: {clean_p}")
        else:
            fail(f"Broken file pointer in SKILL.md: `{p}`")

    source_ref = os.path.join(root, "references", "reel-source.md")
    if not os.path.exists(source_ref):
        fail("Missing required provenance file: references/reel-source.md")

    ref_dir = os.path.join(root, "references")
    if os.path.isdir(ref_dir):
        for fn in sorted(os.listdir(ref_dir)):
            rel = f"references/{fn}"
            if fn.endswith(".md") and rel not in referenced_norm:
                warn(f"Unreferenced file in references/: `{rel}` (point to it in SKILL.md with a read condition)")

    # 4. TOC anchors in all markdown files
    for dirpath, _, filenames in os.walk(root):
        for fn in sorted(filenames):
            if fn.endswith(".md"):
                full = os.path.join(dirpath, fn)
                rel = os.path.relpath(full, root).replace(os.sep, "/")
                check_toc_anchors(full, rel, fail, warn)

    # 5. Evals
    validate_evals(root, skill_name, fail, warn)


def validate_knowledge_pack(root: str, doc_name: str, fail, warn):
    print(f"Detected non-skill knowledge pack ({doc_name})")
    source_ref = os.path.join(root, "references", "reel-source.md")
    if not os.path.exists(source_ref):
        fail("Missing required provenance file: references/reel-source.md")

    for dirpath, _, filenames in os.walk(root):
        for fn in sorted(filenames):
            if fn.endswith(".md"):
                full = os.path.join(dirpath, fn)
                rel = os.path.relpath(full, root).replace(os.sep, "/")
                check_toc_anchors(full, rel, fail, warn)


def main():
    if len(sys.argv) != 2:
        print("Usage: python3 scripts/validate_skill.py <path-to-generated-pack>")
        sys.exit(1)

    target = os.path.abspath(sys.argv[1])
    if not os.path.isdir(target):
        print(f"FAIL: Target directory does not exist: {target}")
        sys.exit(1)

    failures = []
    warnings = []

    def fail(msg: str):
        failures.append(msg)
        print(f"FAIL: {msg}")

    def warn(msg: str):
        warnings.append(msg)
        print(f"WARN: {msg}")

    print(f"Validating package: {target}")
    scan_common_hygiene(target, fail)

    has_skill = os.path.exists(os.path.join(target, "SKILL.md"))
    has_notes = os.path.exists(os.path.join(target, "NOTES.md"))
    has_pov = os.path.exists(os.path.join(target, "POV.md"))

    if has_skill:
        if has_notes or has_pov:
            fail("Pack contains SKILL.md alongside NOTES.md/POV.md (choose one output type)")
        validate_skill_pack(target, fail, warn)
    elif has_notes:
        validate_knowledge_pack(target, "NOTES.md", fail, warn)
    elif has_pov:
        validate_knowledge_pack(target, "POV.md", fail, warn)
    else:
        fail("Directory contains none of SKILL.md, NOTES.md, or POV.md")

    print("-" * 50)
    if failures:
        print(f"RESULT: FAILED ({len(failures)} error(s), {len(warnings)} warning(s))")
        sys.exit(1)
    print(f"RESULT: PASSED (0 errors, {len(warnings)} warning(s))")
    sys.exit(0)


if __name__ == "__main__":
    main()
