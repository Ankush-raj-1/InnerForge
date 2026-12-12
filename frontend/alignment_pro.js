/* ==========================================================================
   INNERFORGE PRO ALIGNMENT ENGINE
   1. Complete & Remove Layer (clears completed layers from 3D, strip & stack)
   2. Explicit Inter-Layer Alignment Explainer (shows how layers mate together)
   3. Visual Explanation Gallery on Object Dossier & Material Sample Photos
   ========================================================================== */

const COMPLETED_LAYERS_BY_OBJ = {};

function getCompletedSet(objId) {
  if (!COMPLETED_LAYERS_BY_OBJ[objId]) COMPLETED_LAYERS_BY_OBJ[objId] = new Set();
  return COMPLETED_LAYERS_BY_OBJ[objId];
}

function getRemainingEntries(obj) {
  const done = getCompletedSet(obj.object_id);
  return (obj.alignment_order || [])
    .map((layer, origIdx) => ({ layer, origIdx }))
    .filter(e => !done.has(e.origIdx));
}

function getCompletedEntries(obj) {
  const done = getCompletedSet(obj.object_id);
  return (obj.alignment_order || [])
    .map((layer, origIdx) => ({ layer, origIdx }))
    .filter(e => done.has(e.origIdx));
}

/* Describes physically HOW Layer A aligns and locks into Layer B */
function describeLayerMating(lowerLayer, upperLayer) {
  const combo = `${lowerLayer.layer} ${upperLayer.layer} ${upperLayer.interface || ""} ${upperLayer.material || ""}`.toLowerCase();

  if (/glass|display|oled|lcd|lens|optic|canopy/.test(combo)) {
    return {
      orientation: "Top-Down Flush Lamination",
      mechanism: "Perimeter gasket / OCA adhesive + flex ribbon seating",
      detail: `${upperLayer.layer} lowers straight onto the outer bezel of ${lowerLayer.layer}, keeping the display/optics centered with zero air gap and routing the signal flex cleanly underneath.`
    };
  }
  if (/pcb|board|soc|chip|radar|avionics|bms|controller|sensor/.test(combo)) {
    return {
      orientation: "Standoff-Indexed Planar Mount",
      mechanism: "Locating bosses, micro-screws & board-to-board connectors",
      detail: `${upperLayer.layer} aligns directly onto the datum standoffs of ${lowerLayer.layer} so external ports, sensors, and thermal pads line up to sub-millimeter tolerance.`
    };
  }
  if (/battery|cell|lithium/.test(combo)) {
    return {
      orientation: "Flat Bay Seating & Busbar Link",
      mechanism: "Thermal adhesive / pull-tabs + insulated power bus",
      detail: `${upperLayer.layer} seats flat inside the recessed cavity of ${lowerLayer.layer}, transferring heat downward while linking high-current terminals cleanly without pinching leads.`
    };
  }
  if (/piston|crank|shaft|gear|rotor|turbine|engine|motor|brake|wheel|hub/.test(combo)) {
    return {
      orientation: "Concentric Axial & Keyway Alignment",
      mechanism: "Machined bearing journals, dowel pins & cross-pattern torque",
      detail: `${upperLayer.layer} aligns concentrically along the shared rotational axis of ${lowerLayer.layer}, indexed by precision dowels/keyways so rotating clearances stay balanced under load.`
    };
  }
  if (/cool|fan|heat|thermal|coil|condenser|evaporator|radiator/.test(combo)) {
    return {
      orientation: "Direct Thermal Contact Bridge",
      mechanism: "Spring-loaded retention bracket + thermal interface paste",
      detail: `${upperLayer.layer} clamps evenly against the hot mating surface of ${lowerLayer.layer} with uniform spring pressure so heat conducts straight into the fins or coolant channels.`
    };
  }
  if (/seal|lid|cover|housing|skin|closure|pan|chassis|frame|shell/.test(combo)) {
    return {
      orientation: "Perimeter Datum Lock & Closure",
      mechanism: "Locating pins, compression gasket & alternating corner fasteners",
      detail: `${upperLayer.layer} closes over ${lowerLayer.layer} along perimeter alignment rails, compressing the edge seal uniformly to lock the internal stack against vibration and dust.`
    };
  }
  return {
    orientation: "Sequential Structural Stack",
    mechanism: upperLayer.interface || "Precision mechanical fastening",
    detail: `${upperLayer.layer} mounts directly onto the structural datum of ${lowerLayer.layer}, locking load paths together before the next assembly stage begins.`
  };
}

