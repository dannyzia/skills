# Exposing a local service via the chromebox Cloudflare Tunnel

## Context

The chromebox runs a token-based cloudflared as a system service (`cloudflared.service`, `tunnel run --token ...`). Token-run tunnels are REMOTELY managed: ingress/hostnames are configured in the Cloudflare dashboard, not in local config files. There is no local config.yml and no local `cloudflared tunnel list` (no origin cert). The Cloudflare account password is NOT vaulted (user declined) — the user logs in manually in the Opera debug-profile window, then the agent drives the dashboard.

## Procedure

1. **Open the dashboard.** Launch the Opera debug instance (recipe in the browser-automation skill) and go to `dash.cloudflare.com` → Zero Trust → Networks → Tunnels. The user logs in if asked (never type their password yourself; offer `browser_vault_save_login` once, and if declined, hand the login to them).
2. **Add the route.** Open the tunnel (e.g. dse-tunnel) → **Routes** tab → **Add route** → 'Published application'. New UI: subdomain + domain + service URL fields; DNS record is auto-created on save. Service URL for a compose web stack: `http://localhost:<port>`.
3. **Force HTTPS zone-wide.** Zone → SSL/TLS → Edge Certificates → enable **Always Use HTTPS**. Without it, mobile browsers may load the site over plain http and auth apps reject the non-https Origin with 'Invalid origin'. Verify from outside: `curl -s -o /dev/null -w "%{http_code} %{redirect_url}" http://<host>/<path>` must show 301 → https.
4. **Point the app at the new origin.** In the stack `.env`: set the auth URL trio (`BETTER_AUTH_URL`, `WEB_ORIGIN`, `API_URL`) and the host var (`RAKAZO_HOST`-style) to the https URL, set the signup allowlist, `cp .env .env.bak-<date>` first, then `docker compose --env-file .env -f <file> up -d` to recreate with new env.
5. **Verify end-to-end from another machine:** `curl -L https://<hostname>/` → expect the app's HTML and HTTP 200; then a wrong-credential POST to the sign-in endpoint should return 401 (not 403 — 403 means origin still not trusted). Confirm containers healthy: `docker compose ... ps`.
6. **Document** the route, the DNS record, and the .env diff in the stack's local README (installer scripts can overwrite compose/.env — the README is the re-apply checklist).

## Dashboard-driving notes

- Screenshots are downscaled — take click coordinates from `getBoundingClientRect()` via `js()`, never from the screenshot image (see browser-automation skill).
- Verify dashboard saves by reloading: a 'Save' click with no toast may not have landed; JS `.click()` the button and confirm the `[role=alert]` toast, then reload and re-read the field.
- Heavy SPA pages can make the harness daemon time out on `js()`/screenshots (5s/60s IPC timeouts). Recover: `taskkill //IM opera.exe //F`, relaunch the debug profile with the 9222 flags, poll `/json/version` until stable, reopen the page — saved state persists (it is server-side).
- The 'Welcome to the app dashboard' modal intercepts all clicks on the Meta app dashboard — close it (X at true coords) before anything else.

## Pitfalls

- Adding a domain to the app's 'App Domains' field does NOT authorize OAuth dialog redirects. If the Facebook Login product exists on the app, the dialog validates against 'Valid OAuth Redirect URIs' in the product configuration only — validated repeatedly. Prefer each provider's own hosted token flow (e.g. Graph API Explorer's Generate Access Token) over hand-built `dialog/oauth` URLs.
- `curl` from the chromebox to the public hostname works (hairpin via Cloudflare) but proves nothing about LAN reachability; test from the laptop.
- Token-run tunnels cannot be inspected locally (`tunnel list` fails without an origin cert) — read the route table from the dashboard Routes tab instead.
