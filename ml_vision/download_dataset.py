import os, sys, json, shutil, sqlite3, urllib.request, urllib.parse
from PIL import Image

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from ml_vision.simple_vision import slugify, build_simple_index, DATASET_DIR, DB_PATH

def fetch_commons_urls(query, limit=3):
    headers = {"User-Agent": "InnerForgeDatasetBuilder/2.0 (https://localhost:8080)"}
    api = f"https://commons.wikimedia.org/w/api.php?action=query&generator=search&gsrnamespace=6&gsrsearch={urllib.parse.quote(query)}&gsrlimit={limit * 2}&prop=imageinfo&iiprop=url|mime&iiurlwidth=384&format=json"
    try:
        with urllib.request.urlopen(urllib.request.Request(api, headers=headers), timeout=8) as resp:
            pages = json.loads(resp.read().decode("utf-8")).get("query", {}).get("pages", {})
        urls = []
        for p in pages.values():
            info = (p.get("imageinfo") or [{}])[0]
            u = info.get("thumburl") or info.get("url", "")
            if u and info.get("mime", "") in ("image/jpeg", "image/png"):
                urls.append(u)
            if len(urls) >= limit:
                break
        return urls
    except Exception:
        return []

def clean_invalid_images():
    for slug in list(os.listdir(DATASET_DIR)):
        folder = os.path.join(DATASET_DIR, slug)
        if not os.path.isdir(folder):
            continue
        valid = 0
        for fn in list(os.listdir(folder)):
            fp = os.path.join(folder, fn)
            try:
                with Image.open(fp) as im:
                    im.verify()
                valid += 1
            except Exception:
                os.remove(fp)
        if valid == 0:
            os.rmdir(folder)

def run(per_object=3):
    os.makedirs(DATASET_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    rows = conn.execute("SELECT object_name, image_url FROM OBJECT_KNOWLEDGE ORDER BY object_id ASC").fetchall()
    conn.close()
    headers = {"User-Agent": "InnerForgeDatasetBuilder/2.0 (https://localhost:8080)"}
    downloaded = 0
    for name, img_url in rows:
        folder = os.path.join(DATASET_DIR, slugify(name))
        os.makedirs(folder, exist_ok=True)
        if img_url:
            src = os.path.join(ROOT_DIR, "frontend", img_url.lstrip("/"))
            dst = os.path.join(folder, "seed_0.jpg")
            if os.path.exists(src) and not os.path.exists(dst):
                shutil.copy2(src, dst)
        existing = [f for f in os.listdir(folder) if f.lower().endswith((".jpg", ".jpeg", ".png"))]
        need = max(0, per_object - len(existing))
        if need > 0:
            for i, u in enumerate(fetch_commons_urls(name, limit=need)):
                out = os.path.join(folder, f"auto_{len(existing) + i + 1}.jpg")
                try:
                    with urllib.request.urlopen(urllib.request.Request(u, headers=headers), timeout=8) as r:
                        raw = r.read()
                    if len(raw) > 2000:
                        with open(out, "wb") as f:
                            f.write(raw)
                        downloaded += 1
                except Exception:
                    pass
    clean_invalid_images()
    indexed = build_simple_index()
    print(f"Dataset ready: +{downloaded} new photos | Simple Vision indexed {indexed} images.")

if __name__ == "__main__":
    run(per_object=int(sys.argv[1]) if len(sys.argv) > 1 else 3)