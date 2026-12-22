


yaml


name: full-branding-generator
description: Generate complete brand identity packages including logos, color palettes, taglines, business cards, websites, chatbots, posters, social media posts, and ad creative visuals. Use when users ask to create branding, design brand identity, generate brand assets, build brand package, create logo, design business cards, build brand website, generate social media content, create marketing posters, design ad creatives, or develop chatbot personality. Triggers on requests like "create my brand", "build complete branding", "design all brand assets", "generate brand kit", "make brand identity".
Full Branding Generator
Generate comprehensive brand identity packages with visual consistency across all touchpoints.

Workflow
Phase 1: Brand Discovery
Gather essential information using GenUI form:

text


<genui-form-wizard title="Brand Creation Wizard" action-id="brand_discovery">
<genui-form-page title="Step 1: Brand Identity">
<genui-input name="brandName" placeholder="Enter your brand name..."></genui-input>
<genui-input selection-mode="checkbox" name="industry" placeholder="Industry: Tech, Fashion, Food, Health, Finance, Education..."></genui-input>
</genui-form-page>
<genui-form-page title="Step 2: Style Preferences">
<genui-radio-group name="styleDirection">
<genui-radio value="modern">Modern & Minimalist</genui-radio>
<genui-radio value="bold">Bold & Vibrant</genui-radio>
<genui-radio value="elegant">Elegant & Premium</genui-radio>
<genui-radio value="playful">Playful & Fun</genui-radio>
<genui-radio value="professional">Professional & Corporate</genui-radio>
</genui-radio-group>
<genui-input selection-mode="radio" name="customStyle" placeholder="Custom style preferences (optional)..."></genui-input>
</genui-form-page>
<genui-form-page title="Step 3: Brand Assets Needed">
<genui-checkbox-group name="assets">
<genui-checkbox value="logo">Logo (Primary + Variants)</genui-checkbox>
<genui-checkbox value="colorPalette">Color Palette</genui-checkbox>
<genui-checkbox value="taglines">Taglines</genui-checkbox>
<genui-checkbox value="businessCards">Business Cards</genui-checkbox>
<genui-checkbox value="website">Website</genui-checkbox>
<genui-checkbox value="chatbot">Chatbot</genui-checkbox>
<genui-checkbox value="posters">Posters</genui-checkbox>
<genui-checkbox value="socialPosts">Social Media Posts</genui-checkbox>
<genui-checkbox value="adCreative">Ad Creatives</genui-checkbox>
</genui-checkbox-group>
<genui-input selection-mode="checkbox" name="additionalAssets" placeholder="Additional assets needed (optional)..."></genui-input>
</genui-form-page>
</genui-form-wizard>
Phase 2: Core Brand Elements Generation
Generate these elements in parallel:

Logo Suite

Primary logo (horizontal + stacked versions)
Icon/_SYMBOL
Monochrome versions
Dark/light variations
File formats: SVG, PNG (various sizes)
Color Palette

Primary colors (3-5)
Secondary colors (2-3)
Neutral tones
Accessibility contrast ratios
HEX, RGB, CMYK, Pantone codes
Typography System

Headline font
Body font
Accent font
Scale and hierarchy
Taglines

5 primary taglines
10 variations
Industry-specific options
Phase 3: Marketing Collateral Generation
Generate based on user selections:

Business Cards:

Standard business card (3.5" x 2")
Front: Logo + Name + Title
Back: Contact info + tagline
Generate both light and dark versions
Website:

Landing page with hero section
About section
Services/Products section
Contact section
Mobile responsive design
Chatbot:

Avatar/logo design
Conversation personality
Welcome message
Quick reply options
Sample interaction flows
Posters:

Event poster (A3)
Product launch poster
Brand story poster
Minimalist and detailed versions
Social Media Posts:

Instagram posts (square 1080x1080)
Instagram stories (1080x1920)
Facebook cover and posts
LinkedIn banner and posts
Twitter/X header and posts
YouTube thumbnail
Ad Creatives:

Google display ads (multiple sizes)
Facebook/Instagram ads
LinkedIn ads
YouTube pre-roll concepts
Banner ads
Phase 4: Brand Guidelines Document
Compile all elements into a comprehensive brand guide:

Logo usage rules
Color palette application
Typography guidelines
Imagery style
Voice and tone
Dos and Don'ts
Output Structure
text


brand-package-{brandname}/
├── logos/
│   ├── primary-logo.svg
│   ├── primary-logo.png
│   ├── icon.svg
│   ├── monochrome/
│   └── variations/
├── color-palette/
│   ├── palette.png
│   └── color-codes.json
├── typography/
│   └── font-selections.json
├── taglines/
│   └── all-taglines.json
├── business-cards/
│   ├── front.png
│   └── back.png
├── website/
│   └── (deployed URL)
├── chatbot/
│   └── chatbot-assets/
├── posters/
│   ├── event-poster.pdf
│   └── product-poster.pdf
├── social-media/
│   ├── instagram/
│   ├── facebook/
│   ├── linkedin/
│   └── twitter/
├── ad-creatives/
│   ├── google-ads/
│   ├── facebook-ads/
│   └── display-banners/
└── brand-guidelines.pdf
Quality Standards
All logos must be vector-based (SVG)
Color contrast must meet WCAG AA standards
Social media assets must match platform specifications
Website must be fully responsive
All text must be properly formatted and spell-checked
Deployment
Website: Deploy immediately using deploy tool
Other assets: Deliver as downloadable package
Brand guidelines: PDF format for easy sharing
