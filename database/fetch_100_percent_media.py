import sqlite3
import json
import os
import re
import sys
import urllib.request
import urllib.parse

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
IMG_DIR = os.path.join(ROOT_DIR, "frontend", "assets", "images")
os.makedirs(IMG_DIR, exist_ok=True)

if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from database.init_db import init_db, DB_PATH

OBJECT_FALLBACKS = {
    "Earbuds": "AirPods",
    "Power Bank": "Power bank",
    "Bluetooth Speaker": "Smart speaker",
    "Car Alternator": "Alternator",
    "Split Air Conditioner": "Air conditioner",
    "Manual Gearbox (Transmission)": "Transmission (mechanical device)",
    "Electric Vehicle Battery Pack": "Tesla Model S",
    "Car Disc Brake System": "Brake pad",
    "Quadcopter Drone": "Unmanned aerial vehicle",
    "Military Radar System": "Phased array",
    "Formula 1 Race Car": "Formula One",
    "Diesel Semi-Truck": "Semi-trailer truck",
    "Gaming Console": "PlayStation 5",
    "VR Headset": "Virtual reality headset"
}

MATERIAL_WIKI = {
    "titanium": "Titanium",
    "aluminum": "Aluminium",
    "carbon": "Carbon fibers",
    "nickel": "Nickel",
    "steel": "Steel",
    "copper": "Copper",
    "silicon": "Silicon",
    "glass": "Tempered glass",
    "lithium": "Lithium-ion battery",
    "fr4": "Printed circuit board"
}

MFG_WIKI = {
    "cnc": "Milling (machining)",
    "molding": "Injection moulding",
    "casting": "Metal casting",
    "smt": "Surface-mount technology",
    "optics": "Photolithography",
    "testing": "Dynamometer",
    "assembly": "Assembly line"
}

PART_FALLBACKS = [
    ("camera", "Camera lens"), ("lens", "Camera lens"), ("sensor", "Image sensor"),
    ("display", "OLED"), ("screen", "Liquid-crystal display"), ("glass", "Tempered glass"),
    ("battery", "Lithium-ion battery"), ("cell", "Lithium-ion battery"),
    ("pcb", "Printed circuit board"), ("board", "Motherboard"), ("chip", "Microprocessor"),
    ("soc", "System on a chip"), ("processor", "Microprocessor"), ("apu", "Graphics processing unit"),
    ("ssd", "Solid-state drive"), ("memory", "Random-access memory"),
    ("motor", "Electric motor"), ("servo", "Servomotor"), ("stator", "Stator"),
    ("engine", "Internal combustion engine"), ("piston", "Piston"), ("crank", "Crankshaft"),
    ("cylinder", "Cylinder block"), ("valve", "Poppet valve"), ("camshaft", "Camshaft"),
    ("turbo", "Turbocharger"), ("turbine", "Gas turbine"), ("compressor", "Gas compressor"),
    ("brake", "Disc brake"), ("rotor", "Disc brake"), ("caliper", "Disc brake"),
    ("tire", "Tire"), ("wheel", "Alloy wheel"), ("suspension", "Suspension (vehicle)"),
    ("gear", "Gear"), ("shaft", "Drive shaft"), ("chain", "Roller chain"),
    ("exhaust", "Exhaust system"), ("cool", "Heat sink"), ("heat", "Heat sink"),
    ("fan", "Computer fan"), ("radiator", "Radiator"), ("coil", "Heat exchanger"),
    ("speaker", "Loudspeaker"), ("driver", "Loudspeaker"), ("mic", "Microphone"),
    ("antenna", "Antenna (radio)"), ("radar", "Radar"), ("sonar", "Sonar"),
    ("armor", "Composite armour"), ("cannon", "Tank gun"), ("turret", "Gun turret"),
    ("track", "Continuous track"), ("hull", "Submarine"), ("ballast", "Ballast tank"),
    ("wing", "Wing"), ("fuselage", "Fuselage"), ("cockpit", "Cockpit"),
    ("blade", "Helicopter rotor"), ("hydraulic", "Hydraulic cylinder"),
    ("chassis", "Chassis"), ("frame", "Aluminium"), ("housing", "Metal casting"),
    ("casing", "Injection moulding"), ("solar", "Solar cell"), ("led", "Light-emitting diode")
]

def slugify(text):
    return re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")[:60]

