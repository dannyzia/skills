# Category Icon Pool

Use this table only when the user did not explicitly supply a Plugin icon. Directory paths are
relative to the directory containing the loaded `plugin-creator/SKILL.md`. For the exact manifest
category, enumerate the regular `.png` files directly inside the matching directory, randomly choose
one, copy it into the new Plugin root as `icon.png`, and set `"icon": "icon.png"`.

| Manifest category      | Icon directory                                  |
| ---------------------- | ----------------------------------------------- |
| `Office`               | `assets/category-icons/office/`                 |
| `Studio`               | `assets/category-icons/studio/`                 |
| `Design & Sites`       | `assets/category-icons/design-and-sites/`       |
| `Code`                 | `assets/category-icons/code/`                   |
| `Business`             | `assets/category-icons/business/`               |
| `Sales`                | `assets/category-icons/sales/`                  |
| `Productivity`         | `assets/category-icons/productivity/`           |
| `Science & Healthcare` | `assets/category-icons/science-and-healthcare/` |
| `Education`            | `assets/category-icons/education/`              |
| `Other`                | `assets/category-icons/other/`                  |

Every directory contains multiple choices. Do not recurse into nested directories and do not
substitute an icon from another category.
