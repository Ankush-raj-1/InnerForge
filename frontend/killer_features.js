let EXPLODER_STATE = {
  objId: null,
  rotX: 56,
  rotZ: -32,
  spread: 48,
  zoom: 1.0,
  assembled: false,
  dragging: false,
  moved: false,
  startX: 0,
  startY: 0,
  pointers: new Map(),
  pinchStartDist: 0,
  pinchStartZoom: 1.0,
  lastTapTime: 0,
  spinTimer: null,
  animFrame: null
};

const MATERIAL_LAB_DATA = [
  {
    slug: "titanium",
    name: "Titanium Alloy (Ti-6Al-4V)",
    matchKey: "titanium",
    family: "Aerospace Structural Metal",
    density: "4.43 g/cm3", densityNum: 4.43,
    melting: "1,660 C (Service ~400 C)", tempNum: 400,
    tensile: "950 MPa", tensileNum: 950,
    conductivity: "6.7 W/mK (Low thermal)", costIndex: 6.5,
    scores: { Strength: 94, Heat: 82, Lightweight: 78, Conductivity: 22, Machinability: 38 },
    summary: "Used in fighter jet bulkheads, superbike exhausts, and flagship frames. Nearly as strong as alloy steel at almost half the weight and naturally corrosion-resistant.",
    tradeoff: "High refining cost and slow CNC machining because low thermal conductivity traps heat at the cutting edge.",
    usedFor: "Fighter jet frames, turbofan fan edges, Formula 1 Halo, superbike valves & exhausts, flagship phone frames."
  },
  {
    slug: "aluminum",
    name: "Aluminum Alloy (6061-T6 / 7075)",
    matchKey: "aluminum",
    family: "Lightweight Non-Ferrous Metal",
    density: "2.70 g/cm3", densityNum: 2.70,
    melting: "660 C (Service ~180 C)", tempNum: 180,
    tensile: "420 MPa", tensileNum: 420,
    conductivity: "167 W/mK (High thermal)", costIndex: 1.6,
    scores: { Strength: 68, Heat: 45, Lightweight: 88, Conductivity: 82, Machinability: 92 },
    summary: "The everyday workhorse for engine blocks, laptops, and heatsinks. Easy to CNC, extrude, or die-cast while shedding heat quickly.",
    tradeoff: "Lower fatigue ceiling than steel and softens rapidly above 200 C.",
    usedFor: "Engine blocks, EV battery enclosures, laptop chassis, forged wheels, AC heat-exchanger fins."
  },
  {
    slug: "carbon",
    name: "Carbon-Fiber Composite (CFRP)",
    matchKey: "carbon",
    family: "Polymer Matrix Composite",
    density: "1.58 g/cm3", densityNum: 1.58,
    melting: "Resin Tg ~200 C", tempNum: 200,
    tensile: "2,200 MPa (Along fibers)", tensileNum: 2200,
    conductivity: "Directional / Low", costIndex: 8.0,
    scores: { Strength: 98, Heat: 62, Lightweight: 98, Conductivity: 30, Machinability: 45 },
    summary: "Carbon filaments locked in autoclave-cured epoxy resin. Delivers extreme stiffness at minimal weight.",
    tradeoff: "Costly autoclave curing, brittle under sharp point impact, and hard to recycle.",
    usedFor: "Formula 1 monocoques, fighter jet skins, turbofan fan blades, supercar tubs, drone arms."
  },
  {
    slug: "nickel",
    name: "Nickel Superalloy (Inconel 718)",
    matchKey: "nickel",
    family: "High-Temperature Superalloy",
    density: "8.19 g/cm3", densityNum: 8.19,
    melting: "1,336 C (Service ~980 C)", tempNum: 980,
    tensile: "1,240 MPa", tensileNum: 1240,
    conductivity: "11.4 W/mK", costIndex: 9.2,
    scores: { Strength: 95, Heat: 99, Lightweight: 25, Conductivity: 24, Machinability: 25 },
    summary: "Engineered for glowing-hot jet turbines and turbochargers. Keeps structural strength where steel softens and aluminum melts.",
    tradeoff: "Very dense, expensive, and rapidly wears down CNC cutters.",
    usedFor: "Turbocharger turbine wheels, jet combustors, single-crystal turbine blades."
  },
  {
    slug: "steel",
    name: "Alloy & High-Yield Steel (4340 / HY-100)",
    matchKey: "steel",
    family: "Ferrous Structural Alloy",
    density: "7.85 g/cm3", densityNum: 7.85,
    melting: "1,480 C (Service ~500 C)", tempNum: 500,
    tensile: "1,050 MPa", tensileNum: 1050,
    conductivity: "44 W/mK", costIndex: 1.0,
    scores: { Strength: 92, Heat: 78, Lightweight: 32, Conductivity: 42, Machinability: 74 },
    summary: "Unbeatable mix of toughness, fatigue life, and low cost. Can be forged, case-hardened for gears, or rolled into pressure hulls.",
    tradeoff: "High weight density and needs alloying or coatings to resist rust.",
    usedFor: "V8 crankshafts, manual transmission gears, submarine hulls, tank cannons, excavator booms."
  },
  {
    slug: "copper",
    name: "Electrolytic Copper (C11000)",
    matchKey: "copper",
    family: "High-Conductivity Metal",
    density: "8.96 g/cm3", densityNum: 8.96,
    melting: "1,085 C (Service ~300 C)", tempNum: 300,
    tensile: "220 MPa", tensileNum: 220,
    conductivity: "401 W/mK | 100% IACS", costIndex: 3.1,
    scores: { Strength: 42, Heat: 68, Lightweight: 22, Conductivity: 99, Machinability: 78 },
    summary: "Moves electricity and heat better than almost any practical metal. Essential for motor coils, busbars, PCB traces, and heat pipes.",
    tradeoff: "Heavy and mechanically soft compared to structural alloys.",
    usedFor: "EV high-voltage busbars, motor windings, laptop heat pipes, motherboard traces, refrigerator coils."
  },
  {
    slug: "silicon",
    name: "Monocrystalline Silicon (9N Pure)",
    matchKey: "silicon",
    family: "Semiconductor Crystal",
    density: "2.33 g/cm3", densityNum: 2.33,
    melting: "1,414 C (Junction ~105 C)", tempNum: 105,
    tensile: "170 MPa (Brittle crystal)", tensileNum: 170,
    conductivity: "148 W/mK (Tunable)", costIndex: 7.5,
    scores: { Strength: 55, Heat: 60, Lightweight: 85, Conductivity: 75, Machinability: 50 },
    summary: "Refined to 99.9999999% purity and patterned with UV light to hold billions of transistor switches or harvest solar power.",
    tradeoff: "Requires cleanroom fabrication and fractures immediately if flexed.",
    usedFor: "CPUs, smartphone SoCs, CMOS camera sensors, solar cells, VR & console chips."
  },
  {
    slug: "glass",
    name: "Aluminosilicate & Optical Glass",
    matchKey: "glass",
    family: "Amorphous Ceramic",
    density: "2.45 g/cm3", densityNum: 2.45,
    melting: "Softens ~850 C (Service ~400 C)", tempNum: 400,
    tensile: "350 MPa (Surface compressed)", tensileNum: 350,
    conductivity: "1.1 W/mK (Insulator)", costIndex: 2.2,
    scores: { Strength: 64, Heat: 75, Lightweight: 76, Conductivity: 12, Machinability: 40 },
    summary: "Chemically strengthened in molten salt baths or ground to sub-micron optical precision for screens and lenses.",
    tradeoff: "Zero plastic flex — deep micro-cracks propagate instantly.",
    usedFor: "Smartphone touchscreens, camera lens groups, solar glazing, projector optics, watch crystals."
  },
  {
    slug: "lithium",
    name: "Lithium Battery Chemistry (NMC / LFP)",
    matchKey: "lithium",
    family: "Electrochemical Energy Storage",
    density: "Pack ~2.0 g/cm3", densityNum: 2.0,
    melting: "Safe band 0 C to 55 C", tempNum: 55,
    tensile: "150 MPa (Cell casing)", tensileNum: 150,
    conductivity: "High ionic / electrical bus", costIndex: 4.5,
    scores: { Strength: 35, Heat: 38, Lightweight: 84, Conductivity: 86, Machinability: 60 },
    summary: "Shuttles lithium ions between electrodes to pack rechargeable energy into phones, drones, and EVs.",
    tradeoff: "Gradual cycle fade and strict thermal/BMS protection needed.",
    usedFor: "EV battery packs, smartphones, laptops, power banks, drones, earbuds."
  },
  {
    slug: "fr4",
    name: "FR-4 Fiberglass Epoxy Laminate",
    matchKey: "fr-4",
    family: "Flame-Retardant Electronic Substrate",
    density: "1.85 g/cm3", densityNum: 1.85,
    melting: "Tg 160 C", tempNum: 160,
    tensile: "310 MPa", tensileNum: 310,
    conductivity: "Electrical Insulator", costIndex: 1.4,
    scores: { Strength: 72, Heat: 65, Lightweight: 84, Conductivity: 10, Machinability: 86 },
    summary: "Woven fiberglass cloth in flame-retardant epoxy that supports multi-layer copper circuit boards rigidly.",
    tradeoff: "Low thermal conductivity; high-wattage LEDs switch to aluminum-core boards.",
    usedFor: "Motherboards, routers, gaming consoles, BMS controllers, keyboard PCBs."
  }
];

