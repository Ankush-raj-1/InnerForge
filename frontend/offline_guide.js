let OFFLINE_LITE = false;

const OFFLINE_DEFAULT_OBJECTS = [
  {
    object_id: 1,
    name: "Smartphone",
    category: "Consumer Electronics",
    image_url: "",
    summary: "Compact multi-layer handheld computer stacking cover glass, OLED panel, mid-frame, stacked logic PCB, battery, and sealed rear housing.",
    materials_text: "Aluminosilicate glass; aluminum/titanium frame; silicon SoC; lithium-polymer cell; copper coils",
    materials: [
      { role: "Display & Cover Glass", name: "Aluminosilicate Glass & OLED", property: "Renders touch visuals and protects front stack", image_url: "" },
      { role: "Mid-Frame Chassis", name: "CNC Aluminum / Titanium", property: "Holds all internal modules rigid without flexing", image_url: "" },
      { role: "Logic Board & SoC", name: "FR-4 HDI PCB & Silicon", property: "Processes OS, wireless radios, and camera data", image_url: "" },
      { role: "Lithium-Polymer Battery", name: "Lithium-Polymer Cell", property: "Supplies regulated DC power across all subsystems", image_url: "" },
      { role: "Rear Housing & Seal", name: "Glass / Polymer & Adhesive", property: "Encloses electronics with dust and water protection", image_url: "" }
    ],
    alignment_order: [
      { step: 1, layer: "Mid-Frame Chassis", material: "CNC Aluminum / Titanium", zone: "Core Spine", interface: "Datum Standoffs & Rails", method: "Primary rigid base that indexes every internal part" },
      { step: 2, layer: "Logic Board & SoC", material: "FR-4 HDI PCB & Silicon", zone: "Core Assembly", interface: "Micro-Screws & Coax Clips", method: "Seats into upper frame recess with thermal pads" },
      { step: 3, layer: "Lithium-Polymer Battery", material: "Lithium-Polymer Cell", zone: "Core Assembly", interface: "Pull-Tab Adhesive & FPC", method: "Locks beside board to keep weight balanced" },
      { step: 4, layer: "Display & Cover Glass", material: "Aluminosilicate Glass & OLED", zone: "Front Layer", interface: "Perimeter Gasket & Flex", method: "Snaps onto front bezel after display flex plugs in" },
      { step: 5, layer: "Rear Housing & Seal", material: "Glass / Polymer & Adhesive", zone: "Rear Closure", interface: "Waterproof Perimeter Bond", method: "Seals the back stack and aligns wireless coil" }
    ]
  },
  {
    object_id: 2,
    name: "Laptop",
    category: "Portable Computing",
    image_url: "",
    summary: "Clamshell portable computer pairing a hinged display lid with a base deck holding keyboard, motherboard, dual-fan heat pipes, and battery.",
    materials_text: "Anodized aluminum shell; FR-4 motherboard; copper heat pipes; lithium-ion battery; LCD/OLED panel",
    materials: [
      { role: "Display Lid & Hinges", name: "Aluminum & LCD/OLED", property: "Provides hinged screen viewing and webcam housing", image_url: "" },
      { role: "Keyboard & Palmrest Deck", name: "CNC Aluminum & ABS", property: "Houses key switches, trackpad, and structural top deck", image_url: "" },
      { role: "Motherboard & CPU/GPU", name: "FR-4 PCB & Silicon", property: "Executes computing, graphics, RAM, and I/O ports", image_url: "" },
      { role: "Copper Thermal Module", name: "Copper Heat Pipes & Fans", property: "Moves processor heat out through rear exhaust vents", image_url: "" },
      { role: "Battery & Bottom Cover", name: "Li-ion Pack & Aluminum", property: "Powers mobile operation and seals base airflow", image_url: "" }
    ],
    alignment_order: [
      { step: 1, layer: "Keyboard & Palmrest Deck", material: "CNC Aluminum & ABS", zone: "Base Datum", interface: "Threaded Brass Inserts", method: "Top deck inverted as the primary build fixture" },
      { step: 2, layer: "Motherboard & CPU/GPU", material: "FR-4 PCB & Silicon", zone: "Core Assembly", interface: "Standoff Screws & Ribbons", method: "Aligns USB/HDMI ports cleanly with side cutouts" },
      { step: 3, layer: "Copper Thermal Module", material: "Copper Heat Pipes & Fans", zone: "Thermal Layer", interface: "Spring-Loaded Die Screws", method: "Clamps evenly onto CPU/GPU with thermal paste" },
      { step: 4, layer: "Display Lid & Hinges", material: "Aluminum & LCD/OLED", zone: "Upper Hinge", interface: "High-Torque Hinge Bolts", method: "Mounts to rear corner bosses and routes eDP cable" },
      { step: 5, layer: "Battery & Bottom Cover", material: "Li-ion Pack & Aluminum", zone: "Bottom Closure", interface: "Perimeter Torx Fasteners", method: "Plugs power header last and closes airflow duct" }
    ]
  },
  {
    object_id: 3,
    name: "V8 Engine",
    category: "Engines",
    image_url: "",
    summary: "Eight-cylinder 90-degree V-block engine converting combustion pressure from pistons and rods into high-torque crankshaft rotation.",
    materials_text: "Cast aluminum V-block; forged 4340 steel crankshaft; aluminum pistons; alloy steel valves; iron liners",
    materials: [
      { role: "V8 Cylinder Block", name: "Cast Aluminum & Iron Liners", property: "Forms rigid 90-degree V housing for all 8 cylinders", image_url: "" },
      { role: "Crankshaft & Main Caps", name: "Forged 4340 Alloy Steel", property: "Turns linear piston strokes into rotational torque", image_url: "" },
      { role: "Pistons & Connecting Rods", name: "Forged Aluminum & Steel", property: "Seals combustion chambers and drives crank throws", image_url: "" },
      { role: "Cylinder Heads & Valvetrain", name: "Aluminum & Steel Valves", property: "Times air-fuel intake and exhaust gas release", image_url: "" },
      { role: "Timing Drive & Oil Pan", name: "Steel Chain & Cast Sump", property: "Synchronizes camshafts and holds pressurized oil", image_url: "" }
    ],
    alignment_order: [
      { step: 1, layer: "V8 Cylinder Block", material: "Cast Aluminum & Iron Liners", zone: "Base Foundation", interface: "Machined Main Saddles", method: "Engine stand datum for all rotating clearances" },
      { step: 2, layer: "Crankshaft & Main Caps", material: "Forged 4340 Alloy Steel", zone: "Rotating Core", interface: "Cross-Bolted Bearing Caps", method: "Drops onto oiled shell bearings with thrust check" },
      { step: 3, layer: "Pistons & Connecting Rods", material: "Forged Aluminum & Steel", zone: "Cylinder Core", interface: "Ring Compressor & Rod Bolts", method: "Guides each piston into its matched cylinder bore" },
      { step: 4, layer: "Cylinder Heads & Valvetrain", material: "Aluminum & Steel Valves", zone: "Upper Deck", interface: "MLS Gasket & Dowel Pins", method: "Torqued from center outward to seal combustion" },
      { step: 5, layer: "Timing Drive & Oil Pan", material: "Steel Chain & Cast Sump", zone: "Final Closure", interface: "Timing Marks & Perimeter Seal", method: "Locks crank-to-cam phase and seals oil sump" }
    ]
  },
  {
    object_id: 4,
    name: "Sports Car",
    category: "Cars",
    image_url: "",
    summary: "Low-slung performance vehicle uniting a rigid monocoque chassis, high-output powertrain, double-wishbone suspension, and disc brakes.",
    materials_text: "Carbon-fiber/aluminum chassis; forged steel drivetrain; carbon-ceramic brakes; forged alloy wheels; performance rubber",
    materials: [
      { role: "Chassis Safety Cell", name: "Carbon Fiber / Aluminum", property: "Maintains torsional stiffness and protects occupants", image_url: "" },
      { role: "Engine & Dual-Clutch Gearbox", name: "Aluminum & Alloy Steel", property: "Generates high output and shifts power rapidly", image_url: "" },
      { role: "Double-Wishbone Suspension", name: "Forged Aluminum & Steel", property: "Controls wheel camber and absorbs road bumps", image_url: "" },
      { role: "Disc Brake System", name: "Carbon-Ceramic & Aluminum", property: "Dissipates high-speed kinetic energy cleanly", image_url: "" },
      { role: "Aero Body & Forged Wheels", name: "Composite Panels & Al 6061", property: "Channels airflow for downforce and road grip", image_url: "" }
    ],
    alignment_order: [
      { step: 1, layer: "Chassis Safety Cell", material: "Carbon Fiber / Aluminum", zone: "Primary Spine", interface: "Laser Datum Pickup Points", method: "Rigid central tub anchoring front and rear subframes" },
      { step: 2, layer: "Engine & Dual-Clutch Gearbox", material: "Aluminum & Alloy Steel", zone: "Powertrain Core", interface: "Damped Subframe Mounts", method: "Mated low and central to minimize center of gravity" },
      { step: 3, layer: "Double-Wishbone Suspension", material: "Forged Aluminum & Steel", zone: "Corner Assembly", interface: "Spherical Bearings & Arms", method: "Bolts to subframe pickups for exact geometry" },
      { step: 4, layer: "Disc Brake System", material: "Carbon-Ceramic & Aluminum", zone: "Hub Assembly", interface: "Radial Caliper Mounts", method: "Centers rotor on hub with bled hydraulic lines" },
      { step: 5, layer: "Aero Body & Forged Wheels", material: "Composite Panels & Al 6061", zone: "Outer Envelope", interface: "Panel Gap Jigs & Lug Torque", method: "Completes aerodynamic skin and 4-wheel alignment" }
    ]
  },
  {
    object_id: 5,
    name: "Electric Vehicle Battery Pack",
    category: "Automobiles",
    image_url: "",
    summary: "Armored underfloor high-voltage battery integrating liquid cooling channels, lithium cell modules, copper busbars, and BMS electronics.",
    materials_text: "Lithium NMC/LFP cells; extruded aluminum crash frame; copper busbars; thermal adhesive; FR-4 BMS",
    materials: [
      { role: "Armored Underbody Tray", name: "Extruded Aluminum & Steel", property: "Shields cells from road debris and side impacts", image_url: "" },
      { role: "Liquid Cooling Plate", name: "Brazed Aluminum Channels", property: "Keeps cells inside optimal 20-35 C thermal window", image_url: "" },
      { role: "Lithium Cell Modules", name: "Lithium NMC / LFP Cells", property: "Stores 400V-800V DC traction energy", image_url: "" },
      { role: "Copper HV Busbars & BMS", name: "Nickel-Plated Copper & PCB", property: "Links high current safely while monitoring each cell", image_url: "" },
      { role: "Sealed Top Lid & Vent", name: "Composite / Steel & Gasket", property: "Provides IP67 waterproof and pressure-relief closure", image_url: "" }
    ],
    alignment_order: [
      { step: 1, layer: "Armored Underbody Tray", material: "Extruded Aluminum & Steel", zone: "Base Armor", interface: "Welded Extrusion Frame", method: "Forms waterproof floor cavity and impact rails" },
      { step: 2, layer: "Liquid Cooling Plate", material: "Brazed Aluminum Channels", zone: "Thermal Base", interface: "Thermal Interface Paste", method: "Seats flat on tray floor with sealed coolant ports" },
      { step: 3, layer: "Lithium Cell Modules", material: "Lithium NMC / LFP Cells", zone: "Energy Core", interface: "Structural Thermal Adhesive", method: "Bonded directly onto cooling plate for heat extraction" },
      { step: 4, layer: "Copper HV Busbars & BMS", material: "Nickel-Plated Copper & PCB", zone: "High-Voltage Layer", interface: "Laser Weld & Sense Harness", method: "Joins modules in series with insulated HV contactors" },
      { step: 5, layer: "Sealed Top Lid & Vent", material: "Composite / Steel & Gasket", zone: "Top Closure", interface: "Compression Gasket & Bolts", method: "Seals enclosure and passes helium leak inspection" }
    ]
  },
  {
    object_id: 6,
    name: "Fighter Jet",
    category: "Military & Aviation",
    image_url: "",
    summary: "Supersonic stealth airframe combining titanium load bulkheads, carbon-composite skin, AESA nose radar, and an afterburning turbofan.",
    materials_text: "Carbon-fiber composite; Ti-6Al-4V titanium; Inconel nickel superalloy; GaN radar modules; polycarbonate canopy",
    materials: [
      { role: "Titanium Center Bulkheads", name: "Ti-6Al-4V Titanium", property: "Carries wing-root G-loads and landing gear forces", image_url: "" },
      { role: "Afterburning Turbofan", name: "Inconel & Titanium Alloy", property: "Delivers supersonic thrust with vectoring exhaust", image_url: "" },
      { role: "AESA Radar & Avionics", name: "Gallium Nitride & Silicon", property: "Tracks long-range targets and runs fly-by-wire", image_url: "" },
      { role: "Cockpit & Ejection Seat", name: "Polycarbonate & Composite", property: "Protects pilot with HUD display and escape rocket", image_url: "" },
      { role: "Stealth Composite Skin", name: "Carbon-Fiber & RAM Coating", property: "Shapes airflow and minimizes radar reflection", image_url: "" }
    ],
    alignment_order: [
      { step: 1, layer: "Titanium Center Bulkheads", material: "Ti-6Al-4V Titanium", zone: "Primary Spine", interface: "Laser-Tracked Assembly Jig", method: "Establishes master fuselage and wing-root datum" },
      { step: 2, layer: "Afterburning Turbofan", material: "Inconel & Titanium Alloy", zone: "Aft Core", interface: "Rail-Guided Thrust Mounts", method: "Slides into rear bay along intake duct centerline" },
      { step: 3, layer: "AESA Radar & Avionics", material: "Gallium Nitride & Silicon", zone: "Forward Core", interface: "EMI-Shielded Rack & Harness", method: "Mounts nose radar array and cooling avionics bays" },
      { step: 4, layer: "Cockpit & Ejection Seat", material: "Polycarbonate & Composite", zone: "Upper Forward", interface: "Canopy Hinges & Rails", method: "Installs pilot station and zero-zero ejection rails" },
      { step: 5, layer: "Stealth Composite Skin", material: "Carbon-Fiber & RAM Coating", zone: "Outer Envelope", interface: "Flush Fasteners & Edge Seal", method: "Closes airframe with sawtooth panel alignment" }
    ]
  }
];

