---
name: windows-system-maintenance
description: Use when auditing or freeing disk space on the Windows host.
---

# Windows System Maintenance

**When to use:** the user reports a nearly-full C: drive, asks how to free disk space, or asks for Windows system maintenance (pagefile, hibernation, update/component cleanup) on this host.

Procedures for the local Windows 11 host (git-bash shell). Developed during a 99%-full C: drive audit.

## Always-on rules

- On a near-full disk, file I/O is thrash-slow: recursive scans that normally take minutes run for hours. Start background scans FIRST and analyze results while they run; never block the session on a foreground full-drive scan.
- `du -BG` rounds UP to whole GB. Treat every `1G` row as noise (anything from 1MB to 1GB); only act on entries of 2G or more, and verify any surprising single large file with `ls -la` before recommending deletion.
- PowerShell one-liners passed inline through bash get their `$` variables eaten by bash, producing mangled parse errors. Write the script to the scratch dir and run `powershell -NoProfile -ExecutionPolicy Bypass -File <path>`. Same for python heredocs: bash eats the backslashes in `'\\'`-style literals — write .py files, don't pipe `<<'EOF'` scripts.
- Some diagnostics require an elevated prompt and just fail with access-denied from the session shell: `vssadmin list shadowstorage`, `fsutil volume diskfree`. Don't retry them — hand the user the one-line command to run in an admin prompt.
- `$TMPDIR` in this bash resolves to `/tmp` = `C:\Users\callz\AppData\Local\Temp`, NOT the Hermes scratch dir. Native Windows tools need Windows-style paths — resolve with `cygpath -w` before passing `$TMPDIR`-derived paths to PowerShell/EXEs.
- On a repeat audit of this machine, treat past cleanings as gone: dev caches (npm, uv, yarn, pnpm) regrow to multi-GB between audits. Re-measure every time; never assume an entry was cleaned before.

## Disk space audit procedure

1. Fast overview first: `df -h /c`. Read-only top-level listing: `ls /c/` (spots Windows.old, SWSetup, stray project dirs the user forgot).
2. Launch the incremental scan in the background immediately:
   `scripts/disk_scan.sh <scratch>/out.txt /c/Users/<u>/AppData/Local /c/Program Files ...` via terminal(background=true)
   It appends per-subdirectory results, so partial output is readable at any time (use read_file or `terminal` cat) while it runs. Poll the file between other work.
3. Measure the standard heavy hitters directly (they answer in seconds even on a full disk):
   - System files: `cmd /c "dir /a:hs C:\"` → pagefile.sys, hiberfil.sys, swapfile.sys
   - `AppData\Local\npm-cache`, `AppData\Local\Android` (SDK + emulator images), browser profile dirs (Chrome/CentBrowser/Brave under AppData\Local), `C:\Windows\Installer`, `C:\SWSetup` (OEM driver packages)
   - User media dirs: Videos, Music, Downloads
