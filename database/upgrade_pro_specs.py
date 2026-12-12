import sqlite3
import json
import os
import sys

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from database.init_db import init_db, DB_PATH

PRO_DOSSIERS = {
    "Fighter Jet": {
        "engineering_specs": {
            "operating_env": "-55 C to +150 C skin temp | Up to 9G maneuvers | Mach 2.0+ airflow",
            "key_metric": "Thrust-to-weight > 1.0 | Radar cross-section minimized via edge alignment",
            "trade_off": "Stealth internal weapon bays and RAM coatings increase airframe weight and maintenance hours.",
            "failure_modes": "Thermal fatigue on turbine blades, delamination of RAM skin, hydraulic actuator wear.",
            "material_matrix": [
                {"material": "Carbon-Fiber Composite (CFRP)", "grade": "IM7 / Bismaleimide (BMI)", "spec": "Density 1.58 g/cm3 | Tensile ~2,500 MPa", "limit": "Service temp up to 230 C", "reason": "High stiffness-to-weight and radar-shaping moldability"},
                {"material": "Titanium Alloy", "grade": "Ti-6Al-4V (Grade 5)", "spec": "Density 4.43 g/cm3 | Yield 880 MPa", "limit": "Up to 400 C continuous", "reason": "Carries extreme wing-root & engine-bay loads without galvanic corrosion against carbon"},
                {"material": "Nickel Superalloy", "grade": "Inconel 718 / CMSX-4", "spec": "Single-crystal creep resistant", "limit": "Up to 1,100 C (with film cooling)", "reason": "Survives afterburner turbine temperatures without stretching"}
            ]
        },
        "detailed_manufacturing": [
            {"stage": 1, "title": "Automated Fiber Placement & Autoclave Cure", "equipment": "Multi-axis AFP Robot & Pressurized Autoclave", "parameters": "180-200 C | 6.5 bar pressure | 6-8 hr cure", "description": "Carbon pre-preg tape is laid at exact 0/45/90-degree ply angles onto invar molds and cured under vacuum to eliminate air voids.", "qc_check": "Ultrasonic phased-array C-scan for zero internal delamination"},
            {"stage": 2, "title": "5-Axis CNC Bulkhead Machining", "equipment": "5-Axis High-Torque Titanium Mill", "parameters": "Tolerance +/-0.025 mm | Flood coolant", "description": "Solid forged Ti-6Al-4V billets are hogged out into ribbed structural frames that anchor the wings and landing gear.", "qc_check": "Laser tracker CMM dimensional audit"},
            {"stage": 3, "title": "Single-Crystal Turbine & Engine Build", "equipment": "Vacuum Directional Solidification Furnace", "parameters": "1,450 C melt | Laser-drilled 0.3 mm cooling holes", "description": "Turbine blades are cast as single metal crystals to remove weak grain boundaries, then coated with yttria-stabilized zirconia ceramic.", "qc_check": "Fluorescent penetrant & X-ray wall-thickness scan"},
            {"stage": 4, "title": "Avionics, AESA Radar & Final Mate", "equipment": "Laser-Guided Jig System & Clean Bay", "parameters": "Precision fuselage splice +/-0.1 mm", "description": "Forward, center, and aft fuselage sections are mated; GaN AESA radar, fly-by-wire computers, and hydraulic lines are integrated.", "qc_check": "Anechoic chamber RF test & full-afterburner ground run"}
        ]
    },
    "V8 Engine": {
        "engineering_specs": {
            "operating_env": "Combustion peak ~2,200 C | Coolant 90-105 C | Up to 8,500 RPM",
            "key_metric": "90-degree V-bank | Cross-plane or flat-plane crank | Oil pressure 40-70 psi",
            "trade_off": "Aluminum blocks cut weight by ~40 kg over cast iron but require iron/plasma-sprayed cylinder liners for wear resistance.",
            "failure_modes": "Rod-bearing oil starvation, head-gasket blowby under knock, valve float at over-rev.",
            "material_matrix": [
                {"material": "Cast Aluminum Alloy", "grade": "A356-T6 / 319-T5", "spec": "Density 2.7 g/cm3 | Thermal cond. 150 W/mK", "limit": "Softens above 250 C", "reason": "Lightweight block that conducts combustion heat rapidly to coolant"},
                {"material": "Forged Alloy Steel", "grade": "4340 Chromoly Steel", "spec": "Tensile ~1,100 MPa | Induction hardened journals", "limit": "High cyclic fatigue life", "reason": "Handles violent piston firing impulses and torsional twist"},
                {"material": "Hypereutectic Aluminum", "grade": "4032 / 2618 Forged Al", "spec": "Low thermal expansion (4032)", "limit": "Crown temp ~350 C", "reason": "Minimizes reciprocating mass while resisting detonation shock"}
            ]
        },
        "detailed_manufacturing": [
            {"stage": 1, "title": "Precision Sand / High-Pressure Die Casting", "equipment": "Automated Sand-Core Casting Line", "parameters": "720 C molten aluminum | T6 heat treat", "description": "Resin-bonded sand cores form internal water jackets and oil galleries; molten aluminum is poured and solution heat-treated.", "qc_check": "X-ray porosity scan & pressure-decay leak test"},
            {"stage": 2, "title": "Cylinder Boring, Plateau Honing & Decking", "equipment": "CNC Transfer Line & Diamond Hone", "parameters": "Bore roundness +/-0.005 mm | 45-deg crosshatch", "description": "Cylinders are bored true and diamond-honed with micro-grooves that retain a microscopic film of engine oil for piston rings.", "qc_check": "Air-gauge bore measurement & surface roughness Ra check"},
            {"stage": 3, "title": "Crankshaft Forging & Dynamic Balancing", "equipment": "6,000-Ton Drop Forge & CNC Cylindrical Grinder", "parameters": "Journal tolerance +/-0.003 mm | Balance < 0.5 g-cm", "description": "Red-hot 4340 steel billets are forged, drilled for internal oil passages, induction-hardened, and dynamically spin-balanced.", "qc_check": "Magnetic particle crack inspection (MPI)"},
            {"stage": 4, "title": "Torque-to-Yield Assembly & Cold/Hot Dyno", "equipment": "DC Nutrunner Spindles & Engine Dynamometer", "parameters": "Clean-room assembly | 100% torque logging", "description": "Pistons, rods, bearings, camshafts, and timing drive are installed with plastigauge-verified oil clearances and spun under load.", "qc_check": "Compression, oil pressure, NVH acoustic & emissions dyno run"}
        ]
    },
    "Sports Car": {
        "engineering_specs": {
            "operating_env": "-20 C to +50 C ambient | Lateral cornering > 1.2G | 300+ km/h aero load",
            "key_metric": "Torsional rigidity 35,000-50,000 Nm/deg | 50:50 or rear-biased weight balance",
            "trade_off": "Stiff chassis and low-profile tires maximize cornering grip at the expense of ride comfort and road noise.",
            "failure_modes": "Brake fade under repeated track stops, clutch pack thermal wear, tire sidewall heat degradation.",
            "material_matrix": [
                {"material": "Carbon-Fiber Monocoque / Al Spaceframe", "grade": "T700 CFRP / Al 6061-T6", "spec": "Ultra-high torsional stiffness", "limit": "High energy absorption in crash structures", "reason": "Keeps suspension geometry exact under heavy cornering loads"},
                {"material": "Carbon-Ceramic Rotor", "grade": "C/SiC Composite", "spec": "50% lighter than iron rotors", "limit": "Fade-free past 900 C", "reason": "Reduces unsprung rotating mass and resists brake fade"},
                {"material": "Forged Wheel Alloy", "grade": "Al 6061-T6 Forged", "spec": "Aligned grain flow under 10,000-ton press", "limit": "High impact fatigue strength", "reason": "Cuts rotational inertia for faster acceleration and sharper steering"}
            ]
        },
        "detailed_manufacturing": [
            {"stage": 1, "title": "Chassis Tub Cure / Robotic Spaceframe Weld", "equipment": "Autoclave / MIG-Laser Welding Robots", "parameters": "Datum accuracy +/-0.15 mm", "description": "The central passenger safety cell and aluminum front/rear crash subframes are bonded and riveted into a rigid structural spine.", "qc_check": "Optical blue-light 3D full-body scan"},
            {"stage": 2, "title": "Powertrain & Double-Wishbone Marriage", "equipment": "Automated AGV Decking Lift", "parameters": "Multi-spindle torque verification", "description": "The engine, dual-clutch transaxle, forged suspension arms, and carbon-ceramic brakes are bolted up into the chassis from below.", "qc_check": "4-wheel laser alignment & corner-weight balance"},
            {"stage": 3, "title": "Multi-Coat Paint & Aero Calibration", "equipment": "Electrostatic Robotic Paint Booth", "parameters": "E-coat + Primer + Base + 2K Clear (120 microns)", "description": "Body panels receive anti-corrosion immersion and robotic clearcoat finish; diffusers and active spoilers are gap-aligned.", "qc_check": "Spectrophotometer gloss/color match & monsoon water-leak test"},
            {"stage": 4, "title": "ECU Calibration & Track Shakedown", "equipment": "4WD Chassis Dynamometer & Test Track", "parameters": "ABS / Traction / Active-Aero telemetry", "description": "Engine, gearbox, and stability software are flashed and verified through high-speed braking and slalom telemetry.", "qc_check": "Full OBD/CAN-bus diagnostics & road noise audit"}
        ]
    },
    "Smartphone": {
        "engineering_specs": {
            "operating_env": "0 C to 35 C operating | IP68 water/dust sealed (1.5-6 m) | 5-10W thermal budget",
            "key_metric": "3 nm FinFET/GAA SoC (>15B transistors) | 10-12 layer HDI stacked logic board",
            "trade_off": "Slim sealed glass-and-metal form factor improves durability and water resistance but complicates battery/screen repair.",
            "failure_modes": "Li-Po cell capacity fade after 500-1000 cycles, OLED burn-in, solder-joint micro-fractures from drops.",
            "material_matrix": [
                {"material": "Ion-Exchanged Glass", "grade": "Aluminosilicate Ceramic-Glass", "spec": "Mohs ~6-7 | Compressive surface layer >700 MPa", "limit": "High drop & scratch resistance", "reason": "Chemically strengthened in molten potassium salt bath"},
                {"material": "Chassis Frame", "grade": "Al 7000-Series / Grade-5 Titanium", "spec": "CNC-milled with antenna plastic breaks", "limit": "High bending rigidity", "reason": "Prevents logic board flex and doubles as passive heat spreader"},
                {"material": "Semiconductor Die", "grade": "Monocrystalline Silicon (99.9999999% pure)", "spec": "EUV lithographed 3-4 nm nodes", "limit": "Junction temp max ~105 C", "reason": "Enables billions of low-power high-speed switches per sq cm"}
            ]
        },
        "detailed_manufacturing": [
            {"stage": 1, "title": "EUV Lithography & Wafer Packaging", "equipment": "EUV Lithography Scanner (ISO Class 1 Cleanroom)", "parameters": "13.5 nm light | 3 nm transistor pitch", "description": "Hundreds of SoC dies are patterned onto 300 mm silicon wafers through 1,000+ etch/deposition steps, diced, and flip-chip packaged.", "qc_check": "Automated wafer-probe electrical & thermal binning"},
            {"stage": 2, "title": "CNC Frame Milling & Anodizing", "equipment": "High-Speed 5-Axis CNC & Nano-Molding Line", "parameters": "Tolerance +/-0.01 mm | 20+ tool passes", "description": "Solid aluminum or titanium-clad billets are milled into precision mid-frames; polymer antenna bands are injection-molded into slots.", "qc_check": "Automated optical dimension check & anodize thickness test"},
            {"stage": 3, "title": "OLED Deposition & OCA Glass Bonding", "equipment": "Vacuum Thermal Evaporator & Optical Laminator", "parameters": "Cleanroom vacuum | UV-cured Optically Clear Adhesive", "description": "RGB organic emitter subpixels are vapor-deposited on LTPO backplanes and laminated bubble-free under ion-exchanged cover glass.", "qc_check": "Dead-pixel vision scan & color uniformity calibration"},
            {"stage": 4, "title": "HDI SMT Soldering & Waterproof Sealing", "equipment": "Pick-and-Place SMT Line & Reflow Oven", "parameters": "245 C lead-free SAC305 peak | Laser-dispensed gasket", "description": "Micro-passives (01005 size) and SoC are reflow-soldered onto a 10-layer HDI board, mated with Li-Po cell and cameras, and sealed.", "qc_check": "3D X-ray BGA inspection, RF chamber & barometric IP68 leak test"}
        ]
    },
    "Main Battle Tank": {
        "engineering_specs": {
            "operating_env": "-40 C to +55 C battlefield | 60-70 metric tons | 1,500 hp powerpack",
            "key_metric": "120 mm smoothbore gun (~1,700 m/s muzzle velocity) | 2-axis gyro-stabilized turret",
            "trade_off": "Heavy multi-layer composite armor maximizes crew survivability but demands massive fuel consumption and bridge-weight limits.",
            "failure_modes": "Track-pin wear in abrasive terrain, turbine air-filter clogging, gun-barrel thermal droop.",
            "material_matrix": [
                {"material": "Composite Armor Array", "grade": "RHA Steel + Alumina/SiC Ceramic + DU/Tungsten", "spec": "Multi-density layered defeat mechanism", "limit": "Stops hypervelocity APFSDS & HEAT jets", "reason": "Shatters kinetic penetrators and disrupts shaped-charge jets"},
                {"material": "Gun Barrel Steel", "grade": "ESR Forged Ni-Cr-Mo Alloy Steel", "spec": "Yield > 1,100 MPa | Hard chrome bore", "limit": "Chamber pressure > 650 MPa", "reason": "Autofrettaged to pre-stress bore against extreme firing pressure"},
                {"material": "Track Links", "grade": "Austenitic Manganese Steel (Hadfield)", "spec": "Work-hardens under impact", "limit": "Extreme abrasion resistance", "reason": "Survives 65 tons grinding over rock and concrete"}
            ]
        },
        "detailed_manufacturing": [
            {"stage": 1, "title": "Armored Hull Welding & Composite Packaging", "equipment": "Submerged-Arc Robotic Welders & Heavy Press", "parameters": "Preheated armor plate | Multi-pass weld NDT", "description": "Sloped high-hardness steel plates are welded into a sealed hull with modular pockets holding ceramic and heavy-metal armor arrays.", "qc_check": "Ultrasonic weld inspection & ballistic lot certification"},
            {"stage": 2, "title": "Cannon Forging, Rifling/Honing & Autofrettage", "equipment": "Rotary Forge & Hydraulic Autofrettage Press", "parameters": "Internal pressure > 800 MPa | Bore chrome plating", "description": "The barrel is forged, deep-hole bored, hydraulically over-pressurized (autofrettage) for residual strength, and chrome-lined.", "qc_check": "Laser bore-straightness & proof-round overpressure firing"},
            {"stage": 3, "title": "1,500 hp Powerpack & Torsion-Bar Integration", "equipment": "Overhead 100-Ton Crane & Heavy Assembly Bay", "parameters": "Quick-swap modular powerpack (< 60 min)", "description": "The gas-turbine or V12 twin-turbo diesel engine and hydromechanical transmission are mounted with torsion bars and road wheels.", "qc_check": "Full-load drivetrain & slope-climbing mobility test"},
            {"stage": 4, "title": "Turret Stabilization & Fire-Control Calibration", "equipment": "Laser Boresight Rig & Thermal Test Range", "parameters": "Sub-milliradian gyro stabilization accuracy", "description": "The 20-ton turret is lowered onto its slew bearing; thermal sights, laser rangefinder, and ballistic computer are boresighted.", "qc_check": "Move-and-shoot stabilization & water-fording seal test"}
        ]
    },
    "Electric Vehicle Battery Pack": {
        "engineering_specs": {
            "operating_env": "-30 C to +55 C ambient | 400V or 800V DC architecture | 60-120 kWh",
            "key_metric": "Gravimetric energy 160-270 Wh/kg | Liquid-cooled to 20-35 C optimal band",
            "trade_off": "NMC cells give higher range per kg, whereas LFP cells trade ~20% density for 3,000+ cycles and superior thermal runaway safety.",
            "failure_modes": "Lithium plating from cold fast-charging, cell voltage imbalance, coolant manifold seal leak.",
            "material_matrix": [
                {"material": "Cathode Active Material", "grade": "NMC-811 or LiFePO4 (LFP)", "spec": "Coated 60-90 microns on Al foil", "limit": "Thermal stability 210 C (NMC) / 270 C+ (LFP)", "reason": "Determines voltage, energy density, and cycle life"},
                {"material": "Crash Frame & Cooling Plate", "grade": "Extruded Al 6061-T6 / 3003 Brazed", "spec": "Integrated side-impact crumple channels", "limit": "IP67/IP69K waterproof enclosure", "reason": "Protects cells in side-pole collisions while extracting fast-charge heat"},
                {"material": "High-Voltage Busbars", "grade": "C11000 Oxygen-Free Copper (Ni-plated)", "spec": "Conductivity 100% IACS | 500A+ burst", "limit": "Low I2R heating loss", "reason": "Carries peak motor current with minimal voltage drop"}
            ]
        },
        "detailed_manufacturing": [
            {"stage": 1, "title": "Slurry Mixing, Coating & Calendering", "equipment": "Dry-Room Slot-Die Coater & Precision Roll Press", "parameters": "Dew point -45 C | Foil thickness 10-15 microns", "description": "Active cathode/anode powders are mixed into slurry, coated uniformly onto aluminum/copper foils, dried, and compressed by steel rollers.", "qc_check": "Beta-ray areal density scan & optical defect detection"},
            {"stage": 2, "title": "Cell Winding/Stacking & Electrolyte Fill", "equipment": "High-Speed Z-Stacker & Vacuum Fill Chamber", "parameters": "Ultra-dry argon/nitrogen atmosphere", "description": "Electrodes and microporous separator are stacked, inserted into cans/pouches, laser-welded, filled with electrolyte, and formation-cycled.", "qc_check": "Open-circuit voltage (OCV) aging & internal resistance grading"},
            {"stage": 3, "title": "Module Laser Welding & Thermal Bonding", "equipment": "Fiber-Laser Busbar Welder & Thermal Dispensing Robot", "parameters": "Gap-free structural thermal adhesive", "description": "Matched cells are bonded directly to the aluminum liquid-cooling plate and joined in series/parallel strings with laser-welded busbars.", "qc_check": "Weld pull-strength & IR thermal imaging under pulse load"},
            {"stage": 4, "title": "BMS Integration, Sealing & HV Test", "equipment": "Automated EOL HV Test Bench", "parameters": "Helium leak check | 2,500V Hi-Pot insulation test", "description": "The Battery Management System, pyro-fuse, and HV contactors are wired in and the armored lid is bolted with a perimeter gasket.", "qc_check": "Full CAN-bus BMS validation & high-voltage isolation test"}
        ]
    },
    "Superbike (Motorcycle)": {
        "engineering_specs": {
            "operating_env": "Up to 16,500 RPM | 200+ hp @ ~195 kg wet weight | 60-degree lean angles",
            "key_metric": "Power-to-weight > 1.0 hp/kg | 6-axis IMU cornering ABS & traction control",
            "trade_off": "Short wheelbase and steep rake angle yield razor-sharp turn-in but demand electronic wheelie and steering dampers.",
            "failure_modes": "Clutch slip from launch abuse, fork oil seal weeping, tire thermal cycling degradation.",
            "material_matrix": [
                {"material": "Twin-Spar Perimeter Frame", "grade": "Cast/Extruded Al 6061 / 7005", "spec": "Tuned lateral flex at deep lean", "limit": "High vertical rigidity", "reason": "Acts as a secondary spring when tires are leaned past 55 degrees"},
                {"material": "Exhaust & Valves", "grade": "Titanium Grade 2 / Ti-6Al-4V", "spec": "45% lighter than stainless steel", "limit": "Resists 750 C+ exhaust heat", "reason": "Enables 16,000+ RPM valve acceleration without float"},
                {"material": "Monobloc Brake Calipers", "grade": "Forged Al 7075-T6", "spec": "Single-piece zero-flex body", "limit": "Dual 330 mm floating steel rotors", "reason": "Provides consistent lever feel under repeated 280-to-80 km/h stops"}
            ]
        },
        "detailed_manufacturing": [
            {"stage": 1, "title": "Gravity Die-Cast Frame & TIG Welding", "equipment": "Robotic TIG Welder & Frame Jig", "parameters": "Headstock alignment +/-0.05 deg", "description": "Thin-wall aluminum frame spars, steering head, and swingarm pivot sections are cast and robot-welded for exact chassis geometry.", "qc_check": "X-ray weld check & 3D frame geometry verification"},
            {"stage": 2, "title": "High-RPM Inline-4 / V4 Engine Build", "equipment": "Precision Engine Bench & Cam-Timing Rig", "parameters": "Valve clearance +/-0.02 mm | Titanium rods", "description": "Short-stroke crankshaft, finger-follower titanium valvetrain, and cassette 6-speed gearbox are assembled in a dust-controlled room.", "qc_check": "Cold motoring torque test & hot dyno power verification"},
            {"stage": 3, "title": "Inverted Fork, Brakes & IMU Electronics", "equipment": "Torque-Controlled Assembly Line", "parameters": "6-axis IMU + Ride-by-Wire throttle mapping", "description": "Cartridge inverted forks, monobloc radial brakes, forged wheels, and wiring harness with 6-axis IMU are bolted onto the frame.", "qc_check": "ABS hydraulic bleed & ECU sensor diagnostics"},
            {"stage": 4, "title": "Aero Fairing Fitment & Roller Dyno", "equipment": "Chassis Roller Dyno & Lighting Rig", "parameters": "All 6 gears shifted at full throttle", "description": "Wind-tunnel-shaped fairings and winglets are mounted; the finished bike runs through a full gear/brake/quickshifter dyno cycle.", "qc_check": "Exhaust emissions, headlight aim & brake-force test"}
        ]
    },
    "Jet Engine (Turbofan)": {
        "engineering_specs": {
            "operating_env": "-60 C cruise intake | 1,600 C combustor core | 30,000-115,000 lbf thrust",
            "key_metric": "Bypass ratio 9:1 to 12:1 | Overall pressure ratio 40:1 to 60:1",
            "trade_off": "Larger front bypass fans dramatically cut fuel burn and noise, but increase nacelle drag and fan-blade centrifugal stress.",
            "failure_modes": "Foreign object damage (bird strike), hot-section creep/oxidation, bearing oil coking.",
            "material_matrix": [
                {"material": "Front Fan Blades", "grade": "3D-Woven Carbon Fiber + Ti Leading Edge", "spec": "Wide-chord hollow/composite airfoil", "limit": "Bird-strike impact certified", "reason": "Saves hundreds of kg on spinning rotor inertia"},
                {"material": "High-Pressure Compressor", "grade": "Ti-6Al-4V / Inconel 718 Blisks", "spec": "Integrated blade-and-disc (Blisk)", "limit": "Air heated to ~650 C by compression", "reason": "Eliminates heavy dovetail blade roots"},
                {"material": "HP Turbine Blades", "grade": "Single-Crystal Nickel Superalloy + TBC", "spec": "Internal serpentine cooling passages", "limit": "Gas temp > alloy melting point (film cooled)", "reason": "Operates at 10,000+ RPM in white-hot exhaust"}
            ]
        },
        "detailed_manufacturing": [
            {"stage": 1, "title": "3D Composite Fan Blade Molding", "equipment": "3D Jacquard Loom & Resin Transfer Mold", "parameters": "Titanium sheath bonded to leading edge", "description": "Carbon fibers are woven in 3D, infused with toughened epoxy, cured, and fitted with a superplastically formed titanium edge.", "qc_check": "Ultrasonic NDT & moment-weight blade balancing"},
            {"stage": 2, "title": "Blisk 5-Axis Milling & Electron-Beam Welding", "equipment": "5-Axis Milling Center & Vacuum EB Welder", "parameters": "Airfoil profile +/-0.02 mm", "description": "Compressor discs and blades are milled from solid titanium/nickel forgings and welded into multi-stage drums.", "qc_check": "CMM airfoil scan & high-speed spin-pit proof test"},
            {"stage": 3, "title": "Combustor & Single-Crystal Turbine Build", "equipment": "Laser Powder-Bed 3D Printer (Fuel Nozzles) & Vacuum Furnace", "parameters": "Plasma-sprayed ceramic thermal barrier", "description": "Additively manufactured fuel nozzles and film-cooled single-crystal turbine blades are assembled around the concentric shafts.", "qc_check": "Borescope optical audit & airflow cooling calibration"},
            {"stage": 4, "title": "Full-Thrust Sea-Level Test Cell", "equipment": "Instrumented Acoustic Jet Test Cell", "parameters": "100% takeoff thrust + reverse thrust cycles", "description": "Every completed turbofan is mounted in a test cell and run across idle, climb, and max takeoff power with full vibration telemetry.", "qc_check": "Thrust, SFC fuel-burn, EGT margin & vibration sign-off"}
        ]
    }
}