/* Visual Explanation Strip shown right on the Object Dossier Page */
function buildVisualExplainerStrip(obj) {
  const parts = (obj.materials || []).slice(0, 6);
  if (!parts.length) return "";
  return `
    <div class="visual-explain-box">
      <div class="visual-explain-head">
        <div>
          <span class="pro-spec-label">VISUAL BREAKDOWN AT A GLANCE</span>
          <h3 style="margin:2px 0 0;color:#FFF;text-transform:none;letter-spacing:0;font-size:1rem;">Key Parts Inside ${obj.name} (Tap any photo for details &amp; buy links)</h3>
        </div>
        <button class="btn-sm" onclick="go('#object/${obj.object_id}/alignment')">Open 3D Alignment &rarr;</button>
      </div>
      <div class="visual-explain-grid">
        ${parts.map((p, idx) => `
          <div class="ve-card" onclick="openComponentModal(${obj.object_id}, ${idx})">
            <img src="${resolveImg(p.image_url, p.role, p.name)}" onerror="this.onerror=null;this.src=getPartSvgDataUri(this.alt);" alt="${escAttr(p.role)}" />
            <div class="ve-body">
              <span class="ve-step">PART 0${idx + 1}</span>
              <strong>${p.role}</strong>
              <p>${p.property}</p>
            </div>
          </div>
        `).join("")}
      </div>
    </div>
  `;
}

/* Build Inter-Layer Alignment Relationship Panel for the Active Layer */
function buildInterLayerAlignmentHtml(obj, activeOrigIdx) {
  const layers = obj.alignment_order || [];
  const cur = layers[activeOrigIdx];
  if (!cur) return "";

  const prev = activeOrigIdx > 0 ? layers[activeOrigIdx - 1] : null;
  const next = activeOrigIdx < layers.length - 1 ? layers[activeOrigIdx + 1] : null;
  const done = getCompletedSet(obj.object_id);

  const prevMate = prev ? describeLayerMating(prev, cur) : null;
  const nextMate = next ? describeLayerMating(cur, next) : null;

  return `
    <div class="mate-panel">
      <div class="mate-head">
        <span class="pro-spec-label">HOW LAYERS ALIGN TO EACH OTHER</span>
        <span class="badge">STEP ${cur.step} MATING MAP</span>
      </div>

      <div class="mate-chain">
        ${prev ? `
          <div class="mate-node ${done.has(activeOrigIdx - 1) ? "done-node" : ""}">
            <span class="mate-role">${done.has(activeOrigIdx - 1) ? "COMPLETED BASE" : "BASE LAYER"} (L${prev.step})</span>
            <img src="${resolveImg(prev.image_url, prev.layer, prev.material)}" onerror="this.onerror=null;this.src=getPartSvgDataUri(this.alt);" alt="${escAttr(prev.layer)}" />
            <strong>${prev.layer}</strong>
            <small>${prev.material}</small>
          </div>
          <div class="mate-bridge">
            <span class="mate-orient">${prevMate.orientation}</span>
            <div class="mate-arrow-line">&rarr;</div>
            <small>${prevMate.mechanism}</small>
          </div>
        ` : `
          <div class="mate-node base-anchor">
            <span class="mate-role">MASTER DATUM</span>
            <strong>Assembly Fixture</strong>
            <small>Starting reference plane</small>
          </div>
          <div class="mate-bridge">
            <span class="mate-orient">Foundation Seat</span>
            <div class="mate-arrow-line">&rarr;</div>
            <small>Zero-datum reference</small>
          </div>
        `}

        <div class="mate-node active-node">
          <span class="mate-role">ACTIVE LAYER (L${cur.step})</span>
          <img src="${resolveImg(cur.image_url, cur.layer, cur.material)}" onerror="this.onerror=null;this.src=getPartSvgDataUri(this.alt);" alt="${escAttr(cur.layer)}" />
          <strong>${cur.layer}</strong>
          <small>${cur.material}</small>
        </div>

        ${next ? `
          <div class="mate-bridge">
            <span class="mate-orient">${nextMate.orientation}</span>
            <div class="mate-arrow-line">&rarr;</div>
            <small>${nextMate.mechanism}</small>
          </div>
          <div class="mate-node ${done.has(activeOrigIdx + 1) ? "done-node" : ""}">
            <span class="mate-role">${done.has(activeOrigIdx + 1) ? "COMPLETED NEXT" : "NEXT RECEIVER"} (L${next.step})</span>
            <img src="${resolveImg(next.image_url, next.layer, next.material)}" onerror="this.onerror=null;this.src=getPartSvgDataUri(this.alt);" alt="${escAttr(next.layer)}" />
            <strong>${next.layer}</strong>
            <small>${next.material}</small>
          </div>
        ` : `
          <div class="mate-bridge">
            <span class="mate-orient">Final Closure</span>
            <div class="mate-arrow-line">&rarr;</div>
            <small>Torque &amp; QA Seal</small>
          </div>
          <div class="mate-node base-anchor">
            <span class="mate-role">FINISHED UNIT</span>
            <strong>${obj.name}</strong>
            <small>Ready for QA &amp; operation</small>
          </div>
        `}
      </div>

      <div class="mate-explain-grid">
        <div class="mate-explain-box">
          <h4>How Step ${cur.step} Seats Onto ${prev ? ("Step " + prev.step + " (" + prev.layer + ")") : "the Base Fixture"}</h4>
          <p>${prevMate ? prevMate.detail : `${cur.layer} is placed first as the rigid master datum so every subsequent part references its mounting bosses and edges.`}</p>
        </div>
        <div class="mate-explain-box">
          <h4>How ${next ? ("Step " + next.step + " (" + next.layer + ") Connects Next") : "Final Lock Completes the Build"}</h4>
          <p>${nextMate ? nextMate.detail : `Once ${cur.layer} is secured, all ${layers.length} layers form a locked structural assembly ready for inspection.`}</p>
        </div>
      </div>
    </div>
  `;
}