def fetch_wiki_image(query, save_name):
    filepath = os.path.join(IMG_DIR, save_name)
    if os.path.exists(filepath) and os.path.getsize(filepath) > 1200:
        return f"/assets/images/{save_name}"

    try:
        headers = {"User-Agent": "InnerForgeAcademicProject/2.0 (https://localhost:8080)"}
        q = urllib.parse.quote(query)
        api_url = (
            f"https://en.wikipedia.org/w/api.php?action=query&generator=search"
            f"&gsrsearch={q}&gsrlimit=3&prop=pageimages&pithumbsize=540&format=json"
        )
        req = urllib.request.Request(api_url, headers=headers)
        with urllib.request.urlopen(req, timeout=8) as resp:
            data = json.loads(resp.read().decode("utf-8"))

        pages = data.get("query", {}).get("pages", {})
        img_url = None
        for p in sorted(pages.values(), key=lambda x: x.get("index", 99)):
            thumb = p.get("thumbnail", {}).get("source", "")
            if thumb and not thumb.lower().endswith(".svg.png"):
                img_url = thumb
                break
        if not img_url:
            for p in sorted(pages.values(), key=lambda x: x.get("index", 99)):
                if "thumbnail" in p and "source" in p["thumbnail"]:
                    img_url = p["thumbnail"]["source"]
                    break
        if not img_url:
            return ""

        img_req = urllib.request.Request(img_url, headers=headers)
        with urllib.request.urlopen(img_req, timeout=10) as img_resp:
            raw = img_resp.read()
            if len(raw) > 1200:
                with open(filepath, "wb") as f:
                    f.write(raw)
                return f"/assets/images/{save_name}"
    except Exception:
        return ""
    return ""

def run():
    init_db()
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    # 1. Fill any missing object photos (target: 48/48)
    objs = c.execute("SELECT object_id, object_name, image_url FROM OBJECT_KNOWLEDGE").fetchall()
    obj_filled = 0
    for oid, name, cur_img in objs:
        valid = cur_img and os.path.exists(os.path.join(ROOT_DIR, "frontend", cur_img.lstrip("/")))
        if valid:
            continue
        query = OBJECT_FALLBACKS.get(name, name)
        url = fetch_wiki_image(query, f"obj_{slugify(name)}.jpg")
        if not url:
            url = fetch_wiki_image(name.split("(")[0].strip(), f"obj_{slugify(name)}.jpg")
        if url:
            c.execute("UPDATE OBJECT_KNOWLEDGE SET image_url = ? WHERE object_id = ?", (url, oid))
            obj_filled += 1
            print(f"  [OK] Object photo: {name}")
    conn.commit()

    # 2. Fill missing component photos
    parts = c.execute("SELECT component_id, component_name, image_url FROM OBJECT_COMPONENTS").fetchall()
    part_filled = 0
    for cid, cname, cur_img in parts:
        valid = cur_img and os.path.exists(os.path.join(ROOT_DIR, "frontend", cur_img.lstrip("/")))
        if valid:
            continue
        low = cname.lower()
        q = None
        for key, target in PART_FALLBACKS:
            if key in low:
                q = target
                break
        if not q:
            q = cname.split("&")[0].split("(")[0].strip()
        url = fetch_wiki_image(q, f"part_{slugify(q)}.jpg")
        if url:
            c.execute("UPDATE OBJECT_COMPONENTS SET image_url = ? WHERE component_id = ?", (url, cid))
            part_filled += 1
    conn.commit()

    # 3. Download 10 real Material Science Lab photos
    mat_ok = 0
    for slug, q in MATERIAL_WIKI.items():
        if fetch_wiki_image(q, f"mat_{slug}.jpg"):
            mat_ok += 1

    # 4. Download 7 real Factory Manufacturing Process photos
    mfg_ok = 0
    for key, q in MFG_WIKI.items():
        if fetch_wiki_image(q, f"mfg_{key}.jpg"):
            mfg_ok += 1

    total_obj = c.execute("SELECT COUNT(*) FROM OBJECT_KNOWLEDGE").fetchone()[0]
    img_obj = c.execute("SELECT COUNT(*) FROM OBJECT_KNOWLEDGE WHERE image_url != '' AND image_url IS NOT NULL").fetchone()[0]
    total_parts = c.execute("SELECT COUNT(*) FROM OBJECT_COMPONENTS").fetchone()[0]
    img_parts = c.execute("SELECT COUNT(*) FROM OBJECT_COMPONENTS WHERE image_url != '' AND image_url IS NOT NULL").fetchone()[0]
    conn.close()

    print(f"Media Complete -> Objects: {img_obj}/{total_obj} (+{obj_filled}) | Parts: {img_parts}/{total_parts} (+{part_filled}) | Materials: {mat_ok}/10 | Factory Stages: {mfg_ok}/7")

if __name__ == "__main__":
    run()