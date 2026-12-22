---
name: realtime-features
description: Supabase Realtime patterns for HaatBazar. Use when implementing live order updates, chat, or RFQ bids, or when user mentions "realtime", "live updates", "WebSocket", "chat", "RFQ bid", "order status", or "subscribe to changes".
---

# Realtime Features — HaatBazar

## Scope (Strictly Limited)
Supabase Realtime subscriptions are ONLY used for three domains:
1. **Order status updates** — buyer/seller see order state changes live
2. **Chat messages** — real-time chat between buyer and seller
3. **RFQ bids** — transport companies see new bids on their RFQs live

Do NOT open Realtime subscriptions for: listings, notifications, payments, subscriptions, or profile data.
Use PostgREST + TanStack Query polling with appropriate staleTime for everything else.

## Flutter — Supabase Realtime Subscription Pattern
```dart
// lib/features/order/data/order_realtime_source.dart

class OrderRealtimeSource {
  final SupabaseClient _supabase;
  RealtimeChannel? _channel;

  Stream<OrderStatus> subscribeToOrderStatus(String orderId) {
    // Always unsubscribe the old channel before creating a new one
    _channel?.unsubscribe();

    final controller = StreamController<OrderStatus>();

    _channel = _supabase
      .channel('order:$orderId')
      .onPostgresChanges(
        event: PostgresChangeEvent.update,
        schema: 'public',
        table: 'orders',
        filter: PostgresChangeFilter(
          type: PostgresChangeFilterType.eq,
          column: 'id',
          value: orderId,
        ),
        callback: (payload) {
          final newStatus = OrderStatus.fromJson(payload.newRecord);
          controller.add(newStatus);
        },
      )
      .subscribe();

    return controller.stream;
  }

  void dispose() {
    _channel?.unsubscribe();
    _channel = null;
  }
}
```

## Flutter — Riverpod StreamProvider for Realtime
```dart
// lib/features/order/domain/order_provider.dart

@riverpod
Stream<OrderStatus> orderStatus(OrderStatusRef ref, String orderId) {
  final source = ref.watch(orderRealtimeSourceProvider);

  // Automatically cancels subscription when provider is disposed
  ref.onDispose(() => source.dispose());

  return source.subscribeToOrderStatus(orderId);
}

// In widget:
// ref.watch(orderStatusProvider(orderId)).when(...)
```

## Flutter — Chat Subscription
```dart
// lib/features/chat/data/chat_realtime_source.dart

Stream<ChatMessage> subscribeToChat(String chatRoomId) {
  return _supabase
    .from('chat_messages')
    .stream(primaryKey: ['id'])
    .eq('chat_room_id', chatRoomId)
    .order('created_at')
    .map((rows) => rows.map(ChatMessage.fromJson).toList())
    // Note: .stream() returns all rows; use filter + listen for append-only
    // For chat, re-fetch last 50 messages + subscribe for new inserts
}
```

## Subscription Cleanup (Critical)
```dart
// Every subscription must be cleaned up:
// 1. In Riverpod: use ref.onDispose
// 2. In StatefulWidget: in dispose()
// 3. In a service: expose a dispose() method

// ❌ Memory leak: no cleanup
_supabase.channel('order:$id').subscribe()

// ✅ Correct: cleanup on dispose
final channel = _supabase.channel('order:$id').subscribe();
ref.onDispose(() => channel.unsubscribe());
```

## RLS on Realtime Channels
Supabase Realtime respects RLS policies. Ensure:
```sql
-- Orders: users can only subscribe to their own orders
CREATE POLICY "order_realtime_access" ON orders
  FOR SELECT USING (
    buyer_id = auth.uid() OR seller_id = auth.uid()
  );

-- Chat messages: only participants can receive messages
CREATE POLICY "chat_realtime_access" ON chat_messages
  FOR SELECT USING (
    EXISTS (
      SELECT 1 FROM chat_rooms
      WHERE id = chat_room_id
        AND (buyer_id = auth.uid() OR seller_id = auth.uid())
    )
  );
```

## When NOT to Use Realtime
| Feature | Better Approach |
|---|---|
| Subscription status | TanStack Query refetch on window focus (staleTime: 2m) |
| Notification count | TanStack Query polling (refetchInterval: 30s) |
| Product listings | PostgREST + manual refresh |
| Payment verification status | PostgREST + TanStack Query (staleTime: 30s) |
| Activity log | PostgREST + manual load more |

## Anti-Patterns
- ❌ Opening a Realtime channel for every component render — open once per domain, share via provider
- ❌ No cleanup on unsubscribe — causes memory leaks and stale subscriptions
- ❌ Realtime for features where polling is sufficient — unnecessary WebSocket connection overhead
- ❌ Skipping RLS on tables that use Realtime — Realtime does not bypass RLS
- ❌ Admin dashboard using Realtime — admin uses polling via TanStack Query (no persistent connection needed)
