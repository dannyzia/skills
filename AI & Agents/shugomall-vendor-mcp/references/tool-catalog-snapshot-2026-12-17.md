# Vendor MCP tool catalog snapshot

Extracted verbatim from `SHUGOMALL-MCP-SKILL-DISCOVERY.md`, discovery date 2026-12-17. This catalog documents the 87 tools in the inspected TypeScript bridge and Laravel ToolCatalog by name. Full field-level parity is not automatically tested. Always prefer the live connected tool schema over this dated snapshot.

### `vendor_health`
**Title:** Vendor API health  
**Kind:** read-only · **Ability:** any valid scoped token (hero health only) · **Write gates:** none (immediate write; no dry_run)  
**Endpoint(s):** GET `/api/v1/vendor-mcp/health`  
**Source:** `vendora-vendor-mcp/src/tools.ts:389`  
**Description:** Verify the vendor API is reachable and inspect the authenticated vendor, its store, the token abilities and the rate limits. Call this first when anything looks wrong.

**Input schema:** none (no arguments)

### `vendor_get_summary`
**Title:** Store summary  
**Kind:** read-only · **Ability:** vendor:read, vendor:orders · **Write gates:** none (immediate write; no dry_run)  
**Endpoint(s):** GET `/api/v1/vendor-mcp/summary`  
**Source:** `vendora-vendor-mcp/src/tools.ts:405`  
**Description:** Order count, order total, revenue, order-status breakdown, low-stock count and subscription status for the authenticated store. Defaults to the last 30 days.

**Input schema:** `from`: `z.string().optional().describe('Start date (YYYY-MM-DD). Defaults to 30 days ago.')`; `to`: `z.string().optional().describe('End date (YYYY-MM-DD). Defaults to today.')`

### `vendor_get_store`
**Title:** Get store profile  
**Kind:** read-only · **Ability:** vendor:read · **Write gates:** none (immediate write; no dry_run)  
**Endpoint(s):** GET `/api/v1/vendor-mcp/store`  
**Source:** `vendora-vendor-mcp/src/tools.ts:424`  
**Description:** Read the authenticated store profile, status, vacation mode and wallet balances.

**Input schema:** none (no arguments)

### `vendor_update_store`
**Title:** Update store profile  
**Kind:** mutating / mixed · **Ability:** vendor:write · **Write gates:** none (immediate write; no dry_run)  
**Endpoint(s):** PATCH `/api/v1/vendor-mcp/store`  
**Source:** `vendora-vendor-mcp/src/tools.ts:439`  
**Description:** Update contact/description fields or vacation mode of the authenticated store. Status, ownership and verification cannot be changed: the API answers 422 with the rejected field names.

**Input schema:** `name`: `z.string().min(1).max(255).optional()`; `description`: `z.string().optional()`; `content`: `z.string().optional()`; `email`: `z.string().email().max(255).optional()`; `phone`: `z.string().max(20).optional()`; `address`: `z.string().max(255).optional()`; `country`: `z.string().max(120).optional()`; `state`: `z.string().max(120).optional()`; `city`: `z.string().max(120).optional()`; `zip_code`: `z.string().max(20).optional()`; `company`: `z.string().max(255).optional()`; `logo`: `z.string().max(255).optional()`; `logo_square`: `z.string().max(255).optional()`; `cover_image`: `z.string().max(255).optional()`; `vacation_mode`: `z.boolean().optional()`; `vacation_message`: `z.string().max(500).optional()`

### `vendor_get_subscription`
**Title:** Get subscription  
**Kind:** read-only · **Ability:** vendor:read · **Write gates:** none (immediate write; no dry_run)  
**Endpoint(s):** GET `/api/v1/vendor-mcp/subscription`  
**Source:** `vendora-vendor-mcp/src/tools.ts:463`  
**Description:** Current vendor subscription plan, its dates, quota options and the last ten subscription records.

**Input schema:** none (no arguments)

### `vendor_list_products`
**Title:** List products  
**Kind:** read-only · **Ability:** vendor:read, vendor:products · **Write gates:** none (immediate write; no dry_run)  
**Endpoint(s):** GET `/api/v1/vendor-mcp/products`  
**Source:** `vendora-vendor-mcp/src/tools.ts:478`  
**Description:** Paginated list of products owned by this store. Filters: search (name or SKU), sku, status, stock_status, is_variation, low_stock_threshold.

**Input schema:** `search`: `z.string().optional()`; `sku`: `z.string().optional()`; `status`: `z.enum(['published', 'draft', 'pending']).optional()`; `stock_status`: `z.enum(['in_stock', 'out_of_stock', 'on_backorder']).optional()`; `is_variation`: `z.boolean().optional().describe('true = variation rows only. Default false.')`; `low_stock_threshold`: `z.number().int().min(0).optional()`; `per_page`*: `z.number().int().min(1).max(50).optional()`; `page`*: `z.number().int().min(1).optional()`

### `vendor_get_product`
**Title:** Get product  
**Kind:** read-only · **Ability:** vendor:read, vendor:products · **Write gates:** none (immediate write; no dry_run)  
**Endpoint(s):** GET `/api/v1/vendor-mcp/products/${id}`  
**Source:** `vendora-vendor-mcp/src/tools.ts:506`  
**Description:** One product with its variations and per-variation pricing and stock. A product from another store answers 404.

**Input schema:** `id`*: `z.number().int().positive().describe('Product id owned by the authenticated store.')`

### `vendor_create_product`
**Title:** Create product  
**Kind:** mutating / mixed · **Ability:** vendor:write, vendor:products · **Write gates:** none (immediate write; no dry_run)  
**Endpoint(s):** POST `/api/v1/vendor-mcp/products`  
**Source:** `vendora-vendor-mcp/src/tools.ts:521`  
**Description:** Create a product in this store. The store is taken from the token and cannot be chosen. sale_price must not exceed price; sale_type 0 clears the sale fields.

**Input schema:** `name`*: `z.string().min(1).max(255)`; `sku`: `z.string().max(255).optional()`; `description`: `z.string().optional()`; `content`: `z.string().optional()`; `status`: `z.enum(['published', 'draft', 'pending']).optional()`; `price`: `z.number().min(0).optional()`; `sale_price`: `z.number().min(0).nullable().optional()`; `sale_type`: `z.union([z.literal(0), z.literal(1)]).optional().describe('0 = no sale, 1 = sale.')`; `start_date`: `z.string().nullable().optional().describe('e.g. 2026-11-21 00:00:00')`; `end_date`: `z.string().nullable().optional().describe('e.g. 2026-11-30 23:59:59')`; `quantity`: `z.number().int().min(0).optional()`; `stock_status`: `z.enum(['in_stock', 'out_of_stock', 'on_backorder']).optional()`; `with_storehouse_management`: `z.boolean().optional()`; `allow_checkout_when_out_of_stock`: `z.boolean().optional()`; `weight`: `z.number().min(0).optional()`; `length`: `z.number().min(0).optional()`; `wide`: `z.number().min(0).optional()`; `height`: `z.number().min(0).optional()`; `image`: `z.string().max(255).optional()`; `images`: `z.array(z.string().max(255)).max(20).optional()`; `barcode`: `z.string().max(255).optional()`; `slug`: `z.string().max(255).optional()`

### `vendor_create_product_for_order`
**Title:** Create a product while creating an order  
**Kind:** read-only · **Ability:** vendor:write, vendor:products · **Write gates:** none (immediate write; no dry_run)  
**Endpoint(s):** POST `/api/v1/vendor-mcp/products/create-when-creating-order`  
**Source:** `vendora-vendor-mcp/src/tools.ts:544`  
**Description:** The order screen create-a-product modal: creates a simple product in this store from a name and optional price/quantity, then returns it so it can be added to the order. Only these four fields are accepted, store_id cannot be chosen, and status defaults to published.

**Input schema:** `name`*: `z.string().min(1).max(250)`; `price`: `z.number().min(0).optional().describe('Defaults to 0, like a blank price field.')`; `quantity`: `z.number().int().min(0).optional()`; `status`: `z.enum(['published', 'draft', 'pending']).optional()`

### `vendor_download_product_template`
**Title:** Download the product import template  
**Kind:** read-only · **Ability:** vendor:read, vendor:products · **Write gates:** none (immediate write; no dry_run)  
**Endpoint(s):** POST `/api/v1/vendor-mcp/products/template`  
**Source:** `vendora-vendor-mcp/src/tools.ts:569`  
**Description:** The panel download-example route: a csv with the header row and one example row, ready to be filled in and sent to vendor_validate_import_products and then to the import endpoint. The panel also streams xlsx; a tool result is text, so only csv is available and the API refuses format=xlsx with 422 format_not_supported.

**Input schema:** `format`: `z.enum(['csv']).optional()`

### `vendor_validate_import_products`
**Title:** Validate a product import without writing  
**Kind:** read-only · **Ability:** vendor:write, vendor:products · **Write gates:** none (immediate write; no dry_run)  
**Endpoint(s):** POST `/api/v1/vendor-mcp/products/validate-import`  
**Source:** `vendora-vendor-mcp/src/tools.ts:591`  
**Description:** The panel validate step: runs rows through the import own planner and reports, per row, whether it would be created, updated or why it would fail (invalid cell, missing sku or name, duplicate sku in the batch, unknown id, ambiguous sku). It never writes anything, so it has no dry_run switch, and its rules are the import rules: a row reported clean here imports clean there.

