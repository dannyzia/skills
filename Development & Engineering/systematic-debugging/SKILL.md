---
name: systematic-debugging
description: Use when encountering any bug, test failure, or unexpected behavior, before proposing fixes
---

# Systematic Debugging

## Overview

Random fixes waste time and create new bugs. Quick patches mask underlying issues.

**Core principle:** ALWAYS find root cause before attempting fixes. Symptom fixes are failure.

**Violating the letter of this process is violating the spirit of debugging.**

## The Iron Law

```
NO FIXES WITHOUT ROOT CAUSE INVESTIGATION FIRST
```

If you haven't completed Phase 1, you cannot propose fixes.

## When to Use

Use for ANY technical issue:
- Test failures
- Bugs in production
- Unexpected behavior
- Performance problems
- Build failures
- Integration issues

**Use this ESPECIALLY when:**
- Under time pressure (emergencies make guessing tempting)
- "Just one quick fix" seems obvious
- You've already tried multiple fixes
- Previous fix didn't work
- You don't fully understand the issue

**Don't skip when:**
- Issue seems simple (simple bugs have root causes too)
- You're in a hurry (rushing guarantees rework)
- Manager wants it fixed NOW (systematic is faster than thrashing)

## The Four Phases

You MUST complete each phase before proceeding to the next.

### Phase 1: Root Cause Investigation

**BEFORE attempting ANY fix:**

1. **Read Error Messages Carefully**
   - Don't skip past errors or warnings
   - They often contain the exact solution
   - Read stack traces completely
   - Note line numbers, file paths, error codes

2. **Reproduce Consistently**
   - Can you trigger it reliably?
   - What are the exact steps?
   - Does it happen every time?
   - If not reproducible → gather more data, don't guess

3. **Check Recent Changes**
   - What changed that could cause this?
   - Git diff, recent commits
   - New dependencies, config changes
   - Environmental differences

4. **Gather Evidence in Multi-Component Systems**

   **WHEN system has multiple components (CI → build → signing, API → service → database):**

   **BEFORE proposing fixes, add diagnostic instrumentation:**
   ```
   For EACH component boundary:
     - Log what data enters component
     - Log what data exits component
     - Verify environment/config propagation
     - Check state at each layer

   Run once to gather evidence showing WHERE it breaks
   THEN analyze evidence to identify failing component
   THEN investigate that specific component
   ```

5. **Trace Data Flow**

   See `root-cause-tracing.md` in this directory for the complete backward tracing technique.

   **Quick version:**
   - Where does bad value originate?
   - What called this with bad value?
   - Keep tracing up until you find the source
   - Fix at source, not at symptom

### Phase 2: Pattern Analysis

**Find the pattern before fixing:**

1. **Find Working Examples** — locate similar working code in same codebase
2. **Compare Against References** — read reference implementation COMPLETELY
3. **Identify Differences** — list every difference, however small
4. **Understand Dependencies** — what other components, settings, assumptions?

### Phase 3: Hypothesis and Testing

**Scientific method:**

1. **Form Single Hypothesis** — state clearly: "I think X is the root cause because Y"
2. **Test Minimally** — make the SMALLEST possible change to test hypothesis
3. **Verify Before Continuing** — did it work? Yes → Phase 4. No → form NEW hypothesis
4. **When You Don't Know** — say "I don't understand X", don't pretend

### Phase 4: Implementation

**Fix the root cause, not the symptom:**

1. **Create Failing Test Case** — simplest possible reproduction; use `systematic-debugging` + `test-driven-development` skills together
2. **Implement Single Fix** — address the root cause; ONE change at a time
3. **Verify Fix** — test passes? No other tests broken?
4. **If Fix Doesn't Work** — if ≥ 3 fixes tried: STOP and question the architecture

5. **If 3+ Fixes Failed: Question Architecture**
   - Is this pattern fundamentally sound?
   - Should we refactor architecture vs. continue fixing symptoms?
   - Discuss with your human partner before attempting more fixes

## Red Flags - STOP and Follow Process

- "Quick fix for now, investigate later"
- "Just try changing X and see if it works"
- "It's probably X, let me fix that"
- "I don't fully understand but this might work"
- "One more fix attempt" (when already tried 2+)
- Each fix reveals new problem in different place

**ALL of these mean: STOP. Return to Phase 1.**

## Common Rationalizations

| Excuse | Reality |
|--------|---------|
| "Issue is simple, don't need process" | Simple issues have root causes too. Process is fast for simple bugs. |
| "Emergency, no time for process" | Systematic debugging is FASTER than guess-and-check thrashing. |
| "Just try this first, then investigate" | First fix sets the pattern. Do it right from the start. |
| "I'll write test after confirming fix works" | Untested fixes don't stick. Test first proves it. |
| "One more fix attempt" (after 2+ failures) | 3+ failures = architectural problem. Question pattern, don't fix again. |

