"""
Rebuild skill-catalog.html by scanning D:\\My Projects\\Skills.

Run:  python "_meta/rebuild_catalog.py"

Scans every category folder (each subfolder = one skill), reads the
description from each SKILL.md frontmatter, and regenerates the
self-contained skill-catalog.html at the root.

Edit CAT_LABEL / EXCLUDE_DIRS below if you add, rename or remove a
category folder. "design" -> "Design" exists only because Windows
treats "design" and "Design" as the same folder name.

Design follows the "unslop" method by Damir Sokolovsky (CC BY 4.0):
paper-and-ink card-catalog direction, warm light ramp, one ember accent,
mono counts and call-number paths. Keep that character when editing.
"""
import re, json, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CATALOG = ROOT / "skill-catalog.html"
EXCLUDE_DIRS = {"Charles Skills", "_meta", "New_Skills"}  # top-level folders that are NOT categories
CAT_LABEL = {"design": "Design"}                    # actual-dirname -> display label
PAGE_SIZE = 300

def read_desc(skill_md: Path) -> str:
    try:
        with skill_md.open("r", encoding="utf-8", errors="replace") as fh:
            head = fh.read(4000)
    except OSError:
        return ""
    m = re.search(r"^description:\s*(.+)$", head, re.M)
    return (m.group(1).strip().strip("\"'")[:400]) if m else ""

def collect():
    data = []
    for catdir in sorted(ROOT.iterdir()):
        if not catdir.is_dir() or catdir.name in EXCLUDE_DIRS:
            continue
        label = CAT_LABEL.get(catdir.name, catdir.name)
        for sub in sorted(catdir.iterdir()):
            if sub.is_dir():
                data.append({
                    "name": sub.name,
                    "category": label,
                    "path": f"{label}/{sub.name}",
                    "desc": read_desc(sub / "SKILL.md"),
                })
    return data

TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Skill Catalog — D:\My Projects\Skills</title>
<style>
:root{
  --bg:#f7f4ee;          /* page, warm paper */
  --card:#fdfbf7;        /* raised card */
  --raised:#efe9df;      /* active row, input */
  --ink:#1f1b16;         /* primary text */
  --ink-2:#5e554a;       /* secondary text */
  --ink-3:#7b7266;       /* muted text, icons */
  --hairline:rgba(31,27,22,.08);
  --hairline-2:rgba(31,27,22,.14);
  --accent:#96421e;      /* ember, 5.2:1 on paper */
  --accent-ink:#7d3113;
  --serif:Georgia,"Times New Roman",serif;
  --mono:ui-monospace,Consolas,"Cascadia Mono",monospace;
}
*{box-sizing:border-box;margin:0;padding:0}
html{-webkit-text-size-adjust:100%}
body{background:var(--bg);color:var(--ink);
  font:14px/1.55 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;
  display:flex;min-height:100vh}
a{color:inherit}

/* ---------- index drawer (sidebar) ---------- */
aside{width:264px;min-width:264px;border-right:1px solid var(--hairline);
  padding:20px 16px 32px;position:sticky;top:0;height:100vh;overflow-y:auto;
  background:var(--bg)}
.brand{display:flex;align-items:baseline;justify-content:space-between;
  padding:0 8px;margin-bottom:4px}
.brand h1{font:500 19px/1.2 var(--serif);letter-spacing:0}
.brand .total{font:400 12px/1 var(--mono);color:var(--ink-3);
  font-variant-numeric:tabular-nums}
.sub{color:var(--ink-3);font-size:12px;padding:0 8px;margin-bottom:24px}
.sub .stamp{display:inline-block;margin-top:8px;padding:2px 8px;
  border:1px solid var(--hairline-2);border-radius:4px;
  font:400 11px/1.6 var(--mono);color:var(--accent-ink);
  font-variant-numeric:tabular-nums}
.cat{display:flex;justify-content:space-between;align-items:center;
  height:32px;padding:0 10px;margin-bottom:2px;border-radius:8px;
  cursor:pointer;color:var(--ink-2);font-size:13px;border:1px solid transparent;
  transition:background-color 140ms cubic-bezier(.22,1,.36,1),color 140ms cubic-bezier(.22,1,.36,1)}
.cat:hover{background:var(--raised)}
.cat.active{background:var(--card);border-color:var(--hairline-2);
  color:var(--ink);box-shadow:inset 2px 0 0 var(--accent)}
.cat .n{font:400 11px/1 var(--mono);color:var(--ink-3);
  font-variant-numeric:tabular-nums}
.cat.active .n{color:var(--accent-ink)}

/* ---------- reading room (main) ---------- */
main{flex:1;padding:24px 32px 64px;max-width:1240px;min-width:0}
.searchbar{display:flex;align-items:center;gap:12px;margin-bottom:4px}
#search{flex:1;max-width:560px;height:36px;padding:0 12px;font-size:14px;
  background:var(--card);border:1px solid var(--hairline-2);border-radius:8px;
  color:var(--ink);outline:none;
  transition:border-color 140ms cubic-bezier(.22,1,.36,1)}
#search::placeholder{color:var(--ink-3)}
#search:focus{border-color:var(--accent)}
.meta{color:var(--ink-3);font:400 12px/1 var(--mono);
  font-variant-numeric:tabular-nums;margin:10px 0 20px}

/* ---------- catalog cards ---------- */
.card{background:var(--card);border:1px solid var(--hairline);border-radius:12px;
  padding:16px 20px;margin-bottom:8px;max-width:880px;
  transition:border-color 140ms cubic-bezier(.22,1,.36,1)}
.card:hover{border-color:var(--hairline-2)}
.card h3{font-size:14px;font-weight:500;display:inline;letter-spacing:0}
.card a.name{color:inherit;text-decoration:none;
  transition:color 140ms cubic-bezier(.22,1,.36,1)}
