import os
import sys
import time
import socket
import signal
import subprocess
import webbrowser

ROOT = os.path.dirname(os.path.abspath(__file__))
JAVA_DIR = os.path.join(ROOT, "java_backend")
PY_APP = os.path.join(ROOT, "python_service", "app.py")
INIT_DB = os.path.join(ROOT, "database", "init_db.py")


def get_lan_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return None


def wait_for_port(port, timeout=8.0):
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=0.5):
                return True
        except OSError:
            time.sleep(0.25)
    return False


def ensure_flask():
    check = subprocess.run([sys.executable, "-c", "import flask"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if check.returncode != 0:
        print("Installing Flask...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "flask", "--quiet"])


def main():
    ensure_flask()
    subprocess.check_call([sys.executable, INIT_DB], cwd=ROOT)

    print("Compiling Java server...")
    compile_res = subprocess.run(["javac", "InnerForgeServer.java"], cwd=JAVA_DIR)
    if compile_res.returncode != 0:
        print("Java compile error. Fix InnerForgeServer.java and try again.")
        sys.exit(1)

    py_proc = subprocess.Popen([sys.executable, PY_APP], cwd=ROOT)
    if not wait_for_port(5000):
        print("Python service failed to start on port 5000.")
        py_proc.terminate()
        sys.exit(1)

    java_proc = subprocess.Popen(["java", "InnerForgeServer"], cwd=JAVA_DIR)
    wait_for_port(8080)

    lan_ip = get_lan_ip()
    print("\nInnerForge is running.")
    print("  Local: http://localhost:8080")
    if lan_ip:
        print(f"  Wi-Fi: http://{lan_ip}:8080")
    print("  Press Ctrl+C to stop both servers.\n")

    webbrowser.open("http://localhost:8080")

    def shutdown(*_):
        print("\nStopping InnerForge...")
        for p in (java_proc, py_proc):
            if p.poll() is None:
                p.terminate()
        sys.exit(0)

    signal.signal(signal.SIGINT, shutdown)
    signal.signal(signal.SIGTERM, shutdown)

    try:
        java_proc.wait()
    except KeyboardInterrupt:
        shutdown()
    finally:
        for p in (java_proc, py_proc):
            if p.poll() is None:
                p.terminate()


if __name__ == "__main__":
    main()