---
name: parallel-agents
description: Run multiple AI agents in parallel using git worktrees and background agents. Use when working on multiple tasks simultaneously, comparing implementations, delegating background work, or when user mentions "parallel agents", "worktrees", "background agent", "run multiple agents", "compare solutions", or "delegate to agent".
---

# Parallel Agents & Worktrees — HaatBazar

## Why Run Agents in Parallel?
- **Compare approaches**: Same prompt across models → pick the best result
- **Isolate work**: Each agent edits its own files without conflicts
- **Delegate background tasks**: Offload migration writing or test writing while working on the feature
- **Speed**: Multiple independent HaatBazar tasks done simultaneously (mobile + admin + supabase)

## Git Worktrees (Local Parallel Agents)

### How It Works
Each worktree is an isolated checkout of the repository with its own branch and file system. Changes in worktree A don't affect worktree B.

### HaatBazar Parallel Task Examples

**Parallel: Mobile + Admin + Backend**
```bash
# Set up 3 worktrees for independent parallel work
git worktree add ../haatbazar-mobile  feature/T-059-subscription-activation
git worktree add ../haatbazar-admin   feature/T-060-admin-subscription-screen
git worktree add ../haatbazar-db      migration/T-059-subscription-tables
```
- Worktree 1: Flutter subscription screens
- Worktree 2: Next.js admin subscription management page
- Worktree 3: SQL migrations for subscription tables

**Parallel: Implementation + Tests**
- Agent A: "Write the activate-free-trial Edge Function based on Architecture_Plan-V4.md Section A2.1"
- Agent B: "Write tests for the activate-free-trial function using test IDs UT-SUBS-001 through UT-SUBS-006 from TEST_PLAN.md. Do NOT write implementation yet."

### After Agents Finish
1. Review diffs from each worktree
2. Cherry-pick or merge the best parts
3. Clean up: `git worktree remove <path>`

## Effective Delegation Prompts for HaatBazar

### Good Delegation Format
```markdown
## Task: Implement activate-free-trial Edge Function
**File:** supabase/functions/activate-free-trial/index.ts
**Task ID:** T-059 from development_checklist_final.md
**Architecture:** Architecture_Plan-V4.md Section A2.1 (Subscription Management Module)
**PRD:** PRD-V3.md V4 Addendum — Free Trial Activation

Requirements:
1. Verify user exists and fraud_risk_score <= 0.5
2. Verify lifetime_free_monthly_used = false
3. Insert user_subscriptions row: status = free_monthly_active, ai_uses_remaining = 3
4. Update users cache: subscription_status, subscription_expires_at, ai_uses_remaining
5. Write activity_log row: event_type = subscription_free_monthly_started

Constraints:
- Use _shared/cors.ts, _shared/auth.ts, _shared/errors.ts
- Validate input with Zod (schema in _shared/schemas.ts)
- Return error code FRAUD_RISK_TOO_HIGH if score > 0.5
- Return error code TRIAL_ALREADY_USED if lifetime_free_monthly_used = true
- All writes in a single transaction

Do NOT implement a payment flow — that's a separate function.
```

### Bad Delegation
```
Write the free trial function
```

## Running Multiple Models on the Same Problem
Best for HaatBazar's high-stakes decisions:
- "How should the quota enforcement transaction be structured?" → Run across 3 models, pick the safest
- "What's the best RLS policy for the activity_log table?" → Compare approaches

## Patterns for HaatBazar

### The Migration + Code Split
- Agent A: Write the SQL migration for subscription tables (T-006 extension)
- Agent B: Write the Edge Functions that use those tables (T-059)
- Review migration first → merge → then review functions

### The Test-First Parallel
- Agent A: Write failing tests for the quota enforcement (TDD)
- You: Review tests, approve, commit
- Agent B: Write implementation that makes the tests pass

### The Parallel Review
- Agent A: "Review supabase/functions/ for security issues (missing auth checks, unvalidated input, missing RLS)"
- Agent B: "Review supabase/functions/ for correctness (race conditions, missing transaction boundaries, wrong error codes)"

## Environment Setup Per Worktree
```bash
# Each worktree needs its own .env.local copy
cp .env.local ../haatbazar-mobile/.env.local
cp .env.local ../haatbazar-admin/.env.local

# Each Flutter worktree needs its own pub cache (or share via PUB_CACHE)
export PUB_CACHE=~/.pub-cache  # share the cache

# Each Next.js worktree needs its own node_modules
cd ../haatbazar-admin && npm install
```
