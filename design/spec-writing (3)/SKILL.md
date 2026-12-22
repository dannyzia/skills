---
name: spec-writing
description: Write effective specs, plans, and briefs for AI agents. Use when planning a feature, writing a technical spec, creating an implementation brief, preparing context for an agent session, or when user mentions "write a spec", "plan this feature", "brief for agent", "design doc", "PRD", "technical spec", or "help me plan".
---

# Spec Writing for AI Agents

## Why Specs Matter
Vague prompts produce vague code. A good spec gives the agent:
- **What** to build (requirements, not solutions)
- **Why** it exists (constraints, context, tradeoffs)
- **How to verify** it's correct (acceptance criteria)
- **What not to do** (explicit constraints)

One well-written spec is worth 10 follow-up corrections.

## Spec Template

```markdown
## Goal
One sentence: what should exist after this is done that doesn't exist now?

## Background & Context
- Why is this needed?
- What problem does it solve?
- Relevant PRD section: <section number>
- Relevant architecture service: <service name>
- Task ID: T-xxx from development_checklist_final.md
- Constraints (time, performance, backwards compatibility)?

## Requirements

### Must Have
- [ ] Requirement 1 (user-visible behaviour)
- [ ] Requirement 2

### Should Have
- [ ] Nice-to-have 1

### Must NOT Do
- Do not change X (existing users depend on it)
- Do not add a new DB table (use existing Y)

## Acceptance Criteria
How will we know it's done?
- [ ] User can do X and sees Y
- [ ] Error case Z shows message W (error code: SCREAMING_SNAKE_CASE)
- [ ] Corresponding TEST_PLAN.md tests pass (UT-xxx, IT-xxx)
- [ ] Migration applied cleanly on local Supabase stack

## Technical Notes
- Use existing helper from supabase/functions/_shared/
- Schema change: add column X to table Y (see migration-safety rules)
- New Zod schema needed in _shared/schemas.ts
- Task depends on: T-xxx (must be done first)

## Out of Scope
- Feature X (future iteration)
- Mobile screen for this (separate ticket)
```

## Writing Principles

### Be specific about behaviour, not implementation
```
# Good — describes observable behaviour
"When the user taps AI Generate with ai_uses_remaining = 0, show the upsell modal immediately without making any network call."

# Bad — prescribes implementation
"Check ai_uses_remaining in the provider and show a dialog."
```

### State constraints explicitly
```
# Explicit constraints prevent wrong implementations
- Must be atomic: check and decrement in a single transaction
- Must NOT call Gemini API if quota is 0 (wasted API cost)
- Must log to both ai_usage_log and activity_log in the same transaction
```

### Include edge cases
```
## Edge Cases
- What if two concurrent requests arrive with ai_uses_remaining = 1?
- What if the user has no active subscription at all?
- What if the Gemini API call succeeds but the DB decrement fails?
- What if the user is on free_weekly_active with ai_uses_remaining = 1?
```

## Spec Sizes

### Micro (1-2 files, < 1 hour)
Just a few bullets. Example for HaatBazar:
```
Add quota display to the AI button in product creation screen.
- Read ai_uses_remaining from the Riverpod subscription provider
- Show "৩ টি বাকি" (3 remaining) below the button
- Hide the count if subscription is paid and quota > 5 (to avoid anxiety)
```

### Standard (1 feature, 1 day)
Use the full template above.

### Large (multi-day, multiple tasks)
Break into micro/standard specs. Each must be independently implementable with its own task ID.

## Red Flags in Specs
- "Make it better" → Specify what "better" means
- "Add AI to it" → Specify what AI should do and when
- No acceptance criteria → Can't know when it's done
- No edge cases → Concurrent access bugs happen here
- Acceptance criteria that test implementation → Test behaviour instead
