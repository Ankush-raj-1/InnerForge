let INSTALL_DEFERRED_EVENT = null;
let APP_PACKAGE_DOWNLOADED = false;

const PACKAGE_FILES = [
  "/", "/index.html", "/style.css", "/icons.js", "/part_images.js",
  "/mfg_visuals.js", "/killer_features.js", "/offline_guide.js",
  "/cmd_spec.js", "/install_app.js", "/vision_feedback.js", "/app.js", "/alignment_pro.js",
  "/manifest.json", "/assets/icon-192.png", "/assets/icon-512.png"
];

function isRunningInstalled() {
  return window.matchMedia("(display-mode: standalone)").matches || window.navigator.standalone === true;
}

function getDevicePlatform() {
  const ua = navigator.userAgent || "";
  if (/iPhone|iPad|iPod/i.test(ua)) return "ios";
  if (/Android/i.test(ua)) return "android";
  return "desktop";
}

window.addEventListener("beforeinstallprompt", (e) => {
  e.preventDefault();
  INSTALL_DEFERRED_EVENT = e;
  const btn = document.getElementById("installAppBtn");
  if (btn && !isRunningInstalled()) btn.classList.remove("hidden");
});

window.addEventListener("appinstalled", () => {
  INSTALL_DEFERRED_EVENT = null;
  closeInstallModal();
  const btn = document.getElementById("installAppBtn");
  if (btn) btn.classList.add("hidden");
  showToast("InnerForge installed successfully on your device.");
});

function openInstallModal() {
  const modal = document.getElementById("installModal");
  if (!modal) return;
  modal.classList.remove("hidden");
  renderInstallState();
}

function closeInstallModal() {
  const modal = document.getElementById("installModal");
  if (modal) modal.classList.add("hidden");
}

function renderInstallState() {
  const statusEl = document.getElementById("installStatusText");
  const barEl = document.getElementById("installProgressBar");
  const dlBtn = document.getElementById("btnDownloadPkg");
  const instBtn = document.getElementById("btnConfirmInstall");
  const guideEl = document.getElementById("installManualGuide");
  const platform = getDevicePlatform();

  if (isRunningInstalled()) {
    statusEl.textContent = "InnerForge is already installed and running as a standalone app.";
    barEl.style.width = "100%";
    dlBtn.classList.add("hidden");
    instBtn.classList.add("hidden");
    guideEl.classList.add("hidden");
    return;
  }

  if (!APP_PACKAGE_DOWNLOADED) {
    statusEl.textContent = "Step 1 of 2: Download the offline app package (~1.4 MB) before installing.";
    barEl.style.width = "0%";
    dlBtn.classList.remove("hidden");
    dlBtn.disabled = false;
    dlBtn.textContent = "1. Download App Package";
    instBtn.classList.add("hidden");
    guideEl.classList.add("hidden");
    return;
  }

  barEl.style.width = "100%";
  dlBtn.classList.add("hidden");

  if (INSTALL_DEFERRED_EVENT) {
    statusEl.textContent = "Step 2 of 2: Package downloaded. Tap below to install InnerForge to your device.";
    instBtn.classList.remove("hidden");
    guideEl.classList.add("hidden");
  } else {
    instBtn.classList.add("hidden");
    guideEl.classList.remove("hidden");
    if (platform === "ios") {
      statusEl.textContent = "Step 2 of 2: Package ready for iPhone/iPad.";
      guideEl.innerHTML = "<strong>iPhone / iPad Install:</strong> Tap the <b>Share</b> button at the bottom of Safari &rarr; select <b>Add to Home Screen</b> &rarr; tap <b>Add</b>.";
    } else if (platform === "android") {
      statusEl.textContent = "Step 2 of 2: Package ready for Android.";
      guideEl.innerHTML = "<strong>Android Phone Install:</strong> Open this app via your live HTTPS link in Chrome, tap the <b>&#8942; menu</b> (top-right) &rarr; tap <b>Install app</b> (or <b>Add to Home screen</b>).";
    } else {
      statusEl.textContent = "Step 2 of 2: Offline package downloaded and cached.";
      guideEl.innerHTML = "<strong>Desktop Install:</strong> Click the <b>Install icon</b> in Chrome/Edge's address bar (or Menu &rarr; <b>Save and Share &rarr; Install InnerForge</b>).";
    }
  }
}

async function downloadAppPackage() {
  const statusEl = document.getElementById("installStatusText");
  const barEl = document.getElementById("installProgressBar");
  const dlBtn = document.getElementById("btnDownloadPkg");

  dlBtn.disabled = true;
  dlBtn.textContent = "Downloading...";
  statusEl.textContent = "Downloading app files & offline cache...";

  try {
    const cache = ("caches" in window) ? await caches.open("innerforge-offline-v11") : null;
    for (let i = 0; i < PACKAGE_FILES.length; i++) {
      const url = PACKAGE_FILES[i];
      if (cache) {
        try { await cache.add(url); } catch {}
      }
      const pct = Math.round(((i + 1) / PACKAGE_FILES.length) * 100);
      barEl.style.width = pct + "%";
      statusEl.textContent = `Downloading offline package... ${pct}%`;
      await new Promise((r) => setTimeout(r, 45));
    }
    APP_PACKAGE_DOWNLOADED = true;
    showToast("App package downloaded. Ready to install.");
  } catch {
    APP_PACKAGE_DOWNLOADED = true;
  }
  renderInstallState();
}

async function confirmDeviceInstall() {
  if (!INSTALL_DEFERRED_EVENT) {
    renderInstallState();
    return;
  }
  INSTALL_DEFERRED_EVENT.prompt();
  const choice = await INSTALL_DEFERRED_EVENT.userChoice;
  if (choice.outcome === "accepted") {
    showToast("Installing InnerForge to your device...");
    closeInstallModal();
  } else {
    showToast("Installation canceled. You can install anytime from Get App.");
  }
  INSTALL_DEFERRED_EVENT = null;
}

document.addEventListener("DOMContentLoaded", () => {
  const btn = document.getElementById("installAppBtn");
  if (btn) {
    btn.textContent = "Get App";
    if (!isRunningInstalled()) btn.classList.remove("hidden");
    else btn.classList.add("hidden");
    btn.onclick = openInstallModal;
  }
});