/* ==========================================================================
   1. UPGRADED VOLUMETRIC 3D CUTAWAY + GESTURES (a: Zoom, b: Double-Tap)
   ========================================================================== */
function build3DExploderHtml(obj) {
  const layers = obj.alignment_order || [];
  if (!layers.length) return "";
  return `
    <div class="exploder-card">
      <div class="exploder-head">
        <div>
          <span class="pro-spec-label">INTERACTIVE 3D VOLUMETRIC CUTAWAY</span>
          <div style="font-size:0.8rem;color:#9CA3AF;">
            Drag to orbit &bull; Scroll or pinch to zoom &bull; Double-click stage to assemble/explode &bull; Tap any slab to inspect or buy
          </div>
        </div>
        <div class="exploder-controls">
          <button class="btn-sm" onclick="set3DPreset(${obj.object_id}, 'iso')">Isometric</button>
          <button class="btn-sm" onclick="set3DPreset(${obj.object_id}, 'top')">Top</button>
          <button class="btn-sm" onclick="set3DPreset(${obj.object_id}, 'side')">Side</button>
          <button class="btn-sm" onclick="adjust3DZoom(${obj.object_id}, -0.15)" title="Zoom Out">&minus;</button>
          <button class="btn-sm" onclick="adjust3DZoom(${obj.object_id}, 0.15)" title="Zoom In">+</button>
          <label class="slider-wrap">
            <span>Explode</span>
            <input type="range" id="explodeSlider-${obj.object_id}" min="8" max="72" value="48" oninput="set3DExplode(${obj.object_id}, this.value)" />
          </label>
          <button class="btn-sm" id="spinBtn-${obj.object_id}" onclick="toggle3DSpin(${obj.object_id})">&#10227; Spin</button>
          <button class="btn-sm" onclick="set3DPreset(${obj.object_id}, 'reset')">Reset</button>
        </div>
      </div>

      <div class="exploder-stage" id="exploderStage-${obj.object_id}">
        <div class="exploder-hud" id="exploderHud-${obj.object_id}">X: 56&deg; | Z: -32&deg; | ZOOM: 100% | SPREAD: 48mm</div>
        <div class="exploder-cube" id="exploderCube-${obj.object_id}">
          <div class="axis-rod" id="axisRod-${obj.object_id}"></div>
          <div class="base-grid-plate"></div>
          ${layers.map((a, idx) => `
            <div class="layer-3d ${idx === 0 ? "active" : ""}" data-idx="${idx}" onclick="on3DLayerClick(${obj.object_id}, ${idx})">
              <div class="layer-3d-badge">L${a.step} &bull; ${a.zone || ("Layer " + a.step)}</div>
              <div class="layer-3d-elev" id="elev-${obj.object_id}-${idx}"></div>
              <img src="${resolveImg(a.image_url, a.layer, a.material)}" onerror="this.onerror=null;this.src=getPartSvgDataUri(this.alt);" alt="${escAttr(a.layer)}" />
              <div class="layer-3d-meta">
                <div class="layer-3d-title">${a.layer}</div>
                <div class="layer-3d-mat">${a.material}</div>
                <div class="layer-3d-iface">${a.interface || "Precision mount"}</div>
              </div>
            </div>
          `).join("")}
        </div>
        <div class="exploder-hint">DRAG: ORBIT &bull; WHEEL/PINCH: ZOOM &bull; DBL-CLICK: ASSEMBLE</div>
      </div>
    </div>
  `;
}

