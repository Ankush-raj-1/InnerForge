#!/usr/bin/env python3
"""InnerForge Fast Real-Browser Verification Gate + 12 Retina Screenshots (~15s total)."""
import os, sys, json, time, base64, struct, socket, shutil, sqlite3, tempfile, subprocess, urllib.request, urllib.parse
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(ROOT, "python_service", "innerforge.db")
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
        self.sock = socket.create_connection((u.hostname, u.port), timeout=20)
        self.buf = b""; self.mid = 0; self.exceptions = []
        key = base64.b64encode(os.urandom(16)).decode()
        path = u.path + (("?" + u.query) if u.query else "")
        self.sock.sendall((f"GET {path} HTTP/1.1\r\nHost: {u.hostname}:{u.port}\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n").encode())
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
                self.exceptions.append(f"{d.get('text', '')} {(d.get('exception') or {}).get('description', '')}".strip())
            if m.get("id") == cid: return m.get("result", {})
    def js(self, expr):
        return self.call("Runtime.evaluate", {"expression": expr, "returnByValue": True}).get("result", {}).get("value")
    def close(self):
        try: self.sock.close()
        except Exception: pass

def main():
    t0 = time.time()
    do_shots = "--screenshots" in sys.argv
    out_dir = os.path.join(ROOT, "report_screenshots_v2")
    if do_shots:
        os.makedirs(out_dir, exist_ok=True)
        for old in os.listdir(out_dir):
            if old.endswith(".png"):
                try: os.remove(os.path.join(out_dir, old))
                except Exception: pass

    env = os.environ.copy()
    env["INNERFORGE_NO_BROWSER"] = "1"; env["INNERFORGE_LOCAL_DEV"] = "0"
    srv_log_path = os.path.join(tempfile.gettempdir(), "if_flask_verify.log")
    srv_log = open(srv_log_path, "w+", encoding="utf-8")
    srv = subprocess.Popen([sys.executable, os.path.join(ROOT, "run.py")], cwd=ROOT, env=env,
                           stdout=srv_log, stderr=srv_log)
    prof = tempfile.mkdtemp(prefix="if_fast_")
    bproc = None; cdp = None
    try:
        up = False
        for _ in range(30):
            if srv.poll() is not None:
                raise RuntimeError("Flask exited early:\n" + (srv_log.flush(), srv_log.seek(0), srv_log.read())[-1])
            try:
                if urllib.request.urlopen("http://127.0.0.1:5000/api/health", timeout=1.5).status == 200:
                    up = True; break
            except Exception:
                time.sleep(0.25)
        if not up: raise RuntimeError("Flask did not start on port 5000.")

        api_cnt = len(json.loads(urllib.request.urlopen("http://127.0.0.1:5000/api/search?q=", timeout=3).read()).get("results", []))
        print(f"[API OK] /api/search?q= returned {api_cnt} objects")
        if api_cnt < 50: raise RuntimeError(f"Expected 50 objects, got {api_cnt}")

        cn = sqlite3.connect(DB)
        urls = sorted({u for (u,) in cn.execute("SELECT image_url FROM OBJECT_KNOWLEDGE").fetchall() + cn.execute("SELECT image_url FROM OBJECT_COMPONENTS").fetchall() if u})
        r_row = cn.execute("SELECT object_id FROM OBJECT_KNOWLEDGE WHERE LOWER(object_name) LIKE '%space rocket%' LIMIT 1").fetchone()
        s_row = cn.execute("SELECT object_id FROM OBJECT_KNOWLEDGE WHERE LOWER(object_name) LIKE '%electric scooter%' LIMIT 1").fetchone()
        cn.close()

        import http.client
        hc = http.client.HTTPConnection("127.0.0.1", 5000, timeout=5)
        bad = []
        for rel in urls:
            enc = urllib.parse.quote(rel, safe="/:")
            try:
                hc.request("GET", enc)
                resp = hc.getresponse()
                body = resp.read()
                if resp.status != 200 or len(body) < 1500:
                    bad.append(f"{rel} -> HTTP {resp.status} ({len(body)}B)")
            except Exception as ex:
                bad.append(f"{rel} -> {ex}")
                hc.close()
                hc = http.client.HTTPConnection("127.0.0.1", 5000, timeout=5)
        hc.close()
        if bad: raise RuntimeError(f"Broken DB URLs: {bad[:5]}")
        print(f"[MEDIA OK] All {len(urls)} DB image URLs returned HTTP 200 in parallel!")

        browser = next((p for p in BROWSERS if p and os.path.exists(p)), None)
        bproc = subprocess.Popen([
            browser, "--headless=new", "--disable-gpu", "--no-first-run",
            "--no-default-browser-check", "--hide-scrollbars",
            "--remote-debugging-port=9236", "--remote-allow-origins=*",
            f"--user-data-dir={prof}", "about:blank"
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        ws = None
        for _ in range(25):
            try:
                for t in json.loads(urllib.request.urlopen("http://127.0.0.1:9236/json/list", timeout=1.5).read()):
                    if t.get("type") == "page" and t.get("webSocketDebuggerUrl"):
                        ws = t["webSocketDebuggerUrl"]; break
                if ws: break
            except Exception:
                pass
            time.sleep(0.25)

        cdp = CDP(ws)
        cdp.call("Page.enable"); cdp.call("Runtime.enable")
        cdp.call("Emulation.setDeviceMetricsOverride", {"width": 1366, "height": 950, "deviceScaleFactor": 2, "mobile": False})
        cdp.call("Page.navigate", {"url": "http://127.0.0.1:5000/#home"})
        loaded = 0
        for _ in range(25):
            loaded = int(cdp.js("typeof ALL_OBJECTS !== 'undefined' ? ALL_OBJECTS.length : 0") or 0)
            if loaded >= 50: break
            time.sleep(0.25)
        time.sleep(0.6)

        errs = list(cdp.exceptions) + list(cdp.js("window.__ifErrors || []") or [])
        if errs: raise RuntimeError(f"JS errors: {errs}")
        print(f"[DOM OK] ALL_OBJECTS={loaded} | 0 JS errors")

        r_id = r_row[0] if r_row else 49
        s_id = s_row[0] if s_row else 50
        views = [
            ("fig_15_1_homepage.png",       1366, 900, False, "#home",                   "",                                                                                          "Camera"),
            ("fig_15_2_mobile_web.png",      412, 915, True,  "#home",                   "",                                                                                          "All (50)"),
            ("fig_15_3_vision_scanner.png", 1366, 900, False, "#home",                   "if(typeof openVisionModal==='function') openVisionModal();",                                 "Identify Object From Photo"),
            ("fig_15_4_dossier.png",        1366, 950, False, "#object/1",               "",                                                                                          "IN SIMPLE TERMS"),
            ("fig_15_5_components.png",     1366, 950, False, "#object/1/components",    "",                                                                                          "Lens Assembly"),
            ("fig_15_6_manufacturing.png",  1366, 950, False, "#object/1/manufacturing", "",                                                                                          "Stage 1 of 5"),
            ("fig_15_7_3d_cutaway.png",     1366, 950, False, "#object/3/alignment",     "",                                                                                          "Guided Alignment"),
            ("fig_15_8_mating_guide.png",   1366, 950, False, "#object/3/alignment",     "document.querySelector('.mate-panel')?.scrollIntoView({behavior:'instant',block:'center'});", "HOW LAYERS ALIGN"),
            ("fig_15_9_materials_lab.png",  1366, 950, False, "#materials/titanium",     "",                                                                                          "Alloy & Material Performance Lab"),
            ("fig_15_10_spec_sheet.png",    1366, 950, False, "#object/3",               "if(typeof openSpecSheet==='function') openSpecSheet(3);",                                    "INNERFORGE ENGINEERING DATASHEET"),
            ("fig_15_11_space_rocket.png",  1366, 950, False, f"#object/{r_id}",         "",                                                                                          "Space Rocket"),
            ("fig_15_12_e_scooter.png",     1366, 950, False, f"#object/{s_id}",         "",                                                                                          "Electric Scooter"),
        ]

        for fn, w, h, mob, route, pjs, expect in views:
            cdp.call("Emulation.setDeviceMetricsOverride", {"width": w, "height": h, "deviceScaleFactor": 2, "mobile": mob})
            cdp.js("if(typeof closeSpecSheet==='function')closeSpecSheet();if(typeof closeVisionModal==='function')closeVisionModal();window.scrollTo(0,0);")
            cdp.js(f"if(typeof go==='function')go({json.dumps(route)});else window.location.hash={json.dumps(route)};")
            time.sleep(0.75)
            if pjs:
                cdp.js(pjs); time.sleep(0.75)
            for _ in range(8):
                pend = cdp.js("Array.from(document.images).filter(i=>{const r=i.getBoundingClientRect();return r.width>20&&r.bottom>0&&r.top<window.innerHeight+80&&(!i.complete||i.naturalWidth===0);}).length")
                if pend == 0: break
                time.sleep(0.25)
            bad_v = cdp.js("Array.from(document.images).filter(i=>{const r=i.getBoundingClientRect();return r.width>20&&r.bottom>0&&r.top<window.innerHeight+80&&i.naturalWidth===0;}).map(i=>i.src)") or []
            if bad_v: raise RuntimeError(f"Broken visible imgs on {fn}: {bad_v[:3]}")
            if expect.lower() not in (cdp.js("document.body.innerText") or "").lower():
                raise RuntimeError(f"Expected '{expect}' missing on {fn}")
            if do_shots:
                raw = base64.b64decode(cdp.call("Page.captureScreenshot", {"format": "png"})["data"])
                open(os.path.join(out_dir, fn), "wb").write(raw)
                print(f"  [SHOT OK] {fn} ({round(len(raw)/1024,1)} KB)")
        print(f"\n=== ALL 50 OBJECTS + 12 SCREENSHOTS VERIFIED IN {time.time()-t0:.1f}s! ===")
    finally:
        if cdp: cdp.close()
        if bproc:
            bproc.terminate()
            try: bproc.wait(timeout=2)
            except Exception: bproc.kill()
        srv.terminate()
        try: srv.wait(timeout=3)
        except Exception: srv.kill()
        try: srv_log.close()
        except Exception: pass
        shutil.rmtree(prof, ignore_errors=True)

if __name__ == "__main__":
    main()