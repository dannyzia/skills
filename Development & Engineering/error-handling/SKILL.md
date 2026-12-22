---
name: error-handling
description: Error handling patterns for HaatBazar Flutter mobile and Next.js admin. Use when adding error handling, improving error UX, standardizing error responses, or when user mentions "error boundary", "try/catch", "error state", "error toast", "error message", or "API error handling".
---

# Error Handling — HaatBazar

## Error Architecture

```
Flutter Mobile                          Next.js Admin
─────────────────────────────────       ────────────────────────────────
UI Layer:                               UI Layer:
  Riverpod AsyncValue.error               error.tsx (route boundary)
  Bengali error strings from .arb         Toast (Sonner) for mutations
                                          Inline field errors from Zod

Logic Layer:                            Logic Layer:
  Repository throws typed errors          Server Actions return ActionResult
  Notifiers catch → AsyncError            TanStack Query catches → error state

Data Layer:                             Data Layer:
  Supabase client returns                 @supabase/ssr returns
  { data, error } tuples                  { data, error } tuples
```

## Error Codes — Always Typed, Never String Comparison
```typescript
// _shared/errors.ts (Edge Functions)
export const ErrorCode = {
  AI_QUOTA_EXHAUSTED: 'AI_QUOTA_EXHAUSTED',
  FRAUD_RISK_TOO_HIGH: 'FRAUD_RISK_TOO_HIGH',
  TRIAL_ALREADY_USED: 'TRIAL_ALREADY_USED',
  PAYMENT_TX_ID_DUPLICATE: 'PAYMENT_TX_ID_DUPLICATE',
  PAYMENT_RESUBMIT_LIMIT_EXCEEDED: 'PAYMENT_RESUBMIT_LIMIT_EXCEEDED',
  INVALID_PRICE_CONSTRAINT: 'INVALID_PRICE_CONSTRAINT',
  LAST_ACTIVE_BOOST_TIER: 'LAST_ACTIVE_BOOST_TIER',
  UNAUTHORIZED: 'UNAUTHORIZED',
  VALIDATION_ERROR: 'VALIDATION_ERROR',
  NOT_FOUND: 'NOT_FOUND',
  INTERNAL_ERROR: 'INTERNAL_ERROR',
} as const

export type ErrorCode = keyof typeof ErrorCode

export class AppError extends Error {
  constructor(
    public readonly code: ErrorCode,
    message: string,
    public readonly statusCode: number = 400,
  ) {
    super(message)
  }
}

export function errorResponse(error: unknown, correlationId?: string): Response {
  if (error instanceof AppError) {
    return new Response(
      JSON.stringify({ error: { code: error.code, message: error.message, correlation_id: correlationId } }),
      { status: error.statusCode, headers: { 'Content-Type': 'application/json', ...corsHeaders } }
    )
  }
  // Unexpected error — log to Sentry, return generic 500
  console.error('[INTERNAL ERROR]', error, { correlation_id: correlationId })
  return new Response(
    JSON.stringify({ error: { code: 'INTERNAL_ERROR', message: 'An unexpected error occurred.', correlation_id: correlationId } }),
    { status: 500, headers: { 'Content-Type': 'application/json', ...corsHeaders } }
  )
}
```

## Flutter Error Handling
```dart
// Repository — translates Supabase errors to domain errors
Future<void> activateFreeTrial() async {
  final response = await supabase.functions.invoke('activate-free-trial', body: {});
  if (response.status != 200) {
    final code = response.data?['error']?['code'] as String?;
    throw switch (code) {
      'FRAUD_RISK_TOO_HIGH' => FraudRiskTooHighException(),
      'TRIAL_ALREADY_USED'  => TrialAlreadyUsedException(),
      _                     => UnknownBackendException(code ?? 'UNKNOWN'),
    };
  }
}

// Riverpod Notifier — catches and surfaces as AsyncError
Future<void> activateTrial() async {
  state = const AsyncLoading();
  state = await AsyncValue.guard(() => _repository.activateFreeTrial());
}

// Widget — handles AsyncValue states
ref.watch(subscriptionNotifierProvider).when(
  loading: () => const CircularProgressIndicator(),
  error: (error, _) => _buildErrorWidget(error),  // shows Bengali error string
  data: (subscription) => _buildSubscriptionCard(subscription),
)
```

## Next.js Admin Error Handling
```typescript
// Server Action — return ActionResult, never throw
export async function verifyPaymentAction(formData: FormData): Promise<ActionResult<void>> {
  try {
    // ... business logic ...
    revalidatePath('/payments')
    return { success: true, data: undefined }
  } catch (error) {
    if (error instanceof AppError) {
      return { success: false, error: { code: error.code, message: error.message } }
    }
    return { success: false, error: { code: 'INTERNAL_ERROR', message: 'Something went wrong.' } }
  }
}

// Client component — show toast on error
const { mutate, isPending } = useMutation({
  mutationFn: verifyPaymentAction,
  onSuccess: (result) => {
    if (!result.success) {
      toast.error(result.error.message)
      return
    }
    toast.success('Payment verified successfully')
    queryClient.invalidateQueries({ queryKey: paymentKeys.all })
  },
})
```

## Bengali Error Strings (app_bn.arb)
```json
{
  "errorAiQuotaExhausted": "আপনার AI ক্রেডিট শেষ হয়ে গেছে। আপগ্রেড করুন।",
  "errorFraudRiskTooHigh": "আপনার অ্যাকাউন্ট যাচাই করা সম্ভব হয়নি।",
  "errorTrialAlreadyUsed": "বিনামূল্যে ট্রায়াল ইতিমধ্যে ব্যবহার করা হয়েছে।",
  "errorNetworkOffline": "ইন্টারনেট সংযোগ নেই। পরে আবার চেষ্টা করুন।",
  "errorGeneric": "একটি সমস্যা হয়েছে। আবার চেষ্টা করুন।",
  "errorPaymentDuplicate": "এই লেনদেন আইডি ইতিমধ্যে ব্যবহার করা হয়েছে।"
}
```

## Anti-Patterns
- ❌ Empty catch blocks — at minimum log with Sentry, then re-throw or return error
- ❌ Returning 200 OK for a failed operation
- ❌ Exposing Postgres error messages to users ("duplicate key value violates unique constraint...")
- ❌ Logging PII in error context (phone number, name, bKash account)
- ❌ Using print() or debugPrint() in production — use Sentry
- ❌ Throwing from Server Actions — return ActionResult { success: false }
