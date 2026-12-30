import os
import sys
import json
import sqlite3
from datetime import datetime
from flask import Flask, request, jsonify, send_from_directory

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
FRONTEND_DIR = os.path.join(ROOT_DIR, "frontend")
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from database.init_db import init_db, DB_PATH
from models.km import clean_query, match_object
from ml_vision.simple_vision import identify_image, save_confirmed_sample

app = Flask(__name__, static_folder=FRONTEND_DIR, static_url_path="")


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def ensure_tables():
    if not os.path.exists(DB_PATH):
        init_db()
    conn = get_conn()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS USER_FEEDBACK (
            feedback_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_name TEXT DEFAULT 'Anonymous',
            rating INTEGER DEFAULT 5,
            category TEXT DEFAULT 'General',
            object_name TEXT DEFAULT '',
            message TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


ensure_tables()


# === INNERFORGE_LOCAL_DEV_ONLY ===
def is_dev_request():
    """Web Dev Mode is permanently disabled. Database edits run only on local dev machine."""
    if os.environ.get("RENDER") or os.environ.get("RENDER_SERVICE_ID"):
        return False
    if os.environ.get("INNERFORGE_LOCAL_DEV", "0") != "1":
        return False
    if request.headers.get("X-Forwarded-For"):
        return False
    return request.remote_addr in ("127.0.0.1", "::1", "localhost")


def safe_json(raw, default):
    if not raw:
        return default
    try:
        return json.loads(raw)
    except Exception:
        return default


def fetch_all_objects():
    conn = get_conn()
    rows = conn.execute("SELECT * FROM OBJECT_KNOWLEDGE ORDER BY object_id ASC").fetchall()
    results = []
    for r in rows:
        rd = dict(r)
        comps = conn.execute(
            "SELECT * FROM OBJECT_COMPONENTS WHERE object_id = ? ORDER BY component_id ASC",
            (rd["object_id"],)
        ).fetchall()

        materials_list = []
        comp_img_map = {}
        for c_row in comps:
            cd = dict(c_row)
            c_img = cd.get("image_url", "") or ""
            comp_img_map[cd["component_name"].lower()] = c_img
            materials_list.append({
                "name": cd["material"],
                "role": cd["component_name"],
                "property": cd["function"],
                "image_url": c_img
            })

        alignment = safe_json(rd.get("alignment_order"), [])
        for idx, step in enumerate(alignment):
            layer_low = step.get("layer", "").lower()
            step["image_url"] = comp_img_map.get(layer_low) or (
                materials_list[idx]["image_url"] if idx < len(materials_list) else ""
            )

        results.append({
            "object_id": rd["object_id"],
            "name": rd["object_name"],
            "object_name": rd["object_name"],
            "category": rd["category"],
            "image_url": rd.get("image_url", "") or "",
            "summary": rd["structure_info"],
            "materials_text": rd["materials"],
            "manufacturing_steps": rd["manufacturing_steps"],
            "engineering_specs": safe_json(rd.get("engineering_specs"), {}),
            "detailed_manufacturing": safe_json(rd.get("detailed_manufacturing"), []),
            "materials": materials_list,
            "components": [dict(c_row) for c_row in comps],
            "alignment_order": alignment
        })
    conn.close()
    return results


def log_search(search_text, matched_item):
    conn = get_conn()
    obj_id = matched_item["object_id"] if matched_item else None
    matched_name = matched_item["object_name"] if matched_item else None
    conn.execute(
        "INSERT INTO SEARCH_LOG (search_text, object_id, matched_name, search_date) VALUES (?, ?, ?, ?)",
        (search_text, obj_id, matched_name, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    )
    conn.commit()
    conn.close()


@app.route("/")
@app.route("/search")
@app.route("/history")
@app.route("/report")
def serve_spa():
    return send_from_directory(FRONTEND_DIR, "index.html")


@app.route("/api/dev/verify", methods=["POST"])
def api_dev_verify():
    data = request.get_json(force=True) or {}
    if str(data.get("key", "")).strip() == DEV_KEY:
        return jsonify({"authorized": True})
    return jsonify({"authorized": False, "error": "Invalid developer key."}), 403


@app.route("/api/search")
def api_search():
    raw_q = request.args.get("q", "")
    all_items = fetch_all_objects()
    if raw_q == "":
        return jsonify({"results": all_items, "total": len(all_items)})

    cleaned, err = clean_query(raw_q)
    if err:
        return jsonify({"results": [], "error": err}), 400

    matched = match_object(cleaned, all_items)
    log_search(cleaned, matched)
    if not matched:
        return jsonify({
            "results": [],
            "query": cleaned,
            "not_found": True,
            "message": f"No matching object found in InnerForge for '{cleaned}'."
        })

    q_low = cleaned.lower()
    related = [
        item for item in all_items
        if item["object_id"] == matched["object_id"]
        or q_low in item["object_name"].lower()
        or q_low in item["category"].lower()
    ]
    return jsonify({"results": related or [matched], "query": cleaned, "not_found": False})


@app.route("/api/material")
def api_material():
    mat = request.args.get("m", "").strip().lower()
    all_items = fetch_all_objects()
    if not mat:
        return jsonify({"results": all_items, "material": "", "count": len(all_items)})
    hits = [
        item for item in all_items
        if mat in item["materials_text"].lower()
        or any(mat in m["name"].lower() for m in item["materials"])
    ]
    return jsonify({"results": hits, "material": mat, "count": len(hits)})


@app.route("/api/identify", methods=["POST"])
def api_identify():
    data = request.get_json(force=True) or {}
    img_data = data.get("image_data", "")
    engine = data.get("engine", "auto")
    if not img_data:
        return jsonify({"error": "No image provided."}), 400
    try:
        out = identify_image(img_data, engine=engine)
        out["cnn_available"] = os.path.exists(os.path.join(ROOT_DIR, "ml_vision", "innerforge_cnn.pth"))
        return jsonify(out)
    except Exception as e:
        return jsonify({"error": f"Could not process image: {e}"}), 400


@app.route("/api/identify/confirm", methods=["POST"])
def api_identify_confirm():
    if not is_dev_request():
        return jsonify({"error": "Developer authorization required to modify training dataset."}), 403
    data = request.get_json(force=True) or {}
    img_data = data.get("image_data", "")
    obj_name = (data.get("object_name") or "").strip()
    if not img_data or not obj_name:
        return jsonify({"error": "Missing image or object name."}), 400
    try:
        save_confirmed_sample(img_data, obj_name)
        return jsonify({"status": "saved", "message": f"Saved photo to '{obj_name}' training dataset & refreshed Simple Vision."})
    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route("/api/feedback", methods=["GET", "POST"])
def api_feedback():
    conn = get_conn()
    if request.method == "POST":
        data = request.get_json(force=True) or {}
        msg = (data.get("message") or "").strip()
        if not msg or len(msg) < 3:
            conn.close()
            return jsonify({"error": "Please enter a brief feedback message."}), 400
        user_name = (data.get("user_name") or "Anonymous").strip()[:60]
        rating = max(1, min(5, int(data.get("rating") or 5)))
        category = (data.get("category") or "General").strip()[:40]
        obj_name = (data.get("object_name") or "").strip()[:80]
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO USER_FEEDBACK (user_name, rating, category, object_name, message, created_at) VALUES (?, ?, ?, ?, ?, ?)",
            (user_name, rating, category, obj_name, msg[:800], datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        )
        fb_id = cur.lastrowid
        conn.commit()
        conn.close()
        return jsonify({"status": "saved", "feedback_id": fb_id}), 201

    rows = conn.execute("SELECT * FROM USER_FEEDBACK ORDER BY feedback_id DESC LIMIT 60").fetchall()
    avg_row = conn.execute("SELECT COUNT(*) as cnt, AVG(rating) as avg_rating FROM USER_FEEDBACK").fetchone()
    conn.close()
    return jsonify({
        "count": avg_row["cnt"],
        "avg_rating": round(avg_row["avg_rating"] or 0, 1),
        "items": [dict(r) for r in rows]
    })


@app.route("/api/feedback/<int:fb_id>", methods=["DELETE"])
def api_feedback_delete(fb_id):
    if not is_dev_request():
        return jsonify({"error": "Developer authorization required."}), 403
    conn = get_conn()
    cur = conn.execute("DELETE FROM USER_FEEDBACK WHERE feedback_id = ?", (fb_id,))
    conn.commit()
    conn.close()
    if cur.rowcount == 0:
        return jsonify({"error": "Feedback not found."}), 404
    return jsonify({"status": "deleted", "feedback_id": fb_id})


@app.route("/api/stats")
def api_stats():
    conn = get_conn()
    total_objects = conn.execute("SELECT COUNT(*) FROM OBJECT_KNOWLEDGE").fetchone()[0]
    total_components = conn.execute("SELECT COUNT(*) FROM OBJECT_COMPONENTS").fetchone()[0]
    total_searches = conn.execute("SELECT COUNT(*) FROM SEARCH_LOG").fetchone()[0]
    total_feedback = conn.execute("SELECT COUNT(*) FROM USER_FEEDBACK").fetchone()[0]
    cat_rows = conn.execute(
        "SELECT category, COUNT(*) as count FROM OBJECT_KNOWLEDGE GROUP BY category ORDER BY count DESC"
    ).fetchall()
    top_rows = conn.execute(
        "SELECT matched_name, COUNT(*) as count FROM SEARCH_LOG WHERE matched_name IS NOT NULL GROUP BY matched_name ORDER BY count DESC LIMIT 6"
    ).fetchall()
    conn.close()
    return jsonify({
        "total_objects": total_objects,
        "total_components": total_components,
        "total_searches": total_searches,
        "total_feedback": total_feedback,
        "categories": [dict(r) for r in cat_rows],
        "top_searches": [dict(r) for r in top_rows]
    })


@app.route("/api/history", methods=["GET", "DELETE"])
def api_history():
    conn = get_conn()
    if request.method == "DELETE":
        if not is_dev_request():
            conn.close()
            return jsonify({"error": "Developer authorization required."}), 403
        conn.execute("DELETE FROM SEARCH_LOG")
        conn.commit()
        conn.close()
        return jsonify({"status": "cleared"})
    rows = conn.execute(
        "SELECT search_id, search_text, object_id, matched_name, search_date FROM SEARCH_LOG ORDER BY search_id DESC LIMIT 60"
    ).fetchall()
    conn.close()
    return jsonify({"history": [dict(r) for r in rows]})


@app.route("/api/add", methods=["POST"])
def api_add():
    if not is_dev_request():
        return jsonify({"error": "Developer authorization required to add objects."}), 403
    data = request.get_json(force=True)
    name, err = clean_query(data.get("name", ""))
    if err:
        return jsonify({"error": err}), 400
    category = (data.get("category") or "General Engineering").strip()
    summary = (data.get("summary") or "").strip()
    materials_raw = data.get("materials") or []
    alignment_raw = data.get("alignment_order") or []

    materials_summary = "; ".join([f"{m.get('name','')} ({m.get('role','')})" for m in materials_raw if m.get("name")]) or "Composite materials"
    mfg_summary = "; ".join([f"{idx+1}. {a.get('layer','')}: {a.get('method','')}" for idx, a in enumerate(alignment_raw)]) or "Standard fabrication and assembly"

    try:
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO OBJECT_KNOWLEDGE
            (object_name, category, materials, structure_info, manufacturing_steps, alignment_order)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (name, category, materials_summary, summary, mfg_summary, json.dumps(alignment_raw)))
        obj_id = cur.lastrowid
        for idx, m in enumerate(materials_raw):
            comp_name = m.get("role") or f"Component {idx+1}"
            cur.execute("""
                INSERT INTO OBJECT_COMPONENTS (object_id, component_name, function, material)
                VALUES (?, ?, ?, ?)
            """, (obj_id, comp_name, m.get("property") or "Structural/functional role", m.get("name") or "Specified material"))
        conn.commit()
        conn.close()
        return jsonify({"status": "ok", "object_id": obj_id}), 201
    except sqlite3.IntegrityError:
        return jsonify({"error": f"Object '{name}' already exists."}), 409
    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route("/api/update/<int:obj_id>", methods=["PUT"])
def api_update(obj_id):
    if not is_dev_request():
        return jsonify({"error": "Developer authorization required to edit objects."}), 403
    data = request.get_json(force=True)
    name, err = clean_query(data.get("name", ""))
    if err:
        return jsonify({"error": err}), 400
    category = (data.get("category") or "General Engineering").strip()
    summary = (data.get("summary") or "").strip()
    materials_raw = data.get("materials") or []
    alignment_raw = data.get("alignment_order") or []

    materials_summary = "; ".join([f"{m.get('name','')} ({m.get('role','')})" for m in materials_raw if m.get("name")]) or "Composite materials"
    mfg_summary = "; ".join([f"{idx+1}. {a.get('layer','')}: {a.get('method','')}" for idx, a in enumerate(alignment_raw)]) or "Standard fabrication and assembly"

    try:
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("""
            UPDATE OBJECT_KNOWLEDGE
            SET object_name = ?, category = ?, materials = ?, structure_info = ?, manufacturing_steps = ?, alignment_order = ?
            WHERE object_id = ?
        """, (name, category, materials_summary, summary, mfg_summary, json.dumps(alignment_raw), obj_id))
        if cur.rowcount == 0:
            conn.close()
            return jsonify({"error": "Object not found"}), 404
        cur.execute("DELETE FROM OBJECT_COMPONENTS WHERE object_id = ?", (obj_id,))
        for idx, m in enumerate(materials_raw):
            comp_name = m.get("role") or f"Component {idx+1}"
            cur.execute("""
                INSERT INTO OBJECT_COMPONENTS (object_id, component_name, function, material)
                VALUES (?, ?, ?, ?)
            """, (obj_id, comp_name, m.get("property") or "Structural/functional role", m.get("name") or "Specified material"))
        conn.commit()
        conn.close()
        return jsonify({"status": "updated", "object_id": obj_id})
    except sqlite3.IntegrityError:
        return jsonify({"error": f"Object '{name}' already exists."}), 409
    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route("/api/delete/<int:obj_id>", methods=["DELETE"])
def api_delete(obj_id):
    if not is_dev_request():
        return jsonify({"error": "Developer authorization required to delete objects."}), 403
    conn = get_conn()
    conn.execute("DELETE FROM OBJECT_COMPONENTS WHERE object_id = ?", (obj_id,))
    cur = conn.execute("DELETE FROM OBJECT_KNOWLEDGE WHERE object_id = ?", (obj_id,))
    conn.commit()
    conn.close()
    if cur.rowcount == 0:
        return jsonify({"error": "Object not found"}), 404
    return jsonify({"status": "deleted", "object_id": obj_id})

# === INNERFORGE_FULL_HARDENING_V3 ===
import time as _sec_time
import html as _sec_html
import json as _sec_json
from collections import defaultdict as _sec_dd

app.config["MAX_CONTENT_LENGTH"] = 4 * 1024 * 1024  # 4 MB max request payload
_RATE_BUCKETS = _sec_dd(list)

def _check_rate_limit(bucket: str, limit: int, window_sec: int) -> bool:
    ip = (request.headers.get("X-Forwarded-For") or request.remote_addr or "unknown").split(",")[0].strip()
    key = f"{bucket}:{ip}"
    now = _sec_time.time()
    hits = [t for t in _RATE_BUCKETS[key] if (now - t) < window_sec]
    if len(hits) >= limit:
        _RATE_BUCKETS[key] = hits
        return False
    hits.append(now)
    _RATE_BUCKETS[key] = hits
    return True

@app.route("/api/health", methods=["GET"])
def api_health():
    obj_cnt = 0
    try:
        c = get_conn()
        obj_cnt = c.execute("SELECT COUNT(*) FROM OBJECT_KNOWLEDGE").fetchone()[0]
        c.close()
    except Exception:
        pass
    onnx_ready = os.path.exists(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "ml_vision", "mobilenetv2.onnx"))
    return jsonify({
        "status": "ok",
        "backend": "python-flask-only",
        "mode": "website-only",
        "web_dev_mode": "disabled",
        "objects": obj_cnt,
        "vision_engine": "Gemini 2.5 Flash Vision AI", "vision_configured": bool(os.environ.get("GEMINI_API_KEY"))
    })