function init3DExploder(objId) {
  stop3DSpin();
  EXPLODER_STATE.objId = objId;
  EXPLODER_STATE.rotX = 56;
  EXPLODER_STATE.rotZ = -32;
  EXPLODER_STATE.spread = 48;
  EXPLODER_STATE.zoom = 1.0;
  EXPLODER_STATE.assembled = false;
  EXPLODER_STATE.pointers.clear();
  apply3DTransform(objId);

  const stage = document.getElementById(`exploderStage-${objId}`);
  if (!stage) return;

  // Gesture (a): Scroll-wheel zoom
  stage.addEventListener("wheel", (e) => {
    e.preventDefault();
    const delta = e.deltaY < 0 ? 0.1 : -0.1;
    adjust3DZoom(objId, delta);
  }, { passive: false });

  // Gesture (b): Double-click smoothly toggles assembled <-> exploded
  stage.addEventListener("dblclick", (e) => {
    if (e.target.closest("button") || e.target.closest("input")) return;
    toggle3DAssemble(objId);
  });

  // Orbit drag + two-finger pinch zoom + double-tap on touch
  stage.onpointerdown = (e) => {
    if (e.target.tagName === "INPUT" || e.target.tagName === "BUTTON") return;
    EXPLODER_STATE.pointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
    stage.setPointerCapture(e.pointerId);

    if (EXPLODER_STATE.pointers.size === 2) {
      const pts = Array.from(EXPLODER_STATE.pointers.values());
      EXPLODER_STATE.pinchStartDist = Math.hypot(pts[0].x - pts[1].x, pts[0].y - pts[1].y);
      EXPLODER_STATE.pinchStartZoom = EXPLODER_STATE.zoom;
      EXPLODER_STATE.dragging = false;
      EXPLODER_STATE.moved = true;
      return;
    }

    if (e.pointerType === "touch") {
      const now = Date.now();
      if (now - EXPLODER_STATE.lastTapTime < 300) {
        toggle3DAssemble(objId);
        EXPLODER_STATE.lastTapTime = 0;
        return;
      }
      EXPLODER_STATE.lastTapTime = now;
    }

    EXPLODER_STATE.dragging = true;
    EXPLODER_STATE.moved = false;
    EXPLODER_STATE.startX = e.clientX;
    EXPLODER_STATE.startY = e.clientY;
    stage.style.cursor = "grabbing";
  };

  stage.onpointermove = (e) => {
    if (EXPLODER_STATE.pointers.has(e.pointerId)) {
      EXPLODER_STATE.pointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
    }
    if (EXPLODER_STATE.pointers.size === 2) {
      const pts = Array.from(EXPLODER_STATE.pointers.values());
      const dist = Math.hypot(pts[0].x - pts[1].x, pts[0].y - pts[1].y);
      if (EXPLODER_STATE.pinchStartDist > 0) {
        const ratio = dist / EXPLODER_STATE.pinchStartDist;
        EXPLODER_STATE.zoom = Math.max(0.65, Math.min(1.65, EXPLODER_STATE.pinchStartZoom * ratio));
        apply3DTransform(objId);
      }
      return;
    }
    if (!EXPLODER_STATE.dragging) return;
    const dx = e.clientX - EXPLODER_STATE.startX;
    const dy = e.clientY - EXPLODER_STATE.startY;
    if (Math.abs(dx) > 4 || Math.abs(dy) > 4) EXPLODER_STATE.moved = true;
    EXPLODER_STATE.startX = e.clientX;
    EXPLODER_STATE.startY = e.clientY;
    EXPLODER_STATE.rotZ += dx * 0.55;
    EXPLODER_STATE.rotX = Math.max(8, Math.min(86, EXPLODER_STATE.rotX - dy * 0.45));
    apply3DTransform(objId);
  };

  const endPtr = (e) => {
    EXPLODER_STATE.pointers.delete(e.pointerId);
    if (EXPLODER_STATE.pointers.size < 2) EXPLODER_STATE.pinchStartDist = 0;
    if (EXPLODER_STATE.pointers.size === 0) {
      EXPLODER_STATE.dragging = false;
      stage.style.cursor = "grab";
    }
  };
  stage.onpointerup = endPtr;
  stage.onpointercancel = endPtr;
}