**Input schema:** `products`: `z .array( z.object({ id: z.number().int().positive().optional(), sku: z.string().max(255).optional(), name: z.string().max(255).optional(), description: z.string().optional(), price: z.number().min(0).optional(), sale_price: z.number().min(0).nullable().optional(), sale_type: z.union([z.literal(0), z.literal(1)]).optional(), quantity: z.number().int().min(0).optional(), status: z.enum(['published', 'draft', 'pending']).optional(), stock_status: stockStatus.optional(), with_storehouse_management: z.boolean().optional(), barcode: z.string().max(255).optional(), weight: z.number().min(0).optional(), }), ) .max(200) .optional()`; `csv`: `z.string().max(2000000).optional()`

### `vendor_update_product`
**Title:** Update product  
**Kind:** mutating / mixed · **Ability:** vendor:write, vendor:products · **Write gates:** none (immediate write; no dry_run)  
**Endpoint(s):** PATCH `/api/v1/vendor-mcp/products/${id}`  
**Source:** `vendora-vendor-mcp/src/tools.ts:633`  
**Description:** Patch one product of this store. Only supplied fields change. Fields owned by variations (price, stock, sku, weight…) are ignored and reported in ignored_fields once the product has variations.

**Input schema:** `id`*: `z.number().int().positive().describe('Product id owned by the authenticated store.')`; `sku`: `z.string().max(255).optional()`; `description`: `z.string().optional()`; `content`: `z.string().optional()`; `status`: `z.enum(['published', 'draft', 'pending']).optional()`; `price`: `z.number().min(0).optional()`; `sale_price`: `z.number().min(0).nullable().optional()`; `sale_type`: `z.union([z.literal(0), z.literal(1)]).optional().describe('0 = no sale, 1 = sale.')`; `start_date`: `z.string().nullable().optional().describe('e.g. 2026-11-21 00:00:00')`; `end_date`: `z.string().nullable().optional().describe('e.g. 2026-11-30 23:59:59')`; `quantity`: `z.number().int().min(0).optional()`; `stock_status`: `z.enum(['in_stock', 'out_of_stock', 'on_backorder']).optional()`; `with_storehouse_management`: `z.boolean().optional()`; `allow_checkout_when_out_of_stock`: `z.boolean().optional()`; `weight`: `z.number().min(0).optional()`; `length`: `z.number().min(0).optional()`; `wide`: `z.number().min(0).optional()`; `height`: `z.number().min(0).optional()`; `image`: `z.string().max(255).optional()`; `images`: `z.array(z.string().max(255)).max(20).optional()`; `barcode`: `z.string().max(255).optional()`; `slug`: `z.string().max(255).optional()`

### `vendor_delete_product`
**Title:** Delete product  
**Kind:** mutating / mixed · **Ability:** vendor:write, vendor:products · **Write gates:** confirm_delete  
**Endpoint(s):** DELETE `/api/v1/vendor-mcp/products/${id}`  
**Source:** `vendora-vendor-mcp/src/tools.ts:659`  
**Description:** Permanently delete one product of this store, including its variations. The API refuses without confirm_delete=true; that flag is never set automatically.

**Input schema:** `id`*: `z.number().int().positive().describe('Product id owned by the authenticated store.')`; `confirm_delete`*: `z .boolean() .default(false) .describe('Set true only after a human explicitly approved this delete.')`

### `vendor_update_inventory`
**Title:** Update inventory  
**Kind:** mutating / mixed · **Ability:** vendor:write, vendor:inventory · **Write gates:** none (immediate write; no dry_run)  
**Endpoint(s):** PATCH `/api/v1/vendor-mcp/products/${id}/inventory`  
**Source:** `vendora-vendor-mcp/src/tools.ts:682`  
**Description:** Change stock quantity, stock status or storehouse management for one product of this store.

**Input schema:** `id`*: `z.number().int().positive().describe('Product id owned by the authenticated store.')`; `quantity`: `z.number().int().min(0).optional()`; `stock_status`: `z.enum(['in_stock', 'out_of_stock', 'on_backorder']).optional()`; `with_storehouse_management`: `z.boolean().optional()`

### `vendor_update_pricing`
**Title:** Update pricing  
**Kind:** mutating / mixed · **Ability:** vendor:write, vendor:products · **Write gates:** none (immediate write; no dry_run)  
**Endpoint(s):** PATCH `/api/v1/vendor-mcp/products/${id}/pricing`  
**Source:** `vendora-vendor-mcp/src/tools.ts:711`  
**Description:** Change price, sale price or sale window for one simple product of this store. Configurable products are rejected with 422 configurable_product_pricing_unsupported; set prices on the variations instead.

**Input schema:** `id`*: `z.number().int().positive().describe('Product id owned by the authenticated store.')`; `price`: `z.number().min(0).optional()`; `sale_price`: `z.number().min(0).nullable().optional()`; `sale_type`: `z.union([z.literal(0), z.literal(1)]).optional()`; `start_date`: `z.string().nullable().optional()`; `end_date`: `z.string().nullable().optional()`

### `vendor_manage_variations`
**Title:** Create, update or delete a variation  
**Kind:** mutating / mixed · **Ability:** vendor:write, vendor:products · **Write gates:** confirm_delete  
**Endpoint(s):** POST/DELETE/PATCH `/api/v1/vendor-mcp/products/${parentId}/variations`, `/api/v1/vendor-mcp/products/${parentId}/variations/${variationId}`  
**Source:** `vendora-vendor-mcp/src/tools.ts:740`  
**Description:** Variations of a product in this store. action=create needs attribute_ids and price; action=update patches the supplied fields; action=delete is permanent and needs confirm_delete=true (never set automatically).

**Input schema:** `action`*: `z.enum(['create', 'update', 'delete'])`; `product_id`*: `z.number().int().positive().describe('Product id owned by the authenticated store.').describe('The configurable parent product id.')`; `variation_id`: `z.number().int().positive().optional().describe('Required for update and delete.')`; `attribute_ids`: `z.array(z.number().int().positive()).min(1).optional()`; `sku`: `z.string().max(255).optional()`; `price`: `z.number().min(0).optional()`; `sale_price`: `z.number().min(0).nullable().optional()`; `sale_type`: `z.union([z.literal(0), z.literal(1)]).optional()`; `quantity`: `z.number().int().min(0).optional()`; `stock_status`: `z.enum(['in_stock', 'out_of_stock', 'on_backorder']).optional()`; `with_storehouse_management`: `z.boolean().optional()`; `is_default`: `z.boolean().optional()`; `image`: `z.string().max(255).optional()`; `description`: `z.string().optional()`; `confirm_delete`*: `z .boolean() .default(false) .describe('Set true only after a human explicitly approved this delete.')`

### `vendor_list_orders`
**Title:** List orders  
**Kind:** read-only · **Ability:** vendor:read, vendor:orders · **Write gates:** none (immediate write; no dry_run)  
**Endpoint(s):** GET `/api/v1/vendor-mcp/orders`  
**Source:** `vendora-vendor-mcp/src/tools.ts:824`  
**Description:** Paginated orders of this store, including pending and unfinished ones. Filters: status, payment_status, search (order code), date range.

**Input schema:** `status`: `z .enum(['pending', 'processing', 'completed', 'canceled', 'partial_returned', 'returned']) .optional()`; `payment_status`: `z .enum(['pending', 'completed', 'refunding', 'refunded', 'fraud', 'failed', 'canceled']) .optional()`; `search`: `z.string().optional().describe('Order code substring.')`; `from`: `z.string().optional().describe('Start date (YYYY-MM-DD).')`; `to`: `z.string().optional().describe('End date (YYYY-MM-DD).')`; `per_page`*: `z.number().int().min(1).max(50).optional()`; `page`*: `z.number().int().min(1).optional()`

### `vendor_get_order`
**Title:** Get order  
**Kind:** read-only · **Ability:** vendor:read, vendor:orders · **Write gates:** none (immediate write; no dry_run)  
**Endpoint(s):** GET `/api/v1/vendor-mcp/orders/${id}`  
**Source:** `vendora-vendor-mcp/src/tools.ts:855`  
**Description:** One order of this store with its items, shipping address and shipment. Only fulfilment data is returned: no customer email or payment credentials.

**Input schema:** `id`*: `z.number().int().positive().describe('Order id belonging to the authenticated store.')`

### `vendor_update_shipment`
**Title:** Update shipment  
**Kind:** mutating / mixed · **Ability:** vendor:write, vendor:orders · **Write gates:** none (immediate write; no dry_run)  
**Endpoint(s):** PATCH `/api/v1/vendor-mcp/orders/${id}/shipment`  
**Source:** `vendora-vendor-mcp/src/tools.ts:871`  
**Description:** Create or update the shipment of an order in this store: status, tracking id, carrier, tracking link, note or dates. An order from another store answers 404.