/* Filtered 3D Cutaway that automatically removes completed layers */
function buildFiltered3DHtml(obj, remaining) {
  if (!remaining.length) {
    return `
      <div class="exploder-card complete-banner">
        <span class="pro-spec-label">ASSEMBLY COMPLETE</span>
        <h3 style="color:#4ADE80;font-size:1.15rem;margin:6px 0;text-transform:none;letter-spacing:0;">
          All ${obj.alignment_order.length} layers of ${obj.name} have been completed and cleared from the staging stack.
        </h3>
        <p style="color:#9CA3AF;font-size:0.86rem;margin-bottom:14px;">
          Every part has been aligned in proper physical sequence. Restore all layers below to replay or inspect the 3D cutaway again.
        </p>
        <button class="add-btn" onclick="restoreAllLayers(${obj.object_id})">&#10227; Restore All ${obj.alignment_order.length} Layers</button>
      </div>
    `;
  }

  return `
    <div class="exploder-card">
      <div class="exploder-head">
        <div>
          <span class="pro-spec-label">INTERACTIVE 3D VOLUMETRIC CUTAWAY (${remaining.length} REMAINING)</span>
          <div style="font-size:0.8rem;color:#9CA3AF;">
            Drag to orbit &bull; Scroll/pinch to zoom &bull; Double-click to assemble &bull; Complete a layer to remove it from the stack
          </div>
        </div>
        <div class="exploder-controls">
          <button class="btn-sm" onclick="set3DPreset(${obj.object_id}, 'iso')">Isometric</button>
          <button class="btn-sm" onclick="set3DPreset(${obj.object_id}, 'top')">Top</button>
          <button class="btn-sm" onclick="set3DPreset(${obj.object_id}, 'side')">Side</button>
          <button class="btn-sm" onclick="adjust3DZoom(${obj.object_id}, -0.15)">&minus;</button>
          <button class="btn-sm" onclick="adjust3DZoom(${obj.object_id}, 0.15)">+</button>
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
          ${remaining.map((entry, visIdx) => {
            const a = entry.layer;
            const isAct = entry.origIdx === CURRENT_ALIGN_IDX;
            return `
            <div class="layer-3d ${isAct ? "active" : ""}" data-orig-idx="${entry.origIdx}" onclick="on3DLayerClick(${obj.object_id}, ${entry.origIdx})">
              <div class="layer-3d-badge">L${a.step} &bull; ${a.zone || ("Layer " + a.step)}</div>
              <div class="layer-3d-elev" id="elev-${obj.object_id}-${visIdx}"></div>
              <img src="${resolveImg(a.image_url, a.layer, a.material)}" onerror="this.onerror=null;this.src=getPartSvgDataUri(this.alt);" alt="${escAttr(a.layer)}" />
              <div class="layer-3d-meta">
                <div class="layer-3d-title">${a.layer}</div>
                <div class="layer-3d-mat">${a.material}</div>
                <div class="layer-3d-iface">${a.interface || "Precision mount"}</div>
              </div>
            </div>`;
          }).join("")}
        </div>
        <div class="exploder-hint">DRAG: ORBIT &bull; WHEEL/PINCH: ZOOM &bull; DBL-CLICK: ASSEMBLE</div>
      </div>
    </div>
  `;
}

