---
description: "Use for self-hosted docker services and tunnel exposure."
name: self-hosted-services
version: 1.0.0
author: Hermes Agent + Teknium
license: MIT
metadata:
  hermes:
    tags: [self-hosting, docker, cloudflare, chromebox, better-auth]
    related_skills: [browser-automation, remote-linux-admin]
---

# Self-hosted services (chromebox)

## When to use

Any task that deploys, updates, exposes, or debugs a docker-compose service on zia-chromebox (currently rakazo), publishes it through the chromebox Cloudflare Tunnel, or debugs sign-in/auth problems on those services.

## Standing rules

- SSH as `ssh zia@zia-chromebox` — the bare alias logs in as the wrong user and fails with publickey.
- One command form for compose stacks that carry their own `.env`: `docker compose --env-file .env -f <file>.yml <cmd>` run from the stack directory. Plain `docker compose ps/logs` without `--env-file` reads the wrong config.
- Diagnose from the server, never from the client error text. Auth failures (401/403/429) and origin rejections land in the API container's logs: `docker compose --env-file .env -f <file>.yml logs --tail=N api` and grep for the status code or 'Invalid origin' BEFORE forming a hypothesis. Client-facing error strings are generic ('invalid login' can be wrong password, OR a 403 origin rejection, OR an unverified-email gate).
- Verify every change end-to-end with `curl -s -o /dev/null -w "%{http_code}"` against the real URL from a different machine (this laptop), not just on the host — loopback success hides bind/firewall/origin problems.
- Before editing a stack's `.env`, `cp .env .env.bak-<date>` — several of these stacks regenerate/overwrite files on update, and the backup is the only rollback.
- Anything changed in a compose file that the installer owns (ports, resources) must be re-appliable: write the exact edit into the stack's local README so the next `install-images.sh` doesn't silently revert it.

## Healthchecks on minimal docker images

- Minimal service images (osrm-backend, most C/C++ runtimes) ship NO curl/wget — a `curl -f` healthcheck fails with `exec: "curl": not found` regardless of service health. Probe with bash's builtin TCP device: `test: ["CMD", "bash", "-c", "exec 3<>/dev/tcp/127.0.0.1/<port> && ..."]`.
- `/dev/tcp` is a bash feature, not POSIX: compose runs CMD-SHELL through /bin/sh (dash), which fails with 'cannot create /dev/tcp: Directory nonexistent'. Always use `["CMD", "bash", "-c", ...]`, never CMD-SHELL, for /dev/tcp probes.
- Servers answering with `Connection: keep-alive` never close the socket — `grep -q <token> <&3` blocks until the healthcheck timeout. Read a fixed byte count instead of draining the stream: `head -c 20 <&3 | grep -q HTTP`.
- A 400 on the intended probe path may mean the path simply does not exist (vanilla osrm-routed has no /healthz despite runbooks claiming one) — test the probe from the HOST against the mapped port before wiring it into compose.
- Test the exact healthcheck command with `docker exec <container> bash -c '...'` before trusting a green status; the compose test array and the shell it invokes differ in ways the status line hides.

## Auth apps (Better Auth and similar)

