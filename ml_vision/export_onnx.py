"""
Export local PyTorch MobileNetV2 (ml_vision/innerforge_cnn.pth) to compact ONNX
so Render's 512 MB cloud tier runs real deep-learning CNN inference without PyTorch.
Run locally: python ml_vision/export_onnx.py
"""
import os, json, sys
import torch
from torchvision import models

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PTH_PATH = os.path.join(ROOT_DIR, "ml_vision", "innerforge_cnn.pth")
ONNX_PATH = os.path.join(ROOT_DIR, "ml_vision", "innerforge_cnn.onnx")
LABELS_PATH = os.path.join(ROOT_DIR, "ml_vision", "onnx_labels.json")

if not os.path.exists(PTH_PATH):
    print("No trained PyTorch model found at ml_vision/innerforge_cnn.pth yet.")
    print("Train locally first with: python ml_vision/cnn_trainer.py")
    sys.exit(0)

ckpt = torch.load(PTH_PATH, map_location="cpu")
classes = ckpt.get("classes") or ckpt.get("class_names") or ckpt.get("labels")
state = ckpt.get("model_state_dict") or ckpt.get("state_dict") or ckpt
if not classes:
    print("Could not find class labels inside checkpoint.")
    sys.exit(1)

model = models.mobilenet_v2(weights=None)
model.classifier[1] = torch.nn.Linear(model.last_channel, len(classes))
model.load_state_dict(state, strict=False)
model.eval()

dummy = torch.randn(1, 3, 224, 224)
torch.onnx.export(
    model, dummy, ONNX_PATH,
    input_names=["input"], output_names=["logits"],
    opset_version=13, do_constant_folding=True
)
with open(LABELS_PATH, "w", encoding="utf-8") as f:
    json.dump(classes, f, indent=2)

mb = round(os.path.getsize(ONNX_PATH) / (1024 * 1024), 2)
print(f"Exported {ONNX_PATH} ({mb} MB) + {len(classes)} labels to {LABELS_PATH}")
