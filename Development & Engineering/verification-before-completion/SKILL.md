---
name: verification-before-completion
description: Use when about to claim work is complete, fixed, or passing, before committing or creating PRs - requires running verification commands and confirming output before making any success claims; evidence before assertions always
---

# Verification Before Completion

## Overview

Claiming work is complete without verification is dishonesty, not efficiency.

**Core principle:** Evidence before claims, always.

**Violating the letter of this rule is violating the spirit of this rule.**

## The Iron Law

```
NO COMPLETION CLAIMS WITHOUT FRESH VERIFICATION EVIDENCE
```

If you haven't run the verification command in this message, you cannot claim it passes.

## The Gate Function

```
BEFORE claiming any status or expressing satisfaction:

1. IDENTIFY: What command proves this claim?
2. RUN: Execute the FULL command (fresh, complete)
3. READ: Full output, check exit code, count failures
4. VERIFY: Does output confirm the claim?
   - If NO: State actual status with evidence
   - If YES: State claim WITH evidence
5. ONLY THEN: Make the claim

Skip any step = lying, not verifying
```

## Common Failures

| Claim | Requires | Not Sufficient |
|-------|----------|----------------|
| Tests pass | Test command output: 0 failures | Previous run, "should pass" |
| Linter clean | Linter output: 0 errors | Partial check, extrapolation |
| Build succeeds | Build command: exit 0 | Linter passing, logs look good |
| Bug fixed | Test original symptom: passes | Code changed, assumed fixed |
| Agent completed | VCS diff shows changes | Agent reports "success" |
| Requirements met | Line-by-line checklist | Tests passing |

## Red Flags - STOP

- Using "should", "probably", "seems to"
- Expressing satisfaction before verification ("Great!", "Perfect!", "Done!", etc.)
- About to commit/push/PR without verification
- Trusting agent success reports
- Relying on partial verification
- **ANY wording implying success without having run verification**

## Rationalization Prevention

| Excuse | Reality |
|--------|---------|
| "Should work now" | RUN the verification |
| "I'm confident" | Confidence is not evidence |
| "Just this once" | No exceptions |
| "Agent said success" | Verify independently |
| "Partial check is enough" | Partial proves nothing |

## Key Patterns

**Tests:**
```
✅ [Run test command] [See: 34/34 pass] "All tests pass"
❌ "Should pass now" / "Looks correct"
```

**Regression tests (TDD Red-Green):**
```
✅ Write → Run (pass) → Revert fix → Run (MUST FAIL) → Restore → Run (pass)
❌ "I've written a regression test" (without red-green verification)
```

**Requirements:**
```
✅ Re-read plan → Create checklist → Verify each → Report gaps or completion
❌ "Tests pass, phase complete"
```

## The Bottom Line

**No shortcuts for verification.**

Run the command. Read the output. THEN claim the result.

This is non-negotiable.

---

## HaatBazar Verification Checklist

Use this after the generic gate above. A HaatBazar task is NOT done until all applicable tiers pass.

### Tier 1 — Always Check (Every Task)
- [ ] No `any` type in TypeScript files
- [ ] No hardcoded Bengali or English strings in Flutter widget files
- [ ] No `!` (non-null assertion) in Dart without an explanatory comment
- [ ] No `print()` or `debugPrint()` in production code paths
- [ ] No secrets or API keys in any committed file
- [ ] Generated files excluded from commit: `*.g.dart`, `*.freezed.dart`
- [ ] `database.types.ts` regenerated if any migration was applied
- [ ] Corresponding TEST_PLAN.md test IDs are implemented
- [ ] All existing tests still pass: `flutter test`, `npm run test`, `deno test`
- [ ] Task ID (T-xxx) referenced in commit message

### Tier 2 — Backend Tasks (Edge Functions, Migrations)
- [ ] Migration timestamped: `YYYYMMDDHHMMSS_description.sql`
- [ ] Migration uses `IF NOT EXISTS` / `IF EXISTS` guards (idempotent)
- [ ] New table has RLS enabled: `ALTER TABLE x ENABLE ROW LEVEL SECURITY`
- [ ] RLS policies in place before the table is used by any code
- [ ] Migration applied clean: `supabase db reset`
- [ ] No `ALTER TABLE` without `CONCURRENTLY` on large tables
- [ ] `OPTIONS` pre-flight handler returns `corsHeaders`
- [ ] All request body fields validated with Zod before any DB operation
- [ ] Auth check via `getAuthUser(req)` at the top of each Edge Function
- [ ] Structured error response shape: `{ error: { code, message, correlation_id } }`

### Tier 3 — Frontend Tasks (Flutter or Next.js Admin)
**Flutter:**
- [ ] New strings added to `mobile/lib/l10n/app_bn.arb` (not hardcoded)
- [ ] All remote calls go through repository implementations, not raw `supabase.from()` in UI
- [ ] Error state handled in the UI (not just loading and success states)
- [ ] No widget exceeds 100 lines — extracted to named sub-widgets

**Next.js Admin:**
- [ ] Server Component by default; `'use client'` only where required
- [ ] All mutations use Server Actions with Zod validation
- [ ] `revalidatePath` or `revalidateTag` called after mutations
- [ ] Service-role key used in Server Action, never in a client component

### Tier 4 — Security / Subscription / Payment Tasks
- [ ] No PII logged (phone numbers, names, bKash accounts)
- [ ] IP addresses SHA-256 hashed before logging in exports
- [ ] Payment TX ID uniqueness enforced server-side
- [ ] Free trial fraud checks: `fraud_risk_score > 0.5` blocked, `lifetime_free_monthly_used` blocked
- [ ] Quota check uses atomic `UPDATE ... WHERE ai_uses_remaining > 0 RETURNING *` — NOT a two-step SELECT then UPDATE
- [ ] `activity_log` append-only trigger tested: UPDATE and DELETE raise exception

### Final Gate Commands
```bash
# 1. Run all tests
flutter test
npm run test --prefix admin
deno test supabase/functions/ --allow-all

# 2. Apply migrations fresh
supabase db reset

# 3. Type check
npm run type-check --prefix admin
dart analyze mobile/

# 4. Regenerate types if schema changed
supabase gen types typescript --local > admin/src/types/database.types.ts
```

If any step fails — fix before merging. No exceptions.
