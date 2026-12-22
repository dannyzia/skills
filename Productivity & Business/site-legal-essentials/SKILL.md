---
name: site-legal-essentials
description: >-
  Audits a website for 10 legal essentials from the reel, covering privacy policy, terms of service, cookie consent, licensed images, licensed fonts, alt text and keyboard navigation, unsubscribe link, consent before texts, refund policy, and disclaimers on results. Use this skill whenever the user asks to make a site compliant, avoid legal trouble, add a privacy policy, terms, cookie banner, unsubscribe link, refund policy, or disclaimer, even if they do not ask for site legal essentials by name. Covers policies, consent, licensed assets, accessibility, and claims. Do not use for 3D character animation, full video editing, marketing video effects, or general brand logo design.
---

# 10 Things Your Site Needs So a Lawyer Never Emails You

From Mindsetaffiliates — '10 things your site needs so a lawyer NEVER EMAILS YOU' — an animated checklist shown on a Room Notes demo site. Each item shows a risky Before and a safer After, from privacy policy to disclaimers on testimonials.

## When to use this skill

Use it when:
- The user wants to audit a website, landing page, checkout, email, or text flow for legal basics
- The user is adding a privacy policy, terms, cookie banner, unsubscribe link, refund policy, or disclaimer
- The user asks what pages or checks a site needs before launch

Do not use it for 3D character animation, full video editing, marketing video effects, or general brand logo design, because this pack only covers the 10 site checks shown in the reel.

## Before you start

- This pack summarizes a reel for general information. It is not legal advice and it cannot guarantee that a lawyer will never email you. Tell the user to consult a qualified lawyer for their country, state, and business before relying on any policy.
- No external tools are required. Apply the checks to any website, app, checkout, email, or text flow.
- No law, regulation, or deadline is named in the reel. Do not invent a law name, fine, or deadline. The reel only says ask first where the law says so for cookies.
- If the user has no specific site, page, or flow to audit, ask which site to audit instead of inventing a substitute.

## Workflow

### 1. Policies and claims

Theme: Write the rules and limits where buyers and users can see them up front. Covers Tips 1, 2, 9, 10. Read `references/detailed-rules.md` when applying these tips in depth. Read `references/automation-rules.md` when running them as automatic checks.

*Why:* A policy that says what you collect, what the rules are, and what happens with refunds and results prevents disputes later.

### 2. Consent and opt-out

Theme: Ask first for cookies and texts, and make email opt-out one click. Covers Tips 3, 7, 8. Read `references/detailed-rules.md` when applying these tips in depth. Read `references/automation-rules.md` when running them as automatic checks.

*Why:* Consent before tracking or texting, plus a clear way out, is the difference between permission and a complaint.

### 3. Licensed assets and access

Theme: Use only images and fonts you have a license for, and make the site work without sight or a mouse. Covers Tips 4, 5, 6. Read `references/detailed-rules.md` when applying these tips in depth. Read `references/automation-rules.md` when running them as automatic checks.

*Why:* A Google grab or an unlicensed font can trigger a claim, and a site that needs sight or a mouse shuts people out.

## When things go wrong

| Situation | What to do |
|---|---|
| A privacy policy, terms, or refund policy is copied without checking what the business actually does | Stop and ask what data is collected, what the rules are, and what the refund deal is, then tell the user to have a lawyer review the draft |
| A cookie banner is added but trackers run before the user says yes | Keep Analytics, Ad pixel, and Heatmap off until the user accepts, as in the Room Notes demo |
| An image or font has no license or receipt | Remove it, buy the license, or shoot and create your own, and keep the receipt |
| A testimonial reads like a promise with no disclaimer | Add a results disclaimer next to the testimonial and confirm the wording with the user |

## Output format

Use the Audit shape when checking or fixing a site that already exists.

```text
## Site Legal Audit — [Site name]
### Audit
- [x] 1. Privacy policy — Pass / Fixed / N/A
- [x] 2. Terms of service — Pass / Fixed / N/A
- [x] 3. Cookie consent — Pass / Fixed / N/A
- [x] 4. Licensed images — Pass / Fixed / N/A
- [x] 5. Licensed fonts — Pass / Fixed / N/A
- [x] 6. Alt text, keyboard nav — Pass / Fixed / N/A
- [x] 7. Unsubscribe link — Pass / Fixed / N/A
- [x] 8. Consent before texts — Pass / Fixed / N/A
- [x] 9. Refund policy — Pass / Fixed / N/A
- [x] 10. Disclaimers on results — Pass / Fixed / N/A
### Changes Applied
- Tip [N]: [Before] -> [After] ([Location])
### Needs Your Input
- Tip [N]: [Question or Option A vs Option B]
```

## Verification

- [ ] Every Human Only tip has a question with Option A and Option B from this reel
- [ ] No law name, fine, deadline, or guarantee is invented
- [ ] The output tells the user this is general information, not legal advice

## Bundled resources

Read these only when the task needs them.

- `references/reel-source.md` — full transcript of on-screen text and captions, visual notes, timestamps, and provenance. Read when a tip wording, visual context, or confidence is unclear.
- `references/detailed-rules.md` — full Do, Guard, and Troubleshooting for all 10 tips. Read when applying a tip in depth, handling an edge case, or troubleshooting.
- `references/automation-rules.md` — automatic checks for Auto-Apply and Default + Confirm tips only. Read when running checks automatically.

## Examples

**Example 1 — Room Notes cookie banner**

Input:
```text
Before: Room Notes site runs Analytics on, Ad pixel on, and Heatmap on with no cookie banner.
```

Output:
```text
After: Room Notes site keeps Analytics off, Ad pixel off, and Heatmap off, and shows We use cookies, Trackers stay off until you say yes, with Decline and Accept.
Fix: Ask first where the law says so, and keep trackers off until the user says yes.
```

## Notes for future editors

- Source: Mindsetaffiliates — '10 things your site needs so a lawyer NEVER EMAILS YOU' (Facebook, 2026-12-18, https://www.facebook.com/share/r/1GqDRzdgvi/).
- Classification: Tip List (Modular). Transcript Quality: High.
- Tip count: 10
- Provenance flags: No law names shown. No Low-evidence tips. Human Only tips: 1, 2, 9.
