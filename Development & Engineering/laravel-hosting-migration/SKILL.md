---
name: laravel-hosting-migration
description: Use when a Laravel site is deployed or migrated over SSH.
---

# Laravel hosting migration (shared hosting over SSH)

## 1. Map both sides before moving anything

- SSH to each server and confirm: actual docroot of the source site, target path, per-host MySQL host from the live `.env` (it often differs from the one in the local repo), and `SHOW GRANTS` for the DB user.
- Check DB create rights with `SHOW GRANTS` before planning the DB move — panel-created DB users typically hold privileges on ONE database only, so a new target DB must be created in the hosting panel (agent-side CREATE fails). Ask the user for the new DB name/user/password before the import step.
- Compare PHP needs vs supply: read `"php":` and `"laravel/framework":` from composer.json, then the AUTHORITATIVE pin in `vendor/composer/platform_check.php` (or the lock's platform block) — composer.json saying `^8.2|^8.3` can still ship a lock requiring `>= 8.3.0`, and the platform check fatals before anything else runs. On shared hosts the CLI default `php` is often an old version while the panel assigns a different (newer) version per site, and `/usr/bin/phpNN` binaries exist for all majors. Tell the user the pinned version to assign to the new site, and boot-test artisan with exactly that `phpNN` before declaring the deploy done.
- Size directories individually (`du -sh app vendor storage public`) instead of the top-level dir — a 3G+ web root makes a single top-level `du` outrun any sane timeout.

## 2. Decide the source of truth

- Never trust folder mtimes or names to judge which copy is current. Diff hashes of a few files known to have changed (`md5sum composer.json` local vs server) to prove whether the live copy is stale relative to the local repo.
- Ask the user which source to deploy: the live copy (what customers see) or the local repo (newest work, possibly with uncommitted changes). This choice changes the entire transfer path.

## 3. Transfer code (Windows git-bash, no rsync)

- Stream the committed tree directly over SSH — it includes `vendor/` when vendor is committed and avoids archiving 700MB+ `.git`:
  `git archive HEAD | ssh host "tar -x -C ~/destdir"` (run in background; it takes minutes).
- Do NOT tar the whole working tree: scanning huge vendor/node_modules trees times out repeatedly.
- Overlay uncommitted work as a second small archive: `git diff --name-only --diff-filter=M HEAD` → `tar czf overlay.tgz -T list`. Use `--diff-filter=M` — a plain diff list includes deleted paths and tar aborts on every one. scp the overlay up, extract AFTER the main archive finishes so it wins.
- Transfer gitignored `platform/plugins/*/vendor` (or equivalent plugin vendor) dirs as their own streamed tar — Laravel plugin ecosystems keep per-plugin vendor dirs outside the root vendor.
- Do not plan a server-side `composer install` for reconciliation: shared-host PHP/CLI mismatches make it churn. If `git diff composer.json` adds a require, stop and check the new package's PHP constraint first.
- A committed `vendor/` is often INCOMPLETE: a local `composer install` adds packages that stay gitignored (polyfills, new deps), and `git status` shows no untracked root entries for them. After streaming the committed tree, count `git ls-files -oi --exclude-standard -- vendor` — if large, the server vendor will fatal in autoload with missing package files. Stream the delta: `git ls-files -oi --exclude-standard -z -- vendor > l.lst && tar czf delta.tgz --null -T l.lst` (build it as a BACKGROUND job — Windows tar over tens of thousands of files exceeds any foreground timeout), scp up, extract over the server vendor. Also `git ls-files -d -- vendor` lists packages deleted locally — remove those paths server-side so autoload never references ghosts.
- Never overlay working-tree composer metadata (`vendor/composer/installed.json`, `installed.php`, `composer.lock`) onto a vendor tree that is missing its untracked delta — the generated autoload then requires files that were never shipped. Ship vendor as one consistent set: committed tree + untracked delta + overlay metadata together, then boot-test.
- Shared hosts kill long single-stream SSH transfers (connection reset mid-`git archive`) AND rate-limit rapid reconnects (per-file loops trigger resets). Resume per top-level entry: loop `git ls-tree --name-only HEAD`, `git archive HEAD -- <entry>` each, ~10s sleep between chunks, ≥30s retry backoff. Exclude tracked secret backups (`.env.backup.*`) from resume chunks. A gzip stream needs remote `tar -xz`; plain `tar -x` only works for git archive's uncompressed output.

## 4. Storage, .env, database

- Take uploads from the LIVE site (`storage/app/...`, `public/uploads`), never from the repo — DB rows reference image paths that exist only on the live filesystem. Fresh-copy the framework skeleton (`storage/framework/*` caches, sessions, views) instead.
- Craft the new `.env` from the live one server-side (grep the keys, never print passwords): change `APP_URL` to the new origin and the `DB_*` block to the new DB. Keep `APP_ENV=production`.
- After swapping APP_URL, grep the crafted `.env` for OTHER origin-forcing keys (e.g. `FORCE_ROOT_URL`) — CMSes use them to stamp every generated asset/link with an absolute domain, and a stale one keeps the whole page pointing at the OLD domain even though APP_URL is correct. DB rows can also hold absolute old-domain URLs (theme options, media, emails): search the likely tables with `LIKE "%<olddomain>%"` and replace asset URLs, but leave email addresses alone.
- Shared-hosting panels often map a new site's docroot to the PROJECT ROOT, not `/public`. A root `.htaccess` must then do two things or you ship a vulnerability: block dotfiles (`RewriteRule (^\.|/\.) - [F]` — otherwise `.env` with DB credentials is publicly downloadable) and rewrite into `public/` with a loop guard (`RewriteCond %{REQUEST_URI} !^/public/` before `RewriteRule ^(.*)$ public/$1 [L]`) — an unguarded rewrite re-prefixes `public/` on every internal pass and ends in Apache 500. Non-committed runtime dirs (`public/themes`, `public/vendor`, `public/storage`) also live only on the live site — copy them from there, diffing `ls` of both public/ trees to find what is missing.
- Dump/import with the mysql client on the box itself: `mysqldump -h <dbhost> -u <user> -p"$PASS" --single-transaction <db> | mysql -h <dbhost> -u <user2> -p"$PASS2" <newdb>`. Pull the password into a shell var from the live `.env` on the remote side; never echo it into output.
- Verify the import by comparing `COUNT(*) FROM information_schema.tables` on both schemas — a `mysqldump | mysql` pipeline reports the LAST command's exit code (and `$?` after a `| grep -v` filter is grep's), so exit codes lie.
- Finish with the site's real PHP binary, not CLI default: `phpNN artisan optimize:clear`, `phpNN artisan storage:link`, and check `bootstrap/cache` + `storage` are writable.