function apply3DTransform(objId) {
  const cube = document.getElementById(`exploderCube-${objId}`);
  if (!cube) return;
  cube.style.transform = `scale(${EXPLODER_STATE.zoom.toFixed(2)}) rotateX(${EXPLODER_STATE.rotX.toFixed(1)}deg) rotateZ(${EXPLODER_STATE.rotZ.toFixed(1)}deg)`;

  const plates = cube.querySelectorAll(".layer-3d");
  const total = plates.length;
  const totalSpan = Math.max(40, (total - 1) * EXPLODER_STATE.spread + 30);

  const rod = document.getElementById(`axisRod-${objId}`);
  if (rod) {
    rod.style.height = `${totalSpan}px`;
    rod.style.transform = `translate(-50%, -50%) rotateX(90deg)`;
  }

  plates.forEach((plate, idx) => {
    const z = ((total - 1) / 2 - idx) * EXPLODER_STATE.spread;
    const isActive = plate.classList.contains("active");
    const pull = isActive ? (EXPLODER_STATE.spread > 16 ? 34 : 12) : 0;
    plate.style.transform = `translate(-50%, -50%) translate3d(${pull}px, 0px, ${z.toFixed(1)}px)`;
    plate.style.zIndex = String(total - idx);
    const elev = document.getElementById(`elev-${objId}-${idx}`);
    if (elev) elev.textContent = `Z: ${z >= 0 ? "+" : ""}${Math.round(z)}mm`;
  });

  const hud = document.getElementById(`exploderHud-${objId}`);
  if (hud) {
    const rz = ((Math.round(EXPLODER_STATE.rotZ) % 360) + 360) % 360;
    hud.textContent = `X: ${Math.round(EXPLODER_STATE.rotX)}° | Z: ${rz}° | ZOOM: ${Math.round(EXPLODER_STATE.zoom * 100)}% | SPREAD: ${Math.round(EXPLODER_STATE.spread)}mm`;
  }
}

function adjust3DZoom(objId, delta) {
  EXPLODER_STATE.zoom = Math.max(0.65, Math.min(1.65, EXPLODER_STATE.zoom + delta));
  apply3DTransform(objId);
}

function set3DExplode(objId, val) {
  EXPLODER_STATE.spread = Number(val);
  EXPLODER_STATE.assembled = EXPLODER_STATE.spread <= 14;
  apply3DTransform(objId);
}

function toggle3DAssemble(objId) {
  if (EXPLODER_STATE.animFrame) cancelAnimationFrame(EXPLODER_STATE.animFrame);
  const target = EXPLODER_STATE.spread > 20 ? 10 : 52;
  const start = EXPLODER_STATE.spread;
  const t0 = performance.now();
  const dur = 320;
  function step(now) {
    const p = Math.min(1, (now - t0) / dur);
    const eased = 1 - Math.pow(1 - p, 3);
    EXPLODER_STATE.spread = start + (target - start) * eased;
    const sl = document.getElementById(`explodeSlider-${objId}`);
    if (sl) sl.value = Math.round(EXPLODER_STATE.spread);
    apply3DTransform(objId);
    if (p < 1) EXPLODER_STATE.animFrame = requestAnimationFrame(step);
    else {
      EXPLODER_STATE.assembled = target <= 14;
      const stack = document.getElementById(`cutaway-stack-${objId}`);
      if (stack) stack.classList.toggle("compressed", EXPLODER_STATE.assembled);
      const strip = document.getElementById(`seq-strip-${objId}`);
      if (strip) strip.classList.toggle("aligned", EXPLODER_STATE.assembled);
      showToast(EXPLODER_STATE.assembled ? "Assembled stack locked." : "Exploded cutaway view.");
    }
  }
  EXPLODER_STATE.animFrame = requestAnimationFrame(step);
}

function set3DPreset(objId, mode) {
  stop3DSpin();
  const btn = document.getElementById(`spinBtn-${objId}`);
  if (btn) btn.textContent = "\u27F3 Spin";
  if (mode === "top") { EXPLODER_STATE.rotX = 12; EXPLODER_STATE.rotZ = 0; }
  else if (mode === "side") { EXPLODER_STATE.rotX = 82; EXPLODER_STATE.rotZ = 0; }
  else if (mode === "iso") { EXPLODER_STATE.rotX = 56; EXPLODER_STATE.rotZ = -35; }
  else {
    EXPLODER_STATE.rotX = 56; EXPLODER_STATE.rotZ = -32;
    EXPLODER_STATE.spread = 48; EXPLODER_STATE.zoom = 1.0;
    const sl = document.getElementById(`explodeSlider-${objId}`);
    if (sl) sl.value = 48;
  }
  apply3DTransform(objId);
}

function on3DLayerClick(objId, idx) {
  if (EXPLODER_STATE.moved) return;
  selectAlignStep(objId, idx);
}