**Input schema:** `id`*: `z.number().int().positive().describe('Order id belonging to the authenticated store.')`; `status`: `z.enum(['pending', 'picking', 'delivered', 'canceled']).optional()`; `tracking_id`: `z.string().max(255).optional()`; `shipping_company_name`: `z.string().max(255).optional()`; `tracking_link`: `z.string().max(255).optional()`; `note`: `z.string().max(1000).optional()`; `date_shipped`: `z.string().optional()`; `estimate_date_shipped`: `z.string().optional()`

### `vendor_get_shippo_shipment`
**Title:** Get the Shippo panel of an order  
**Kind:** read-only · **Ability:** vendor:read, vendor:orders · **Write gates:** none (immediate write; no dry_run)  
**Endpoint(s):** GET `/api/v1/vendor-mcp/orders/${id}/shippo`  
**Source:** `vendora-vendor-mcp/src/tools.ts:902`  
**Description:** The vendor dashboard Shippo panel of one order: the quoted shipment, its selected rate, the parcel, the cash-on-delivery amount and whether a label can still be bought. Only works when the order uses a Shippo shipping method and has a quoted shipment; otherwise it answers 422 not_a_shippo_order or 404 shippo_shipment_not_found.

**Input schema:** `id`*: `z.number().int().positive().describe('Order id belonging to the authenticated store.')`

### `vendor_get_shippo_rates`
**Title:** Re-quote the Shippo rates of an order  
**Kind:** read-only · **Ability:** vendor:read, vendor:orders · **Write gates:** none (immediate write; no dry_run)  
**Endpoint(s):** GET `/api/v1/vendor-mcp/orders/${id}/shippo/rates`  
**Source:** `vendora-vendor-mcp/src/tools.ts:918`  
**Description:** The panel's view-other-rates accordion: re-quote the Shippo shipment stored for the order and list the rates other than the selected one, cheapest first, with the selected rate reported separately.

**Input schema:** `id`*: `z.number().int().positive().describe('Order id belonging to the authenticated store.')`

### `vendor_buy_shippo_label`
**Title:** Buy the Shippo label of an order  
**Kind:** mutating / mixed · **Ability:** vendor:write, vendor:orders · **Write gates:** confirm_purchase  
**Endpoint(s):** POST `/api/v1/vendor-mcp/orders/${id}/shippo/transaction`  
**Source:** `vendora-vendor-mcp/src/tools.ts:934`  
**Description:** Buy the shipping label of the rate the shipment is on, like the panel's ready-to-be-shipped-out button: the shipment gets its tracking id, tracking link, label url and ready-to-be-shipped-out status, with two shipment history rows. It spends the store balance at Shippo and cannot be refunded, so it is refused without confirm_purchase=true; a canceled order, a shipment already on its way or an order without a rate answers 422 transaction_not_allowed.

**Input schema:** `id`*: `z.number().int().positive().describe('Order id belonging to the authenticated store.')`; `confirm_purchase`*: `z .boolean() .default(false) .describe('Set true only after a human explicitly approved spending money on this shipping label.')`

### `vendor_update_shippo_rate`
**Title:** Switch the Shippo rate of an order  
**Kind:** mutating / mixed · **Ability:** vendor:write, vendor:orders · **Write gates:** none (immediate write; no dry_run)  
**Endpoint(s):** PATCH `/api/v1/vendor-mcp/orders/${id}/shippo/rate`  
**Source:** `vendora-vendor-mcp/src/tools.ts:957`  
**Description:** Move the order and its shipment onto another rate of the re-quoted Shippo shipment, like the panel's update-rate button. The order's shipping option, and with it the amount the customer is charged, changes; an unknown service token answers 422 rate_not_found.

**Input schema:** `id`*: `z.number().int().positive().describe('Order id belonging to the authenticated store.')`; `shipping_option`*: `z.string().max(120).describe('The servicelevel.token of a rate from vendor_get_shippo_rates.')`

### `vendor_delete_order`
**Title:** Delete order  
**Kind:** mutating / mixed · **Ability:** vendor:write, vendor:orders · **Write gates:** confirm_delete  
**Endpoint(s):** DELETE `/api/v1/vendor-mcp/orders/${id}`  
**Source:** `vendora-vendor-mcp/src/tools.ts:980`  
**Description:** Permanently delete one finished order of this store: its items, histories, shipment, invoice and payment go with it and its products are restocked. The API refuses while order deletion is disabled in the ecommerce or marketplace settings, for an unfinished order, and without confirm_delete=true; that flag is never set automatically.

**Input schema:** `id`*: `z.number().int().positive().describe('Order id belonging to the authenticated store.')`; `confirm_delete`*: `z .boolean() .default(false) .describe('Set true only after a human explicitly approved this delete.')`

### `vendor_update_order`
**Title:** Update order notes  
**Kind:** mutating / mixed · **Ability:** vendor:write, vendor:orders · **Write gates:** none (immediate write; no dry_run)  
**Endpoint(s):** POST `/api/v1/vendor-mcp/orders/${id}/edit`  
**Source:** `vendora-vendor-mcp/src/tools.ts:1003`  
**Description:** Write the two note fields of the panel's order edit form: description is kept on the order, private_notes is staff only. Only supplied fields change, so leaving one out keeps its stored value; no field of this endpoint can change items, totals or status. Without either field the API answers 422 nothing_to_update.

**Input schema:** `id`*: `z.number().int().positive().describe('Order id belonging to the authenticated store.')`; `description`: `z.string().max(400).nullable().optional().describe('Order note stored on the order.')`; `private_notes`: `z.string().max(1000).nullable().optional().describe('Private staff note stored on the order.')`

### `vendor_bulk_delete`
**Title:** Bulk delete table rows  
**Kind:** mutating / mixed · **Ability:** vendor:write · **Write gates:** confirm_delete  
**Endpoint(s):** POST `/api/v1/vendor-mcp/tables/bulk-actions`  
**Source:** `vendora-vendor-mcp/src/tools.ts:1027`  
**Description:** Delete many rows at once, like the panel's checkboxes plus its delete-many modal. table is products, coupons or messages; only rows of this store are deleted, and an id from another store is reported in skipped instead of being touched. The API refuses without confirm_delete=true, never set automatically. The response lists the deleted and skipped ids; when no id belongs to the store the answer is 404 bulk_action_none_found.

**Input schema:** `table`*: `z.enum(['products', 'coupons', 'messages']).describe('Vendor table whose rows are deleted.')`; `ids`*: `z .array(z.number().int().positive()) .min(1) .max(100) .describe('Ids of rows owned by the authenticated store.')`; `confirm_delete`*: `z .boolean() .default(false) .describe('Set true only after a human explicitly approved this delete.')`

### `vendor_list_revenues`
**Title:** List revenues  
**Kind:** read-only · **Ability:** vendor:read, vendor:payouts · **Write gates:** none (immediate write; no dry_run)  
**Endpoint(s):** GET `/api/v1/vendor-mcp/revenues`  
**Source:** `vendora-vendor-mcp/src/tools.ts:1054`  
**Description:** Paginated revenue rows for this vendor with amount/fee/subtotal totals for the filtered range.

**Input schema:** `from`: `z.string().optional().describe('Start date (YYYY-MM-DD).')`; `to`: `z.string().optional().describe('End date (YYYY-MM-DD).')`; `type`: `z.string().max(60).optional()`; `per_page`*: `z.number().int().min(1).max(50).optional()`; `page`*: `z.number().int().min(1).optional()`

### `vendor_list_withdrawals`
**Title:** List withdrawals  
**Kind:** read-only · **Ability:** vendor:read, vendor:payouts · **Write gates:** none (immediate write; no dry_run)  
**Endpoint(s):** GET `/api/v1/vendor-mcp/withdrawals`  
**Source:** `vendora-vendor-mcp/src/tools.ts:1078`  
**Description:** Paginated withdrawal requests of this vendor. Bank account details and proof images are never returned.

**Input schema:** `status`: `z.enum(['pending', 'processing', 'completed', 'canceled', 'refused']).optional()`; `per_page`*: `z.number().int().min(1).max(50).optional()`; `page`*: `z.number().int().min(1).optional()`

### `vendor_request_withdrawal`
**Title:** Request a withdrawal  
**Kind:** mutating / mixed · **Ability:** vendor:write, vendor:payouts · **Write gates:** none (immediate write; no dry_run)  
**Endpoint(s):** POST `/api/v1/vendor-mcp/withdrawals`  
**Source:** `vendora-vendor-mcp/src/tools.ts:1101`  
**Description:** Create a pending withdrawal request from this vendor wallet. The configured fee is added to the amount and the whole total is deducted from the balance immediately; an administrator still approves the payout. Requests beyond the available balance answer 422 insufficient_balance.

**Input schema:** `amount`*: `z.number().min(1).describe('Amount to withdraw, before the marketplace fee.')`; `description`: `z.string().max(400).optional()`

### `vendor_list_coupons`
**Title:** List coupons  
**Kind:** read-only · **Ability:** vendor:read, vendor:products · **Write gates:** none (immediate write; no dry_run)  
**Endpoint(s):** GET `/api/v1/vendor-mcp/coupons`  
**Source:** `vendora-vendor-mcp/src/tools.ts:1124`  
**Description:** Paginated coupons of this store with their usage. Filters: search (code or title), active (currently usable only).