@app.before_request
def _innerforge_security_gate():
    if request.path.startswith("/api/dev/"):
        return jsonify({"error": "Developer mode is disabled on the public website."}), 403
    if request.path == "/api/feedback" and request.method == "POST":
        if not _check_rate_limit("feedback", limit=5, window_sec=600):
            return jsonify({"error": "Too many feedback submissions. Please try again later."}), 429
        payload = request.get_json(silent=True) or {}
        uname = str(payload.get("user_name", "Anonymous")).strip()
        msg = str(payload.get("message", "")).strip()
        if not msg:
            return jsonify({"error": "Feedback message cannot be empty."}), 400
        if len(uname) > 60 or len(msg) > 800:
            return jsonify({"error": "Input exceeds maximum length."}), 400
        low = (uname + " " + msg).lower()
        if any(bad in low for bad in ("<script", "</script", "javascript:", "onerror=", "onload=")):
            return jsonify({"error": "HTML/script tags are not permitted."}), 400
    if request.path == "/api/identify" and request.method == "POST":
        if not _check_rate_limit("identify", limit=15, window_sec=60):
            return jsonify({"error": "Photo scan rate limit reached. Please wait a minute."}), 429

@app.after_request
def _innerforge_post_security(resp):
    resp.headers.setdefault("Content-Security-Policy", "default-src 'self'; img-src 'self' data: https:; style-src 'self' 'unsafe-inline'; script-src 'self' 'unsafe-inline'")
    if request.path == "/api/feedback" and request.method == "GET" and resp.status_code == 200 and resp.is_json:
        try:
            body = _sec_json.loads(resp.get_data(as_text=True))
            items = body.get("feedback") if isinstance(body, dict) else (body if isinstance(body, list) else [])
            if isinstance(items, list):
                for it in items:
                    if isinstance(it, dict):
                        for fld in ("user_name", "category", "object_name", "message"):
                            if fld in it and isinstance(it[fld], str):
                                it[fld] = _sec_html.escape(it[fld], quote=True)
                resp.set_data(_sec_json.dumps(body))
        except Exception:
            pass
    resp.headers["X-Content-Type-Options"] = "nosniff"
    resp.headers["X-Frame-Options"] = "DENY"
    resp.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    resp.headers["Permissions-Policy"] = "geolocation=(), microphone=(), payment=()"
    if os.environ.get("RENDER"):
        resp.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    return resp

