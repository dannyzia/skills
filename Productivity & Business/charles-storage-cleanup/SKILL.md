---
name: charles-storage-cleanup
description: "Finds what fills a Mac’s disk and frees space by clearing unused files and verified recoverable copies. Use when storage is low, free space keeps dropping, or someone asks what to delete, wants an aggressive cleanup or gives a free-space target. Protects active work and measures the actual gain."
compatibility: "macOS. Python 3 (standard library only) for scripts/inventory.py. Uses du, df, ps, lsof and mdls, plus the native tools of whatever it cleans (xcrun simctl, avdmanager, npm, conda and the like)."
---

# Storage cleanup

Free real space on the Mac's data volume without losing anything someone still needs. The result is the change in free bytes on that volume, measured before and after. The size of what was deleted isn't the result: APFS clones and snapshots share blocks, so deleting a 40 GB folder can free almost nothing.

## What the request allows

- **"Clean up", "delete", "free up space"** authorize every qualifying batch in scope. Act on the evidence below. Apply the same checks to similar files within the requested scope. Skip individual exceptions and keep going.
- **For an aggressive cleanup or a space target**, look for working copies people may use again. Clear idle ones when you verify how the next job gets them back. The tradeoff is extra time on the next run.
- **"Don't ask"** means leave unresolved items in the receipt and move on. Otherwise ask once, and only if the remaining choice would expand the request or lose something irreplaceable. Do the independent work first.
- **"What's taking space?", "What would it take to get to 100 GB free?", "report only", "don't delete"** call for a read-only plan. Measure and list. Change nothing.
- **Loading this skill allows nothing.** Only the person's own words do.
- **Their choices carry forward** across passes: the items they picked, what they said to keep, age limits ("older than a month") and recent-use conditions. "Look in more places" never cancels an earlier "keep X". Why: a later pass that forgets a keep deletes something they protected.
- **A generic "clear unused files" never covers** source code, uncommitted work, credentials, unique research or media, current releases, or the data inside VMs and containers. Those need the person to name them.

## Always keep

- **Anything in use:** running apps, builds, Git operations, emulators and their data. Never stop a job to make its files deletable. Why: a killed build, or a cache cleared under a running install, breaks someone's work, and the space comes back anyway.
- **Anything uncertain.** An old modification date, an ignored-by-Git status or the lack of an open file handle doesn't prove a thing is disposable on its own. Skip it, say why, and keep cleaning elsewhere.
- **Anything a check couldn't clear.** A probe that failed, timed out or was cut short means "use unknown", not "unused". Missing last-use metadata on an app means unknown too.

## Pick the depth

- **A named target** ("delete the Android emulators", "uninstall DaVinci"): inspect that selection and what depends on it, then finish it. A whole-app uninstall includes the app's own helpers and startup registrations; a cache-only cleanup doesn't.
- **A general cleanup, an unused-app review, "what else?", "look harder":** walk [the discovery checklist](references/discovery.md) through every family: installed software, both Library trees, hidden package stores, runtimes, developer and research output, devices, media and downloads, and storage macOS manages. Never stop at the biggest project or at `~/Library/Caches`. Why: forgotten space is usually spread across many 200 MB to 2 GB stores, not one giant folder.
- **"Why is this folder so big?":** split it into source, generated output, installed environments, Git history and unique assets, and say what the largest pieces actually hold and why they exist before suggesting any removal.

## Run it

