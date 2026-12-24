#!/usr/bin/env python3
"""Find reference pictures online and lay each search out as one numbered sheet, so forty finds cost one look.

  refs.py go --run DIR JOB [JOB ...]     run every job, two at a time. Each becomes a sheet: s01, s02...
      cosmos:<words>       search Cosmos
      like:<s03:12>        more like that picture (signed in): on its own page when it's from Cosmos or Pinterest, and
                           through Cosmos' search by picture when it's from anywhere else
      photo:<file>         Cosmos' search by picture (signed in). It uploads a 1600 px copy with no metadata
      pin:<words>          search Pinterest (signed in, and only through Aside)
      board:<address>      one board: /user/slug on Cosmos, /user/slug/ on Pinterest, or s03:12 for the Pinterest
                           board a pin sits on
      boards:<name>        the two biggest Cosmos boards with that name
      cari:<slug>[@page]   a named consumer aesthetic's credited, dated pieces. `names` lists them
      open:<words>         museum and library pieces that are free to reuse: Library of Congress, Wikimedia Commons,
                           Art Institute of Chicago
      arena:<slug>[@page]  an Are.na channel
      web:<list.json>      pictures found anywhere else: [{"url", "page", "by", "caption", "date"}, ...]
      page:<rows.json>     what `script` returned from a browser tool
  refs.py final --run DIR s01:3 s04:12 ...    the shortlist, twelve to a sheet and large enough to read the type, each
                                              with its size, average colour, credit, date and link
  refs.py save --run DIR "s01:3=3: why, by Koichi Sato" ...   full-size files in DIR/refs, best first, with refs.json
                                              and DIR/wall.jpg. "by ..." at the end is kept as the maker
  refs.py see --run DIR s03:12 ...       one picture at full size, when a sheet can't settle it
  refs.py names                          CARI's index of named aesthetics, with dates
  refs.py sites                          which sites may be used, and which are signed in
  refs.py allow cosmos|pinterest         record the person's yes for a site (`deny` takes it back)
  refs.py script cosmos                  the script to run in Cosmos' page with a browser tool, when there is no Aside

Dropped before you look: videos and ads, files under --min px (500 on the long side), anything this run has already
shown, second copies of a piece (the larger file is kept), and pictures the site flags as AI, whose own credit, caption or
link says so, or that have the exact size ChatGPT makes (--keep-ai keeps those).
"""
import argparse, base64, fcntl, hashlib, html, io, json, os, re, shutil, subprocess, sys, tempfile, threading, time
import urllib.error, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont, ImageOps
except ImportError:
    sys.exit("this needs Pillow: python3 -m pip install Pillow")
Image.MAX_IMAGE_PIXELS = 300_000_000                                                  # museum scans run past the default

CONFIG = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config") / "charles-find-references.json"
LOCKS = [Path(tempfile.gettempdir()) / f"find-references-{i}.lock" for i in (0, 1)]   # two pages at a time, whoever asks
PAGES = 16                                                                            # signed-in pages a run may open
PIN = {"day": 75, "gap": 5}                       # Pinterest: pages a day (what a day of tests opened with no trouble), seconds between two
PIN_LOCK = Path(tempfile.gettempdir()) / "find-references-pinterest.lock"
TERMS = {"cosmos": "Cosmos' terms restrict automated tools, and signed-in pages are read on the person's own account",
         "pinterest": "Pinterest's terms forbid automated searching without permission, and it can suspend the account"}
MU = threading.Lock()

# A site's own AI flag catches about one AI picture in eight, so the credit, the caption and the link are read too.
AI_SAID = re.compile(r"mid ?journey|\bsref\b|\bai[ -]?(art|generated|made|expanded|enhanced|images?|posters?|designs?|designer|creator|artist|creative|visuals?|studio|video|film|fashion|photo|photography|anime|model|prompts?)\b|\b(made|created|generated) (with|by|using) ai\b|#ai\b|\baiart|gen ?ai\b|stable ?diffusion|dall[ -·]?e\b|nano ?banana|chat ?gpt|gpt[ -]?image|ideogram|adobe firefly|\bprompts?\b", re.I)
AI_WHO = re.compile(r"\bAI\b|(?i:prompt|midjourney|sref|lovart|higgsfield|(^|[._])ai([._]|$)|aiart|ai_?art|_ai\b)")
AI_SITE = re.compile(r"promptbase|prompthero|midjourney|lexica\.art|civitai|openart\.ai|krea\.ai|ideogram|lovart|higgsfield|leonardo\.ai|playground\.com|nightcafe|seaart|tensor\.art|youmind", re.I)

# ChatGPT's picture tool writes these exact sizes, and both sites keep them. Of 16,144 finds, 100 had one and were posted
# since it came out in April 2025: nearly all looked generated, and only 4 said so.
GPT = {(1254, 1254), (1086, 1448), (1448, 1086), (1024, 1536), (1536, 1024), (941, 1672), (1672, 941), (1122, 1402), (1402, 1122)}