function isOfflineLite() {
  return OFFLINE_LITE;
}

function syncOfflineObjects() {
  ALL_OBJECTS = OFFLINE_DEFAULT_OBJECTS;
  CURRENT_FILTERED = ALL_OBJECTS;
  ACTIVE_CATEGORY = "All";
  const dl = document.getElementById("objectSuggestions");
  if (dl) dl.innerHTML = ALL_OBJECTS.map(o => `<option value="${escAttr(o.name)}">`).join("");
  renderCategoryFilters();
}

function enableOfflineLiteMode(autoTriggered = false) {
  const isStandalone = window.matchMedia("(display-mode: standalone)").matches || window.navigator.standalone === true;
  if (!isStandalone) return;
  OFFLINE_LITE = true;
  document.body.classList.add("offline-lite");
  const banner = document.getElementById("offlineBanner");
  if (banner) banner.classList.remove("hidden");
  const btn = document.getElementById("offlineToggleBtn");
  if (btn) {
    btn.textContent = "Go Online";
    btn.classList.add("active");
  }
  syncOfflineObjects();

  const hash = window.location.hash || "#home";
  if (hash.startsWith("#materials") || hash === "#compare" || hash === "#dashboard" || hash === "#history" || hash.endsWith("/manufacturing")) {
    window.location.hash = "#home";
  }
  router();
  if (autoTriggered) showToast("Offline Lite Mode active: 6 default objects loaded.");
}