1. **Baseline.** Record the local time, the data volume's free bytes (`df -k /System/Volumes/Data`), earlier cleanup receipts, mounts and what's running. Keep the audit private and outside every Git repository, in `~/Library/Logs/storage-cleanup/<date-time>/`. Start with directory sizes that stay on one filesystem (`du -x`), hidden folders and shared app data included, then go deeper only into the large branches, with time limits on each probe.
2. **Cover every family** (broad audits). Mark each one measured, absent, excluded or not fully inspected. Follow configured cache and SDK locations, sibling projects and agent workspaces. After a big removal, look again at the smaller stores it was hiding. A path already deleted, or an old measurement, isn't a new opportunity.
3. **Check the batch.** Group by producer and purpose. Check processes, working folders, open files, scheduled work and reservations. If several people or agents are cleaning, agree who owns each folder and share the full list of what must stay. Name which copy survives before either side removes a duplicate. Recheck activity and file identity immediately before removal.
4. **Delete in measured batches.** Log each exact path, its size, the reason, what rebuilds it and how it was removed.
   - Prefer a native command whose actual selection fits the approved set. If a prune would also clear a live environment, use a narrower selector or remove only independently disposable entries. Leave the rest.
   - For a direct removal, check the exact path, never follow a symlink to its target, and keep any custom data or local patches inside it. Write every target as a literal absolute path: agent safety checks refuse recursive removals built from shell variables, because an empty variable widens the target to its parent.
   - Never clean a whole repository.
   - Finish everything a normal user can delete first, then put whatever needs an administrator into one reviewable batch, and check the result of the job itself, not only that authorization succeeded.
