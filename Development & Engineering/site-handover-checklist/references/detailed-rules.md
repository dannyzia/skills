# Detailed rules — 10 Things Before You Hand Over the Site

Read this file when applying a tip in depth, handling an edge case, or troubleshooting. Creator quotes live in `references/reel-source.md`; do not repeat them here.

### Tip 1: Connect their domain
- **Do:** Ask: "What is the exact client domain name, and should the test link redirect to it?" Option A: Connect their own domain, as in marlowroofing.com. Option B: Hand over the test link. Default to Option A if the user has no preference.
- **Guard:** Do not hand over a test link as the live site.
- **Troubleshooting:** If the domain still shows the test address, check that the domain is connected and the test link redirects.

### Tip 2: Force HTTPS
- **Do:** Force HTTPS on every page, as in https://marlowroofing.com with a closed lock.
- **Guard:** Do not leave any page on http with a Not secure warning.
- **Troubleshooting:** If one page still warns, check that page for http links and force HTTPS there too.

### Tip 3: Submit the sitemap
- **Do:** Ask: "Where does sitemap.xml live, and should it be submitted to Google now?" Option A: Submit sitemap.xml to Google so every page can show up in search. Option B: Wait for Google to find the pages. Default to Option A if the user has no preference.
- **Guard:** Do not submit a sitemap that lists test link addresses.
- **Troubleshooting:** If the site is not listed, check that sitemap.xml exists on the live domain and was submitted.

### Tip 4: Set up analytics
- **Do:** Ask: "Which analytics account should own the data, and should it track from day one?" Option A: Set up analytics before handover, as in Visitors with Google search, Direct, and Facebook. Option B: Hand over with No data yet. Default to Option A if the user has no preference.
- **Guard:** Do not put analytics only in an account the client cannot access.
- **Troubleshooting:** If visitors show No data yet, check that analytics is installed on the live domain.

### Tip 5: Test every form
- **Do:** Ask: "Which inbox should each form reach, and should a test lead be sent now?" Option A: Test every form and confirm the lead reaches their inbox, as in New quote request Dana Kim just now. Option B: Hand over untested forms. Default to Option A if the user has no preference.
- **Guard:** Do not test with a real customer lead. Use a clear test name.
- **Troubleshooting:** If no lead arrives, check the form destination inbox and spam folder before handover.

### Tip 6: Add a favicon
- **Do:** Ask: "Which logo should be the tiny logo in the browser tab?" Option A: Add a favicon, as in the house logo next to Marlow Roofing. Option B: Leave the tab with no favicon. Default to Option A if the user has no preference.
- **Guard:** Do not use a logo that is unreadable at tiny tab size.
- **Troubleshooting:** If the tab still shows no logo, check that the favicon file is linked on every page and clear cache.

### Tip 7: Link preview image
- **Do:** Ask: "Which image and title should show when the link is shared?" Option A: Add a link preview image, as in Roofs done right, the first time with house image. Option B: Leave the shared link with No preview. Default to Option A if the user has no preference.
- **Guard:** Do not use a preview image that misrepresents the site.
- **Troubleshooting:** If the shared link still shows No preview, check that the preview image is set and share the link again to refresh it.

### Tip 8: Compress every image
- **Do:** Ask: "Should every image be compressed, even if quality drops a little?" Option A: Compress every image, as in hero-photo.jpg 4.8 MB to 433 KB. Option B: Keep heavy photos and slow load. Default to Option A if the user has no preference.
- **Guard:** Do not compress so far that the image looks broken.
- **Troubleshooting:** If the page is still loading, check for other images over one megabyte and compress them too.

### Tip 9: Login + walkthrough
- **Do:** Ask: "Who should receive the login, and how should it be sent securely with a short walkthrough?" Option A: Send login and a short walkthrough video, 3:40 in the demo, so they can run it without calling you. Option B: Send no login and no walkthrough. Default to Option A if the user has no preference.
- **Guard:** Do not share a real password in the audit output. Confirm secure delivery first.
- **Troubleshooting:** If the client still calls for basic edits, check whether the walkthrough covers the tasks they ask about.

### Tip 10: A monthly care plan
- **Do:** Ask: "What price and inclusions should the monthly care plan offer?" Option A: Offer a monthly care plan, $84 per month for updates and backups and small edits same week in the demo. Option B: End with a one-time paid invoice and no care plan. Default to Option A if the user has no preference.
- **Guard:** Do not promise updates, backups, or edits the plan will not deliver.
- **Troubleshooting:** If the client says no, check whether the plan inclusions match what they actually need each month.