async function tryReconnectOnline() {
  if (!navigator.onLine) {
    showToast("No internet or server connection detected. Staying in Offline Lite Mode.", true);
    return;
  }
  try {
    const res = await fetch("/api/search?q=");
    const data = await res.json();
    if (!res.ok || data.offline || !data.results || !data.results.length) throw new Error("offline");

    OFFLINE_LITE = false;
    document.body.classList.remove("offline-lite");
    const banner = document.getElementById("offlineBanner");
    if (banner) banner.classList.add("hidden");
    const btn = document.getElementById("offlineToggleBtn");
    if (btn) {
      btn.textContent = "Offline Mode";
      btn.classList.remove("active");
    }
    ALL_OBJECTS = data.results;
    CURRENT_FILTERED = ALL_OBJECTS;
    ACTIVE_CATEGORY = "All";
    document.getElementById("objectSuggestions").innerHTML = ALL_OBJECTS.map(o => `<option value="${escAttr(o.name)}">`).join("");
    renderCategoryFilters();
    loadRecentBar();
    router();
    showToast(`Online Mode restored: all ${ALL_OBJECTS.length} objects available.`);
  } catch {
    enableOfflineLiteMode(false);
    showToast("Server unreachable. Staying in Offline Lite Mode.", true);
  }
}

