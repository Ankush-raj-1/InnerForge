function getManufacturingPhoto(stepText = "") {
  const t = stepText.toLowerCase();
  if (/cnc|machin|mill|bor|hon|cut|grind/.test(t)) return "/assets/images/mfg_cnc.jpg";
  if (/mold|mould|inject|extrud|thermoform|vulcaniz|autoclave|fiber/.test(t)) return "/assets/images/mfg_molding.jpg";
  if (/cast|forg|stamp|bend|weld|braz|draw/.test(t)) return "/assets/images/mfg_casting.jpg";
  if (/smt|pcb|solder|semiconductor|wafer|chip|firmware|board|circuit/.test(t)) return "/assets/images/mfg_smt.jpg";
  if (/laminat|glass|polish|coat|optical|panel|display|cleanroom|litho/.test(t)) return "/assets/images/mfg_optics.jpg";
  if (/test|calibrat|inspect|qa|dyno|check|balanc|leak|safety|trial/.test(t)) return "/assets/images/mfg_testing.jpg";
  return "/assets/images/mfg_assembly.jpg";
}

function getManufacturingVisual(stepText = "") {
  const t = stepText.toLowerCase();
  let art = "";
  let tag = "ASSEMBLY";

  if (/cnc|machin|mill|bor|hon|cut|grind/.test(t)) {
    tag = "CNC MACHINING";
    art = `<rect x="24" y="64" width="112" height="16" rx="2" fill="#23262F" stroke="#E5A00D" stroke-width="2"/><rect x="44" y="48" width="72" height="16" fill="#181A20" stroke="#A1A1AA" stroke-width="1.5"/><rect x="74" y="14" width="12" height="24" fill="#E5A00D"/><polygon points="76,38 84,38 80,48" fill="#FFF"/>`;
  } else if (/mold|mould|inject|extrud|thermoform|vulcaniz/.test(t)) {
    tag = "MOLDING";
    art = `<rect x="26" y="20" width="46" height="60" rx="4" fill="#1B1E26" stroke="#E5A00D" stroke-width="2"/><rect x="88" y="20" width="46" height="60" rx="4" fill="#1B1E26" stroke="#E5A00D" stroke-width="2"/><rect x="72" y="34" width="16" height="32" fill="#E5A00D" opacity="0.85"/>`;
  } else if (/cast|forg|stamp|bend|weld|braz|draw/.test(t)) {
    tag = "METAL FORMING";
    art = `<path d="M36 74 L48 36 H112 L124 74 Z" fill="#1C1F26" stroke="#E5A00D" stroke-width="2.2"/><circle cx="80" cy="58" r="7" fill="#E5A00D"/>`;
  } else if (/smt|pcb|solder|semiconductor|wafer|chip|firmware|board|circuit/.test(t)) {
    tag = "ELECTRONICS / SMT";
    art = `<rect x="28" y="24" width="104" height="52" rx="4" fill="#141F18" stroke="#E5A00D" stroke-width="2"/><rect x="62" y="36" width="36" height="28" rx="2" fill="#0D0F12" stroke="#FBBF24" stroke-width="1.8"/>`;
  } else if (/laminat|glass|polish|coat|optical|panel|display|cleanroom/.test(t)) {
    tag = "OPTICS / LAMINATION";
    art = `<polygon points="30,36 80,22 130,36 80,50" fill="#1E293B" stroke="#E5A00D" stroke-width="2"/><polygon points="30,54 80,40 130,54 80,68" fill="#161B26" stroke="#FBBF24" stroke-width="1.5"/>`;
  } else if (/test|calibrat|inspect|qa|dyno|check|balanc|leak|safety/.test(t)) {
    tag = "TESTING & QA";
    art = `<rect x="30" y="18" width="100" height="64" rx="6" fill="#151820" stroke="#E5A00D" stroke-width="2"/><polyline points="42,56 58,56 66,34 78,66 88,46 98,56 118,56" fill="none" stroke="#22C55E" stroke-width="2.5"/>`;
  } else {
    art = `<rect x="30" y="28" width="40" height="44" rx="4" fill="#1A1D24" stroke="#E5A00D" stroke-width="2"/><rect x="90" y="28" width="40" height="44" rx="4" fill="#1A1D24" stroke="#FBBF24" stroke-width="2"/><path d="M70 50 H90" stroke="#FFF" stroke-width="2.5"/>`;
  }

  const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 160 100">
    <rect width="160" height="100" rx="6" fill="#0D0F13"/>
    ${art}
    <text x="80" y="94" fill="#8A8F9E" font-size="8" font-family="Segoe UI, sans-serif" font-weight="700" text-anchor="middle" letter-spacing="1">${tag}</text>
  </svg>`;
  return "data:image/svg+xml;utf8," + encodeURIComponent(svg);
}