**Input schema:** `search`: `z.string().max(120).optional().describe('Code or title substring.')`; `active`: `z.boolean().optional().describe('true = only coupons usable right now.')`; `per_page`*: `z.number().int().min(1).max(50).optional()`; `page`*: `z.number().int().min(1).optional()`

### `vendor_create_coupon`
**Title:** Create coupon  
**Kind:** mutating / mixed · **Ability:** vendor:write, vendor:products · **Write gates:** none (immediate write; no dry_run)  
**Endpoint(s):** POST `/api/v1/vendor-mcp/coupons`  
**Source:** `vendora-vendor-mcp/src/tools.ts:1148`  
**Description:** Create a coupon code for this store. type_option=amount discounts a fixed amount, type_option=percentage discounts up to 100 percent. The code is unique platform-wide and coupons never stack with promotions.

**Input schema:** `code`*: `z.string().min(1).max(20).describe('The code the customer types, e.g. EID25.')`; `title`: `z.string().max(120).optional().describe('Internal label.')`; `value`*: `z.number().min(0).describe('Amount or percentage, matching type_option.')`; `type_option`*: `z.enum(['amount', 'percentage'])`; `quantity`: `z.number().int().min(1).optional().describe('How many times the coupon may be used.')`; `start_date`: `z.string().optional().describe('e.g. 2026-11-21 00:00:00')`; `end_date`: `z.string().optional().describe('e.g. 2026-11-30 23:59:59')`; `description`: `z.string().max(1000).optional()`

### `vendor_generate_coupon_code`
**Title:** Generate a coupon code  
**Kind:** mutating / mixed · **Ability:** vendor:write, vendor:products · **Write gates:** none (immediate write; no dry_run)  
**Endpoint(s):** POST `/api/v1/vendor-mcp/coupons/generate-code`  
**Source:** `vendora-vendor-mcp/src/tools.ts:1177`  
**Description:** Generate the vendor dashboard coupon-code button: twelve uppercase characters that no coupon on the platform uses yet. Nothing is saved until the code is sent to vendor_create_coupon; each call returns a different code.

**Input schema:** none (no arguments)

### `vendor_delete_coupon`
**Title:** Delete coupon  
**Kind:** mutating / mixed · **Ability:** vendor:write, vendor:products · **Write gates:** confirm_delete  
**Endpoint(s):** DELETE `/api/v1/vendor-mcp/coupons/${id}`  
**Source:** `vendora-vendor-mcp/src/tools.ts:1191`  
**Description:** Permanently delete one coupon of this store. The API refuses without confirm_delete=true; that flag is never set automatically.

**Input schema:** `id`*: `z.number().int().positive().describe('Coupon id owned by the authenticated store.')`; `confirm_delete`*: `z .boolean() .default(false) .describe('Set true only after a human explicitly approved this delete.')`

### `vendor_list_media`
**Title:** Browse the media library  
**Kind:** read-only · **Ability:** vendor:read, vendor:products · **Write gates:** none (immediate write; no dry_run)  
**Endpoint(s):** GET `/api/v1/vendor-mcp/media`  
**Source:** `vendora-vendor-mcp/src/tools.ts:1214`  
**Description:** Paginated files of this store's media library, the folder every vendor upload is written to, with the subfolders that hold files. Filters: folder (a subfolder of the store folder) and search (file name). Files of other stores are never listed.

**Input schema:** `folder`: `z.string().max(190).optional().describe('Subfolder of the store upload folder, e.g. products.')`; `search`: `z.string().max(120).optional().describe('File name substring.')`; `per_page`*: `z.number().int().min(1).max(50).optional()`; `page`*: `z.number().int().min(1).optional()`

### `vendor_get_media`
**Title:** Get a media file  
**Kind:** read-only · **Ability:** vendor:read, vendor:products · **Write gates:** none (immediate write; no dry_run)  
**Endpoint(s):** GET `/api/v1/vendor-mcp/media/${id}`  
**Source:** `vendora-vendor-mcp/src/tools.ts:1238`  
**Description:** One file of this store's media library by id: name, url, mime type, size, folder and upload time. A file of another store answers 404 media_not_found.

**Input schema:** `id`*: `z.number().int().positive().describe('Media file id belonging to the authenticated store.')`

### `vendor_get_revenue_chart`
**Title:** Revenue chart  
**Kind:** read-only · **Ability:** vendor:read · **Write gates:** none (immediate write; no dry_run)  
**Endpoint(s):** GET `/api/v1/vendor-mcp/chart/month`  
**Source:** `vendora-vendor-mcp/src/tools.ts:1254`  
**Description:** The vendor dashboard revenue chart: one point per day for the selected range, one series per currency, credit revenues added and debit revenues subtracted, with the series total. Defaults to the last 30 days.

**Input schema:** `date_from`: `z.string().optional().describe('Start date (YYYY-MM-DD). Defaults to 30 days ago.')`; `date_to`: `z.string().optional().describe('End date (YYYY-MM-DD). Defaults to today.')`

### `vendor_list_shipments`
**Title:** List shipments  
**Kind:** read-only · **Ability:** vendor:read, vendor:orders · **Write gates:** none (immediate write; no dry_run)  
**Endpoint(s):** GET `/api/v1/vendor-mcp/shipments`  
**Source:** `vendora-vendor-mcp/src/tools.ts:1276`  
**Description:** Paginated shipments of this store, newest first, the vendor dashboard shipments table. Filters: status, order_id, search (tracking id, carrier or order code).

**Input schema:** `status`: `z.string().max(60).optional().describe('A shipping status value, e.g. picking or delivered.')`; `order_id`: `z.number().int().positive().describe('Order id belonging to the authenticated store.').optional()`; `search`: `z.string().max(120).optional().describe('Tracking id, carrier or order code substring.')`; `per_page`*: `z.number().int().min(1).max(50).optional()`; `page`*: `z.number().int().min(1).optional()`

### `vendor_get_shipment`
**Title:** Get a shipment  
**Kind:** read-only · **Ability:** vendor:read, vendor:orders · **Write gates:** none (immediate write; no dry_run)  
**Endpoint(s):** GET `/api/v1/vendor-mcp/shipments/${id}`  
**Source:** `vendora-vendor-mcp/src/tools.ts:1301`  
**Description:** One shipment of this store with its order code and its latest history entries. A shipment of another store answers 404 shipment_not_found.

**Input schema:** `id`*: `z.number().int().positive().describe('Shipment id belonging to the authenticated store.')`

### `vendor_delete_shipment`
**Title:** Delete a shipment  
**Kind:** mutating / mixed · **Ability:** vendor:write, vendor:orders · **Write gates:** confirm_delete  
**Endpoint(s):** DELETE `/api/v1/vendor-mcp/shipments/${id}`  
**Source:** `vendora-vendor-mcp/src/tools.ts:1317`  
**Description:** Permanently delete one shipment of this store, the dashboard's delete action. The order, its items and its payment stay untouched; the API refuses without confirm_delete=true, which is never set automatically.

**Input schema:** `id`*: `z.number().int().positive().describe('Shipment id belonging to the authenticated store.')`; `confirm_delete`*: `z .boolean() .default(false) .describe('Set true only after a human explicitly approved this delete.')`

### `vendor_delete_return`
**Title:** Delete a return request  
**Kind:** mutating / mixed · **Ability:** vendor:write, vendor:orders · **Write gates:** confirm_delete  
**Endpoint(s):** DELETE `/api/v1/vendor-mcp/returns/${id}`  
**Source:** `vendora-vendor-mcp/src/tools.ts:1340`  
**Description:** Permanently delete one return request of this store, the dashboard's delete action. Its order, items and refunds stay as they are; the API refuses without confirm_delete=true, which is never set automatically.

**Input schema:** `id`*: `z.number().int().positive().describe('Return request id belonging to the authenticated store.')`; `confirm_delete`*: `z .boolean() .default(false) .describe('Set true only after a human explicitly approved this delete.')`

### `vendor_get_settings`
**Title:** Get tax and payout settings  
**Kind:** read-only · **Ability:** vendor:read · **Write gates:** none (immediate write; no dry_run)  
**Endpoint(s):** GET `/api/v1/vendor-mcp/settings`  
**Source:** `vendora-vendor-mcp/src/tools.ts:1364`  
**Description:** Tax information and payout method of the authenticated vendor, plus the payout methods this platform allows and the field names each one needs. Stored bank and account values are never returned: only the names of the fields already filled in.

**Input schema:** none (no arguments)

### `vendor_update_tax_information`
**Title:** Update tax information  
**Kind:** mutating / mixed · **Ability:** vendor:write · **Write gates:** none (immediate write; no dry_run)  
**Endpoint(s):** PATCH `/api/v1/vendor-mcp/settings/tax-information`  
**Source:** `vendora-vendor-mcp/src/tools.ts:1380`  
**Description:** Set the business name, tax id and tax address the platform keeps for this vendor. Only supplied fields change; the others keep their stored value.

