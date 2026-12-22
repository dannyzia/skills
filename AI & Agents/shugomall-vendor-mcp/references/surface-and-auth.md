# Vendor MCP: surface, identity and operational contract

Discovery snapshot: 2026-12-17. Source inspection only; no tests or production calls were executed during discovery.

## Surfaces

| Surface | Entry point | Contract |
|---|---|---|
| TypeScript stdio | `node vendora-vendor-mcp/dist/src/stdio.js` | Reads `VENDORA_VENDOR_API_TOKEN` and upstream URL from `.env`. |
| TypeScript HTTP | `POST /mcp/vendor`, default local bind `127.0.0.1:8789` | Stateless Streamable HTTP; bearer required; token verified against `/health` and cached 30 seconds; per-IP/token rate limits; optional Host/Origin allowlists. |
| Laravel REST | `/api/v1/vendor-mcp/*` | Sanctum, vendor-store binding, vendor ability and throttles. |
| Laravel MCP | `POST /api/v1/vendor-mcp` | Tools + resources + prompts; each tool call is dispatched to the REST routes using caller token. |
| OAuth | `/.well-known/oauth-authorization-server` and `oauth/*` | PKCE S256; default `vendor:read`; opt-in scopes; `offline_access` is not an ability. |

## Token-to-store binding

`EnsureVendorSanctumStore` resolves a Vendor token, or a Customer token with `is_vendor=true`, applies `VendorAccessPolicy`, loads the Vendor's store and binds it to the request/container. A normal customer token is rejected.

`VendorContext::store($request)` is the controller's store accessor. Vendor tools do not accept `store_id`, `vendor_id` or `customer_id` as tenant selectors. Controllers scope products/orders and other records to the authenticated store; foreign records normally return 404.

Never add a tenant ID to a tool call to select a store. Do not probe other stores' IDs. Do not attempt wildcard or session tokens.

## Abilities

Explicit scoped personal access tokens are required. Wildcard `*` and session tokens are refused by the inspected middleware.

Abilities:
- `vendor:read`
- `vendor:write`
- `vendor:products`
- `vendor:orders`
- `vendor:inventory`
- `vendor:payouts`

Tool visibility is filtered by granted abilities. Base read/write scopes and domain-specific scopes have distinct grants; use the live tool availability and returned error details rather than guessing.

## Rate limits, timeout and pagination

- Laravel: 60 reads/minute and 15 writes/minute per vendor.
- Vendor TypeScript HTTP edge defaults: 300 requests/minute per IP and 120/minute per token.
- TypeScript client timeout: 15 seconds; one attempt, no automatic retry.
- Pagination defaults to 20, max 50.
- On 429, stop, respect `Retry-After` if present, back off and avoid parallel calls.

## Errors and protocol capabilities

- TypeScript errors: `{ok:false,status,code,message,...details}`; network errors can have `status:0` and `network_error` or `request_timeout`.
- Laravel plugin protocol returns API error JSON as text with `isError:true` for HTTP errors.
- Vendor plugin MCP exposes 87 tools, 3 resources and 3 prompts. The TypeScript bridge exposes tools only.
- Tool names match 87/87 in the inspected catalogs, but full schema/description parity is not automatically tested. Current connected tool schema is authoritative.

## Caveat

`VendorAccessPolicy` can lazily assign a free default subscription plan to a vendor that has never subscribed, under applicable subscription settings. This potential read-side effect was found in source but was not verified against production runtime/data. Do not claim every health/access read is guaranteed to be side-effect-free.
