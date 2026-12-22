---
name: database-optimization
description: PostgreSQL query and schema optimization for HaatBazar. Use when fixing slow queries, adding indexes, designing schemas, debugging N+1 problems, or when user mentions "slow query", "timeout", "index", "N+1", "database performance", or "query optimization".
---

# Database Optimization — HaatBazar

## Before Optimizing — Check First
```sql
-- 1. Check existing indexes
SELECT indexname, indexdef
FROM pg_indexes
WHERE schemaname = 'public' AND tablename = 'your_table';

-- 2. Check if the index you want to add already exists
SELECT 1 FROM pg_indexes WHERE indexname = 'your_proposed_index_name';

-- 3. Find slow queries (requires pg_stat_statements)
SELECT query, calls, total_time / calls AS avg_ms, rows / calls AS avg_rows
FROM pg_stat_statements
ORDER BY total_time DESC LIMIT 20;

-- 4. Explain a specific query
EXPLAIN (ANALYZE, BUFFERS) SELECT ... FROM ... WHERE ...;
```

## Indexes to Add (HaatBazar Priority Order)
```sql
-- user_subscriptions — most queried table for quota enforcement
CREATE INDEX CONCURRENTLY idx_user_subscriptions_user_id ON user_subscriptions(user_id);
CREATE INDEX CONCURRENTLY idx_user_subscriptions_status ON user_subscriptions(status);
CREATE INDEX CONCURRENTLY idx_user_subscriptions_active ON user_subscriptions(expires_at)
  WHERE status IN ('paid_monthly_active', 'paid_yearly_active', 'free_monthly_active', 'free_weekly_active');

-- activity_log — high-volume append-only table
CREATE INDEX CONCURRENTLY idx_activity_log_user_id ON activity_log(user_id);
CREATE INDEX CONCURRENTLY idx_activity_log_event_type ON activity_log(event_type);
CREATE INDEX CONCURRENTLY idx_activity_log_created_at ON activity_log(created_at DESC);
CREATE INDEX CONCURRENTLY idx_activity_log_user_created ON activity_log(user_id, created_at DESC);

-- listings — text search (Bengali)
CREATE INDEX CONCURRENTLY idx_listings_title_trgm ON listings USING GIN (title gin_trgm_ops);
CREATE INDEX CONCURRENTLY idx_listings_description_tsvector ON listings USING GIN (
  to_tsvector('simple', coalesce(title,'') || ' ' || coalesce(description,''))
);

-- subscription_payments — verification queue
CREATE INDEX CONCURRENTLY idx_sub_payments_status ON subscription_payments(status)
  WHERE status = 'pending_verification';

-- ai_usage_log — quota reconciliation
CREATE INDEX CONCURRENTLY idx_ai_usage_log_user_id ON ai_usage_log(user_id);
CREATE INDEX CONCURRENTLY idx_ai_usage_log_created ON ai_usage_log(created_at DESC);
```

## N+1 Prevention
```typescript
// ❌ N+1: fetching subscription for each user in a loop
for (const user of users) {
  const sub = await supabase.from('user_subscriptions').select().eq('user_id', user.id).single()
}

// ✅ Batch: single query with join
const { data } = await supabase
  .from('users')
  .select(`
    id,
    name,
    user_subscriptions(status, ai_uses_remaining, expires_at)
  `)
  .in('id', userIds)
```

## Select Only What You Need
```typescript
// ❌ Never SELECT * in production queries
const { data } = await supabase.from('users').select('*')

// ✅ Select only needed columns
const { data } = await supabase
  .from('users')
  .select('id, subscription_status, ai_uses_remaining, subscription_expires_at')
  .eq('id', userId)
  .single()
```

## Pagination (Cursor-Based for Large Tables)
```typescript
// ✅ Cursor-based pagination for activity_log (high volume)
const { data } = await supabase
  .from('activity_log')
  .select('id, event_type, created_at, metadata')
  .eq('user_id', userId)
  .lt('created_at', cursor ?? new Date().toISOString())  // cursor is last seen created_at
  .order('created_at', { ascending: false })
  .limit(50)
```

## Partition Awareness (activity_log)
- `activity_log` and `activity_log_archive` are monthly-partitioned
- Always include `created_at` in WHERE clauses to enable partition pruning
- Without a date filter, PostgreSQL scans ALL partitions (slow)

## pg_cron Job Performance
```sql
-- Each cron job should be fast (<1 second for the core UPDATE)
-- Add LIMIT to prevent a single job run from locking too many rows
UPDATE user_subscriptions
SET status = 'expired'
WHERE status IN ('paid_monthly_active', 'paid_yearly_active')
  AND expires_at <= NOW()
LIMIT 1000;  -- process in batches; job runs every 5 minutes
```

## Common Slow Patterns in HaatBazar
| Pattern | Problem | Fix |
|---|---|---|
| `SELECT * FROM activity_log WHERE user_id = $1` without date filter | Full table scan across partitions | Add `AND created_at > NOW() - INTERVAL '90 days'` |
| `SELECT * FROM users WHERE subscription_status = 'paid_monthly_active'` | No index on subscription_status | Add partial index or use user_subscriptions join |
| Quota check then update (two queries) | Race condition | Atomic UPDATE ... WHERE > 0 RETURNING * |
| `SELECT * FROM listings WHERE title ILIKE '%keyword%'` | Sequential scan, no trgm | Use `title % $1` or `title @@ to_tsquery($1)` with GIN index |
