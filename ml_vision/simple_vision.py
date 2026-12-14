import time
"""
InnerForge Pretrained ONNX MobileNetV2 Vision Engine (Runs on Laptop & Render 512 MB RAM).
Combines:
  1. EXIF-corrected aspect-preserving center crop (224x224)
  2. ImageNet-1000 semantic label mapping to all 48 InnerForge objects
  3. 1000-D neural logit embedding cosine similarity against curated catalog photos
  4. Confidence rejection threshold (< 38%) for non-catalog objects
"""
import os, re, io, json, base64, sqlite3
import numpy as np
from PIL import Image, ImageOps

Image.MAX_IMAGE_PIXELS = 12_000_000

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(ROOT_DIR, "python_service", "innerforge.db")
ONNX_PATH = os.path.join(ROOT_DIR, "ml_vision", "mobilenetv2.onnx")
LABELS_PATH = os.path.join(ROOT_DIR, "ml_vision", "imagenet_classes.txt")
CACHE_PATH = os.path.join(ROOT_DIR, "ml_vision", "onnx_catalog_cache.npz")

CONFIDENCE_THRESHOLD = 38.0  # Reject random non-catalog images below 38%

# Rich ImageNet-1000 keyword -> InnerForge canonical object_name mapping
SEMANTIC_MAP = {
    "Camera": ["reflex camera", "polaroid camera", "camera", "lens cap", "tripod"],
    "Computer": ["desktop computer", "monitor", "screen", "crt screen", "hard disc"],
    "Earbuds": ["earphone", "earbud", "headset"],
    "Headphone": ["headphone", "headset", "acoustic", "stethoscope"],
    "Keyboard": ["computer keyboard", "typewriter keyboard", "space bar"],
    "Laptop": ["laptop", "notebook"],
    "Mouse": ["mouse", "computer mouse"],
    "Projector": ["projector", "slide rule", "cinema"],
    "Smartphone": ["cellular telephone", "cellphone", "ipod", "hand-held computer", "pay-phone", "dial telephone"],
    "Watch": ["digital watch", "analog clock", "stopwatch", "wall clock", "watch"],
    "Smart TV": ["television", "monitor", "home theater", "screen"],
    "Microwave Oven": ["microwave", "toaster", "oven"],
    "Refrigerator": ["refrigerator", "icebox", "vending machine"],
    "Split Air Conditioner": ["air conditioner", "space heater", "radiator"],
    "Wi-Fi Router": ["modem", "router", "radio", "cassette player"],
    "Power Bank": ["ipod", "modem", "cassette", "hard disc", "lighter"],
    "Bluetooth Speaker": ["loudspeaker", "speaker", "radio", "tape player", "boombox"],
    "LED Bulb": ["spotlight", "lampshade", "table lamp", "torch", "light"],
    "Electric Kettle": ["coffeepot", "teapot", "pitcher", "water jug", "espresso"],
    "Washing Machine": ["washer", "washing machine", "dishwasher"],
    "Quadcopter Drone": ["drone", "dragonfly", "airship", "helicopter"],
    "3D Printer": ["printer", "photocopier", "sewing machine", "oscilloscope"],
    "Gaming Console": ["joystick", "modem", "cd player", "cassette player", "vcr"],
    "VR Headset": ["goggles", "ski mask", "gasmask", "sunglasses", "binoculars"],
    "Solar Panel": ["solar dish", "solar collector", "greenhouse", "window screen"],
    "Sports Car": ["sports car", "convertible", "coupe", "racer", "car wheel", "grille"],
    "Formula 1 Race Car": ["racer", "race car", "go-kart", "sports car"],
    "Electric Car": ["sedan", "cab", "beach wagon", "minivan", "limousine", "sports car"],
    "Superbike (Motorcycle)": ["moped", "motor scooter", "motorcycle", "crash helmet"],
    "Diesel Semi-Truck": ["trailer truck", "moving van", "garbage truck", "tow truck", "fire engine", "pickup"],
    "Car Disc Brake System": ["disk brake", "car wheel", "hubcap", "brake"],
    "Car Tire": ["car wheel", "tire", "wheel"],
    "V8 Engine": ["engine", "radiator", "carburetor", "chainsaw", "lawn mower"],
    "Internal Combustion Engine": ["engine", "lawn mower", "chainsaw", "tractor"],
    "Turbocharger": ["coil", "fan", "electric fan", "vacuum", "disk brake"],
    "Jet Engine (Turbofan)": ["electric fan", "turbine", "jet", "warplane", "airliner"],
    "Fighter Jet": ["warplane", "military plane", "wing", "projectile", "missile"],
    "Helicopter": ["helicopter", "warplane"],
    "Commercial Airliner": ["airliner", "wing", "warplane", "airship"],
    "Main Battle Tank": ["tank", "armored vehicle", "half track", "cannon", "amphibian"],
    "Military Radar System": ["radio telescope", "radar", "solar dish", "missile"],
    "Submarine": ["submarine", "aircraft carrier", "container ship", "warship", "speedboat"],
    "Industrial Robot Arm": ["crane", "forklift", "sewing machine", "robot"],
    "Wind Turbine": ["windmill", "pinwheel", "beacon"],
    "Hydraulic Excavator": ["tractor", "harvester", "bulldozer", "crane", "snowplow", "forklift"],
}