@app.errorhandler(413)
def _err_too_large(_e):
    return jsonify({"error": "Uploaded payload exceeds 4 MB safety limit."}), 413

@app.errorhandler(500)
def _err_internal(_e):
    return jsonify({"error": "Internal server error."}), 500
# === END INNERFORGE_FULL_HARDENING_V3 ===


# === INNERFORGE_ASSETS_ROUTE_V16 ===
@app.route("/assets/<path:subpath>", methods=["GET"])
def _if_serve_assets_v16(subpath):
    from flask import send_from_directory
    base = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "frontend", "assets")
    return send_from_directory(base, subpath)
# === END INNERFORGE_ASSETS_ROUTE_V16 ===

# === INNERFORGE_PERF_OPT_V17 ===
import gzip as _opt_gzip

@app.after_request
def _innerforge_perf_middleware(resp):
    if request.path.startswith("/assets/"):
        resp.headers["Cache-Control"] = "public, max-age=604800, immutable"
    elif request.path.endswith((".css", ".js")):
        resp.headers["Cache-Control"] = "public, max-age=86400"
    elif request.path.startswith("/api/"):
        resp.headers.setdefault("Cache-Control", "no-store")

    if (
        resp.status_code == 200
        and not resp.direct_passthrough
        and "gzip" in (request.headers.get("Accept-Encoding") or "").lower()
        and "Content-Encoding" not in resp.headers
        and resp.mimetype in ("application/json", "text/html", "text/css", "application/javascript", "text/javascript")
    ):
        data = resp.get_data()
        if len(data) > 1024:
            gz = _opt_gzip.compress(data, compresslevel=5)
            resp.set_data(gz)
            resp.headers["Content-Encoding"] = "gzip"
            resp.headers["Content-Length"] = str(len(gz))
            resp.headers["Vary"] = "Accept-Encoding"
    return resp
