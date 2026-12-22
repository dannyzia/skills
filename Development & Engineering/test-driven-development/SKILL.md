---
name: test-driven-development
description: Use when implementing any feature or bugfix, before writing implementation code
---

# Test-Driven Development (TDD)

## Overview

Write the test first. Watch it fail. Write minimal code to pass.

**Core principle:** If you didn't watch the test fail, you don't know if it tests the right thing.

**Violating the letter of the rules is violating the spirit of the rules.**

## When to Use

**Always:**
- New features
- Bug fixes
- Refactoring
- Behavior changes

**Exceptions (ask your human partner):**
- Throwaway prototypes
- Generated code
- Configuration files

## The Iron Law

```
NO PRODUCTION CODE WITHOUT A FAILING TEST FIRST
```

Write code before the test? Delete it. Start over.

## Red-Green-Refactor

### RED - Write Failing Test

Write one minimal test showing what should happen. Requirements:
- One behavior
- Clear name
- Real code (no mocks unless unavoidable)

### Verify RED - Watch It Fail

**MANDATORY. Never skip.**

Confirm:
- Test fails (not errors)
- Failure message is expected
- Fails because feature missing (not typos)

**Test passes?** You're testing existing behavior. Fix test.

### GREEN - Minimal Code

Write simplest code to pass the test. Don't add features, refactor other code, or "improve" beyond the test.

### Verify GREEN - Watch It Pass

**MANDATORY.**

Confirm:
- Test passes
- Other tests still pass
- Output pristine (no errors, warnings)

### REFACTOR - Clean Up

After green only: remove duplication, improve names, extract helpers. Keep tests green. Don't add behavior.

### Repeat

Next failing test for next feature.

## Good Tests

| Quality | Good | Bad |
|---------|------|-----|
| **Minimal** | One thing | `test('validates email and domain and whitespace')` |
| **Clear** | Name describes behavior | `test('test1')` |
| **Shows intent** | Demonstrates desired API | Obscures what code should do |

## Why Order Matters

Tests written after code pass immediately. Passing immediately proves nothing — you never saw it catch the bug. Tests-first force edge case discovery before implementing.

## Common Rationalizations

| Excuse | Reality |
|--------|---------|
| "Too simple to test" | Simple code breaks. Test takes 30 seconds. |
| "I'll test after" | Tests passing immediately prove nothing. |
| "Already manually tested" | Ad-hoc is not systematic. No record, can't re-run. |
| "Deleting X hours is wasteful" | Sunk cost fallacy. Keeping unverified code is technical debt. |
| "TDD will slow me down" | TDD is faster than debugging. Pragmatic = test-first. |

## Red Flags - STOP and Start Over

- Code before test
- Test after implementation
- Test passes immediately
- Can't explain why test failed
- "Keep as reference" or "adapt existing code"
- "TDD is dogmatic, I'm being pragmatic"

**All of these mean: Delete code. Start over with TDD.**

## Verification Checklist

Before marking work complete:

- [ ] Every new function/method has a test
- [ ] Watched each test fail before implementing
- [ ] Each test failed for expected reason (feature missing, not typo)
- [ ] Wrote minimal code to pass each test
- [ ] All tests pass
- [ ] Output pristine (no errors, warnings)
- [ ] Edge cases and errors covered

## Testing Anti-Patterns

Read `testing-anti-patterns.md` to avoid:
- Testing mock behavior instead of real behavior
- Adding test-only methods to production classes
- Mocking without understanding dependencies

## Final Rule

```
Production code → test exists and failed first
Otherwise → not TDD
```

No exceptions without your human partner's permission.

---

## HaatBazar Test Examples

These are the critical tests that **must be written before implementation** for HaatBazar's high-risk logic. Reference `TEST_PLAN.md` for full test IDs.

### Atomic Quota Enforcement (UT-QUOTA-001 through UT-QUOTA-005)
```typescript
// supabase/functions/ai-describe-product/index.test.ts
describe('ai-describe-product — quota enforcement', () => {
  it('UT-QUOTA-001: returns AI_QUOTA_EXHAUSTED when ai_uses_remaining = 0', async () => {
    // Setup: user with ai_uses_remaining = 0
    // Act: call the edge function
    // Assert: response.error.code === 'AI_QUOTA_EXHAUSTED' AND Gemini API not called
  })

  it('UT-QUOTA-002: concurrent requests with ai_uses_remaining = 1 — exactly one succeeds', async () => {
    // Setup: user with ai_uses_remaining = 1
    // Act: two concurrent requests simultaneously
    // Assert: exactly one 200 and one AI_QUOTA_EXHAUSTED — never two successes
  })

  it('UT-QUOTA-003: successful call decrements both users.ai_uses_remaining and user_subscriptions.ai_uses_remaining', async () => {})

  it('UT-QUOTA-004: failed Gemini call does not decrement quota', async () => {})

  it('UT-QUOTA-005: writes one row to ai_usage_log and one to activity_log on every call', async () => {})
})
```

### Free Trial Anti-Abuse (UT-SUBS-004 through UT-SUBS-006)
```typescript
describe('activate-free-trial — fraud prevention', () => {
  it('UT-SUBS-004: blocks trial if fraud_risk_score > 0.5', async () => {
    // Assert: response.error.code === 'FRAUD_RISK_TOO_HIGH'
  })

  it('UT-SUBS-005: blocks trial if lifetime_free_monthly_used = true', async () => {
    // Assert: response.error.code === 'TRIAL_ALREADY_USED'
  })

  it('UT-SUBS-006: grants trial on clean account', async () => {
    // Assert: user_subscriptions row created with status = free_monthly_active
    // Assert: users.ai_uses_remaining = 3
  })
})
```

### Activity Log Append-Only (UT-ACTLOG-001)
```sql
-- Run against local Supabase
BEGIN;
INSERT INTO activity_log (...) VALUES (...); -- Should succeed
UPDATE activity_log SET status = 'modified' WHERE id = '<last_inserted_id>'; -- Must raise exception
ROLLBACK;
```

### Payment TX ID Uniqueness
```typescript
it('rejects duplicate TX ID with PAYMENT_TX_ID_DUPLICATE', async () => {
  // Submit payment with TX ID "TX123"
  // Submit second payment with same TX ID "TX123"
  // Assert: second call returns 409 PAYMENT_TX_ID_DUPLICATE
})
```

### Flutter TDD Pattern
```dart
// test/features/subscription/subscription_notifier_test.dart
void main() {
  group('SubscriptionNotifier', () {
    test('shows upsell prompt when ai_uses_remaining is 0', () async {
      final container = ProviderContainer(overrides: [
        subscriptionRepositoryProvider.overrideWithValue(
          MockSubscriptionRepository(aiUsesRemaining: 0),
        ),
      ]);
      final state = await container.read(subscriptionProvider.future);
      expect(state.shouldShowUpsell, isTrue);
    });
  });
}
```

### Test Naming Convention
```
whatIsBeingTested_scenario_expectedBehaviour

✅ activateFreeTrial_fraudRiskAboveThreshold_returnsForbidden
✅ aiDescribeProduct_concurrentRequestsOneQuota_exactlyOneSucceeds
✅ activityLog_updateAttempt_raisesException
❌ test1, testSubscription, shouldWork
```

### Running Tests
```bash
# Edge Function tests (Deno)
deno test supabase/functions/ --allow-env --allow-net

# Flutter unit tests
flutter test test/unit/

# Next.js admin (vitest)
npm run test

# Integration tests (requires: supabase start)
deno test supabase/functions/ --allow-all -- --integration
```