function toggleOfflineDemo() {
  if (OFFLINE_LITE) {
    tryReconnectOnline();
  } else {
    enableOfflineLiteMode(false);
    showToast("Switched to Offline Lite Mode (6 default objects).");
  }
}

function offlineLocalSearch(query) {
  const q = query.trim().toLowerCase();
  if (!q) {
    CURRENT_FILTERED = ALL_OBJECTS;
    go("#home");
    renderHomeGrid(CURRENT_FILTERED);
    return;
  }
  const hits = ALL_OBJECTS.filter(o =>
    o.name.toLowerCase().includes(q) ||
    o.category.toLowerCase().includes(q) ||
    o.materials_text.toLowerCase().includes(q)
  );
  CURRENT_FILTERED = hits;
  if (hits.length === 1) go(`#object/${hits[0].object_id}`);
  else {
    go("#home");
    renderHomeGrid(hits, hits.length ? `Offline matches for "${query}" (${hits.length})` : `No default offline match for "${query}"`);
  }
}

function initOfflineListeners() {
  window.addEventListener("offline", () => enableOfflineLiteMode(true));
  window.addEventListener("online", () => tryReconnectOnline());
}

/* ==========================================================================
   GUIDED LAYERING ENGINE (Step-by-Step Assembly Guidance)
   ========================================================================== */