def build_generic_pro_dossier(name, category, materials_text, mfg_steps, components):
    cat = category.lower()
    if any(k in cat for k in ["car", "auto", "bike", "engine"]):
        env = "-20 C to +120 C under-hood / road load | Continuous vibration & thermal cycling"
        metric = f"Engineered for high mechanical fatigue life across {len(components)} integrated assemblies"
        trade_off = "Balancing structural strength and heat resistance against total vehicle weight and manufacturing cost."
        failures = "Thermal fatigue, bearing/seal wear under high load, corrosion from road moisture."
        default_equip = ["CNC Machining Center", "Die-Casting / Stamping Press", "Automated Torque Assembly Line", "Dynamometer & Pressure Test Rig"]
        default_params = ["Tolerance +/-0.02 mm | Coolant-flooded", "Press force 500-2,000 tons", "Logged torque-angle fastening", "Load, leak & NVH acoustic check"]
        default_qc = ["CMM 3D dimensional scan", "Ultrasonic / X-ray internal check", "100% fastener torque audit", "Full operational load test"]
    elif any(k in cat for k in ["military", "aviation"]):
        env = "-55 C to +85 C extreme environment | High shock, G-load & EMI/RF shielding"
        metric = f"Mission-critical redundancy across {len(components)} hardened subsystems"
        trade_off = "Extreme durability, stealth/armor protection, and redundant electronics substantially raise unit cost and service complexity."
        failures = "Composite delamination, high-cycle fatigue, sensor calibration drift under shock."
        default_equip = ["Autoclave / Heavy Structural Jig", "5-Axis Precision CNC Mill", "Avionics & Sensor Integration Bay", "Environmental & Field Proof Rig"]
        default_params = ["180 C @ 6 bar cure | +/-0.05 mm", "Mil-Spec alloy tolerances", "EMI-shielded harness routing", "Thermal-shock & vibration cycling"]
        default_qc = ["Ultrasonic NDT structural scan", "Laser tracker alignment audit", "EMI/RF chamber verification", "Full mission-profile acceptance test"]
    elif "mechanical" in cat:
        env = "-10 C to +80 C industrial duty | High torque, cyclic load & abrasion"
        metric = f"Precision power transmission and load handling across {len(components)} assemblies"
        trade_off = "Heavier alloy steel increases wear life and stiffness but requires higher drive power and stronger foundations."
        failures = "Gear tooth pitting, hydraulic/lubricant seal leakage, bearing fatigue."
        default_equip = ["Heavy Casting & CNC Boring Mill", "Gear Hobbing & Heat-Treat Furnace", "Precision Hydraulic/Gear Assembly Bay", "Load-Cell Endurance Test Stand"]
        default_params = ["Case hardness 58-62 HRC | +/-0.01 mm", "850 C carburizing + quench", "Laser shaft alignment", "125% rated overload proof test"]
        default_qc = ["Rockwell hardness & MPI crack check", "Gear-tooth profile CMM scan", "Hydraulic pressure-decay leak test", "Continuous run-in vibration audit"]
    else:
        env = "0 C to 45 C indoor/consumer use | Regulated AC/DC power & passive/active cooling"
        metric = f"Compact electrical & structural integration of {len(components)} core modules"
        trade_off = "Higher miniaturization and thermal density lower unit footprint but require stricter heat dissipation and EMI shielding."
        failures = "Electrolytic capacitor aging, battery capacity fade, solder-joint thermal cycling."
        default_equip = ["Injection Molding / CNC Enclosure Line", "High-Speed Pick-and-Place SMT Line", "Reflow Soldering & Clean Assembly", "Automated Optical & Burn-In Test Rig"]
        default_params = ["Mold pressure 80-120 MPa | +/-0.05 mm", "0201 SMD placement @ 40,000 CPH", "245 C lead-free SAC305 reflow", "4-24 hr thermal & electrical soak"]
        default_qc = ["Mold flash & fitment gauge", "3D Automated Optical Inspection (AOI)", "In-circuit electrical & Hi-Pot check", "Functional QA & safety certification"]

    # Build Material Property Matrix from actual materials_text & components
    mat_items = [m.strip() for m in materials_text.split(";") if m.strip()]
    matrix = []
    for raw_m in mat_items[:4]:
        low = raw_m.lower()
        if "aluminum" in low or "aluminium" in low:
            grade, spec, limit = "Al 6061-T6 / Die-Cast A380", "Density 2.7 g/cm3 | High thermal cond.", "Melts ~660 C | Corrosion-resistant oxide"
        elif "titanium" in low:
            grade, spec, limit = "Ti-6Al-4V (Grade 5)", "Density 4.43 g/cm3 | Yield ~880 MPa", "Service up to 400 C | Non-corrosive"
        elif "carbon" in low or "fiberglass" in low:
            grade, spec, limit = "CFRP / Epoxy Composite", "Ultra-high strength-to-weight", "Resin Tg 150-220 C | Zero rust"
        elif "steel" in low or "iron" in low:
            grade, spec, limit = "304 Stainless / 4140 Alloy Steel", "Density 7.85 g/cm3 | High rigidity", "High wear & fatigue resistance"
        elif "silicon" in low or "semiconductor" in low or "gallium" in low:
            grade, spec, limit = "Monocrystalline Si / GaN", "99.9999999% electronic purity", "Junction limit ~105-150 C"
        elif "copper" in low or "brass" in low:
            grade, spec, limit = "C11000 Electrolytic Copper", "Conductivity 5.96e7 S/m | 401 W/mK", "Low I2R electrical & thermal loss"
        elif "glass" in low or "sapphire" in low or "optical" in low:
            grade, spec, limit = "Optical / Tempered Borosilicate", "Transmission >92% | Mohs 6-9", "Scratch & thermal-shock resistant"
        elif "lithium" in low:
            grade, spec, limit = "LiCoO2 / NMC / LFP Chemistry", "Nominal 3.2-3.7V | High Wh/kg", "Safe band 0-45 C charge"
        elif "pcb" in low or "fr-4" in low:
            grade, spec, limit = "FR-4 Woven Fiberglass Epoxy", "Flame-retardant UL94 V-0", "Glass transition Tg 140-170 C"
        else:
            grade, spec, limit = "Engineering-Grade Polymer / Elastomer", "Lightweight & moldable", "Electrical insulation & impact damping"
        matrix.append({
            "material": raw_m[:48],
            "grade": grade,
            "spec": spec,
            "limit": limit,
            "reason": f"Selected for structural, thermal, or electrical role in {name}"
        })

    # Build Detailed Manufacturing Stages from existing mfg_steps
    raw_steps = [s.strip().lstrip("0123456789. ") for s in mfg_steps.replace("->", ";").split(";") if s.strip()]
    if not raw_steps:
        raw_steps = ["Primary material forming and structural fabrication", "Core subsystem and electronics assembly", "Final integration, calibration, and QA testing"]

    detailed_mfg = []
    for idx, text in enumerate(raw_steps[:6]):
        ei = min(idx, len(default_equip) - 1)
        title = text.split(":")[0][:46] if ":" in text else f"Stage {idx+1}: " + " ".join(text.split()[:4]).rstrip(",.")
        detailed_mfg.append({
            "stage": idx + 1,
            "title": title,
            "equipment": default_equip[ei],
            "parameters": default_params[ei],
            "description": text,
            "qc_check": default_qc[ei]
        })

    return {
        "engineering_specs": {
            "operating_env": env,
            "key_metric": metric,
            "trade_off": trade_off,
            "failure_modes": failures,
            "material_matrix": matrix
        },
        "detailed_manufacturing": detailed_mfg
    }

