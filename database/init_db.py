import sqlite3
import json
import os

DB_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "python_service", "innerforge.db"))

OBJECTS_SEED = [
    {
        "object_name": "Camera",
        "category": "Optical Imaging",
        "materials": "Polycarbonate or magnesium alloy body; optical glass with anti-reflective coating; rubber grip; steel fasteners; FR-4 and copper PCB",
        "structure_info": "Outer grip, lens mount or fixed lens, shutter button, control dials, rear display, and internal optical/sensor stack.",
        "manufacturing_steps": "1. Injection moulding or die casting of body; 2. Grinding, polishing, and coating lens glass; 3. Semiconductor CMOS sensor fabrication; 4. SMT assembly of main PCB; 5. Optical alignment, assembly, and calibration.",
        "components": [
            {"name": "Lens Assembly", "function": "Focuses light onto the sensor; controls zoom and aperture", "material": "Optical glass, plastic, metal barrel"},
            {"name": "Image Sensor (CMOS)", "function": "Converts incoming light into electrical signals", "material": "Silicon semiconductor"},
            {"name": "Image Processor", "function": "Processes sensor data into digital image files", "material": "Silicon integrated circuit"},
            {"name": "Shutter Mechanism", "function": "Controls exposure time for light capture", "material": "Metal blades, micro-actuator"},
            {"name": "Battery & Main PCB", "function": "Supplies power and interconnects electronic subsystems", "material": "Lithium-ion cell, FR-4 laminate, copper"}
        ]
    },
    {
        "object_name": "Computer",
        "category": "Desktop Computing",
        "materials": "Sheet steel or aluminum case; tempered glass side panel; FR-4 and copper motherboard; silicon chips; aluminum or copper heatsink",
        "structure_info": "Modular tower enclosure housing motherboard, CPU, RAM, storage, PSU, and cooling fans.",
        "manufacturing_steps": "1. Sheet-metal stamping and bending for case panels; 2. Semiconductor fabrication of CPU, RAM, and flash; 3. PCB fabrication and SMT population; 4. Component installation, cable routing, and power/thermal testing.",
        "components": [
            {"name": "Motherboard", "function": "Connects and coordinates communication across all hardware parts", "material": "FR-4 laminate, copper"},
            {"name": "Processor (CPU)", "function": "Executes program instructions and arithmetic logic", "material": "Silicon"},
            {"name": "Memory (RAM) & Storage", "function": "Holds active data/programs and stores files permanently", "material": "Silicon chips on PCB, flash/magnetic media"},
            {"name": "Power Supply Unit (PSU)", "function": "Converts AC mains power to regulated low-voltage DC", "material": "Copper windings, steel casing, electronics"},
            {"name": "Cooling System", "function": "Dissipates heat away from CPU and internal components", "material": "Aluminum, copper, plastic fan blades"}
        ]
    },
    {
        "object_name": "Earbuds",
        "category": "Audio Device",
        "materials": "Polycarbonate or ABS housing; silicone or foam ear tips; copper coil; small lithium battery; plated metal contacts",
        "structure_info": "Compact wireless earpieces with acoustic nozzle, touch/button controls, battery, wireless chip, and charging case.",
        "manufacturing_steps": "1. Injection moulding of earbud shells and charging case; 2. Ultrasonic welding or adhesive sealing; 3. SMT assembly of miniature circuit board; 4. Battery integration and acoustic/Bluetooth testing.",
        "components": [
            {"name": "Dynamic Driver", "function": "Converts electrical audio signals into sound waves", "material": "Diaphragm film, copper voice coil, magnet"},
            {"name": "Battery Cell", "function": "Powers each earbud between charging cycles", "material": "Small lithium-ion or lithium-polymer cell"},
            {"name": "Wireless SoC", "function": "Manages Bluetooth link and digital audio processing", "material": "Silicon integrated circuit"},
            {"name": "MEMS Microphone", "function": "Captures voice and ambient sound signals", "material": "Silicon MEMS element"},
            {"name": "Flexible PCB & Contacts", "function": "Connects internal parts and receives case charging power", "material": "Polyimide film, copper, plated metal"}
        ]
    },
    {
        "object_name": "Headphone",
        "category": "Audio Device",
        "materials": "ABS or polycarbonate cups; steel or aluminum headband; foam with synthetic leather or fabric pads; copper cable with PVC/TPE jacket",
        "structure_info": "Adjustable headband with sliders, left and right ear cups, acoustic drivers, ear pads, and wired/wireless modules.",
        "manufacturing_steps": "1. Injection moulding of ear cups and headband parts; 2. Stamping or extrusion of metal sliders/band; 3. Precision driver gluing and magnet assembly; 4. Final assembly, soldering, and acoustic testing.",
        "components": [
            {"name": "Driver Unit", "function": "Vibrates diaphragm to generate sound output", "material": "Polymer diaphragm, copper coil, magnet"},
            {"name": "Ear Pads", "function": "Provides comfort and creates an acoustic seal around ears", "material": "Foam, synthetic leather or fabric"},
            {"name": "Headband & Sliders", "function": "Supports ear cups on head and adjusts fit", "material": "Plastic, steel or aluminum"},
            {"name": "Cable / Wireless Module", "function": "Transmits audio signal and supplies power on wireless models", "material": "Copper wire, insulation, lithium cell, silicon"}
        ]
    },
    {
        "object_name": "Keyboard",
        "category": "Computer Peripheral",
        "materials": "ABS or PBT keycaps and case; POM/polycarbonate switches; steel springs; steel or aluminum plate; FR-4 controller PCB",
        "structure_info": "Outer case, tilt feet, keycap matrix, mechanical switches or membrane layers, plate, and controller PCB.",
        "manufacturing_steps": "1. Injection moulding of keycaps and enclosure; 2. Stamping or CNC cutting of switch plate; 3. SMT assembly of controller PCB; 4. Switch mounting, keycap placement, and key-matrix testing.",
        "components": [
            {"name": "Keycaps", "function": "Provides tactile surface pressed by the user", "material": "ABS or PBT plastic"},
            {"name": "Switches / Membrane", "function": "Registers key presses and closes electrical contacts", "material": "Plastic, spring steel, metal contacts / polyester"},
            {"name": "Mounting Plate", "function": "Aligns switches and adds structural rigidity", "material": "Steel or aluminum"},
            {"name": "Controller PCB & Interface", "function": "Scans key matrix and sends signals via cable or wireless link", "material": "FR-4 laminate, copper, microcontroller"}
        ]
    },
    {
        "object_name": "Laptop",
        "category": "Portable Computing",
        "materials": "Aluminum/magnesium alloy or reinforced plastic chassis; glass display panel; steel hinges; copper heat pipes; lithium battery",
        "structure_info": "Clamshell display lid joined by hinges to a base housing keyboard, touchpad, motherboard, cooling assembly, and battery.",
        "manufacturing_steps": "1. CNC machining, die casting, or injection moulding of chassis; 2. Panel fabrication and display lamination; 3. PCB fabrication and SMT assembly; 4. Thermal/battery assembly, OS imaging, and QA testing.",
        "components": [
            {"name": "Motherboard & CPU", "function": "Executes instructions and coordinates system hardware", "material": "FR-4 laminate, copper, silicon"},
            {"name": "Display Panel", "function": "Renders visual output on the upper lid", "material": "Glass, liquid-crystal or organic layers, polymer films"},
            {"name": "Battery Pack", "function": "Provides portable DC power away from mains outlet", "material": "Lithium-ion or lithium-polymer cells, casing"},
            {"name": "Cooling Module", "function": "Transfers heat away from processor and power stages", "material": "Copper heat pipes, aluminum fins, fan"},
            {"name": "Storage, Memory & Hinges", "function": "Stores data/programs and supports lid opening angle", "material": "Silicon chips, steel hinges"}
        ]
    },
    {
        "object_name": "Mouse",
        "category": "Computer Peripheral",
        "materials": "ABS plastic shell and buttons; PTFE glide feet; copper traces; silicon optical sensor; metal switch contacts",
        "structure_info": "Ergonomic top shell, left/right buttons, scroll wheel, underside PTFE feet, and internal PCB with optical sensor.",
        "manufacturing_steps": "1. Injection moulding of shell, buttons, and wheel; 2. SMT assembly of controller PCB; 3. Mounting optical sensor, micro-switches, and encoder; 4. Shell closure, PTFE feet attachment, and tracking test.",
        "components": [
            {"name": "Optical Sensor", "function": "Images surface texture to track pointer movement", "material": "Silicon image sensor, LED/laser optics"},
            {"name": "Micro-Switches", "function": "Registers left, right, and side button clicks", "material": "Plastic housing, metal contact leaves"},
            {"name": "Scroll Wheel & Encoder", "function": "Detects rotational scroll steps", "material": "Plastic wheel, rotary encoder"},
            {"name": "Controller PCB & Link", "function": "Processes inputs and communicates via cable or wireless receiver", "material": "FR-4 laminate, copper, radio/MCU"}
        ]
    },
    {
        "object_name": "Projector",
        "category": "Display & Optics",
        "materials": "Plastic housing; optical glass lenses and mirrors; aluminum heatsink; lamp, LED, or laser light source; silicon imaging chip",
        "structure_info": "Enclosed chassis with projection lens, focus/zoom rings, vents, input ports, light source, optical engine, and main board.",
        "manufacturing_steps": "1. Injection moulding of outer housing; 2. Grinding, polishing, and coating optical glass; 3. Precision optical engine alignment; 4. SMT board assembly, cooling integration, and focus/brightness calibration.",
        "components": [
            {"name": "Light Source", "function": "Generates high-intensity illumination for projection", "material": "Lamp, LED, or laser module"},
            {"name": "Imaging Device", "function": "Modulates light to form the projected image frame", "material": "Silicon DLP chip or LCD panels"},
            {"name": "Optical Engine & Lens", "function": "Directs, colors, and focuses light onto a screen", "material": "Glass lenses, mirrors, filters/color wheel"},
            {"name": "Cooling & Main Board", "function": "Removes lamp/chip heat and drives video/power electronics", "material": "Aluminum heatsinks, fans, FR-4, silicon"}
        ]
    },
    {
        "object_name": "Smartphone",
        "category": "Consumer Electronics",
        "materials": "Aluminum or stainless steel frame; aluminosilicate cover glass; silicon SoC; FR-4/HDI PCB; copper traces; lithium-polymer battery",
        "structure_info": "Front touch display, internal mid-frame, main logic board, battery pack, camera modules, antennas, and rear cover.",
        "manufacturing_steps": "1. CNC machining or die casting of frame and glass strengthening; 2. Display lamination and SMT logic board assembly; 3. Camera, battery, and antenna integration; 4. Sealing, calibration, and functional testing.",
        "components": [
            {"name": "Display & Touch Layer", "function": "Displays visual interface and detects touch input", "material": "Aluminosilicate glass, OLED/LCD layers, conductors"},
            {"name": "System-on-Chip & Main Board", "function": "Runs operating system, apps, and memory operations", "material": "Silicon, FR-4 or HDI laminate, copper"},
            {"name": "Battery", "function": "Supplies rechargeable power to the device", "material": "Lithium-polymer pouch cell"},
            {"name": "Camera Modules", "function": "Captures still images and video streams", "material": "Optical glass lenses, silicon CMOS sensor, actuator"},
            {"name": "Antennas, Radios & Haptics", "function": "Handles cellular/Wi-Fi/BT/GPS, audio, and vibration", "material": "Metal traces, silicon chips, magnets, coils"}
        ]
    },
    {
        "object_name": "Watch",
        "category": "Horology & Wearables",
        "materials": "Stainless steel, brass, or plastic case; mineral glass, sapphire, or acrylic crystal; leather/silicone/metal strap; steel/brass movement",
        "structure_info": "Watch case, crystal cover, dial and hands, crown, case back, strap lugs, and quartz or mechanical movement.",
        "manufacturing_steps": "1. Machining, stamping, or casting of case and strap parts; 2. Fabrication/assembly of quartz module or mechanical gear train; 3. Casing dial, hands, movement, and crystal; 4. Water-resistance and accuracy testing.",
        "components": [
            {"name": "Movement / Gear Train", "function": "Measures time intervals and drives watch hands", "material": "Quartz module or steel/brass gears and springs"},
            {"name": "Quartz / Escapement", "function": "Regulates timekeeping frequency or energy release", "material": "Quartz crystal & silicon IC / spring steel & brass"},
            {"name": "Dial, Hands & Crystal", "function": "Displays time legibly and protects the watch face", "material": "Metal/plastic dial, luminous paint, glass/sapphire"},
            {"name": "Case & Strap", "function": "Protects movement and secures watch on the wrist", "material": "Stainless steel/plastic, leather/silicone/metal"}
        ]
    }
]