function getStepGuidance(obj, idx) {
  const layers = obj.alignment_order || [];
  const step = layers[idx] || { step: idx + 1, layer: obj.name, material: obj.materials_text, interface: "Structural Mount", zone: "Layer" };
  const prev = idx > 0 ? layers[idx - 1] : null;
  const next = idx < layers.length - 1 ? layers[idx + 1] : null;
  const txt = `${step.layer} ${step.material} ${step.interface || ""}`.toLowerCase();

  const prerequisite = prev
    ? `Requires Step ${prev.step} (${prev.layer}) to be fully seated and locked first.`
    : `Foundation Stage: Establish this layer flat on the assembly fixture as your master alignment datum.`;

  let action = `Index ${step.layer} onto its mounting bosses using ${step.interface || "precision fasteners"} and apply even tightening sequence.`;
  let check = `Verify flush seating around all edges with zero wobble before moving to the next layer.`;

  if (/glass|display|oled|lcd|lens|optic|canopy/.test(txt)) {
    action = `Clean dust from the mating surface, connect ribbon/optics carefully, and lower ${step.layer} straight down without twisting.`;
    check = `Check for zero trapped air gaps, unpinched flex cables, and uniform perimeter bezel gap (< 0.2 mm).`;
  } else if (/pcb|board|soc|chip|radar|avionics|bms|sensor|controller/.test(txt)) {
    action = `Ground yourself against ESD, align port cutouts first, then seat ${step.layer} onto brass/metal standoffs before tightening screws.`;
    check = `Confirm every ribbon/coax plug clicks cleanly and no board flex occurs when fasteners are snug.`;
  } else if (/battery|cell|lithium/.test(txt)) {
    action = `Place ${step.layer} flat into its insulated bay without bending the pouch/casing; leave the main power header unplugged until wiring is verified.`;
    check = `Confirm zero sharp edges near the cell pack and verify thermal pad contact across the base.`;
  } else if (/piston|crank|gear|rotor|shaft|turbine|engine|motor|brake/.test(txt)) {
    action = `Lubricate mating surfaces, match timing/keyway index marks, and torque fasteners in a cross-pattern to prevent binding.`;
    check = `Spin the rotating assembly by hand to confirm smooth travel, zero scraping, and correct end-play.`;
  } else if (/cool|fan|heat|coil|thermal|condenser|evaporator/.test(txt)) {
    action = `Apply an even thermal interface layer and tighten mounting springs diagonally so pressure spreads uniformly across the hot surface.`;
    check = `Ensure airflow vents and fluid manifolds sit unobstructed and pressure-tight.`;
  } else if (/seal|lid|cover|housing|skin|closure|pan/.test(txt)) {
    action = `Inspect the perimeter gasket for continuous contact, align locating pins, and fasten in alternating opposite corners.`;
    check = `Perform final seam inspection, fastener torque check, and functional power/leak test.`;
  }

  const nextHint = next
    ? `Next: Step ${next.step} (${next.layer}) will mount directly over this assembly.`
    : `Final Layer Reached: All ${layers.length} layers are now aligned in proper structural sequence.`;

  return { step, prerequisite, action, check, nextHint, total: layers.length };
}

