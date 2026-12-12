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

MEGA_OBJECTS = [
    # --- AVIATION / AIR ---
    {
        "object_name": "Fighter Jet",
        "category": "Military & Aviation",
        "wiki": "Lockheed Martin F-22 Raptor",
        "materials": "Carbon-fiber composite skin; titanium alloy airframe bulkheads; radar-absorbent coating; nickel superalloy afterburning turbofan; polycarbonate canopy",
        "structure_info": "Supersonic stealth-shaped airframe integrating a twin/single afterburning jet engine, AESA nose radar, fly-by-wire avionics, ejection cockpit, and internal weapon bays.",
        "manufacturing_steps": "1. Autoclave curing of carbon-composite stealth skin panels; 2. 5-axis CNC machining of titanium load-bearing bulkheads; 3. Installing afterburning turbofan engine and AESA radar; 4. Integrating avionics, ejection seat, and flight-test certification.",
        "components": [
            {"name": "Afterburning Turbofan Engine", "wiki": "Afterburner", "function": "Generates supersonic thrust with variable exhaust nozzle", "material": "Nickel superalloy, titanium"},
            {"name": "AESA Nose Radar", "wiki": "Active electronically scanned array", "function": "Detects and tracks airborne and ground targets at long range", "material": "Gallium nitride T/R modules, silicon"},
            {"name": "Cockpit & Ejection Seat", "wiki": "Ejection seat", "function": "Houses pilot HUD controls and rocket-assisted escape system", "material": "Polycarbonate canopy, aluminum, composite"},
            {"name": "Stealth Composite Airframe", "wiki": "Stealth aircraft", "function": "Minimizes radar signature while withstanding high-G maneuvers", "material": "Carbon-fiber composite, titanium, RAM coating"},
            {"name": "Flight Control Surfaces", "wiki": "Flight control surfaces", "function": "Steers pitch, roll, and yaw via hydraulic/electric actuators", "material": "Composite honeycomb, titanium hinges"}
        ]
    },
    {
        "object_name": "Helicopter",
        "category": "Aviation",
        "wiki": "Helicopter",
        "materials": "Aluminum and carbon-fiber fuselage; fiberglass/titanium main rotor blades; hardened steel transmission gears; turboshaft alloy engine; acrylic canopy",
        "structure_info": "Vertical-lift aircraft driven by a top main rotor assembly, swashplate pitch controller, main gearbox, turboshaft engine, and anti-torque tail rotor.",
        "manufacturing_steps": "1. Riveting aluminum fuselage and bonding composite tailboom; 2. Molding and balancing composite main rotor blades; 3. Precision machining of main transmission and swashplate; 4. Installing turboshaft engine, avionics, and hover flight testing.",
        "components": [
            {"name": "Main Rotor Blades", "wiki": "Helicopter rotor", "function": "Generates vertical lift and directional thrust by spinning airfoils", "material": "Carbon/fiberglass composite, titanium leading edge"},
            {"name": "Swashplate Assembly", "wiki": "Swashplate (aeronautics)", "function": "Translates pilot stick inputs into blade pitch angles", "material": "Forged aluminum, hardened steel bearings"},
            {"name": "Turboshaft Engine & Gearbox", "wiki": "Turboshaft", "function": "Converts jet fuel into high-torque rotor shaft rotation", "material": "Nickel superalloy, case-hardened steel gears"},
            {"name": "Tail Rotor", "wiki": "Tail rotor", "function": "Counters main rotor torque and controls yaw direction", "material": "Composite blades, aluminum hub"}
        ]
    },
    {
        "object_name": "Commercial Airliner",
        "category": "Aviation",
        "wiki": "Airliner",
        "materials": "Aluminum-lithium alloy or CFRP composite fuselage; high-bypass turbofan engines; titanium landing gear; multi-layer acrylic cabin windows",
        "structure_info": "Pressurized cylindrical fuselage with swept fuel-carrying wings, twin under-wing turbofans, glass-cockpit flight deck, and retractable tricycle landing gear.",
        "manufacturing_steps": "1. Building fuselage barrels and swept wing boxes; 2. Final assembly line joining of fuselage, wings, and tail; 3. Installing turbofan engines, hydraulics, and flight deck; 4. Cabin outfitting, pressurization, and flight certification.",
        "components": [
            {"name": "Pressurized Fuselage", "wiki": "Fuselage", "function": "Carries passengers and cargo safely at high altitude", "material": "Carbon-fiber composite or aluminum alloy"},
            {"name": "High-Bypass Turbofan", "wiki": "Turbofan", "function": "Provides fuel-efficient long-range propulsion", "material": "Titanium fan, nickel superalloy core"},
            {"name": "Swept Wings & Fuel Tanks", "wiki": "Wing", "function": "Generates aerodynamic lift and stores aviation fuel", "material": "Aluminum-lithium spars, composite skin"},
            {"name": "Retractable Landing Gear", "wiki": "Landing gear", "function": "Absorbs touchdown impact and supports ground taxiing", "material": "Ultra-high-strength titanium & steel, rubber tires"}
        ]
    },
    # --- MILITARY ---
    {
        "object_name": "Main Battle Tank",
        "category": "Military & Aviation",
        "wiki": "Main battle tank",
        "materials": "Rolled homogeneous steel & composite ceramic armor; depleted-uranium/tungsten layers; forged steel cannon barrel; rubber-padded steel tracks; multi-fuel turbine/diesel engine",
        "structure_info": "Heavy armored tracked vehicle with sloped hull, 360-degree stabilized turret, smoothbore main gun, fire-control optics, and torsion-bar suspension.",
        "manufacturing_steps": "1. Welding heavy armored hull and modular composite armor arrays; 2. Forging and autofrettaging the smoothbore cannon barrel; 3. Installing gas-turbine or V12 diesel powerpack and tracks; 4. Mounting stabilized turret, thermal optics, and firing trials.",
        "components": [
            {"name": "Composite Armor Hull", "wiki": "Composite armour", "function": "Deflects and absorbs kinetic and explosive impacts", "material": "Hardened steel, ceramic plates, Kevlar spall liner"},
            {"name": "Smoothbore Main Cannon", "wiki": "Tank gun", "function": "Fires high-velocity armor-piercing rounds accurately", "material": "Forged chrome-lined alloy steel"},
            {"name": "Stabilized Turret & Optics", "wiki": "Gun turret", "function": "Rotates gun 360 degrees with thermal/laser targeting", "material": "Armored steel, germanium thermal optics, gyroscopes"},
            {"name": "Caterpillar Tracks & Powerpack", "wiki": "Continuous track", "function": "Distributes 60+ ton weight across mud and rough terrain", "material": "Manganese steel track links, V12 diesel/turbine engine"}
        ]
    },
    {
        "object_name": "Military Radar System",
        "category": "Military & Aviation",
        "wiki": "Radar",
        "materials": "Aluminum waveguide antenna array; gallium nitride RF amplifiers; fiberglass radome; high-speed FPGA signal processors; ruggedized steel pedestal",
        "structure_info": "Long-range electromagnetic detection unit with phased-array or rotating antenna, RF transmitter/receiver modules, signal processor, and command console.",
        "manufacturing_steps": "1. Fabricating phased-array T/R semiconductor modules; 2. Machining precision aluminum antenna array and pedestal; 3. Integrating high-speed DSP/FPGA signal processing racks; 4. Anechoic chamber RF calibration and field testing.",
        "components": [
            {"name": "Phased-Array Antenna", "wiki": "Phased array", "function": "Steers radio beams electronically to scan the sky", "material": "Aluminum waveguides, copper dipoles, GaN modules"},
            {"name": "RF Transmitter & Receiver", "wiki": "Radio transmitter", "function": "Generates high-power microwave pulses and captures echoes", "material": "Gallium nitride semiconductors, coaxial waveguides"},
            {"name": "Signal Processor (DSP/FPGA)", "wiki": "Digital signal processor", "function": "Filters clutter and calculates target speed and altitude", "material": "Silicon FPGAs, multi-layer FR-4 PCB"},
            {"name": "Protective Radome", "wiki": "Radome", "function": "Shields antenna from weather while staying transparent to RF", "material": "Fiberglass/PTFE composite shell"}
        ]
    },
    {
        "object_name": "Submarine",
        "category": "Military & Aviation",
        "wiki": "Submarine",
        "materials": "HY-80/HY-100 high-yield alloy steel pressure hull; anechoic rubber acoustic tiles; bronze/composite skewback propeller; lithium/nuclear powerplant; sonar ceramics",
        "structure_info": "Double-hull underwater vessel with cylindrical pressure hull, ballast tanks for diving, conning tower (sail), bow sonar dome, and quiet propulsion.",
        "manufacturing_steps": "1. Rolling and welding thick high-yield steel pressure hull rings; 2. Installing propulsion reactor/diesel-electric drive and ballast tanks; 3. Mounting sonar arrays, periscope mast, and control room; 4. Applying anechoic tiles and deep-dive sea trials.",
        "components": [
            {"name": "Pressure Hull", "wiki": "Submarine hull", "function": "Withstands crushing deep-ocean water pressure", "material": "High-yield HY-80/HY-100 steel or titanium"},
            {"name": "Ballast Tanks", "wiki": "Ballast tank", "function": "Floods with seawater to dive and blows air to surface", "material": "Marine-grade steel tanks, high-pressure air valves"},
            {"name": "Bow Sonar Array", "wiki": "Sonar", "function": "Detects underwater objects and ships via sound waves", "material": "Piezoelectric ceramic transducers, composite dome"},
            {"name": "Propulsion & Quiet Propeller", "wiki": "Marine propulsion", "function": "Drives submarine silently with minimal cavitation noise", "material": "Nuclear/diesel-electric drive, bronze-nickel propeller"}
        ]
    },
    # --- MECHANICAL ---
    {
        "object_name": "Industrial Robot Arm",
        "category": "Mechanical",
        "wiki": "Industrial robot",
        "materials": "Cast aluminum and ductile iron linkages; precision steel harmonic drives; copper-wound AC servo motors; optical encoders; braided flex cables",
        "structure_info": "6-axis articulated mechanical arm with heavy floor base, shoulder/elbow/wrist joints powered by servo motors, and interchangeable end-effector tool.",
        "manufacturing_steps": "1. Sand casting and precision CNC machining of arm segments; 2. Assembling zero-backlash harmonic/cycloidal gearboxes; 3. Installing AC servo motors, encoders, and internal wiring; 4. Kinematic calibration and repeatability testing.",
        "components": [
            {"name": "AC Servo Motors", "wiki": "Servomotor", "function": "Provides high-precision torque at each robot joint", "material": "Copper windings, neodymium magnets, steel rotor"},
            {"name": "Harmonic Drive Gearbox", "wiki": "Strain wave gearing", "function": "Multiplies motor torque with zero backlash accuracy", "material": "Hardened alloy steel flexspline and circular spline"},
            {"name": "Articulated Arm Linkages", "wiki": "Robotic arm", "function": "Provides rigid 6-axis reach for welding or assembly", "material": "Cast aluminum alloy, ductile iron"},
            {"name": "End-Effector & Controller", "wiki": "Robot end effector", "function": "Grips, welds, or paints parts under PLC/computer control", "material": "Machined steel gripper, industrial FR-4 PLC"}
        ]
    },
    {
        "object_name": "Wind Turbine",
        "category": "Mechanical",
        "wiki": "Wind turbine",
        "materials": "Fiberglass/carbon-fiber blades with balsa core; tubular painted steel tower; cast iron nacelle bedplate; copper-wound generator; hardened steel planetary gears",
        "structure_info": "Tall tubular tower topped by a yawing nacelle housing the rotor hub, aerodynamic blades, step-up gearbox, electrical generator, and transformer.",
        "manufacturing_steps": "1. Vacuum-infusing fiberglass and epoxy into giant blade molds; 2. Rolling and welding steel tower sections; 3. Assembling nacelle gearbox, generator, and yaw brakes; 4. Crane erection on concrete foundation and grid commissioning.",
        "components": [
            {"name": "Aerodynamic Rotor Blades", "wiki": "Wind turbine design", "function": "Captures wind kinetic energy to spin the central hub", "material": "Fiberglass/carbon composite, epoxy resin, balsa core"},
            {"name": "Step-Up Planetary Gearbox", "wiki": "Epicyclic gearing", "function": "Increases slow blade RPM to generator speed", "material": "Case-hardened alloy steel gears, cast iron housing"},
            {"name": "Electrical Generator", "wiki": "Electric generator", "function": "Converts mechanical shaft rotation into AC grid power", "material": "Copper stator coils, silicon steel, permanent magnets"},
            {"name": "Tubular Steel Tower", "wiki": "Wind turbine", "function": "Elevates rotor into stronger, smoother high-altitude winds", "material": "Rolled structural steel with anti-corrosion coating"}
        ]
    },
    {
        "object_name": "Hydraulic Excavator",
        "category": "Mechanical",
        "wiki": "Excavator",
        "materials": "High-tensile structural steel boom and arm; chrome-plated hydraulic cylinders; cast iron counterweight; manganese steel bucket teeth; diesel engine",
        "structure_info": "Tracked undercarriage supporting a 360-degree rotating cab, diesel engine, high-pressure hydraulic pump, articulated boom/stick, and digging bucket.",
        "manufacturing_steps": "1. Robotic welding of heavy steel undercarriage, boom, and bucket; 2. Honing and chrome-plating high-pressure hydraulic cylinders; 3. Installing diesel engine, axial-piston hydraulic pump, and cab; 4. Hydraulic pressure, swing, and digging load testing.",
        "components": [
            {"name": "Hydraulic Cylinders & Pump", "wiki": "Hydraulic cylinder", "function": "Converts pressurized hydraulic oil into massive digging force", "material": "Chrome-plated alloy steel rods, cast iron pump"},
            {"name": "Articulated Boom & Bucket", "wiki": "Bucket (machine part)", "function": "Reaches, scoops, and lifts heavy earth and rock", "material": "High-tensile welded steel, wear-resistant manganese teeth"},
            {"name": "Slew Ring & Rotating Cab", "wiki": "Slewing bearing", "function": "Allows full 360-degree upper house rotation", "material": "Hardened steel gear ring, safety glass ROPS cab"},
            {"name": "Diesel Engine & Tracks", "wiki": "Diesel engine", "function": "Powers hydraulic pumps and drives crawler tracks", "material": "Cast iron/steel diesel engine, heavy steel tracks"}
        ]
    },
    {
        "object_name": "Manual Gearbox (Transmission)",
        "category": "Mechanical",
        "wiki": "Manual transmission",
        "materials": "Die-cast aluminum casing; carburized alloy steel helical gears; brass synchronizer rings; forged steel input/output shafts; ball and roller bearings",
        "structure_info": "Multi-shaft geared housing that connects engine clutch to driveshaft, allowing the driver to select gear ratios via shift forks and synchronizers.",
        "manufacturing_steps": "1. Die casting and CNC boring of aluminum transmission casing; 2. Gear hobbing, heat-treating, and precision grinding of helical gears; 3. Assembling shafts, brass synchromesh rings, and shift forks; 4. Oil filling and NVH spin-rig testing.",
        "components": [
            {"name": "Helical Gear Sets", "wiki": "Gear", "function": "Multiplies engine torque or overdrive speed quietly", "material": "Case-hardened nickel-chromium alloy steel"},
            {"name": "Synchronizer Rings", "wiki": "Manual transmission", "function": "Matches gear speeds smoothly before engagement", "material": "Forged brass or sintered bronze"},
            {"name": "Input & Output Shafts", "wiki": "Drive shaft", "function": "Transfers rotational power from clutch to differential", "material": "Forged high-tensile steel"},
            {"name": "Shift Forks & Casing", "wiki": "Gear stick", "function": "Moves sliding collars to select gears inside oil-tight case", "material": "Forged steel/aluminum forks, die-cast aluminum case"}
        ]
    },
    # --- AUTOMOBILES ---
    {
        "object_name": "Formula 1 Race Car",
        "category": "Cars",
        "wiki": "Formula One car",
        "materials": "Carbon-fiber monocoque survival cell; titanium Halo cockpit guard; 1.6L V6 turbo-hybrid power unit; carbon-carbon brakes; magnesium wheels",
        "structure_info": "Open-wheel aerodynamic race car built around a rigid carbon survival tub, ground-effect floor, multi-element wings, and hybrid V6 engine.",
        "manufacturing_steps": "1. Laying pre-preg carbon sheets and autoclave curing the monocoque; 2. Machining titanium suspension and 8-speed seamless gearbox; 3. Installing 1.6L V6 turbo-hybrid MGU-K/MGU-H power unit; 4. Wind-tunnel aero verification and track shakedown.",
        "components": [
            {"name": "Carbon-Fiber Monocoque & Halo", "wiki": "Halo (safety device)", "function": "Protects driver in extreme crashes while staying ultra-light", "material": "Carbon-fiber honeycomb, Grade-5 titanium Halo"},
            {"name": "V6 Turbo-Hybrid Power Unit", "wiki": "Formula One engines", "function": "Combines 1.6L V6 turbo with electric energy recovery", "material": "Aluminum alloy, titanium, lithium-ion ERS battery"},
            {"name": "Front & Rear Aero Wings", "wiki": "Spoiler (car)", "function": "Generates massive downforce to glue tires to the track", "material": "Autoclave-cured carbon fiber"},
            {"name": "Carbon-Carbon Disc Brakes", "wiki": "Brake", "function": "Delivers 5G+ braking force at temperatures over 1,000 C", "material": "Carbon-carbon composite rotors and pads"}
        ]
    },
    {
        "object_name": "Diesel Semi-Truck",
        "category": "Automobiles",
        "wiki": "Semi-trailer truck",
        "materials": "High-strength steel ladder frame; cast iron inline-6 turbo diesel engine; aluminum cab/fuel tanks; pneumatic air brake lines; heavy-duty steel leaf/air springs",
        "structure_info": "Heavy commercial tractor unit with steel ladder chassis, high-torque turbo-diesel engine, sleeper cab, air-brake system, and fifth-wheel trailer hitch.",
        "manufacturing_steps": "1. Stamping and bolting heavy C-channel steel frame rails; 2. Installing inline-6 turbo-diesel engine and 10-18 speed transmission; 3. Mounting cab, pneumatic air brakes, and tandem drive axles; 4. Load, brake, and emissions testing.",
        "components": [
            {"name": "Turbo-Diesel Inline-6 Engine", "wiki": "Diesel engine", "function": "Generates massive low-RPM torque for hauling 40-ton loads", "material": "Compacted graphite iron block, forged steel crank"},
            {"name": "Pneumatic Air Brake System", "wiki": "Air brake (road vehicle)", "function": "Uses compressed air for fail-safe tractor and trailer braking", "material": "Steel air tanks, cast iron drums/discs, rubber hoses"},
            {"name": "Steel Ladder Chassis", "wiki": "Vehicle frame", "function": "Carries heavy vertical and torsional cargo loads", "material": "Heat-treated high-strength steel rails"},
            {"name": "Fifth-Wheel Coupling", "wiki": "Fifth-wheel coupling", "function": "Locks and pivots heavy semi-trailers behind the tractor", "material": "Cast alloy steel plate and locking jaws"}
        ]
    },
    # --- ELECTRONICS ---
    {
        "object_name": "Gaming Console",
        "category": "Everyday Electronics",
        "wiki": "Video game console",
        "materials": "ABS molded outer shell; custom silicon APU (CPU+GPU); copper vapor-chamber/liquid-metal cooler; NVMe SSD flash; FR-4 multi-layer motherboard",
        "structure_info": "High-performance living-room computer combining a custom unified APU, ultra-fast SSD, large centrifugal cooling fan, and internal power supply.",
        "manufacturing_steps": "1. Semiconductor fabrication of custom APU and GDDR6 memory; 2. High-density SMT assembly of motherboard and NVMe SSD; 3. Mounting liquid-metal heatsink, blower fan, and PSU; 4. Enclosure assembly, firmware install, and thermal burn-in.",
        "components": [
            {"name": "Custom Gaming APU (CPU+GPU)", "wiki": "Accelerated processing unit", "function": "Renders real-time 4K 3D graphics and game physics", "material": "Silicon die, GDDR6 unified memory"},
            {"name": "Vapor-Chamber & Blower Fan", "wiki": "Heat sink", "function": "Removes 200W+ of heat quietly during long gaming sessions", "material": "Copper heat pipes, aluminum fins, liquid-metal TIM"},
            {"name": "High-Speed NVMe SSD", "wiki": "Solid-state drive", "function": "Loads huge game worlds in seconds", "material": "3D NAND silicon flash, controller IC"},
            {"name": "Wireless Controller & I/O", "wiki": "Game controller", "function": "Captures precise player input with haptic feedback", "material": "ABS plastic, Hall/potentiometer sticks, voice-coil haptics"}
        ]
    },
    {
        "object_name": "VR Headset",
        "category": "Everyday Electronics",
        "wiki": "Virtual reality headset",
        "materials": "Polycarbonate front visor; dual high-PPI OLED/LCD micro-displays; pancake/Fresnel optical lenses; silicon XR processor; breathable foam facial interface",
        "structure_info": "Head-mounted stereoscopic display combining dual close-range lenses, outward tracking cameras, IMU motion sensors, spatial speakers, and onboard battery.",
        "manufacturing_steps": "1. Precision molding of multi-element pancake/Fresnel optical lenses; 2. Cleanroom alignment of dual high-resolution displays; 3. SMT assembly of XR processor, IMU, and tracking cameras; 4. Optical calibration, strap assembly, and comfort testing.",
        "components": [
            {"name": "Dual Micro-Displays", "wiki": "Head-mounted display", "function": "Displays separate left/right eye images for 3D depth", "material": "Glass, OLED/fast-switch LCD panels"},
            {"name": "Pancake / Fresnel Lenses", "wiki": "Fresnel lens", "function": "Focuses close screens cleanly across wide field of view", "material": "Optical-grade polycarbonate/PMMA with coatings"},
            {"name": "Inside-Out Tracking Cameras", "wiki": "Positional tracking", "function": "Maps room boundaries and tracks hand/head movement", "material": "CMOS camera sensors, MEMS gyroscope/accelerometer"},
            {"name": "XR Processor & Battery", "wiki": "System on a chip", "function": "Renders standalone VR environments without cables", "material": "Silicon XR SoC, lithium-ion battery pack"}
        ]
    },
    {
        "object_name": "Solar Panel",
        "category": "Everyday Electronics",
        "wiki": "Solar panel",
        "materials": "Tempered low-iron glass; EVA encapsulant film; monocrystalline silicon wafers; silver busbars; Tedlar polymer backsheet; anodized aluminum frame",
        "structure_info": "Weatherproof laminated photovoltaic sandwich that captures sunlight through anti-reflective glass onto interconnected silicon cells to generate DC electricity.",
        "manufacturing_steps": "1. Slicing and doping monocrystalline silicon ingots into wafers; 2. Soldering silicon cells into series strings with silver ribbons; 3. Vacuum heat-laminating glass, EVA film, cells, and backsheet; 4. Clamping aluminum frame, attaching junction box, and flash testing.",
        "components": [
            {"name": "Tempered Low-Iron Glass", "wiki": "Tempered glass", "function": "Protects cells from hail and weather while maximizing light", "material": "Anti-reflective tempered low-iron glass"},
            {"name": "Monocrystalline Silicon Cells", "wiki": "Solar cell", "function": "Converts sunlight photons directly into DC electricity", "material": "Doped crystalline silicon wafers, silver busbars"},
            {"name": "EVA Encapsulant & Backsheet", "wiki": "Ethylene-vinyl acetate", "function": "Seals cells completely against moisture and UV aging", "material": "EVA polymer film, Tedlar insulating sheet"},
            {"name": "Aluminum Frame & Junction Box", "wiki": "Photovoltaic system", "function": "Provides structural mounting strength and MC4 output cables", "material": "Anodized aluminum, bypass diodes, copper cables"}
        ]
    }
]

