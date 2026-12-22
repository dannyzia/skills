# Attaching Hermes to the user's own browser

Decision table for "browse as the user", "use my logins", or "use Opera":

| Need | Mechanism | Config / action |
|---|---|---|
| Agent drives the user's installed Opera (or any Chromium-family browser) visibly | CDP debug-profile attach | Launch browser with debug flags, then `browser.cdp_url` |
| Agent borrows the default browser's logins (Chrome/Edge/Brave/Chromium) | Real-profile snapshot | `browser.use_real_profile: true` (+ `real_profile_pin`) |
| Ad-hoc attach to the user's running browser, one session | `/browser connect` (interactive CLI only) | No persistent config |

Precedence (session creation): CDP override (`browser.cdp_url` / `BROWSER_CDP_URL` env) > cloud provider > local. A persistent `cdp_url` silently disables real-profile browsing — never leave both set.

## CDP debug-profile attach (the Opera setup)

1. Launch the browser headed with a DEDICATED user-data dir (PowerShell `Start-Process`):
   `--remote-debugging-port=9222 --user-data-dir=<dir under the Hermes home, e.g. ~/.hermes/opera-debug> --no-first-run --no-default-browser-check`
   Find the binary under `$LOCALAPPDATA/Programs/<Browser>/` or `C:/Program Files/...`.
2. Verify the port: `curl -s http://127.0.0.1:9222/json/version` — must return `Browser` and a `webSocketDebuggerUrl`.
3. Point Hermes: `hermes config set browser.cdp_url http://127.0.0.1:9222`.
4. Verify from a fresh browser_exec session: the UA must carry the target browser's token (`OPR/` for Opera). Plain `Chrome/` alone means it fell back to the bundled Chromium — the port was down.

Why a dedicated user-data-dir is mandatory: Chromium 136+ silently ignores `--remote-debugging-port` on the default profile directory, and launching while the daily instance runs just adds a window to that non-debuggable process. A fresh user-data-dir forces a new process where the port actually listens. The debug profile starts signed out; logins saved inside it persist across restarts, and the user's daily profile is never touched.

If Opera's debug instance is closed, browser tasks cannot attach — relaunch it with the flags above BEFORE any browser work.

## Real-profile snapshot mode (Chrome/Edge/Brave/Chromium only)

- Enable: `hermes config set browser.use_real_profile true`. Pin the source profile with `browser.real_profile_pin "<Profile dir name>"` when several exist — a pin naming a missing directory fails closed (never falls back silently). `use_real_profile` is re-read on every session creation, unlike `headed` (process-memoized) — flipping it needs no restart.
- Windows prerequisite: the browser must be FULLY quit before the snapshot — a running chrome.exe holds the cookie/login databases with a deny-all lock, and background/tray instances ("continue running background apps when closed") count. A locked profile makes the browser_exec call hang to its timeout, so check `(Get-Process chrome).Count -eq 0` first and ask the user to quit the browser rather than killing it. `browser.real_profile_autoclose: true` lets Hermes offer to close it (it never closes automatically).
- `browser.headed: true` applies to the snapshot browser too — it opens a visible window instead of the default headless snapshot.
- Non-Chromium defaults (Firefox) and Opera fail closed with a clear message — use the CDP attach path for those.
- Turning the toggle off deletes the snapshot store on next browser use.

## Finding the default browser and Chrome profiles (Windows)

- Default browser ProgId: `reg query 'HKCU\Software\Microsoft\Windows\Shell\Associations\UrlAssociations\https\UserChoice' /v ProgId` (`ChromeHTML`, `MSEdgeHTM`, `BraveHTML`, `OperaHTML`...).
- Chrome profiles: `%LOCALAPPDATA%\Google\Chrome\User Data\Local State` (JSON) → `profile.last_used` and `profile.info_cache` (directory name → display name). `real_profile_pin` takes the directory name, e.g. `Default`, `Profile 1`.

Reference docs: https://hermes-agent.nousresearch.com/docs/user-guide/features/browser
