import os
import sys
import json
import time
import threading
from datetime import datetime

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

STATUS_PATH = os.path.join(ROOT_DIR, "ml_vision", "trainer_status.json")
_TRAIN_LOCK = threading.Lock()
_STARTED = False
_IS_TRAINING = False


def _save_status(state, note="", indexed=0, cnn_trained=False):
    data = {
        "state": state,
        "last_run": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "last_epoch_ts": time.time(),
        "indexed_images": indexed,
        "cnn_trained": cnn_trained,
        "note": note
    }
    try:
        with open(STATUS_PATH, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
    except Exception:
        pass


def get_trainer_status():
    if os.path.exists(STATUS_PATH):
        try:
            with open(STATUS_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
            data["is_training"] = _IS_TRAINING
            return data
        except Exception:
            pass
    return {"state": "idle", "last_run": "Never", "indexed_images": 0, "cnn_trained": False, "is_training": _IS_TRAINING}


def run_training_cycle(reason="scheduled"):
    global _IS_TRAINING
    if not _TRAIN_LOCK.acquire(blocking=False):
        return False
    _IS_TRAINING = True
    try:
        from ml_vision.download_dataset import run as sync_dataset
        from ml_vision.simple_vision import build_simple_index

        sync_dataset(per_object=3)
        indexed = build_simple_index()

        cnn_ok = False
        try:
            import torch  # noqa: F401
            from ml_vision.cnn_trainer import train_cnn
            train_cnn(epochs=3)
            cnn_ok = True
            note = f"Auto-trained Simple Vision ({indexed} imgs) + CNN ({reason})"
        except ImportError:
            note = f"Auto-trained Simple Vision ({indexed} imgs) ({reason})"

        _save_status("ready", note=note, indexed=indexed, cnn_trained=cnn_ok)
        return True
    except Exception as e:
        _save_status("error", note=str(e))
        return False
    finally:
        _IS_TRAINING = False
        _TRAIN_LOCK.release()


def trigger_background_retrain(reason="new_data"):
    t = threading.Thread(target=run_training_cycle, args=(reason,), daemon=True)
    t.start()


def _loop():
    time.sleep(12)  # Let server boot cleanly first
    while True:
        st = get_trainer_status()
        last_ts = float(st.get("last_epoch_ts", 0) or 0)
        if (time.time() - last_ts) >= 86400:  # Every 24 hours
            run_training_cycle(reason="daily_auto")
        time.sleep(3600)  # Re-check every hour


def start_auto_trainer():
    global _STARTED
    if _STARTED:
        return
    _STARTED = True
    t = threading.Thread(target=_loop, daemon=True)
    t.start()