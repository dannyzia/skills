# StackCP / Hostnin box (vendorabd + others)

One shared-hosting account hosts several sites; treat it as a multi-site box, not a single-app server.

## Access

- SSH: `ssh indigobangladesh.com.bd@ssh.gb.stackcp.com` (key auth works from the Windows box; BatchMode=yes is safe).
- Home: `/home/sites/34b/8/800abb2537`. Site docroots: `~/vendorabd.com` (vendorabd.com, ~3G), plus per-app dirs under `~/public_html/` (e.g. `public_html/shugomall` for shugomall.digital-papyrus.com).
- digital-papyrus.com DNS lives on Cloudflare (tessa/lex NS); its subdomains only reach this box via an A record to `185.151.30.212` (StackCP edge IP for this account).

## MySQL

- Hosts seen: `sdb-90.hosting.stackcp.net` (live vendorabd DB) and `mysql.gb.stackcp.com` (same cluster family). Read the live `.env` for the authoritative host/user.
- Existing DB: `vendorabd_maindb-3531313977e3`, user `admin-e43b` — grants limited to that single DB (no CREATE). New databases must be created in the StackCP panel; names/usernames carry a `-xxxx` hash suffix the user must paste back.

## PHP / tooling

- CLI `php` defaults to 8.0; real binaries at `/usr/bin/php80` … `/usr/bin/php85`. Per-site PHP version is set in the panel, so a site can run 8.2+ while CLI says 8.0 — always invoke artisan with the explicit `phpNN` the site uses.
- Composer: `/usr/local/bin/composer`.

## VendoraBD → shugomall migration (COMPLETED 2026-11-10, smoke-tested)

- Source of truth: local repo `D:/My Projects/Future Projects/Multivendor eCommerce/VendoraBangladesh` (Laravel 12). Live `~/vendorabd.com` is the older December build. `.htaccess` files are CRLF.
- Deployed state: `~/public_html/shugomall` = HEAD (Feb 6) + 40-file uncommitted auction/rfq overlay; vendor = full HEAD tree restored via chunked `git archive HEAD -- vendor/` (the vendor delta/prune approach was tried first but the LOCAL vendor tree is itself inconsistent — partially deleted botble packages, stale autoload — never ship from it). public/themes (7.9M), public/vendor (42M) and uploads (`public/storage` real dir, 35M + `storage/app`) copied from live. DB `shugomall-3530323719ef` @ `sdb-61.hosting.stackcp.net`, user `shugomalladmin`, pass `@DELL123dell#` (MariaDB 10.11), 190/190 tables verified; app-level query test passes on php85.
- Panel docroot is the PROJECT ROOT (not /public), so root `.htaccess` MUST keep: dotfile block `RewriteRule (^\.|/\.) - [F]` (else `.env` is publicly downloadable) + guarded rewrite `RewriteCond %{REQUEST_URI} !^/public/` before `RewriteRule ^(.*)$ public/$1 [L]` (unguarded loops → Apache 500).
- `.env` gotchas vs the vendorabd original: `FORCE_ROOT_URL` must be the shugomall domain (was missed first — every asset URL stayed absolute to vendorabd.com); DB password containing `#` must stay double-quoted or phpdotenv truncates it (CLI mysql + raw PDO succeed while the app gets Access denied — classic misleading symptom).
- PHP: panel 'Change PHP Version' is package-wide (currently 8.5, boot-tested OK; composer platform_check demands >= 8.3 — php82 rejected). CLI default is still 8.0 — invoke `php85`/`php83` explicitly.
- StackCP edge (185.151.30.212) served OTHER sites' cached pages for the new Host before the vhost existed (fake "Ride" homepage, vendorabd asset URLs) — distrust odd first responses; re-test with a `?nocache=` query string.
- Leftovers: TLS verified 2026-11-10 via Cloudflare proxy (orange cloud on the shugomall A record, zone SSL mode Full) — strict curl cert check passes (200, ssl_verify_result 0); StackCP AutoSSL for the origin cert may still be pending, harmless behind the proxy. Dev cruft from HEAD still in web root (`database.sql`, `PRD.txt`, `PROMPT.md`, `check_*.php`, `fix_*.php`, `test_*.php`, `Screenshot/`); 7 settings rows contain `contact@vendorabd.com`-style EMAILS — intentionally NOT replaced (they're addresses, not asset URLs).