# Runs in the page. Each tile's own data holds the file, size, date, credit and AI flag; `bare` is what is left if the
# site changes how it stores them.
READ = r"""
const up = (el, ok, max) => { const k = Object.keys(el).find(k => k.startsWith('__reactFiber$')); let f = k && el[k], n = 0; while (f && n++ < max) { const p = f.memoizedProps; if (p && typeof p === 'object') for (const v of Object.values(p)) if (v && typeof v === 'object' && !Array.isArray(v) && ok(v)) return v; f = f.return; } return null; };
const text = c => !c ? '' : typeof c === 'string' ? c : Array.isArray(c) ? c.map(text).join('') : c.text || c.caption || c.value || text(c.tokens || c.segments || c.parts || c.children || '');
const bare = (el, id) => { const i = el.querySelector('img'), m = i && i.src.match(/https:\/\/cdn\.cosmos\.so\/[^?]+/); return m ? { id, site: 'cosmos', kind: 'StaticImage', url: m[0], ai: false, date: '', caption: '', src: '', by: ((i.alt || '').match(/uploaded by (.+) on /) || [])[1] || '', handle: '', board: '' } : null; };
const cosmos = () => { const out = new Map(); for (const el of document.querySelectorAll('[data-elt-id]')) { const id = el.getAttribute('data-elt-id'); if (out.has(id)) continue; const e = up(el, v => 'processingState' in v && 'media' in v, 40); if (!e) { const b = bare(el, id); if (b) out.set(id, b); continue; } const m = e.media || {}, s = e.source || {}, a = s.author || {};
  out.set(id, { id, site: 'cosmos', kind: m.__typename || '', url: m.url || '', w: m.width, h: m.height, ai: !!m.aiGenerated, date: (e.createdAt || '').slice(0, 10), caption: text(e.generatedCaption), src: s.url || '', by: a.fullName || a.username || '', handle: a.username || '', board: '' }); } return [...out.values()]; };
const pinterest = () => { const out = new Map(); for (const el of document.querySelectorAll('[data-test-pin-id], [data-test-id="pin"], [data-grid-item]')) { let e = null; for (const n of [el, ...el.querySelectorAll('*')].slice(0, 30)) { e = up(n, v => v.images && (v.images.orig || v.images['736x']) && v.id, 60); if (e) break; } if (!e || out.has(String(e.id))) continue; const o = e.images.orig || e.images['736x'], d = e.created_at ? new Date(e.created_at) : null;
  out.set(String(e.id), { id: String(e.id), site: 'pinterest', kind: e.is_promoted ? 'ad' : e.videos ? 'video' : 'StaticImage', url: o.url, thumb: (e.images['474x'] || e.images['736x'] || o).url, w: o.width, h: o.height, ai: false, date: d && !isNaN(d) ? d.toISOString().slice(0, 10) : '', caption: ((e.title || e.grid_title || '').trim() || (e.description || '').trim() || e.auto_alt_text || '').slice(0, 220), src: e.link || '', by: (e.pinner || {}).full_name || '', handle: (e.pinner || {}).username || '', board: (e.board || {}).url || '' }); } return [...out.values()]; };
const boards = () => { const out = []; for (const el of document.querySelectorAll('[data-testid="cluster-tile"]')) { const c = up(el, v => 'slug' in v && 'numberOfElements' in v, 40); if (c) out.push({ path: '/' + ((c.owner || {}).username || '?') + '/' + c.slug, n: c.numberOfElements || 0, followers: c.followersCount || 0 }); } return out; };
const trouble = () => { const bad = /(unusual|suspicious|strange) (activity|behaviou?r)|(verify|confirm|prove) (that )?you.{0,4}re (a )?(human|not a robot)|not a robot|security (check|challenge)|captcha|account (has been |was |is )?(suspended|deactivated|locked|limited|restricted)|temporarily (blocked|limited|restricted)|too many requests|access denied|safe mode/i, seen = e => { const r = e.getBoundingClientRect(); return r.width > 100 && r.height > 100 && getComputedStyle(e).visibility !== 'hidden'; };
  const said = [...document.querySelectorAll('[role="dialog"], [role="alertdialog"]')].filter(seen).map(d => d.innerText).join(' ').match(bad) || (document.querySelector('[data-test-pin-id]') ? null : `${document.title} ${document.body ? document.body.innerText.slice(0, 3000) : ''}`.match(bad)); return said ? said[0] : [...document.querySelectorAll('iframe[src*="captcha"], iframe[src*="arkose"]')].some(seen) ? 'a captcha' : ''; };
const signedOut = () => location.host.includes('pinterest') ? !document.querySelector('[data-test-id="header-profile"], [data-test-id="header-avatar"]') : !!document.querySelector('a[href="/login"]');
"""

# Runs in Aside. A page that needs a login is never read signed out: what a site blurs or hides is its no.
PAGE = r"""
const A = __ARGS__;
const pg = await openTab(A.url);
const ask = fn => pg.evaluate(`(() => { ${A.read}; return ${fn}(); })()`);
const out = (k, v) => console.log('@@' + k + ' ' + JSON.stringify(v) + ' @@END');
const pin = A.site === 'pinterest', tile = pin ? '[data-test-pin-id]' : '[data-elt-id]';
try {
  let rows = [];
  if (A.kind === 'boards') { for (let i = 0; i < 24 && !rows.length; i++) { await sleep(500); rows = await ask('boards'); } out('BOARDS', rows); }
  else {
    for (let i = 0; i < 40; i++) { rows = await ask(A.site); if (rows.length > 3) break; if (pin && i > 8 && i % 6 === 0) { await pg.mouse.move(640, 500); await pg.mouse.wheel(0, 1500); } await sleep(500); }
    const shut = await ask('signedOut'); out('AUTH', { in: !shut });
    const stop = pin ? await ask('trouble') : ''; if (stop) out('STOP', stop);
    if (!stop && !(shut && A.login)) {
      if (A.photo) {
        await fs.mkdir('./artifacts', { recursive: true }); await fs.writeFile('./artifacts/photo.jpg', Buffer.from(A.photo, 'base64')); const was = rows.map(r => r.id).join();
        await pg.locator('[data-testid="search-page-search-by-image-btn"], button[aria-label="Visual search"]').first().click(); await sleep(1500);
        await pg.locator('#visual-search-file-upload').setInputFiles('./artifacts/photo.jpg'); rows = [];
        for (let i = 0; i < 70; i++) { await sleep(700); const now = await ask(A.site); if (now.length > 8 && now.map(r => r.id).join() !== was) { await sleep(1500); rows = await ask(A.site); break; } }
      }
      const all = new Map(rows.map(r => [r.id, r]));
      for (let i = 0, still = 0; i < 9 && all.size < A.want && still < 2; i++) {
        const before = all.size;
        await pg.evaluate(q => { const t = [...document.querySelectorAll(q)].pop(); if (t) t.scrollIntoView({ block: 'end' }); }, tile);
        if (pin) { await pg.mouse.move(640, 500); await pg.mouse.wheel(0, 2600); }
        await sleep(pin ? 2800 : 1700);
        for (const r of await ask(A.site)) if (!all.has(r.id)) all.set(r.id, r);
        still = all.size === before ? still + 1 : 0;
      }
      out('ROWS', [...all.values()]);
    }
  }
} finally { await closeTab(pg); }
"""


