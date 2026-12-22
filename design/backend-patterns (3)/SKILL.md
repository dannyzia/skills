---
name: backend-patterns
description: Supabase Edge Function patterns for HaatBazar. Use when designing Edge Functions, server actions, API patterns, webhook handlers, or when user mentions "edge function", "server action", "API design", "webhook", "backend logic", or "trusted workflow".
---

# Backend Patterns — HaatBazar

## When to Use Edge Function vs PostgREST
| Use PostgREST (direct table access via anon key + RLS) | Use Edge Function (service-role + business logic) |
|---|---|
| Standard CRUD on a single table | Cross-table atomic operations |
| Filtered reads within RLS scope | External API calls (Gemini, Firebase, Cloud Vision) |
| Simple joins | AI quota enforcement (atomic decrement) |
| Paginated list queries | Payment verification and subscription activation |
| | Fraud checks (cross-referencing multiple tables) |
| | Activity log writes that must be synchronous |
| | Export operations (CSV with IP hashing) |

## Standard Edge Function Template
```typescript
// supabase/functions/<function-name>/index.ts
import { serve } from 'https://deno.land/std@0.177.0/http/server.ts'
import { corsHeaders } from '../_shared/cors.ts'
import { getAuthUser } from '../_shared/auth.ts'
import { createAdminClient } from '../_shared/supabase.ts'
import { errorResponse, AppError } from '../_shared/errors.ts'
import { YourRequestSchema } from '../_shared/schemas.ts'

serve(async (req: Request) => {
  // 1. CORS pre-flight
  if (req.method === 'OPTIONS') {
    return new Response('ok', { headers: corsHeaders })
  }

  const correlationId = crypto.randomUUID()

  try {
    // 2. Auth check — throws 401 if missing or invalid
    const user = await getAuthUser(req)

    // 3. Input validation — throws 400 if invalid
    const body = await req.json()
    const input = YourRequestSchema.parse(body)

    // 4. Admin client (bypasses RLS)
    const supabase = createAdminClient()

    // 5. Business logic
    // ... always in a transaction if touching multiple tables ...

    return new Response(
      JSON.stringify({ data: result, correlation_id: correlationId }),
      {
        headers: { ...corsHeaders, 'Content-Type': 'application/json' },
        status: 200,
      }
    )
  } catch (error) {
    return errorResponse(error, correlationId)
  }
})
```

## Atomic Transaction Pattern (Multi-table writes)
```typescript
// For any operation that writes to multiple tables atomically
const { data, error } = await supabase.rpc('your_atomic_function', {
  p_user_id: user.id,
  p_input: input,
})

// The atomic function is defined in a PL/pgSQL migration:
// CREATE OR REPLACE FUNCTION your_atomic_function(p_user_id uuid, ...)
// RETURNS your_return_type
// LANGUAGE plpgsql
// AS $$
// BEGIN
//   -- all writes here are in the same transaction
//   INSERT INTO ...
//   UPDATE ...
//   RETURN ...;
// END;
// $$;
```

## Quota Enforcement (Critical Pattern)
```typescript
// CORRECT: atomic check + decrement
const { data: decrementResult } = await supabase
  .from('user_subscriptions')
  .update({ ai_uses_remaining: supabase.raw('ai_uses_remaining - 1') })
  .eq('user_id', user.id)
  .gt('ai_uses_remaining', 0)   // WHERE ai_uses_remaining > 0
  .select('ai_uses_remaining')
  .single()

if (!decrementResult) {
  throw new AppError('AI_QUOTA_EXHAUSTED', 'You have no AI credits remaining.', 403)
}

// WRONG: never do this (race condition)
const { data: checkResult } = await supabase.from('user_subscriptions').select('ai_uses_remaining')...
if (checkResult.ai_uses_remaining > 0) {
  await supabase.from('user_subscriptions').update({ ai_uses_remaining: checkResult.ai_uses_remaining - 1 })...
}
```

## Activity Log Write Pattern
```typescript
// Always write activity_log synchronously for financial/subscription/AI events
await supabase.from('activity_log').insert({
  user_id: user.id,
  actor_type: 'user',
  event_type: 'ai_used',
  event_category: 'AI',
  entity_type: 'product',
  entity_id: input.product_id,
  metadata: { quota_before: quotaBefore, quota_after: quotaAfter, model: 'gemini-1.5-flash' },
  status: success ? 'success' : 'failed',
  correlation_id: correlationId,
  ip_address: req.headers.get('x-forwarded-for') ?? null,
})
```

## Next.js Server Action Template
```typescript
// admin/src/app/(dashboard)/subscriptions/actions.ts
'use server'

import { revalidatePath } from 'next/cache'
import { createServerClient } from '@/lib/supabase/server'
import { AdminVerifySubscriptionSchema } from '@/lib/schemas'
import type { ActionResult } from '@/types'

export async function verifySubscriptionPaymentAction(
  formData: FormData
): Promise<ActionResult<{ subscription_id: string }>> {
  const supabase = await createServerClient()

  // 1. Auth + admin role check
  const { data: { user } } = await supabase.auth.getUser()
  if (!user) return { success: false, error: { code: 'UNAUTHORIZED', message: 'Not authenticated' } }

  // 2. Validate input
  const input = AdminVerifySubscriptionSchema.safeParse(Object.fromEntries(formData))
  if (!input.success) return { success: false, error: { code: 'VALIDATION_ERROR', message: 'Invalid input' } }

  // 3. Call Edge Function (which uses service-role internally)
  const { data, error } = await supabase.functions.invoke('verify-subscription-payment', {
    body: input.data,
  })

  if (error) return { success: false, error: { code: 'EDGE_FUNCTION_ERROR', message: error.message } }

  revalidatePath('/subscriptions')
  return { success: true, data }
}
```
