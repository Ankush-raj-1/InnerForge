function escFfd(v){return String(v??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));}
let ALL_OBJECTS = [];
let ACTIVE_CATEGORY = "All";
let CURRENT_FILTERED = [];
let PLAY_TIMER = null;
let CURRENT_ALIGN_IDX = 0;
let CURRENT_ALIGN_OBJ_ID = null;

const SIMPLE_EXPLANATIONS = {
  "Sports Car": "A low, lightweight road car built with a strong engine and stiff suspension so it accelerates fast and holds tight corners.",
  "Superbike (Motorcycle)": "A racing-grade two-wheeler built for high RPM power, quick lean angles, and low weight.",
  "V8 Engine": "An eight-cylinder engine arranged in two banks of four that turns fuel combustion into high-torque shaft rotation.",
  "Turbocharger": "An exhaust-driven air compressor that packs extra air into an engine so it produces more power.",
  "Jet Engine (Turbofan)": "An aircraft engine that pulls in large volumes of air, compresses and ignites fuel, and shoots exhaust backward for thrust.",
  "Electric Car": "A vehicle driven by electric motors and a flat floor-mounted battery instead of a fuel engine.",
  "Internal Combustion Engine": "A fuel-burning engine that uses moving pistons and a crankshaft to turn heat energy into wheel motion.",
  "Electric Vehicle Battery Pack": "A sealed, liquid-cooled underfloor pack of lithium cells that powers an electric vehicle.",
  "Car Disc Brake System": "A hydraulic clamping system that squeezes friction pads onto a spinning iron or ceramic rotor to stop a car.",
  "Car Tire": "A pressurized, steel-belted rubber ring that grips the road and absorbs surface impacts.",
  "Car Alternator": "A belt-driven generator that recharges the car battery and runs onboard electronics while the engine spins.",
  "Smartphone": "A pocket computer packing a touch OLED display, processor, cameras, radios, and flat battery into one sealed body.",
  "Laptop": "A folding portable computer combining screen, keyboard, cooling heat pipes, and battery in one thin frame.",
  "Computer": "A modular desktop machine with swappable CPU, RAM, storage, motherboard, and power supply inside a metal case.",
  "Camera": "An optical tool that focuses light through glass lens elements onto a silicon sensor to record photos and video.",
  "Headphone": "Over-ear speakers using magnets and copper coils to turn audio signals into clear private sound.",
  "Earbuds": "Tiny wireless in-ear speakers packing a micro-driver, battery, Bluetooth chip, and mic into a compact shell.",
  "Keyboard": "A grid of mechanical or membrane switches scanned by a controller chip to type letters into a computer.",
  "Mouse": "A handheld pointer that tracks desk movement with a rapid optical sensor and registers clicks via micro-switches.",
  "Projector": "An optical display device that shines intense light through an imaging chip and magnifying lens onto a wall.",
  "Watch": "A wrist timekeeper using either a quartz crystal circuit or coiled springs and gears to move hands reliably.",
  "Smart TV": "A flat wall-mountable panel of millions of pixels backed by a built-in computer for streaming and HDMI video.",
  "Microwave Oven": "A kitchen oven that uses 2.45 GHz waves from a magnetron tube to warm water molecules inside food.",
  "Refrigerator": "An insulated cabinet that pumps heat out of its interior using a circulating refrigerant loop.",
  "Split Air Conditioner": "A two-unit cooling system that absorbs indoor heat and expels it outside through copper tubing.",
  "Wi-Fi Router": "A home networking box that turns a wired internet connection into wireless radio signals for all devices.",
  "Power Bank": "A portable lithium battery pack with smart voltage conversion to recharge phones and gadgets anywhere.",
  "Bluetooth Speaker": "A wireless sound box combining a battery, Class-D amp board, and sealed acoustic drivers.",
  "LED Bulb": "A cool-running light fixture that passes electricity through semiconductor LED chips mounted on an aluminum heatsink.",
  "Electric Kettle": "A fast water boiler with a concealed bottom heating plate and an automatic steam shut-off switch.",
  "Washing Machine": "A motorized laundry appliance that tumbles clothes inside a perforated stainless steel drum.",
  "Quadcopter Drone": "A four-rotor flying platform stabilized by onboard gyroscopes, GPS, and a gimbal camera.",
  "3D Printer": "A desktop fabrication tool that melts plastic filament through a heated brass nozzle to build parts layer by layer.",
  "Fighter Jet": "A supersonic military aircraft built from carbon composites and titanium with an afterburning jet engine and radar.",
  "Helicopter": "A vertical-lift aircraft using spinning top rotor blades and a pitch swashplate to hover and fly in any direction.",
  "Commercial Airliner": "A long-range passenger plane with a pressurized cabin, fuel-carrying swept wings, and twin high-bypass turbofans.",
  "Main Battle Tank": "A heavily armored tracked vehicle mounting a stabilized smoothbore main cannon and thermal sights.",
  "Military Radar System": "A long-range microwave scanner that sends radio pulses and reads echoes to track aircraft or ships.",
  "Submarine": "A deep-diving vessel using a thick alloy steel pressure hull and water ballast tanks to travel underwater.",
  "Industrial Robot Arm": "A 6-axis servo-driven mechanical arm used on factory lines to weld, lift, and assemble parts accurately.",
  "Wind Turbine": "A tall tower whose aerodynamic blades turn wind into shaft rotation to drive an electrical generator.",
  "Hydraulic Excavator": "A tracked construction machine using pressurized oil cylinders to power a heavy steel digging arm.",
  "Manual Gearbox (Transmission)": "An oil-filled housing of steel gears and synchronizers that matches engine RPM to wheel speed.",
  "Formula 1 Race Car": "An ultra-light carbon-fiber race car shaped to generate huge aerodynamic downforce at over 300 km/h.",
  "Diesel Semi-Truck": "A heavy commercial tractor with a steel ladder frame, high-torque diesel engine, and pneumatic air brakes.",
  "Gaming Console": "A living-room computer with a custom graphics APU, fast NVMe SSD, and high-airflow cooling built for 3D games.",
  "VR Headset": "A head-mounted stereoscopic visor using dual micro-displays, optics, and tracking cameras for 3D immersion.",
  "Solar Panel": "A weatherproof glass-and-silicon module that converts sunlight directly into DC electrical power."
};