**Input schema:** `business_name`: `z.string().max(255).nullable().optional()`; `tax_id`: `z.string().max(255).nullable().optional()`; `address`: `z.string().max(255).nullable().optional()`

### `vendor_update_payout_information`
**Title:** Update payout information  
**Kind:** mutating / mixed · **Ability:** vendor:write, vendor:payouts · **Write gates:** none (immediate write; no dry_run)  
**Endpoint(s):** PATCH `/api/v1/vendor-mcp/settings/payout-information`  
**Source:** `vendora-vendor-mcp/src/tools.ts:1407`  
**Description:** Choose how this vendor is paid and store the details of that method. Read vendor_get_settings first: payout_payment_method must be one of the method keys it lists, and bank_info must use that method field names. Values are never returned afterwards.

**Input schema:** `payout_payment_method`*: `z.string().max(60).describe('Payout method key from vendor_get_settings.')`; `bank_info`*: `z .record(z.union([z.string(), z.null()])) .describe('Field values for the chosen method, keyed by the field names vendor_get_settings lists for it.')`

### `vendor_confirm_order`
**Title:** Confirm order  
**Kind:** mutating / mixed · **Ability:** vendor:write, vendor:orders · **Write gates:** none (immediate write; no dry_run)  
**Endpoint(s):** PATCH `/api/v1/vendor-mcp/orders/${id}/confirm`  
**Source:** `vendora-vendor-mcp/src/tools.ts:1432`  
**Description:** Mark an order of this store as confirmed; a pending order moves to processing. The confirmation email is attempted and reported in email_sent. Confirming twice answers 422 order_already_confirmed.

**Input schema:** `id`*: `z.number().int().positive().describe('Order id belonging to the authenticated store.')`

### `vendor_cancel_order`
**Title:** Cancel order  
**Kind:** mutating / mixed · **Ability:** vendor:write, vendor:orders · **Write gates:** confirm_cancel  
**Endpoint(s):** PATCH `/api/v1/vendor-mcp/orders/${id}/cancel`  
**Source:** `vendora-vendor-mcp/src/tools.ts:1444`  
**Description:** Cancel an order that is still pending or processing. This restocks its products, cancels a pending payment and notifies the customer; a payment already completed is left untouched and nothing is refunded. Refused without confirm_cancel=true, which is never set automatically. Shipped or delivered orders answer 422 order_not_cancelable.

**Input schema:** `id`*: `z.number().int().positive().describe('Order id belonging to the authenticated store.')`; `confirm_cancel`: `z .boolean() .default(false) .describe('Set true only after a human explicitly approved this cancellation.')`; `reason`: `z .enum([ 'change-mind', 'found-better-price', 'out-of-stock', 'shipping-delays', 'incorrect-address', 'out-of-service-area', 'customer-requested', 'not-as-described', 'payment-issues', 'unforeseen-circumstances', 'technical-issues', 'other', ]) .optional()`; `reason_description`: `z.string().max(400).optional().describe('Required when reason is other.')`

### `vendor_update_order_address`
**Title:** Update shipping address  
**Kind:** mutating / mixed · **Ability:** vendor:write, vendor:orders · **Write gates:** none (immediate write; no dry_run)  
**Endpoint(s):** PATCH `/api/v1/vendor-mcp/orders/${id}/address`  
**Source:** `vendora-vendor-mcp/src/tools.ts:1486`  
**Description:** Correct the shipping name, phone or address of an order of this store. Only supplied fields change. A cancelled order answers 422 order_not_editable.

**Input schema:** `id`*: `z.number().int().positive().describe('Order id belonging to the authenticated store.')`; `name`: `z.string().max(255).optional()`; `phone`: `z.string().max(20).optional()`; `country`: `z.string().max(120).nullable().optional()`; `state`: `z.string().max(120).nullable().optional()`; `city`: `z.string().max(120).nullable().optional()`; `address`: `z.string().max(255).optional()`; `zip_code`: `z.string().max(20).nullable().optional()`

### `vendor_resend_order_email`
**Title:** Resend order confirmation email  
**Kind:** mutating / mixed · **Ability:** vendor:write, vendor:orders · **Write gates:** none (immediate write; no dry_run)  
**Endpoint(s):** POST `/api/v1/vendor-mcp/orders/${id}/resend-confirmation`  
**Source:** `vendora-vendor-mcp/src/tools.ts:1515`  
**Description:** Send the order confirmation email again for an order of this store. The response reports email_sent; false means the template is disabled or the order has no customer email.

**Input schema:** `id`*: `z.number().int().positive().describe('Order id belonging to the authenticated store.')`

### `vendor_update_cod_status`
**Title:** Update cash-on-delivery status  
**Kind:** mutating / mixed · **Ability:** vendor:write, vendor:orders · **Write gates:** none (immediate write; no dry_run)  
**Endpoint(s):** PATCH `/api/v1/vendor-mcp/orders/${id}/cod-status`  
**Source:** `vendora-vendor-mcp/src/tools.ts:1528`  
**Description:** Record whether cash on delivery was collected for the shipment of an order in this store. completed also marks the order payment completed, so only use it when the cash was actually received. The order needs a shipment first.

**Input schema:** `id`*: `z.number().int().positive().describe('Order id belonging to the authenticated store.')`; `status`*: `z.enum(['pending', 'completed']).describe('completed confirms the order payment.')`

### `vendor_get_order_document`
**Title:** Get an order document  
**Kind:** read-only · **Ability:** vendor:read, vendor:orders · **Write gates:** none (immediate write; no dry_run)  
**Endpoint(s):** GET `/api/v1/vendor-mcp/orders/${id}/documents/${document}`  
**Source:** `vendora-vendor-mcp/src/tools.ts:1544`  
**Description:** Download one document of an order in this store: the invoice PDF, the shipping label PDF, or the customer payment proof image. A file cannot travel as a file over MCP, so the bytes are returned base64 encoded with file_name, mime_type and size; decode content before writing it. Documents above 8 MB answer 422 document_too_large instead of being truncated.

**Input schema:** `id`*: `z.number().int().positive().describe('Order id belonging to the authenticated store.')`; `document`*: `z.enum(['invoice', 'shipping_label', 'payment_proof'])`

### `vendor_list_returns`
**Title:** List return requests  
**Kind:** read-only · **Ability:** vendor:read, vendor:orders · **Write gates:** none (immediate write; no dry_run)  
**Endpoint(s):** GET `/api/v1/vendor-mcp/returns`  
**Source:** `vendora-vendor-mcp/src/tools.ts:1564`  
**Description:** Paginated return requests opened against this store, newest first. Filter with status. Customer email is never returned.

**Input schema:** `status`: `z.enum(['pending', 'processing', 'completed', 'canceled']).optional()`; `per_page`*: `z.number().int().min(1).max(50).optional()`; `page`*: `z.number().int().min(1).optional()`

### `vendor_get_return`
**Title:** Get return request  
**Kind:** read-only · **Ability:** vendor:read, vendor:orders · **Write gates:** none (immediate write; no dry_run)  
**Endpoint(s):** GET `/api/v1/vendor-mcp/returns/${id}`  
**Source:** `vendora-vendor-mcp/src/tools.ts:1587`  
**Description:** One return request of this store with its returned items. A request from another store answers 404.

**Input schema:** `id`*: `z.number().int().positive().describe('Return request id owned by the authenticated store.')`

### `vendor_update_return`
**Title:** Update return request status  
**Kind:** mutating / mixed · **Ability:** vendor:write, vendor:orders · **Write gates:** none (immediate write; no dry_run)  
**Endpoint(s):** PATCH `/api/v1/vendor-mcp/returns/${id}`  
**Source:** `vendora-vendor-mcp/src/tools.ts:1603`  
**Description:** Move a return request of this store to another status. completed restocks the returned items and the customer is notified; completed and canceled are terminal, so a further change answers 422 return_status_locked.

**Input schema:** `id`*: `z.number().int().positive().describe('Return request id owned by the authenticated store.')`; `return_status`*: `z.enum(['pending', 'processing', 'completed', 'canceled'])`; `description`: `z.string().max(400).optional().describe('Shown to the customer in the status email.')`

### `vendor_list_attributes`
**Title:** List product attributes  
**Kind:** read-only · **Ability:** vendor:read, vendor:products · **Write gates:** none (immediate write; no dry_run)  
**Endpoint(s):** GET `/api/v1/vendor-mcp/attributes`  
**Source:** `vendora-vendor-mcp/src/tools.ts:1627`  
**Description:** Attribute sets and their values that products on this platform can use. The value ids are the only legal attribute_ids for vendor_manage_variations and vendor_generate_product_versions.

**Input schema:** none (no arguments)

### `vendor_list_tags`
**Title:** List product tags  
**Kind:** read-only · **Ability:** vendor:read, vendor:products · **Write gates:** none (immediate write; no dry_run)  
**Endpoint(s):** GET `/api/v1/vendor-mcp/tags`  
**Source:** `vendora-vendor-mcp/src/tools.ts:1643`  
**Description:** Paginated product tags of the platform. Filter with search (tag name).

**Input schema:** `search`: `z.string().max(120).optional()`; `per_page`*: `z.number().int().min(1).max(50).optional()`; `page`*: `z.number().int().min(1).optional()`

