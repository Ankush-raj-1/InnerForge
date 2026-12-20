import os, re, json, sqlite3, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(ROOT, "python_service", "innerforge.db")
CACHE_MD = os.path.join(ROOT, "backups", "free_for_dev_README.md")
RAW_URL = "https://raw.githubusercontent.com/ripienaar/free-for-dev/master/README.md"

FALLBACK_ITEMS = [
    ("AI & LLMs", "Google AI Studio (Gemini)", "https://aistudio.google.com/", "Free tier for prototyping with rate limits."),
    ("Cloud / Hosting", "Render", "https://render.com/", "Free web service tier with spin-down on idle."),
    ("Git & CI/CD", "GitHub", "https://github.com/", "Unlimited public/private repos and Actions minutes for public projects."),
    ("Databases", "Neon", "https://neon.tech/", "Serverless Postgres free tier with branching."),
    ("Databases", "Supabase", "https://supabase.com/", "Hosted Postgres, auth, and storage free tier."),
    ("Monitoring", "Sentry", "https://sentry.io/", "Error tracking with monthly developer event quota."),
]

def ensure_table(conn):
    conn.execute("""
        CREATE TABLE IF NOT EXISTS FREE_FOR_DEV_TOOLS (
            tool_id INTEGER PRIMARY KEY AUTOINCREMENT,
            category TEXT NOT NULL,
            name TEXT NOT NULL,
            url TEXT NOT NULL,
            description TEXT NOT NULL,
            UNIQUE(category, name, url)
        )
    """)
    conn.execute("CREATE INDEX IF NOT EXISTS idx_ffd_cat ON FREE_FOR_DEV_TOOLS(category)")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_ffd_name ON FREE_FOR_DEV_TOOLS(name)")

def parse_markdown(md_text):
    current_cat = "General"
    items = []
    link_re = re.compile(r"^\s*\*\s+\[([^\]]+)\]\((https?://[^)\s]+)\)\s*[-–—:]?\s*(.*)$")
    for line in md_text.splitlines():
        h = re.match(r"^#{2,4}\s+(.+)$", line.strip())
        if h:
            current_cat = re.sub(r"[#*_`]+", "", h.group(1)).strip()
            continue
        m = link_re.match(line)
        if m:
            name, url, desc = m.group(1).strip(), m.group(2).strip(), m.group(3).strip()
            items.append((current_cat, name, url, desc or "Free developer tier listed in free-for-dev."))
    return items

def sync_free_for_dev(force_download=True):
    os.makedirs(os.path.dirname(CACHE_MD), exist_ok=True)
    md_text = ""
    if force_download:
        try:
            req = urllib.request.Request(RAW_URL, headers={"User-Agent": "InnerForge-Sync/1.0"})
            with urllib.request.urlopen(req, timeout=20) as resp:
                md_text = resp.read().decode("utf-8", errors="replace")
            with open(CACHE_MD, "w", encoding="utf-8") as f:
                f.write(md_text)
        except Exception:
            if os.path.exists(CACHE_MD):
                with open(CACHE_MD, "r", encoding="utf-8", errors="replace") as f:
                    md_text = f.read()

    parsed = parse_markdown(md_text) if md_text else []
    rows = parsed if parsed else FALLBACK_ITEMS

    conn = sqlite3.connect(DB_PATH)
    ensure_table(conn)
    conn.executemany(
        "INSERT OR IGNORE INTO FREE_FOR_DEV_TOOLS (category, name, url, description) VALUES (?, ?, ?, ?)",
        rows,
    )
    conn.commit()
    total = conn.execute("SELECT COUNT(*) FROM FREE_FOR_DEV_TOOLS").fetchone()[0]
    cats = conn.execute("SELECT COUNT(DISTINCT category) FROM FREE_FOR_DEV_TOOLS").fetchone()[0]
    conn.close()
    return {"source": "github_raw" if parsed else "fallback", "inserted_batch": len(rows), "total_tools": total, "categories": cats}

if __name__ == "__main__":
    print(json.dumps(sync_free_for_dev(True), indent=2))