# === END INNERFORGE_PERF_OPT_V17 ===


# === FREE_FOR_DEV_ROUTES_START ===
def _ffd_connect():
    db_file = os.path.abspath(os.path.join(os.path.dirname(__file__), "innerforge.db"))
    cn = sqlite3.connect(db_file)
    cn.row_factory = sqlite3.Row
    cn.execute("""
        CREATE TABLE IF NOT EXISTS FREE_FOR_DEV_TOOLS (
            tool_id INTEGER PRIMARY KEY AUTOINCREMENT,
            category TEXT NOT NULL,
            name TEXT NOT NULL,
            url TEXT NOT NULL,
            description TEXT NOT NULL,
            UNIQUE(category, name, url)
        )
    """)
    return cn

@app.route("/api/free-tools/categories")
def api_free_tools_categories():
    cn = None
    try:
        cn = _ffd_connect()
        rows = cn.execute(
            "SELECT category, COUNT(*) AS cnt FROM FREE_FOR_DEV_TOOLS GROUP BY category ORDER BY cnt DESC, category ASC"
        ).fetchall()
        return jsonify({"categories": [dict(r) for r in rows]}), 200
    except Exception as e:
        return jsonify({"categories": [], "error": "Catalog temporarily unavailable."}), 503
    finally:
        if cn:
            cn.close()