function sync3DHighlight(objId, idx) {
  const cube = document.getElementById(`exploderCube-${objId}`);
  if (!cube) return;
  cube.querySelectorAll(".layer-3d").forEach((el, i) => el.classList.toggle("active", i === idx));
  apply3DTransform(objId);
}

function stop3DSpin() {
  if (EXPLODER_STATE.spinTimer) {
    clearInterval(EXPLODER_STATE.spinTimer);
    EXPLODER_STATE.spinTimer = null;
  }
}

function toggle3DSpin(objId) {
  const btn = document.getElementById(`spinBtn-${objId}`);
  if (EXPLODER_STATE.spinTimer) {
    stop3DSpin();
    if (btn) btn.textContent = "\u27F3 Spin";
    return;
  }
  if (btn) btn.textContent = "\u23F8 Stop";
  EXPLODER_STATE.spinTimer = setInterval(() => {
    if (!document.getElementById(`exploderCube-${objId}`)) { stop3DSpin(); return; }
    if (!EXPLODER_STATE.dragging) {
      EXPLODER_STATE.rotZ += 1.0;
      apply3DTransform(objId);
    }
  }, 30);
}

/* ==========================================================================
   2. GESTURE (c): SWIPE LEFT / RIGHT NAVIGATION
   ========================================================================== */
