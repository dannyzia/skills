# UI Blocks (Shortcodes)

UI blocks are predefined page sections — no code needed. Each block has admin fields; many
have several styles/layouts.

## Usage

1. Open a page in the editor → click **UI Blocks** (picker shows a preview per block).
2. Search, click **Use**, pick a **Style/Layout** if offered, fill fields, save.
3. Edit an existing block: click it → pencil icon.
Pages also have a **Visual Builder** (drag-and-drop); disable via **Enable page visual
builder** in `Settings`.

Common optional fields: lazy loading, custom CSS, background color, text color, background image.

## Blocks with Style options (Style/Layout values reproduce the demos; Default keeps original markup)

| Block | Options |
|---|---|
| `simple-slider` | Style: Default (slider+ads), Full width w/ caption, Boxed slider+2 stacked ads, Category menu+slider+5 ads, Slider+4 features+2 side ads (Medicine) |
| `site-features` | Default (inline), Boxed |
| `featured-product-categories` | Default (image tiles), Thumbnail+child links, 7 columns (Medicine); + Categories order, Limit |
| `theme-ads` | Layout: Equal columns, Two columns 8/4; single ad = full width; + Title, Subtitle |
| `product-category-products` | Layout: Carousel w/ category tabs, Grid w/ category links, Boxed carousel (5 items), Horizontal grid; Products per row (grids 3/4, carousels 5/6), limits |
| `product-collections` | Products per row (5/6), Product card style (Default, Medicine) |
| `flash-sale` | Products per row (5/6), Product card style (Default, Medicine) |
| `featured-brands` | Style: Default carousel, Logo grid, Round logo w/ name (Medicine); brand count |
| `testimonials` | Default (cards), What client say (bg image), Single (Medicine); + title/subtitle/autoplay/loop/speed/slides |
| `download-app` | Default (screenshot), Subscribe banner (bg image + email form) |
| `blog-posts` | Default (list), Homepage grid (posts per row, pagination) |

Simple slider details: Ad 1–5 beside slider, Ad 6 below (category-menu style only; default/
boxed/Medicine use Ad 1–2). Medicine style adds Feature 1–4. Caption style uses Subtitle +
Button label per slide.

## Theme blocks without styles

`featured-products` (Title, Limit), `trending-products` (Title, Limit), `newsletter-form`
(Title, Subtitle, Description), `faq` (needs FAQ plugin), `contact-info-boxes`,
`coming-soon` (Time, Image; Coming soon page template), `marketplace-stores` (Marketplace
plugin), `marketplace-subscription-plans`, `recently-viewed-products`, `contact-form`
(Contact plugin), `google-map` (Address, Width, Height), `youtube-video` (URL, Width, Height).

## Ecommerce blocks (8, require Ecommerce plugin)

| Shortcode | Attributes | Used by |
|---|---|---|
| `ecommerce-deal-hot` | title, flash_sale_id, sidebar_title, collection_id, show_save_badge (yes/no, default yes), limit (default 8, max 24) | Organic, Auto parts, Marketplace 4 |
| `ecommerce-products-of-category` | category_id, title, layout (horizontal/vertical-banner), number_of_categories (6), limit (6), with_container, banner_1..3 (+urls) | Marketplace 1, Kids |
| `ecommerce-product-box` | category_id, title, icon, number_of_categories, limit (8/tab), recommended_title, banner_1..3 (+urls) | Marketplace 3 |
| `ecommerce-categories-box` | category_id, title, banner, banner_url, limit (7) | Marketplace 4 |
| `ecommerce-search-trending` | title, updated_at_text, category_ids, hot_trending_title (default "Hot Trending"; empty hides tab), limit (10/tab, max 30) | Marketplace 3, Kids |
| `ecommerce-image-link-grid` | title, style (room/concern), columns (2/3/4/6), with_container, repeater(image,title,url) | Furniture, Medical |
| `ecommerce-brands-testimonial` | brands_title, brand_ids (empty=featured), limit (10), testimonial_title, testimonial_id, background_image | Medical |
| `ecommerce-recently-viewed-strip` | title, limit (8) | Electronic, Kids |

Raw shortcode form: `[ecommerce-deal-hot title="..." flash_sale_id="1" ...][/ecommerce-deal-hot]`.

Notes: `with_container="no"` when the page already wraps content in a container (Kids,
Medical). Recently-viewed data records real visitors only (not crawlers) and requires
**Enable customer recently viewed products** on (default on) in `Settings → Ecommerce → Checkout`.