_SESSION = None
_IMAGENET_LABELS = None
_CATALOG_CACHE = None

def decode_base64_image(data_url: str) -> Image.Image:
    raw = data_url.split(",", 1)[1] if "," in data_url else data_url
    img_bytes = base64.b64decode(raw)
    img = Image.open(io.BytesIO(img_bytes))
    img = ImageOps.exif_transpose(img).convert("RGB")
    return img

def _center_crop_square(img: Image.Image) -> Image.Image:
    w, h = img.size
    side = min(w, h)
    left = (w - side) // 2
    top = (h - side) // 2
    return img.crop((left, top, left + side, top + side))

def _preprocess_onnx(img: Image.Image) -> np.ndarray:
    sq = _center_crop_square(img).resize((224, 224), Image.Resampling.BILINEAR)
    arr = np.asarray(sq, dtype=np.float32) / 255.0
    mean = np.array([0.485, 0.456, 0.406], dtype=np.float32)
    std = np.array([0.229, 0.224, 0.225], dtype=np.float32)
    arr = (arr - mean) / std
    return np.transpose(arr, (2, 0, 1))[None, ...].astype(np.float32)

def _load_onnx():
    global _SESSION, _IMAGENET_LABELS
    if _SESSION is not None:
        return _SESSION, _IMAGENET_LABELS
    if not os.path.exists(ONNX_PATH):
        return None, None
    try:
        import onnxruntime as ort
        opts = ort.SessionOptions()
        opts.intra_op_num_threads = 2
        _SESSION = ort.InferenceSession(ONNX_PATH, sess_options=opts, providers=["CPUExecutionProvider"])
        if os.path.exists(LABELS_PATH):
            txt = open(LABELS_PATH, "r", encoding="utf-8").read().strip()
            if txt.startswith("["):
                _IMAGENET_LABELS = json.loads(txt)
            else:
                _IMAGENET_LABELS = [ln.strip() for ln in txt.splitlines() if ln.strip()]
        else:
            _IMAGENET_LABELS = []
        return _SESSION, _IMAGENET_LABELS
    except Exception:
        return None, None

def _infer_logits(sess, img: Image.Image) -> np.ndarray:
    inp = sess.get_inputs()[0].name
    x = _preprocess_onnx(img)
    out = sess.run(None, {inp: x})[0][0].astype(np.float32)
    return out

def _softmax(logits: np.ndarray) -> np.ndarray:
    e = np.exp(logits - np.max(logits))
    return e / (np.sum(e) + 1e-8)

def _load_catalog_rows():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        "SELECT object_id, object_name, category, image_url FROM OBJECT_KNOWLEDGE ORDER BY object_id ASC"
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]

def _resolve_local_image(img_url: str):
    if not img_url:
        return None
    clean = img_url.lstrip("/").replace("/", os.sep)
    for base in (os.path.join(ROOT_DIR, "frontend"), ROOT_DIR):
        cand = os.path.join(base, clean)
        if os.path.exists(cand) and cand.lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
            return cand
    return None

def _get_catalog_embeddings(sess):
    global _CATALOG_CACHE
    if _CATALOG_CACHE is not None:
        return _CATALOG_CACHE
    rows = _load_catalog_rows()
    if os.path.exists(CACHE_PATH):
        try:
            d = np.load(CACHE_PATH, allow_pickle=True)
            if len(d["ids"]) == len(rows):
                _CATALOG_CACHE = (rows, d["vecs"])
                return _CATALOG_CACHE
        except Exception:
            pass
    vecs = []
    for r in rows:
        p = _resolve_local_image(r.get("image_url", ""))
        if p:
            try:
                im = Image.open(p).convert("RGB")
                lg = _infer_logits(sess, im)
                lg = lg / (np.linalg.norm(lg) + 1e-8)
                vecs.append(lg)
                continue
            except Exception:
                pass
        vecs.append(np.zeros((1000,), dtype=np.float32))
    mat = np.stack(vecs, axis=0)
    try:
        np.savez_compressed(CACHE_PATH, ids=np.array([r["object_id"] for r in rows]), vecs=mat)
    except Exception:
        pass
    _CATALOG_CACHE = (rows, mat)
    return _CATALOG_CACHE