PART_WIKI_FALLBACKS = {
    "lens": "Camera lens", "sensor": "Image sensor", "processor": "Microprocessor",
    "shutter": "Shutter (photography)", "battery": "Lithium-ion battery", "pcb": "Printed circuit board",
    "motherboard": "Motherboard", "memory": "Random-access memory", "power supply": "Power supply unit",
    "cooling": "Computer cooling", "driver": "Loudspeaker", "wireless": "Bluetooth",
    "microphone": "Microphone", "ear pad": "Headphones", "headband": "Headphones",
    "cable": "Electrical cable", "keycap": "Keycap", "switch": "Computer keyboard",
    "plate": "Computer keyboard", "display": "OLED", "hinge": "Hinge",
    "optical": "Optical mouse", "scroll": "Scroll wheel", "light source": "Projector",
    "imaging": "Digital Light Processing", "camera": "Camera module", "antenna": "Antenna (radio)",
    "movement": "Movement (clockwork)", "quartz": "Quartz clock", "dial": "Clock face",
    "case": "Watch", "engine": "Internal combustion engine", "piston": "Piston",
    "crankshaft": "Crankshaft", "cylinder": "Cylinder head", "lubrication": "Radiator",
    "bms": "Battery management system", "busbar": "Busbar", "brake": "Disc brake",
    "caliper": "Disc brake", "liner": "Tire", "tread": "Tread", "belt": "Tire",
    "pulley": "Alternator", "stator": "Stator", "rectifier": "Rectifier",
    "regulator": "Voltage regulator", "backlight": "Backlight", "magnetron": "Cavity magnetron",
    "transformer": "Transformer", "waveguide": "Waveguide", "compressor": "Gas compressor",
    "condenser": "Condenser (heat transfer)", "evaporator": "Evaporator", "insulation": "Thermal insulation",
    "inverter": "Power inverter", "router": "Wireless router", "ethernet": "Ethernet",
    "diffuser": "LED lamp", "heatsink": "Heat sink", "kettle": "Electric kettle",
    "heating": "Heating element", "thermostat": "Bimetallic strip", "drum": "Washing machine",
    "motor": "Electric motor", "gearbox": "Transmission (mechanical device)", "suspension": "Suspension (vehicle)",
    "wheel": "Alloy wheel", "fork": "Motorcycle fork", "chain": "Roller chain",
    "exhaust": "Exhaust system", "camshaft": "Camshaft", "spark": "Spark plug",
    "turbine": "Turbocharger", "wastegate": "Wastegate", "fan": "Turbofan",
    "combustion": "Combustor", "propeller": "Quadcopter", "gimbal": "Gimbal",
    "hotend": "3D printing", "stepper": "Stepper motor", "build plate": "3D printing"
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
            f"&gsrsearch={search_q}&gsrlimit=2&prop=pageimages&pithumbsize=500&format=json"
        )
        req = urllib.request.Request(api_url, headers=headers)
        with urllib.request.urlopen(req, timeout=8) as resp:
            data = json.loads(resp.read().decode("utf-8"))

        pages = data.get("query", {}).get("pages", {})
        img_url = None
        for p in sorted(pages.values(), key=lambda x: x.get("index", 99)):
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

    added = 0
    for obj in MEGA_OBJECTS:
        exists = c.execute("SELECT object_id FROM OBJECT_KNOWLEDGE WHERE object_name = ?", (obj["object_name"],)).fetchone()
        if exists:
            continue

        obj_img = fetch_wiki_image(obj["wiki"], f"obj_{slugify(obj['object_name'])}.jpg")
        alignment = [
            {"step": idx, "layer": comp["name"], "material": comp["material"], "method": f"Stage {idx} - {comp['function']}"}
            for idx, comp in enumerate(obj["components"], start=1)
        ]
        c.execute("""
            INSERT INTO OBJECT_KNOWLEDGE
            (object_name, category, materials, structure_info, manufacturing_steps, alignment_order, image_url)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (obj["object_name"], obj["category"], obj["materials"], obj["structure_info"], obj["manufacturing_steps"], json.dumps(alignment), obj_img))
        obj_id = c.lastrowid
        print(f"  [+] Added {obj['object_name']} ({'photo OK' if obj_img else 'blueprint'})")

        for comp in obj["components"]:
            c_img = fetch_wiki_image(comp["wiki"], f"part_{slugify(comp['name'])}.jpg")
            c.execute("""
                INSERT INTO OBJECT_COMPONENTS (object_id, component_name, function, material, image_url)
                VALUES (?, ?, ?, ?, ?)
            """, (obj_id, comp["name"], comp["function"], comp["material"], c_img))
        added += 1
    conn.commit()

    # Backfill any existing parts that still have empty image_url
    missing_parts = c.execute("SELECT component_id, component_name FROM OBJECT_COMPONENTS WHERE image_url IS NULL OR image_url = ''").fetchall()
    filled = 0
    for comp_id, cname in missing_parts:
        low = cname.lower()
        wiki_q = None
        for key, val in PART_WIKI_FALLBACKS.items():
            if key in low:
                wiki_q = val
                break
        if not wiki_q:
            wiki_q = cname.split("&")[0].split("(")[0].strip()
        url = fetch_wiki_image(wiki_q, f"part_{slugify(wiki_q)}.jpg")
        if url:
            c.execute("UPDATE OBJECT_COMPONENTS SET image_url = ? WHERE component_id = ?", (url, comp_id))
            filled += 1
    conn.commit()

    total = c.execute("SELECT COUNT(*) FROM OBJECT_KNOWLEDGE").fetchone()[0]
    total_parts = c.execute("SELECT COUNT(*) FROM OBJECT_COMPONENTS").fetchone()[0]
    parts_with_img = c.execute("SELECT COUNT(*) FROM OBJECT_COMPONENTS WHERE image_url != '' AND image_url IS NOT NULL").fetchone()[0]
    conn.close()
    print(f"Done! Added {added} new objects (Total: {total}). Backfilled {filled} part photos ({parts_with_img}/{total_parts} parts now have real photos).")

if __name__ == "__main__":
    run()