def init_db(db_path=DB_PATH):
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    conn = sqlite3.connect(db_path)
    c = conn.cursor()

    c.execute("""
        CREATE TABLE IF NOT EXISTS OBJECT_KNOWLEDGE (
            object_id INTEGER PRIMARY KEY AUTOINCREMENT,
            object_name TEXT UNIQUE NOT NULL,
            category TEXT NOT NULL,
            materials TEXT NOT NULL,
            structure_info TEXT NOT NULL,
            manufacturing_steps TEXT NOT NULL,
            alignment_order TEXT NOT NULL
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS OBJECT_COMPONENTS (
            component_id INTEGER PRIMARY KEY AUTOINCREMENT,
            object_id INTEGER NOT NULL,
            component_name TEXT NOT NULL,
            function TEXT NOT NULL,
            material TEXT NOT NULL,
            FOREIGN KEY (object_id) REFERENCES OBJECT_KNOWLEDGE(object_id) ON DELETE CASCADE
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS SEARCH_LOG (
            search_id INTEGER PRIMARY KEY AUTOINCREMENT,
            search_text TEXT NOT NULL,
            object_id INTEGER,
            matched_name TEXT,
            search_date TEXT NOT NULL,
            FOREIGN KEY (object_id) REFERENCES OBJECT_KNOWLEDGE(object_id)
        )
    """)

    c.execute("SELECT COUNT(*) FROM OBJECT_KNOWLEDGE")
    if c.fetchone()[0] == 0:
        for obj in OBJECTS_SEED:
            alignment = []
            for idx, comp in enumerate(obj["components"], start=1):
                alignment.append({
                    "step": idx,
                    "layer": comp["name"],
                    "material": comp["material"],
                    "method": f"Aligned stage {idx} - {comp['function']}"
                })
            c.execute("""
                INSERT INTO OBJECT_KNOWLEDGE
                (object_name, category, materials, structure_info, manufacturing_steps, alignment_order)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                obj["object_name"],
                obj["category"],
                obj["materials"],
                obj["structure_info"],
                obj["manufacturing_steps"],
                json.dumps(alignment)
            ))
            obj_id = c.lastrowid
            for comp in obj["components"]:
                c.execute("""
                    INSERT INTO OBJECT_COMPONENTS (object_id, component_name, function, material)
                    VALUES (?, ?, ?, ?)
                """, (obj_id, comp["name"], comp["function"], comp["material"]))

    conn.commit()
    conn.close()

if __name__ == "__main__":
    init_db()
    print(f"Initialized SQLite database at {DB_PATH}")