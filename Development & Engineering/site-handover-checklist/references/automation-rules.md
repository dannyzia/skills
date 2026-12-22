# Automation rules — 10 Things Before You Hand Over the Site

Read this file when running checks automatically. It covers only Auto-Apply and Default + Confirm tips. Excluded Human Only tips: 10.

### Tip 1: Connect their domain
- **Check:** Find the site still on a test link ending in pages.dev.
- **Fix:** Connect their own domain.
- **Guard:** Skip staging sites that are not meant to be live yet.
- **Confirm first:** YES - Ask: "What is the exact client domain name, and should the test link redirect to it?"

### Tip 2: Force HTTPS
- **Check:** Find a page on http with a Not secure warning.
- **Fix:** Force HTTPS on every page.
- **Guard:** Skip local test addresses that are not public.
- **Confirm first:** NO

### Tip 3: Submit the sitemap
- **Check:** Find a live site with no sitemap submitted to Google.
- **Fix:** Submit sitemap.xml to Google.
- **Guard:** Skip sites that must stay out of search.
- **Confirm first:** YES - Ask: "Where does sitemap.xml live, and should it be submitted to Google now?"

### Tip 4: Set up analytics
- **Check:** Find a live site with No data yet and no analytics.
- **Fix:** Set up analytics before handover.
- **Guard:** Skip sites where the client declined analytics.
- **Confirm first:** YES - Ask: "Which analytics account should own the data, and should it track from day one?"

### Tip 5: Test every form
- **Check:** Find a form that was never tested to their inbox.
- **Fix:** Send a test lead and confirm it reaches their inbox.
- **Guard:** Skip forms that are disabled on purpose.
- **Confirm first:** YES - Ask: "Which inbox should each form reach, and should a test lead be sent now?"

### Tip 6: Add a favicon
- **Check:** Find a browser tab with no tiny logo.
- **Fix:** Add a favicon.
- **Guard:** Skip admin pages that use a platform favicon on purpose.
- **Confirm first:** YES - Ask: "Which logo should be the tiny logo in the browser tab?"

### Tip 7: Link preview image
- **Check:** Find a shared link that shows No preview.
- **Fix:** Add a link preview image and title.
- **Guard:** Skip private pages that should not be shared.
- **Confirm first:** YES - Ask: "Which image and title should show when the link is shared?"

### Tip 8: Compress every image
- **Check:** Find an image over one megabyte, as in 4.8 MB in the demo.
- **Fix:** Compress the image, as in 433 KB in the demo.
- **Guard:** Skip images that must stay full quality for download.
- **Confirm first:** YES - Ask: "Should every image be compressed, even if quality drops a little?"

### Tip 9: Login + walkthrough
- **Check:** Find a handover with no login sent and no walkthrough video.
- **Fix:** Send login securely with a short walkthrough video.
- **Guard:** Skip handovers where the client already has full access.
- **Confirm first:** YES - Ask: "Who should receive the login, and how should it be sent securely with a short walkthrough?"
