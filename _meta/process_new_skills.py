"""
Intake: move new skills from D:\\My Projects\\Skills\\New_Skills into the
category folders, then refresh skill-catalog.html.

Run:  python "_meta/process_new_skills.py"

- Each subfolder of New_Skills containing a SKILL.md is classified by keyword
  rules (skill name + SKILL.md description) and moved into the matching
  category folder.
- Skills that match no rule go to Uncategorized (review them later).
- Name conflicts: identical content -> new copy is skipped; otherwise the
  incoming skill is suffixed "name (2)", "name (3)", ...
- Afterwards the catalog is rebuilt automatically if rebuild_catalog.py sits
  next to this script.
"""
import os, re, shutil, hashlib, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INBOX = ROOT / "New_Skills"
CATS = [
    ("Resume & Career", ["resume", "cv-builder", "cover letter", "cover-letter", "career", "interview", "linkedin", "job application", "job-search", "job search", "portfolio-website", "recruiter", "hiring", "personal-brand", "bdjobs"]),
    ("Marketing & SEO", ["marketing", "seo", "aeo", "ad-campaign", "ad campaign", "ad-creative", "ad creative", "ads", "advertising", "social-media", "social media", "growth", "viral", "instagram", "facebook", "tiktok", "twitter", "x-post", "youtube-growth", "newsletter", "email-marketing", "landing-page-copy", "copywriting", "copy-writing", "go-to-market", "gtm", "customer-acquisition", "brand voice", "affiliate", "lead-gen", "cold email", "cold-email", "product-launch", "pricing-page", "funnel", "audience", "hashtag", "reddit", "quora", "pinterest", "telegram", "influencer", "campaign", "seo-site-audit", "keyword", "backlink", "serp", "blog-post", "blog post", "content-calendar", "press release", "branding", "brand-kit", "brandkit", "brand-extract", "tagline", "slogan", "go4worldbusiness", "product-listing", "listing-optimizer"]),
    ("Design", ["design", "ui-", "-ui", "ux-", "-ux", "css", "tailwind", "figma", "color", "colour", "typography", "font", "palette", "layout", "wireframe", "mockup", "mock-up", "prototype", "brand identity", "logo", "icon", "illustration", "svg", "animation", "motion", "web-design", "web design", "hig", "landing-page-design", "hero-", "glassmorphism", "neumorphism", "dark-mode", "theming", "style-guide", "style guide", "design-system", "design system", "aesthetic", "infographic", "poster", "banner", "3d", "shadcn", "radix", "diagram", "image-gen", "image generation", "photo", "gradient", "screenshot", "visual", "frontend-design", "framer", "sketch", "whiteboard", "canvas", "unslop", "craft", "polish", "brutalist", "ascii-art", "ascii art"]),
    ("Video, Audio & Media", ["video", "youtube", "editing", "premiere", "after-effects", "ffmpeg", "manim", "mp4", "gif", "reel", "shorts", "vimeo", "thumbnail", "subtitle", "caption", "voice", "audio", "music", "song", "suno", "podcast", "sound", "speech", "tts", "text-to-speech", "narration", "storyboard", "cinematic", "filmmaking", "camera", "luts", "color-grade", "clip", "montage", "b-roll", "explainer", "arcade", "movie", "trailer", "vfx", "compositing", "spectrogram", "jingle"]),
    ("Documents & Office", ["pdf", "docx", "word", "excel", "xlsx", "powerpoint", "ppt", "pptx", "spreadsheet", "sheet", "slide", "document", "invoice", "contract", "letter", "report", "proposal", "notion", "airtable", "google-docs", "google docs", "google-sheets", "google sheets", "gmail", "email-", "outlook", "office", "calendar", "meeting", "minutes", "template", "ocr", "handwriting", "signature", "form-filling", "quotation", "purchase-order", "letterhead", "business-plan", "pitch deck", "pitch-deck", "presentation", "apple-reminders", "reminders"]),
    ("AI & Agents", ["ai-", "-ai", "agent", "llm", "gpt", "claude", "gemini", "openai", "anthropic", "prompt", "mcp", "rag", "embedding", "vector", "chatbot", "chat-bot", "assistant", "skill-creator", "subagent", "orchestrat", "automation", "n8n", "zapier", "fine-tune", "fine-tuning", "inference", "token", "context-window", "tool-use", "function-call", "guardrail", "evals", "benchmark", "self-improv", "babysit", "brainstorming"]),
    ("Data & Analytics", ["data", "analytics", "dashboard", "visualization", "visualisation", "chart", "graph", "plot", "sql", "database", "postgres", "mysql", "sqlite", "mongodb", "supabase", "firebase", "redis", "warehouse", "etl", "pipeline", "scraping", "scraper", "crawler", "dataset", "csv", "pandas", "numpy", "jupyter", "notebook", "statistics", "stats", "forecast", "metric", "kpi", "ab-test", "experiment", "looker", "tableau", "power-bi", "dbt", "spark", "airflow", "webhook", "api-", "-api", "market-research", "research", "aggregation", "rtk-query"]),
    ("Development & Engineering", ["code", "coding", "dev", "debug", "programming", "python", "javascript", "typescript", "react", "next", "vue", "svelte", "angular", "node", "deno", "bun", "rust", "golang", "java", "kotlin", "swift", "c#", "c++", "php", "laravel", "django", "flask", "fastapi", "rails", "spring", "dotnet", ".net", "rest", "graphql", "grpc", "websocket", "html", "frontend", "backend", "fullstack", "full-stack", "testing", "vitest", "jest", "playwright", "cypress", "pytest", "unit-test", "e2e", "refactor", "clean-code", "code-review", "git", "github", "pull-request", "performance", "optimize", "optimization", "security", "vulnerability", "auth", "oauth", "jwt", "encryption", "pentest", "owasp", "webpack", "vite", "build", "compile", "compiler", "library", "sdk", "framework", "component", "hook", "state-management", "routing", "forms", "validation", "i18n", "i18next", "localization", "accessibility", "a11y", "wcag", "pwa", "ssr", "ssg", "webapp", "web-app", "saas", "boilerplate", "starter", "scaffold", "monorepo", "package", "npm", "pip", "cargo", "maven", "gradle", "algorithm", "regex", "json", "yaml", "xml", "toml", "cli", "terminal", "shell", "bash", "powershell", "script", "troubleshoot", "logging", "monitoring", "observability", "profiling", "codebase", "architecture", "microservice", "design-pattern", "oop", "tdd", "bdd", "migration", "upgrade", "browser", "chrome", "devtools", "puppeteer", "selenium", "extension", "vscode", "ide", "editor", "neovim", "vim", "emacs", "codex", "cursor", "windsurf", "opencode", "vercel", "release"]),
    ("Mobile", ["mobile", "android", "ios", "flutter", "react-native", "react native", "capacitor", "cordova", "ionic", "expo", "app-store", "play-store", "apk", "xcode", "tablet", "touch", "gesture", "offline-first", "deep-link", "push-notification", "notification"]),
    ("DevOps & Infrastructure", ["devops", "docker", "kubernetes", "k8s", "container", "ci-cd", "cicd", "jenkins", "deploy", "deployment", "hosting", "server", "nginx", "apache", "caddy", "traefik", "cloudflare", "aws", "azure", "gcp", "google-cloud", "terraform", "ansible", "linux", "ubuntu", "windows", "macos", "sysadmin", "ssh", "cron", "systemd", "backup", "restore", "dns", "domain", "ssl", "tls", "https", "cdn", "proxy", "vpn", "tailscale", "firewall", "network", "vps", "self-host", "homelab", "iot", "firmware", "embedded", "arduino", "mqtt", "scaling", "caching", "atlassian-admin"]),
    ("E-commerce & Trade", ["ecommerce", "e-commerce", "shop", "store", "shopify", "woocommerce", "magento", "product", "catalog", "cart", "checkout", "payment", "stripe", "paypal", "order", "inventory", "supplier", "vendor", "export", "import", "shipping", "logistics", "freight", "customs", "trade", "b2b", "wholesale", "dropship", "amazon", "ebay", "etsy", "daraz", "haat", "marketplace", "fba", "sku", "stock", "procurement", "bank", "finance", "accounting", "bookkeeping", "tax", "vat", "gst", "payroll", "budget", "cashflow", "cash-flow", "pnl", "balance-sheet", "investment-advisor", "investing"]),
    ("Productivity & Business", ["productivity", "gtd", "todo", "task", "project-management", "project management", "agile", "scrum", "kanban", "sprint", "jira", "trello", "asana", "linear", "clickup", "habit", "journal", "note", "obsidian", "knowledge", "second-brain", "wiki", "startup", "entrepreneur", "strategy", "okr", "stakeholder", "client", "customer", "crm", "sales", "negotiation", "meeting-", "onboarding", "team", "remote-work", "communication", "slack", "discord", "teams", "zoom", "lark", "feishu", "imessage", "expense", "receipt", "legal", "law", "compliance", "gdpr", "privacy", "nda", "partnership", "investor", "fundrais", "venture", "equity", "valuation", "due-diligence", "business-development", "lead", "boardroom", "brief", "cmo-", "postmortem", "behuman", "bulk-qa"]),
    ("Writing & Content", ["writing", "write", "writer", "content", "blog", "blogging", "article", "essay", "story", "fiction", "novel", "book", "ebook", "poetry", "poem", "screenplay", "copyedit", "proofread", "grammar", "humanize", "tone", "ghostwriting", "technical-writing", "documentation", "readme", "changelog", "translation", "translate", "bangla", "bengali", "hindi", "arabic", "multilingual", "language", "summarize", "summary", "paraphrase", "rewrite", "twitter-thread", "caption-writing", "medium", "substack"]),
    ("Education & Learning", ["education", "learn", "learning", "teach", "teaching", "tutor", "study", "studying", "course", "curriculum", "lesson", "classroom", "student", "school", "university", "college", "exam", "quiz", "flashcard", "spaced-repetition", "anki", "memorize", "explain", "tutorial", "workshop", "training", "practice", "homework", "assignment", "math", "physics", "chemistry", "biology", "science", "history", "geography", "vocabulary", "eli5", "eli14", "board-prep"]),
    ("Science & Research", ["alphafold", "alphagenome", "boltz", "biomolecular", "protein", "genome", "genomic", "kinome", "variant-impact", "molecular", "bioinformatics", "chemistry-lab", "lab-", "clinical", "medical", "diagnosis", "pharma", "drug", "molecule", "crispr", "sequencing", "pubmed", "arxiv", "paper"]),
    ("Personal & Lifestyle", ["health", "fitness", "workout", "gym", "diet", "nutrition", "recipe", "cooking", "meal", "food", "sleep", "meditation", "mindfulness", "mental", "therapy", "travel", "trip", "vacation", "itinerary", "flight", "hotel", "map", "route", "navigation", "weather", "garden", "plant", "pet", "fashion", "outfit", "shopping", "gift", "wedding", "event", "party", "birthday", "festival", "holiday", "photography", "hobby", "game", "gaming", "chess", "puzzle", "trivia", "sport", "football", "cricket", "car", "bike", "ride", "home", "decor", "diy", "repair", "money", "crypto"]),
]
FALLBACK = "Uncategorized"

