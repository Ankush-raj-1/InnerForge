/* ==========================================================================
   INNERFORGE: CTRL+K COMMAND PALETTE & PRINTABLE ENGINEERING SPEC SHEET
   ========================================================================== */

let CMD_ITEMS = [];
let CMD_ACTIVE_IDX = 0;
let ACTIVE_SPEC_OBJ_ID = null;

/* ---------- 1. CTRL+K COMMAND PALETTE ---------- */
function getActiveObjectFromHash() {
  const m = (window.location.hash || "").match(/^#object\/(\d+)/);
  if (!m) return null;
  return ALL_OBJECTS.find(o => o.object_id === Number(m[1])) || null;
}

function openCommandPalette() {
  const overlay = document.getElementById("cmdPalette");
  const input = document.getElementById("cmdInput");
  if (!overlay || !input) return;
  overlay.classList.remove("hidden");
  input.value = "";
  CMD_ACTIVE_IDX = 0;
  renderCommandResults("");
  setTimeout(() => input.focus(), 10);
}

function closeCommandPalette() {
  const overlay = document.getElementById("cmdPalette");
  if (overlay) overlay.classList.add("hidden");
}

function buildCommandCandidates(rawQuery) {
  const q = rawQuery.trim().toLowerCase();
  const offline = typeof isOfflineLite === "function" && isOfflineLite();
  const items = [];

  // Contextual action if currently inside an object dossier
  const currentObj = getActiveObjectFromHash();
  if (currentObj && !offline) {
    const label = `Print Spec Sheet: ${currentObj.name}`;
    if (!q || label.toLowerCase().includes(q) || "pdf qr spec".includes(q)) {
      items.push({
        group: "Current Object",
        title: label,
        meta: "Printable datasheet with QR code",
        badge: "SPEC",
        run: () => openSpecSheet(currentObj.object_id)
      });
    }
  }

  // Matching objects
  const matchedObjs = ALL_OBJECTS.filter(o =>
    !q ||
    o.name.toLowerCase().includes(q) ||
    o.category.toLowerCase().includes(q) ||
    o.materials_text.toLowerCase().includes(q)
  ).slice(0, q ? 8 : 6);

  matchedObjs.forEach(o => {
    items.push({
      group: "Objects",
      title: o.name,
      meta: `${o.category} - ${o.materials.length} parts, ${o.alignment_order.length} layers`,
      badge: `#${String(o.object_id).padStart(3, "0")}`,
      run: () => go(`#object/${o.object_id}`)
    });
  });

  // Matching materials (online mode)
  if (!offline && typeof MATERIAL_LAB_DATA !== "undefined") {
    const matchedMats = MATERIAL_LAB_DATA.filter(m =>
      !q ||
      m.name.toLowerCase().includes(q) ||
      m.family.toLowerCase().includes(q) ||
      m.usedFor.toLowerCase().includes(q)
    ).slice(0, q ? 5 : 3);

    matchedMats.forEach(m => {
      items.push({
        group: "Materials Lab",
        title: m.name,
        meta: `${m.family} | Tensile: ${m.tensile}`,
        badge: "ALLOY",
        run: () => go(`#materials/${m.slug}`)
      });
    });
  }

  // Quick navigation & commands
  const navActions = [
    { title: "Explore Archive", meta: "Return to home object grid", badge: "NAV", show: true, run: () => go("#home") },
    { title: "Materials Lab", meta: "Compare 10 industrial alloys with 5-axis radar", badge: "NAV", show: !offline, run: () => go("#materials") },
    { title: "Compare Two Objects", meta: "Side-by-side material diff & trade-offs", badge: "NAV", show: !offline, run: () => go("#compare") },
    { title: "Database Stats & Export", meta: "View counts and export JSON / CSV", badge: "NAV", show: !offline, run: () => go("#dashboard") },
    { title: "Search History", meta: "Review and re-open past searches", badge: "NAV", show: !offline, run: () => go("#history") },
    { title: "Add New Object", meta: "Create a custom entry in SQLite", badge: "ACTION", show: !offline, run: () => { const b = document.getElementById("openModalBtn"); if (b) b?.click(); } },
    { title: offline ? "Reconnect Online Mode" : "Switch to Offline Lite Mode", meta: offline ? "Restore all 48 objects and tools" : "Test offline fallback with 6 default objects", badge: "MODE", show: true, run: () => toggleOfflineDemo() }
  ];

  navActions.filter(a => a.show && (!q || a.title.toLowerCase().includes(q) || a.meta.toLowerCase().includes(q)))
    .forEach(a => items.push({ group: "Commands", ...a }));

  return items;
}

function renderCommandResults(query) {
  const listEl = document.getElementById("cmdList");
  if (!listEl) return;
  CMD_ITEMS = buildCommandCandidates(query);
  if (CMD_ACTIVE_IDX >= CMD_ITEMS.length) CMD_ACTIVE_IDX = 0;

  if (!CMD_ITEMS.length) {
    listEl.innerHTML = `<div class="cmd-empty">No matching objects, alloys, or commands for "${escAttr(query)}".</div>`;
    return;
  }

  let lastGroup = "";
  listEl.innerHTML = CMD_ITEMS.map((item, idx) => {
    const groupHeader = item.group !== lastGroup ? `<div class="cmd-group">${item.group}</div>` : "";
    lastGroup = item.group;
    return `
      ${groupHeader}
      <div class="cmd-item ${idx === CMD_ACTIVE_IDX ? "active" : ""}" data-cmd-idx="${idx}"
           onmouseenter="highlightCmdItem(${idx})" onclick="executeCmdItem(${idx})">
        <div class="cmd-item-main">
          <div class="cmd-item-title">${item.title}</div>
          <div class="cmd-item-meta">${item.meta}</div>
        </div>
        <span class="cmd-badge">${item.badge}</span>
      </div>`;
  }).join("");
}

function highlightCmdItem(idx) {
  CMD_ACTIVE_IDX = idx;
  const listEl = document.getElementById("cmdList");
  if (!listEl) return;
  listEl.querySelectorAll(".cmd-item").forEach(el => {
    const active = Number(el.dataset.cmdIdx) === idx;
    el.classList.toggle("active", active);
    if (active) el.scrollIntoView({ block: "nearest" });
  });
}

function executeCmdItem(idx) {
  const item = CMD_ITEMS[idx];
  if (!item) return;
  closeCommandPalette();
  item.run();
}

/* ---------- 2. PRINTABLE ENGINEERING SPEC SHEET + SCANNABLE QR ---------- */
function getSpecTargetUrl(objId) {
  const savedBase = (localStorage.getItem("innerforge_live_base") || "").trim();
  const base = savedBase || 'https://innerforge.onrender.com';
  return `${base.replace(/\/+$/, "")}/#object/${objId}`;
}

function getOfflineQrFallbackSvg() {
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120">
    <rect width="120" height="120" fill="#F4F4F5" stroke="#18181B" stroke-width="2"/>
    <rect x="12" y="12" width="26" height="26" fill="none" stroke="#18181B" stroke-width="4"/>
    <rect x="20" y="20" width="10" height="10" fill="#18181B"/>
    <rect x="82" y="12" width="26" height="26" fill="none" stroke="#18181B" stroke-width="4"/>
    <rect x="90" y="20" width="10" height="10" fill="#18181B"/>
    <rect x="12" y="82" width="26" height="26" fill="none" stroke="#18181B" stroke-width="4"/>
    <rect x="20" y="90" width="10" height="10" fill="#18181B"/>
    <text x="60" y="64" font-size="10" font-family="Segoe UI, sans-serif" font-weight="800" text-anchor="middle" fill="#18181B">OFFLINE</text>
    <text x="60" y="76" font-size="8" font-family="Segoe UI, sans-serif" text-anchor="middle" fill="#52525B">QR READY ONLINE</text>
  </svg>`;
  return "data:image/svg+xml;utf8," + encodeURIComponent(svg);
}

function buildSpecSheetDocumentHtml(obj, qrUrl) {
  const docCode = `IF-DS-${String(obj.object_id).padStart(3, "0")}`;
  const dateStr = new Date().toISOString().slice(0, 10);
  const specs = obj.engineering_specs || {};
  const matrix = specs.material_matrix || [];
  const stages = (obj.detailed_manufacturing && obj.detailed_manufacturing.length)
    ? obj.detailed_manufacturing
    : (obj.manufacturing_steps || "Standard fabrication and assembly.")
        .split(/;\s*|\s*->\s*/).map(s => s.replace(/^\d+\.\s*/, "").trim()).filter(Boolean)
        .map((txt, idx) => ({ stage: idx + 1, title: `Stage ${idx + 1}`, equipment: "Industrial Line", parameters: "Standard ISO", description: txt, qc_check: "Functional QA" }));

  const qrImgSrc = navigator.onLine
    ? `https://api.qrserver.com/v1/create-qr-code/?size=150x150&margin=4&data=${encodeURIComponent(qrUrl)}`
    : getOfflineQrFallbackSvg();

  return `
    <article class="spec-sheet">
      <header class="spec-header">
        <div class="spec-brand-col">
          <div class="spec-doc-tag">INNERFORGE ENGINEERING DATASHEET // ${docCode}</div>
          <h1>${obj.name}</h1>
          <div class="spec-subline">
            <span><strong>Category:</strong> ${obj.category}</span>
            <span><strong>Mapped Parts:</strong> ${obj.materials.length}</span>
            <span><strong>Aligned Layers:</strong> ${obj.alignment_order.length}</span>
            <span><strong>Issued:</strong> ${dateStr}</span>
          </div>
        </div>
        <div class="spec-qr-box">
          <img class="spec-qr-img" src="${qrImgSrc}" onerror="this.onerror=null;this.src=getOfflineQrFallbackSvg();" alt="QR Code for ${escAttr(obj.name)}" />
          <div class="spec-qr-caption">SCAN FOR LIVE 3D VIEW</div>
          <div class="spec-qr-url">${qrUrl}</div>
        </div>
      </header>

      <section class="spec-overview-grid">
        <img class="spec-hero-photo" src="${resolveImg(obj.image_url, obj.name, obj.category)}" onerror="this.onerror=null;this.src=getPartSvgDataUri(this.alt);" alt="${escAttr(obj.name)}" />
        <div>
          <div class="spec-box">
            <h3>Executive Summary (Plain English)</h3>
            <p>${getSimpleText(obj)}</p>
          </div>
          <div class="spec-box">
            <h3>Structural Architecture</h3>
            <p>${obj.summary}</p>
          </div>
          <div class="spec-box">
            <h3>Primary Raw Materials</h3>
            <p>${obj.materials_text}</p>
          </div>
        </div>
      </section>

      ${specs.operating_env ? `
      <section class="spec-section">
        <h2>1. Operating Telemetry &amp; Engineering Envelope</h2>
        <div class="spec-kpi-grid">
          <div class="spec-kpi"><span>Operating Environment</span><p>${specs.operating_env}</p></div>
          <div class="spec-kpi"><span>Key Metric</span><p>${specs.key_metric}</p></div>
          <div class="spec-kpi"><span>Design Trade-Off</span><p>${specs.trade_off}</p></div>
          <div class="spec-kpi"><span>Known Failure Modes</span><p>${specs.failure_modes}</p></div>
        </div>
      </section>` : ""}

      ${matrix.length ? `
      <section class="spec-section">
        <h2>2. Material Science &amp; Alloy Specification Matrix</h2>
        <table class="spec-print-table">
          <thead><tr><th>Material</th><th>Industrial Grade</th><th>Properties</th><th>Limit</th><th>Purpose</th></tr></thead>
          <tbody>
            ${matrix.map(m => `<tr><td><strong>${m.material}</strong></td><td>${m.grade}</td><td>${m.spec}</td><td>${m.limit}</td><td>${m.reason}</td></tr>`).join("")}
          </tbody>
        </table>
      </section>` : ""}

      <section class="spec-section">
        <h2>${matrix.length ? "3" : "2"}. Component Breakdown (${obj.materials.length} Subsystems)</h2>
        <table class="spec-print-table">
          <thead><tr><th>#</th><th>Component</th><th>Material</th><th>Engineering Function</th></tr></thead>
          <tbody>
            ${obj.materials.map((m, i) => `<tr><td>0${i + 1}</td><td><strong>${m.role}</strong></td><td>${m.name}</td><td>${m.property}</td></tr>`).join("")}
          </tbody>
        </table>
      </section>

      <section class="spec-section">
        <h2>${matrix.length ? "4" : "3"}. Factory Manufacturing Pipeline</h2>
        <table class="spec-print-table">
          <thead><tr><th>Stage</th><th>Process &amp; Description</th><th>Equipment &amp; Parameters</th><th>QC Verification</th></tr></thead>
          <tbody>
            ${stages.map((st, i) => `<tr><td>0${st.stage || i + 1}</td><td><strong>${st.title}</strong><br/>${st.description}</td><td>${st.equipment}<br/><em>${st.parameters}</em></td><td>${st.qc_check}</td></tr>`).join("")}
          </tbody>
        </table>
      </section>

      <section class="spec-section">
        <h2>${matrix.length ? "5" : "4"}. Assembly &amp; Alignment Sequence</h2>
        <table class="spec-print-table">
          <thead><tr><th>Step</th><th>Layer</th><th>Zone &amp; Joining Interface</th><th>Alignment Role</th></tr></thead>
          <tbody>
            ${obj.alignment_order.map(a => `<tr><td>L${a.step}</td><td><strong>${a.layer}</strong><br/><em>${a.material}</em></td><td>${a.zone || ("Layer " + a.step)}<br/>${a.interface || "Precision mount"}</td><td>${a.method}</td></tr>`).join("")}
          </tbody>
        </table>
      </section>

      <footer class="spec-footer">
        <span>Generated by InnerForge Hardware Reference (${docCode})</span>
        <span>Live Dossier: ${qrUrl}</span>
      </footer>
    </article>
  `;
}

function openSpecSheet(objId) {
  const obj = ALL_OBJECTS.find(o => o.object_id === objId);
  if (!obj) return;
  ACTIVE_SPEC_OBJ_ID = objId;

  const modal = document.getElementById("specModal");
  const preview = document.getElementById("specPreviewWrap");
  const baseInput = document.getElementById("specBaseUrlInput");
  if (!modal || !preview) return;

  const savedBase = (localStorage.getItem("innerforge_live_base") || "").trim();
  if (baseInput) baseInput.value = savedBase || 'https://innerforge.onrender.com';

  const qrUrl = getSpecTargetUrl(objId);
  preview.innerHTML = buildSpecSheetDocumentHtml(obj, qrUrl);
  modal.classList.remove("hidden");
}

function updateSpecQrBase() {
  if (ACTIVE_SPEC_OBJ_ID === null) return;
  const input = document.getElementById("specBaseUrlInput");
  const val = (input ? input.value : "").trim();
  if (val) localStorage.setItem("innerforge_live_base", val);
  else localStorage.removeItem("innerforge_live_base");

  const obj = ALL_OBJECTS.find(o => o.object_id === ACTIVE_SPEC_OBJ_ID);
  const preview = document.getElementById("specPreviewWrap");
  if (obj && preview) {
    preview.innerHTML = buildSpecSheetDocumentHtml(obj, getSpecTargetUrl(ACTIVE_SPEC_OBJ_ID));
    showToast("QR code updated to target URL.");
  }
}

function printActiveSpecSheet() {
  const preview = document.getElementById("specPreviewWrap");
  const printRoot = document.getElementById("specPrintRoot");
  if (!preview || !printRoot) { window.print(); return; }

  printRoot.innerHTML = preview.innerHTML;
  document.body.classList.add("printing-spec");

  const cleanup = () => {
    document.body.classList.remove("printing-spec");
    window.removeEventListener("afterprint", cleanup);
  };
  window.addEventListener("afterprint", cleanup);
  setTimeout(() => window.print(), 120);
}

function closeSpecSheet() {
  const modal = document.getElementById("specModal");
  if (modal) modal.classList.add("hidden");
}

/* ---------- 3. GLOBAL KEYBOARD SHORTCUTS (CTRL+K, ARROWS, ESC) ---------- */
document.addEventListener("keydown", (e) => {
  if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
    e.preventDefault();
    const overlay = document.getElementById("cmdPalette");
    if (overlay && !overlay.classList.contains("hidden")) closeCommandPalette();
    else openCommandPalette();
    return;
  }

  if (e.key === "Escape") {
    closeCommandPalette();
    closeSpecSheet();
    if (typeof closeComponentModal === "function") closeComponentModal();
    const addM = document.getElementById("modal");
    if (addM) addM.classList.add("hidden");
    return;
  }

  const overlay = document.getElementById("cmdPalette");
  if (!overlay || overlay.classList.contains("hidden")) return;

  if (e.key === "ArrowDown") {
    e.preventDefault();
    if (CMD_ITEMS.length) highlightCmdItem((CMD_ACTIVE_IDX + 1) % CMD_ITEMS.length);
  } else if (e.key === "ArrowUp") {
    e.preventDefault();
    if (CMD_ITEMS.length) highlightCmdItem((CMD_ACTIVE_IDX - 1 + CMD_ITEMS.length) % CMD_ITEMS.length);
  } else if (e.key === "Enter") {
    e.preventDefault();
    executeCmdItem(CMD_ACTIVE_IDX);
  }
});

document.addEventListener("input", (e) => {
  if (e.target && e.target.id === "cmdInput") {
    CMD_ACTIVE_IDX = 0;
    renderCommandResults(e.target.value);
  }
});

// === DISABLE_CMD_PALETTE_V13 ===
(function () {
    window.openCommandPalette = function () {};
    window.closeCommandPalette = function () {};
    window.addEventListener("keydown", function (e) {
        if ((e.ctrlKey || e.metaKey) && (e.key === "k" || e.key === "K")) {
            e.preventDefault();
            e.stopImmediatePropagation();
        }
    }, true);
})();
