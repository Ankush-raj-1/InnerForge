import os
import sys
import json
import sqlite3
from datetime import datetime

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from ml_vision.download_dataset import run as sync_dataset
from ml_vision.simple_vision import slugify, build_simple_index, DATASET_DIR, DB_PATH

LOG_PATH = os.path.join(ROOT_DIR, "ml_vision", "training.log")
MODEL_PATH = os.path.join(ROOT_DIR, "ml_vision", "innerforge_cnn.pth")
CLS_PATH = os.path.join(ROOT_DIR, "ml_vision", "cnn_classes.json")


def log_msg(msg):
    line = f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {msg}"
    print(line)
    with open(LOG_PATH, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def train_cnn(epochs=4):
    log_msg("Starting daily InnerForge Vision sync & training...")
    sync_dataset(per_object=4)
    indexed = build_simple_index()
    log_msg(f"Simple Vision Engine refreshed ({indexed} indexed images).")

    try:
        import torch
        from torch import nn, optim
        from torch.utils.data import DataLoader
        from torchvision import datasets, models, transforms
    except ImportError:
        log_msg("PyTorch not installed locally yet — Simple Vision Engine is active. Install CPU PyTorch to enable CNN training.")
        return

    tf = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.RandomHorizontalFlip(),
        transforms.RandomRotation(12),
        transforms.ColorJitter(brightness=0.2, contrast=0.2),
        transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
    ])

    ds = datasets.ImageFolder(DATASET_DIR, transform=tf)
    if len(ds) < 10 or len(ds.classes) < 2:
        log_msg("Not enough images in ml_vision/dataset to train CNN yet.")
        return

    conn = sqlite3.connect(DB_PATH)
    db_rows = conn.execute("SELECT object_id, object_name FROM OBJECT_KNOWLEDGE").fetchall()
    conn.close()
    slug_to_db = {slugify(name): {"object_id": oid, "name": name, "slug": slugify(name)} for oid, name in db_rows}

    class_map = [
        slug_to_db.get(cls_slug, {"object_id": 0, "name": cls_slug.replace("_", " ").title(), "slug": cls_slug})
        for cls_slug in ds.classes
    ]

    loader = DataLoader(ds, batch_size=16, shuffle=True)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    model = models.mobilenet_v2(weights=models.MobileNet_V2_Weights.DEFAULT)
    for param in model.features.parameters():
        param.requires_grad = False
    model.classifier[1] = nn.Linear(model.last_channel, len(ds.classes))
    model = model.to(device)

    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.classifier.parameters(), lr=0.0025)

    for epoch in range(1, epochs + 1):
        model.train()
        correct = 0
        total = 0
        for imgs, labels in loader:
            imgs, labels = imgs.to(device), labels.to(device)
            optimizer.zero_grad()
            out = model(imgs)
            loss = criterion(out, labels)
            loss.backward()
            optimizer.step()
            correct += (out.argmax(dim=1) == labels).sum().item()
            total += labels.size(0)
        acc = round((correct / max(total, 1)) * 100, 1)
        log_msg(f"CNN Epoch {epoch}/{epochs} - Train Accuracy: {acc}% ({total} images)")

    torch.save(model.state_dict(), MODEL_PATH)
    with open(CLS_PATH, "w", encoding="utf-8") as f:
        json.dump(class_map, f, indent=2)
    log_msg(f"Saved trained CNN model to {MODEL_PATH} ({len(class_map)} classes).")


if __name__ == "__main__":
    train_cnn(epochs=4)