function initSwipeGestures() {
  let sx = 0, sy = 0, ignore = false;
  document.addEventListener("touchstart", (e) => {
    if (e.touches.length !== 1 || e.target.closest(".exploder-stage") || e.target.closest(".seq-strip")) {
      ignore = true;
      return;
    }
    ignore = false;
    sx = e.touches[0].clientX;
    sy = e.touches[0].clientY;
  }, { passive: true });

  document.addEventListener("touchend", (e) => {
    if (ignore || !e.changedTouches.length) return;
    const dx = e.changedTouches[0].clientX - sx;
    const dy = e.changedTouches[0].clientY - sy;
    if (Math.abs(dx) < 70 || Math.abs(dy) > 55) return;

    const hash = window.location.hash || "#home";
    const m = hash.match(/^#object\/(\d+)(?:\/(components|manufacturing|alignment))?$/);
    if (!m) return;

    const id = Number(m[1]);
    const sub = m[2] || "overview";

    // On Alignment page, swipe steps through layers
    if (sub === "alignment") {
      stepAlignment(id, dx < 0 ? 1 : -1);
      return;
    }

    // On Object / Components / Manufacturing pages, swipe cycles views
    const order = ["overview", "components", "manufacturing", "alignment"];
    const curIdx = order.indexOf(sub);
    const nextIdx = dx < 0 ? curIdx + 1 : curIdx - 1;
    if (nextIdx >= 0 && nextIdx < order.length) {
      const nextSub = order[nextIdx];
      go(nextSub === "overview" ? `#object/${id}` : `#object/${id}/${nextSub}`);
    }
  }, { passive: true });
}

/* ==========================================================================
   3. ENGINEERING FUNCTION (a): "WHAT-IF" MATERIAL SWAP SIMULATOR
   ========================================================================== */
function buildWhatIfSimulatorHtml(obj) {
  const baseSlug = findMaterialSlug(obj.materials_text);
  const defaultAlt = baseSlug === "carbon" ? "titanium" : (baseSlug === "aluminum" ? "carbon" : "titanium");
  const opts = MATERIAL_LAB_DATA.map(m => `<option value="${m.slug}">${m.name}</option>`).join("");

  return `
    <div class="whatif-card">
      <div class="card-header" style="margin-bottom:12px;padding-bottom:10px;">
        <div>
          <span class="pro-spec-label">ENGINEERING SIMULATOR</span>
          <h3 style="margin:2px 0 0;color:#FFF;text-transform:none;letter-spacing:0;font-size:1.05rem;">"What-If" Material Swap Calculator</h3>
        </div>
        <span class="badge">LIVE PHYSICS DELTA</span>
      </div>
      <div class="whatif-controls">
        <div class="whatif-field">
          <label>Current Primary Material</label>
          <select id="wiBase-${obj.object_id}" onchange="runWhatIfSwap(${obj.object_id})">${opts}</select>
        </div>
        <span class="vs-badge" style="padding-top:18px;">&rarr;</span>
        <div class="whatif-field">
          <label>Swap Candidate Material</label>
          <select id="wiCand-${obj.object_id}" onchange="runWhatIfSwap(${obj.object_id})">${opts}</select>
        </div>
      </div>
      <div id="wiOutput-${obj.object_id}" class="whatif-output"></div>
    </div>
  `;
}

function initWhatIfDefaults(obj) {
  const baseSlug = findMaterialSlug(obj.materials_text);
  const altSlug = baseSlug === "carbon" ? "titanium" : (baseSlug === "aluminum" ? "carbon" : "titanium");
  const baseEl = document.getElementById(`wiBase-${obj.object_id}`);
  const candEl = document.getElementById(`wiCand-${obj.object_id}`);
  if (baseEl) baseEl.value = baseSlug;
  if (candEl) candEl.value = altSlug;
  runWhatIfSwap(obj.object_id);
}

function runWhatIfSwap(objId) {
  const baseEl = document.getElementById(`wiBase-${objId}`);
  const candEl = document.getElementById(`wiCand-${objId}`);
  const out = document.getElementById(`wiOutput-${objId}`);
  if (!baseEl || !candEl || !out) return;

  const a = MATERIAL_LAB_DATA.find(m => m.slug === baseEl.value);
  const b = MATERIAL_LAB_DATA.find(m => m.slug === candEl.value);
  if (!a || !b) return;

  const weightPct = Math.round(((b.densityNum - a.densityNum) / a.densityNum) * 100);
  const stwA = a.tensileNum / a.densityNum;
  const stwB = b.tensileNum / b.densityNum;
  const stwPct = Math.round(((stwB - stwA) / stwA) * 100);
  const tempDiff = b.tempNum - a.tempNum;
  const costRatio = (b.costIndex / a.costIndex).toFixed(1);

  let verdict = "";
  if (a.slug === b.slug) {
    verdict = "Select a different candidate material to compute structural weight, heat, and cost trade-offs.";
  } else if (tempDiff < -200) {
    verdict = `High thermal risk: ${b.name} drops the continuous temperature ceiling by ${Math.abs(tempDiff)} C, risking heat failure in high-temp zones.`;
  } else if (weightPct < -15 && stwPct > 15) {
    verdict = `Strong performance upgrade: Cuts structural mass by ${Math.abs(weightPct)}% while boosting strength-to-weight by +${stwPct}%, at ~${costRatio}x material cost.`;
  } else if (weightPct > 25 && b.costIndex < a.costIndex) {
    verdict = `Budget-focused trade-off: Lowers material cost (${costRatio}x) but adds +${weightPct}% weight, reducing agility and energy efficiency.`;
  } else {
    verdict = `Balanced swap: ${weightPct >= 0 ? "+" : ""}${weightPct}% mass shift, ${stwPct >= 0 ? "+" : ""}${stwPct}% specific strength, and ${tempDiff >= 0 ? "+" : ""}${tempDiff} C thermal margin.`;
  }

  out.innerHTML = `
    <div class="pro-spec-grid" style="margin:12px 0 10px;">
      <div class="pro-spec-card">
        <div class="pro-spec-label">Structural Weight Shift</div>
        <div class="pro-spec-val" style="font-size:1.05rem;font-weight:800;color:${weightPct <= 0 ? "#4ADE80" : "#F87171"};">
          ${weightPct > 0 ? "+" : ""}${weightPct}% (${a.densityNum} &rarr; ${b.densityNum} g/cm3)
        </div>
      </div>
      <div class="pro-spec-card">
        <div class="pro-spec-label">Strength-to-Weight</div>
        <div class="pro-spec-val" style="font-size:1.05rem;font-weight:800;color:${stwPct >= 0 ? "#4ADE80" : "#F87171"};">
          ${stwPct > 0 ? "+" : ""}${stwPct}%
        </div>
      </div>
      <div class="pro-spec-card">
        <div class="pro-spec-label">Thermal Ceiling Delta</div>
        <div class="pro-spec-val" style="font-size:1.05rem;font-weight:800;color:${tempDiff >= 0 ? "#4ADE80" : "#FBBF24"};">
          ${tempDiff > 0 ? "+" : ""}${tempDiff} C (Max ~${b.tempNum} C)
        </div>
      </div>
      <div class="pro-spec-card">
        <div class="pro-spec-label">Estimated Cost Multiplier</div>
        <div class="pro-spec-val" style="font-size:1.05rem;font-weight:800;color:#E5A00D;">
          ${costRatio}x relative cost
        </div>
      </div>
    </div>
    <div class="info-block" style="margin-bottom:0;">
      <h4>Engineering Verdict</h4>
      <p>${verdict}</p>
    </div>
  `;
}

/* ==========================================================================
   4. INFO-FIRST COMPONENT BREAKDOWN & BUY / SOURCE MODAL
   ========================================================================== */
function getBuyLinksForPart(obj, partName) {
  const cat = (obj.category || "").toLowerCase();
  const isMilitaryOrHeavy = /military|aviation/.test(cat) || /fighter|tank|submarine|airliner|helicopter|jet engine|wind turbine/.test(obj.name.toLowerCase());
  const isAuto = /car|bike|auto|engine|mechanical/.test(cat);
  const isElec = /electronic|computing|audio|peripheral|optical|display|horology/.test(cat);

  const cleanPart = partName.replace(/\(.*?\)/g, "").trim();
  const query = isMilitaryOrHeavy
    ? `${obj.name} ${cleanPart} scale model engineering kit`
    : `${obj.name} ${cleanPart}`;
  const enc = encodeURIComponent(query);
  const encPartOnly = encodeURIComponent(cleanPart);

  const links = [];
  if (isMilitaryOrHeavy) {
    links.push({ label: "Amazon (Models & Kits)", url: `https://www.amazon.in/s?k=${enc}`, note: "Scale models, cutaway kits & engineering books" });
    links.push({ label: "Google Shopping", url: `https://www.google.com/search?tbm=shop&q=${enc}`, note: "Compare educational models & technical parts" });
    links.push({ label: "Robu.in (DIY Parts)", url: `https://robu.in/?s=${encPartOnly}&post_type=product`, note: "Sensors, motors & hobby aerospace components" });
  } else if (isAuto) {
    links.push({ label: "Boodmo (Auto Parts)", url: `https://boodmo.com/search/${encPartOnly}/`, note: "OEM & aftermarket automotive spare parts" });
    links.push({ label: "Amazon India", url: `https://www.amazon.in/s?k=${enc}`, note: "Parts, assemblies & replacement tools" });
    links.push({ label: "Flipkart", url: `https://www.flipkart.com/search?q=${enc}`, note: "Automotive components & accessories" });
    links.push({ label: "Google Shopping", url: `https://www.google.com/search?tbm=shop&q=${enc}`, note: "Compare prices across multiple stores" });
  } else if (isElec) {
    links.push({ label: "Amazon India", url: `https://www.amazon.in/s?k=${enc}`, note: "Consumer parts & replacement modules" });
    links.push({ label: "Robu.in (Electronics)", url: `https://robu.in/?s=${encPartOnly}&post_type=product`, note: "PCBs, batteries, sensors, motors & maker parts" });
    links.push({ label: "Flipkart", url: `https://www.flipkart.com/search?q=${enc}`, note: "Electronics & replacement accessories" });
    links.push({ label: "Google Shopping", url: `https://www.google.com/search?tbm=shop&q=${enc}`, note: "Compare pricing across verified sellers" });
  } else {
    links.push({ label: "Amazon India", url: `https://www.amazon.in/s?k=${enc}`, note: "Direct product & component search" });
    links.push({ label: "Flipkart", url: `https://www.flipkart.com/search?q=${enc}`, note: "Compare availability & delivery" });
    links.push({ label: "Google Shopping", url: `https://www.google.com/search?tbm=shop&q=${enc}`, note: "Multi-store price lookup" });
  }
  return { links, isMilitaryOrHeavy };
}

function openComponentModal(objId, partIdx) {
  const obj = ALL_OBJECTS.find(o => o.object_id === objId);
  if (!obj) return;
  const part = obj.materials[partIdx] || obj.materials[0];
  if (!part) return;
  const alignStep = obj.alignment_order[partIdx] || obj.alignment_order.find(a => a.layer.toLowerCase() === part.role.toLowerCase()) || null;
  const { links, isMilitaryOrHeavy } = getBuyLinksForPart(obj, part.role);

  const modal = document.getElementById("partModal");
  const body = document.getElementById("partModalBody");
  if (!modal || !body) return;

  body.innerHTML = `
    <div class="modal-header" style="margin-bottom:14px;">
      <div>
        <span class="hero-kicker">${obj.name} &bull; ${obj.category}</span>
        <h2 style="font-size:1.25rem;color:#FFF;">${part.role}</h2>
      </div>
      <button onclick="closeComponentModal()" title="Close">&times;</button>
    </div>

    <div class="part-modal-top">
      <img src="${resolveImg(part.image_url, part.role, part.name)}" onerror="this.onerror=null;this.src=getPartSvgDataUri(this.alt);" alt="${escAttr(part.role)}" />
      <div>
        <div class="info-block">
          <h4>1. Object Context</h4>
          <p><strong>${obj.name}:</strong> ${getSimpleText(obj)}</p>
        </div>
        <div class="info-block" style="margin-bottom:0;">
          <h4>2. Component Breakdown &amp; Function</h4>
          <p><strong>Role:</strong> ${part.property}</p>
          <p style="margin-top:6px;"><strong>Primary Material:</strong> <span class="mat-link" onclick="closeComponentModal();openMaterialInLab('${escAttr(part.name)}')">${part.name}</span></p>
          ${alignStep ? `<p style="margin-top:6px;"><strong>Assembly Position:</strong> Step ${alignStep.step} (${alignStep.zone || "Core"}) &mdash; ${alignStep.interface || "Precision mount"}</p>` : ""}
        </div>
      </div>
    </div>

    <div class="buy-section">
      <div class="pro-spec-label">3. ${isMilitaryOrHeavy ? "Explore Educational Models &amp; Kits" : "Buy or Source This Component Online"}</div>
      <p style="font-size:0.8rem;color:#9CA3AF;margin-bottom:10px;">
        Opens the exact component search in a new tab so you can compare specifications and prices.
      </p>
      <div class="buy-btn-grid">
        ${links.map(l => `
          <a class="buy-link-card" href="${l.url}" target="_blank" rel="noopener noreferrer">
            <strong>${l.label} &nearr;</strong>
            <span>${l.note}</span>
          </a>
        `).join("")}
      </div>
    </div>
  `;
  modal.classList.remove("hidden");
}

function closeComponentModal() {
  const modal = document.getElementById("partModal");
  if (modal) modal.classList.add("hidden");
}

/* ==========================================================================
   5. MATERIAL SCIENCE LAB WITH 5-AXIS RADAR CHART
   ========================================================================== */
function buildRadarSvg(scores) {
  const labels = Object.keys(scores);
  const values = Object.values(scores);
  const cx = 140, cy = 125, r = 82;
  const count = labels.length;

  const pt = (i, frac) => {
    const angle = (Math.PI * 2 * i) / count - Math.PI / 2;
    return [cx + Math.cos(angle) * r * frac, cy + Math.sin(angle) * r * frac];
  };

  const rings = [0.25, 0.5, 0.75, 1.0].map(f => {
    const pts = labels.map((_, i) => pt(i, f).map(n => n.toFixed(1)).join(",")).join(" ");
    return `<polygon points="${pts}" fill="none" stroke="#262A36" stroke-width="1"/>`;
  }).join("");

  const axes = labels.map((lbl, i) => {
    const [x, y] = pt(i, 1);
    const [lx, ly] = pt(i, 1.24);
    return `
      <line x1="${cx}" y1="${cy}" x2="${x.toFixed(1)}" y2="${y.toFixed(1)}" stroke="#2A2E3B" stroke-width="1"/>
      <text x="${lx.toFixed(1)}" y="${(ly + 3).toFixed(1)}" fill="#D4D4D8" font-size="10" font-weight="700" text-anchor="middle">${lbl}</text>`;
  }).join("");

  const dataPts = values.map((v, i) => pt(i, v / 100));
  const polyStr = dataPts.map(p => p.map(n => n.toFixed(1)).join(",")).join(" ");
  const dots = dataPts.map(([x, y]) => `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="4" fill="#E5A00D" stroke="#090A0D" stroke-width="1.5"/>`).join("");

  return `<svg class="radar-svg" viewBox="0 0 280 250" xmlns="http://www.w3.org/2000/svg">
    ${rings}${axes}
    <polygon points="${polyStr}" fill="rgba(229,160,13,0.25)" stroke="#E5A00D" stroke-width="2.4"/>
    ${dots}
  </svg>`;
}

function findMaterialSlug(text = "") {
  const low = text.toLowerCase();
  for (const m of MATERIAL_LAB_DATA) {
    if (low.includes(m.matchKey) || low.includes(m.slug)) return m.slug;
  }
  if (low.includes("iron") || low.includes("chrome")) return "steel";
  if (low.includes("battery") || low.includes("lfp") || low.includes("nmc")) return "lithium";
  if (low.includes("pcb") || low.includes("epoxy")) return "fr4";
  if (low.includes("inconel") || low.includes("superalloy")) return "nickel";
  return "aluminum";
}

function openMaterialInLab(materialText) {
  go(`#materials/${findMaterialSlug(materialText)}`);
}

function renderMaterialsLabPage(slug = "") {
  stop3DSpin();
  const el = document.getElementById("pageMaterials");
  if (!el) return;
  el.classList.remove("hidden");

  const active = MATERIAL_LAB_DATA.find(m => m.slug === slug) || MATERIAL_LAB_DATA[0];
  const matchedObjects = ALL_OBJECTS.filter(o =>
    o.materials_text.toLowerCase().includes(active.matchKey) ||
    o.materials.some(part => part.name.toLowerCase().includes(active.matchKey))
  );

  el.innerHTML = `
    <div class="card">
      <div class="card-header">
        <div>
          <span class="hero-kicker">Material Science Reference</span>
          <h2>Alloy &amp; Material Performance Lab</h2>
        </div>
        <span class="badge">${MATERIAL_LAB_DATA.length} Materials</span>
      </div>

      <div class="lab-pills">
        ${MATERIAL_LAB_DATA.map(m => `
          <button class="cat-btn ${m.slug === active.slug ? "active" : ""}" onclick="go('#materials/${m.slug}')">${m.name}</button>
        `).join("")}
      </div>

      <div class="lab-grid">
        <div class="lab-radar-panel">
          <div class="pro-spec-label" style="text-align:center;">5-Axis Engineering Profile</div>
          ${buildRadarSvg(active.scores)}
          <div class="lab-score-list">
            ${Object.entries(active.scores).map(([k, v]) => `
              <div class="bar-row">
                <div class="bar-head"><span>${k}</span><span style="color:#E5A00D;font-weight:700;">${v}/100</span></div>
                <div class="bar-track"><div class="bar-fill" style="width:${v}%"></div></div>
              </div>
            `).join("")}
          </div>
        </div>

        <div class="lab-info-panel">
          <span class="badge" style="margin-bottom:8px;">${active.family}</span>
          <div class="mat-hero-header"><img class="mat-hero-photo" src="/assets/images/mat_${active.slug}.jpg" onerror="this.style.display='none'" alt="${active.name}" /><div><h2 style="color:#FFF;margin-bottom:4px;">${active.name}</h2><p style="color:#9CA3AF;font-size:0.84rem;">${active.family}</p></div></div>

          <div class="pro-spec-grid" style="margin-top:0;">
            <div class="pro-spec-card"><div class="pro-spec-label">Density</div><div class="pro-spec-val">${active.density}</div></div>
            <div class="pro-spec-card"><div class="pro-spec-label">Thermal Limit</div><div class="pro-spec-val">${active.melting}</div></div>
            <div class="pro-spec-card"><div class="pro-spec-label">Tensile Strength</div><div class="pro-spec-val">${active.tensile}</div></div>
            <div class="pro-spec-card"><div class="pro-spec-label">Conductivity</div><div class="pro-spec-val">${active.conductivity}</div></div>
          </div>

          <div class="info-block"><h4>Why Engineers Choose It</h4><p>${active.summary}</p></div>
          <div class="info-block"><h4>Design Trade-Off</h4><p>${active.tradeoff}</p></div>
          <div class="info-block"><h4>Real-World Uses</h4><p>${active.usedFor}</p></div>
        </div>
      </div>

      <h3 style="margin-top:22px;">Objects Using ${active.name} (${matchedObjects.length})</h3>
      <div class="object-grid" style="margin-top:12px;">
        ${matchedObjects.length ? matchedObjects.map(o => `
          <div class="obj-tile" onclick="go('#object/${o.object_id}')">
            <div class="obj-tile-img-wrap" style="height:130px;">
              <img class="obj-tile-img" src="${resolveImg(o.image_url, o.name, o.category)}" onerror="this.onerror=null;this.src=getPartSvgDataUri(this.alt);" alt="${escAttr(o.name)}" />
              <span class="dossier-id">#${String(o.object_id).padStart(3, "0")}</span>
            </div>
            <div class="obj-tile-body">
              <div class="obj-tile-head"><h3>${o.name}</h3><span class="badge">${o.category}</span></div>
              <p class="detail-blurb" style="margin-bottom:8px;">${o.materials_text}</p>
              <div class="tile-footer"><span>${o.materials.length} parts</span><span>Open &rarr;</span></div>
            </div>
          </div>
        `).join("") : `<p class="tagline">No objects match "${active.matchKey}".</p>`}
      </div>
    </div>
  `;
}