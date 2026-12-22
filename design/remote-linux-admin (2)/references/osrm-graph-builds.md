# OSRM graph builds & service (custom country routing)

Validated recipe for compiling custom MLD graphs (car/bike/CNG) with per-repo lua profiles and serving them as loopback Docker engines.

## Lua profile contract (read before touching any custom profile)

- The script's RETURN VALUE is the handler table — it must include `setup`, `process_way`, `process_node`, `process_turn`. A return table of only constants means OSRM runs with zero handlers: parsing 'succeeds', then `There are no edges remaining after parsing`.
- Declare `api_version = 4` at the top. Undeclared = legacy v0 mode, which silently mishandles the whole profile: parse completes, zero usable edges, and turn restrictions read 0. Adding v4 alone can flip a dead profile live.
- OSRM drops ways whose computed speed/duration is 0 as non-edges. Every way the handler accepts must end up with forward/backward speed — via an explicit assignment or a mechanism proven to apply. `default_speed` sits in the stock profiles' TABLE (handlers read it explicitly); putting it in the `properties` block does nothing under legacy v0. Belt-and-braces: assign explicit fallback speeds in the default branch of `process_way`.
- Guard `if not <highway tag> then return end` at the TOP of process_way. Without it every OSM way (buildings, walls, landuse) becomes routable: a 12.8M-way country extract → 65M edges → osrm-extract OOM-killed at ~9 GB RSS on a 16 GB box. Stock car.lua accepts ~1.5M ways / 3.3M edges / 2.1 GB peak. dmesg `oom-kill ... task=osrm-extract` is the tell.
- When a build fails, run the CONTROL first: `docker run --rm -v <datadir>:/data IMAGE osrm-extract -p /opt/car.lua /data/<file>.osm.pbf` — the stock profile ships inside the image at `/opt/car.lua`. Stock edges > 0 proves the PBF and environment are fine and the custom profile is the defect; bisect its differences from stock instead of theorizing.

## Build procedure

- One profile at a time (`nice -n 19`) on shared desktop boxes; scripts usually accept `DATA_DIR` / `PROFILES_DIR` env overrides — point them at the filesystem with room (graphs ≈ 800 MB per vehicle profile for a Bangladesh-size extract; keep 3× that free for partition/customize intermediates). Before starting, free RAM deliberately on a busy box: stop idle staging stacks and confirm swap exists (see SKILL.md memory rule) — osrm-extract peaks past 2 GB on stock profiles and 9 GB+ on a broken one.
- Success evidence: per-profile 'compilation completed successfully', zero 'edges remaining' / 'error' lines, and sane graph dir sizes (all three ≈ equal). A graph dir at exactly the PBF size means extraction output is missing.
- Stale root-owned intermediates from failed runs are overwritten by the next run — no cleanup pass needed between attempts.

## Serving & healthchecks

- Vanilla `osrm-routed` has NO `/healthz` (it 400s), and the osrm-backend image ships no curl/wget. Healthcheck that works:
  ```yaml
  test: ["CMD", "bash", "-c", "exec 3<>/dev/tcp/127.0.0.1/5000 && printf 'GET /route/v1/driving/90.41,23.81;90.42,23.81?overview=false HTTP/1.0\\r\\n\\r\\n' >&3 && head -c 20 <&3 | grep -q HTTP"]
  ```
  Two traps: `CMD-SHELL` runs dash, which has no `/dev/tcp` — invoke bash explicitly; and NEVER read the whole response (osrm-routed answers `Connection: keep-alive` and never EOFs, so a stream-grep hangs until the timeout flaps the container unhealthy).
- End-to-end proof is a real route request from the host: `curl -s "http://127.0.0.1:<port>/route/v1/driving/<lng>,<lat>;<lng>,<lat>?overview=false"` → `"code":"Ok"` with plausible distance/duration.
- Bind ports to 127.0.0.1, `mem_limit` ~1.2g per engine, mount graphs `:ro`; point the compose at the real graph directory (an `/opt/<x>` symlink onto a bigger fs works, or reference the home path directly in the volumes).
- PBF downloads from Geofabrik can crawl (~2 MB/min) — start the download detached and poll; the extraction itself is fast (45–60 s per profile for Bangladesh on 8 cores).