function escAttr(str) {
  return String(str || "").replace(/['"\\<>]/g, "");
}

function getSavedIds() {
  try { return JSON.parse(localStorage.getItem("innerforge_saved") || "[]"); }
  catch { return []; }
}

function toggleSave(id, e) {
  if (e) e.stopPropagation();
  const ids = getSavedIds();
  const idx = ids.indexOf(id);
  if (idx >= 0) {
    ids.splice(idx, 1);
    showToast("Removed from saved objects.");
  } else {
    ids.push(id);
    showToast("Saved to bookmarks.");
  }
  localStorage.setItem("innerforge_saved", JSON.stringify(ids));
  router();
}

function showSavedOnly() {
  const ids = getSavedIds();
  CURRENT_FILTERED = ALL_OBJECTS.filter(o => ids.includes(o.object_id));
  go("#home");
  renderHomeGrid(CURRENT_FILTERED, `Saved Bookmarks (${CURRENT_FILTERED.length})`);
}

function showToast(msg, isError = false) {
  const box = document.getElementById("toastContainer");
  if (!box) return;
  const el = document.createElement("div");
  el.className = isError ? "toast error" : "toast";
  el.textContent = msg;
  box.appendChild(el);
  setTimeout(() => el.remove(), 3000);
}

function getSimpleText(obj) {
  return SIMPLE_EXPLANATIONS[obj.name] || `A ${obj.category.toLowerCase()} system built primarily with ${obj.materials_text.split(";")[0]}.`;
}

function resolveImg(realUrl, label, mat = "") {
  return (realUrl && realUrl.trim()) ? realUrl : getPartSvgDataUri(label, mat);
}

function go(hash) {
  if (PLAY_TIMER) { clearInterval(PLAY_TIMER); PLAY_TIMER = null; }
  if (typeof stop3DSpin === "function") stop3DSpin();
  window.location.hash = hash;
}

function hideAllPages() {
  ["pageHome", "pageObject", "pageComponents", "pageManufacturing", "pageAlignment", "pageMaterials", "pageCompare", "pageDashboard", "pageHistory"]
    .forEach(id => { const el = document.getElementById(id); if (el) el.classList.add("hidden"); });
  ["navHome", "navMaterials", "navCompare", "navDashboard", "navHistory"]
    .forEach(id => { const el = document.getElementById(id); if (el) el.classList.remove("active"); });
}

function router() {
  if (PLAY_TIMER) { clearInterval(PLAY_TIMER); PLAY_TIMER = null; }
  if (typeof stop3DSpin === "function") stop3DSpin();
  CURRENT_ALIGN_OBJ_ID = null;

  const hash = window.location.hash || "#home";
  hideAllPages();
  window.scrollTo(0, 0);

  if (hash.startsWith("#materials")) {
    document.getElementById("navMaterials")?.classList?.add("active");
    renderMaterialsLabPage(hash.split("/")[1] || "");
    return;
  }
  if (hash === "#compare") {
    document.getElementById("pageCompare")?.classList?.remove("hidden");
    document.getElementById("navCompare")?.classList?.add("active");
    populateCompareSelects();
    return;
  }
  if (hash === "#dashboard") {
    document.getElementById("pageDashboard")?.classList?.remove("hidden");
    document.getElementById("navDashboard")?.classList?.add("active");
    loadDashboard();
    return;
  }
  if (hash === "#history") {
    document.getElementById("pageHistory")?.classList?.remove("hidden");
    document.getElementById("navHistory")?.classList?.add("active");
    loadHistory();
    return;
  }

  const objMatch = hash.match(/^#object\/(\d+)(?:\/(components|manufacturing|alignment))?$/);
  if (objMatch) {
    const id = Number(objMatch[1]);
    const sub = objMatch[2] || "overview";
    const obj = ALL_OBJECTS.find(o => o.object_id === id);
    if (!obj) { go("#home"); return; }

    document.getElementById("navHome")?.classList?.add("active");
    if (sub === "components") renderComponentsPage(obj);
    else if (sub === "manufacturing") renderManufacturingPage(obj);
    else if (sub === "alignment") renderAlignmentPage(obj);
    else renderObjectPage(obj);
    return;
  }

  document.getElementById("pageHome")?.classList?.remove("hidden");
  document.getElementById("navHome")?.classList?.add("active");
  renderHomeGrid(CURRENT_FILTERED.length ? CURRENT_FILTERED : ALL_OBJECTS);
}

/* Home Grid */
function renderHomeGrid(items, bannerText = "") {
  const grid = document.getElementById("homeGrid");
  const savedIds = getSavedIds();
  if (!items || items.length === 0) {
    grid.innerHTML = `<div class="card" style="grid-column:1/-1;"><h2 style="color:#E5A00D;">No matching objects found</h2><p class="tagline">Try another search term or click All to view the full archive.</p></div>`;
    return;
  }
  const banner = bannerText ? `<div style="grid-column:1/-1;color:#E5A00D;font-weight:700;font-size:0.86rem;">${bannerText}</div>` : "";
  grid.innerHTML = banner + items.map(item => {
    const isSaved = savedIds.includes(item.object_id);
    return `
    <div class="obj-tile" onclick="go('#object/${item.object_id}')">
      <div class="obj-tile-img-wrap">
        <img class="obj-tile-img" src="${resolveImg(item.image_url, item.name, item.category)}" onerror="this.onerror=null;this.src=getPartSvgDataUri(this.alt);" alt="${escAttr(item.name)}" />
        <span class="dossier-id">#${String(item.object_id).padStart(3, "0")}</span>
      </div>
      <div class="obj-tile-body">
        <div class="obj-tile-head">
          <h3>${item.name}</h3>
          <button class="star-btn ${isSaved ? "saved" : ""}" onclick="toggleSave(${item.object_id}, event)" title="Save bookmark">${isSaved ? "&#9733;" : "&#9734;"}</button>
        </div>
        <div style="margin-bottom:8px;"><span class="badge">${getCategoryIcon(item.category)} ${item.category}</span></div>
        <p class="simple-blurb"><strong>Simple overview:</strong> ${getSimpleText(item)}</p>
        <p class="detail-blurb"><strong>Structure:</strong> ${item.summary}</p>
        <div class="tile-footer">
          <span>${item.materials.length} parts &bull; ${item.alignment_order.length} layers</span>
          <span style="display:inline-flex;align-items:center;gap:4px;">Open ${ICONS.arrow}</span>
        </div>
      </div>
    </div>`;
  }).join("");
}

/* Object Detail Page */
function renderObjectPage(obj) {
  const el = document.getElementById("pageObject");
  el.classList.remove("hidden");
  const isSaved = getSavedIds().includes(obj.object_id);
  const specs = obj.engineering_specs || {};
  const matrix = specs.material_matrix || [];

  const telemetryHtml = specs.operating_env ? `
    <div class="pro-spec-grid">
      <div class="pro-spec-card"><div class="pro-spec-label">Operating Envelope</div><div class="pro-spec-val">${specs.operating_env}</div></div>
      <div class="pro-spec-card"><div class="pro-spec-label">Key Engineering Spec</div><div class="pro-spec-val">${specs.key_metric}</div></div>
      <div class="pro-spec-card"><div class="pro-spec-label">Design Trade-Off</div><div class="pro-spec-val">${specs.trade_off}</div></div>
      <div class="pro-spec-card"><div class="pro-spec-label">Common Failure Modes</div><div class="pro-spec-val">${specs.failure_modes}</div></div>
    </div>` : "";

  const matrixHtml = matrix.length ? `
    <h3>Material &amp; Alloy Specification</h3>
    <div class="spec-table-wrap">
      <table class="spec-table">
        <thead><tr><th>Material</th><th>Grade / Alloy</th><th>Properties</th><th>Limit</th><th>Why It Is Used</th></tr></thead>
        <tbody>
          ${matrix.map(m => `<tr><td><strong class="mat-link" title="Open in Materials Lab" onclick="openMaterialInLab('${escAttr(m.material)}')">${m.material}</strong></td><td>${m.grade}</td><td>${m.spec}</td><td>${m.limit}</td><td>${m.reason}</td></tr>`).join("")}
        </tbody>
      </table>
    </div>` : "";

  let quizHtml = "";
  if (obj.materials.length >= 2) {
    const target = obj.materials[0];
    const choices = obj.materials.slice(0, 4).map(m => m.role);
    quizHtml = `
      <div class="quiz-box">
        <div class="pro-spec-label">Quick Check</div>
        <p style="font-size:0.9rem;color:#E4E4E7;">Which part inside a <strong>${obj.name}</strong> mainly uses <strong>${target.name}</strong>?</p>
        <div class="quiz-opts">
          ${choices.map(ch => `<button class="quiz-opt" onclick="checkQuiz(this, ${ch === target.role})">${ch}</button>`).join("")}
        </div>
      </div>`;
  }

  el.innerHTML = `
    <div class="page-nav-bar">
      <button class="btn-sm" onclick="go('#home')">${ICONS.back} Back to Explore</button>
      <div class="breadcrumb">Explore / <span>${obj.name}</span></div>
      <div class="card-actions">
        <button class="star-btn ${isSaved ? "saved" : ""}" onclick="toggleSave(${obj.object_id})">${isSaved ? "&#9733; Saved" : "&#9734; Save"}</button>
        <button class="btn-sm dev-only offline-hide" onclick="openEditModal(${obj.object_id})">Edit</button>
        <button class="btn-sm offline-hide" onclick="openSpecSheet(${obj.object_id})">Spec Sheet / PDF</button>
        <button class="btn-sm btn-del dev-only" onclick="deleteObject(${obj.object_id}, '${escAttr(obj.name)}')">Delete</button>
      </div>
    </div>

    <div class="card">
      <div class="card-header">
        <div>
          <span class="hero-kicker">Object #${String(obj.object_id).padStart(3, "0")}</span>
          <h2>${obj.name}</h2>
        </div>
        <span class="badge">${getCategoryIcon(obj.category)} ${obj.category}</span>
      </div>

      <div class="dossier-hero">
        <img class="dossier-img" src="${resolveImg(obj.image_url, obj.name, obj.category)}" onerror="this.onerror=null;this.src=getPartSvgDataUri(this.alt);" alt="${escAttr(obj.name)}" />
        <div>
          <div class="info-block">
            <h4>${ICONS.shield} In Simple Terms</h4>
            <p>${getSimpleText(obj)}</p>
          </div>
          <div class="info-block">
            <h4>Structural Details</h4>
            <p>${obj.summary}</p>
          </div>
        </div>
      </div>

      ${typeof buildVisualExplainerStrip === "function" ? buildVisualExplainerStrip(obj) : ""}${telemetryHtml}
      ${matrixHtml}${buildWhatIfSimulatorHtml(obj)}

      <h3>Dedicated Engineering Views</h3>
      <div class="portal-grid">
        <div class="portal-card" onclick="go('#object/${obj.object_id}/components')">
          <div>
            <div class="portal-icon">${ICONS.components}</div>
            <h3>Components &amp; Parts</h3>
            <p>View all ${obj.materials.length} parts with photos, materials, and exact functions.</p>
          </div>
          <span class="portal-cta">Open Components ${ICONS.arrow}</span>
        </div>

        <div class="portal-card offline-hide" onclick="go('#object/${obj.object_id}/manufacturing')">
          <div>
            <div class="portal-icon">${ICONS.manufacturing}</div>
            <h3>Manufacturing Process</h3>
            <p>Step-by-step factory machines, temperatures, tolerances, and QC checks.</p>
          </div>
          <span class="portal-cta">Open Manufacturing ${ICONS.arrow}</span>
        </div>

        <div class="portal-card" onclick="go('#object/${obj.object_id}/alignment')">
          <div>
            <div class="portal-icon">${ICONS.alignment}</div>
            <h3>Visual Alignment &amp; 3D Stack</h3>
            <p>Drag in 3D, slide Explode/Compress, and step through all ${obj.alignment_order.length} layers.</p>
          </div>
          <span class="portal-cta">Open Alignment ${ICONS.arrow}</span>
        </div>
      </div>

      ${quizHtml}${typeof buildObjectBottomFeedbackHtml === "function" ? buildObjectBottomFeedbackHtml(obj.name) : ""}</div>`;
  initWhatIfDefaults(obj);
}

function checkQuiz(btn, isCorrect) {
  btn.parentElement.querySelectorAll(".quiz-opt").forEach(b => b.disabled = true);
  btn.classList.add(isCorrect ? "correct" : "wrong");
  showToast(isCorrect ? "Correct, Batman!" : "Not quite - check the Components page.", !isCorrect);
}

/* Components Page */
function renderComponentsPage(obj) {
  const el = document.getElementById("pageComponents");
  el.classList.remove("hidden");
  el.innerHTML = `
    <div class="page-nav-bar">
      <button class="btn-sm" onclick="go('#object/${obj.object_id}')">${ICONS.back} Back to ${obj.name}</button>
      <div class="breadcrumb">Explore / ${obj.name} / <span>Components</span></div>
      <div class="card-actions">
        <button class="btn-sm offline-hide" onclick="go('#object/${obj.object_id}/manufacturing')">${ICONS.manufacturing} Manufacturing</button>
        <button class="btn-sm" onclick="go('#object/${obj.object_id}/alignment')">${ICONS.alignment} Alignment</button>
      </div>
    </div>

    <div class="card">
      <div class="card-header">
        <h2>${ICONS.components} ${obj.name} - Components</h2>
        <span class="badge">${obj.materials.length} Parts</span>
      </div>
      <div class="mat-grid">
        ${obj.materials.map((m, i) => `
          <div class="mat-item clickable" onclick="openComponentModal(${obj.object_id}, ${i})">
            <img class="part-img" src="${resolveImg(m.image_url, m.role, m.name)}" onerror="this.onerror=null;this.src=getPartSvgDataUri(this.alt);" alt="${escAttr(m.role)}" />
            <span class="seq-step-tag">Part 0${i + 1}</span>
            <strong>${m.role}</strong>
            <small><b>Material:</b> <span class="mat-link" onclick="openMaterialInLab('${escAttr(m.name)}')">${m.name}</span></small>
            <small class="mat-prop"><b>Function:</b> ${m.property}</small>
            <div class="part-buy-cue"><span>Inspect Breakdown &amp; Buy</span><span>&rarr;</span></div>
          </div>
        `).join("")}
      </div>
    </div>
  `;
}

/* Manufacturing Process Page */
function renderManufacturingPage(obj) {
  const el = document.getElementById("pageManufacturing");
  el.classList.remove("hidden");

  let stages = obj.detailed_manufacturing || [];
  if (!stages.length) {
    stages = (obj.manufacturing_steps || "Standard fabrication and assembly.")
      .split(/;\s*|\s*->\s*/).map(s => s.replace(/^\d+\.\s*/, "").trim()).filter(Boolean)
      .map((txt, idx) => ({
        stage: idx + 1, title: `Stage ${idx + 1}`,
        equipment: "Industrial Line", parameters: "Standard ISO Tolerance",
        description: txt, qc_check: "Dimensional & Functional QA"
      }));
  }

  el.innerHTML = `
    <div class="page-nav-bar">
      <button class="btn-sm" onclick="go('#object/${obj.object_id}')">${ICONS.back} Back to ${obj.name}</button>
      <div class="breadcrumb">Explore / ${obj.name} / <span>Manufacturing Process</span></div>
      <div class="card-actions">
        <button class="btn-sm" onclick="go('#object/${obj.object_id}/components')">${ICONS.components} Components</button>
        <button class="btn-sm" onclick="go('#object/${obj.object_id}/alignment')">${ICONS.alignment} Alignment</button>
      </div>
    </div>

    <div class="card">
      <div class="card-header">
        <h2>${ICONS.manufacturing} ${obj.name} - Manufacturing Process</h2>
        <span class="badge">${stages.length} Stages</span>
      </div>
      <div class="info-block" style="margin-bottom:18px;">
        <h4>Input Materials</h4>
        <p>${obj.materials_text}</p>
      </div>
      <div>
        ${stages.map((st, idx) => `
          <div class="mfg-step-card">
            <img class="mfg-step-img" src="${typeof getManufacturingPhoto === "function" ? getManufacturingPhoto(st.title + ' ' + st.description) : getManufacturingVisual(st.title + ' ' + st.description)}" data-step="${escAttr(st.title + ' ' + st.description)}" onerror="this.onerror=null;this.src=getManufacturingVisual(this.dataset.step);" alt="${escAttr(st.title)}" />
            <div class="mfg-step-body">
              <span class="mfg-step-num">Stage ${st.stage || idx + 1} of ${stages.length}</span>
              <h3 style="color:#FFF;margin:4px 0 6px;font-size:0.98rem;text-transform:none;letter-spacing:0;">${st.title}</h3>
              <p>${st.description}</p>
              <div class="mfg-meta-row">
                <span class="mfg-chip"><b>Machine:</b> ${st.equipment}</span>
                <span class="mfg-chip"><b>Parameters:</b> ${st.parameters}</span>
                <span class="mfg-chip"><b>QC Check:</b> ${st.qc_check}</span>
              </div>
            </div>
          </div>
        `).join("")}
      </div>
    </div>
  `;
}

/* Visual Alignment & 3D Stack Page */
function renderAlignmentPage(obj) {
  const el = document.getElementById("pageAlignment");
  el.classList.remove("hidden");
  CURRENT_ALIGN_IDX = 0;
  CURRENT_ALIGN_OBJ_ID = obj.object_id;
  const firstStep = obj.alignment_order[0] || {
    step: 1, layer: obj.name, material: obj.materials_text,
    method: obj.summary, interface: "Structural Mount", zone: "Primary Layer", image_url: obj.image_url
  };

  el.innerHTML = `
    <div class="page-nav-bar">
      <button class="btn-sm" onclick="go('#object/${obj.object_id}')">${ICONS.back} Back to ${obj.name}</button>
      <div class="breadcrumb">Explore / ${obj.name} / <span>Visual Alignment</span></div>
      <div class="card-actions">
        <button class="btn-sm" onclick="go('#object/${obj.object_id}/components')">${ICONS.components} Components</button>
        <button class="btn-sm offline-hide" onclick="go('#object/${obj.object_id}/manufacturing')">${ICONS.manufacturing} Manufacturing</button>
      </div>
    </div>

    <div class="card">
      <div class="card-header">
        <h2>${ICONS.alignment} ${obj.name} - Alignment Sequence &amp; 3D Cutaway</h2>
        <span class="badge">${obj.alignment_order.length} Layers</span>
      </div>

      ${build3DExploderHtml(obj)}

      <div class="visual-seq-box">
        <div class="seq-toolbar">
          <span id="align-status-${obj.object_id}" style="font-size:0.88rem;color:#E4E4E7;font-weight:700;">Step 1 of ${obj.alignment_order.length}: ${firstStep.layer}</span>
          <div class="seq-controls">
            <button class="btn-sm" onclick="stepAlignment(${obj.object_id}, -1)">&larr; Prev</button>
            <button class="btn-sm" onclick="stepAlignment(${obj.object_id}, 1)">Next &rarr;</button>
            <button class="add-btn" onclick="playAlignment(${obj.object_id})">&#9654; Play</button>
            <button class="btn-sm" id="mode-btn-${obj.object_id}" onclick="toggleAlignMode(${obj.object_id})">Compress Stack</button>
          </div>
        </div>
        <div class="align-progress-wrap">
          <div class="align-progress-bar" id="align-bar-${obj.object_id}" style="width:${Math.round(100 / Math.max(obj.alignment_order.length, 1))}%"></div>
        </div>

        <div class="seq-strip" id="seq-strip-${obj.object_id}">
          ${obj.alignment_order.map((a, idx) => `
            <div class="seq-node ${idx === 0 ? "active" : ""}" onclick="selectAlignStep(${obj.object_id}, ${idx})">
              <span class="seq-step-tag">Step ${a.step}</span>
              <img src="${resolveImg(a.image_url, a.layer, a.material)}" onerror="this.onerror=null;this.src=getPartSvgDataUri(this.alt);" alt="${escAttr(a.layer)}" />
              <div class="seq-node-name" title="${escAttr(a.layer)}">${a.layer}</div>
            </div>
            ${idx < obj.alignment_order.length - 1 ? '<span class="seq-arrow">&rarr;</span>' : ''}
          `).join("")}
        </div>

        <div class="seq-detail" id="seq-detail-${obj.object_id}">
          <img src="${resolveImg(firstStep.image_url, firstStep.layer, firstStep.material)}" onerror="this.onerror=null;this.src=getPartSvgDataUri(this.alt);" alt="${escAttr(firstStep.layer)}" />
          <div class="seq-detail-info">
            <h4>Step ${firstStep.step}: ${firstStep.layer}</h4>
            <p><strong>Material:</strong> ${firstStep.material}</p>
            <p><strong>Joining Interface:</strong> ${firstStep.interface || "Precision structural mount"}</p>
            <p><strong>Role:</strong> ${firstStep.method}</p><div style="margin-top:8px;"><button class="add-btn offline-hide" onclick="openComponentModal(${obj.object_id}, 0)">Inspect Details &amp; Buy Part</button></div>
          </div>
        </div>

        <div id="guide-box-${obj.object_id}">${buildLayerGuidanceHtml(obj, 0)}</div><h3 style="margin-top:20px;">Guided Vertical Layer Cutaway</h3>
        <div class="cutaway-stack" id="cutaway-stack-${obj.object_id}">
          ${obj.alignment_order.map((a, idx) => `
            <div class="cutaway-layer ${idx === 0 ? "active" : ""}" onclick="selectAlignStep(${obj.object_id}, ${idx})">
              <span class="seq-step-tag">L${a.step}</span>
              <img src="${resolveImg(a.image_url, a.layer, a.material)}" onerror="this.onerror=null;this.src=getPartSvgDataUri(this.alt);" alt="${escAttr(a.layer)}" />
              <div class="cutaway-info">
                <div class="cutaway-zone">${a.zone || ("Layer " + a.step)} &bull; ${a.interface || "Structural interface"}</div>
                <div class="cutaway-title">${a.layer}</div>
                <div class="cutaway-sub"><b>Material:</b> ${a.material}</div></div><span class="cutaway-guide-tag">Step ${a.step}</span></div>${idx < obj.alignment_order.length - 1 ? `<div class="cutaway-connector">&darr; Aligns onto Step ${a.step + 1}: ${obj.alignment_order[idx + 1].layer}</div>` : ""}<div style="display:none"><div style="display:none">
              </div>
            </div>
          `).join("")}
        </div>
      </div>
    </div>
  `;
  init3DExploder(obj.object_id);
}

function stepAlignment(objId, delta) {
  const obj = ALL_OBJECTS.find(o => o.object_id === objId);
  if (!obj || !obj.alignment_order.length) return;
  const next = Math.max(0, Math.min(obj.alignment_order.length - 1, CURRENT_ALIGN_IDX + delta));
  selectAlignStep(objId, next);
}

function selectAlignStep(objId, idx) {
  CURRENT_ALIGN_IDX = idx;
  const obj = ALL_OBJECTS.find(o => o.object_id === objId);
  if (!obj || !obj.alignment_order[idx]) return;
  const step = obj.alignment_order[idx];

  const bar = document.getElementById(`align-bar-${objId}`);
  if (bar) bar.style.width = `${Math.round(((idx + 1) / obj.alignment_order.length) * 100)}%`;

  const status = document.getElementById(`align-status-${objId}`);
  if (status) status.textContent = `Step ${idx + 1} of ${obj.alignment_order.length}: ${step.layer}`;

  const strip = document.getElementById(`seq-strip-${objId}`);
  if (strip) strip.querySelectorAll(".seq-node").forEach((el, i) => el.classList.toggle("active", i === idx));

  const stack = document.getElementById(`cutaway-stack-${objId}`);
  if (stack) stack.querySelectorAll(".cutaway-layer").forEach((el, i) => el.classList.toggle("active", i === idx));

  if (typeof sync3DHighlight === "function") sync3DHighlight(objId, idx); if (typeof updateLayerGuidance === "function") updateLayerGuidance(obj, idx);

  const detail = document.getElementById(`seq-detail-${objId}`);
  if (detail) {
    detail.innerHTML = `
      <img src="${resolveImg(step.image_url, step.layer, step.material)}" onerror="this.onerror=null;this.src=getPartSvgDataUri(this.alt);" alt="${escAttr(step.layer)}" />
      <div class="seq-detail-info">
        <h4>Step ${step.step}: ${step.layer}</h4>
        <p><strong>Material:</strong> ${step.material}</p>
        <p><strong>Joining Interface:</strong> ${step.interface || "Precision structural mount"}</p>
        <p><strong>Role:</strong> ${step.method}</p><div style="margin-top:8px;"><button class="add-btn offline-hide" onclick="openComponentModal(${objId}, ${idx})">Inspect Details &amp; Buy Part</button></div>
      </div>`;
  }
}

function toggleAlignMode(objId) {
  const strip = document.getElementById(`seq-strip-${objId}`);
  const stack = document.getElementById(`cutaway-stack-${objId}`);
  const btn = document.getElementById(`mode-btn-${objId}`);
  if (!strip) return;
  const isAligned = strip.classList.toggle("aligned");
  if (stack) stack.classList.toggle("compressed", isAligned);
  if (btn) btn.textContent = isAligned ? "Explode Stack" : "Compress Stack";
  if (typeof set3DExplode === "function") set3DExplode(objId, isAligned ? 10 : 46);
  const sl = document.getElementById(`explodeSlider-${objId}`);
  if (sl) sl.value = isAligned ? 10 : 46;
}

function playAlignment(objId) {
  const obj = ALL_OBJECTS.find(o => o.object_id === objId);
  if (!obj || !obj.alignment_order.length) return;
  if (PLAY_TIMER) clearInterval(PLAY_TIMER);
  let idx = 0;
  selectAlignStep(objId, 0);
  PLAY_TIMER = setInterval(() => {
    idx++;
    if (idx >= obj.alignment_order.length) {
      clearInterval(PLAY_TIMER);
      PLAY_TIMER = null;
      const strip = document.getElementById(`seq-strip-${objId}`);
      if (strip && !strip.classList.contains("aligned")) toggleAlignMode(objId);
      return;
    }
    selectAlignStep(objId, idx);
  }, 1100);
}

/* Search, Filters, Compare, Stats, History, CRUD */
async function loadRecentBar() {
  const bar = document.getElementById("recentSearchesBar");
  try {
    const res = await fetch("/api/history");
    const data = await res.json();
    const seen = new Set();
    const recent = (data.history || []).filter(h => {
      const k = h.search_text.toLowerCase();
      if (seen.has(k)) return false;
      seen.add(k);
      return true;
    }).slice(0, 6);
    if (!recent.length) { bar.classList.add("hidden"); return; }
    bar.classList.remove("hidden");
    bar.innerHTML = `<span class="mat-label">Recent:</span>` + recent.map(h =>
      `<button class="recent-pill" onclick="quickSearch('${escAttr(h.search_text)}')">${h.search_text}</button>`
    ).join("");
  } catch {
    bar.classList.add("hidden");
  }
}

async function loadAllMeta() { if (!navigator.onLine || (typeof isOfflineLite === "function" && isOfflineLite())) { enableOfflineLiteMode(false); return; }
  try {
    const res = await fetch("/api/search?q=");
    const data = await res.json();
    ALL_OBJECTS = data.results || [];
    CURRENT_FILTERED = ALL_OBJECTS;
    document.getElementById("objectSuggestions").innerHTML = ALL_OBJECTS.map(o => `<option value="${escAttr(o.name)}">`).join("");
    renderCategoryFilters();
    loadRecentBar();
  } catch {
    if (typeof enableOfflineLiteMode === "function") enableOfflineLiteMode(true);
  }
}

function renderCategoryFilters() {
  const cats = ["All", ...new Set(ALL_OBJECTS.map(o => o.category))];
  document.getElementById("categoryFilters").innerHTML = cats.map(c => {
    const cnt = c === "All" ? ALL_OBJECTS.length : ALL_OBJECTS.filter(o => o.category === c).length;
    return `<button class="cat-btn ${c === ACTIVE_CATEGORY ? "active" : ""}" onclick="filterByCategory('${escAttr(c)}')">${c === "All" ? ICONS.shield : getCategoryIcon(c)} ${c} (${cnt})</button>`;
  }).join("");
}

function filterByCategory(cat) {
  ACTIVE_CATEGORY = cat;
  document.getElementById("searchInput").value = "";
  CURRENT_FILTERED = cat === "All" ? ALL_OBJECTS : ALL_OBJECTS.filter(o => o.category === cat);
  renderCategoryFilters();
  go("#home");
  renderHomeGrid(CURRENT_FILTERED);
}

async function searchMaterials(query = "") { if (typeof isOfflineLite === "function" && isOfflineLite()) { offlineLocalSearch(query); return; }
  if (!query.trim()) { filterByCategory("All"); return; }
  const res = await fetch(`/api/search?q=${encodeURIComponent(query)}`);
  const data = await res.json();
  loadRecentBar();
  if (!res.ok || data.not_found || !data.results || data.results.length === 0) {
    go("#home");
    renderHomeGrid([], `No match for "${query}"`);
    return;
  }
  CURRENT_FILTERED = data.results;
  if (data.results.length === 1) {
    go(`#object/${data.results[0].object_id}`);
  } else {
    go("#home");
    renderHomeGrid(data.results, `Results for "${query}" (${data.results.length})`);
  }
}

async function searchByMaterial(mat) {
  const res = await fetch(`/api/material?m=${encodeURIComponent(mat)}`);
  const data = await res.json();
  CURRENT_FILTERED = data.results || [];
  go("#home");
  renderHomeGrid(CURRENT_FILTERED, `Objects using ${mat} (${CURRENT_FILTERED.length})`);
}

function quickSearch(term) {
  document.getElementById("searchInput").value = term;
  searchMaterials(term);
}

async function deleteObject(id, name) {
  if (!confirm(`Delete "${name}" from InnerForge?`)) return;
  const res = await fetch(`/api/delete/${id}`, { method: "DELETE" });
  if (res.ok) {
    showToast(`Deleted "${name}".`);
    await loadAllMeta();
    go("#home");
  }
}

function openEditModal(id) { if (!isDevMode()) { showToast("Developer mode required.", true); return; }
  const obj = ALL_OBJECTS.find(o => o.object_id === id);
  if (!obj) return;
  document.getElementById("modalTitle").textContent = `Edit: ${obj.name}`;
  document.getElementById("fEditId").value = obj.object_id;
  document.getElementById("fName").value = obj.name;
  document.getElementById("fCat").value = obj.category;
  document.getElementById("fSummary").value = obj.summary;
  document.getElementById("fMaterials").value = obj.materials.map(m => `${m.name} | ${m.role} | ${m.property}`).join("\n");
  document.getElementById("fLayers").value = obj.alignment_order.map(a => `${a.layer} | ${a.material} | ${a.method}`).join("\n");
  modal.classList.remove("hidden");
}

function populateCompareSelects() {
  const opts = ALL_OBJECTS.map(o => `<option value="${o.object_id}">${o.name} (${o.category})</option>`).join("");
  const a = document.getElementById("cmpA"), b = document.getElementById("cmpB");
  a.innerHTML = opts; b.innerHTML = opts;
  if (ALL_OBJECTS.length > 1) b.selectedIndex = 1;
  runComparison();
}

function runComparison() {
  const a = ALL_OBJECTS.find(o => o.object_id === Number(document.getElementById("cmpA").value));
  const b = ALL_OBJECTS.find(o => o.object_id === Number(document.getElementById("cmpB").value));
  if (!a || !b) return;

  const keywords = ["Aluminum", "Titanium", "Steel", "Carbon", "Copper", "Silicon", "Glass", "Lithium", "Polycarbonate", "Rubber", "Ceramic", "Nickel"];
  const shared = keywords.filter(k => a.materials_text.toLowerCase().includes(k.toLowerCase()) && b.materials_text.toLowerCase().includes(k.toLowerCase()));

  const diffHtml = `
    <div class="diff-banner" style="grid-column:1/-1;">
      <div class="pro-spec-label">Material Overlap &amp; Summary</div>
      <div class="pro-spec-val">
        <strong>Shared Materials:</strong> ${shared.length ? shared.join(", ") : "Distinct material families"} &nbsp;|&nbsp;
        <strong>Parts:</strong> ${a.name} (${a.materials.length}) vs ${b.name} (${b.materials.length}) &nbsp;|&nbsp;
        <strong>Stages:</strong> ${(a.detailed_manufacturing || []).length} vs ${(b.detailed_manufacturing || []).length}
      </div>
    </div>`;

  document.getElementById("compareOutput").innerHTML = diffHtml + [a, b].map(o => {
    const sp = o.engineering_specs || {};
    return `
    <div class="compare-col">
      <img src="${resolveImg(o.image_url, o.name, o.category)}" style="width:100%;height:150px;object-fit:cover;border-radius:5px;margin-bottom:10px;border:1px solid #2A2E3B;" />
      <h2 style="color:#FFF;margin-bottom:6px;">${o.name}</h2>
      <span class="badge">${o.category}</span>
      <h3>Operating Envelope</h3>
      <p class="simple-blurb">${sp.operating_env || getSimpleText(o)}</p>
      <h3>Trade-Off</h3>
      <p class="detail-blurb">${sp.trade_off || o.summary}</p>
      <h3>Materials</h3>
      <p class="detail-blurb">${o.materials_text}</p>
      <div class="card-actions">
        <button class="btn-sm" onclick="go('#object/${o.object_id}/manufacturing')">${ICONS.manufacturing} Process</button>
        <button class="btn-sm" onclick="go('#object/${o.object_id}/alignment')">${ICONS.alignment} Alignment</button>
      </div>
    </div>`;
  }).join("");
}

async function loadDashboard() {
  const res = await fetch("/api/stats");
  const s = await res.json();
  document.getElementById("statCards").innerHTML = `
    <div class="stat-box"><div class="stat-num">${s.total_objects}</div><div class="stat-label">Objects</div></div>
    <div class="stat-box"><div class="stat-num">${s.total_components}</div><div class="stat-label">Parts</div></div>
    <div class="stat-box"><div class="stat-num">${s.categories.length}</div><div class="stat-label">Categories</div></div>
    <div class="stat-box"><div class="stat-num">${s.total_searches}</div><div class="stat-label">Searches</div></div>`;
  const maxCat = Math.max(...s.categories.map(c => c.count), 1);
  document.getElementById("categoryBars").innerHTML = s.categories.map(c => `
    <div class="bar-row"><div class="bar-head"><span>${c.category}</span><span>${c.count}</span></div>
    <div class="bar-track"><div class="bar-fill" style="width:${Math.round((c.count / maxCat) * 100)}%"></div></div></div>`).join("");
  document.getElementById("topSearches").innerHTML = s.top_searches.length
    ? s.top_searches.map(t => `<span class="badge" style="margin:0 8px 6px 0;cursor:pointer;" onclick="quickSearch('${escAttr(t.matched_name)}')">${t.matched_name} (${t.count})</span>`).join("")
    : "<p class='tagline'>No searches logged yet.</p>";
}

function exportDatabaseJson() {
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([JSON.stringify(ALL_OBJECTS, null, 2)], { type: "application/json" }));
  a.download = "innerforge_archive.json"; a.click();
  showToast("Exported JSON archive.");
}

function exportDatabaseCsv() {
  const header = "ID,Name,Category,SimpleTerms,Materials,Summary\n";
  const rows = ALL_OBJECTS.map(o => [o.object_id, o.name, o.category, getSimpleText(o), o.materials_text, o.summary]
    .map(v => `"${String(v || "").replace(/"/g, '""')}"`).join(",")).join("\n");
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([header + rows], { type: "text/csv" }));
  a.download = "innerforge_archive.csv"; a.click();
  showToast("Exported CSV archive.");
}

async function loadHistory() {
  const box = document.getElementById("historyContainer");
  const res = await fetch("/api/history");
  const data = await res.json();
  if (!data.history || !data.history.length) {
    box.innerHTML = "<p class='tagline'>No searches recorded yet.</p>"; return;
  }
  box.innerHTML = `<table class="history-table"><thead><tr><th>ID</th><th>Query</th><th>Matched Object</th><th>Time</th><th>Action</th></tr></thead><tbody>` +
    data.history.map(h => `<tr><td>${h.search_id}</td><td><strong>${h.search_text}</strong></td><td>${h.matched_name || "<span style='color:#EF4444'>Not Found</span>"}</td><td>${h.search_date}</td><td><button class="btn-sm" onclick="quickSearch('${escAttr(h.search_text)}')">Open</button></td></tr>`).join("") +
    `</tbody></table>`;
}

async function clearHistory() {
  if (!confirm("Clear all search history?")) return;
  await fetch("/api/history", { method: "DELETE" });
  showToast("Search history cleared.");
  loadHistory();
  loadRecentBar();
}

/* Init & Event Listeners */
document.getElementById("brandIcon").innerHTML = ICONS.brand;
document.getElementById("railBrain").innerHTML = ICONS.brain;
document.getElementById("railMech").innerHTML = ICONS.mechanical;
document.getElementById("railElec").innerHTML = ICONS.electrical;
document.getElementById("railCircuit").innerHTML = ICONS.circuit;

document.getElementById("searchBtn")?.addEventListener("click", () => searchMaterials(document.getElementById("searchInput").value));
document.getElementById("searchInput")?.addEventListener("keypress", e => { if (e.key === "Enter") searchMaterials(e.target.value); });

const modal = document.getElementById("modal");
if (document.getElementById("openModalBtn")) document.getElementById("openModalBtn").onclick = () => {
  document.getElementById("modalTitle").textContent = "Add New Object";
  document.getElementById("fEditId").value = "";
  document.getElementById("addForm").reset();
  modal.classList.remove("hidden");
};
document.getElementById("closeModalBtn").onclick = () => modal.classList.add("hidden");

document.getElementById("addForm")?.addEventListener("submit", async e => {
  e.preventDefault();
  const editId = document.getElementById("fEditId").value;
  const materials = document.getElementById("fMaterials").value.trim().split("\n").filter(Boolean).map(line => {
    const [name = "", role = "", property = ""] = line.split("|").map(s => s.trim());
    return { name, role, property };
  });
  const alignment_order = document.getElementById("fLayers").value.trim().split("\n").filter(Boolean).map((line, idx) => {
    const [layer = "", material = "", method = ""] = line.split("|").map(s => s.trim());
    return { step: idx + 1, layer, material, method };
  });
  const payload = {
    name: document.getElementById("fName").value.trim(),
    category: document.getElementById("fCat").value.trim(),
    summary: document.getElementById("fSummary").value.trim(),
    materials, alignment_order
  };
  const res = await fetch(editId ? `/api/update/${editId}` : "/api/add", {
    method: editId ? "PUT" : "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  });
  const out = await res.json();
  if (res.ok) {
    modal.classList.add("hidden");
    e.target.reset();
    showToast(editId ? "Object updated." : "Saved new object.");
    await loadAllMeta();
    const targetId = editId || out.object_id;
    go(targetId ? `#object/${targetId}` : "#home");
  } else {
    showToast(out.error || "Could not save object.", true);
  }
});

// Install flow handled by install_app.js

document.addEventListener("keydown", e => {
  if (["INPUT", "TEXTAREA", "SELECT"].includes(document.activeElement.tagName)) return;
  if (e.key === "/") {
    e.preventDefault();
    go("#home");
    const inp = document.getElementById("searchInput");
    if (inp) { inp.focus(); inp.select(); }
  } else if (CURRENT_ALIGN_OBJ_ID !== null && e.key === "ArrowRight") {
    stepAlignment(CURRENT_ALIGN_OBJ_ID, 1);
  } else if (CURRENT_ALIGN_OBJ_ID !== null && e.key === "ArrowLeft") {
    stepAlignment(CURRENT_ALIGN_OBJ_ID, -1);
  }
});

if ("serviceWorker" in navigator) {
  navigator.serviceWorker.register("/sw.js").catch(() => {});
}

window.addEventListener("hashchange", router);
initSwipeGestures(); if (typeof initOfflineListeners === "function") initOfflineListeners();
loadAllMeta().then(() => router());

async function renderFreeTools() {
  const main = document.getElementById("app") || document.querySelector("main");
  if (!main) return;
  main.innerHTML = "<section style=\"padding:24px\"><h2>Free Developer Tiers (free-for-dev)</h2><div id=\"ffd-list\">Loading...</div></section>";
  const res = await fetch("/api/free-tools?limit=120");
  const data = await res.json();
  const box = document.getElementById("ffd-list");
  box.innerHTML = (data.tools || []).map(t =>
    `<div style=\"border:1px solid #334155;padding:12px;margin:8px 0;border-radius:8px\">
      <strong>${escFfd(t.name)}</strong> <span>(${escFfd(t.category)})</span><br/>
      <small>${escFfd(t.description)}</small><br/>
      <a href=\"${/^https?:\/\//i.test(t.url||'')?escFfd(t.url):'#'}\" target=\"_blank\" rel=\"noopener noreferrer\">${t.url}</a>
    </div>`
  ).join("") || "<p>No tools found.</p>";
}
