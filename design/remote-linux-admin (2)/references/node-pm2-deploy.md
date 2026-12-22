# Node/PM2 service deployment on remote hosts

Validated recipe for deploying a Node.js service (WebSocket/HTTP server) on a LAN Linux box with PM2 and putting it behind Cloudflare Tunnel.

## 1. Toolchain

- Node via NodeSource when the task pins a version: `curl -fsSL https://deb.nodesource.com/setup_22.x | sudo -E bash -` then `sudo apt-get install -y nodejs`. Plain `apt install nodejs` gives the distro version (often too old).
- `sudo npm install -g pm2` — global npm prefix is /usr/local, sudo required.
- `npm ci` postinstall hooks that install git hooks verify with **shellcheck** — `apt-get install -y shellcheck` first or npm ci exits 1 with 'hook(s) failed verification' even though node_modules is fine. `--ignore-scripts` is the fallback, but it also skips patch-package steps — prefer installing shellcheck.

## 2. The dotenv cwd pitfall (the one that eats an hour)

Code that does `import "dotenv/config"` reads **`.env` from the process CWD** — not `.env.local`, not the repo root you *think* it uses. PM2 without `--cwd` starts in whatever dir the command ran in, the server boots, then crashes in a loop with 'DATABASE_URL environment variable is required' and PM2's restart counter hides the real error.

- Always `pm2 start "..." --name <svc> --time --cwd /abs/path/to/repo`.
- Keep `.env.local` (project convention) AND `.env` (what dotenv actually reads) in sync; note which is authoritative in the deploy README.
- If a service crash-loops, read `pm2 logs <svc> --nostream` BEFORE touching anything else — the first thrown error names the missing env var.

## 3. Startup on boot

```
pm2 save                                   # persist process list to ~/.pm2/dump.pm2
pm2 startup systemd                        # prints a 'sudo env PATH=... pm2 startup systemd -u <user> --hp <home>' line
```
Capture the printed `sudo env ...` line into a file and run it via the pty-sudo path. Verify: `systemctl is-enabled pm2-<user>` → enabled (inactive is normal pre-boot). Boot chain: systemd unit → `pm2 resurrect` → saved process list. PM2 also restarts crashed processes live.

## 4. Secrets handling

Collect secrets from the user as `KEY=value` chat lines, inject into the env file with `sed "s/PLACEHOLDER/value/"` (use `|` as delimiter when values contain `/`), `chmod 600`, and prove completion with `grep -c PLACEHOLDER` → 0. Never echo the file back; redact before displaying anything.

- Read the landed value back with `grep KEY .env` and inspect it whole — a value containing a literal ellipsis (`eyJhbG...dgr8`) is TRUNCATED, not abbreviated, and Supabase rejects it with 'Invalid API key' before credentials are ever evaluated. Placeholder-greps stay green on a truncated key; only the readback catches it.
- Supabase's new key system: client keys start `sb_publishable_`, service keys `sb_secret_`. Legacy JWT anon keys still work, but when a project's service key is already `sb_secret_` format, prefer the matching `sb_publishable_` for client bundles.

## 5. Verification chain (all five, in order)

1. Local health: `curl http://localhost:<port>/health`
2. Process stability: `pm2 status` — uptime growing, restart count NOT climbing (a climbing ↺ counter = crash-loop)
3. Public URL through the tunnel: `curl -s https://<hostname>/health` from the CLIENT machine — 200 + valid TLS
4. Database: direct query with the PROJECT'S OWN driver (check `src/db/index.ts` imports first — `postgres` vs `pg` have different SSL behavior; a `pg` test can fail on self-signed certs where `postgres` ssl:'require' succeeds)
5. WebSocket: `node -e` with the `ws` package — connect, expect 'open' within 15s, tolerate no reply when the protocol requires client auth first (open alone proves the endpoint)

A `/health` field showing `"database": {"status": "unknown"}` is often a lazy probe, not an outage — prove DB state with the direct query before reporting failure.

