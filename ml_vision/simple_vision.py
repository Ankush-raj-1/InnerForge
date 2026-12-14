"""InnerForge High-Accuracy Vision Engine — Powered Exclusively by Gemini 2.5 Flash Vision AI."""
import os, re, io, json, base64, sqlite3, urllib.request, urllib.error
from PIL import Image, ImageOps

Image.MAX_IMAGE_PIXELS = 12_000_000
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(ROOT_DIR, "python_service", "innerforge.db")
CONFIDENCE_THRESHOLD = 45.0

def decode_base64_image(data_url: str) -> Image.Image:
    raw = data_url.split(",", 1)[1] if "," in data_url else data_url
    return ImageOps.exif_transpose(Image.open(io.BytesIO(base64.b64decode(raw)))).convert("RGB")

def _prepare_jpeg_b64(data_url: str) -> str:
    img = decode_base64_image(data_url)
    img.thumbnail((1024, 1024), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=86)
    return base64.b64encode(buf.getvalue()).decode("ascii")

def _load_catalog_rows():
    conn = sqlite3.connect(DB_PATH); conn.row_factory = sqlite3.Row
    rows = conn.execute("SELECT object_id, object_name, category, image_url FROM OBJECT_KNOWLEDGE ORDER BY object_id ASC").fetchall()
    conn.close()
    return [dict(r) for r in rows]

def identify_image(data_url: str, engine: str = "gemini", top_k: int = 3):
    api_key = (os.environ.get("GEMINI_API_KEY") or "").strip()
    if not api_key:
        return {
            "engine": "Gemini 2.5 Flash Vision AI", "recognized": False,
            "error": "GEMINI_API_KEY is not set on server.",
            "message": "Set GEMINI_API_KEY in Render or PowerShell environment variables to activate Vision AI.",
            "predictions": [],
        }
    rows = _load_catalog_rows()
    names = [r["object_name"] for r in rows]
    by_name = {r["object_name"].lower(): r for r in rows}
    jpeg_b64 = _prepare_jpeg_b64(data_url)
    prompt = (
        f"You are InnerForge's hardware object identifier. Identify the main physical hardware object ONLY from this {len(names)}-object list:\n"
        + ", ".join(names)
        + '\nReturn ONLY strict JSON: {"recognized": true, "detected_label": "what is in photo", "matches": [{"object_name": "EXACT name from list", "confidence": 96}]}. '
        "Give up to 3 best matches sorted by confidence (0-99). If the photo is NOT one of these hardware objects (e.g. person, animal, food, text, blank), set recognized=false and confidence < 25."
    )
    payload = {
        "contents": [{"parts": [{"text": prompt}, {"inline_data": {"mime_type": "image/jpeg", "data": jpeg_b64}}]}],
        "generationConfig": {"temperature": 0.1, "responseMimeType": "application/json"}
    }
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
    req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=22) as resp:
            body = json.loads(resp.read().decode("utf-8"))
        txt = re.sub(r"^```json\s*|\s*```$", "", body["candidates"][0]["content"]["parts"][0]["text"].strip(), flags=re.S).strip()
        parsed = json.loads(txt)
    except Exception as ex:
        return {"engine": "Gemini 2.5 Flash Vision AI", "recognized": False, "message": f"Vision AI error: {ex}", "predictions": []}

    preds = []
    for m in (parsed.get("matches") or [])[:top_k]:
        row = by_name.get(str(m.get("object_name", "")).strip().lower())
        if row:
            preds.append({
                "object_id": row["object_id"], "object_name": row["object_name"],
                "category": row["category"], "image_url": row["image_url"],
                "confidence": round(max(0.0, min(99.5, float(m.get("confidence", 0)))), 1),
            })
    recognized = bool(parsed.get("recognized")) and bool(preds) and preds[0]["confidence"] >= CONFIDENCE_THRESHOLD
    det = str(parsed.get("detected_label", "object"))
    return {
        "engine": "Gemini 2.5 Flash Vision AI", "recognized": recognized, "detected_label": det,
        "message": "" if recognized else f"Detected '{det}', which is not in InnerForge's {len(names)}-object catalog.",
        "predictions": preds,
    }

def save_confirmed_sample(data_url: str, object_name: str):
    return {"saved": False, "reason": "Local-only mode"}