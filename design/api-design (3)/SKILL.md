---
name: api-design
description: REST API design for HaatBazar Edge Functions. Use when designing new endpoints, reviewing API contracts, defining request/response shapes, or when user mentions "API", "endpoint", "Edge Function interface", "request shape", "response shape", or "HTTP status".
---

# API Design — HaatBazar Edge Functions

## Check Existing First
Before creating a new Edge Function:
```bash
# 1. Check what functions already exist
supabase functions list

# 2. Check the architecture plan for expected functions
# Architecture_Plan-V4.md Section 4 lists every function and its inputs/outputs

# 3. Check the development checklist
grep -i "edge function\|/functions/v1" development_checklist_final.md
```

## URL Convention
All Edge Functions are at: `POST /functions/v1/<function-name>`
- All verbs are POST — not REST-style CRUD URLs (Edge Functions are RPC-style)
- Kebab-case names: `activate-free-trial`, `ai-describe-product`, `verify-subscription-payment`
- Admin functions prefixed: `admin-get-activity-log`, `admin-update-boost-tier`

## Request Shape
```typescript
// All requests: JSON body, Authorization header with user JWT
// Headers:
//   Authorization: Bearer <supabase-jwt>
//   Content-Type: application/json

// Example: submit-subscription-payment
{
  "subscription_tier_id": "uuid",
  "amount_bdt": 299,
  "payment_method": "bkash",    // enum: bkash | nagad | rocket | bank_transfer
  "tx_id": "TXN123456",
  "proof_url": "https://..."    // signed URL from Supabase Storage
}
```

## Response Shape
```typescript
// Success: 200 with data
{
  "data": { /* resource or result */ },
  "correlation_id": "uuid-v4"
}

// Error: 4xx/5xx with typed error code
{
  "error": {
    "code": "SCREAMING_SNAKE_CASE_CODE",
    "message": "Human-readable message safe for users",
    "correlation_id": "uuid-v4"
  }
}
```

## HTTP Status Codes
| Status | When to Use in HaatBazar |
|---|---|
| 200 | Successful operation |
| 201 | Resource created (e.g., subscription payment submitted) |
| 400 | Invalid input (Zod validation failure) |
| 401 | Missing or invalid auth token |
| 403 | Authenticated but not permitted (fraud block, wrong role, quota exhausted) |
| 404 | Resource not found |
| 409 | Conflict (duplicate TX ID, subscription payment already verified) |
| 429 | Rate limited (resubmission cap exceeded: max 3 per 24h) |
| 500 | Internal error (never expose details in message) |

## Error Codes (Full Catalogue)
```typescript
// Auth
'UNAUTHORIZED'                    // 401 — no valid JWT
'FORBIDDEN'                       // 403 — JWT valid but no permission
'ADMIN_ROLE_REQUIRED'             // 403 — non-admin calling admin endpoint

// Subscription & Trials
'FRAUD_RISK_TOO_HIGH'             // 403 — fraud_risk_score > 0.5
'TRIAL_ALREADY_USED'              // 409 — lifetime_free_monthly_used or lifetime_free_weekly_used
'SUBSCRIPTION_NOT_ACTIVE'         // 403 — trying to use a feature that requires active subscription

// Payments
'PAYMENT_TX_ID_DUPLICATE'         // 409 — TX ID already exists
'PAYMENT_RESUBMIT_LIMIT_EXCEEDED' // 429 — > 3 submissions in 24h
'PAYMENT_AMOUNT_MISMATCH'         // 400 — submitted amount != current tier price

// AI
'AI_QUOTA_EXHAUSTED'              // 403 — ai_uses_remaining = 0
'AI_GENERATION_FAILED'            // 500 — Gemini API error (quota decremented only if partial success)

// Admin Settings
'INVALID_PRICE_CONSTRAINT'        // 400 — yearly_price >= 12 × monthly_price
'LAST_ACTIVE_BOOST_TIER'          // 409 — cannot deactivate the last active boost tier

// General
'VALIDATION_ERROR'                // 400 — Zod schema failed
'NOT_FOUND'                       // 404 — resource not found
'INTERNAL_ERROR'                  // 500 — unexpected server error
```

## Pagination Convention
```typescript
// List endpoints accept pagination params in the body:
{
  "page": 1,
  "per_page": 50,         // max 100 for regular lists, max 10000 for export
  "cursor": "uuid",       // for cursor-based pagination (activity log)
}

// Response includes meta:
{
  "data": [...],
  "meta": {
    "total": 1234,
    "page": 1,
    "per_page": 50,
    "has_more": true
  }
}
```

## HaatBazar Function Catalogue
| Function | Auth | Method | Description |
|---|---|---|---|
| `activate-free-trial` | User JWT | POST | Register → grant free_monthly subscription |
| `submit-subscription-payment` | User JWT | POST | Submit payment proof for paid tier |
| `verify-subscription-payment` | Admin JWT | POST | Admin approve/reject subscription payment |
| `get-subscription-status` | User JWT | POST | Get own subscription + quota status |
| `ai-describe-product` | User JWT | POST | Generate Bengali product description (quota enforced) |
| `submit-payment` | User JWT | POST | Submit payment proof for order/boost |
| `verify-payment` | Admin JWT | POST | Admin approve/reject order/boost payment |
| `admin-update-boost-tier` | Admin JWT | POST | Update boost tier price/duration/weight |
| `admin-update-subscription-price` | Admin JWT | POST | Update paid subscription prices |
| `get-activity-log` | User JWT | POST | Get own activity log (90-day hot window) |
| `admin-get-activity-log` | Admin JWT | POST | Get full activity log with filters |
| `export-activity-log` | Admin JWT | POST | Export activity log as CSV (max 10,000 rows, IPs hashed) |
