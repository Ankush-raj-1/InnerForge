import os
import re
import json
import base64
import io
import sqlite3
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

    r_hist, _ = np.histogram(arr[:, :, 0], bins=16, range=(0.0, 1.0))
    g_hist, _ = np.histogram(arr[:, :, 1], bins=16, range=(0.0, 1.0))
    b_hist, _ = np.histogram(arr[:, :, 2], bins=16, range=(0.0, 1.0))

    hsv = np.asarray(rgb.convert("HSV"), dtype=np.float32) / 255.0
    h_hist, _ = np.histogram(hsv[:, :, 0], bins=16, range=(0.0, 1.0))
    s_hist, _ = np.histogram(hsv[:, :, 1], bins=16, range=(0.0, 1.0))
    v_hist, _ = np.histogram(hsv[:, :, 2], bins=16, range=(0.0, 1.0))

    gray_small = np.asarray(rgb.convert("L").resize((8, 8), Image.Resampling.BILINEAR), dtype=np.float32).flatten() / 255.0
    gray_small = gray_small - float(np.mean(gray_small))

    edges = np.asarray(rgb.convert("L").filter(ImageFilter.FIND_EDGES).resize((4, 4), Image.Resampling.BILINEAR), dtype=np.float32).flatten() / 255.0

    vec = np.concatenate([
        r_hist / (np.sum(r_hist) + 1e-6),
        g_hist / (np.sum(g_hist) + 1e-6),
        b_hist / (np.sum(b_hist) + 1e-6),
        h_hist / (np.sum(h_hist) + 1e-6) * 1.4,
        s_hist / (np.sum(s_hist) + 1e-6),
        v_hist / (np.sum(v_hist) + 1e-6),
        gray_small * 0.9,
        edges * 1.2
    ]).astype(np.float32)

    norm = float(np.linalg.norm(vec))
    if norm > 1e-6:
        vec = vec / norm
    return vec.tolist()


def load_objects_map():
    conn = sqlite3.connect(DB_PATH)
    rows = conn.execute("SELECT object_id, object_name, category, image_url FROM OBJECT_KNOWLEDGE").fetchall()
    conn.close()
    by_slug = {}
    for oid, name, cat, img_url in rows:
        by_slug[slugify(name)] = {
            "object_id": oid,
            "name": name,
            "category": cat,
            "image_url": img_url or ""
        }
    return by_slug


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
                fp = os.path.join(folder, fn)
                try:
                    with Image.open(fp) as im:
                        entries.append({"slug": slug, "name": meta["name"], "object_id": meta["object_id"], "vec": extract_features(im)})
                except Exception:
                    pass

    with open(INDEX_PATH, "w", encoding="utf-8") as f:
        json.dump({"count": len(entries), "entries": entries}, f)
    return len(entries)


def decode_base64_image(data_url: str) -> Image.Image:
    if "," in data_url:
        data_url = data_url.split(",", 1)[1]
    raw = base64.b64decode(data_url)
    return Image.open(io.BytesIO(raw)).convert("RGB")


def predict_simple(img: Image.Image, top_k=3):
    if not os.path.exists(INDEX_PATH):
        build_simple_index()
    with open(INDEX_PATH, "r", encoding="utf-8") as f:
        idx_data = json.load(f)

    entries = idx_data.get("entries", [])
    if not entries:
        return []

    q_vec = np.asarray(extract_features(img), dtype=np.float32)
    best_by_obj = {}

    for e in entries:
        e_vec = np.asarray(e["vec"], dtype=np.float32)
        sim = float(np.dot(q_vec, e_vec))
        oid = e["object_id"]
        if oid not in best_by_obj or sim > best_by_obj[oid]["score"]:
            best_by_obj[oid] = {"object_id": oid, "name": e["name"], "slug": e["slug"], "score": sim}

    ranked = sorted(best_by_obj.values(), key=lambda x: x["score"], reverse=True)[:top_k]
    return [
        {
            "object_id": r["object_id"],
            "name": r["name"],
            "confidence": max(12, min(98, int(round(((r["score"] + 0.15) / 1.15) * 100))))
        }
        for r in ranked
    ]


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
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
            transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
        ])
        x = tf(img).unsqueeze(0)
        with torch.no_grad():
            probs = torch.softmax(model(x)[0], dim=0)
            vals, idxs = torch.topk(probs, min(top_k, len(class_map)))

        return [
            {
                "object_id": class_map[i]["object_id"],
                "name": class_map[i]["name"],
                "confidence": max(1, min(99, int(round(v * 100))))
            }
            for v, i in zip(vals.tolist(), idxs.tolist())
        ]
    except Exception:
        return None


def identify_image(data_url: str, engine: str = "auto"):
    img = decode_base64_image(data_url)
    if engine in ("auto", "cnn"):
        cnn_hits = predict_cnn_if_available(img, top_k=3)
        if cnn_hits:
            return {"engine": "CNN (MobileNetV2)", "predictions": cnn_hits}
    return {"engine": "Simple Vision Engine", "predictions": predict_simple(img, top_k=3)}


def save_confirmed_sample(data_url: str, object_name: str):
    slug = slugify(object_name)
    folder = os.path.join(DATASET_DIR, slug)
    os.makedirs(folder, exist_ok=True)
    img = decode_base64_image(data_url)
    existing = len([f for f in os.listdir(folder) if f.endswith(".jpg")])
    out_file = os.path.join(folder, f"dev_{existing + 1}.jpg")
    img.resize((384, 384), Image.Resampling.LANCZOS).save(out_file, "JPEG", quality=88)
    build_simple_index()
    return out_file