/* Complete & Remove a layer, or Restore layers */
function completeAndRemoveLayer(objId, origIdx) {
  const obj = ALL_OBJECTS.find(o => o.object_id === objId);
  if (!obj) return;
  const done = getCompletedSet(objId);
  done.add(origIdx);
  const removedName = obj.alignment_order[origIdx] ? obj.alignment_order[origIdx].layer : `Layer ${origIdx + 1}`;
  showToast(`Completed & removed "${removedName}" from active stack.`);

  const remaining = getRemainingEntries(obj);
  CURRENT_ALIGN_IDX = remaining.length ? remaining[0].origIdx : 0;
  renderAlignmentPage(obj);
}

function restoreSingleLayer(objId, origIdx) {
  const obj = ALL_OBJECTS.find(o => o.object_id === objId);
  if (!obj) return;
  getCompletedSet(objId).delete(origIdx);
  CURRENT_ALIGN_IDX = origIdx;
  showToast("Layer restored to active stack.");
  renderAlignmentPage(obj);
}

function restoreAllLayers(objId) {
  const obj = ALL_OBJECTS.find(o => o.object_id === objId);
  if (!obj) return;
  getCompletedSet(objId).clear();
  CURRENT_ALIGN_IDX = 0;
  showToast("All layers restored.");
  renderAlignmentPage(obj);
}

