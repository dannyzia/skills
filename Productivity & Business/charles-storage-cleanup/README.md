# charles-storage-cleanup
<!-- text-only -->

Finds what's filling your Mac and removes what's safe to delete, keeping your active work.

```bash
npx skills add LemonFace0309/charles-skills --skill charles-storage-cleanup
```

Add `-g` to install it for every project, or copy this folder into `~/.claude/skills/` (Claude Code) or
`~/.agents/skills/` (Codex).

## What it does

- Looks through caches, old simulators and emulators, app builds, dependencies, Git leftovers and apps you rarely use
- Explains what the biggest folders actually hold and why they exist before anything goes
- Deletes what it has confirmed is disposable, in measured batches, and logs every path it removed

Ask for a cleanup and it works through the batches without stopping for approval each time. Give it a target and
it also checks working files you might use again. For example, it can clear an old build after checking you can
rebuild it. It keeps your originals, active work and anything you told it to keep. Ask for a report first to review
the plan before it deletes anything.

## Try it

```text
/charles-storage-cleanup what's filling my disk? Report only, don't delete anything
/charles-storage-cleanup clear the caches and simulators I haven't used in a month
/charles-storage-cleanup free another 30 GB, be aggressive and skip anything uncertain
/charles-storage-cleanup my free space dropped this week, find out why
```

## Needs

macOS and Python 3.
