# Admin MCP: surface, identity and operational contract

Discovery snapshot: 2026-12-17. Source inspection only; no tests or production calls were executed during discovery.

## Surfaces

| Surface | Entry point | Contract |
|---|---|---|
| TypeScript stdio | `node vendora-admin-mcp/dist/src/stdio.js` | Reads `ADMIN_MCP_TOKEN` and `LARAVEL_BASE_URL` from `.env`. |
| TypeScript HTTP | `POST /mcp/admin`, default local bind `127.0.0.1:8788` | Stateless Streamable HTTP. Caller must send `Authorization: Bearer ...` on every request; `.env` token is ignored. |
| Laravel REST | `/api/v1/admin-mcp/*` | Sanctum, admin identity, method ability, Botble permission, rate limits. |
| Laravel MCP | `POST /api/v1/admin-mcp/mcp` | Only `admin_describe` and `admin_request`. |
| OAuth | `/.well-known/oauth-authorization-server/admin-mcp` and `admin-mcp/oauth/*` | PKCE S256; scopes map to Sanctum abilities. |

The TypeScript bridge is an HTTP client to Laravel; it does not access the database or PHP directly.

## Authentication and authorization chain

1. `auth:sanctum`.
2. `EnsureAdminSanctumUser`: token must resolve to an admin user.
3. `EnsureAdminAbility`: GET requires `mcp:read`; POST/PATCH requires `mcp:write`; DELETE requires `mcp:delete`.
4. System routes/system-gated panel groups additionally require `mcp:system`.
5. Botble admin permission middleware/controller checks apply per route/action. Exact permission is not centrally tabulated for every typed tool; do not infer it.

OAuth consent always includes `mcp:read`; `mcp:write`, `mcp:delete`, and `mcp:system` are opt-in. A missing permission/scope should be reported, not bypassed.

## Rate limits, timeout and pagination

- Laravel: 60 reads/minute and 15 writes/minute per admin id (IP fallback).
- OAuth registration: 20/hour per IP; token endpoint: 60/minute per IP+client.
- TypeScript HTTP timeout: 15 seconds; no automatic retries.
- Common pagination: default 20, max 50. Generic resources max 100; system page-size cap 200. Use live schemas and returned metadata.

## Error/output behaviour

- REST errors carry HTTP status and JSON `{message, code, ...}`.
- TypeScript bridge preserves status/code/message and adds `ok`, `status`, `request_id`; replay may report `idempotency_replayed: true`.
- Network/timeout errors use status 0 and `network_error` or `request_timeout`.
- Remote MCP wraps tool errors in JSON-RPC result content with `isError: true`; JSON-RPC protocol errors use standard error codes.
- A remote endpoint's HTTP 200 JSON-RPC envelope does not imply the underlying admin operation succeeded. Inspect `isError`, `status`, `ok`, and payload.

## Important surface distinction

- TypeScript bridge: 152 typed tools (119 core + 21 panel + 12 SEO).
- Laravel remote MCP: 2 generic tools (`admin_describe`, `admin_request`).
- The bridge has `admin_describe_resources`; do not call the remote endpoint's `admin_describe` on the typed bridge.
- For remote MCP, `admin_describe` is the route catalog. `admin_request` accepts method/path/query/body/dry_run/idempotency_key and is restricted to `/api/v1/admin-mcp/`. Discover the route first; do not fabricate a path.
