let LAST_SCAN_DATA_URL = "";
let FB_RATING = 5;

/* ---------- 1. DEVELOPER MODE (Strict Data Manipulation Lock) ---------- */
function getDevKey() {
  return sessionStorage.getItem("innerforge_dev_key") || "";
}

function isDevMode() {
  return Boolean(getDevKey());
}

function getDevHeaders(extra = {}) {
  const h = Object.assign({}, extra);
  const key = getDevKey();
  if (key) h["X-Dev-Key"] = key;
  return h;
}

function applyDevModeUI() {
  const active = isDevMode();
  document.body.classList.toggle("dev-mode", active);
  const btn = document.getElementById("devModeBtn");
  if (btn) {
    if (btn) btn.textContent = active ? "Dev: ON" : "Dev";
    btn?.classList.toggle("active", active);
  }
}

function openDevModal() {
  if (isDevMode()) {
    if (confirm("Exit Developer Mode and lock all data editing/deletion controls?")) {
      sessionStorage.removeItem("innerforge_dev_key");
      applyDevModeUI();
      showToast("Developer Mode locked.");
    }
    return;
  }
  const m = document.getElementById("devModal");
  const inp = document.getElementById("devKeyInput");
  if (!m || !inp) return;
  inp.value = "";
  m.classList.remove("hidden");
  setTimeout(() => inp.focus(), 20);
}

function closeDevModal() {
  const m = document.getElementById("devModal");
  if (m) m.classList.add("hidden");
}

async function submitDevUnlock(e) {
  e.preventDefault();
  const key = (document.getElementById("devKeyInput").value || "").trim();
  if (!key) return;
  try {
    const res = await fetch("/api/dev/verify", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ key })
    });
    if (res.ok) {
      sessionStorage.setItem("innerforge_dev_key", key);
      closeDevModal();
      applyDevModeUI();
      showToast("Developer Mode unlocked, Batman.");
    } else {
      showToast("Invalid developer PIN.", true);
    }
  } catch {
    showToast("Cannot verify developer PIN offline.", true);
  }
}

document.addEventListener("keydown", (e) => {
  if (e.ctrlKey && e.shiftKey && e.key.toLowerCase() === "d") {
    e.preventDefault();
    openDevModal();
  }
});

/* ---------- 2. DUAL VISION SCANNER (Users Scan; Only Dev Modifies Dataset) ---------- */
function openVisionModal() {
  if (typeof isOfflineLite === "function" && isOfflineLite()) {
    showToast("Photo identification requires online mode.", true);
    return;
  }
  const m = document.getElementById("visionModal");
  if (m) m.classList.remove("hidden");
}

function closeVisionModal() {
  const m = document.getElementById("visionModal");
  if (m) m.classList.add("hidden");
}

function resizeImageFile(file, maxDim = 480) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => {
      const img = new Image();
      img.onload = () => {
        const scale = Math.min(1, maxDim / Math.max(img.width, img.height));
        const canvas = document.createElement("canvas");
        canvas.width = Math.max(1, Math.round(img.width * scale));
        canvas.height = Math.max(1, Math.round(img.height * scale));
        canvas.getContext("2d").drawImage(img, 0, 0, canvas.width, canvas.height);
        resolve(canvas.toDataURL("image/jpeg", 0.86));
      };
      img.onerror = reject;
      img.src = reader.result;
    };
    reader.onerror = reject;
    reader.readAsDataURL(file);
  });
}

async function handleVisionFileSelect(input) {
  const file = input.files && input.files[0];
  if (!file) return;
  try {
    LAST_SCAN_DATA_URL = await resizeImageFile(file, 480);
    const prev = document.getElementById("visionPreviewImg");
    if (prev) {
      prev.src = LAST_SCAN_DATA_URL;
      prev.classList.remove("hidden");
    }
    await runVisionIdentify();
  } catch {
    showToast("Could not read selected photo.", true);
  }
}

