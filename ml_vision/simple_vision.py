import os, re, json, base64, io, sqlite3
import numpy as np
from PIL import Image, ImageFilter

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DATASET_DIR = os.path.join(ROOT_DIR, "ml_vision", "dataset")
INDEX_PATH = os.path.join(ROOT_DIR, "ml_vision", "simple_index.json")
DB_PATH = os.path.join(ROOT_DIR, "python_service", "innerforge.db")

def slugify(text):
    return re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")[:60]

def extract_features(img: Image.Image):
    rgb = img.convert("RGB").resize((128, 128), Image.Resampling.BILINEAR)
    arr = np.asarray(rgb, dtype=np.float32) / 255.0
    r_h, _ = np.histogram(arr[:, :, 0], bins=16, range=(0.0, 1.0))
    g_h, _ = np.histogram(arr[:, :, 1], bins=16, range=(0.0, 1.0))
    b_h, _ = np.histogram(arr[:, :, 2], bins=16, range=(0.0, 1.0))
    hsv = np.asarray(rgb.convert("HSV"), dtype=np.float32) / 255.0
    h_h, _ = np.histogram(hsv[:, :, 0], bins=16, range=(0.0, 1.0))
    s_h, _ = np.histogram(hsv[:, :, 1], bins=16, range=(0.0, 1.0))
    v_h, _ = np.histogram(hsv[:, :, 2], bins=16, range=(0.0, 1.0))
    gray = np.asarray(rgb.convert("L").resize((8, 8), Image.Resampling.BILINEAR), dtype=np.float32).flatten() / 255.0
    gray = gray - float(np.mean(gray))
    edges = np.asarray(rgb.convert("L").filter(ImageFilter.FIND_EDGES).resize((4, 4), Image.Resampling.BILINEAR), dtype=np.float32).flatten() / 255.0
    vec = np.concatenate([
        r_h / (np.sum(r_h) + 1e-6), g_h / (np.sum(g_h) + 1e-6), b_h / (np.sum(b_h) + 1e-6),
        h_h / (np.sum(h_h) + 1e-6) * 1.4, s_h / (np.sum(s_h) + 1e-6), v_h / (np.sum(v_h) + 1e-6),
        gray * 0.9, edges * 1.2
    ]).astype(np.float32)
    n = float(np.linalg.norm(vec))
    return (vec / n if n > 1e-6 else vec).tolist()

def load_objects_map():
    conn = sqlite3.connect(DB_PATH)
    rows = conn.execute("SELECT object_id, object_name, category, image_url FROM OBJECT_KNOWLEDGE").fetchall()
    conn.close()
    return {slugify(n): {"object_id": oid, "name": n, "category": c, "image_url": img or ""} for oid, n, c, img in rows}

def build_simple_index():
    os.makedirs(DATASET_DIR, exist_ok=True)
    obj_map = load_objects_map()
    entries = []
    for slug, meta in obj_map.items():
        img_rel = meta["image_url"].lstrip("/")
        if img_rel:
            p = os.path.join(ROOT_DIR, "frontend", img_rel)
            if os.path.exists(p):
                try:
                    with Image.open(p) as im:
                        entries.append({"slug": slug, "name": meta["name"], "object_id": meta["object_id"], "vec": extract_features(im)})
                except Exception:
                    pass
        folder = os.path.join(DATASET_DIR, slug)
        if os.path.isdir(folder):
            for fn in os.listdir(folder)[:12]:
                if not fn.lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
                    continue
                try:
                    with Image.open(os.path.join(folder, fn)) as im:
                        entries.append({"slug": slug, "name": meta["name"], "object_id": meta["object_id"], "vec": extract_features(im)})
                except Exception:
                    pass
    with open(INDEX_PATH, "w", encoding="utf-8") as f:
        json.dump({"count": len(entries), "entries": entries}, f)
    return len(entries)

def decode_base64_image(data_url: str) -> Image.Image:
    if "," in data_url:
        data_url = data_url.split(",", 1)[1]
    return Image.open(io.BytesIO(base64.b64decode(data_url))).convert("RGB")