.card a.name:hover{color:var(--accent);text-decoration:underline;
  text-underline-offset:2px}
.badge{font:400 11px/1 var(--mono);color:var(--ink-3);margin-left:10px;
  font-variant-numeric:tabular-nums}
.card .p{color:var(--ink-3);font:400 11px/16px var(--mono);margin-top:6px;
  letter-spacing:.01em;overflow-wrap:anywhere}
.card .d{color:var(--ink-2);font-size:13px;line-height:20px;margin-top:6px}
#more{height:36px;padding:0 20px;margin-top:16px;background:var(--card);
  color:var(--ink);border:1px solid var(--hairline-2);border-radius:8px;
  cursor:pointer;font-size:13px;
  transition:background-color 140ms cubic-bezier(.22,1,.36,1)}
#more:hover{background:var(--raised)}
#more:active{transform:scale(.98)}
.empty{color:var(--ink-3);font-size:13px;padding:32px 0}
:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
@media(max-width:700px){
  body{flex-direction:column}
  aside{width:100%;min-width:0;height:auto;position:static;
    border-right:none;border-bottom:1px solid var(--hairline)}
  main{padding:16px}
}
</style>
</head>
<body>
<aside>
  <div class="brand"><h1>Skill Catalog</h1><span class="total" id="total"></span></div>
  <div class="sub">D:\My Projects\Skills<br>
    <span class="stamp">Generated __DATE__</span></div>
  <nav id="cats" aria-label="Categories"></nav>
</aside>
<main>
  <div class="searchbar">
    <input id="search" type="search" placeholder="Search" aria-label="Search skills">
  </div>
  <div class="meta" id="meta"></div>
  <div id="list"></div>
  <button id="more" type="button" hidden>Load more</button>
  <div class="empty" id="empty" hidden>No skills match</div>
</main>
<script>
const DATA = __DATA__;
const PAGE = __PAGE__;
let shown = 0, curCat = "All", query = "";
const listEl = document.getElementById("list"), metaEl = document.getElementById("meta"),
      searchEl = document.getElementById("search"), moreEl = document.getElementById("more"),
      catsEl = document.getElementById("cats"), emptyEl = document.getElementById("empty"),
      totalEl = document.getElementById("total");

const counts = {};
DATA.forEach(d => counts[d.category] = (counts[d.category] || 0) + 1);
const cats = ["All", ...Object.keys(counts).sort((a,b)=>counts[b]-counts[a])];
const fmt = n => n.toLocaleString("en-US");
totalEl.textContent = fmt(DATA.length);
catsEl.innerHTML = cats.map(c =>
  `<div class="cat" data-c="${c}" role="button" tabindex="0"><span>${c}</span><span class="n">${fmt(c==="All"?DATA.length:counts[c])}</span></div>`).join("");

function setActive() {
  catsEl.querySelectorAll(".cat").forEach(x => {
    const on = x.dataset.c === curCat;
    x.classList.toggle("active", on);
    if (on) x.setAttribute("aria-current", "true"); else x.removeAttribute("aria-current");
  });
}
catsEl.querySelectorAll(".cat").forEach(el => {
  el.addEventListener("click", () => {
    curCat = el.dataset.c; setActive();
    shown = 0; listEl.innerHTML = ""; render();
  });
  el.addEventListener("keydown", e => {
    if (e.key === "Enter" || e.key === " ") { e.preventDefault(); el.click(); }
  });
});
setActive();

const esc = s => (s||"").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const folderUrl = d => "file:///D:/" + ("My Projects/Skills/" + d.path + "/")
  .split("/").map(encodeURIComponent).join("/");
function filtered() {
  const q = query.trim().toLowerCase();
  return DATA.filter(d => (curCat === "All" || d.category === curCat) &&
    (!q || d.name_lower.includes(q) || d.desc_lower.includes(q) || d.cat_lower.includes(q)));
}
function render() {
  const items = filtered();
  const slice = items.slice(shown, shown + PAGE);
  listEl.insertAdjacentHTML("beforeend", slice.map(d =>
    `<div class="card"><h3><a class="name" href="${folderUrl(d)}" target="_blank" rel="noopener" title="Open folder">${esc(d.name)}</a></h3><span class="badge">${esc(d.category)}</span>
     <div class="p">${d.path}</div>
     ${d.desc ? `<div class="d">${esc(d.desc)}</div>` : ""}</div>`).join(""));
  shown += slice.length;
  metaEl.textContent = `${fmt(items.length)} of ${fmt(DATA.length)} · showing ${fmt(shown)}`;
  moreEl.hidden = shown >= items.length;
  emptyEl.hidden = items.length > 0;
  listEl.hidden = items.length === 0;
}
moreEl.addEventListener("click", render);
searchEl.addEventListener("input", e => { query = e.target.value; shown = 0; listEl.innerHTML = ""; render(); });
render();
</script>
</body>
</html>
"""

def main():
    data = collect()
    # precompute lowercase fields for search
    for d in data:
        d["name_lower"] = d["name"].lower()
        d["desc_lower"] = (d["desc"] or "").lower()
        d["cat_lower"] = d["category"].lower()
    data_json = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    page = (TEMPLATE
            .replace("__DATA__", data_json)
            .replace("__PAGE__", str(PAGE_SIZE))
            .replace("__DATE__", time.strftime("%Y-%m-%d %H:%M")))
    CATALOG.write_text(page, encoding="utf-8")
    print(f"OK: {CATALOG} ({CATALOG.stat().st_size/1024/1024:.2f} MB), {len(data)} skills")

if __name__ == "__main__":
    main()