async function runVisionIdentify() {
  if (!LAST_SCAN_DATA_URL) {
    showToast("Pick or capture a photo first.", true);
    return;
  }
  const out = document.getElementById("visionResults");
  const engine = "auto";
  out.innerHTML = `<p style="color:#E5A00D;font-size:0.86rem;">Analyzing image...</p>`;

  try {
    const res = await fetch("/api/identify", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ image_data: LAST_SCAN_DATA_URL, engine })
    });
    const data = await res.json();
    if (!res.ok || !data.predictions || !data.predictions.length) {
      out.innerHTML = `<p style="color:#EF4444;">${data.error || "No visual match found."}</p>`;
      return;
    }

    const opts = ALL_OBJECTS.map(o => `<option value="${escAttr(o.name)}">${o.name}</option>`).join("");
    out.innerHTML = `
      <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:6px;margin-bottom:10px;">
        <span class="badge">Engine: ${data.engine}</span>
        <span style="font-size:0.74rem;color:#9CA3AF;">CNN Trained Locally: ${data.cnn_available ? "Yes" : "Using Simple Vision"}</span>
      </div>
      <div class="vision-hit-list">
        ${data.predictions.map((p, idx) => `
          <div class="vision-hit ${idx === 0 ? "top-hit" : ""}">
            <div>
              <strong>${idx + 1}. ${p.name}</strong>
              <span class="vision-conf">${p.confidence}% match</span>
            </div>
            <div class="card-actions">
              <button class="add-btn" onclick="closeVisionModal();go('#object/${p.object_id}')">Open</button>
              <button class="btn-sm dev-only" onclick="confirmVisionSample('${escAttr(p.name)}')">&#10003; Train</button>
            </div>
          </div>
        `).join("")}
      </div>
      <div class="teach-box dev-only-block">
        <label style="font-size:0.74rem;color:#9CA3AF;font-weight:700;">Developer Only &mdash; Add photo to daily CNN &amp; Simple Vision dataset:</label>
        <div style="display:flex;gap:8px;margin-top:6px;flex-wrap:wrap;">
          <select id="teachObjectSelect" style="flex:1;min-width:180px;background:#101218;color:#FFF;border:1px solid #2D313F;padding:7px;border-radius:4px;">${opts}</select>
          <button class="btn-sm" onclick="confirmVisionSample(document.getElementById('teachObjectSelect').value)">Save to Training Set</button>
        </div>
      </div>
    `;
  } catch {
    out.innerHTML = `<p style="color:#EF4444;">Vision service unreachable.</p>`;
  }
}

async function confirmVisionSample(objName) {
  if (!isDevMode()) {
    showToast("Developer Mode required to modify training dataset.", true);
    return;
  }
  if (!LAST_SCAN_DATA_URL || !objName) return;
  try {
    const res = await fetch("/api/identify/confirm", {
      method: "POST",
      headers: getDevHeaders({ "Content-Type": "application/json" }),
      body: JSON.stringify({ image_data: LAST_SCAN_DATA_URL, object_name: objName })
    });
    const data = await res.json();
    if (res.ok) showToast(data.message || "Saved to training dataset!");
    else showToast(data.error || "Could not save sample.", true);
  } catch {
    showToast("Offline: cannot upload training sample.", true);
  }
}

/* ---------- 3. USER FEEDBACK SYSTEM ---------- */
function openFeedbackModal(defaultObj = "") {
  if (typeof isOfflineLite === "function" && isOfflineLite()) {
    showToast("Feedback requires online mode.", true);
    return;
  }
  const m = document.getElementById("feedbackModal");
  if (!m) return;
  const objInp = document.getElementById("fbObject");
  if (objInp && defaultObj) objInp.value = defaultObj;
  setFbRating(5);
  m.classList.remove("hidden");
  loadFeedbackList();
}

function closeFeedbackModal() {
  const m = document.getElementById("feedbackModal");
  if (m) m.classList.add("hidden");
}

function setFbRating(val) {
  FB_RATING = val;
  document.querySelectorAll("#fbStars button").forEach((b, i) => {
    b.classList.toggle("active", i < val);
  });
}

async function submitFeedbackForm(e) {
  e.preventDefault();
  const payload = {
    user_name: (document.getElementById("fbName").value || "Anonymous").trim(),
    category: document.getElementById("fbCategory").value,
    object_name: (document.getElementById("fbObject").value || "").trim(),
    rating: FB_RATING,
    message: (document.getElementById("fbMessage").value || "").trim()
  };
  try {
    const res = await fetch("/api/feedback", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload)
    });
    const out = await res.json();
    if (res.ok) {
      e.target.reset();
      setFbRating(5);
      showToast("Thank you! Your feedback has been saved.");
      loadFeedbackList();
    } else {
      showToast(out.error || "Could not submit feedback.", true);
    }
  } catch {
    showToast("Server unreachable.", true);
  }
}

