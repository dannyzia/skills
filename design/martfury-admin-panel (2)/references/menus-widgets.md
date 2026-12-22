# Menus & Widgets

## Menus (`Appearance → Menus`)

1. Create a menu, add and arrange links.
2. Under **Display location**, assign it and save.

| Location slug | Admin name | Shown in |
|---|---|---|
| `main-menu` | Main Navigation | Header nav bar of styles with a main menu (Default, Organic, Furniture…) |
| `header-category-menu` | Header category navigation | Category nav of Marketplace 2, Technology, Electronic, Auto parts headers; falls back to Main Navigation while empty |

Footer link columns do NOT use a menu location — build them with **Custom Menu** widgets.

## Widgets (`Appearance → Widgets`)

Drag widgets into widget areas; remove by dragging back or deleting. Widgets fall back to
the default language's configuration when no locale-specific widgets are set.

| Widget area | Where it shows | Notes |
|---|---|---|
| Primary sidebar | Blog Sidebar page template | Beside blog posts |
| Footer sidebar | Link columns of all 4 footer styles | Each column = one **Custom Menu** widget |
| Bottom Footer sidebar | Row of links below footer columns | Default & Site features footers (hidden with Kids homepage style) |

Available widgets: Blog Categories, Blog Search, Custom Menu, Product Categories, Recent
posts, Tags.

Demos fill the footer sidebar with three Custom Menu widgets (Quick links, Company,
Business). Create one menu per column first in `Appearance → Menus`, then pick each in its widget.