# The sites, and who said yes ------------------------------------------------------------------------------------------

def config():
    try:
        return json.loads(CONFIG.read_text())
    except (OSError, ValueError):
        return {}


def keep(c):
    CONFIG.parent.mkdir(parents=True, exist_ok=True)
    new = CONFIG.with_name(f"{CONFIG.stem}.{os.getpid()}.{threading.get_ident()}.new")
    new.write_text(json.dumps(c, indent=1) + "\n")
    os.replace(new, CONFIG)                                                    # whole or not at all: another run may be reading it


def aside_bin():
    home = Path.home() / ".local/bin/aside"
    return shutil.which("aside") or (str(home) if home.exists() else None)


def chrome_bin():
    for p in ("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "/Applications/Chromium.app/Contents/MacOS/Chromium",
              *(shutil.which(n) for n in ("google-chrome", "chromium", "chromium-browser", "chrome"))):
        if p and Path(p).exists():
            return p


def slot():
    """Hold one of the two page slots, waiting for one to free."""
    while True:
        for path in LOCKS:
            h = open(path, "a")
            try:
                fcntl.flock(h, fcntl.LOCK_EX | fcntl.LOCK_NB)
                return h
            except OSError:
                h.close()
        time.sleep(0.7)


def aside(site, args, profile=None):
    js = PAGE.replace("__ARGS__", json.dumps({"site": site, "read": READ, "want": 60, "kind": "", "login": False, "photo": None, **args}))
    with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False) as f:
        f.write(js)
    profile = profile or config().get("profile", {}).get(site)
    held = slot()
    try:
        p = subprocess.run([aside_bin(), "repl", *(["--profile", profile] if profile else []), "--file", f.name], capture_output=True, text=True, timeout=230)
        time.sleep(0.8)
    finally:
        held.close()
        os.unlink(f.name)
    got = {m.group(1): json.loads(m.group(2)) for m in re.finditer(r"@@([A-Z]+) (.*?) @@END", p.stdout, re.S)}
    if not got:
        raise RuntimeError("the browser gave nothing back: " + re.sub(r"\s+", " ", p.stdout + p.stderr)[-260:])
    return got


def signed_out_chrome(url):
    """Cosmos' public pages for someone who isn't signed in: search results and boards, never `like` or `photo`."""
    held = slot()
    try:
        with tempfile.TemporaryDirectory() as d:
            dom = subprocess.run([chrome_bin(), "--headless=new", "--disable-gpu", f"--user-data-dir={d}", "--window-size=1280,2400",
                                  "--virtual-time-budget=12000", "--dump-dom", url], capture_output=True, text=True, timeout=300).stdout
    finally:
        held.close()
    rows, seen = [], set()
    for tile in dom.split('data-elt-id="')[1:]:
        img = re.search(r'<img[^>]*data-testid="element-image-img"[^>]*>', tile)
        src = img and re.search(r"https://cdn\.cosmos\.so/[^\"?]+", img.group(0))
        eid = tile.split('"', 1)[0]
        if src and eid not in seen:
            seen.add(eid)
            alt = html.unescape((re.search(r'alt="([^"]*)"', img.group(0)) or [None, ""])[1])
            rows.append({"id": eid, "site": "cosmos", "kind": "StaticImage", "url": src.group(0), "by": (re.search(r"uploaded by (.+) on ", alt) or [None, ""])[1]})
    return rows


def pinterest(url, args, profile=None):
    """One Pinterest page, only ever looked at: one at a time on this computer, with a short pause between. A captcha or a
    warning turns Pinterest off until the person has had a look."""
    with open(PIN_LOCK, "a") as h:
        fcntl.flock(h, fcntl.LOCK_EX)
        c, today = config(), time.strftime("%Y-%m-%d")
        was = c.get("pinterest", {})
        n = was.get("pages", 0) if was.get("day") == today else 0
        if not profile and "pinterest" not in c.get("allow", []):
            raise RuntimeError("Pinterest has just been turned off. Go on without it")
        if n >= PIN["day"]:
            raise RuntimeError(f"{n} Pinterest pages today is plenty. Go on without it")
        time.sleep(max(0, was.get("last", 0) + PIN["gap"] - time.time()))
        note = lambda **k: keep({**(now := config()), **k, "pinterest": {**now.get("pinterest", {}), "day": today, "pages": n + 1, "last": round(time.time(), 1), **k.get("pinterest", {})}})
        note()                                                                 # counted before it opens, in case this is cut short
        got = aside("pinterest", {"url": url, "login": True, **args}, profile)
        note()
        if got.get("STOP") and not profile:
            note(allow=[s for s in config().get("allow", []) if s != "pinterest"], pinterest={"stopped": f"{today}, it showed {got['STOP']!r}"})
            raise RuntimeError(f"Pinterest showed {got['STOP']!r}, so it's off now. Don't open it again, here or any other way. Tell the person, who can look at the account and turn it back on")
    if not profile and "ROWS" not in got:
        raise RuntimeError("Pinterest is signed out in this browser. Ask the person to sign in there, and go on without it")
    return got