async function loadFeedbackList() {
  const box = document.getElementById("fbListBox");
  const summary = document.getElementById("fbSummaryBadge");
  if (!box) return;
  try {
    const res = await fetch("/api/feedback");
    const data = await res.json();
    if (summary) summary.textContent = `${data.count || 0} Reviews | Avg ${data.avg_rating || 0}/5`;
    if (!data.items || !data.items.length) {
      box.innerHTML = `<p style="color:#9CA3AF;font-size:0.82rem;">No feedback submitted yet. Be the first!</p>`;
      return;
    }
    box.innerHTML = data.items.slice(0, 12).map(it => `
      <div class="fb-item">
        <div class="fb-item-head">
          <strong>${it.user_name}</strong>
          <span style="color:#E5A00D;">${"&#9733;".repeat(it.rating)}${"&#9734;".repeat(5 - it.rating)}</span>
          <span class="badge">${it.category}</span>
          ${it.object_name ? `<span style="font-size:0.72rem;color:#9CA3AF;">${it.object_name}</span>` : ""}
          <button class="btn-sm btn-del dev-only" style="margin-left:auto;padding:2px 7px;font-size:0.68rem;" onclick="deleteFeedbackItem(${it.feedback_id})">Delete</button>
        </div>
        <p>${it.message}</p>
        <small>${it.created_at}</small>
      </div>
    `).join("");
  } catch {
    box.innerHTML = "";
  }
}

async function deleteFeedbackItem(id) {
  if (!isDevMode()) {
    showToast("Developer Mode required.", true);
    return;
  }
  const res = await fetch(`/api/feedback/${id}`, { method: "DELETE", headers: getDevHeaders() });
  if (res.ok) {
    showToast("Feedback deleted.");
    loadFeedbackList();
  } else {
    showToast("Developer authorization required.", true);
  }
}

document.addEventListener("DOMContentLoaded", () => {
  applyDevModeUI();
});

function buildObjectBottomFeedbackHtml(objName) {
  const safeName = escAttr(objName);
  return `
    <div class="obj-bottom-feedback" id="objBottomFeedback">
      <div class="card-header" style="margin-bottom:10px;padding-bottom:8px;">
        <div>
          <span class="hero-kicker">OBJECT FEEDBACK</span>
          <h3 style="margin:2px 0 0;color:#FFF;text-transform:none;letter-spacing:0;font-size:1.05rem;">Feedback on ${objName}</h3>
        </div>
        <span class="badge">BOTTOM OF PAGE</span>
      </div>
      <form onsubmit="submitInlineObjectFeedback(event, '${safeName}')" style="display:flex;flex-direction:column;gap:8px;">
        <div style="display:flex;gap:8px;flex-wrap:wrap;">
          <input type="text" id="inlineFbName" placeholder="Your Name (optional)" style="flex:1;min-width:160px;background:#161820;border:1px solid #2C303D;color:#FFF;padding:8px;border-radius:5px;" />
          <select id="inlineFbRating" style="background:#161820;border:1px solid #2C303D;color:#FFF;padding:8px;border-radius:5px;">
            <option value="5">5 - Excellent</option>
            <option value="4">4 - Good</option>
            <option value="3">3 - Average</option>
            <option value="2">2 - Needs Work</option>
            <option value="1">1 - Poor</option>
          </select>
        </div>
        <textarea id="inlineFbMsg" rows="2" required placeholder="Write feedback about ${safeName}..." style="background:#161820;border:1px solid #2C303D;color:#FFF;padding:8px;border-radius:5px;"></textarea>
        <div><button type="submit" class="add-btn">Send Object Feedback</button></div>
      </form>
    </div>
  `;
}

async function submitInlineObjectFeedback(e, objName) {
  e.preventDefault();
  const msgEl = document.getElementById("inlineFbMsg");
  const nameEl = document.getElementById("inlineFbName");
  const rateEl = document.getElementById("inlineFbRating");
  const message = (msgEl ? msgEl.value : "").trim();
  if (!message) return;
  try {
    const res = await fetch("/api/feedback", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        user_name: (nameEl && nameEl.value.trim()) || "Anonymous",
        category: "Object Review",
        object_name: objName,
        rating: Number((rateEl && rateEl.value) || 5),
        message
      })
    });
    if (res.ok) {
      if (msgEl) msgEl.value = "";
      showToast("Object feedback saved.");
    } else {
      showToast("Could not save feedback.", true);
    }
  } catch {
    showToast("Server unreachable.", true);
  }
}

