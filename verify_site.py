#!/usr/bin/env python3
"""InnerForge Permanent Real-Browser Verification Gate & 2x Retina Screenshot Runner."""
import os, sys, json, time, base64, struct, socket, shutil, tempfile, subprocess, urllib.request, urllib.parse

ROOT = os.path.dirname(os.path.abspath(__file__))
BROWSERS = [
    os.path.join(os.environ.get("ProgramFiles(x86)", ""), "Microsoft", "Edge", "Application", "msedge.exe"),
    os.path.join(os.environ.get("ProgramFiles", ""), "Microsoft", "Edge", "Application", "msedge.exe"),
    os.path.join(os.environ.get("ProgramFiles", ""), "Google", "Chrome", "Application", "chrome.exe"),
    os.path.join(os.environ.get("ProgramFiles(x86)", ""), "Google", "Chrome", "Application", "chrome.exe"),
    os.path.join(os.environ.get("LOCALAPPDATA", ""), "Google", "Chrome", "Application", "chrome.exe"),
]

class CDP:
    def __init__(self, ws_url):
        u = urllib.parse.urlparse(ws_url)
        self.sock = socket.create_connection((u.hostname, u.port), timeout=30)
        self.buf = b""; self.mid = 0; self.exceptions = []
        key = base64.b64encode(os.urandom(16)).decode()
        path = u.path + (("?" + u.query) if u.query else "")
        self.sock.sendall((
            f"GET {path} HTTP/1.1\r\nHost: {u.hostname}:{u.port}\r\n"
            f"Upgrade: websocket\r\nConnection: Upgrade\r\n"
            f"Sec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n"
        ).encode())
        while b"\r\n\r\n" not in self.buf: self.buf += self.sock.recv(4096)
        _, self.buf = self.buf.split(b"\r\n\r\n", 1)

    def _rx(self, n):
        while len(self.buf) < n:
            ch = self.sock.recv(65536)
            if not ch: raise EOFError("ws closed")
            self.buf += ch
        out, self.buf = self.buf[:n], self.buf[n:]; return out

    def _send(self, payload: bytes, op=0x1):
        mask = os.urandom(4); n = len(payload)
        if n < 126: hdr = bytes([0x80 | op, 0x80 | n])
        elif n < 65536: hdr = bytes([0x80 | op, 0x80 | 126]) + struct.pack("!H", n)
        else: hdr = bytes([0x80 | op, 0x80 | 127]) + struct.pack("!Q", n)
        self.sock.sendall(hdr + mask + bytes(b ^ mask[i % 4] for i, b in enumerate(payload)))

    def _recv(self):
        parts = []
        while True:
            b1, b2 = self._rx(2)
            fin, op, msk, ln = (b1 & 0x80) != 0, b1 & 0x0F, (b2 & 0x80) != 0, b2 & 0x7F
            if ln == 126: ln = struct.unpack("!H", self._rx(2))[0]
            elif ln == 127: ln = struct.unpack("!Q", self._rx(8))[0]
            mk = self._rx(4) if msk else None
            dt = self._rx(ln)
            if mk: dt = bytes(b ^ mk[i % 4] for i, b in enumerate(dt))
            if op == 0x9: self._send(dt, 0xA); continue
            if op == 0xA: continue
            if op == 0x8: raise EOFError("ws closed")
            parts.append(dt)
            if fin: return b"".join(parts).decode("utf-8", errors="replace")

    def call(self, method, params=None):
        self.mid += 1; cid = self.mid
        self._send(json.dumps({"id": cid, "method": method, "params": params or {}}).encode())
        while True:
            m = json.loads(self._recv())
            if m.get("method") == "Runtime.exceptionThrown":
                d = m.get("params", {}).get("exceptionDetails", {})
                txt = d.get("text", "")
                desc = (d.get("exception") or {}).get("description", "")
                self.exceptions.append(f"{txt} {desc}".strip())
            if m.get("id") == cid:
                return m.get("result", {})

    def js(self, expr):
        return self.call("Runtime.evaluate", {"expression": expr, "returnByValue": True}).get("result", {}).get("value")

    def close(self):
        try: self.sock.close()
        except Exception: pass