## Quick Reference

| Phase | Key Activities | Success Criteria |
|-------|---------------|------------------|
| **1. Root Cause** | Read errors, reproduce, check changes, gather evidence | Understand WHAT and WHY |
| **2. Pattern** | Find working examples, compare | Identify differences |
| **3. Hypothesis** | Form theory, test minimally | Confirmed or new hypothesis |
| **4. Implementation** | Create test, fix, verify | Bug resolved, tests pass |

## Supporting Techniques

- **`root-cause-tracing.md`** - Trace bugs backward through call stack to find original trigger
- **`defense-in-depth.md`** - Add validation at multiple layers after finding root cause
- **`condition-based-waiting.md`** - Replace arbitrary timeouts with condition polling

**Related skills:**
- **test-driven-development** - For creating failing test case (Phase 4, Step 1)
- **verification-before-completion** - Verify fix worked before claiming success

## Real-World Impact

From debugging sessions:
- Systematic approach: 15-30 minutes to fix
- Random fixes approach: 2-3 hours of thrashing
- First-time fix rate: 95% vs 40%
- New bugs introduced: Near zero vs common

---

## HaatBazar-Specific Diagnostics

### Reproduction Checklist
Beyond the generic steps, always capture:
- Which environment: local Supabase stack, staging, or production?
- Which user role: regular user, admin, unauthenticated?
- Which subscription state: `free_monthly`, `free_weekly`, `paid_monthly_active`, `paid_yearly_active`, `expired`?

### Narrow the Blast Radius — Layer Diagnostics
```bash
# 1. Is it a DB issue? Check directly in Supabase/psql
SELECT * FROM user_subscriptions WHERE user_id = '<uid>';
SELECT * FROM activity_log WHERE user_id = '<uid>' ORDER BY created_at DESC LIMIT 10;

# 2. Is it an RLS issue? Check policy evaluation
SET LOCAL role TO authenticated;
SET LOCAL request.jwt.claims TO '{"sub": "<uid>"}';
SELECT * FROM user_subscriptions; -- Does this return rows?

# 3. Is it an Edge Function issue? Tail logs locally
supabase functions serve <function-name>

# 4. Is it a Flutter state issue? Use Flutter DevTools
# DevTools -> Provider tab -> inspect current Riverpod state

# 5. Is it a quota race condition? Check ai_usage_log
SELECT created_at, ai_uses_before, ai_uses_after, status
FROM ai_usage_log
WHERE user_id = '<uid>'
ORDER BY created_at DESC LIMIT 20;
```

### Common HaatBazar Bug Signatures

**Race Condition in Quota Enforcement**
- Symptom: Two concurrent AI calls both succeed when `ai_uses_remaining = 1`
- Check: `SELECT count(*) FROM ai_usage_log WHERE user_id = '<uid>' AND created_at > NOW() - interval '1 second'`
- Root cause: Code did SELECT check then UPDATE instead of atomic `UPDATE ... WHERE ai_uses_remaining > 0 RETURNING *`

**Subscription Cache Drift**
- Symptom: Flutter shows wrong quota count; server returns `AI_QUOTA_EXHAUSTED` unexpectedly
- Check: Compare `users.ai_uses_remaining` vs `user_subscriptions.ai_uses_remaining` for the user
- Root cause: A transaction failed mid-way, or `reconcile_subscription_cache` pg_cron job hasn't run

**RLS Blocking Legitimate Reads**
- Symptom: PostgREST returns empty array for a table the user should have access to
- Check: `SELECT * FROM pg_policies WHERE tablename = '<table>';` — verify policy exists and uses the right condition
- Root cause: Missing policy, wrong column in `auth.uid()` check, or policy applied to wrong operation (SELECT vs INSERT)

**Activity Log Missing Events**
- Symptom: An expected `event_type` doesn't appear in `activity_log`
- Check: Was the write inside a failed transaction? Synchronous writes (financial, subscription, AI) must never be missing
- Root cause: If async write is missing — acceptable (best-effort path); if synchronous — parent transaction rolled back

**Sync Queue Stuck**
- Symptom: Flutter shows pending mutations that never sync
- Check: `SELECT * FROM sync_queue WHERE status = 'failed' ORDER BY created_at;`
- Root cause: Network, auth token expiry, or server-side failure — check `sync_queue.last_error`

### After Finding the Bug
1. Write a failing test that reproduces it (reference `TEST_PLAN.md` for the relevant test ID)
2. Fix the code
3. Verify the test now passes
4. Verify no regression in related tests
5. Document the root cause in the PR description
