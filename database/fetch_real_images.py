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

NEW_VEHICLES_AND_ENGINES = [
    {
        "object_name": "Sports Car",
        "category": "Cars",
        "materials": "Carbon-fiber monocoque or aluminum spaceframe; forged alloy wheels; tempered laminated glass; high-strength steel suspension; leather/Alcantara cabin",
        "structure_info": "Aerodynamic low-slung chassis integrating a high-output engine, dual-clutch transmission, independent suspension, and carbon-ceramic braking system.",
        "manufacturing_steps": "1. Autoclave curing of carbon chassis or robotic aluminum welding; 2. Powertrain and suspension sub-assembly; 3. Body panel painting and aerodynamic fitment; 4. Interior trim, ECU calibration, and track/dyno testing.",
        "components": [
            {"name": "Engine & Drivetrain", "function": "Generates high horsepower and delivers torque to wheels", "material": "Aluminum block, forged steel internals"},
            {"name": "Transmission Gearbox", "function": "Multiplies engine torque across gear ratios smoothly", "material": "Hardened alloy steel gears, aluminum housing"},
            {"name": "Suspension System", "function": "Absorbs road shock and keeps tires planted in corners", "material": "Forged aluminum wishbones, steel coil springs"},
            {"name": "Disc Brake Assembly", "function": "Converts kinetic energy to heat for rapid deceleration", "material": "Carbon-ceramic rotor, aluminum multi-piston caliper"},
            {"name": "Alloy Wheel & Tire", "function": "Transfers traction, steering, and braking forces to road", "material": "Forged aluminum rim, vulcanized performance rubber"}
        ]
    },
    {
        "object_name": "Superbike (Motorcycle)",
        "category": "Bikes",
        "materials": "Twin-spar cast aluminum frame; carbon/ABS aerodynamic fairings; titanium exhaust system; forged aluminum wheels; braided steel brake lines",
        "structure_info": "High power-to-weight two-wheeled machine with perimeter frame, inline-4 or V4 engine, inverted front forks, rear swingarm, and chain final drive.",
        "manufacturing_steps": "1. Die casting and welding aluminum twin-spar frame; 2. Precision assembly of high-RPM motorcycle engine; 3. Mounting inverted forks, swingarm, and wheels; 4. Installing ECU, wiring harness, fairings, and dyno testing.",
        "components": [
            {"name": "Motorcycle Engine", "function": "Produces high-revving power in a compact crankcase", "material": "Aluminum alloy, titanium valves, forged steel"},
            {"name": "Inverted Front Fork", "function": "Provides front suspension damping and steering precision", "material": "Anodized aluminum tubes, hardened steel sliders"},
            {"name": "Chain & Sprocket Drive", "function": "Transfers gearbox output to the rear wheel", "material": "Heat-treated alloy steel links and sprockets"},
            {"name": "Exhaust System", "function": "Routes combustion gases and tunes engine backpressure", "material": "Titanium or stainless steel piping"},
            {"name": "Motorcycle Brake Caliper", "function": "Delivers high stopping power on dual front rotors", "material": "Monobloc aluminum caliper, sintered metal pads"}
        ]
    },
    {
        "object_name": "V8 Engine",
        "category": "Engines",
        "materials": "Cast aluminum or compacted graphite iron V-block; forged steel cross-plane crankshaft; titanium/steel valves; cast aluminum pistons; copper-alloy bearings",
        "structure_info": "Eight-cylinder internal combustion engine arranged in two banks of four cylinders at a 90-degree V angle sharing a central crankshaft.",
        "manufacturing_steps": "1. Casting and CNC machining the V8 cylinder block and heads; 2. Balancing forged crankshaft, connecting rods, and pistons; 3. Installing camshafts, timing chain, and valvetrain; 4. Bolting intake manifold, fuel injectors, and hot-test running.",
        "components": [
            {"name": "Cylinder Block", "function": "Forms the V-shaped structural housing for all 8 cylinders", "material": "Cast aluminum alloy with iron sleeves"},
            {"name": "Piston & Connecting Rod", "function": "Compresses air-fuel mixture and drives crankshaft", "material": "Forged aluminum piston, steel connecting rod"},
            {"name": "Crankshaft", "function": "Converts reciprocating piston strokes into rotation", "material": "Forged 4340 chromoly steel"},
            {"name": "Camshaft & Valvetrain", "function": "Opens and closes intake and exhaust valves in sync", "material": "Chilled cast iron or billet steel"},
            {"name": "Spark Plug & Ignition", "function": "Ignites compressed air-fuel charge in each cylinder", "material": "Ceramic insulator, iridium/platinum electrode"}
        ]
    },
    {
        "object_name": "Turbocharger",
        "category": "Engines",
        "materials": "Nickel-alloy (Inconel) turbine wheel; cast iron exhaust housing; cast aluminum compressor housing; forged billet aluminum compressor wheel; steel shaft",
        "structure_info": "Exhaust-driven forced induction unit linking a hot-side turbine wheel and cold-side compressor wheel on a single high-speed oil-cooled shaft.",
        "manufacturing_steps": "1. Investment casting of heat-resistant turbine wheel; 2. 5-axis CNC milling of billet compressor wheel; 3. High-speed balancing of rotating assembly (CHRA); 4. Mounting turbine/compressor volutes and wastegate actuator.",
        "components": [
            {"name": "Turbine Housing & Wheel", "function": "Spins using hot exhaust gas energy from the engine", "material": "Cast iron housing, Inconel nickel-alloy wheel"},
            {"name": "Center Bearing Housing (CHRA)", "function": "Supports shaft at 150,000+ RPM with oil/water cooling", "material": "Cast iron/aluminum, bronze journal or ceramic ball bearings"},
            {"name": "Compressor Wheel & Housing", "function": "Draws in and compresses dense air into engine intake", "material": "CNC billet aluminum wheel, cast aluminum volute"},
            {"name": "Wastegate Actuator", "function": "Regulates maximum boost pressure by bypassing exhaust", "material": "Stainless steel valve, diaphragm actuator"}
        ]
    },
    {
        "object_name": "Jet Engine (Turbofan)",
        "category": "Engines",
        "materials": "Carbon-fiber/titanium fan blades; nickel-based superalloy turbine blades; titanium compressor discs; ceramic thermal barrier coatings; composite nacelle",
        "structure_info": "Axial-flow gas turbine with large front bypass fan, multi-stage compressor, annular combustion chamber, high/low-pressure turbines, and exhaust nozzle.",
        "manufacturing_steps": "1. Forging titanium fan blades and single-crystal casting of turbine blades; 2. Precision CNC machining of compressor rotors; 3. Assembling core modules and concentric shafts; 4. Full-thrust test-cell certification.",
        "components": [
            {"name": "Front Bypass Fan", "function": "Accelerates massive airflow for primary jet thrust", "material": "Carbon-fiber composite with titanium leading edge"},
            {"name": "Axial Compressor", "function": "Compresses incoming air to high pressure before combustion", "material": "Titanium and nickel-alloy rotor stages"},
            {"name": "Combustion Chamber", "function": "Mixes fuel with compressed air for continuous ignition", "material": "Nickel superalloy with ceramic thermal coating"},
            {"name": "Turbine Section", "function": "Extracts energy from hot gas to spin fan and compressor", "material": "Single-crystal nickel superalloy blades"}
        ]
    },
    {
        "object_name": "Electric Car",
        "category": "Cars",
        "materials": "Aluminum/steel skateboard chassis; lithium-ion battery pack; silicon-carbide inverter; neodymium/copper traction motor; laminated safety glass",
        "structure_info": "Flat underfloor battery skateboard architecture powering front/rear electric drive units via a high-voltage silicon-carbide power inverter.",
        "manufacturing_steps": "1. Megacasting or stamping skateboard chassis; 2. Mounting underfloor battery pack and thermal pump; 3. Installing electric drive units and SiC inverter; 4. Body-in-white assembly, software calibration, and range testing.",
        "components": [
            {"name": "EV Battery Pack", "function": "Stores high-voltage DC energy across the vehicle floor", "material": "Lithium NMC/LFP cells, extruded aluminum frame"},
            {"name": "Electric Traction Motor", "function": "Converts electrical power into instant wheel torque", "material": "Copper windings, silicon steel, neodymium magnets"},
            {"name": "Power Inverter", "function": "Converts DC battery power into variable 3-phase AC", "material": "Silicon-carbide (SiC) MOSFETs, aluminum heatsink"},
            {"name": "Regenerative Brake System", "function": "Recovers kinetic energy back into battery while braking", "material": "Cast iron discs, electronic brake booster"}
        ]
    },
    {
        "object_name": "Quadcopter Drone",
        "category": "Everyday Electronics",
        "materials": "Carbon-fiber or ABS foldable arms; brushless DC motors; polycarbonate propellers; lithium-polymer battery; FR-4 flight controller PCB",
        "structure_info": "Four-arm aerial platform with corner brushless motors, central flight controller with IMU/GPS, gimbal-stabilized camera, and removable Li-Po battery.",
        "manufacturing_steps": "1. Injection molding or CNC cutting carbon-fiber frame; 2. SMT assembly of flight controller and ESC boards; 3. Mounting brushless motors, gimbal camera, and antennas; 4. IMU calibration and hover flight testing.",
        "components": [
            {"name": "Brushless Motors & Propellers", "function": "Generates vertical lift and directional thrust", "material": "Copper coils, neodymium magnets, polycarbonate blades"},
            {"name": "Flight Controller & GPS", "function": "Stabilizes flight using gyroscope and satellite positioning", "material": "FR-4 PCB, silicon MCU, MEMS IMU sensors"},
            {"name": "Gimbal Camera Module", "function": "Captures stabilized aerial video and photos", "material": "Optical glass, CMOS sensor, micro-brushless motors"},
            {"name": "Li-Po Flight Battery", "function": "Delivers high discharge current for flight motors", "material": "High-C lithium-polymer pouch cells"}
        ]
    },
    {
        "object_name": "3D Printer",
        "category": "Everyday Electronics",
        "materials": "Extruded aluminum gantry frame; hardened steel linear rails; brass nozzle; aluminum heated bed; copper-wound stepper motors; FR-4 mainboard",
        "structure_info": "Cartesian or CoreXY 3-axis motion frame moving a heated filament extruder over a leveling build plate controlled by stepper motors.",
        "manufacturing_steps": "1. Extruding and anodizing aluminum frame rails; 2. Machining brass nozzles and aluminum heater blocks; 3. Assembling stepper motors, belts, and control PCB; 4. Bed-leveling calibration and test print verification.",
        "components": [
            {"name": "Hotend & Brass Nozzle", "function": "Melts thermoplastic filament and deposits precise layers", "material": "Machined brass nozzle, aluminum heater block, thermistor"},
            {"name": "Stepper Motors & Belts", "function": "Moves print head accurately along X, Y, and Z axes", "material": "Copper windings, steel rotor, fiberglass-reinforced rubber belt"},
            {"name": "Heated Build Plate", "function": "Keeps printed layers flat and adhered during printing", "material": "Aluminum plate, flexible PEI spring-steel sheet"},
            {"name": "Control Mainboard", "function": "Interprets G-code and drives motors and heaters", "material": "FR-4 PCB, 32-bit ARM MCU, silent stepper drivers"}
        ]
    }
]

