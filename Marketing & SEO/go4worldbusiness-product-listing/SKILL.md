---
name: go4worldbusiness-product-listing
description: "Use when listing products on go4worldbusiness.com console."
---

# go4worldbusiness Product Listing

Drive the member console form at https://www.go4worldbusiness.com/member/console/edit/updateproduct/new/new/0 (attached via the user's Opera CDP session, session name `opera-cdp`). Company: Indigo Export Venture (Bangladesh produce exporter; loading port Chattogram; sample cost borne by Buyer; brand/trademark Indigo Export Venture).

## Hidden server-side length limits (form shows no maxlength; first submit fails if exceeded)

- Product Name: 48 chars max
- Delivery Time: 10 chars max → use "7-10 days"
- Key Specifications 1-4 and Key Advantages 1-4: 80 chars each
- Errors render as `.error`/`.help-block` near the field AFTER a failed POST; stale errors persist client-side after fixing values — ignore and resubmit.

## Form field IDs (prefix `member_edit_prefproduct_`)

- prod_name, prod_productGrade, prod_minPrice, prod_maxPrice
- prod_rateUnit (select: "Metric Ton"), prod_incoterm (select: "CFR")
- description (textarea)
- deliveryTimeQty + deliveryTimeUnits (select: "Metric Tonnes")
- deliveryTime, packDetails, capacity, mfgCountry (select: "Bangladesh")
- sample_0=Yes radio, sampleCost_0=Buyer radio
- prod_sellercode, prod_standards, prod_trademarkName, prod_loadingPort
- prod_usageOrApplication (textarea)
- prod_isFeatured_0=Yes radio, brand, modelNo, hsCode
- keySpec1..4, keyAdv1..4

## Fill method

Use native setter + input/change events (React/jQuery pickup): `Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype,'value').set.call(el, val)` then dispatch both events. Selects: find option by text, set value, dispatch change. Radios: `.click()`.

## Submit flow

1. JS-click the submit button (type=submit, text "Next >") inside the form containing prod_name.
2. A bootbox `.modal` confirm appears ("Confirm Update! ... no further changes till Editorial Team reviews"). Poll up to 8s, JS-click its "Yes" button.
3. Success = the tab navigates to /member/console/edit/manageproducts. Verify the product name appears there in a detail block with price/MOQ.
4. If the tab stays on the form URL, re-check `.error` fields, fix, resubmit.

## Buyer inquiries (/inquiries/send/buyleads/<id>/<slug>)

- Form: textarea `form_message` + captcha input `form[captcha]` + submit `form_save` ("Inquire Now").
- Captcha: image at `img[alt="captcha"]` (~160x50, dark blue on white). Fetch its src in page context (fetch to blob to dataURL), save to disk, read with vision_analyze, fill case-sensitive.
- Success: navigates to /inquiries/send with "Thanks. Your Inquiry has been sent for: <lead title>".
- QUOTA (free plan): 1 buyer contact per DAY. After that: error "you can only contact limited number of buyers". GOLD=50/day, SILVER=10/day. Leads marked PREMIUM MEMBERS ONLY need a paid plan regardless.
- Buyer directories: /buyers/<product>.html. Leads: a[href*="/inquiries/send/buyleads/"], walk up to container with Wanted + Product Description text.

## Gotchas

- The harness's controlled tab can flip to about:blank mid-flow; recover by `cdp('Target.getTargets')` → attach per-targetId → raw `Runtime.evaluate` with session_id.
- Multiple tabs of the same URL accumulate; identify the filled one by reading prod_name.value per tab before acting.
- After a listing is submitted it locks until editorial approval — no edits.
- Drafts placeholder values to confirm with user each time: production capacity (they picked 100 MT/wk cabbage, 150 MT/wk potatoes), loading port (Chattogram chosen over Mongla).
