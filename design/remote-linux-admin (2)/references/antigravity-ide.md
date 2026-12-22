# Antigravity IDE on the Linux box

Maintaining the standalone Google Antigravity IDE (a VS Code fork, NOT the separate 'Antigravity App' product) installed at `/opt/antigravity-ide` on zia-chromebox, over SSH.

## Builds and download URLs

- Download page: https://antigravity.google/download — scrape its HTML (`curl -s ... | grep -oE 'href="[^"]*"'`) for the direct link; the rendered page text does not show them. Each product card carries its OWN version badge (they are unrelated numbers); the darwin download links generalize to Linux by swapping `darwin-arm`/`darwin-x64` for `linux-x64` in the URL — probe with `curl -sIL` for a 200 before downloading.
- Standalone IDE (this one): `https://edgedl.me.gvt1.com/edgedl/release2/j0qc3/antigravity/stable/<ver>-<build>/linux-x64/Antigravity%20IDE.tar.gz` (~190 MB tarball, ~700 MB extracted — check `df -h` on the target fs first).
- A second product, the 'Antigravity App' (hub/launcher for the IDE), lives at `https://storage.googleapis.com/antigravity-public/antigravity-hub/<ver>-<build>/linux-x64/Antigravity.tar.gz` — a different application the user may NOT mean when they say 'antigravity'. Confirm the product before downloading; do not substitute it for the IDE.

## Version and install layout

- App release: `ideVersion` in `<install>/resources/app/product.json` (the `version` field is the Code base and can be identical across Antigravity releases; build date is in `date`). Two installs can coexist with the same Code `version` — check `ideVersion` in EACH before claiming which is which.
- Launcher: `/usr/share/applications/antigravity-ide.desktop` → `/opt/antigravity-ide/antigravity-ide`; survives updates untouched.
- The IDE spawns its own agent backend `~/.gemini/bin/agy` and auto-installs extensions into `~/.antigravity-ide/extensions`.
- User-writable home install (when the root fs is tight or sudo is not available in the moment): extract to `~/antigravity-ide/`, write the launcher into `~/.local/share/applications/` instead of `/usr/share/applications`, and copy the icon out of the bundle to `~/.local/share/icons/`. The app runs fine even though `chrome-sandbox` cannot be chowned root without sudo — but hand the user the two commands (`sudo chown root:root <install>/chrome-sandbox && sudo chmod 4755 <install>/chrome-sandbox`) so they can fix the sandbox in one paste. If an older root-owned copy still sits in `/opt`, name BOTH versions in the report — the user sees the old one's window and reports 'the installed version' from it.

## Update procedure

1. Scrape the download page, compare the remote `ideVersion` against the latest linux-x64 build.
2. Download to `/tmp`, extract, verify the extracted `product.json` says the expected `ideVersion` BEFORE touching the install.
3. Check the IDE isn't running; if it is, ask the user before closing (unsaved editor work).
4. Swap via the background-pty sudo path (SKILL.md step 4): old dir → `/opt/antigravity-ide.bak-<oldver>`, new dir → `/opt/antigravity-ide`, `chown -R root:root`, `chmod 4755 chrome-sandbox`.
5. Launch the app for real on the box (DISPLAY=:0), confirm processes are up AND run the triage checks below — processes up is not proof the agent chat works. Keep the `.bak` until the user confirms the IDE is usable; if the disk forces earlier deletion, say so and get consent — the backup is the only rollback (old builds are not on the public download page, only the latest is).
6. Before any swap, ensure exactly ONE agent backend will run: stale `agy --hub` processes survive app restarts and update swaps, and multiple hubs fight over the UI (dead chat box, erratic responses). `pgrep -af 'agy --hub'` and kill strays first; if several launches already happened, a clean reboot of the box is the reliable reset.

## User data (never touched by a /opt swap)

- Settings/UI state: `~/.config/Antigravity IDE/`
- Extensions: `~/.antigravity-ide/extensions`
- Agent conversations: `~/.gemini/antigravity-ide/conversations/<uuid>.db` (sqlite: `trajectory_meta`, `steps` — steps row count ≈ conversation size), mirrored to `~/.gemini/antigravity/conversations/` by the agy backend

## Post-update triage: 'my conversations are gone'

The conversation stores survive updates intact — an empty list in the UI is display/auth, not data loss. Check in this order:

1. Sign-in: an update regenerates `~/.config/antigravity/credential-user-scope`; if the panel shows a sign-in prompt, re-auth with the SAME Google account.
2. Grouping: newer releases group conversations under their Projects instead of a flat list — the old chats sit inside the project they belonged to; the Ctrl+K conversation picker finds them.
3. Proof of intact data: list `~/.gemini/antigravity-ide/conversations/*.db` with sizes and mtimes, and read a DB read-only (`sqlite3 'file:<db>?mode=ro'`) to show `steps` row counts before claiming anything is lost.

## Post-update triage: the chat box is dead / won't accept input

Diagnose from the newest log dir `~/.config/Antigravity IDE/logs/<ts>/` before blaming the update:

1. Auth: read `auth.log` — the state machine ends in `signedIn` on success. Signed-in auth rules out credentials; the chat backend is the suspect.
2. Backend: read `window*/exthost/*/2-Antigravity.log` for `[LAUNCH]` lines. Healthy = `Server at http://127.0.0.1:<port> is READY`. Broken = `[LAUNCH ERROR] Server process exited unexpectedly`.
3. Known crash-loop: the backend repeatedly logs `failed to read standalone project file: .../projects/outside-of-project.json`. Fix by writing a valid file matching the schema of its siblings in `~/.gemini/config/projects/` (`{"id": "outside-of-project", "name": "outside-of-project", "projectResources": {"resources": []}}`), then fully restart the IDE.
4. Multiple hubs: `pgrep -af 'agy --hub'` — more than one instance (one per app launch, surviving across launches) means they are fighting; kill all or reboot the box, then start the IDE once.
5. Remote reboot = the background-pty sudo path (SKILL.md step 4) with `sudo reboot`; the box takes several minutes to come back — poll with ping before ssh, and expect the hostname alias to fail DNS while the IP works.
6. Only after these fail, offer rollback — and note the `.bak` may already be gone if it was reclaimed under disk pressure; the rollback build must be found by URL first.