def _fallback_feature(img: Image.Image) -> np.ndarray:
    sq = _center_crop_square(img).resize((96, 96), Image.Resampling.BILINEAR)
    arr = np.asarray(sq, dtype=np.float32) / 255.0
    rgb_h = np.concatenate([np.histogram(arr[:, :, c], bins=16, range=(0, 1))[0] for c in range(3)])
    hsv = np.asarray(sq.convert("HSV"), dtype=np.float32) / 255.0
    hsv_h = np.concatenate([np.histogram(hsv[:, :, c], bins=16, range=(0, 1))[0] for c in range(3)])
    gray = np.asarray(sq.convert("L").resize((8, 8)), dtype=np.float32).flatten() / 255.0
    gx = np.abs(np.diff(arr.mean(axis=2), axis=1)).mean(axis=0)[:8]
    gy = np.abs(np.diff(arr.mean(axis=2), axis=0)).mean(axis=1)[:8]
    vec = np.concatenate([rgb_h, hsv_h, gray, gx, gy]).astype(np.float32)
    return vec / (np.linalg.norm(vec) + 1e-8)

def _predict_fallback(img: Image.Image, top_k: int = 3):
    q = _fallback_feature(img)
    rows = _load_catalog_rows()
    scored = []
    for r in rows:
        p = _resolve_local_image(r.get("image_url", ""))
        if not p:
            continue
        try:
            ref = _fallback_feature(Image.open(p).convert("RGB"))
            sim = float(np.dot(q, ref))
            scored.append((sim, r))
        except Exception:
            pass
    scored.sort(key=lambda x: -x[0])
    preds = []
    for sim, r in scored[:top_k]:
        conf = round(max(0.0, min(99.0, sim * 100.0)), 1)
        preds.append({
            "object_id": r["object_id"],
            "object_name": r["object_name"],
            "category": r["category"],
            "image_url": r["image_url"],
            "confidence": conf,
        })
    ok = bool(preds and preds[0]["confidence"] >= CONFIDENCE_THRESHOLD)
    return {
        "engine": "Fallback Visual Matcher",
        "recognized": ok,
        "message": "" if ok else "Could not confidently match this photo to InnerForge's 48-object catalog. Try a clearer photo or search by name.",
        "predictions": preds,
    }

def identify_image(data_url: str, engine: str = "auto", top_k: int = 3):
    img = decode_base64_image(data_url)
    sess, labels = _load_onnx()
    if sess is None:
        return _predict_fallback(img, top_k=top_k)

    logits = _infer_logits(sess, img)
    probs = _softmax(logits)
    q_emb = logits / (np.linalg.norm(logits) + 1e-8)

    # Top-15 ImageNet predictions for semantic label matching
    top_in_idx = np.argsort(probs)[::-1][:15]
    top_in = [(labels[i].lower() if i < len(labels) else "", float(probs[i])) for i in top_in_idx]

    rows, mat = _get_catalog_embeddings(sess)
    emb_sims = mat @ q_emb  # cosine similarity (-1..1)

    scored = []
    for idx, r in enumerate(rows):
        name = r["object_name"]
        # Signal A: Direct semantic match from ImageNet-1000 top classes
        sem_score = 0.0
        kws = SEMANTIC_MAP.get(name, []) + [w.lower() for w in re.split(r"[\s()/]+", name) if len(w) > 3]
        for lbl, pr in top_in:
            if not lbl:
                continue
            for kw in kws:
                if kw in lbl:
                    sem_score = max(sem_score, pr)
                    break

        # Signal B: 1000-D neural embedding similarity against catalog reference photo
        esim = max(0.0, float(emb_sims[idx]))

        # Calibrated fusion (0..100%)
        if sem_score >= 0.08:
            conf = min(98.5, 42.0 + sem_score * 58.0 + esim * 22.0)
        else:
            conf = min(92.0, esim * 88.0 + sem_score * 45.0)
        scored.append((conf, r))

    scored.sort(key=lambda x: -x[0])
    preds = []
    for conf, r in scored[:top_k]:
        preds.append({
            "object_id": r["object_id"],
            "object_name": r["object_name"],
            "category": r["category"],
            "image_url": r["image_url"],
            "confidence": round(float(conf), 1),
        })

    recognized = bool(preds and preds[0]["confidence"] >= CONFIDENCE_THRESHOLD)
    detected_hint = top_in[0][0] if top_in else "object"
    msg = "" if recognized else (
        f"No confident match inside InnerForge's 48-object catalog (detected '{detected_hint}', "
        f"top match {preds[0]['confidence']}% < {int(CONFIDENCE_THRESHOLD)}%). Try a clearer photo or search by name."
    )
    return {
        "engine": "MobileNetV2 ONNX (Neural Vision)",
        "recognized": recognized,
        "detected_label": detected_hint,
        "message": msg,
        "predictions": preds,
    }