4. Check for `C:\Windows.old` and shadow-copy storage (needs admin, see above).
5. Full-drive map via WizTree MFT export — this is the PRIMARY method, not a fallback; du on a near-full disk is an order of magnitude slower and a foreground du WILL time out. A 377 GB drive maps to CSV in seconds:
   a. Download portable zip: `https://www.diskanalyzer.com/files/wiztree_<M>_<m>_portable.zip` (look up the current version — scoop's wiztree.json bucket shows the current URL) and unzip it.
   b. Write a PowerShell script file (per the always-on rule) that runs `Start-Process -FilePath <WizTree64.exe> -ArgumentList @('C:', '/export="<win-path>\\wiztree_folders.csv"', '/admin=1', '/exportfolders=1', '/exportfiles=0', '/sortby=size') -PassThru -Wait` and prints the exit code + CSV size. `/admin=1` triggers a UAC prompt — tell the user to click Yes BEFORE launching.
   c. Parse the CSV with python `csv.DictReader`: the file has ONE preamble line before the header — skip exactly one line, DictReader consumes the header itself. Rows: File Name (quoted, trailing backslash), Size (bytes), ... Use `scripts/analyze_wiztree_csv.py <csv> [prefix ...]` for ranked top-level folders and per-prefix child breakdowns.
   d. Kill any superseded background du scan once the CSV lands — a thrashing scan competes for the same starved disk I/O.
6. Report as a ranked table of measured GB values, then a cleanup ladder (below) ordered by space-freed-per-risk. Never recommend deleting anything containing user state (profiles, AVD data, mail stores) without flagging what is lost.

## Cleanup ladder (verified safe — no files or settings lost)

Run highest-yield first; all values below were measured on this machine.

1. Dev package caches, all re-fetch on demand: `uv cache clean` (measured 10.5 GB), `npm cache clean --force` (4.8 GB), `yarn cache clean` (3.8 GB), rattler/conda cache dir `AppData\Local\rattler` (2.6 GB), pnpm store (0.9 GB). ~22 GB combined.
1b. Admin PowerShell: `powercfg /h off` — deletes hiberfil.sys. Loses only hibernate/fast-startup, reversible with `powercfg /h on`. (7 GB here.)
3. `cleanmgr` as admin with all boxes incl. Windows Update Cleanup, then `Dism /Online /Cleanup-Image /StartComponentCleanup` — Microsoft's own supported cleanup. (3–8 GB typical.)
3b. Editor workspace caches: VS Code `AppData\Roaming\Code\User\workspaceStorage` (6 GB) and Cursor `AppData\Roaming\Cursor\User\workspaceStorage` (2.4 GB) hold per-project state for projects that may be long gone — stale entries are safe to clear. Do NOT touch `globalStorage` (extension state, AI chat history).
3c. WSL distro vhdx under `AppData\Local\wsl` (9.7 GB): if the distro is unused, `wsl --unregister <distro>`; if used, compact the vhdx (`wsl --shutdown`, then `Optimize-VHD` or `diskpart compact vdisk`). Never delete the vhdx file directly.
3d. Global npm CLIs `AppData\Roaming\npm\node_modules` (9.1 GB): list `npm ls -g --depth=0` and prune unused CLIs — these are user-installed, confirm before removing.
4. Shadow copies / old restore points via `vssadmin` (admin) — loses rollback history, not files.
5. Pagefile: fixed 8–16 GB instead of system-managed, or move to a second drive.
6. Android Studio → SDK Manager: remove old platforms, emulator system images (`Sdk\system-images`, 10.6 GB) and the NDK (`Sdk\ndk`, 6.5 GB) — all re-downloadable; skip the NDK only if no native build is in flight. AVD dirs (`~\.android\avd`, 30 GB here) CAN hold app data — ask the user which emulators they still use before deleting any.
6b. Mailspring `AppData\Roaming\Mailspring\files` (5.8 GB): cached attachments — strip via Mailspring's own 'remove old attachments', not by hand; mail text survives.
7. Per-browser 'Cached images and files' clear only — bookmarks/passwords/sessions survive.
8. `C:\SWSetup` (OEM extracted driver installers) — safe to delete; installed drivers are unaffected.

## Recycle-bin folder cleanup (user asks to delete project folders/files)

When the user asks to clean up a project directory, default to Recycle Bin deletion (recoverable) over permanent `rm` — say so when reporting. Procedure:

1. List the target dir first and confirm the keep/delete split with the user when the list is long or includes planning docs (`docs/`, PRDs) — `du` on these trees often times out, so skip sizing; deletion decisions rarely need it.
2. Delete via a PowerShell SCRIPT FILE (per the inline-quoting rule above): `[Microsoft.VisualBasic.FileIO.FileSystem]::DeleteDirectory($p,'OnlyErrorDialogs','SendToRecycleBin')` for dirs, `::DeleteFile(...)` for files, looping a list of literal names. Echo RECYCLED/FAILED/MISSING per item and end by listing what remains, so the result is self-verifying.
3. If the VB API throws "This function is not supported on this system" for one folder (others recycle fine), fall back to Shell COM: `$sh = New-Object -ComObject Shell.Application; $bin = $sh.NameSpace(10); $src = $sh.NameSpace((Split-Path $p)); $bin.MoveHere($src.ParseName((Split-Path $p -Leaf)), 4128)` — then re-list the dir after ~20s to confirm it cleared. Do not fall back straight to permanent deletion.