WIKI_SEARCH_OVERRIDES = {
    "Sports Car": "Sports car",
    "Superbike (Motorcycle)": "Sport bike",
    "V8 Engine": "V8 engine",
    "Turbocharger": "Turbocharger",
    "Jet Engine (Turbofan)": "Turbofan",
    "Electric Car": "Electric car",
    "Quadcopter Drone": "Quadcopter",
    "3D Printer": "3D printing",
    "Internal Combustion Engine": "Internal combustion engine",
    "Electric Vehicle Battery Pack": "Electric vehicle battery",
    "Car Disc Brake System": "Disc brake",
    "Car Tire": "Tire",
    "Car Alternator": "Alternator (automotive)",
    "Smart TV": "Smart TV",
    "Microwave Oven": "Microwave oven",
    "Refrigerator": "Refrigerator",
    "Split Air Conditioner": "Air conditioning",
    "Wi-Fi Router": "Wireless router",
    "Power Bank": "Battery charger",
    "Bluetooth Speaker": "Wireless speaker",
    "LED Bulb": "LED lamp",
    "Electric Kettle": "Electric kettle",
    "Washing Machine": "Washing machine",
    "Smartphone": "Smartphone",
    "Laptop": "Laptop",
    "Camera": "Digital camera",
    "Computer": "Desktop computer",
    "Earbuds": "Headphones",
    "Headphone": "Headphones",
    "Keyboard": "Computer keyboard",
    "Mouse": "Computer mouse",
    "Projector": "Video projector",
    "Watch": "Watch"
}