def save_confirmed_sample(data_url: str, object_name: str):
    """Save a developer-confirmed photo sample for local dataset expansion and reset ONNX cache."""
    global _CATALOG_CACHE
    slug = re.sub(r"[^a-z0-9]+", "_", str(object_name).lower()).strip("_") or "sample"
    ds_dir = os.path.join(ROOT_DIR, "ml_vision", "dataset", slug)
    os.makedirs(ds_dir, exist_ok=True)
    img = decode_base64_image(data_url)
    img.thumbnail((640, 640))
    fname = f"confirmed_{int(time.time() * 1000)}.jpg"
    out_p = os.path.join(ds_dir, fname)
    img.save(out_p, "JPEG", quality=90)
    _CATALOG_CACHE = None
    if os.path.exists(CACHE_PATH):
        try:
            os.remove(CACHE_PATH)
        except Exception:
            pass
    return {"saved": True, "path": out_p, "object_name": object_name}

# === GEMINI_VISION_PRIMARY_V14 ===
_orig_identify_onnx_v14 = identify_image

def _identify_with_gemini_vision(data_url: str, top_k: int = 3):
    """High-accuracy cloud vision using Gemini 2.5 Flash (free API key, 0 MB extra RAM on Render)."""
    api_key = (os.environ.get("GEMINI_API_KEY") or "").strip()
    if not api_key:
        return None
    import urllib.request
    rows = _load_catalog_rows()
    catalog_names = [r["object_name"] for r in rows]
    by_name = {r["object_name"].lower(): r for r in rows}

    raw_b64 = data_url.split(",", 1)[1] if "," in data_url else data_url
    mime = "image/jpeg"
    if data_url.startswith("data:image/png"):
        mime = "image/png"
    elif data_url.startswith("data:image/webp"):
        mime = "image/webp"

    prompt = (
        "You are an engineering object identifier for InnerForge. "
        "Identify the main hardware object in this image ONLY from this exact 48-object list:\n"
        + ", ".join(catalog_names)
        + "\nReturn ONLY strict JSON with keys: "
        '{"recognized": true/false, "detected_label": "what you actually see", '
        '"matches": [{"object_name": "exact name from list", "confidence": 0-100}]}. '
        "Give up to 3 best matches sorted by confidence. If the image is NOT one of the 48 hardware objects "
        "(e.g. a person, animal, food, text, random room), set recognized=false and confidence < 25."
    )
    payload = {
        "contents": [{
            "parts": [
                {"text": prompt},
                {"inline_data": {"mime_type": mime, "data": raw_b64}}
            ]
        }],
        "generationConfig": {"temperature": 0.1, "responseMimeType": "application/json"}
    }
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            body = json.loads(resp.read().decode("utf-8"))
        txt = body["candidates"][0]["content"]["parts"][0]["text"].strip()
        txt = re.sub(r"^```json\s*|\s*```$", "", txt, flags=re.S).strip()
        parsed = json.loads(txt)
        preds = []
        for m in (parsed.get("matches") or [])[:top_k]:
            nm = str(m.get("object_name", "")).strip()
            row = by_name.get(nm.lower())
            if not row:
                continue
            conf = round(max(0.0, min(99.5, float(m.get("confidence", 0)))), 1)
            preds.append({
                "object_id": row["object_id"],
                "object_name": row["object_name"],
                "category": row["category"],
                "image_url": row["image_url"],
                "confidence": conf,
            })
        recognized = bool(parsed.get("recognized")) and bool(preds) and preds[0]["confidence"] >= 45.0
        det = str(parsed.get("detected_label", "object"))
        msg = "" if recognized else f"Detected '{det}', which is not in InnerForge's 48-object engineering catalog."
        return {
            "engine": "Gemini 2.5 Flash Vision AI",
            "recognized": recognized,
            "detected_label": det,
            "message": msg,
            "predictions": preds,
        }
    except Exception:
        return None

def identify_image(data_url: str, engine: str = "auto", top_k: int = 3):
    gem = _identify_with_gemini_vision(data_url, top_k=top_k)
    if gem and gem.get("predictions"):
        return gem
    return _orig_identify_onnx_v14(data_url, engine=engine, top_k=top_k)