def read_desc(path: Path) -> str:
    try:
        with path.open("r", encoding="utf-8", errors="replace") as fh:
            head = fh.read(4000)
    except OSError:
        return ""
    m = re.search(r"^description:\s*(.+)$", head, re.M)
    return (m.group(1).strip().strip("\"'")[:400]) if m else ""

def categorize(name: str, desc: str) -> str:
    blob = (name + " || " + desc).lower()
    for cat, kws in CATS:
        for kw in kws:
            if kw in blob:
                return cat
    return FALLBACK

def quick_fp(root: Path) -> str:
    h = hashlib.sha256()
    try:
        h.update(root.joinpath("SKILL.md").read_bytes())
    except OSError:
        h.update(b"x")
    for f in sorted(root.rglob("*")):
        if f.is_file():
            rel = str(f.relative_to(root)).lower()
            if rel == "skill.md":
                continue
            h.update(rel.encode()); h.update(str(f.stat().st_size).encode())
    return h.hexdigest()

def main():
    if not INBOX.exists():
        print("inbox not found:", INBOX); sys.exit(1)
    items = sorted(p for p in INBOX.iterdir() if p.is_dir())
    if not items:
        print("New_Skills is empty - nothing to process."); return
    moved = skipped = 0
    for item in items:
        if not (item / "SKILL.md").exists():
            print(f"SKIP (no SKILL.md): {item.name}")
            continue
        desc = read_desc(item / "SKILL.md")
        cat = categorize(item.name, desc)
        label = "Design" if cat == "Design" else cat
        cdir = ROOT / "design" if cat == "Design" else ROOT / cat
        cdir.mkdir(exist_ok=True)
        dest = cdir / item.name
        if dest.exists():
            try:
                if quick_fp(dest) == quick_fp(item):
                    shutil.rmtree(item); skipped += 1
                    print(f"duplicate (identical) removed: {item.name}")
                    continue
            except OSError:
                pass
            k = 2
            while dest.exists():
                dest = cdir / f"{item.name} ({k})"; k += 1
        shutil.move(str(item), str(dest))
        moved += 1
        print(f"moved: {item.name} -> {label}/{dest.name}{'  [UNCATEGORIZED]' if cat == FALLBACK else ''}")
    print(f"\nOK: {moved} moved, {skipped} identical duplicates removed")
    rb = Path(__file__).resolve().parent / "rebuild_catalog.py"
    if rb.exists():
        print("rebuilding catalog...")
        subprocess.run([sys.executable, str(rb)], check=False)

if __name__ == "__main__":
    main()
