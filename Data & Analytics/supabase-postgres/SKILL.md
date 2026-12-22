---
name: supabase-postgres
description: Supabase and PostgreSQL best practices for HaatBazar. Use when writing migrations, RLS policies, Edge Functions, pg_cron jobs, or when user mentions "Supabase", "PostgreSQL", "RLS", "migration", "edge function", "cron", "PostgREST", or "database schema".
---

# Supabase & PostgreSQL Best Practices — HaatBazar

## Schema Design
- Primary keys: uuid DEFAULT gen_random_uuid() — requires uuid-ossp extension
- All tables: created_at TIMESTAMPTZ DEFAULT NOW() NOT NULL
- Soft-deletes: deleted_at TIMESTAMPTZ (nullable) — never hard-delete business data
- Status columns: TEXT CHECK (status IN (...)) — not PostgreSQL enums (enums are harder to migrate)
- Foreign keys: ON DELETE RESTRICT by default — explicit CASCADE only when PRD requires it
- Metadata: jsonb columns (not json or text) for structured dynamic data

## RLS — Every Table Needs It
```sql
-- Always enable RLS first
ALTER TABLE your_table ENABLE ROW LEVEL SECURITY;

-- User-scoped read (standard pattern)
CREATE POLICY "users_read_own" ON your_table
  FOR SELECT USING (user_id = auth.uid());

-- Admin write via service-role (no RLS constraint)
-- Service-role bypasses RLS — only use in Edge Functions

-- Append-only table (activity_log pattern)
CREATE OR REPLACE FUNCTION enforce_append_only()
RETURNS TRIGGER LANGUAGE plpgsql AS $$
BEGIN
  RAISE EXCEPTION 'Updates and deletes on this table are not permitted';
END;
$$;

CREATE TRIGGER trg_activity_log_immutable
  BEFORE UPDATE OR DELETE ON activity_log
  FOR EACH ROW EXECUTE FUNCTION enforce_append_only();
```

## Atomic Quota Enforcement Pattern
```sql
-- This is the ONLY correct pattern for decrementing AI quota
-- Never do: SELECT quota → check → UPDATE (race condition)
UPDATE user_subscriptions
SET ai_uses_remaining = ai_uses_remaining - 1
WHERE user_id = $1
  AND ai_uses_remaining > 0
RETURNING ai_uses_remaining;

-- If no rows returned: quota was already 0 → return AI_QUOTA_EXHAUSTED
-- This is atomic: concurrent requests cannot both succeed when quota = 1
```

## Edge Function Pattern
```typescript
// supabase/functions/your-function/index.ts
import { serve } from 'https://deno.land/std@0.177.0/http/server.ts'
import { corsHeaders } from '../_shared/cors.ts'
import { getAuthUser } from '../_shared/auth.ts'
import { createAdminClient } from '../_shared/supabase.ts'
import { errorResponse } from '../_shared/errors.ts'
import { YourSchema } from '../_shared/schemas.ts'

serve(async (req: Request) => {
  if (req.method === 'OPTIONS') {
    return new Response('ok', { headers: corsHeaders })
  }

  try {
    const user = await getAuthUser(req)          // throws 401 if unauthenticated
    const body = await req.json()
    const input = YourSchema.parse(body)          // throws 400 if invalid

    const supabase = createAdminClient()          // service-role client

    // ... business logic ...

    return new Response(
      JSON.stringify({ data: result }),
      { headers: { ...corsHeaders, 'Content-Type': 'application/json' }, status: 200 }
    )
  } catch (error) {
    return errorResponse(error)                   // returns structured error response
  }
})
```

## pg_cron Job Pattern
```sql
-- Register a job (in a migration file, not inline)
SELECT cron.schedule(
  'expire_paid_subscriptions',           -- job name (must be unique)
  '*/5 * * * *',                         -- every 5 minutes
  $$
    UPDATE user_subscriptions
    SET status = 'expired'
    WHERE status IN ('paid_monthly_active', 'paid_yearly_active')
      AND expires_at <= NOW();

    UPDATE users u
    SET ai_uses_remaining = 0,
        subscription_status = 'expired'
    FROM user_subscriptions us
    WHERE us.user_id = u.id
      AND us.status = 'expired'
      AND u.ai_uses_remaining > 0;
  $$
);
```

## PostgREST — When to Use vs Edge Functions
| Use PostgREST (direct table access) | Use Edge Function |
|---|---|
| Standard CRUD on a single table | Cross-table business rules |
| Filtered reads with RLS | External API calls (Gemini, Firebase) |
| Simple joins within RLS scope | Atomic multi-table transactions |
| Paginated list queries | Fraud checks |
| | AI quota enforcement |
| | Payment verification |

## Indexes — Add When
```sql
-- Foreign key columns (always)
CREATE INDEX CONCURRENTLY idx_user_subscriptions_user_id ON user_subscriptions(user_id);

-- Status columns used in WHERE clauses
CREATE INDEX CONCURRENTLY idx_user_subscriptions_status ON user_subscriptions(status);

-- Composite for common query patterns
CREATE INDEX CONCURRENTLY idx_subs_user_status ON user_subscriptions(user_id, status);

-- Partial index for active subscriptions only
CREATE INDEX CONCURRENTLY idx_subs_active ON user_subscriptions(expires_at)
  WHERE status IN ('paid_monthly_active', 'paid_yearly_active', 'free_monthly_active', 'free_weekly_active');

-- pg_trgm for Bengali text search
CREATE INDEX CONCURRENTLY idx_listings_title_trgm ON listings USING GIN (title gin_trgm_ops);
```

## Common Mistakes
- ❌ SELECT * in Edge Functions — specify only needed columns
- ❌ N+1 queries — use joins or batch fetches
- ❌ Checking quota with SELECT then UPDATE — always use UPDATE ... WHERE ... > 0 RETURNING *
- ❌ ALTER TABLE without CONCURRENTLY on large tables — locks the table
- ❌ Adding NOT NULL column without DEFAULT — fails on existing rows
- ❌ Forgetting to enable RLS on a new table
- ❌ Using the service-role key in Flutter or Next.js client components