// === PUBLIC READ-ONLY MODE: WEBSITE-ONLY CLEANUP ===
(function () {
    try {
        localStorage.removeItem("if_dev_key");
        sessionStorage.removeItem("if_dev_key");
        if (document.body) document.body.classList.remove("dev-mode");
    } catch (e) {}

    const scrubUI = () => {
        if (document.body) document.body.classList.remove("dev-mode");
        document.querySelectorAll(
            "#devModeBtn, #openModalBtn, #devModal, #getAppBtn, #installAppBtn, #installModal, " +
            "#compareBtn, #cmdPaletteBtn, #jumpBtn, #cmdPaletteOverlay, #cmdModal, " +
            ".dev-only, .dev-only-block, .mobile-bottom-nav, .mob-bottom-nav, .bottom-nav, #mobileBottomNav, [data-dev-btn]"
        ).forEach(el => el.remove());

        document.querySelectorAll("header button, nav button, header a, nav a").forEach(btn => {
            const t = (btn.textContent || "").replace(/\s+/g, " ").trim().toLowerCase();
            if (["dev", "get app", "install app", "compare", "jump ctrl+k", "jump"].includes(t)) {
                btn.remove();
            }
        });

        if (window.location.hash && window.location.hash.toLowerCase().startsWith("#compare")) {
            window.location.hash = "#home";
        }
    };

    if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", scrubUI);
    else scrubUI();
    window.addEventListener("hashchange", () => setTimeout(scrubUI, 30));
    setTimeout(scrubUI, 350);

    window.addEventListener("keydown", function (e) {
        if (e.ctrlKey && e.shiftKey && (e.key === "D" || e.key === "d")) {
            e.preventDefault(); e.stopImmediatePropagation();
        }
        if ((e.ctrlKey || e.metaKey) && (e.key === "k" || e.key === "K")) {
            e.preventDefault(); e.stopImmediatePropagation();
        }
    }, true);

    window.openDevModal = window.toggleDevMode = window.openEditModal = window.deleteObject = window.openInstallModal = window.openCommandPalette = function () {};
})();

