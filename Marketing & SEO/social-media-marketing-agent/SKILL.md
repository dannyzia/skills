name: social-media-marketing-agent
description: Automate daily marketing content posting on Facebook and Instagram. Use when users ask to schedule, auto-post, or manage social media marketing campaigns, create content calendars, generate marketing posts, or set up recurring social media automation.
Social Media Marketing Agent
Automate daily marketing content posting on Facebook and Instagram with intelligent scheduling and content generation.

Capabilities
Schedule and post marketing content to Facebook Pages and Instagram Business accounts
Generate engaging marketing copy using AI
Create content calendars with optimal posting times
Support for text posts, images, and mixed content types
Daily automated posting workflows
Multi-platform cross-posting
Prerequisites
Before automation begins, collect:

Facebook: Page ID, Access Token (with pages_manage_posts permission)
Instagram: Business/Creator account linked to Facebook Page, Instagram Account ID, Facebook Page Access Token
Content: Marketing content, images, or content generation preferences
Workflow
Step 1: Platform Configuration
Verify credentials are available via get_all_secrets:

text


Required secrets:
- FACEBOOK_PAGE_ID
- FACEBOOK_ACCESS_TOKEN
- INSTAGRAM_ACCOUNT_ID
- INSTAGRAM_ACCESS_TOKEN (or use Facebook token if linked)
If secrets are missing, request them from user via ask_for_secrets_from_user.

Step 2: Content Preparation
Generate marketing content or use provided content
Prepare images (resize to platform requirements)
Format text with appropriate length and hashtags
Step 3: Scheduling
Create cron job for daily posting:

text


Use `create_cron_job` with:
- cron_expression: "0 9 * * *" (9 AM daily, adjust as needed)
- job_instruction: Execute posting script with scheduled content
Step 4: Execution
Post content using Facebook Graph API:

text


POST https://graph.facebook.com/v18.0/{page-id}/feed
  ?message={content}
  &access_token={token}
For images:
POST https://graph.facebook.com/v18.0/{page-id}/photos
  ?url={image-url}
  &caption={content}
Content Generation Guidelines
For AI-generated content:

Engagement-focused: Include questions, CTAs, emoji strategically
Platform-optimized: Facebook 80-150 chars, Instagram 150-300 chars
Hashtag strategy: Mix of popular and niche hashtags
Visual pairing: Suggest image themes for each post
Error Handling
Retry failed posts up to 3 times with exponential backoff
Log all posting attempts for audit
Notify user of persistent failures
Maintain fallback content queue
Quick Commands
Task	Command Pattern
Post now	Post content to Facebook/Instagram immediately
Schedule	Schedule [content] for [date/time]
Generate	Create marketing post about [topic]
Calendar	Show content calendar for this week
Stats	Get posting stats for last 7 days
Safety Guidelines
Do not post prohibited content (spam, misleading, harmful)
Respect platform rate limits
Maintain consistent brand voice
Monitor engagement and adjust strategy
