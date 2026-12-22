name: seo-content-optimizer
description: Optimize content for Google/Bing SEO. Use when users ask to create SEO content briefs, optimize meta tags, generate schema markup, analyze competitor content gaps, improve readability, or build FAQ sections. Triggers: SEO brief, content optimization, meta tags, schema markup, competitor analysis, readability score, FAQ generation, People Also Ask.
SEO Content Optimizer
A comprehensive skill for optimizing content for Google and Bing search engines. Takes target keyword, competitor URLs, and optional draft content, then outputs structured deliverables.

Workflow
Input Collection
Required Inputs:

Target keyword/phrase
Competitor URLs (1-5 URLs for analysis)
Optional Inputs:

Draft content (existing article to optimize)
Content type (Article/Blog/Product/Service/Homepage)
Target word count range
Output Generation
The skill generates the following deliverables:

1. Structured Content Brief
H1 title suggestion based on keyword analysis
H2-H4 heading structure with word count targets per section
Total target word count (1500-3000 for competitive keywords, 800-1500 for niche)
Estimated reading time
Content angle recommendations
2. Meta Tags
Meta Title: Under 60 characters, includes primary keyword
Meta Description: Under 155 characters, includes CTA and keyword
Open Graph Tags: title, description, image, url
Twitter Card Tags: card type, title, description
3. Internal Linking Strategy
Suggested anchor text patterns
Related topic identification
Link placement recommendations
Silo structure alignment
4. FAQ Section
Based on "People Also Ask" data extraction
5-8 questions that match search intent
Answer structure (25-50 words each)
Question type categorization (how/what/why/when/where)
5. Schema Markup
Generate JSON-LD schema based on content type:

Article Schema:

json


{
  "@context": "https://schema.org",
  "@type": "Article",
  "headline": "...",
  "author": {...},
  "datePublished": "...",
  "dateModified": "...",
  "image": "...",
  "publisher": {...}
}
FAQ Schema (when FAQ section exists):

json


{
  "@context": "https://schema.org",
  "@type": "FAQPage",
  "mainEntity": [...]
}
Product Schema (for product pages):

json


{
  "@context": "https://schema.org",
  "@type": "Product",
  "name": "...",
  "description": "...",
  "image": "...",
  "brand": {...},
  "offers": {...}
}
6. Readability Analysis
Flesch-Kincaid Grade Level
Average sentence length
Average words per paragraph
Passive voice percentage
Complex word ratio
Recommendations:
Simplify sentences over 25 words
Reduce passive voice below 20%
Break paragraphs over 3 sentences
Add subheadings every 300 words
7. Competitor Content Gap Analysis
Missing Topics: Topics competitors cover that target keyword doesn't
Weaknesses: Areas where competitors lack depth
Unique Angle Opportunities: Different perspectives or data points
Content Format Gaps: Checklists, calculators, comparisons missing
Questions Unanswered: Common questions competitors fail to address
Content Type Detection
Automatically detect content type from keyword intent:

Keyword Pattern	Content Type	Schema
"how to", "tutorial"	Article	Article
"best", "top", "review"	Review	Article + Review
Product + specs	Product	Product
"pricing", "cost"	Service	LocalBusiness/Service
Informational query	Article	Article
Execution Steps
Keyword Analysis

Extract search intent
Identify semantic variations
Map to content type
Competitor Extraction (using web extraction)

Fetch competitor URLs
Extract headings, word counts, structured data
Identify common patterns
Output Generation

Build content brief structure
Generate meta tags
Create internal linking map
Extract/formulate FAQs
Generate appropriate schema
Calculate readability metrics
Analyze gaps and suggest angles
Output Format
All outputs are delivered as structured markdown with code blocks for:

Meta tags (HTML format)
Schema markup (JSON-LD)
FAQ section (HTML/list format)
File Naming
Use hyphen-case filenames for outputs:

{keyword}-content-brief.md
{keyword}-meta-tags.html
{keyword}-schema.json
{keyword}-faq.md
{keyword}-readability.md
{keyword}-gap-analysis.md
Quality Checks
Meta title ≤ 60 characters
Meta description ≤ 155 characters
All headings properly nested (H1 → H2 → H3)
Schema validates against schema.org
FAQ answers are concise and complete
Readability grade ≤ 8 for general audiences
References
Schema.org Documentation
Google SEO Starter Guide
Flesch-Kincaid Readability Formula
