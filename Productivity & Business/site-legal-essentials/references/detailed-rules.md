# Detailed rules — 10 Things Your Site Needs So a Lawyer Never Emails You

Read this file when applying a tip in depth, handling an edge case, or troubleshooting. Creator quotes live in `references/reel-source.md`; do not repeat them here. This file is general information from the reel, not legal advice.

### Tip 1: Privacy policy
- **Do:** Ask: "What data do you collect, why do you collect it, and who sees it?" Option A: Write a privacy policy that says what you collect and why, as in What we collect, Why we collect it, Who sees it. Option B: Leave the site with no privacy policy. Default to Option A if the user has no preference.
- **Guard:** Do not copy a privacy policy that does not match what the site actually collects. Tell the user to have a lawyer review it.
- **Troubleshooting:** If the policy is vague, list each data type from the signup form first, then write why each one is collected.

### Tip 2: Terms of service
- **Do:** Ask: "What are the rules for accounts, payments, and what is not allowed?" Option A: Write terms and get them agreed to up front at signup with a checkbox. Option B: Leave signup with no agreed rules. Default to Option A if the user has no preference.
- **Guard:** Do not hide terms where no one agrees to them. Tell the user to have a lawyer review them.
- **Troubleshooting:** If there is a dispute and no rules, check whether the signup flow records agreement before account creation.

### Tip 3: Cookie consent
- **Do:** Ask: "Where are your visitors, and should trackers stay off until yes?" Option A: Show a cookie banner and keep Analytics, Ad pixel, and Heatmap off until Accept. Option B: Run trackers on with no banner. Default to Option A if the user has no preference.
- **Guard:** Do not run trackers before consent where the law requires consent. Do not invent a law name.
- **Troubleshooting:** If trackers still run before Accept, check that the banner controls tracker loading and not only banner display.

### Tip 4: Licensed images
- **Do:** Ask: "Which images have a license and receipt, and which were saved from Google?" Option A: Buy the photo or shoot your own and keep the receipt, as in License #48213 Paid $12. Option B: Keep Google grabs with no license. Default to Option A if the user has no preference.
- **Guard:** Do not keep a watermarked or unlicensed image on a live site.
- **Troubleshooting:** If a claim arrives for an image, check for a license receipt that covers web use for that photo.

### Tip 5: Licensed fonts
- **Do:** Ask: "Which fonts are used, and does each have a web license?" Option A: Buy a web license, paid once in the demo. Option B: Keep a downloaded font with no license. Default to Option A if the user has no preference.
- **Guard:** Do not assume a downloaded font is licensed for web use.
- **Troubleshooting:** If a font looks right locally but is not licensed, check the license type before shipping it.

### Tip 6: Alt text, keyboard nav
- **Do:** Ask: "What should each image say to a screen reader, and can Tab reach every button?" Option A: Add alt text such as Paint swatches on a wall and make Tab reach every button. Option B: Leave alt empty and mouse only. Default to Option A if the user has no preference.
- **Guard:** Do not leave alt empty on a meaningful image. Do not trap keyboard focus.
- **Troubleshooting:** If a screen reader only says Image, check for empty alt text. If Tab does nothing, check focus order and visible focus.

### Tip 7: Unsubscribe link
- **Do:** Ask: "Which emails are marketing emails, and does each have an unsubscribe link?" Option A: Put an unsubscribe link in every marketing email, one click and they are out. Option B: Send marketing email with no way off the list. Default to Option A if the user has no preference.
- **Guard:** Do not hide the unsubscribe link or require a login to opt out.
- **Troubleshooting:** If people cannot get off the list, check the email footer for a working unsubscribe link.

### Tip 8: Consent before texts
- **Do:** Ask: "How is consent recorded before the first marketing text?" Option A: Require a ticked checkbox such as Yes, text me offers and record the date, as in Ticked on Dec 9. Option B: Send texts without a yes. Default to Option A if the user has no preference.
- **Guard:** Do not send a marketing text before consent. Keep the opt-in record.
- **Troubleshooting:** If a text was sent without a yes, check whether the checkbox was ticked and recorded before sending.

### Tip 9: Refund policy
- **Do:** Ask: "What is the refund deal, and should it show at checkout?" Option A: Show a clear refund policy at checkout, 30-day money back in the demo. Option B: Leave checkout with no refund policy. Default to Option A if the user has no preference.
- **Guard:** Do not promise a refund deal the business will not honor. Tell the user to have a lawyer review it.
- **Troubleshooting:** If chargebacks happen, check whether buyers saw the refund deal up front before paying.

### Tip 10: Disclaimers on results
- **Do:** Ask: "Which testimonials claim results, and should a disclaimer sit next to each one?" Option A: Add a disclaimer such as Results vary, not a guarantee, next to the testimonial. Option B: Leave the testimonial reading like a promise with no disclaimer. Default to Option A if the user has no preference.
- **Guard:** Do not present one customer result as a guaranteed result for everyone.
- **Troubleshooting:** If a testimonial reads like a promise, check for a disclaimer in the same view as the claim.
