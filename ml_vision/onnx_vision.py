"""
Lightweight MobileNetV2 ONNX inference (~65 MB RAM, zero PyTorch required on Render).
"""
import os, json
import numpy as np

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ONNX_PATH = os.path.join(ROOT_DIR, "ml_vision", "innerforge_cnn.onnx")
LABELS_PATH = os.path.join(ROOT_DIR, "ml_vision", "onnx_labels.json")

_SESSION = None
_LABELS = None

def onnx_available() -> bool:
    if not (os.path.exists(ONNX_PATH) and os.path.exists(LABELS_PATH)):
        return False
    try:
        import onnxruntime  # noqa: F401
        return True
    except Exception:
        return False

def _load():
    global _SESSION, _LABELS
    if _SESSION is not None and _LABELS is not None:
        return _SESSION, _LABELS
    import onnxruntime as ort
    with open(LABELS_PATH, "r", encoding="utf-8") as f:
        _LABELS = json.load(f)
    _SESSION = ort.InferenceSession(ONNX_PATH, providers=["CPUExecutionProvider"])
    return _SESSION, _LABELS

def predict_onnx_if_available(pil_img, top_k: int = 3):
    if not onnx_available():
        return None
    sess, labels = _load()
    img = pil_img.convert("RGB").resize((224, 224))
    arr = np.asarray(img, dtype=np.float32) / 255.0
    mean = np.array([0.485, 0.456, 0.406], dtype=np.float32)
    std = np.array([0.229, 0.224, 0.225], dtype=np.float32)
    arr = (arr - mean) / std
    arr = np.transpose(arr, (2, 0, 1))[None, ...]  # (1, 3, 224, 224)
    inp_name = sess.get_inputs()[0].name
    logits = sess.run(None, {inp_name: arr})[0][0]
    exps = np.exp(logits - np.max(logits))
    probs = exps / np.sum(exps)
    idxs = np.argsort(probs)[::-1][:top_k]
    hits = []
    for i in idxs:
        item = labels[int(i)]
        if isinstance(item, dict):
            name = item.get("name") or item.get("object_name") or str(item)
            oid = item.get("object_id")
        else:
            name, oid = str(item), None
        hits.append({"object_name": name, "object_id": oid, "confidence": round(float(probs[int(i)]) * 100, 1)})
    return hits
