---
name: code-review
description: Thorough code review checklist for HaatBazar. Use when reviewing a PR, auditing a feature, or when user mentions "review this code", "check my PR", "find issues", "what's wrong with this", "is this safe", or "review before merge".
---

# Code Review — HaatBazar

## Correctness
- [ ] Does it do what the task spec and PRD section require?
- [ ] Edge cases handled: null/undefined, empty arrays, zero, negative numbers, boundary values
- [ ] Concurrent requests handled correctly? (especially: quota decrement, payment TX ID uniqueness)
- [ ] Async code properly awaited? No floating promises?
- [ ] Error paths covered and tested?
- [ ] No silent failures (empty catch blocks, swallowed errors)?

## Security (Non-Negotiable)
- [ ] All user inputs validated with Zod **server-side** before any DB operation
- [ ] Auth check at the top of every Edge Function and Server Action
- [ ] No secrets, tokens, or API keys in code, logs, client components, or NEXT_PUBLIC_ vars
- [ ] No PII in logs (phone numbers, names, bKash numbers, bank accounts)
- [ ] RLS enabled on any new tables; policies tested and correct
- [ ] No SQL string concatenation — parameterized queries only
- [ ] Free trial: fraud check + lifetime check both present if this is a trial activation path
- [ ] Quota enforcement: atomic UPDATE ... WHERE > 0 RETURNING * — NOT a two-step check

## Types & Code Quality (TypeScript)
- [ ] No `any` types introduced
- [ ] No `@ts-ignore` without mandatory explanation comment
- [ ] Return types explicit on exported functions
- [ ] Zod schemas defined at module level (not inline in components)
- [ ] DB types from `database.types.ts` — not hand-written interfaces

## Types & Code Quality (Dart/Flutter)
- [ ] No `dynamic` type
- [ ] No `!` operator without justification comment
- [ ] No hardcoded strings in widget files — strings in `app_bn.arb`
- [ ] All remote calls through repository — not raw `supabase.from()` in UI
- [ ] `const` constructors used where applicable

## Patterns & Conventions
- [ ] Matches established patterns in the codebase (file structure, naming, exports)
- [ ] Edge Functions use `_shared/cors.ts`, `_shared/auth.ts`, `_shared/errors.ts`
- [ ] Admin: Server Components by default; `'use client'` only at leaf components
- [ ] Admin: TanStack Query for all client-side data fetching (no useEffect fetching)
- [ ] Admin: React Hook Form + Zod for all forms (not manual useState wiring)
- [ ] Admin: shadcn/ui components (no raw Radix, no custom UI primitives)
- [ ] Flutter: Riverpod for all state (no setState for business logic)

## Performance
- [ ] No N+1 queries — use joins or batched fetches
- [ ] `SELECT` only needed columns (not `SELECT *`) in Edge Functions
- [ ] Indexes exist on new frequently-queried columns (added via CONCURRENTLY migration)
- [ ] Flutter: `ListView.builder` for all dynamic lists (not `children` array)

## Database & Migrations
- [ ] Migration file is timestamped and named correctly
- [ ] Migration is idempotent (IF NOT EXISTS guards)
- [ ] New table has RLS enabled and at least one policy
- [ ] Migration is additive — no DROP or RENAME without multi-step plan
- [ ] `created_at` column on new tables
- [ ] Foreign keys have explicit `ON DELETE` behaviour

## Activity Log
- [ ] All required event types written to `activity_log` on state changes
- [ ] Financial, subscription, and AI events written synchronously in the same transaction
- [ ] `correlation_id` UUID included in the activity log row

## Common Traps to Catch
```typescript
// ❌ Two-step quota check (race condition)
const user = await supabase.from('users').select('ai_uses_remaining').single()
if (user.data.ai_uses_remaining > 0) {
  await supabase.from('users').update({ ai_uses_remaining: user.data.ai_uses_remaining - 1 })
}

// ✅ Atomic quota check (correct)
const { data } = await supabase.rpc('decrement_ai_quota', { uid: user.id })
if (!data || data.new_remaining === null) throw new QuotaExhaustedError()
```

```dart
// ❌ Raw Supabase call in a widget
final data = await supabase.from('products').select();

// ✅ Through repository
final products = await ref.read(productRepositoryProvider).getProducts();
```