### `vendor_set_product_tags`
**Title:** Set product tags  
**Kind:** mutating / mixed · **Ability:** vendor:write, vendor:products · **Write gates:** none (immediate write; no dry_run)  
**Endpoint(s):** PATCH `/api/v1/vendor-mcp/products/${id}/tags`  
**Source:** `vendora-vendor-mcp/src/tools.ts:1665`  
**Description:** Replace the whole tag list of one product of this store. A name that does not exist yet is created. Send an empty list to clear every tag.

**Input schema:** `id`*: `z.number().int().positive().describe('Product id owned by the authenticated store.')`; `tags`*: `z.array(z.string().max(120)).max(20)`

### `vendor_set_product_relations`
**Title:** Set related, up-sell and cross-sell products  
**Kind:** mutating / mixed · **Ability:** vendor:write, vendor:products · **Write gates:** none (immediate write; no dry_run)  
**Endpoint(s):** PATCH `/api/v1/vendor-mcp/products/${id}/relations`  
**Source:** `vendora-vendor-mcp/src/tools.ts:1681`  
**Description:** Replace the related, up-sell or cross-sell list of one product of this store. Every id must be another non-variation product of the same store. A list that is not supplied is left unchanged; an empty array clears that list.

**Input schema:** `id`*: `z.number().int().positive().describe('Product id owned by the authenticated store.')`; `related_ids`: `z.array(z.number().int().positive()).max(20).optional()`; `up_sale_ids`: `z.array(z.number().int().positive()).max(20).optional()`; `cross_sale_ids`: `z.array(z.number().int().positive()).max(20).optional()`

### `vendor_list_reviews`
**Title:** List product reviews  
**Kind:** read-only · **Ability:** vendor:read, vendor:products · **Write gates:** none (immediate write; no dry_run)  
**Endpoint(s):** GET `/api/v1/vendor-mcp/reviews`  
**Source:** `vendora-vendor-mcp/src/tools.ts:1709`  
**Description:** Paginated reviews of this store products with star rating, comment and moderation status. Filters: product_id, status, star. Customer email is never returned.

**Input schema:** `product_id`: `z.number().int().positive().describe('Product id owned by the authenticated store.').optional()`; `status`: `z.enum(['published', 'pending', 'draft']).optional()`; `star`: `z.number().int().min(1).max(5).optional()`; `per_page`*: `z.number().int().min(1).max(50).optional()`; `page`*: `z.number().int().min(1).optional()`

### `vendor_list_messages`
**Title:** List customer messages  
**Kind:** read-only · **Ability:** vendor:read · **Write gates:** none (immediate write; no dry_run)  
**Endpoint(s):** GET `/api/v1/vendor-mcp/messages`  
**Source:** `vendora-vendor-mcp/src/tools.ts:1735`  
**Description:** Paginated messages customers sent to this store, newest first. The body is shortened in the list; use vendor_get_message for the full text.

**Input schema:** `search`: `z.string().max(120).optional().describe('Matches name, email or message body.')`; `per_page`*: `z.number().int().min(1).max(50).optional()`; `page`*: `z.number().int().min(1).optional()`

### `vendor_get_message`
**Title:** Get customer message  
**Kind:** read-only · **Ability:** vendor:read · **Write gates:** none (immediate write; no dry_run)  
**Endpoint(s):** GET `/api/v1/vendor-mcp/messages/${id}`  
**Source:** `vendora-vendor-mcp/src/tools.ts:1758`  
**Description:** One message of this store with its full body.

**Input schema:** `id`*: `z.number().int().positive().describe('Message id owned by the authenticated store.')`

### `vendor_delete_message`
**Title:** Delete customer message  
**Kind:** mutating / mixed · **Ability:** vendor:write · **Write gates:** confirm_delete  
**Endpoint(s):** DELETE `/api/v1/vendor-mcp/messages/${id}`  
**Source:** `vendora-vendor-mcp/src/tools.ts:1773`  
**Description:** Permanently delete one message of this store. The API refuses without confirm_delete=true; that flag is never set automatically.

**Input schema:** `id`*: `z.number().int().positive().describe('Message id owned by the authenticated store.')`; `confirm_delete`*: `z .boolean() .default(false) .describe('Set true only after a human explicitly approved this delete.')`

### `vendor_list_subscription_plans`
**Title:** List subscription plans  
**Kind:** read-only · **Ability:** vendor:read · **Write gates:** none (immediate write; no dry_run)  
**Endpoint(s):** GET `/api/v1/vendor-mcp/subscription/plans`  
**Source:** `vendora-vendor-mcp/src/tools.ts:1796`  
**Description:** The published subscription plans a vendor can buy, with price, duration and the quota options each plan grants.

**Input schema:** none (no arguments)

### `vendor_list_subscription_invoices`
**Title:** List subscription invoices  
**Kind:** read-only · **Ability:** vendor:read · **Write gates:** none (immediate write; no dry_run)  
**Endpoint(s):** GET `/api/v1/vendor-mcp/subscription/invoices`  
**Source:** `vendora-vendor-mcp/src/tools.ts:1812`  
**Description:** Paginated billing history of this vendor subscription charges: code, totals, tax, status and paid date. The dashboard serves the same rows as a PDF; a file cannot travel over MCP, so the invoice is returned as data.

**Input schema:** `status`: `z.enum(['pending', 'paid', 'cancelled']).optional()`; `from`: `z.string().max(40).optional().describe('Only invoices created on or after this date (YYYY-MM-DD).')`; `to`: `z.string().max(40).optional().describe('Only invoices created on or before this date (YYYY-MM-DD).')`; `per_page`*: `z.number().int().min(1).max(50).optional()`; `page`*: `z.number().int().min(1).optional()`

### `vendor_get_subscription_invoice`
**Title:** Get subscription invoice  
**Kind:** read-only · **Ability:** vendor:read · **Write gates:** none (immediate write; no dry_run)  
**Endpoint(s):** GET `/api/v1/vendor-mcp/subscription/invoices/${id}`  
**Source:** `vendora-vendor-mcp/src/tools.ts:1837`  
**Description:** One subscription invoice of this vendor with its amounts, tax and the billing block snapshotted when it was issued.

**Input schema:** `id`*: `z.number().int().positive().describe('Subscription invoice id for the authenticated vendor.')`

### `vendor_subscribe_to_plan`
**Title:** Buy a subscription plan  
**Kind:** mutating / mixed · **Ability:** vendor:write · **Write gates:** confirm_purchase  
**Endpoint(s):** POST `/api/v1/vendor-mcp/subscription/checkout`  
**Source:** `vendora-vendor-mcp/src/tools.ts:1855`  
**Description:** Start a subscription for this vendor. A free plan is activated immediately; payment_method=balance charges the vendor wallet; a gateway method answers with checkout_url, the page the vendor must open to pay. Nothing is charged until the gateway confirms. Refused without confirm_purchase=true, and while a previous request is still awaiting payment or approval. Read vendor_list_subscription_plans first.

**Input schema:** `plan_id`*: `z.number().int().positive().describe('Published plan id from vendor_list_subscription_plans.')`; `payment_method`: `z .string() .max(60) .optional() .describe('balance, or a gateway key such as cod, bank_transfer, sslcommerz. Omit only for a free plan.')`; `auto_renew`: `z.boolean().optional().describe('Renew this plan automatically when it ends.')`; `confirm_purchase`: `z .boolean() .default(false) .describe('Set true only after a human approved this purchase.')`; `billing_save_address`: `z.boolean().optional()`; `billing_name`: `z.string().max(255).optional()`; `billing_email`: `z.string().email().max(255).optional()`; `billing_phone`: `z.string().max(20).optional()`; `billing_address`: `z.string().max(255).optional()`; `billing_country`: `z.string().max(120).optional()`; `billing_state`: `z.string().max(120).optional()`; `billing_city`: `z.string().max(120).optional()`; `billing_zip_code`: `z.string().max(20).optional()`; `billing_tax_id`: `z.string().max(60).optional()`

### `vendor_set_subscription_auto_renew`
**Title:** Set subscription auto-renew  
**Kind:** mutating / mixed · **Ability:** vendor:write · **Write gates:** none (immediate write; no dry_run)  
**Endpoint(s):** PATCH `/api/v1/vendor-mcp/subscription/auto-renew`  
**Source:** `vendora-vendor-mcp/src/tools.ts:1896`  
**Description:** Turn automatic renewal of the current subscription on or off. Only the flag changes: the plan, its dates and its price stay as they are, and no payment is taken. A vendor without an active subscription answers 422 no_active_subscription.

**Input schema:** `auto_renew`*: `z.boolean().describe('true renews automatically when the paid period ends.')`

### `vendor_cancel_subscription`
**Title:** Cancel subscription  
**Kind:** mutating / mixed · **Ability:** vendor:write · **Write gates:** confirm_cancel  
**Endpoint(s):** PATCH `/api/v1/vendor-mcp/subscription/cancel`  
**Source:** `vendora-vendor-mcp/src/tools.ts:1911`  
**Description:** Cancel the current subscription immediately, exactly as the dashboard does. The remaining period is not refunded and nothing is prorated, so the API refuses without confirm_cancel=true; that flag is never set automatically. A vendor without an active subscription answers 422 no_active_subscription.

