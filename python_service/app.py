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

app = Flask(__name__, static_folder=FRONTEND_DIR, static_url_path="")
if not os.path.exists(DB_PATH):
    init_db()

def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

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

@app.route("/api/stats")
def api_stats():
    conn = get_conn()
    total_objects = conn.execute("SELECT COUNT(*) FROM OBJECT_KNOWLEDGE").fetchone()[0]
    total_components = conn.execute("SELECT COUNT(*) FROM OBJECT_COMPONENTS").fetchone()[0]
    total_searches = conn.execute("SELECT COUNT(*) FROM SEARCH_LOG").fetchone()[0]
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
        "categories": [dict(r) for r in cat_rows],
        "top_searches": [dict(r) for r in top_rows]
    })

@app.route("/api/history", methods=["GET", "DELETE"])
def api_history():
    conn = get_conn()
    if request.method == "DELETE":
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
    conn = get_conn()
    conn.execute("DELETE FROM OBJECT_COMPONENTS WHERE object_id = ?", (obj_id,))
    cur = conn.execute("DELETE FROM OBJECT_KNOWLEDGE WHERE object_id = ?", (obj_id,))
    conn.commit()
    conn.close()
    if cur.rowcount == 0:
        return jsonify({"error": "Object not found"}), 404
    return jsonify({"status": "deleted", "object_id": obj_id})

if __name__ == "__main__":
    init_db()
    app.run(host="127.0.0.1", port=5000)