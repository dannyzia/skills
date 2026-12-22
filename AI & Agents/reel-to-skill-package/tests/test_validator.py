"""Regression tests for scripts/validate_skill.py. Run from anywhere: python3 tests/test_validator.py
Each case mutates a copy of the sample pack and checks the validator reacts correctly."""
import shutil, subprocess, os, re, json, sys, tempfile

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(HERE, "examples", "fix-mobile-buttons")
VAL = os.path.join(HERE, "scripts", "validate_skill.py")

def run(mutator, label, expect_fail=True, name="fix-mobile-buttons", no_yaml=False):
    tmp = tempfile.mkdtemp()
    dst = os.path.join(tmp, name)
    shutil.copytree(SRC, dst)
    mutator(dst)
    env = dict(os.environ)
    cmd = [sys.executable]
    if no_yaml:
        cmd += ["-c", "import sys; sys.modules['yaml']=None; sys.argv=['v',%r]; exec(open(%r).read())" % (dst, VAL)]
    else:
        cmd += [VAL, dst]
    r = subprocess.run(cmd, capture_output=True, text=True, env=env)
    fails = [l for l in r.stdout.splitlines() if l.startswith("FAIL")]
    status = "FAIL" if r.returncode else "PASS"
    good = (status == "FAIL") == expect_fail
    print(("OK  " if good else "BAD ") + f"{label:55s} -> {status} {fails[0][:95] if fails else ''}")
    return good

def sub(path, old, new, count=1):
    def f(d):
        p = os.path.join(d, path); t = open(p).read()
        assert old in t, (path, old)
        open(p, "w").write(t.replace(old, new, count))
    return f

def rm(path):
    return lambda d: os.remove(os.path.join(d, path))

results = []
results.append(run(lambda d: None, "baseline (should pass)", expect_fail=False))
results.append(run(lambda d: None, "baseline, no PyYAML fallback parser", expect_fail=False, no_yaml=True))
results.append(run(sub("SKILL.md", "name: fix-mobile-buttons", "name: fix_mobile_buttons"), "name not kebab"))
results.append(run(sub("SKILL.md", "name: fix-mobile-buttons", "name: claude-button-fixer"), "reserved word + folder mismatch"))
results.append(run(sub("SKILL.md", " Do not use for desktop-only layouts, icon design, or general color-palette work.", ""), "no negative scope"))
results.append(run(sub("SKILL.md", "description: >-\n  Audits", "description: \"Audits"), "broken YAML (unterminated quote)"))
def quoted_desc(d):
    p = os.path.join(d, "SKILL.md"); t = open(p).read()
    t = re.sub(r"description: >-\n((?:  .*\n)+)", lambda m: 'description: "' + " ".join(x.strip() for x in m.group(1).splitlines()).replace("whenever the user says", 'whenever the user says "cramped"') + '"\n', t, count=1)
    open(p, "w").write(t)
results.append(run(quoted_desc, "double quotes inside double-quoted desc (YAML)"))
results.append(run(sub("SKILL.md", "Fix Mobile Buttons\n", "Fix Mobile Buttons {{SKILL_TITLE}}\n"), "leftover {{PLACEHOLDER}}"))
results.append(run(sub("SKILL.md", "## Verification", "<!-- For 10+ tips, also list stuff -->\n## Verification"), "leftover HTML comment"))
results.append(run(sub("SKILL.md", "### 2. Decide emphasis", "[Repeat per tip in group.]\n### 2. Decide emphasis"), "[Repeat ...] filler"))
results.append(run(sub("SKILL.md", "- Tip count: 3", "- Tip count: 4"), "SKILL tip count mismatch"))
results.append(run(sub("references/reel-source.md", "| Tip count | 3 |", "| Tip count | 4 |"), "reel-source tip count mismatch"))
results.append(run(sub("references/reel-source.md", "### Tip 3:", "### Tip 4:"), "tip numbering gap"))
results.append(run(sub("references/reel-source.md", "- **Actionability:** Default + Confirm", "- **Actionability:** Auto-Apply"), "Medium evidence marked Auto-Apply"))
results.append(run(sub("references/reel-source.md", "- **Evidence:** Medium — a color", "- **Evidence:** Low — a color"), "Low evidence w/ Human Only (should PASS)", expect_fail=False))
results.append(run(sub("references/reel-source.md", "- **Evidence:** High", "- **Evidence:** Certain"), "invalid evidence label"))
results.append(run(sub("SKILL.md", "**Tip 3 — Make the main button pop**", "**Item — Make the main button pop**"), "tip 3 dropped from SKILL.md body"))
results.append(run(sub("SKILL.md", "`references/reel-source.md` — full", "`references/reel-sources.md` — full"), "broken file pointer"))
results.append(run(rm("references/reel-source.md"), "missing reel-source.md"))
results.append(run(rm("evals/evals.json"), "missing evals.json"))
def no_neg(d):
    p = os.path.join(d, "evals/evals.json"); j = json.load(open(p))
    j["evals"] = [e for e in j["evals"] if e["should_trigger"]]
    json.dump(j, open(p, "w"))
results.append(run(no_neg, "evals missing negative case"))
results.append(run(sub("evals/evals.json", '"skill_name": "fix-mobile-buttons"', '"skill_name": "other"'), "evals skill_name mismatch"))
results.append(run(sub("references/reel-source.md", "- [Provenance Notes](#provenance-notes)", "- [Provenance Notes](#provenance)"), "broken TOC anchor"))
results.append(run(sub("SKILL.md", "## Output format\n\n```text", "## Output format\n\n```text\nunclosed"), "balanced but content OK (should still pass?)", expect_fail=False))
def unclosed(d):
    open(os.path.join(d, "SKILL.md"), "a").write("\n```text\nnever closed\n")
results.append(run(unclosed, "unclosed code fence at end of file"))
def scaffold(d): open(os.path.join(d, "references/writing-guide.md"), "w").write("# x\n")
results.append(run(scaffold, "scaffold file bundled"))
def toolong(d):
    p = os.path.join(d, "SKILL.md"); open(p, "a").write("\nline\n" * 520)
results.append(run(toolong, "SKILL.md >= 500 lines"))
def both(d): open(os.path.join(d, "NOTES.md"), "w").write("# n\n")
results.append(run(both, "SKILL.md + NOTES.md together"))
results.append(run(sub("SKILL.md", "---\nname:", "name:", 1), "no frontmatter delimiters"))
print("\nALL AS EXPECTED" if all(results) else "\n*** SOME TESTS MISBEHAVED ***")
sys.exit(0 if all(results) else 1)