**Input schema:** `confirm_cancel`: `z .boolean() .default(false) .describe('Set true only after a human approved cancelling the subscription.')`

### `vendor_generate_product_versions`
**Title:** Generate product versions  
**Kind:** mutating / mixed · **Ability:** vendor:write, vendor:products · **Write gates:** none (immediate write; no dry_run)  
**Endpoint(s):** POST `/api/v1/vendor-mcp/products/${id}/versions/generate`  
**Source:** `vendora-vendor-mcp/src/tools.ts:1936`  
**Description:** Create every combination of the supplied attribute values as versions of one configurable product of this store. Prices and SKUs are derived by the platform from the parent product. A product that already has versions answers 422 versions_exist; delete them first or use vendor_manage_variations.

**Input schema:** `id`*: `z.number().int().positive().describe('Product id owned by the authenticated store.').describe('Configurable product id owned by the authenticated store.')`; `attributes`*: `z.array(z.number().int().positive()).min(1).describe('Attribute value ids from vendor_list_attributes.')`

### `vendor_update_product_versions`
**Title:** Save several product versions  
**Kind:** mutating / mixed · **Ability:** vendor:write, vendor:products · **Write gates:** none (immediate write; no dry_run)  
**Endpoint(s):** PATCH `/api/v1/vendor-mcp/products/${id}/versions`  
**Source:** `vendora-vendor-mcp/src/tools.ts:1954`  
**Description:** Write several versions of one product in one call, keyed by version id, exactly as the dashboard version grid does. Only fields a version owns are written (price, sale price, sale window, sku, barcode, quantity, stock status, weight and dimensions, images). If any id does not belong to the product nothing is written and the call answers 422 version_not_found with unknown_ids.

**Input schema:** `id`*: `z.number().int().positive().describe('Product id owned by the authenticated store.').describe('Configurable product id owned by the authenticated store.')`; `versions`: `z.record( z.object({ price: z.number().min(0).nullable().optional(), sale_price: z.number().min(0).nullable().optional(), sale_type: z.union([z.literal(0), z.literal(1)]).nullable().optional(), start_date: z.string().nullable().optional(), end_date: z.string().nullable().optional(), sku: z.string().max(150).nullable().optional(), barcode: z.string().max(150).nullable().optional(), quantity: z.number().int().min(0).nullable().optional(), stock_status: stockStatus.nullable().optional(), with_storehouse_management: z.boolean().nullable().optional(), weight: z.number().min(0).nullable().optional(), length: z.number().min(0).nullable().optional(), wide: z.number().min(0).nullable().optional(), height: z.number().min(0).nullable().optional(), images: z.array(z.string().max(255)).max(20).nullable().optional(), }), )`

### `vendor_export_products`
**Title:** Export products  
**Kind:** read-only · **Ability:** vendor:read, vendor:products · **Write gates:** none (immediate write; no dry_run)  
**Endpoint(s):** GET `/api/v1/vendor-mcp/products/export`  
**Source:** `vendora-vendor-mcp/src/tools.ts:1989`  
**Description:** The store catalogue as editable rows, ready to be sent back to vendor_import_products. Filters: search, status, stock_status, updated_since. The column order is returned in the response so an export can be edited without guessing.

**Input schema:** `search`: `z.string().max(120).optional().describe('Matches product name or sku.')`; `status`: `z.enum(['published', 'draft', 'pending']).optional()`; `stock_status`: `z.enum(['in_stock', 'out_of_stock', 'on_backorder']).optional()`; `updated_since`: `z.string().max(40).optional().describe('Only rows changed on or after this date (YYYY-MM-DD).')`; `per_page`: `z.number().int().min(1).max(200).optional()`; `page`*: `z.number().int().min(1).optional()`

### `vendor_import_products`
**Title:** Import products  
**Kind:** mutating / mixed · **Ability:** vendor:write, vendor:products · **Write gates:** dry_run default true, confirm_write  
**Endpoint(s):** POST `/api/v1/vendor-mcp/products/import`  
**Source:** `vendora-vendor-mcp/src/tools.ts:2015`  
**Description:** Create or update up to 200 products in one call. A row matches an existing product by id or sku; a row that matches nothing is created and must carry a name and sku. Rows arrive as JSON (products) or as the CSV text vendor_download_product_template returns, and vendor_validate_import_products reports the same row errors before anything is written. Dry run by default: nothing is written until dry_run=false is sent together with confirm_write=true, after a human approved the import. Read summary and data instead of assuming the batch succeeded; when every row fails the call answers 422 import_failed.

**Input schema:** `products`: `z .array( z.object({ id: z.number().int().positive().optional(), sku: z.string().max(255).optional(), name: z.string().max(255).optional(), description: z.string().optional(), price: z.number().min(0).nullable().optional(), sale_price: z.number().min(0).nullable().optional(), sale_type: z.union([z.literal(0), z.literal(1)]).nullable().optional(), quantity: z.number().int().min(0).nullable().optional(), status: z.enum(['published', 'draft', 'pending']).optional(), stock_status: stockStatus.optional(), with_storehouse_management: z.boolean().optional(), barcode: z.string().max(255).nullable().optional(), weight: z.number().min(0).nullable().optional(), }), ) .min(1) .max(200) .optional()`; `csv`: `z.string().max(2000000).optional().describe('The filled template as CSV text. Use it instead of products.')`; `dry_run`: `z.boolean().optional().describe('Defaults to true: report what would change and write nothing.')`; `confirm_write`: `z.boolean().optional().describe('Required, together with dry_run=false, only after a human approved the import.')`

### `vendor_upload_media`
**Title:** Upload an image  
**Kind:** mutating / mixed · **Ability:** vendor:write, vendor:products · **Write gates:** none (immediate write; no dry_run)  
**Endpoint(s):** POST `/api/v1/vendor-mcp/media`  
**Source:** `vendora-vendor-mcp/src/tools.ts:2060`  
**Description:** Store an image in this store media library and get back its url, ready to use as product image or store logo. content is the base64 encoded file, optionally with a data: prefix. Only jpg, jpeg, png, webp and gif up to 5 MB are accepted: the bytes are validated server-side and the declared type is never trusted.

**Input schema:** `filename`*: `z.string().min(1).max(120).describe('File name including extension, e.g. main.jpg.')`; `content`*: `z.string().describe('Base64 encoded bytes of the image.')`; `folder`: `z.string().max(120).optional().describe('Media folder. Defaults to the store upload folder.')`

### `vendor_get_withdrawal`
**Title:** Get withdrawal  
**Kind:** read-only · **Ability:** vendor:read, vendor:payouts · **Write gates:** none (immediate write; no dry_run)  
**Endpoint(s):** GET `/api/v1/vendor-mcp/withdrawals/${id}`  
**Source:** `vendora-vendor-mcp/src/tools.ts:2084`  
**Description:** One withdrawal request of this vendor with its amount, fee, balance and status. Bank account details and proof images are never returned.

**Input schema:** `id`*: `z.number().int().positive().describe('Withdrawal id of the authenticated vendor.')`

### `vendor_update_withdrawal`
**Title:** Edit or cancel a withdrawal  
**Kind:** mutating / mixed · **Ability:** vendor:write, vendor:payouts · **Write gates:** none (immediate write; no dry_run)  
**Endpoint(s):** PATCH `/api/v1/vendor-mcp/withdrawals/${id}`  
**Source:** `vendora-vendor-mcp/src/tools.ts:2100`  
**Description:** Change the note of a pending withdrawal request, or cancel it with cancel=true. Cancelling only marks the request cancelled; the reserved amount is released by the administrator, exactly as in the vendor dashboard. A request that is no longer pending answers 422 withdrawal_not_pending.

**Input schema:** `id`*: `z.number().int().positive().describe('Withdrawal id of the authenticated vendor.')`; `cancel`: `z.boolean().optional().describe('true cancels a pending request.')`; `description`: `z.string().max(400).optional()`

### `vendor_get_language_settings`
**Title:** Get vendor language  
**Kind:** read-only · **Ability:** vendor:read · **Write gates:** none (immediate write; no dry_run)  
**Endpoint(s):** GET `/api/v1/vendor-mcp/settings/language`  
**Source:** `vendora-vendor-mcp/src/tools.ts:2125`  
**Description:** The language this vendor has chosen, plus every locale the platform has installed and whether it is multilingual at all. The dashboard stores the same value as customer metadata.

**Input schema:** none (no arguments)

### `vendor_update_language_settings`
**Title:** Set vendor language  
**Kind:** mutating / mixed · **Ability:** vendor:write · **Write gates:** none (immediate write; no dry_run)  
**Endpoint(s):** PATCH `/api/v1/vendor-mcp/settings/language`  
**Source:** `vendora-vendor-mcp/src/tools.ts:2141`  
**Description:** Choose the locale this vendor sees its dashboard in. locale must be one of the keys vendor_get_language_settings returns; a locale the platform has not installed is refused with a validation error rather than stored.

**Input schema:** `locale`*: `z.string().min(1).max(20).describe('Locale key, e.g. en or bn.')`