## Pitfalls hit in practice

- phpdotenv truncates unquoted `.env` values at `#` — a password like `@DELL123dell#` silently loses the `#` (mysql CLI + raw PDO work, the app gets Access denied). Always wrap DB passwords containing `#`/spaces in double quotes in the crafted `.env`, then verify via a bootstrap script that `DB::table(...)->count()` works through the app.
- Shared hosts reset long single SSH streams mid-transfer. Stream per top-level entry (`git ls-tree --name-only HEAD`) with `sleep 10` between chunks, 3-4 retries with 30s backoff, and `ServerAliveInterval=20`. Expect local DNS outages to burn retries (`Could not resolve hostname`) — they recover on retry.
- Do not mix: `git archive HEAD` vendor + working-tree `installed.json`/`autoload_*` overlay breaks if the local vendor tree is itself inconsistent (partially deleted packages). Check the autoload actually resolves (`php artisan optimize:clear` boots) and if broken, restore `vendor/` fully from HEAD chunks — never from the broken working tree.
- Vendor deltas: untracked+ignored vendor files = `git ls-files -oi --exclude-standard -z -- vendor` (tar with `--null -T`); locally-deleted paths to prune server-side = `git ls-files -d -z -- vendor` + `xargs -0 -r rm -rf`. Windows tar over 40k files exceeds foreground timeouts — build archives in background jobs.
- Streaming a gzipped tar needs `tar -xz` on the remote; `git archive` output is plain tar (`tar -x`). Mismatching the flag wastes a whole transfer.

## 5. DNS and go-live

- A subdomain on external DNS (commonly Cloudflare) needs BOTH a panel subdomain mapping to the docroot AND an A record at the DNS provider. Start DNS-only (grey cloud) so the host's own certificate serves the domain; proxy after TLS is confirmed.
- Shared-hosting origin certificates are NOT instant — the site serves cert-invalid until the host's AutoSSL runs, sometimes days. When the user needs the browser padlock immediately, the fast path is flipping the Cloudflare proxy on (orange cloud) with zone SSL mode `Full`: Cloudflare serves its own valid edge cert at once, and the origin cert becomes a non-issue. Confirm with a STRICT curl (no `-k`) — `ssl_verify_result: 0` is the pass signal; `-k` hides the whole problem.
- Shared-hosting edge IPs cache aggressively and may serve OTHER sites' cached pages for a brand-new Host header (plausible-looking homepage from a sibling app, stale asset URLs). Before debugging app-side symptoms on a freshly created vhost, re-test with a unique `?cachebust=NNN` query string — if the anomaly vanishes, it was edge cache, not your code.
- Verify go-live by curling the new URL over HTTPS after DNS resolves; NXDOMAIN before the record exists is expected, not a failure of the deploy.

See references/stackcp-hostnin.md for the concrete server layout and credentials paths on the user's StackCP/Hostnin box.