def page(run, site, path, login=False, **args):
    """One page of a site, in the browser the person is signed in to."""
    url = {"cosmos": "https://www.cosmos.so", "pinterest": "https://www.pinterest.com"}[site] + path
    yes = site in config().get("allow", [])
    if not yes and (login or site == "pinterest"):
        raise RuntimeError(f"{site} isn't allowed yet. {TERMS[site]}. Ask the person once, then `refs.py allow {site}`")
    with MU:
        if run.s["pages"] >= run.limit:
            raise RuntimeError(f"{run.limit} site pages is this run's limit, to keep use light. `--more` doubles it, only when the person asked for more")
        run.s["pages"] += 1
    if site == "pinterest":
        if not aside_bin():
            raise RuntimeError("Pinterest is read only through Aside, and there's no Aside here. Go on without it")
        return pinterest(url, args)["ROWS"]
    if aside_bin() and yes:
        got = aside(site, {"url": url, "login": login, **args})
        if "ROWS" not in got and "BOARDS" not in got:
            raise RuntimeError(f"{site} is signed out in this browser. Ask the person to sign in there, then `refs.py allow {site}` again")
        return got.get("ROWS", got.get("BOARDS"))
    if site == "cosmos" and not login and not args and chrome_bin():
        return signed_out_chrome(url)
    raise RuntimeError(f"this needs a browser signed in to {site}. With a browser tool instead of Aside: `refs.py script {site}`, then a `page:` job")


def cmd_allow(a):
    c = config()
    c["allow"] = sorted(set(c.get("allow", [])) | {a.site})
    if a.site == "pinterest":
        c.get("pinterest", {}).pop("stopped", None)
    keep(c)
    if aside_bin():
        ids = re.findall(r"^([0-9a-f-]{36})", subprocess.run([aside_bin(), "host", "profiles"], capture_output=True, text=True, timeout=60).stdout, re.M)
        known = c.get("profile", {}).values()                     # the profile that's signed in to the other site goes first
        for pid in sorted(ids, key=lambda i: i not in known) or [None]:
            try:
                got = aside("cosmos", {"url": "https://www.cosmos.so/explore", "want": 1}, pid) if a.site == "cosmos" else pinterest("https://www.pinterest.com/", {"want": 1}, profile=pid)
                c = config()
                if got.get("STOP"):
                    print(f"Pinterest showed {got['STOP']!r}. Tell the person before anything opens it again")
                    return cmd_deny(a)
                if got["AUTH"]["in"]:
                    c.setdefault("profile", {})[a.site] = pid
                    keep(c)
                    print(f"{a.site}: allowed, and signed in (Aside profile {pid})")
                    break
            except (RuntimeError, KeyError, subprocess.TimeoutExpired):
                continue
        else:
            print(f"{a.site}: allowed, but no Aside profile is signed in. Ask the person to sign in, then run this again")
    else:
        print("cosmos: allowed. There's no Aside here, so read it with a browser tool: `refs.py script cosmos`" if a.site == "cosmos" else "pinterest: allowed, but it's read only through Aside, and there's no Aside here")


def cmd_deny(a):
    c = config()
    c["allow"] = [s for s in c.get("allow", []) if s != a.site]
    keep(c)
    print(f"{a.site}: off")


def cmd_sites(a):
    c = config()
    for s in ("cosmos", "pinterest"):
        if s in c.get("allow", []):
            how = "signed in through Aside" if c.get("profile", {}).get(s) else "allowed, no signed-in Aside profile found"
            if s == "pinterest":
                p = c.get("pinterest", {})
                how += f", {p.get('pages', 0) if p.get('day') == time.strftime('%Y-%m-%d') else 0} pages opened today"
        else:
            how = ("signed-out search and boards only (no `like`, no `photo`)" if s == "cosmos" else "off") + f". {TERMS[s]}. The person's yes: `refs.py allow {s}`"
            if s == "pinterest" and c.get("pinterest", {}).get("stopped"):
                how = f"off since {c['pinterest']['stopped']}. Only the person turns it back on, after a look at the account: `refs.py allow pinterest`"
        print(f"{s}: {how}")
    print("always on: cari, open, arena, web")


def cmd_script(a):
    print("Scroll the page once or twice so more loads, run this in it, save what it returns to a file, then `go` with page:<file>\n")
    print(f"(() => {{ {READ.strip()} if (signedOut()) return 'signed out: ask the person to sign in'; return JSON.stringify({a.site}()); }})()")


# The open web ---------------------------------------------------------------------------------------------------------

def fetch(url, tries=4):
    # Named honestly. Cosmos' picture host turns away anything without "Mozilla/5.0", and Are.na anything that has it
    ua = "Mozilla/5.0 (compatible; find-references/1.0)" if re.search(r"cosmos\.so|pinimg|images\.are\.na", url) else "find-references/1.0"
    for i in range(tries):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": ua}), timeout=45).read()
        except (urllib.error.URLError, OSError) as e:
            last, code = e, getattr(e, "code", None)
            if code and code not in (429, 500, 502, 503, 504):
                break                                                          # it answered, and the answer is no
            time.sleep((8 if code == 429 else 1.5) * (i + 1))
    raise last


def getj(url, **q):
    return json.loads(fetch(url + ("?" + urllib.parse.urlencode(q) if q else "")))


def row(url, **k):
    return {"id": url, "site": "web", "kind": "StaticImage", "url": url, "caption": "", "src": "", "by": "", "date": "", **k}