// === IMAGE_AND_TEXT_HEALER_V17 ===
(function () {
    const PARTS = ["/assets/parts/part_armored_underbody_enclosure.jpg", "/assets/parts/part_ballast_tanks.jpg", "/assets/parts/part_battery_cell.jpg", "/assets/parts/part_buck_boost_pd_controller_pcb.jpg", "/assets/parts/part_counterweights_shock_dampers.jpg", "/assets/parts/part_diffuser_dome.jpg", "/assets/parts/part_dynamic_driver.jpg", "/assets/parts/part_eva_encapsulant_backsheet.jpg", "/assets/parts/part_full_range_drivers_radiators.jpg", "/assets/parts/part_inner_stainless_drum_outer_tub.jpg", "/assets/parts/part_light_source.jpg", "/assets/parts/part_protection_circuit_thermistor.jpg", "/assets/parts/part_transmission_gearbox.jpg"];
    const MFG = ["/assets/mfg/mfg_assembly.jpg", "/assets/mfg/mfg_cnc.jpg", "/assets/mfg/mfg_molding.jpg", "/assets/mfg/mfg_optics.jpg", "/assets/mfg/mfg_reflow.jpg", "/assets/mfg/mfg_semiconductor.jpg", "/assets/mfg/mfg_smt.jpg"];
    const MAT = ["/assets/materials/mat_aluminum.jpg", "/assets/materials/mat_cfrp.jpg", "/assets/materials/mat_copper.jpg", "/assets/materials/mat_fr4.jpg", "/assets/materials/mat_glass.jpg", "/assets/materials/mat_inconel.jpg", "/assets/materials/mat_lithium.jpg", "/assets/materials/mat_silicon.jpg", "/assets/materials/mat_steel.jpg", "/assets/materials/mat_titanium.jpg"];

    function matchList(arr, hint, defVal) {
        const ws = String(hint || "").toLowerCase().replace(/[^a-z0-9]+/g, " ").split(" ").filter(w => w.length >= 3);
        let best = null, scMax = 0;
        for (const p of arr) {
            const pl = p.toLowerCase();
            let s = 0;
            for (const w of ws) if (pl.includes(w)) s += w.length;
            if (s > scMax) { scMax = s; best = p; }
        }
        return best || defVal || arr[0] || "/assets/mfg/mfg_assembly.jpg";
    }

    function pick(img) {
        const src = (img.getAttribute("src") || "").toLowerCase();
        const box = img.closest("div, section, article") || img.parentElement;
        const txt = ((img.alt || "") + " " + (box ? box.innerText : "")).slice(0, 180).toLowerCase();
        const h = (window.location.hash || "").toLowerCase();
        if (h.includes("materials") || src.includes("/materials/")) {
            return matchList(MAT, src + " " + txt, "/assets/materials/mat_titanium.jpg");
        }
        if (h.includes("manufacturing") || src.includes("/mfg/") || txt.includes("stage ")) {
            if (txt.includes("grind") || txt.includes("polish") || txt.includes("lens")) return "/assets/mfg/mfg_optics.jpg";
            if (txt.includes("mould") || txt.includes("mold")) return "/assets/mfg/mfg_molding.jpg";
            if (txt.includes("cmos") || txt.includes("semi")) return "/assets/mfg/mfg_semiconductor.jpg";
            if (txt.includes("reflow") || txt.includes("solder")) return "/assets/mfg/mfg_reflow.jpg";
            return matchList(MFG, src + " " + txt, "/assets/mfg/mfg_assembly.jpg");
        }
        return matchList(PARTS, src + " " + txt, PARTS[0]);
    }

    let scheduled = false;
    function healNow() {
        scheduled = false;
        document.querySelectorAll("img").forEach(img => {
            if (!img.getAttribute("decoding")) img.setAttribute("decoding", "async");
            const src = img.getAttribute("src") || "";
            if (!src || src.includes("wikimedia.org") || (img.complete && img.naturalWidth === 0)) {
                if (img.dataset.v17 !== "2") {
                    img.dataset.v17 = img.dataset.v17 ? "2" : "1";
                    img.src = pick(img);
                }
            }
            img.style.opacity = "1";
            if (!img.dataset.v17b) {
                img.dataset.v17b = "1";
                img.addEventListener("error", function () {
                    if (!this.dataset.v17e) {
                        this.dataset.v17e = "1";
                        this.src = pick(this);
                    }
                });
            }
        });

        document.querySelectorAll("span, p, div, td, li").forEach(el => {
            if (el.children.length !== 0 || !el.textContent) return;
            if (el.textContent.includes("[object Object]")) {
                el.textContent = el.textContent.replace(/\[object Object\]/g, "Next Aligned Layer");
            }
            if (el.textContent.includes("High-Speed Pick-and-Place SMT Line")) {
                const box = el.closest("div, section, article");
                if (box && /grind|polish|lens glass/i.test(box.innerText)) {
                    el.textContent = el.textContent.replace("High-Speed Pick-and-Place SMT Line", "CNC Optical Grinding & Vacuum AR Coating Chamber");
                }
            }
            if (el.textContent.trim() === "CFRP / Epoxy Composite") {
                const tr = el.closest("tr");
                if (tr && /polycarbonate|abs/i.test(tr.innerText)) {
                    el.textContent = "PC-ABS Engineering Thermoplastic";
                }
            }
        });
    }

    function scheduleHeal() {
        if (!scheduled) {
            scheduled = true;
            requestAnimationFrame(healNow);
        }
    }

    window.addEventListener("DOMContentLoaded", () => {
        healNow();
        const obs = new MutationObserver(scheduleHeal);
        if (document.body) obs.observe(document.body, { childList: true, subtree: true });
        setTimeout(healNow, 400);
    });
    window.addEventListener("hashchange", () => { setTimeout(healNow, 120); setTimeout(healNow, 500); });
})();

// === TOUCHPAD_SCROLL_GUARD_V19 ===
(function () {
    function unlockPageScroll() {
        const openModal = document.querySelector(".modal:not(.hidden), #visionModal:not(.hidden), #specModal:not(.hidden), #partModal:not(.hidden)");
        const visibleOverlay = openModal && getComputedStyle(openModal).display !== "none" && getComputedStyle(openModal).visibility !== "hidden";
        if (!visibleOverlay) {
            document.documentElement.style.overflowY = "auto";
            document.body.style.overflowY = "auto";
            document.body.style.position = "static";
            document.body.style.height = "auto";
        }
    }

    // Never allow window-level wheel listeners outside the 3D stage to block touchpad scrolling
    window.addEventListener("wheel", function (e) {
        const inside3D = e.target && e.target.closest && e.target.closest("#cutawayStage, .cutaway-stage, .stack-3d-viewport, [data-3d-stage]");
        if (!inside3D) {
            e.stopPropagation();
        }
    }, { capture: true, passive: true });

    window.addEventListener("DOMContentLoaded", unlockPageScroll);
    window.addEventListener("hashchange", unlockPageScroll);
    setInterval(unlockPageScroll, 800);
})();
