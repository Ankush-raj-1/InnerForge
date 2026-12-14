#!/usr/bin/env python3
"""InnerForge — Pure Python + Flask Launcher (Website Only)."""
import os, sys, webbrowser, threading, time

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "python_service"))

def _open_browser():
    time.sleep(1.4)
    try:
        webbrowser.open("http://127.0.0.1:5000")
    except Exception:
        pass

if __name__ == "__main__":
    os.environ.setdefault("INNERFORGE_LOCAL_DEV", "1")
    from python_service.app import app
    print("InnerForge Pure-Python Server running at http://127.0.0.1:5000")
    if os.environ.get("INNERFORGE_NO_BROWSER") != "1":
        threading.Thread(target=_open_browser, daemon=True).start()
    app.run(host="127.0.0.1", port=5000, debug=False, threaded=True)
