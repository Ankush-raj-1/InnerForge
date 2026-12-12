import sqlite3
import json
import os
import sys

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from database.init_db import init_db, DB_PATH

EXTRA_OBJECTS = [
    # --- AUTOMOBILES ---
    {
        "object_name": "Internal Combustion Engine",
        "category": "Automobiles",
        "materials": "Cast aluminum alloy block; forged steel crankshaft; cast iron cylinder liners; copper wiring; fluoroelastomer gaskets",
        "structure_info": "Cylinder block, cylinder head with valvetrain, pistons, connecting rods, crankshaft, oil pan, and intake/exhaust manifolds.",
        "manufacturing_steps": "1. Sand or die casting of aluminum engine block; 2. CNC boring and honing of cylinders; 3. Forging and grinding of crankshaft and rods; 4. Assembly of pistons, valves, and timing system; 5. Cold and hot dynamometer testing.",
        "components": [
            {"name": "Engine Block & Cylinders", "function": "Houses pistons and combustion chambers", "material": "Cast aluminum alloy with iron liners"},
            {"name": "Pistons & Connecting Rods", "function": "Transfers combustion pressure into mechanical force", "material": "Aluminum alloy pistons, forged steel rods"},
            {"name": "Crankshaft", "function": "Converts linear piston motion into rotational torque", "material": "Forged carbon steel"},
            {"name": "Cylinder Head & Valves", "function": "Controls air-fuel intake and exhaust gas timing", "material": "Aluminum alloy, heat-resistant steel valves"},
            {"name": "Lubrication & Cooling System", "function": "Reduces friction and removes combustion heat", "material": "Aluminum radiator, steel oil pump, rubber hoses"}
        ]
    },
    {
        "object_name": "Electric Vehicle Battery Pack",
        "category": "Automobiles",
        "materials": "Lithium iron phosphate (LFP) or NMC cells; extruded aluminum crash frame; copper busbars; thermal interface paste; silicone seals",
        "structure_info": "Underfloor armored enclosure housing cell modules, liquid cooling plates, high-voltage busbars, contactors, and Battery Management System (BMS).",
        "manufacturing_steps": "1. Electrode coating and cell assembly; 2. Welding cells into modules with laser-welded busbars; 3. Mounting modules onto liquid cooling plate; 4. Installing BMS and HV harness; 5. Leak, insulation, and charge-discharge testing.",
        "components": [
            {"name": "Battery Cell Modules", "function": "Stores high-voltage electrical energy for traction", "material": "Lithium NMC/LFP cathode, graphite anode, aluminum casing"},
            {"name": "Battery Management System (BMS)", "function": "Monitors cell voltage, temperature, and state of charge", "material": "FR-4 PCB, silicon microcontrollers, sensors"},
            {"name": "Liquid Cooling Plate", "function": "Maintains optimal battery temperature during fast charging", "material": "Brazed aluminum channels, glycol coolant"},
            {"name": "High-Voltage Busbars & Contactors", "function": "Carries high current safely to the inverter", "material": "Nickel-plated copper, ceramic relays"},
            {"name": "Armored Underbody Enclosure", "function": "Protects cells from road impacts and water ingress", "material": "Extruded aluminum alloy, steel skid plate"}
        ]
    },
    {
        "object_name": "Car Disc Brake System",
        "category": "Automobiles",
        "materials": "Grey cast iron rotor; ceramic or semi-metallic friction pads; cast aluminum caliper; stainless steel piston; EPDM rubber seals",
        "structure_info": "Wheel-mounted vented brake disc straddled by a hydraulic caliper holding dual friction pads actuated by brake fluid pressure.",
        "manufacturing_steps": "1. Sand casting and CNC machining of vented cast iron rotor; 2. Molding and heat-curing friction pad compounds; 3. Die casting and boring of hydraulic caliper; 4. Assembly with seals, pistons, and bleed valves; 5. Hydraulic pressure testing.",
        "components": [
            {"name": "Brake Rotor (Disc)", "function": "Rotates with the wheel and dissipates braking heat", "material": "Vented grey cast iron"},
            {"name": "Brake Pads", "function": "Presses against rotor to generate stopping friction", "material": "Ceramic or semi-metallic composite on steel backing"},
            {"name": "Hydraulic Caliper", "function": "Houses pistons and clamps pads onto the rotor", "material": "Cast aluminum or nodular iron"},
            {"name": "Hydraulic Piston & Seals", "function": "Converts brake fluid pressure into clamping force", "material": "Chrome-plated steel, EPDM rubber"}
        ]
    },
    {
        "object_name": "Car Tire",
        "category": "Automobiles",
        "materials": "Vulcanized natural and synthetic rubber; high-tensile steel belts; polyester carcass cords; halobutyl inner liner; silica filler",
        "structure_info": "Layered composite toroidal structure with airtight inner liner, radial fabric plies, cross-woven steel belts, bead wire, and grooved tread.",
        "manufacturing_steps": "1. Mixing rubber compounds with carbon black and silica; 2. Extruding tread, sidewall, and bead components; 3. Building green tire layers on a drum; 4. Vulcanization curing in heated tread mold; 5. Balance and X-ray uniformity inspection.",
        "components": [
            {"name": "Inner Liner", "function": "Retains pressurized air without an inner tube", "material": "Halobutyl synthetic rubber"},
            {"name": "Body Plies (Carcass)", "function": "Provides structural flexibility and load support", "material": "Rubber-coated polyester/nylon cords"},
            {"name": "Steel Belts & Bead Wire", "function": "Resists punctures and locks tire onto wheel rim", "material": "Brass-coated high-tensile steel wire"},
            {"name": "Tread & Sidewall", "function": "Delivers road traction, water channeling, and wear resistance", "material": "Silica-reinforced vulcanized rubber"}
        ]
    },
    {
        "object_name": "Car Alternator",
        "category": "Automobiles",
        "materials": "Die-cast aluminum housing; enameled copper stator/rotor windings; silicon steel laminations; silicon rectifier diodes; steel pulley",
        "structure_info": "Belt-driven AC generator with spinning electromagnetic rotor, stationary 3-phase stator, diode rectifier bridge, and voltage regulator.",
        "manufacturing_steps": "1. Die casting vented aluminum housing; 2. Winding copper coils onto laminated silicon steel core; 3. Assembling diode rectifier bridge and IC regulator; 4. Pressing bearings and drive pulley; 5. Bench voltage/load output testing.",
        "components": [
            {"name": "Drive Pulley & Rotor", "function": "Spins magnetic field using engine belt power", "material": "Steel pulley, copper field coil, iron claw poles"},
            {"name": "Stator Core & Windings", "function": "Generates 3-phase alternating current via induction", "material": "Laminated silicon steel, enameled copper wire"},
            {"name": "Diode Rectifier Bridge", "function": "Converts generated AC power into 14V DC", "material": "Silicon power diodes on aluminum heatsink"},
            {"name": "Voltage Regulator", "function": "Keeps charging voltage stable across engine speeds", "material": "Silicon IC module, carbon brushes"}
        ]
    },
    # --- EVERYDAY ELECTRONICS ---
    {
        "object_name": "Smart TV",
        "category": "Everyday Electronics",
        "materials": "LCD/OLED glass panel; polycarbonate diffuser sheets; aluminum LED backlight strips; FR-4 main/power PCBs; ABS rear cabinet",
        "structure_info": "Ultra-thin display bezel holding multi-layer optical panel, backlight array, T-Con board, smart SoC motherboard, power supply, and downward speakers.",
        "manufacturing_steps": "1. Cleanroom fabrication of TFT-LCD or OLED glass panel; 2. Assembly of LED backlight and optical diffuser stack; 3. SMT manufacturing of power and smart OS boards; 4. Rear chassis mounting, speaker wiring, and color/burn-in testing.",
        "components": [
            {"name": "Display Panel (LCD/OLED)", "function": "Modulates light and color pixels to form 4K/HD video", "material": "Aluminosilicate glass, liquid crystals/organic emitters"},
            {"name": "LED Backlight & Diffuser", "function": "Provides uniform illumination behind LCD pixels", "material": "GaN LEDs on aluminum strip, acrylic/polycarbonate films"},
            {"name": "Smart Mainboard & T-Con", "function": "Runs smart OS, decodes HDMI/Wi-Fi, and drives pixels", "material": "FR-4 PCB, silicon SoC, copper"},
            {"name": "Power Supply & Speakers", "function": "Regulates AC-to-DC rails and outputs stereo audio", "material": "Transformers, capacitors, ferrite magnets, paper cones"}
        ]
    },
    {
        "object_name": "Microwave Oven",
        "category": "Everyday Electronics",
        "materials": "Painted steel outer shell; stainless steel cooking cavity; copper-wound transformer; ceramic/copper magnetron; tempered glass door",
        "structure_info": "Shielded metal cooking chamber with perforated door mesh, turntable motor, high-voltage transformer, magnetron tube, waveguide, and control panel.",
        "manufacturing_steps": "1. Stamping and welding sheet-steel cavity and housing; 2. Assembling magnetron vacuum tube and HV transformer; 3. Mounting door interlock switches and perforated RF screen; 4. Wiring control PCB and RF leakage safety testing.",
        "components": [
            {"name": "Magnetron Tube", "function": "Generates 2.45 GHz microwave radiation to heat food", "material": "Copper anode cavity, ceramic insulators, ferrite magnets"},
            {"name": "High-Voltage Transformer & Capacitor", "function": "Steps up mains voltage to power the magnetron", "material": "Laminated silicon steel, copper windings, aluminum foil"},
            {"name": "Waveguide & Metal Cavity", "function": "Directs microwaves into food and contains RF energy", "material": "Stainless steel, mica waveguide cover"},
            {"name": "Door Mesh & Control Board", "function": "Blocks microwave leakage while letting user see inside", "material": "Perforated steel sheet, tempered glass, FR-4 PCB"}
        ]
    },
    {
        "object_name": "Refrigerator",
        "category": "Everyday Electronics",
        "materials": "Painted galvanized steel cabinet; polyurethane foam insulation; copper/aluminum refrigerant tubing; steel compressor; ABS interior liner",
        "structure_info": "Insulated double-compartment cabinet driven by a closed-loop vapor-compression cycle with compressor, condenser coils, expansion valve, and evaporator.",
        "manufacturing_steps": "1. Sheet-metal forming of outer shell and thermoforming ABS liner; 2. Injecting polyurethane foam insulation between walls; 3. Brazing copper compressor, condenser, and evaporator loop; 4. Vacuuming, charging refrigerant, and thermal testing.",
        "components": [
            {"name": "Compressor", "function": "Pressurizes and circulates refrigerant gas through the system", "material": "Hermetic steel shell, copper motor, cast iron piston"},
            {"name": "Condenser & Evaporator Coils", "function": "Releases heat outside and absorbs heat from inside cabinet", "material": "Copper and aluminum finned tubing"},
            {"name": "Thermal Insulation & Gasket", "function": "Minimizes heat entry and seals cold air inside", "material": "Polyurethane foam, magnetic PVC door gasket"},
            {"name": "Inverter Control Board & Thermostat", "function": "Regulates compressor speed and defrost cycles", "material": "FR-4 PCB, temperature thermistors, relays"}
        ]
    },
    {
        "object_name": "Split Air Conditioner",
        "category": "Everyday Electronics",
        "materials": "ABS indoor casing; powder-coated steel outdoor cabinet; rifled copper coils; hydrophilic aluminum fins; silicon inverter PCB",
        "structure_info": "Two-unit system: indoor unit with evaporator coil and cross-flow blower, linked by insulated copper pipes to outdoor compressor and condenser fan.",
        "manufacturing_steps": "1. Injection molding indoor shell and stamping outdoor cabinet; 2. Expanding copper tubes into stamped aluminum heat-exchanger fins; 3. Installing rotary compressor, blower motors, and inverter PCB; 4. Pressure-leak and cooling capacity testing.",
        "components": [
            {"name": "Indoor Evaporator & Blower", "function": "Absorbs room heat and circulates cooled air", "material": "Copper tubes, aluminum fins, ABS blower wheel"},
            {"name": "Outdoor Rotary Compressor", "function": "Compresses refrigerant vapor to high pressure/temperature", "material": "Steel housing, copper windings, hardened steel rotor"},
            {"name": "Outdoor Condenser & Fan", "function": "Expels absorbed indoor heat to outside air", "material": "Copper-aluminum coil, axial fan blades"},
            {"name": "Inverter PCB & Expansion Valve", "function": "Modulates compressor speed and meters refrigerant flow", "material": "FR-4 PCB, IGBT silicon modules, brass valve"}
        ]
    },
    {
        "object_name": "Wi-Fi Router",
        "category": "Everyday Electronics",
        "materials": "ABS vented plastic enclosure; FR-4 multi-layer PCB; silicon network SoC; aluminum RF shielding cans; copper dipole antennas",
        "structure_info": "Compact desktop networking appliance integrating WAN/LAN Ethernet ports, dual/tri-band RF front-end, network processor, heatsink, and external antennas.",
        "manufacturing_steps": "1. Injection molding vented housing and antenna shells; 2. High-density SMT assembly of network SoC, RAM, and flash; 3. Soldering RF shielding cans and coaxial antenna leads; 4. Firmware flashing and wireless throughput calibration.",
        "components": [
            {"name": "Network SoC & RAM/Flash", "function": "Routes IP packets, runs firewall, and manages Wi-Fi", "material": "Silicon ICs, FR-4 PCB, copper"},
            {"name": "RF Front-End & Shielding", "function": "Amplifies 2.4/5/6 GHz signals while blocking interference", "material": "Silicon/GaAs amplifiers, nickel-silver shield cans"},
            {"name": "External Antennas", "function": "Radiates and receives wireless radio waves", "material": "Copper dipole PCB elements, ABS casing"},
            {"name": "Ethernet Switch & Ports", "function": "Provides wired Gigabit LAN and WAN connections", "material": "Gold-plated copper pins, magnetic isolation transformers"}
        ]
    },
    {
        "object_name": "Power Bank",
        "category": "Everyday Electronics",
        "materials": "Lithium-polymer or 18650 Li-ion cells; anodized aluminum or flame-retardant ABS/PC shell; FR-4 charging PCB; nickel welding strips",
        "structure_info": "Portable rechargeable battery pack combining parallel lithium cells, buck-boost fast-charging circuit, USB-C/A ports, and LED battery indicator.",
        "manufacturing_steps": "1. Capacity-matching and spot-welding lithium cells with nickel strips; 2. SMT assembly of USB-PD buck-boost PCB; 3. Attaching NTC temperature sensor and insulating tape; 4. Ultrasonic shell sealing and safety protection testing.",
        "components": [
            {"name": "Lithium Cell Pack", "function": "Stores portable DC energy (typically 3.7V nominal)", "material": "Lithium-ion / Lithium-polymer cells, nickel strips"},
            {"name": "Buck-Boost & PD Controller PCB", "function": "Steps voltage up/down for 5V-20V fast charging", "material": "FR-4 PCB, silicon PMIC, copper inductors"},
            {"name": "Protection Circuit & Thermistor", "function": "Prevents overcharge, short circuit, and overheating", "material": "MOSFET switches, NTC thermal sensor"},
            {"name": "Protective Casing & Ports", "function": "Shields cells from drops and exposes USB-C/A connectors", "material": "Flame-retardant PC/ABS or aluminum alloy"}
        ]
    },
    {
        "object_name": "Bluetooth Speaker",
        "category": "Everyday Electronics",
        "materials": "ABS/polycarbonate acoustic enclosure; silicone rubber bumpers; woven fabric grille; neodymium speaker drivers; Li-ion battery",
        "structure_info": "Sealed acoustic chamber with full-range drivers, passive bass radiators, Class-D amplifier PCB, Bluetooth SoC, and rechargeable battery.",
        "manufacturing_steps": "1. Molding rigid acoustic shell and rubberized waterproof seals; 2. Assembling speaker cones, magnets, and passive radiators; 3. SMT production of Bluetooth + Class-D amp board; 4. Acoustic chamber sealing, IP waterproof test, and audio sweep.",
        "components": [
            {"name": "Full-Range Drivers & Radiators", "function": "Converts amplified audio signals into rich sound and bass", "material": "Neodymium magnet, copper coil, treated paper/rubber cone"},
            {"name": "Bluetooth & Class-D Amp PCB", "function": "Decodes wireless audio stream and drives speakers efficiently", "material": "FR-4 PCB, silicon DSP/Bluetooth chip"},
            {"name": "Rechargeable Battery", "function": "Powers portable playback for hours", "material": "Cylindrical 18650 or pouch Li-ion battery"},
            {"name": "Sealed Acoustic Enclosure", "function": "Prevents sound cancellation and resists water/dust", "material": "ABS plastic, silicone gaskets, acoustic mesh"}
        ]
    },
    {
        "object_name": "LED Bulb",
        "category": "Everyday Electronics",
        "materials": "Frosted polycarbonate diffuser dome; GaN LED chips on aluminum MCPCB; cast aluminum heatsink; flame-retardant PBT neck; nickel-plated brass base",
        "structure_info": "Solid-state lighting assembly with optical dome, surface-mounted LED array, aluminum thermal core, AC-DC constant-current driver, and screw/bayonet cap.",
        "manufacturing_steps": "1. Molding polycarbonate diffuser and PBT plastic body; 2. Reflow-soldering LED dies onto aluminum-core PCB; 3. Potting driver circuit inside insulated neck; 4. Bonding thermal heatsink, crimping metal base, and lumen/aging test.",
        "components": [
            {"name": "Diffuser Dome", "function": "Spreads directional LED light evenly and prevents glare", "material": "Frosted shatterproof polycarbonate"},
            {"name": "LED Array Board (MCPCB)", "function": "Emits visible white light via phosphor-coated blue LEDs", "material": "Gallium Nitride (GaN) chips, aluminum-backed PCB"},
            {"name": "Thermal Heatsink", "function": "Dissipates junction heat to extend LED lifespan", "material": "Thermally conductive aluminum housing"},
            {"name": "Constant-Current Driver & Base", "function": "Converts AC mains to stable DC and connects to socket", "material": "FR-4 PCB, capacitors, nickel-plated brass"}
        ]
    },
    {
        "object_name": "Electric Kettle",
        "category": "Everyday Electronics",
        "materials": "304 food-grade stainless steel body; nichrome heating element in aluminum plate; polypropylene handle/base; bimetallic thermostat strip",
        "structure_info": "Cordless water vessel sitting on a 360-degree power base, with concealed bottom heating plate, steam tube, and auto shut-off bimetallic switch.",
        "manufacturing_steps": "1. Deep-drawing stainless steel body and polishing interior; 2. Brazing concealed heating tube to bottom plate; 3. Injection molding handle, lid, and 360-degree contact base; 4. Installing bimetallic thermostat and electrical insulation testing.",
        "components": [
            {"name": "Stainless Steel Vessel", "function": "Holds water safely without corrosion or plastic taste", "material": "304 food-grade stainless steel"},
            {"name": "Concealed Heating Element", "function": "Converts electrical resistance into rapid boiling heat", "material": "Nichrome wire inside magnesium-oxide insulated aluminum tube"},
            {"name": "Bimetallic Auto Shut-Off", "function": "Detects boiling steam and disconnects power automatically", "material": "Bonded brass-steel bimetallic disc, copper contacts"},
            {"name": "360-Degree Power Base", "function": "Delivers AC mains power safely through concentric rings", "material": "Polypropylene housing, brass contact rings"}
        ]
    },
    {
        "object_name": "Washing Machine",
        "category": "Everyday Electronics",
        "materials": "Powder-coated steel cabinet; perforated stainless steel drum; polypropylene outer tub; concrete counterweights; copper-wound motor",
        "structure_info": "Shock-damped steel chassis suspending a plastic outer tub, rotating stainless inner drum, drive motor, water inlet/drain pumps, and control PCB.",
        "manufacturing_steps": "1. Stamping and painting steel cabinet panels; 2. Perforating and seam-welding stainless steel drum; 3. Molding outer tub and bolting concrete counterweights; 4. Installing motor, dampers, valves, control PCB, and leak/spin testing.",
        "components": [
            {"name": "Inner Stainless Drum & Outer Tub", "function": "Tumbles laundry while containing wash water", "material": "Perforated stainless steel, fiberglass-reinforced polypropylene"},
            {"name": "Direct-Drive / Belt Motor", "function": "Rotates drum for washing and high-RPM spin drying", "material": "Copper windings, silicon steel, neodymium magnets"},
            {"name": "Counterweights & Shock Dampers", "function": "Stabilizes heavy vibration during high-speed spin cycles", "material": "Cast concrete blocks, steel springs, hydraulic dampers"},
            {"name": "Inlet Valve, Drain Pump & PCB", "function": "Controls water fill, drainage, heating, and wash cycles", "material": "Solenoid valves, impeller pump, conformal-coated FR-4 PCB"}
        ]
    }
]

def seed_extra():
    init_db()
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    added = 0

    for obj in EXTRA_OBJECTS:
        exists = c.execute("SELECT object_id FROM OBJECT_KNOWLEDGE WHERE object_name = ?", (obj["object_name"],)).fetchone()
        if exists:
            continue

        alignment = [
            {
                "step": idx,
                "layer": comp["name"],
                "material": comp["material"],
                "method": f"Stage {idx} - {comp['function']}"
            }
            for idx, comp in enumerate(obj["components"], start=1)
        ]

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
        added += 1

    conn.commit()
    total = c.execute("SELECT COUNT(*) FROM OBJECT_KNOWLEDGE").fetchone()[0]
    conn.close()
    print(f"Added {added} new objects. Total objects in InnerForge DB: {total}")

if __name__ == "__main__":
    seed_extra()