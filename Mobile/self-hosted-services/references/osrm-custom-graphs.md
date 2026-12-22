# Building custom OSRM graphs (custom Lua profiles) — contract and pitfalls

Validated against osrm-backend v5.27.1 (GHCR image) on a Bangladesh country extract.

## The profile contract (what osrm-extract actually reads)

- The script's RETURN VALUE is the profile table. It MUST contain the handler
  functions: `return { setup = setup, process_way = process_way, process_node =
  process_node, process_turn = process_turn }`. Returning a constants-only table
  (metadata exported for other tooling) gives OSRM zero handlers — every way is
  skipped and extraction dies with `There are no edges remaining after parsing`.
- Declare `api_version = 4` at the top. Legacy undeclared (version 0) mode
  silently mishandles modern profiles: parsing succeeds, ways/relations
  statistics look sane, but routing-relevant processing (restrictions, edges)
  never lands. With v4 declared, turn-restriction relations parse.
- OSRM does NOT auto-apply a default speed. A way whose handler sets
  `result.forward_mode` but leaves `forward_speed` nil gets speed 0 and is
  dropped — with a broad accept filter this is 'no edges remaining'; with a
  narrow one it's silently missing roads. Always set `result.forward_speed` /
  `result.backward_speed` explicitly on every accepted path through
  process_way.
- Require a `highway` tag before accepting a way. Without the guard, every OSM
  way (buildings, walls, land polygons) becomes routable: a country extract
  explodes from ~3M to ~65M edges and the extractor is OOM-killed around 9 GB
  RSS. Stock profiles filter via a highway-type speed table.
- Handlers are global functions in these scripts; the return table references
  them by name. Keep per-file `[ESTIMATE]`/`[FIX]` comment conventions the repo
  uses so reviewer intent stays visible.

## Building

```bash
docker run --rm -v "$DATA_DIR/<profile>:/data" -v "$PROFILES_DIR:/profiles" \
  ghcr.io/project-osrm/osrm-backend:v5.27.1 \
  osrm-extract -p /profiles/<profile>.lua /data/bangladesh.osm.pbf
# then osrm-partition and osrm-customize on /data/<name>.osrm (MLD pipeline)
```

Run profiles SEQUENTIALLY under `nice -n 19` on shared desktop machines, and
cap serving containers (`mem_limit`) — osrm-extract peaks at ~2 GB RSS for a
filtered country graph, several times that with an over-accepting profile.

## Healthchecking osrm-routed

- The image has NO curl and NO wget — any `curl -f http://localhost:5000/...`
  healthcheck fails with 'executable file not found', marking healthy engines
  unhealthy.
- `/healthz` is not served by vanilla osrm-routed (400).
- osrm-routed answers `Connection: keep-alive` — a healthcheck that greps the
  whole response never sees EOF and times out. Read a fixed byte count:
  ```yaml
  test: ["CMD", "bash", "-c", "exec 3<>/dev/tcp/127.0.0.1/5000 && printf 'GET /route/v1/driving/90.41,23.81;90.42,23.81?overview=false HTTP/1.0\\r\\n\\r\\n' >&3 && head -c 20 <&3 | grep -q HTTP"]
  ```
  (`/dev/tcp` is bash-only — the image's /bin/sh is dash, so invoke `bash -c`
  explicitly.)
- Sanity expectation for a country graph: `Processed ~3.3M edges` from a
  ~350 MB South-Asia-sized extract. An order of magnitude off means the
  profile is over- or under-accepting ways.
