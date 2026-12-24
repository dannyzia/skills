"""
Sync skills from the Charles Skills repo into the categorized folders.

Run:  python "_meta/sync_charles.py"

Source of truth: Charles Skills\\charles-skills\\skills\\<group>\\<skill-name>\\
The repo is NEVER modified. Each skill is copied into its category folder;
if a copy already exists it is REPLACED (repo wins).

Group mapping (edit if the repo adds new groups):
  design  -> Design
  drops   -> Design
  editing -> Video, Audio & Media
  qol     -> Productivity & Business
"""
import shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "New_Skills" / "_source_archives" / "Charles Skills" / "charles-skills" / "skills"
GROUP_MAP = {
    "design": "Design",
    "drops": "Design",
    "editing": "Video, Audio & Media",
    "qol": "Productivity & Business",
}

def main():
    if not SRC.exists():
        print(f"repo not found: {SRC}"); sys.exit(1)
    copied = 0
    for group in sorted(SRC.iterdir()):
        if not group.is_dir():
            continue
        cat = GROUP_MAP.get(group.name)
        if not cat:
            print(f"UNKNOWN GROUP '{group.name}' - add it to GROUP_MAP, skipping")
            continue
        cdir = ROOT / cat
        if cat == "Design":
            cdir = ROOT / "design"   # Windows: 'Design' and 'design' are the same folder
        cdir.mkdir(exist_ok=True)
        for skill in sorted(group.iterdir()):
            if not (skill / "SKILL.md").exists():
                continue
            dest = cdir / skill.name
            if dest.exists():
                shutil.rmtree(dest)
            shutil.copytree(skill, dest)
            copied += 1
            print(f"copied: {group.name}/{skill.name} -> {cdir.name}/{skill.name}")
    print(f"OK: {copied} skills synced. Now run rebuild_catalog.py to refresh skill-catalog.html")

if __name__ == "__main__":
    main()