## 6. Ops README

Leave `DEPLOYED-<host>.md` in the repo: what runs, how to restart, where env lives (BOTH files), the update procedure (git pull → npm ci → pm2 restart), and the gotchas encountered.

## 7. Expo web apps (expo export + custom server.js)

- `EXPO_PUBLIC_*` variables are BAKED INTO THE BUNDLE when `npx expo export --platform web` STARTS — Expo reads the dotenv files (.env, .env.local) at process start. Injecting a value into the env file mid-build does nothing: kill the export and rerun it. Runtime secrets, by contrast, only matter when the server process starts, so they never force a rebuild.
- **Metro's transform cache inlines env values and survives full re-exports.** After changing ANY `EXPO_PUBLIC_*` value, rerun the export with `--clear`, or the freshly built dist keeps the FIRST-EVER build's values (placeholders included) no matter what the env file says now. Prove the bake before restarting the service: `grep -rl '<expected key prefix>' dist/client/ | wc -l` must be > 0 and `grep -rc 'PLACEHOLDER_NAME' dist/client/ | grep -v ':0'` must be empty. This check comes before every 'try logging in again' handoff.
- The repo's custom `server.js` (SSR runner via `@expo/server` createRequestHandler) imports no dotenv — under PM2, launch it as `node -r dotenv/config server.js` (with `--cwd <repo>`) so runtime env reaches the API routes. `PORT` and `NODE_ENV` come from the same env file.
- Heap escalation for the export (each step below was individually required before a 184-route/40-screen app exported cleanly on a 15 GB shared desktop box):
  1. Start from the repo's OWN export heap — check package.json scripts (its `check:web-export` used 8192). A guessed 4096 dies with `Reached heap limit Allocation failed - JavaScript heap out of memory`.
  2. Distinguish the two OOMs before acting: JS heap cap says 'Reached heap limit' → raise `--max-old-space-size`; SYSTEM exhaustion shows workers dying with `Aborted (core dumped)` while `free -h` available < 1G → raising the heap just moves the crash.
  3. For system exhaustion: stop idle staging containers first, then add a swapfile — `fallocate -l 4G /home/<u>/.swapfile && chmod 600 && mkswap && swapon`, plus the fstab line. V8 heap caps are hard limits — swap never rescues a too-small heap, and a heap raise never rescues a full RAM budget.
  4. Halve bundler parallelism with `--max-workers 2` — sequential-ish bundling trades minutes for staying under the RAM ceiling.
  5. Remember the wrapper/child kill rule (SKILL.md) before every relaunch: the nohup PID is not the bundler.
  6. Export logs contain NUL bytes from progress bars — `tr -d '\000'` before tailing.
- The build is a detached nohup job polled via its log (route-rendering percent lines are the progress signal).
- NEVER export into the SERVED dist directory: expo export wipes `dist/` at start, so the live admin/API 404s for the entire build window (~25 min on a 15 GB box). Export to a staging dir and swap atomically: `--output-dir dist-staging`, then `rm -rf dist && mv dist-staging dist`, then restart the service. Put the swap before the restart, and never edit an update script while bash is mid-way through reading it (edit line-indexed or wait for the run to finish).
- Add `--clear` to the update script permanently if the app bakes EXPO_PUBLIC_* values: a cache-preserving rebuild silently re-serves stale env, which is exactly the failure users report as 'Invalid API key' after you 'fixed' it.
- One dispatch engine per database: when a deployment brief asks for a service that duplicates an already-running verified process (e.g. a second WebSocket dispatch server on another port), stop and point the new hostname at the existing process instead — two schedulers against one DB double-run jobs and corrupt dispatch state. New hostnames are dashboard routes, not new processes.
- When a brief's env template lists keys the deployment doesn't actually need yet (e.g. payment gateway creds while the product launches free), leave clearly-named non-empty placeholders in place rather than blocking on them — empty values crash strict validators, named placeholders pass and the unused route simply never works.