5. **If free space falls again,** compare earlier inventories and free-space readings, then find the writer. Temporary Git packs that keep coming back usually mean a background `git add` is ingesting generated files: follow [the Git procedure](references/macos.md#git-temporary-pack-recurrence). Exclude only confirmed generated material, in that repository's own local exclude file rather than a shared `.gitignore`, back the file up first, and check that tracked files and useful new reports stay visible. Never copy another project's ignore patterns.
6. **Measure again after each pass.** If the target is still out of reach, split the largest remaining folders by what made the files. Look for earlier versions beside current output, scratch copies outside the project and repeated downloads. Revisit anything that was busy. Stop at the requested gain or when every remaining candidate has a specific reason to stay.

## Safe to delete?

Apply the first check to every file. Use the matching rule below it and the table together before removing anything.

1. **Keep** anything outside scope, explicitly protected, in active use or needed before it can be restored. Include background workers, links from other projects, pending reviews and unattended jobs. A failed check leaves just that subset unresolved.
2. **Delete spent output.** For a finished job, identify what replaced its test captures, failed attempts, temporary exports or review renders. Check that no page, script or report still needs them. Disposable tests need no backup just to preserve the exact failed attempt. Keep originals, decisions, deliverables and unique evidence.
3. **Delete redundant copies.** Match each file to a retained copy by SHA-256. Check which path consumers use. Keep backups and the required paths. A matching filename, version or Git pointer alone proves nothing about the bytes.
4. **Clear recoverable working files.** A reference in an old project is a reason to test recovery. For a cache, verify the tool can fetch the pinned version again. For a generated layer, rebuild into a separate directory from the inputs that will stay. Compare what the consumer needs, such as frame count, timing and pixels. If exact bytes matter, compare hashes. Check each distinct recipe and record the restore command. Keep files that depend on missing inputs, new purchases or an untested manual repair.

If only part passes, remove that part now. A large directory often mixes one indispensable input with thousands of disposable files.

| Candidate | Evidence it also needs |
| --- | --- |
| Dependencies and builds | Verify the inputs for a reinstall. Keep lockfiles, tracked files and local changes. Clean a retired build with the tool's scoped clean command or remove its whole disposable build directory. Never remove individual files that an incremental build database still tracks. |
| Working files | Verify readable inputs and the steps that made each layer. Check which later jobs read it and how they handle a missing file. |
| Installers and builds | Clear obsolete downloads and disposable test builds. Keep the last copy of each signed release or beta, its archive, symbols and mappings unless the person explicitly retires it. |
| Emulators and simulators | It's a known throwaway test device with no current task or data on it. Being shut down isn't enough |
| Git temporary packs | Git classifies it as garbage; its size and inode stay the same across separate checks; no live writer or open handle; history stays readable |
| Model and package caches | Check the exact version and platform. Keep logins, live models, persistent data and anything that backs a retained environment through a link |
| Rarely used apps and extensions | Bundle or extension identity, measured size, current activity, and a recorded last use or an explicit "unknown"; the person's data and shared components stay |
| Old or duplicate runtimes | Architecture, version, default choice, command links, dependent environments and runtimes embedded in apps are all checked. The pool's size isn't what's removable |
| Downloads, history, logs | The person's own age and recent-use rules, real timestamps where the format has them, and no unique needed content or live writer |

## Examples

**A cache that rebuilds.** `~/Library/Caches/ms-playwright` is 2.4 GB and holds two Chromium builds. The project's lockfile pins the newer Playwright, and `ps -axo pid=,args=` shows nothing running from that folder. Delete the older build's exact folder, keep the newer one, and log that Playwright downloads the old one again if an old project asks for it. Then run `df` again: the change it shows is the result, not the folder's size on paper.

**A finished project.** A report links to two charts in a folder with 800 trial plots. Keep both linked files. Clear the failed plots after checking the run log. A monthly job also reads a large intermediate table. If the job rebuilds a missing table, test that path on a copy and clear the idle table. If it only reads the file, keep it. Nobody needs to review 800 filenames.

**An old simulator runtime.** Four disposable iOS 18.2 devices meet the person's age limit. A test is running on an iPhone with a newer iOS version. Remove the four idle devices by UDID with `xcrun simctl delete <UDID>`. Leave the runtime installed. Removing one runtime can shut down a simulator on another platform, even when the dry run lists only the intended download. Before removing any runtime, [check every Apple simulator](references/macos.md#android-ios-and-downloaded-builds).

## Report

- **Lead with free space now,** the net change since the first reading and any space other jobs used in the meantime.
- **Give the gap to the target.** "Get to 100 GB free" means 100 GB total. "Free up 100 GB" means 100 GB above the starting point. If ambiguous, show both.
- **If safe cleanup falls short,** separate what can go now from what must wait or move to another drive. If moving a folder would also move its caches, leave those caches out of the cleanup estimate for that plan.
- **Keep the long list in the private receipt.** Give the person a short summary, the receipt path, anything that must be rebuilt and significant gaps in coverage.
- **If asked for a shortlist,** group remaining opportunities into regenerable caches, optional installed software, and data that needs the person's decision. Each line has a stable number, the exact path or selector, the measured size of the part that's eligible, what it holds, the evidence of use, and the condition that would make it safe.
- **Never inflate a total:** no parent and child counted twice, no "all versions" when one must stay, no empty device registrations, no virtual disk's maximum capacity, no personal files called cache. Folder sizes and deletion totals aren't recovered space: only `df` before and after is.
- **If fewer real candidates remain than were asked for,** say so and name what wasn't inspected. Never pad the list.
- **Check before claiming done:** removed paths are gone, kept active resources still work, lockfiles are unchanged and Git history still reads. After a runtime removal, check the environments that depended on it and the default executable. After an uninstall, check the app, its leftovers and its services. Name anything that must be reinstalled before reuse.

## Tools

- [The discovery checklist](references/discovery.md) for broad audits.
- [The macOS notes](references/macos.md). Read the section for what you're about to touch before an app or runtime uninstall, an administrator batch, Git objects, devices and SDKs, deduplication or compression. They also cover use probes, APFS block sharing and the DeviceFS virtual view.
- `<skill>/scripts/inventory.py`, where `<skill>` is this skill's folder, reads metadata only. It never decides what to delete and never removes anything. It skips symlinks and other filesystems, counts a hardlinked file once per root, and compares with an earlier snapshot.

```bash
cleanup_audit="$HOME/Library/Logs/storage-cleanup/$(date +%Y%m%d-%H%M%S)"
umask 077
mkdir -p "$cleanup_audit"
python3 "<skill>/scripts/inventory.py" --root "$HOME/Developer" --output "$cleanup_audit/inventory.json"
```

Add roots with more `--root` flags, compare with `--compare <earlier inventory.json>`, and see `--help` for the rest. `--max-depth` limits the summaries, not the walk, so scan one root at a time. A broad scan takes minutes: tell the person what's running and read the compact summary, never the whole file. A partial scan stays labeled partial.
