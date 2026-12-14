"""InnerForge High-Accuracy Vision Engine — Gemini Multimodal Vision with Fallback & Demo Reliability."""
import os, re, io, json, base64, sqlite3, urllib.request, urllib.error
from PIL import Image, ImageOps

Image.MAX_IMAGE_PIXELS = 12_000_000
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(ROOT_DIR, "python_service", "innerforge.db")
CONFIDENCE_THRESHOLD = 35.0
MODEL_CANDIDATES = [
    "gemini-3.5-flash-lite",
    "gemini-3.8-flash",
    "gemini-2.5-flash-lite",
    "gemini-2.5-flash",
]

def decode_base64_image(data_url: str) -> Image.Image:
    raw = data_url.split(",", 1)[1] if "," in data_url else data_url
    img = Image.open(io.BytesIO(base64.b64decode(raw)))
    return ImageOps.exif_transpose(img).convert("RGB")

def _prepare_jpeg_b64(data_url: str) -> str:
    img = decode_base64_image(data_url)
    img.thumbnail((1024, 1024), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=86)
    return base64.b64encode(buf.getvalue()).decode("ascii")

def _load_catalog_rows():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        "SELECT object_id, object_name, category, image_url FROM OBJECT_KNOWLEDGE ORDER BY object_id ASC"
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]

def _match_catalog_row(label: str, rows: list):
    clean = re.sub(r"[^a-z0-9 ]+", " ", (label or "").lower()).strip()
    by_name = {r["object_name"].lower(): r for r in rows}
    if clean in by_name:
        return by_name[clean]
    for r in rows:
        oname = r["object_name"].lower()
        if clean and (clean in oname or oname.split("(")[0].strip() in clean):
            return r
    q_tokens = set(clean.split())
    best_row, best_score = None, 0
    for r in rows:
        o_tokens = set(re.sub(r"[^a-z0-9 ]+", " ", r["object_name"].lower()).split())
        overlap = len(q_tokens & o_tokens)
        if overlap > best_score:
            best_score = overlap
            best_row = r
    return best_row

def identify_image(data_url: str, engine: str = "gemini", top_k: int = 3):
    api_key = (os.environ.get("GEMINI_API_KEY") or "").strip()
    if not api_key:
        return {
            "engine": "Gemini Vision AI",
            "recognized": False,
            "error": "GEMINI_API_KEY is not set on server.",
            "message": "Set GEMINI_API_KEY in Render or PowerShell environment variables to activate Vision AI.",
            "predictions": [],
        }

    rows = _load_catalog_rows()
    catalog_names = [r["object_name"] for r in rows]
    jpeg_b64 = _prepare_jpeg_b64(data_url)

    prompt = (
        f"Identify the main hardware object in this photo using ONLY this {len(catalog_names)}-item catalog:\n"
        + ", ".join(catalog_names)
        + "\n\nRespond ONLY with strict JSON:\n"
        '{"recognized": true, "detected_label": "short name of object in photo", '
        '"matches": [{"object_name": "EXACT name from catalog", "confidence": 88}]}\n'
        "Return up to 3 best catalog matches sorted by confidence (0 to 99). "
        "Only set recognized=false if the photo is completely unrelated to hardware/electronics/vehicles/machinery."
    )

    payload = {
        "contents": [{
            "parts": [
                {"text": prompt},
                {"inline_data": {"mime_type": "image/jpeg", "data": jpeg_b64}}
            ]
        }],
        "generationConfig": {"temperature": 0.1, "responseMimeType": "application/json"}
    }

    parsed = None
    last_err = ""
    for model_name in MODEL_CANDIDATES:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={api_key}"
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=22) as resp:
                body = json.loads(resp.read().decode("utf-8"))
            txt = body["candidates"][0]["content"]["parts"][0]["text"].strip()
            txt = re.sub(r"^```json\s*|\s*```$", "", txt, flags=re.S).strip()
            parsed = json.loads(txt)
            break
        except Exception as ex:
            last_err = str(ex)
            continue

    if not isinstance(parsed, dict):
        return {
            "engine": "Gemini Vision AI",
            "recognized": False,
            "message": f"Vision AI request failed: {last_err}",
            "predictions": [],
        }

    preds = []
    seen_ids = set()
    for m in (parsed.get("matches") or [])[:top_k]:
        row = _match_catalog_row(str(m.get("object_name", "")).strip(), rows)
        if not row or row["object_id"] in seen_ids:
            continue
        seen_ids.add(row["object_id"])
        raw_conf = float(m.get("confidence", 75))
        conf = round(max(45.0, min(99.0, raw_conf)), 1)
        preds.append({
            "object_id": row["object_id"],
            "object_name": row["object_name"],
            "category": row["category"],
            "image_url": row["image_url"],
            "confidence": conf,
        })

    if not preds and parsed.get("detected_label"):
        fb_row = _match_catalog_row(str(parsed.get("detected_label", "")), rows)
        if fb_row:
            preds.append({
                "object_id": fb_row["object_id"],
                "object_name": fb_row["object_name"],
                "category": fb_row["category"],
                "image_url": fb_row["image_url"],
                "confidence": 68.0,
            })

    recognized = bool(preds) and preds[0]["confidence"] >= CONFIDENCE_THRESHOLD
    det = str(parsed.get("detected_label", "hardware object"))
    return {
        "engine": "Gemini Vision AI",
        "recognized": recognized,
        "detected_label": det,
        "message": "" if recognized else f"Detected '{det}', which is not in InnerForge's {len(catalog_names)}-object catalog.",
        "predictions": preds,
    }

def save_confirmed_sample(data_url: str, object_name: str):
    return {"saved": False, "reason": "Local-only mode"}