### `vendor_list_specification_groups`
**Title:** List specification groups  
**Kind:** read-only · **Ability:** vendor:read, vendor:products · **Write gates:** none (immediate write; no dry_run)  
**Endpoint(s):** GET `/api/v1/vendor-mcp/specifications/groups`  
**Source:** `vendora-vendor-mcp/src/tools.ts:2160`  
**Description:** Paginated specification groups owned by this vendor, with how many attributes each one holds. These are the groups a specification table can order.

**Input schema:** `per_page`*: `z.number().int().min(1).max(50).optional()`; `page`*: `z.number().int().min(1).optional()`

### `vendor_create_specification_group`
**Title:** Create specification group  
**Kind:** mutating / mixed · **Ability:** vendor:write, vendor:products · **Write gates:** none (immediate write; no dry_run)  
**Endpoint(s):** POST `/api/v1/vendor-mcp/specifications/groups`  
**Source:** `vendora-vendor-mcp/src/tools.ts:2179`  
**Description:** Create a specification group for this vendor, such as "Display". A group is the heading that holds the attributes shown on a product page.

**Input schema:** `name`*: `z.string().min(1).max(250).describe('Group heading, e.g. Display.')`; `description`: `z.string().max(400).optional()`

### `vendor_update_specification_group`
**Title:** Update specification group  
**Kind:** mutating / mixed · **Ability:** vendor:write, vendor:products · **Write gates:** none (immediate write; no dry_run)  
**Endpoint(s):** PATCH `/api/v1/vendor-mcp/specifications/groups/${id}`  
**Source:** `vendora-vendor-mcp/src/tools.ts:2201`  
**Description:** Rename a specification group of this vendor or change its description. Only supplied fields change; a group of another vendor answers 404.

**Input schema:** `id`*: `z.number().int().positive().describe('Specification group id owned by the authenticated vendor.')`; `name`: `z.string().max(250).optional()`; `description`: `z.string().max(400).optional()`

### `vendor_delete_specification_group`
**Title:** Delete specification group  
**Kind:** mutating / mixed · **Ability:** vendor:write, vendor:products · **Write gates:** confirm_delete  
**Endpoint(s):** DELETE `/api/v1/vendor-mcp/specifications/groups/${id}`  
**Source:** `vendora-vendor-mcp/src/tools.ts:2224`  
**Description:** Permanently delete a specification group of this vendor together with every attribute inside it. The API refuses without confirm_delete=true; that flag is never set automatically.

**Input schema:** `id`*: `z.number().int().positive().describe('Specification group id owned by the authenticated vendor.')`; `confirm_delete`*: `z .boolean() .default(false) .describe('Set true only after a human explicitly approved this delete.')`

### `vendor_list_specification_attributes`
**Title:** List specification attributes  
**Kind:** read-only · **Ability:** vendor:read, vendor:products · **Write gates:** none (immediate write; no dry_run)  
**Endpoint(s):** GET `/api/v1/vendor-mcp/specifications/attributes`  
**Source:** `vendora-vendor-mcp/src/tools.ts:2246`  
**Description:** Paginated specification attributes owned by this vendor with their type, options and default value. Filter with group_id.

**Input schema:** `group_id`: `z.number().int().positive().optional().describe('Only attributes of this group.')`; `per_page`*: `z.number().int().min(1).max(50).optional()`; `page`*: `z.number().int().min(1).optional()`

### `vendor_create_specification_attribute`
**Title:** Create specification attribute  
**Kind:** mutating / mixed · **Ability:** vendor:write, vendor:products · **Write gates:** none (immediate write; no dry_run)  
**Endpoint(s):** POST `/api/v1/vendor-mcp/specifications/attributes`  
**Source:** `vendora-vendor-mcp/src/tools.ts:2269`  
**Description:** Add an attribute to a specification group of this vendor. type=select or type=radio needs options: send plain labels and an id is generated for each. group_id must be one of this vendor groups.

**Input schema:** `group_id`*: `z.number().int().positive().describe('Specification group id owned by the authenticated vendor.')`; `name`*: `z.string().min(1).max(250).describe('Attribute label, e.g. Panel type.')`; `type`*: `z.enum(['text', 'textarea', 'select', 'checkbox', 'radio'])`; `default_value`: `z.string().max(250).nullable().optional()`; `options`: `z.array(specificationOption).max(100).optional()`

### `vendor_update_specification_attribute`
**Title:** Update specification attribute  
**Kind:** mutating / mixed · **Ability:** vendor:write, vendor:products · **Write gates:** none (immediate write; no dry_run)  
**Endpoint(s):** PATCH `/api/v1/vendor-mcp/specifications/attributes/${id}`  
**Source:** `vendora-vendor-mcp/src/tools.ts:2294`  
**Description:** Change the group, name, type, default value or options of a specification attribute of this vendor. Only supplied fields change. Switching to select or radio without stored options answers 422 options_required.

**Input schema:** `id`*: `z.number().int().positive().describe('Specification attribute id owned by the authenticated vendor.')`; `group_id`: `z.number().int().positive().optional().describe('Move the attribute to this group of the same vendor.')`; `name`: `z.string().max(250).optional()`; `type`: `z.enum(['text', 'textarea', 'select', 'checkbox', 'radio']).optional()`; `default_value`: `z.string().max(250).nullable().optional()`; `options`: `z.array(specificationOption).max(100).optional()`

### `vendor_delete_specification_attribute`
**Title:** Delete specification attribute  
**Kind:** mutating / mixed · **Ability:** vendor:write, vendor:products · **Write gates:** confirm_delete  
**Endpoint(s):** DELETE `/api/v1/vendor-mcp/specifications/attributes/${id}`  
**Source:** `vendora-vendor-mcp/src/tools.ts:2320`  
**Description:** Permanently delete one specification attribute of this vendor and detach it from every product. The API refuses without confirm_delete=true; that flag is never set automatically.

**Input schema:** `id`*: `z.number().int().positive().describe('Specification attribute id owned by the authenticated vendor.')`; `confirm_delete`*: `z .boolean() .default(false) .describe('Set true only after a human explicitly approved this delete.')`

### `vendor_list_specification_tables`
**Title:** List specification tables  
**Kind:** read-only · **Ability:** vendor:read, vendor:products · **Write gates:** none (immediate write; no dry_run)  
**Endpoint(s):** GET `/api/v1/vendor-mcp/specifications/tables`  
**Source:** `vendora-vendor-mcp/src/tools.ts:2342`  
**Description:** Paginated specification tables owned by this vendor, each with its ordered groups. A table is what a product page renders as its specification block.

**Input schema:** `per_page`*: `z.number().int().min(1).max(50).optional()`; `page`*: `z.number().int().min(1).optional()`

### `vendor_create_specification_table`
**Title:** Create specification table  
**Kind:** mutating / mixed · **Ability:** vendor:write, vendor:products · **Write gates:** none (immediate write; no dry_run)  
**Endpoint(s):** POST `/api/v1/vendor-mcp/specifications/tables`  
**Source:** `vendora-vendor-mcp/src/tools.ts:2361`  
**Description:** Create a specification table of this vendor and attach groups to it. Every group id must belong to this vendor; order maps a group id to its position, otherwise the list position is used.

**Input schema:** `name`*: `z.string().min(1).max(250).describe('Table name, e.g. Phone specifications.')`; `description`: `z.string().max(400).optional()`; `groups`: `z.array(z.number().int().positive()).max(20).optional()`; `order`: `z.record(z.number().int().min(0)).optional()`

### `vendor_update_specification_table`
**Title:** Update specification table  
**Kind:** mutating / mixed · **Ability:** vendor:write, vendor:products · **Write gates:** none (immediate write; no dry_run)  
**Endpoint(s):** PATCH `/api/v1/vendor-mcp/specifications/tables/${id}`  
**Source:** `vendora-vendor-mcp/src/tools.ts:2385`  
**Description:** Rename a specification table of this vendor, change its description or replace its group list. Only supplied fields change; an empty groups list clears the table.

**Input schema:** `id`*: `z.number().int().positive().describe('Specification table id owned by the authenticated vendor.')`; `name`: `z.string().max(250).optional()`; `description`: `z.string().max(400).optional()`; `groups`: `z.array(z.number().int().positive()).max(20).optional()`; `order`: `z.record(z.number().int().min(0)).optional()`

### `vendor_delete_specification_table`
**Title:** Delete specification table  
**Kind:** mutating / mixed · **Ability:** vendor:write, vendor:products · **Write gates:** confirm_delete  
**Endpoint(s):** DELETE `/api/v1/vendor-mcp/specifications/tables/${id}`  
**Source:** `vendora-vendor-mcp/src/tools.ts:2410`  
**Description:** Permanently delete a specification table of this vendor. Its groups and attributes are kept; only the table and its ordering are removed. The API refuses without confirm_delete=true; that flag is never set automatically.

**Input schema:** `id`*: `z.number().int().positive().describe('Specification table id owned by the authenticated vendor.')`; `confirm_delete`*: `z .boolean() .default(false) .describe('Set true only after a human explicitly approved this delete.')`

## 7. Vendor MCP tenant isolation and security