def predict_simple(img: Image.Image, top_k=3):
    if not os.path.exists(INDEX_PATH):
        build_simple_index()
    with open(INDEX_PATH, "r", encoding="utf-8") as f:
        entries = json.load(f).get("entries", [])
    if not entries:
        return []
    q_vec = np.asarray(extract_features(img), dtype=np.float32)
    best = {}
    for e in entries:
        sim = float(np.dot(q_vec, np.asarray(e["vec"], dtype=np.float32)))
        oid = e["object_id"]
        if oid not in best or sim > best[oid]["score"]:
            best[oid] = {"object_id": oid, "name": e["name"], "score": sim}
    ranked = sorted(best.values(), key=lambda x: x["score"], reverse=True)[:top_k]
    return [{"object_id": r["object_id"], "name": r["name"], "confidence": max(12, min(98, int(round(((r["score"] + 0.15) / 1.15) * 100))))} for r in ranked]

def predict_cnn_if_available(img: Image.Image, top_k=3):
    model_path = os.path.join(ROOT_DIR, "ml_vision", "innerforge_cnn.pth")
    cls_path = os.path.join(ROOT_DIR, "ml_vision", "cnn_classes.json")
    if not (os.path.exists(model_path) and os.path.exists(cls_path)):
        return None
    try:
        import torch
        from torchvision import models, transforms
        with open(cls_path, "r", encoding="utf-8") as f:
            class_map = json.load(f)
        model = models.mobilenet_v2(weights=None)
        model.classifier[1] = torch.nn.Linear(model.last_channel, len(class_map))
        model.load_state_dict(torch.load(model_path, map_location="cpu"))
        model.eval()
        tf = transforms.Compose([
            transforms.Resize((224, 224)), transforms.ToTensor(),
            transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
        ])
        with torch.no_grad():
            probs = torch.softmax(model(tf(img).unsqueeze(0))[0], dim=0)
            vals, idxs = torch.topk(probs, min(top_k, len(class_map)))
        return [{"object_id": class_map[i]["object_id"], "name": class_map[i]["name"], "confidence": max(1, min(99, int(round(v * 100))))} for v, i in zip(vals.tolist(), idxs.tolist())]
    except Exception:
        return None

def identify_image(data_url: str, engine: str = "auto"):
    img = decode_base64_image(data_url)
    if True:
        cnn_hits = predict_cnn_if_available(img, top_k=3)
        if cnn_hits:
            return {"engine": "CNN (MobileNetV2)", "predictions": cnn_hits}
    return {"engine": "Simple Vision Engine", "predictions": predict_simple(img, top_k=3)}

def save_confirmed_sample(data_url: str, object_name: str):
    folder = os.path.join(DATASET_DIR, slugify(object_name))
    os.makedirs(folder, exist_ok=True)
    img = decode_base64_image(data_url)
    cnt = len([f for f in os.listdir(folder) if f.endswith(".jpg")])
    out_file = os.path.join(folder, f"dev_{cnt + 1}.jpg")
    img.resize((384, 384), Image.Resampling.LANCZOS).save(out_file, "JPEG", quality=88)
    build_simple_index()
    return out_file

# === INNERFORGE_ONNX_CASCADE ===
_orig_identify_image_v1 = identify_image

def identify_image(data_url: str, engine: str = "auto"):
    try:
        res = _orig_identify_image_v1(data_url, engine=engine)
        if isinstance(res, dict) and "CNN" in str(res.get("engine", "")):
            return res
        from ml_vision.onnx_vision import predict_onnx_if_available
        img = decode_base64_image(data_url)
        onnx_hits = predict_onnx_if_available(img, top_k=3)
        if onnx_hits:
            return {"engine": "CNN (MobileNetV2 ONNX)", "predictions": onnx_hits}
        return res
    except Exception:
        return _orig_identify_image_v1(data_url, engine=engine)