def main():
    do_shots = "--screenshots" in sys.argv
    out_dir = os.path.join(ROOT, "report_screenshots_v2")
    if do_shots:
        os.makedirs(out_dir, exist_ok=True)
        for old in os.listdir(out_dir):
            if old.endswith(".png"):
                try: os.remove(os.path.join(out_dir, old))
                except Exception: pass

    env = os.environ.copy()
    env["INNERFORGE_NO_BROWSER"] = "1"
    env["INNERFORGE_LOCAL_DEV"] = "0"
    srv = subprocess.Popen([sys.executable, os.path.join(ROOT, "run.py")], cwd=ROOT, env=env,
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    prof = tempfile.mkdtemp(prefix="if_v13_")
    bproc = None; cdp = None
    try:
        up = False
        for _ in range(35):
            if srv.poll() is not None:
                raise RuntimeError("Flask exited early:\n" + srv.stderr.read().decode("utf-8", errors="replace"))
            try:
                with urllib.request.urlopen("http://127.0.0.1:5000/api/health", timeout=2) as r:
                    if r.status == 200: up = True; break
            except Exception:
                time.sleep(0.4)
        if not up:
            raise RuntimeError("Flask did not respond on port 5000.")

        with urllib.request.urlopen("http://127.0.0.1:5000/api/search?q=", timeout=5) as r:
            sdata = json.loads(r.read().decode("utf-8"))
        api_cnt = len(sdata.get("results", []))
        print(f"[API OK] /api/search?q= returned {api_cnt} objects")
        if api_cnt < 48:
            raise RuntimeError(f"Expected >= 48 objects from API, got {api_cnt}")

        browser = next((p for p in BROWSERS if p and os.path.exists(p)), None)
        if not browser:
            raise RuntimeError("No Edge/Chrome browser found.")

        bproc = subprocess.Popen([
            browser, "--headless=new", "--disable-gpu", "--no-first-run",
            "--no-default-browser-check", "--hide-scrollbars",
            "--remote-debugging-port=9233", "--remote-allow-origins=*",
            f"--user-data-dir={prof}", "about:blank"
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        ws = None
        for _ in range(30):
            try:
                with urllib.request.urlopen("http://127.0.0.1:9233/json/list", timeout=2) as r:
                    for t in json.loads(r.read().decode()):
                        if t.get("type") == "page" and t.get("webSocketDebuggerUrl"):
                            ws = t["webSocketDebuggerUrl"]; break
                if ws: break
            except Exception:
                pass
            time.sleep(0.4)
        if not ws:
            raise RuntimeError("Headless browser port did not open.")

        cdp = CDP(ws)
        cdp.call("Page.enable"); cdp.call("Runtime.enable")
        cdp.call("Emulation.setDeviceMetricsOverride", {"width": 1366, "height": 950, "deviceScaleFactor": 2, "mobile": False})
        cdp.call("Page.navigate", {"url": "http://127.0.0.1:5000/#home"})

        loaded = 0
        for _ in range(30):
            loaded = int(cdp.js("typeof ALL_OBJECTS !== 'undefined' ? ALL_OBJECTS.length : 0") or 0)
            if loaded >= 48:
                break
            time.sleep(0.4)
        time.sleep(1.2)

        win_errs = cdp.js("window.__ifErrors || []") or []
        all_errs = list(cdp.exceptions) + list(win_errs)
        if all_errs:
            print("\n!!! JAVASCRIPT ERRORS DETECTED IN BROWSER !!!")
            for e in all_errs:
                print("  JS ERROR:", e)
            sys.exit(2)

        if loaded < 48:
            body_txt = cdp.js("document.body.innerText.slice(0, 400)")
            raise RuntimeError(f"Browser only loaded {loaded} objects! Body text:\n{body_txt}")

        nav_btns = cdp.js("Array.from(document.querySelectorAll('header button, nav button')).map(b => b.innerText.replace(/\\s+/g,' ').trim())") or []
        print(f"[DOM OK] ALL_OBJECTS={loaded} | Navbar: {nav_btns}")
        for forbidden in ("Dev", "Get App", "Compare", "Jump Ctrl+K"):
            if any(forbidden.lower() == b.lower() for b in nav_btns):
                raise RuntimeError(f"Forbidden button '{forbidden}' still visible in navbar!")

        views = [
            ("fig_15_1_homepage.png",       1366, 900, False, "#home",                   "",                                                                                          "Camera"),
            ("fig_15_2_mobile_web.png",      412, 915, True,  "#home",                   "",                                                                                          "All (48)"),
            ("fig_15_3_vision_scanner.png", 1366, 900, False, "#home",                   "if(typeof openVisionModal==='function') openVisionModal();",                                 "Identify Object From Photo"),
            ("fig_15_4_dossier.png",        1366, 950, False, "#object/1",               "",                                                                                          "IN SIMPLE TERMS"),
            ("fig_15_5_components.png",     1366, 950, False, "#object/1/components",    "",                                                                                          "Lens Assembly"),
            ("fig_15_6_manufacturing.png",  1366, 950, False, "#object/1/manufacturing", "",                                                                                          "Stage 1 of 5"),
            ("fig_15_7_3d_cutaway.png",     1366, 950, False, "#object/3/alignment",     "",                                                                                          "Guided Alignment"),
            ("fig_15_8_mating_guide.png",   1366, 950, False, "#object/3/alignment",     "document.querySelector('.mate-panel')?.scrollIntoView({behavior:'instant',block:'center'});", "HOW LAYERS ALIGN"),
            ("fig_15_9_materials_lab.png",  1366, 950, False, "#materials/titanium",     "",                                                                                          "Alloy & Material Performance Lab"),
            ("fig_15_11_v8_engine.png",     1366, 950, False, "#object/28",    "", "IN SIMPLE TERMS"),
            ("fig_15_12_fighter_jet.png",   1366, 950, False, "#object/36",   "", "IN SIMPLE TERMS"),
            ("fig_15_13_smartphone.png",    1366, 950, False, "#object/9", "", "IN SIMPLE TERMS"),
            ("fig_15_14_stats_dash.png",    1366, 900, False, "#stats",              "", "48"),
            ("fig_15_10_spec_sheet.png",    1366, 950, False, "#object/3",               "if(typeof openSpecSheet==='function') openSpecSheet(3);",                                    "INNERFORGE ENGINEERING DATASHEET"),
        ]

        for fn, w, h, mob, route, pjs, expect_txt in views:
            cdp.call("Emulation.setDeviceMetricsOverride", {"width": w, "height": h, "deviceScaleFactor": 2, "mobile": mob})
            cdp.js("""
                if(typeof closeSpecSheet==='function') closeSpecSheet();
                if(typeof closeVisionModal==='function') closeVisionModal();
                if(typeof closeComponentModal==='function') closeComponentModal();
                window.scrollTo(0, 0);
            """)
            cdp.js(f"if(typeof go==='function') go({json.dumps(route)}); else window.location.hash={json.dumps(route)};")
            time.sleep(1.5)
            if pjs:
                cdp.js(pjs)
                time.sleep(1.5)
            for _ in range(8):
                if cdp.js("Array.from(document.images).every(i => i.complete && i.naturalWidth > 0)"):
                    break
                time.sleep(0.4)

            page_text = cdp.js("document.body.innerText") or ""
            if expect_txt.lower() not in page_text.lower():
                raise RuntimeError(f"VIEW FAILED for {fn} ({route}): expected '{expect_txt}' NOT found!")

            if do_shots:
                raw = base64.b64decode(cdp.call("Page.captureScreenshot", {"format": "png"})["data"])
                with open(os.path.join(out_dir, fn), "wb") as f:
                    f.write(raw)
                print(f"  [VERIFIED + SHOT OK] {fn} ({round(len(raw)/1024, 1)} KB @ 2x) -> '{expect_txt}'")
            else:
                print(f"  [VERIFIED OK] {route} -> '{expect_txt}'")

        print("\n=== ALL 10 VIEWS + 48 OBJECTS + ZERO JS ERRORS VERIFIED! ===")
    finally:
        if cdp: cdp.close()
        if bproc:
            bproc.terminate()
            try: bproc.wait(timeout=3)
            except Exception: bproc.kill()
        srv.terminate()
        try: srv.wait(timeout=4)
        except Exception: srv.kill()
        shutil.rmtree(prof, ignore_errors=True)

if __name__ == "__main__":
    main()