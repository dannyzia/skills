---
name: site-handover-checklist
description: >-
  Audits a client website before handover using 10 checks for domain, HTTPS, sitemap, analytics, forms, favicon, link preview image, image compression, login and walkthrough, and monthly care plan. Use this skill whenever the user asks to hand over, deliver, launch, or finish a client site, prepare a handover, or check a site before sending it to a client, even if they do not ask for a site handover checklist by name. Covers go-live basics, client experience checks, and recurring care. Do not use for 3D character animation, full video editing, marketing video effects, or general brand logo design.
---

# 10 Things Before You Hand Over the Site

From Mindsetaffiliates — '10 things before you HAND OVER THE SITE' — an animated checklist shown on a Marlow Roofing demo site. Each item shows a risky Before and a ready After, from connecting their domain to offering a monthly care plan.

## When to use this skill

Use it when:
- The user is about to hand over, deliver, or launch a client website
- The user wants a pre-launch or handover audit for domain, HTTPS, sitemap, analytics, forms, or images
- The user asks what to send a client so they can run the site without calling

Do not use it for 3D character animation, full video editing, marketing video effects, or general brand logo design, because this pack only covers the 10 handover checks shown in the reel.

## Before you start

- No external tools are required to audit. Connecting a domain, forcing HTTPS, submitting a sitemap, and setting up analytics happen in the user hosting, registrar, Google, and analytics accounts.
- No hosting provider, analytics tool, or sitemap tool is named in the reel beyond Google and sitemap.xml. Do not invent a provider, price, or step that is not shown.
- If the user has no specific client site to hand over, ask which site to audit instead of inventing a substitute.
- Login details are sensitive. Confirm a secure way to send them and never share a real password in the audit output.

## Workflow

### 1. Go-live basics

Theme: Put the site on their own name, secure it, get it found, and measure it from day one. Covers Tips 1, 2, 3, 4. Read `references/detailed-rules.md` when applying these tips in depth. Read `references/automation-rules.md` when running them as automatic checks.

*Why:* A test link, a Not secure warning, missing search listing, or no analytics means the client starts blind.

### 2. Client experience checks

Theme: Make leads, tabs, shared links, and load speed work before the client sees them. Covers Tips 5, 6, 7, 8. Read `references/detailed-rules.md` when applying these tips in depth. Read `references/automation-rules.md` when running them as automatic checks.

*Why:* A broken form, missing favicon, blank preview, or heavy photo is what the client and their customers notice first.

### 3. Handover and recurring care

Theme: Send login and a short walkthrough so they can run it, then offer a monthly care plan. Covers Tips 9, 10. Read `references/detailed-rules.md` when applying these tips in depth. Read `references/automation-rules.md` when running them as automatic checks.

*Why:* A walkthrough prevents support calls, and a care plan turns one project into a monthly check.

## When things go wrong

| Situation | What to do |
|---|---|
| The site is still on a test link such as a pages.dev address | Connect their own domain and confirm the exact domain name before handover |
| A page still shows a Not secure warning | Force HTTPS on every page and recheck the address bar |
| A form sends but no lead reaches their inbox | Test every form again and confirm the destination inbox with the client |
| A hero image is several megabytes and the page is still loading | Compress every image and recheck page load, as in 4.8 MB to 433 KB in the demo |

## Output format

Use the Audit shape when checking or fixing a site before handover.

```text
## Site Handover Audit — [Site name]
### Audit
- [x] 1. Connect their domain — Pass / Fixed / N/A
- [x] 2. Force HTTPS — Pass / Fixed / N/A
- [x] 3. Submit the sitemap — Pass / Fixed / N/A
- [x] 4. Set up analytics — Pass / Fixed / N/A
- [x] 5. Test every form — Pass / Fixed / N/A
- [x] 6. Add a favicon — Pass / Fixed / N/A
- [x] 7. Link preview image — Pass / Fixed / N/A
- [x] 8. Compress every image — Pass / Fixed / N/A
- [x] 9. Login + walkthrough — Pass / Fixed / N/A
- [x] 10. A monthly care plan — Pass / Fixed / N/A
### Changes Applied
- Tip [N]: [Before] -> [After] ([Location])
### Needs Your Input
- Tip [N]: [Question or Option A vs Option B]
```

## Verification

- [ ] The site uses their own domain with HTTPS and no Not secure warning on any page
- [ ] Every form was tested and the lead reached their inbox
- [ ] No real password, provider, or price is invented in the output

## Bundled resources

Read these only when the task needs them.

- `references/reel-source.md` — full transcript of on-screen text and captions, visual notes, timestamps, and provenance. Read when a tip wording, visual context, or confidence is unclear.
- `references/detailed-rules.md` — full Do, Guard, and Troubleshooting for all 10 tips. Read when applying a tip in depth, handling an edge case, or troubleshooting.
- `references/automation-rules.md` — automatic checks for Auto-Apply and Default + Confirm tips only. Read when running checks automatically.

## Examples

**Example 1 — Marlow Roofing hero image**

Input:
```text
Before: Marlow Roofing hero-photo.jpg is 4.8 MB and the page is still loading.
```

Output:
```text
After: Marlow Roofing hero-photo.jpg is compressed to 433 KB and the page loads.
Fix: Compress every image, because heavy photos are why sites load slow.
```

## Notes for future editors

- Source: Mindsetaffiliates — '10 things before you HAND OVER THE SITE' (Facebook, 2026-12-14, https://www.facebook.com/share/r/1LZhiQTutH/).
- Classification: Tip List (Modular). Transcript Quality: High.
- Tip count: 10
- Provenance flags: No Low-evidence tips. Human Only tips: 10.