function buildLayerGuidanceHtml(obj, idx) {
  const g = getStepGuidance(obj, idx);
  return `
    <div class="guide-panel">
      <div class="guide-head">
        <div>
          <span class="pro-spec-label">STEP-BY-STEP ASSEMBLY GUIDANCE</span>
          <h4 style="color:#FFF;font-size:0.98rem;margin-top:2px;">Guiding Layer ${g.step.step} of ${g.total}: ${g.step.layer}</h4>
        </div>
        <div class="seq-controls">
          <button class="btn-sm" onclick="stepAlignment(${obj.object_id}, -1)" ${idx <= 0 ? "disabled" : ""}>&larr; Prev Guide</button>
          <button class="btn-sm" onclick="stepAlignment(${obj.object_id}, 1)" ${idx >= g.total - 1 ? "disabled" : ""}>Next Guide &rarr;</button>
        </div>
      </div>
      <div class="guide-grid">
        <div class="guide-item">
          <span class="guide-tag">1. Prerequisite</span>
          <p>${g.prerequisite}</p>
        </div>
        <div class="guide-item">
          <span class="guide-tag">2. How to Align</span>
          <p>${g.action}</p>
        </div>
        <div class="guide-item">
          <span class="guide-tag">3. Alignment Check</span>
          <p>${g.check}</p>
        </div>
        <div class="guide-item">
          <span class="guide-tag">4. Sequence Flow</span>
          <p>${g.nextHint}</p>
        </div>
      </div>
    </div>
  `;
}

function updateLayerGuidance(obj, idx) {
  const box = document.getElementById(`guide-box-${obj.object_id}`);
  if (box) box.innerHTML = buildLayerGuidanceHtml(obj, idx);
}