- The auth URL trio (`BETTER_AUTH_URL`, `WEB_ORIGIN`, `API_URL`) defines the ONLY trusted origins. Changing the public URL without updating the trio breaks sign-in from every other address: the API rejects with `Invalid origin` 403, which the UI shows as 'invalid login'. Do not conclude 'wrong password' from that error — read the API log line.
- After changing the auth URLs, users must sign in fresh at the new origin; old sessions are cookie-bound to the old domain. Say so explicitly or it reads like data loss.
- A single-origin config means exactly that: loopback/localhost sign-in stops working once the trio points at the public domain. There is no second trusted-origin knob in these apps — pick the canonical URL and point every client (including the host machine's own shortcut/autostart script) at it.
- Apps behind a tunnel see no client IP: Better Auth warns and rate-limits all clients as one shared bucket. Expect login rate-limit weirdness after several failed attempts; restarting the API container clears it.
- Email-verification gates are hard blockers when the stack has no SMTP configured — the verification email can never arrive. Fix by marking the account verified directly: `docker exec <postgres-container> psql -U <user> -d <db> -c "UPDATE \"user\" SET \"emailVerified\" = true ..."`. Longer term, set `SMTP_URL` so resets/invites work.
- Lock down signup BEFORE exposing publicly: set `SIGNUP_ALLOWLIST` (verified against the ACTUAL account emails in the DB — user-supplied email lists may not match) and keep the pre-change `.env` backup.

## Startup / autostart

- Stack persistence = `docker inspect -f '{{.HostConfig.RestartPolicy.Name}}'` on every container returning `unless-stopped` + `systemctl is-enabled docker` = enabled. Verify both; do not assume the installer set them.
- Desktop auto-open of the UI: drop a validated `.desktop` file in `~/.config/autostart/` (`desktop-file-validate` must pass) that runs the stack's health-check-and-open script. Point it at the CANONICAL public URL, not a loopback URL that auth no longer trusts.

## Known deployments (durable state)

- **ride-utils-server** (dannyzia/ride, branch implementation): PM2 process `ride-utils-server` on :3001, public https://ride-utils-server.digital-papyrus.com (dse-tunnel). Node 22 + PM2 + shellcheck required. Env in BOTH `~/Ride/.env` and `.env.local` (code uses `dotenv/config`, reads `.env` from cwd — start PM2 with `--cwd /home/zia/Ride`). Ops: `~/Ride/DEPLOYED-CHROMEBOX.md`.
- **ride-api + Admin Panel** (same dannyzia/ride repo): Expo web export served by repo `server.js`. Build from repo root with `NODE_OPTIONS="--max-old-space-size=6144" npx expo export --platform web --max-workers 2`, with the box's 4G swapfile active and dpMaps staging containers stopped for the build window. Heap alone does not save it: 4096 OOM-crashed the JS heap, 8192 still OOM-aborted system-wide ('Aborted (core dumped)', libc frames) — Docker stacks + desktop apps leave only 3-6 GB real RAM on the 15G box, and peak scales with worker count. a surviving prior export's node children make load exceed 200 — verify old ones dead before rebuilding). Serve via `pm2 start server.js --name ride-api` on :10000 — server.js has no dotenv, so preload env (`node -r dotenv/config server.js`) or export it into the PM2 env. Env lives in the same `~/Ride/.env`/`.env.local` pair as the WS server. PENDING: Cloudflare dashboard routes api.digital-papyrus.com→localhost:10000 and ws.digital-papyrus.com→localhost:3001 — 3001, NOT 4000: one dispatch server already public; a second doubles its schedulers against one DB. PortPos keys intentionally left as placeholders — service launches free, no charging.
- **dpMaps staging** (dannyzia/ride repo subproject `~/Documents/My Projects/dpMaps`): OSRM car/bike/CNG MLD engines on 127.0.0.1:5001/5002/5003 (`docker-compose.osrm.staging.yml`, mem_limit 1.2g, graphs `/home/zia/dpmaps/data`), MeiliSearch :7700, Redis :6379 (both loopback-only, Meili has NO master key — never expose without adding one). Graph builds are nice-19 sequential. Shadow-mode DB (postgres+postgis, migrations, POI ingest) NOT yet deployed. Profile-Lua contract pitfalls and ops runbook: `references/osrm-custom-graphs.md` + repo `DEPLOYED-STAGING.md`.

- **rakazo** (elie222/rakazo, docker images): `~/rakazo` on zia-chromebox. Web/UI https://rakazo.digital-papyrus.com (Cloudflare dse-tunnel route → localhost:5173) and http://100.111.242.22:5173 (Tailscale; compose publishes 5173 on 0.0.0.0 — re-apply the ports-line edit after `install-images.sh`). Login only at `/sign-in` (landing page shows just Sign up). Auth trio = the https domain; `SIGNUP_ALLOWLIST` = Zia's 4 emails; no SMTP yet. Autostart: `~/.config/autostart/rakazo.desktop` → `open-rakazo.sh`. See `references/cloudflare-tunnel.md` for how the exposure was wired.
- **Meta app "dP Relay Bot"** (Callzr@gmail.com developer account): App ID `28833836022903040`, use case 'Manage everything on your Page' with pages_show_list, pages_manage_posts, pages_read_engagement, pages_manage_engagement, pages_read_user_content, pages_manage_metadata all 'Ready for testing' (standard access — valid for Pages the account administers, no App Review). App Domains: developers.facebook.com + rakazo.digital-papyrus.com. PENDING: generate the user token (Graph API Explorer → Generate Access Token → consent), exchange for the dprelay Page token, extend to long-lived (needs App secret via the Show button — requires the user's Facebook password typed by them), then add as a custom tool in rakazo Integrations. OAuth dialog redirects REQUIRE the redirect URI whitelisted under the Facebook Login product — App Domains alone is NOT sufficient (validated repeatedly); drive the Explorer's own Generate flow instead of hand-building dialog URLs. Token mechanics: `references/meta-token-flow.md`.

## Exposing a service publicly

Tunnel routes live in the Cloudflare dashboard (remotely-managed token tunnel — nothing to edit on the host). Full recipe incl. driving the dashboard via the Opera debug profile, zone-wide Always Use HTTPS, and the .env URL swap: `references/cloudflare-tunnel.md`.