def arena_row(x, home):
    im = x.get("image") or {}
    big = (im.get("large") or im.get("medium") or {}).get("src") or im.get("src")
    d = x.get("description") or {}
    plain = d.get("plain") or d.get("markdown") or ""
    link = re.search(r"https?://[^\s)\]]+", plain)
    year = re.search(r"\b(19[2-9]\d|20[0-2]\d)\b", f"{x.get('title') or ''} {plain}")
    return row(big, thumb=(im.get("medium") or im.get("small") or {}).get("src"), true_size=True, w=im.get("width"), h=im.get("height"), date=year.group(1) if year else "",
               caption=clean(f"{x.get('title') or ''} {re.sub(r'https?://\S+', '', plain)}")[:260], src=link.group(0) if link else home)


def cari(slug, pg):
    t = fetch(f"https://cari.institute/aesthetics/{slug}").decode("utf-8", "ignore")
    api = re.search(r'apiEndpoint = "([^"]+)"', t).group(1).replace("\\/", "/")
    d = getj(f"https://cari.institute{api}", page=pg, per=40)
    note = f"page {pg} of {d['meta'].get('totalPages')}"
    if pg == 1:
        body = clean(html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<(script|style)[\s\S]*?</\1>", "", t))))
        near = ", ".join(dict.fromkeys(re.findall(r'href="/aesthetics/([a-z0-9-]+)"', t)))
        note = f"{body[body.find('Menu') + 4: body.find(' Gallery ')].strip()[:900]} | near it: {near or 'none listed'} | {note}"
    return [arena_row(x, f"https://cari.institute/aesthetics/{slug}") for x in d["data"] if x.get("image")], note


def open_collections(words):
    def loc():
        for r in getj("https://www.loc.gov/photos/", q=words, fo="json", c=25, at="results")["results"]:
            im = [u for u in r.get("image_url") or [] if ".jpg" in u]
            if im and "/item/" in (r.get("url") or ""):
                size = re.search(r"#h=(\d+)&w=(\d+)", im[-1])
                yield row(im[-1].split("#")[0], w=size and int(size[2]), h=size and int(size[1]), caption=clean(r.get("title")), by=(r.get("contributor") or [""])[0],
                          date=str(r.get("date") or "")[:10], src=r["url"], licence="Library of Congress: read the rights line on the item's page")

    def commons():
        q = dict(action="query", format="json", generator="search", gsrsearch=words + " filetype:bitmap", gsrnamespace=6, gsrlimit=24, prop="imageinfo", iiprop="url|size|extmetadata", iiurlwidth=1920)
        for _ in range(4):
            d = getj("https://commons.wikimedia.org/w/api.php", **q)
            if "error" not in d:
                break
            time.sleep(4)                                     # its search says "too busy" and means it for a few seconds
        for p in sorted((d.get("query") or {}).get("pages", {}).values(), key=lambda p: p.get("index", 99)):
            i = p["imageinfo"][0]
            m = lambda k: clean(html.unescape(re.sub(r"<[^>]+>", " ", ((i.get("extmetadata") or {}).get(k) or {}).get("value", ""))))
            big = i["width"] > 1920 and i.get("thumburl")                       # its 1920 px copy: the originals are rationed
            yield row(big or i["url"], thumb=big and big.replace("/1920px-", "/500px-"), w=min(i["width"], 1920) if big else i["width"],
                      h=round(i["height"] * 1920 / i["width"]) if big else i["height"], caption=p["title"][5:].rsplit(".", 1)[0], by=m("Artist")[:60], date=m("DateTimeOriginal")[:20], src=i["descriptionurl"], licence=m("LicenseShortName"))

    def aic():
        want = {w for w in re.findall(r"[a-z]{5,}", words.lower())} - {"poster", "posters", "print", "design"}
        for r in getj("https://api.artic.edu/api/v1/artworks/search", q=words, limit=16, fields="id,title,artist_title,date_display,image_id,style_title,classification_title", **{"query[term][is_public_domain]": "true"})["data"]:
            said = set(re.findall(r"[a-z]{5,}", json.dumps(r).lower()))
            if r.get("image_id") and len(want & said) >= min(2, len(want)):        # it always answers, relevant or not
                yield row(f"https://www.artic.edu/iiif/2/{r['image_id']}/full/1686,/0/default.jpg", thumb=f"https://www.artic.edu/iiif/2/{r['image_id']}/full/400,/0/default.jpg", caption=r["title"], by=r.get("artist_title") or "",
                          date=r.get("date_display") or "", src=f"https://www.artic.edu/artworks/{r['id']}", licence="CC0")

    def safe(f):
        try:
            return list(f())
        except Exception as e:
            return f"{f.__name__} didn't answer ({str(e)[:50]})"
    with ThreadPoolExecutor(3) as ex:
        got = list(ex.map(safe, (loc, commons, aic)))
    return [r for g in got if isinstance(g, list) for r in g], "; ".join(g for g in got if isinstance(g, str))


# One run --------------------------------------------------------------------------------------------------------------

clean = lambda s: re.sub(r"\s+", " ", re.sub(r"</?n>", "", s or "")).strip()
named = lambda r: [clean(n) for n in re.findall(r"<n>(.*?)</n>", r.get("caption") or "")]
when = lambda r: (re.search(r"\d{4}(-\d\d)?", str(r.get("date") or "")) or ["9999"])[0]
gpt_size = lambda r: (r.get("w"), r.get("h")) in GPT and when(r) >= "2025-04"
says_ai = lambda r: bool(r.get("ai") or gpt_size(r) or AI_SAID.search(clean(r.get("caption"))) or AI_WHO.search(f"{clean(r.get('by'))} {r.get('handle') or ''}") or AI_SITE.search(r.get("src") or ""))


def own(log):
    """Is this list of saved pieces one this tool wrote, or none at all? Other tools keep a refs/refs.json too."""
    try:
        return not log.exists() or all("found_by" in x for x in json.loads(log.read_text()))
    except (ValueError, TypeError):
        return False


class Run:
    def __init__(self, path, more=False):
        self.dir, self.work = Path(path), Path(path) / "work"
        if not own(self.dir / "refs" / "refs.json"):
            raise SystemExit(f"{self.dir / 'refs'} holds pieces this tool didn't save, and `save` would replace them. Give --run a folder of its own")
        self.work.mkdir(parents=True, exist_ok=True)
        if not (self.dir / ".gitignore").exists():                             # other people's work never goes into a repository
            (self.dir / ".gitignore").write_text("*\n!.gitignore\n!LOOK.md\n")
        self.file = self.work / "run.json"
        self.s = json.loads(self.file.read_text()) if self.file.exists() else {"sheets": {}, "seen": [], "prints": [], "pages": 0}
        self.limit = PAGES * (2 if more else 1)

    def pick(self, ref):
        m = re.fullmatch(r"(s\d+):(\d+)", ref.strip())
        rows = self.s["sheets"].get(m.group(1), {}).get("rows", []) if m else []
        if not m or not 0 < int(m.group(2)) <= len(rows):
            raise SystemExit(f"{ref}: no such picture. Sheets so far: {', '.join(self.s['sheets']) or 'none'}")
        return rows[int(m.group(2)) - 1]

    def write(self):
        self.file.write_text(json.dumps(self.s, ensure_ascii=False))


def by_picture(run, data):
    im = ImageOps.exif_transpose(Image.open(io.BytesIO(data))).convert("RGB")
    im.thumbnail((1600, 1600))
    b = io.BytesIO()
    im.save(b, "JPEG", quality=90)                              # a fresh copy: no location, no camera, no name
    return page(run, "cosmos", "/search/elements/poster", login=True, photo=base64.b64encode(b.getvalue()).decode())


def rows_for(run, job):
    kind, _, what = job.partition(":")
    q = urllib.parse.quote
    if kind == "cosmos":
        return page(run, "cosmos", "/search/elements/" + q(what)), ""
    if kind == "pin":
        return page(run, "pinterest", "/search/pins/?q=" + q(what) + "&rs=typed"), ""
    if kind == "like":
        r = run.pick(what)
        if r["site"] in ("cosmos", "pinterest"):
            return page(run, r["site"], f"/e/{r['id']}" if r["site"] == "cosmos" else f"/pin/{r['id']}/", login=True), ""
        return by_picture(run, fetch(r.get("thumb") or r["url"])), ""
    if kind == "photo":
        return by_picture(run, Path(what).expanduser().read_bytes()), ""
    if kind == "board":
        path = run.pick(what).get("board") if re.fullmatch(r"s\d+:\d+", what) else what
        if not path:
            raise RuntimeError("that picture names no board")
        return page(run, "pinterest" if path.endswith("/") else "cosmos", path), ""
    if kind == "boards":
        b = sorted(page(run, "cosmos", "/search/collections/" + q(what), kind="boards"), key=lambda b: -(20 * b["followers"] + min(b["n"], 400)))
        rows = [r for x in b[:2] for r in page(run, "cosmos", x["path"], want=30)[:30]]
        return rows, "opened " + ", ".join(f"{x['path']} ({x['n']})" for x in b[:2]) + ("; also " + ", ".join(f"{x['path']} ({x['n']})" for x in b[2:6]) if b[2:] else "")
    if kind == "open":
        return open_collections(what)
    if kind == "web":
        return [row(r["url"], **{k: r[k] for k in ("thumb", "w", "h", "caption", "by", "licence") if r.get(k)}, src=r.get("page", ""), date=str(r.get("date", ""))) for r in json.loads(Path(what).read_text())], ""
    if kind == "page":
        return json.loads(Path(what).read_text()), ""
    what, _, pg = what.partition("@")
    if kind == "cari":
        return cari(what, int(pg or 1))
    if kind == "arena":
        d = getj(f"https://api.are.na/v3/channels/{q(what)}/contents", per=60, page=pg or 1)
        return [arena_row(x, f"https://www.are.na/block/{x['id']}") for x in d["data"] if x.get("image")], f"page {pg or 1} of {d['meta'].get('total_pages')}"
    raise RuntimeError(f"no such job: {kind}")


def fingerprint(im):
    """256 bits of what a picture looks like in grey. Copies of one piece differ in under 40, two pieces in over 45."""
    px = im.convert("L").resize((17, 16)).tobytes()
    return sum(1 << (y * 16 + x) for y in range(16) for x in range(16) if px[y * 17 + x] > px[y * 17 + x + 1])


def view(r, big):
    if r.get("local"):
        return Path(r["local"]).read_bytes()
    if r["site"] == "cosmos":
        return fetch(f"{r['url']}?format=webp&w={900 if big else 400}")
    small = r.get("thumb")
    return fetch(small.replace("/474x/", "/736x/").replace("/500px-", "/960px-") if small and big else small or r["url"])


def draw(rows, big=False, known=None, most=99):
    """A numbered contact sheet, its cells shaped like most of its pictures. Returns the rows whose picture loaded, and the
    sheet. With `known`, the fingerprints of what this run has shown, a second copy of a piece is left out and marked."""

    def one(r):
        try:
            im = Image.open(io.BytesIO(view(r, big)))
            if not r.get("w") and r["site"] != "cosmos" and (r.get("true_size") or not r.get("thumb")):
                r["w"], r["h"] = im.size
            im = im.convert("RGB")
            if big:
                r["mean"] = "average #%02x%02x%02x" % im.resize((1, 1), Image.Resampling.BOX).getpixel((0, 0))
            return r, im.crop((0, 0, im.width, round(im.width * 1.5))) if im.height > 2.4 * im.width else im       # a whole web page
        except Exception:
            return None
    with ThreadPoolExecutor(6) as ex:
        got = [g for g in ex.map(one, rows) if g]
    if known is not None:
        with MU:
            keep = []
            for r, im in got:
                f, twin = fingerprint(im), None
                same = lambda k: bin(f ^ k).count("1") <= 34
                if any(same(int(k, 16)) for k in known):
                    r["copy"] = True
                    twin = next((t for t, _, k in keep if same(k)), None)
                    if twin and (r.get("w") or 0) * (r.get("h") or 0) > 1.2 * (twin.get("w") or 0) * (twin.get("h") or 0):
                        twin.update({k: v for k, v in r.items() if v and k != "copy"})
                elif len(keep) < most:
                    known.append(f"{f:x}")
                    keep.append((r, im, f))
        got = [(r, im) for r, im, _ in keep]
    if not got:
        return [], None
    shape = min(max(sorted(im.width / im.height for _, im in got)[len(got) // 2], 0.66), 1.7)
    wide, area = (1936, 480 * 620) if big else (1632, 200 * 264)
    most_cols = max(2, round(wide / ((area * shape) ** 0.5 + 4)))
    W = wide // most_cols - 4
    H, cols = round(W / shape), min(most_cols, len(got))
    sh = Image.new("RGB", (cols * (W + 4) + 4, -(-len(got) // cols) * (H + 4) + 4), "#8a8a8a")
    d = ImageDraw.Draw(sh)
    try:
        ft = ImageFont.load_default(size=16)
    except TypeError:
        ft = ImageFont.load_default()
    for i, (r, im) in enumerate(got):
        x, y, t = 4 + (i % cols) * (W + 4), 4 + (i // cols) * (H + 4), str(r.get("n") or i + 1)
        im.thumbnail((W, H))
        sh.paste(im, (x + (W - im.width) // 2, y + (H - im.height) // 2))
        d.rectangle((x, y, x + 12 + 10 * len(t), y + 21), fill="black")
        d.text((x + 6, y + 1), t, font=ft, fill="white")
    return [g[0] for g in got], sh


def cmd_go(a):
    run = Run(a.run, a.more)
    base = len(run.s["sheets"])

    def one(job):
        try:
            rows, note = rows_for(run, job)
        except SystemExit as e:
            return job, None, str(e), None, None
        except Exception as e:
            return job, None, f"{e.__class__.__name__}: {e}" if not isinstance(e, RuntimeError) else str(e), None, None
        n = {"found": len(rows), "videos and ads": 0, "AI": 0, "small": 0, "seen before": 0}
        with MU:
            seen = set(run.s["seen"])
        fresh = []
        for r in rows:
            if not r.get("url") or re.search("video|gif|^ad$", r.get("kind") or "", re.I):
                n["videos and ads"] += 1
                continue
            if r["id"] in seen or r["url"] in seen:
                n["seen before"] += 1
            elif not a.keep_ai and says_ai(r):
                n["AI"] += 1
            elif r.get("w") and max(r["w"], r.get("h") or 0) < a.min:
                n["small"] += 1
            else:
                fresh.append(r)
                seen |= {r["id"], r["url"]}
        fresh = fresh[:a.n + 12]                                               # a few spare, for the copies about to go
        show, sheet = draw(fresh, known=run.s["prints"], most=a.n)
        n["copies"] = sum(1 for r in fresh if r.pop("copy", None))
        with MU:
            run.s["seen"] = sorted(set(run.s["seen"]) | {k for r in show for k in (r["id"], r["url"])})
        return job, show, sheet, note, n
    with ThreadPoolExecutor(2) as ex:
        done = list(ex.map(lambda j: one(j), a.jobs))
    for i, res in enumerate(done, 1):
        tag = f"s{base + i:02d}"
        if res[1] is None:
            run.s["sheets"][tag] = {"job": res[0], "rows": []}
            print(f"{tag} {res[0]}: FAILED. {res[2][:300]}")
            continue
        job, rows, sheet, note, n = res
        run.s["sheets"][tag] = {"job": job, "rows": rows}
        dropped = ", ".join(f"{v} {k}" for k, v in n.items() if k != "found" and v)
        if note:
            print(note)
        if not rows:
            print(f"{tag} {job}: nothing new of {n['found']} ({dropped or 'none loaded'})")
            continue
        path = run.work / f"{tag}.jpg"
        sheet.save(path, "JPEG", quality=80)
        print(f"{tag} {job}: {len(rows)} of {n['found']}{f' (dropped {dropped})' if dropped else ''} -> {path}")
        who = [f"{k} {', '.join(named(r))[:70]}" for k, r in enumerate(rows, 1) if named(r)]
        if who:
            print("   names: " + " | ".join(who)[:800])
    run.write()


def credit(r):
    link = re.sub(r"^https?://(www\.)?|\?.*$", "", r.get("src") or "")[:150]
    size = f"{r['w']}x{r['h']}" + (" SMALL" if max(r["w"], r["h"] or 0) < 900 else "") if r.get("w") else ""
    bits = [size, r.get("mean"), clean(r.get("caption"))[:140], ("posted by " if r["site"] in ("cosmos", "pinterest") else "by ") + clean(r["by"]) if clean(r.get("by")) else "", r.get("date"), link, r.get("licence")]
    return " | ".join(b for b in bits if b)


def cmd_final(a):
    run, k = Run(a.run), 0
    rows = [dict(run.pick(x), ref=x.strip(), n=i) for i, x in enumerate(a.picks, 1)]
    base = len(list(run.work.glob("final-*.jpg")))
    for i in range(0, len(rows), 12):
        show, sheet = draw(rows[i:i + 12], big=True)
        if sheet:
            k += 1
            path = run.work / f"final-{base + k}.jpg"
            sheet.save(path, "JPEG", quality=84)
            print("shortlist ->", path)
        for r in show:
            print(f"{r['n']} = {r['ref']} {credit(r)}")


def cmd_see(a):
    run = Run(a.run)
    for p in a.picks:
        im = Image.open(io.BytesIO(full(run, run.pick(p)))).convert("RGB")
        im.thumbnail((1600, 1600))
        path = run.work / f"see-{p.replace(':', '-')}.jpg"
        im.save(path, "JPEG", quality=88)
        print(f"{p} {credit(run.pick(p))} -> {path}")


def full(run, r):
    """A piece's full-size file, downloaded once however often the set is saved."""
    f = run.work / "full" / hashlib.sha1(r["url"].encode()).hexdigest()[:16]
    if not f.exists():
        f.parent.mkdir(exist_ok=True)
        f.write_bytes(fetch(r["url"]))
    return f.read_bytes()


def licence(r):
    if "loc.gov/item/" in (r.get("src") or ""):
        try:
            it = getj(r["src"], fo="json", at="item")["item"]
            return "Library of Congress: " + str(it.get("rights_advisory") or it.get("rights_information") or r["licence"])
        except Exception:
            pass
    return r.get("licence")


def cmd_save(a):
    run, out = Run(a.run), []
    refs = run.dir / "refs"
    refs.mkdir(exist_ok=True)
    log = refs / "refs.json"
    old = {x["file"] for x in json.loads(log.read_text())} if log.exists() else set()
    for p in a.picks:
        ref, _, why = p.partition("=")
        r = run.pick(ref)
        try:
            data = full(run, r)
            im = Image.open(io.BytesIO(data))
        except Exception as e:
            print(f"{ref}: the full-size file didn't load ({str(e)[:60]}). Save again and only this one is fetched")
            continue
        if gpt_size({**r, "w": im.width, "h": im.height}):
            print(f"{ref}: exactly a size ChatGPT makes. Keep it only if its link shows who made it")
        score, why = (int(why[0]), why[1:].lstrip(" :,-")) if re.match(r"[0-3]\b", why) else (None, why.strip())
        maker = re.search(r"(?:^|,? )by ([A-Z0-9][^,;]{2,60})$", why)
        host = urllib.parse.urlsplit(r.get("src") or "").netloc.replace("www.", "")
        words = (re.sub(r"[^a-z0-9]+", "-", clean(t).lower()).strip("-")[:40].strip("-") for t in (r.get("caption"), maker and maker.group(1), r.get("by"), host, "piece"))
        name = f"{len(out) + 1:02d}-{next(w for w in words if w)}"
        if im.format == "GIF":                                                 # its first frame, as a still
            im = im.convert("RGB")
            name += ".png"
            im.save(refs / name)
        else:
            name += {"PNG": ".png", "WEBP": ".webp"}.get(im.format, ".jpg")
            (refs / name).write_bytes(data)
        site = r["site"] in ("cosmos", "pinterest")
        year = re.search(r"(?:,|\(|\bin|\bfrom|\bc\.) ?((?:1[5-9]|20)\d\d)\b(?!s)", clean(r.get("caption"))) if site else None   # "..., 1988", never "1993 Print"
        home = {"cosmos": f"https://www.cosmos.so/e/{r['id']}", "pinterest": f"https://www.pinterest.com/pin/{r['id']}/"}.get(r["site"], r.get("src"))
        out.append({"file": name, "score": score, "why": why[:maker.start()].rstrip(" ,") if maker else why, "maker": maker.group(1) if maker else None, "posted_by": clean(r.get("by")), "caption": clean(r.get("caption")),
                    "date": (year.group(1) if year else "") if site else r.get("date", ""), **({"posted": r.get("date", "")} if site else {}), "source": r.get("src") or home, "page": home, "size": list(im.size), **({"licence": licence(r)} if r.get("licence") else {}), "ref": ref.strip(), "found_by": run.s["sheets"][ref.strip().split(":")[0]]["job"]})
    if not out:
        raise SystemExit("nothing saved")
    for f in old - {x["file"] for x in out}:
        (refs / f).unlink(missing_ok=True)                                     # only files an earlier save of this run wrote
    log.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    _, wall = draw([{"site": "web", "local": str(refs / x["file"]), "url": ""} for x in out], big=len(out) <= 20)
    wall.save(run.dir / "wall.jpg", "JPEG", quality=88)
    print(f"{len(out)} saved in {refs}, all on {run.dir / 'wall.jpg'}")


def cmd_names(a):
    seen = {}
    for pg in range(9):
        got = [x for g in getj("https://cari.institute/api/aesthetics", asc="true", sort="name", page=pg).get("content") or [] for v in g.values() for x in v]
        if not got and pg:
            break
        seen |= {x["urlSlug"]: f"{x['urlSlug']} ({x['startYear']} to {x['endYear']})" for x in got}
    print("; ".join(seen.values()))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("go")
    s.add_argument("jobs", nargs="+")
    s.add_argument("--run", required=True)
    s.add_argument("--n", type=int, default=40, help="pictures on a sheet")
    s.add_argument("--min", type=int, default=500, help="smallest long side, in px")
    s.add_argument("--keep-ai", action="store_true")
    s.add_argument("--more", action="store_true", help=f"allow {PAGES * 2} site pages in this run instead of {PAGES}")
    for c in ("final", "save", "see"):
        s = sub.add_parser(c)
        s.add_argument("picks", nargs="+")
        s.add_argument("--run", required=True)
    sub.add_parser("names")
    sub.add_parser("sites")
    for c, sites in (("allow", ["cosmos", "pinterest"]), ("deny", ["cosmos", "pinterest"]), ("script", ["cosmos"])):
        sub.add_parser(c).add_argument("site", choices=sites)
    a = ap.parse_args()
    globals()[f"cmd_{a.cmd}"](a)


if __name__ == "__main__":
    main()