def slugify(text):
    return re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")[:60]

def fetch_wiki_image(query, save_name):
    filepath = os.path.join(IMG_DIR, save_name)
    if os.path.exists(filepath) and os.path.getsize(filepath) > 1000:
        return f"/assets/images/{save_name}"

    try:
        headers = {"User-Agent": "InnerForgeAcademicProject/1.0 (https://localhost:8080)"}
        search_q = urllib.parse.quote(query)
        api_url = (
            f"https://en.wikipedia.org/w/api.php?action=query&generator=search"
            f"&gsrsearch={search_q}&gsrlimit=1&prop=pageimages&pithumbsize=500&format=json"
        )
        req = urllib.request.Request(api_url, headers=headers)
        with urllib.request.urlopen(req, timeout=8) as resp:
            data = json.loads(resp.read().decode("utf-8"))

        pages = data.get("query", {}).get("pages", {})
        img_url = None
        for p in pages.values():
            if "thumbnail" in p and "source" in p["thumbnail"]:
                img_url = p["thumbnail"]["source"]
                break

        if not img_url:
            return ""

        img_req = urllib.request.Request(img_url, headers=headers)
        with urllib.request.urlopen(img_req, timeout=10) as img_resp:
            raw = img_resp.read()
            if len(raw) > 1000:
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

    # Add image_url columns safely if missing
    obj_cols = [r[1] for r in c.execute("PRAGMA table_info(OBJECT_KNOWLEDGE)").fetchall()]
    if "image_url" not in obj_cols:
        c.execute("ALTER TABLE OBJECT_KNOWLEDGE ADD COLUMN image_url TEXT DEFAULT ''")

    comp_cols = [r[1] for r in c.execute("PRAGMA table_info(OBJECT_COMPONENTS)").fetchall()]
    if "image_url" not in comp_cols:
        c.execute("ALTER TABLE OBJECT_COMPONENTS ADD COLUMN image_url TEXT DEFAULT ''")

    # Seed new cars, bikes, engines & tech objects
    added = 0
    for obj in NEW_VEHICLES_AND_ENGINES:
        exists = c.execute("SELECT object_id FROM OBJECT_KNOWLEDGE WHERE object_name = ?", (obj["object_name"],)).fetchone()
        if exists:
            continue
        alignment = [
            {"step": idx, "layer": comp["name"], "material": comp["material"], "method": f"Stage {idx} - {comp['function']}"}
            for idx, comp in enumerate(obj["components"], start=1)
        ]
        c.execute("""
            INSERT INTO OBJECT_KNOWLEDGE
            (object_name, category, materials, structure_info, manufacturing_steps, alignment_order, image_url)
            VALUES (?, ?, ?, ?, ?, ?, '')
        """, (obj["object_name"], obj["category"], obj["materials"], obj["structure_info"], obj["manufacturing_steps"], json.dumps(alignment)))
        obj_id = c.lastrowid
        for comp in obj["components"]:
            c.execute("""
                INSERT INTO OBJECT_COMPONENTS (object_id, component_name, function, material, image_url)
                VALUES (?, ?, ?, ?, '')
            """, (obj_id, comp["name"], comp["function"], comp["material"]))
        added += 1
    conn.commit()
    print(f"Added {added} new Cars/Bikes/Engines objects. Downloading real photos from Wikipedia...")

    # Download real photos for Objects
    objects = c.execute("SELECT object_id, object_name, image_url FROM OBJECT_KNOWLEDGE").fetchall()
    for obj_id, name, current_img in objects:
        if current_img and os.path.exists(os.path.join(ROOT_DIR, "frontend", current_img.lstrip("/"))):
            continue
        query = WIKI_SEARCH_OVERRIDES.get(name, name)
        fname = f"obj_{slugify(name)}.jpg"
        local_url = fetch_wiki_image(query, fname)
        if local_url:
            c.execute("UPDATE OBJECT_KNOWLEDGE SET image_url = ? WHERE object_id = ?", (local_url, obj_id))
            print(f"  [OK] Object photo: {name}")
    conn.commit()

    # Download real photos for Parts / Components
    comps = c.execute("SELECT component_id, component_name, image_url FROM OBJECT_COMPONENTS").fetchall()
    for comp_id, cname, current_img in comps:
        if current_img and os.path.exists(os.path.join(ROOT_DIR, "frontend", current_img.lstrip("/"))):
            continue
        clean_term = cname.split("&")[0].split("(")[0].strip()
        fname = f"part_{slugify(clean_term)}.jpg"
        local_url = fetch_wiki_image(clean_term, fname)
        if local_url:
            c.execute("UPDATE OBJECT_COMPONENTS SET image_url = ? WHERE component_id = ?", (local_url, comp_id))
            print(f"  [OK] Part photo: {cname}")
    conn.commit()

    total = c.execute("SELECT COUNT(*) FROM OBJECT_KNOWLEDGE").fetchone()[0]
    conn.close()
    print(f"Done! Total objects: {total}. Real photos saved in frontend\\assets\\images\\")

if __name__ == "__main__":
    run()