def enrich_alignment(alignment, category):
    cat = category.lower()
    interfaces = [
        "Outer Structural Mount / Perimeter Seal",
        "Precision Dowel Alignment & Torque Fastening",
        "Thermal / Electrical Interface Bus",
        "Concentric Core Mount / Vibration Damped",
        "Sealed Final Enclosure & QA Lock"
    ]
    if not any(k in cat for k in ["car", "auto", "bike", "engine", "military", "aviation", "mechanical"]):
        interfaces = [
            "Optical / Perimeter Adhesive Bond",
            "FPC Flex Connector & Standoff Screws",
            "Thermal Paste / Copper Shield Contact",
            "Internal Chassis Clip & Soldered Harness",
            "Waterproof Gasket / Ultrasonic Seal"
        ]
    out = []
    for idx, step in enumerate(alignment):
        s = dict(step)
        if not s.get("interface"):
            s["interface"] = interfaces[min(idx, len(interfaces) - 1)]
        if not s.get("zone"):
            s["zone"] = "Outer Layer" if idx == 0 else ("Core Assembly" if idx < len(alignment) - 1 else "Rear / Base Closure")
        out.append(s)
    return out

def run():
    init_db()
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()

    cols = [r["name"] for r in c.execute("PRAGMA table_info(OBJECT_KNOWLEDGE)").fetchall()]
    if "engineering_specs" not in cols:
        c.execute("ALTER TABLE OBJECT_KNOWLEDGE ADD COLUMN engineering_specs TEXT DEFAULT ''")
    if "detailed_manufacturing" not in cols:
        c.execute("ALTER TABLE OBJECT_KNOWLEDGE ADD COLUMN detailed_manufacturing TEXT DEFAULT ''")
    conn.commit()

    rows = c.execute("SELECT * FROM OBJECT_KNOWLEDGE").fetchall()
    updated = 0
    for r in rows:
        name = r["object_name"]
        comps = c.execute("SELECT * FROM OBJECT_COMPONENTS WHERE object_id = ?", (r["object_id"],)).fetchall()
        if name in PRO_DOSSIERS:
            data = PRO_DOSSIERS[name]
        else:
            data = build_generic_pro_dossier(name, r["category"], r["materials"], r["manufacturing_steps"], comps)

        try:
            align = json.loads(r["alignment_order"])
        except Exception:
            align = []
        align_rich = enrich_alignment(align, r["category"])

        c.execute("""
            UPDATE OBJECT_KNOWLEDGE
            SET engineering_specs = ?, detailed_manufacturing = ?, alignment_order = ?
            WHERE object_id = ?
        """, (
            json.dumps(data["engineering_specs"]),
            json.dumps(data["detailed_manufacturing"]),
            json.dumps(align_rich),
            r["object_id"]
        ))
        updated += 1

    conn.commit()
    conn.close()
    print(f"Upgraded {updated} objects with real engineering specs, material matrices, and factory manufacturing pipelines.")

if __name__ == "__main__":
    run()