@app.route("/api/free-tools")
def api_free_tools():
    q = (request.args.get("q") or "").strip().lower()[:100]
    cat = (request.args.get("category") or "").strip()
    try:
        limit = min(max(int(request.args.get("limit", 100)), 1), 500)
    except ValueError:
        limit = 100
    cn = None
    try:
        cn = _ffd_connect()
        sql = "SELECT tool_id, category, name, url, description FROM FREE_FOR_DEV_TOOLS WHERE 1=1"
        params = []
        if cat and cat.lower() != "all":
            sql += " AND LOWER(category) = LOWER(?)"
            params.append(cat)
        if q:
            sql += " AND (LOWER(name) LIKE ? OR LOWER(description) LIKE ? OR LOWER(category) LIKE ?)"
            like = f"%{q}%"
            params.extend([like, like, like])
        sql += " ORDER BY category ASC, name ASC LIMIT ?"
        params.append(limit)
        rows = cn.execute(sql, params).fetchall()
        return jsonify({"count": len(rows), "tools": [dict(r) for r in rows]}), 200
    except Exception as e:
        return jsonify({"count": 0, "tools": [], "error": "Catalog temporarily unavailable."}), 503
    finally:
        if cn:
            cn.close()
# === FREE_FOR_DEV_ROUTES_END ===

if __name__ == "__main__":
    ensure_tables()
    app.run(host="127.0.0.1", port=5000)