/* Override Alignment Page Renderer with Remove-Completed + Mating Map */
function renderAlignmentPage(obj) {
  const el = document.getElementById("pageAlignment");
  el.classList.remove("hidden");
  CURRENT_ALIGN_OBJ_ID = obj.object_id;

  const total = (obj.alignment_order || []).length;
  const remaining = getRemainingEntries(obj);
  const completed = getCompletedEntries(obj);

  if (remaining.length && !remaining.some(r => r.origIdx === CURRENT_ALIGN_IDX)) {
    CURRENT_ALIGN_IDX = remaining[0].origIdx;
  }

  const activeEntry = remaining.find(r => r.origIdx === CURRENT_ALIGN_IDX) || null;
  const activeStep = activeEntry ? activeEntry.layer : null;
  const pct = total ? Math.round((completed.length / total) * 100) : 100;

  const completedChipsHtml = completed.length ? `
    <div class="completed-bar">
      <span class="mat-label">COMPLETED &amp; REMOVED (${completed.length}/${total}):</span>
      ${completed.map(c => `
        <button class="done-chip" onclick="restoreSingleLayer(${obj.object_id}, ${c.origIdx})" title="Click to restore this layer">
          &#10003; L${c.layer.step}: ${c.layer.layer} <span>&#8634;</span>
        </button>
      `).join("")}
      <button class="btn-sm" onclick="restoreAllLayers(${obj.object_id})">Restore All</button>
    </div>
  ` : "";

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
        <div>
          <h2>${ICONS.alignment} ${obj.name} &mdash; Guided Alignment &amp; 3D Stack</h2>
          <div style="font-size:0.8rem;color:#9CA3AF;margin-top:3px;">
            Completed: <strong style="color:#4ADE80;">${completed.length}</strong> / ${total} &bull; Remaining in Stack: <strong style="color:#E5A00D;">${remaining.length}</strong>
          </div>
        </div>
        <div class="card-actions">
          ${activeEntry ? `<button class="complete-btn" onclick="completeAndRemoveLayer(${obj.object_id}, ${activeEntry.origIdx})">&#10003; Complete &amp; Remove Step ${activeStep.step}</button>` : ""}
          ${completed.length ? `<button class="btn-sm" onclick="restoreAllLayers(${obj.object_id})">&#10227; Reset All</button>` : ""}
        </div>
      </div>

      <div class="align-progress-wrap" title="${pct}% assembly completed">
        <div class="align-progress-bar" id="align-bar-${obj.object_id}" style="width:${Math.max(pct, remaining.length ? 8 : 100)}%"></div>
      </div>

      ${completedChipsHtml}
      ${buildFiltered3DHtml(obj, remaining)}

      ${activeEntry ? `
      <div class="visual-seq-box">
        <div class="seq-toolbar">
          <span id="align-status-${obj.object_id}" style="font-size:0.88rem;color:#E4E4E7;font-weight:700;">
            Active Step ${activeStep.step} of ${total}: ${activeStep.layer}
          </span>
          <div class="seq-controls">
            <button class="btn-sm" onclick="stepAlignment(${obj.object_id}, -1)">&larr; Prev</button>
            <button class="btn-sm" onclick="stepAlignment(${obj.object_id}, 1)">Next &rarr;</button>
            <button class="add-btn" onclick="playAlignment(${obj.object_id})">&#9654; Auto-Align &amp; Clear</button>
            <button class="btn-sm" id="mode-btn-${obj.object_id}" onclick="toggleAlignMode(${obj.object_id})">Compress Stack</button>
          </div>
        </div>

        <div class="seq-strip" id="seq-strip-${obj.object_id}">
          ${remaining.map((entry, idx) => {
            const a = entry.layer;
            return `
            <div class="seq-node ${entry.origIdx === CURRENT_ALIGN_IDX ? "active" : ""}" data-orig-idx="${entry.origIdx}" onclick="selectAlignStep(${obj.object_id}, ${entry.origIdx})">
              <span class="seq-step-tag">Step ${a.step}</span>
              <img src="${resolveImg(a.image_url, a.layer, a.material)}" onerror="this.onerror=null;this.src=getPartSvgDataUri(this.alt);" alt="${escAttr(a.layer)}" />
              <div class="seq-node-name" title="${escAttr(a.layer)}">${a.layer}</div>
              <button class="node-done-btn" onclick="event.stopPropagation();completeAndRemoveLayer(${obj.object_id}, ${entry.origIdx})">&#10003; Done</button>
            </div>
            ${idx < remaining.length - 1 ? '<span class="seq-arrow">&rarr;</span>' : ''}`;
          }).join("")}
        </div>

        <div class="seq-detail" id="seq-detail-${obj.object_id}">
          <img src="${resolveImg(activeStep.image_url, activeStep.layer, activeStep.material)}" onerror="this.onerror=null;this.src=getPartSvgDataUri(this.alt);" alt="${escAttr(activeStep.layer)}" />
          <div class="seq-detail-info">
            <h4>Step ${activeStep.step}: ${activeStep.layer}</h4>
            <p><strong>Material:</strong> ${activeStep.material}</p>
            <p><strong>Joining Interface:</strong> ${activeStep.interface || "Precision structural mount"}</p>
            <p><strong>Role:</strong> ${activeStep.method}</p>
            <div class="card-actions" style="margin-top:10px;">
              <button class="complete-btn" onclick="completeAndRemoveLayer(${obj.object_id}, ${activeEntry.origIdx})">&#10003; Complete &amp; Remove Layer</button>
              <button class="btn-sm offline-hide" onclick="openComponentModal(${obj.object_id}, ${activeEntry.origIdx})">Inspect Details &amp; Buy Part</button>
            </div>
          </div>
        </div>

        <div id="mate-box-${obj.object_id}">${buildInterLayerAlignmentHtml(obj, activeEntry.origIdx)}</div>
        <div id="guide-box-${obj.object_id}">${typeof buildLayerGuidanceHtml === "function" ? buildLayerGuidanceHtml(obj, activeEntry.origIdx) : ""}</div>

        <h3 style="margin-top:20px;">Remaining Vertical Cutaway (${remaining.length} Layers Left)</h3>
        <div class="cutaway-stack" id="cutaway-stack-${obj.object_id}">
          ${remaining.map((entry, idx) => {
            const a = entry.layer;
            const nextEntry = remaining[idx + 1];
            const mate = nextEntry ? describeLayerMating(a, nextEntry.layer) : null;
            return `
            <div class="cutaway-layer ${entry.origIdx === CURRENT_ALIGN_IDX ? "active" : ""}" data-orig-idx="${entry.origIdx}" onclick="selectAlignStep(${obj.object_id}, ${entry.origIdx})">
              <span class="seq-step-tag">L${a.step}</span>
              <img src="${resolveImg(a.image_url, a.layer, a.material)}" onerror="this.onerror=null;this.src=getPartSvgDataUri(this.alt);" alt="${escAttr(a.layer)}" />
              <div class="cutaway-info">
                <div class="cutaway-zone">${a.zone || ("Layer " + a.step)} &bull; ${a.interface || "Structural interface"}</div>
                <div class="cutaway-title">${a.layer}</div>
                <div class="cutaway-sub"><b>Material:</b> ${a.material}</div>
              </div>
              <button class="complete-btn-sm" onclick="event.stopPropagation();completeAndRemoveLayer(${obj.object_id}, ${entry.origIdx})">&#10003; Complete</button>
            </div>
            ${nextEntry ? `<div class="cutaway-connector">&darr; ${mate.orientation}: ${a.layer} locks to ${nextEntry.layer} (${mate.mechanism})</div>` : ""}`;
          }).join("")}
        </div>
      </div>` : ""}
    </div>
  `;

  if (remaining.length) init3DExploder(obj.object_id);
}

function stepAlignment(objId, delta) {
  const obj = ALL_OBJECTS.find(o => o.object_id === objId);
  if (!obj) return;
  const remaining = getRemainingEntries(obj);
  if (!remaining.length) return;
  const curPos = Math.max(0, remaining.findIndex(r => r.origIdx === CURRENT_ALIGN_IDX));
  const nextPos = Math.max(0, Math.min(remaining.length - 1, curPos + delta));
  selectAlignStep(objId, remaining[nextPos].origIdx);
}

function selectAlignStep(objId, origIdx) {
  const obj = ALL_OBJECTS.find(o => o.object_id === objId);
  if (!obj || !obj.alignment_order[origIdx]) return;
  if (getCompletedSet(objId).has(origIdx)) return;

  CURRENT_ALIGN_IDX = origIdx;
  const step = obj.alignment_order[origIdx];
  const total = obj.alignment_order.length;

  const status = document.getElementById(`align-status-${objId}`);
  if (status) status.textContent = `Active Step ${step.step} of ${total}: ${step.layer}`;

  const strip = document.getElementById(`seq-strip-${objId}`);
  if (strip) strip.querySelectorAll(".seq-node").forEach(el => el.classList.toggle("active", Number(el.dataset.origIdx) === origIdx));

  const stack = document.getElementById(`cutaway-stack-${objId}`);
  if (stack) stack.querySelectorAll(".cutaway-layer").forEach(el => el.classList.toggle("active", Number(el.dataset.origIdx) === origIdx));

  const cube = document.getElementById(`exploderCube-${objId}`);
  if (cube) {
    cube.querySelectorAll(".layer-3d").forEach(el => el.classList.toggle("active", Number(el.dataset.origIdx) === origIdx));
    apply3DTransform(objId);
  }

  const detail = document.getElementById(`seq-detail-${objId}`);
  if (detail) {
    detail.innerHTML = `
      <img src="${resolveImg(step.image_url, step.layer, step.material)}" onerror="this.onerror=null;this.src=getPartSvgDataUri(this.alt);" alt="${escAttr(step.layer)}" />
      <div class="seq-detail-info">
        <h4>Step ${step.step}: ${step.layer}</h4>
        <p><strong>Material:</strong> ${step.material}</p>
        <p><strong>Joining Interface:</strong> ${step.interface || "Precision structural mount"}</p>
        <p><strong>Role:</strong> ${step.method}</p>
        <div class="card-actions" style="margin-top:10px;">
          <button class="complete-btn" onclick="completeAndRemoveLayer(${objId}, ${origIdx})">&#10003; Complete &amp; Remove Layer</button>
          <button class="btn-sm offline-hide" onclick="openComponentModal(${objId}, ${origIdx})">Inspect Details &amp; Buy Part</button>
        </div>
      </div>`;
  }

  const mateBox = document.getElementById(`mate-box-${objId}`);
  if (mateBox) mateBox.innerHTML = buildInterLayerAlignmentHtml(obj, origIdx);
  if (typeof updateLayerGuidance === "function") updateLayerGuidance(obj, origIdx);
}

function playAlignment(objId) {
  const obj = ALL_OBJECTS.find(o => o.object_id === objId);
  if (!obj) return;
  if (PLAY_TIMER) { clearInterval(PLAY_TIMER); PLAY_TIMER = null; }

  const remaining = getRemainingEntries(obj);
  if (!remaining.length) {
    restoreAllLayers(objId);
    return;
  }

  PLAY_TIMER = setInterval(() => {
    const rem = getRemainingEntries(obj);
    if (!rem.length) {
      clearInterval(PLAY_TIMER);
      PLAY_TIMER = null;
      return;
    }
    completeAndRemoveLayer(objId, rem[0].origIdx);
  }, 1400);
}