function getPartSvgDataUri(label, material = "") {
  const txt = `${label} ${material}`.toLowerCase();
  let art = "";

  if (/display|oled|lcd|screen|glass|crystal|diffuser|dome|dial/.test(txt)) {
    art = `
      <rect x="28" y="18" width="104" height="64" rx="8" fill="#181818" stroke="#F59E0B" stroke-width="2.5"/>
      <rect x="35" y="25" width="90" height="50" rx="4" fill="#1F2937" stroke="#FBBF24" stroke-width="1" stroke-dasharray="4 3"/>
      <line x1="42" y1="68" x2="72" y2="32" stroke="#F59E0B" stroke-width="1.5" opacity="0.7"/>
      <line x1="56" y1="68" x2="86" y2="32" stroke="#F59E0B" stroke-width="1" opacity="0.45"/>
      <circle cx="80" cy="50" r="8" fill="none" stroke="#E5E5E5" stroke-width="1.5"/>`;
  } else if (/battery|cell|lithium|power bank/.test(txt)) {
    art = `
      <rect x="30" y="24" width="94" height="52" rx="6" fill="#1A1A1A" stroke="#F59E0B" stroke-width="2.5"/>
      <rect x="124" y="38" width="10" height="24" rx="2" fill="#F59E0B"/>
      <rect x="38" y="32" width="22" height="36" rx="2" fill="#F59E0B" opacity="0.85"/>
      <rect x="65" y="32" width="22" height="36" rx="2" fill="#F59E0B" opacity="0.55"/>
      <polygon points="103,33 93,52 102,52 98,67 112,47 103,47" fill="#FFF"/>`;
  } else if (/pcb|board|chip|cpu|soc|processor|memory|ram|storage|sensor|controller|bms|inverter|regulator/.test(txt)) {
    art = `
      <rect x="46" y="20" width="68" height="60" rx="5" fill="#162019" stroke="#F59E0B" stroke-width="2.5"/>
      <rect x="62" y="34" width="36" height="32" rx="3" fill="#111" stroke="#FBBF24" stroke-width="1.8"/>
      <path d="M32 30 H46 M32 43 H46 M32 56 H46 M32 69 H46 M114 30 H128 M114 43 H128 M114 56 H128 M114 69 H128" stroke="#F59E0B" stroke-width="2"/>
      <circle cx="80" cy="50" r="5" fill="#F59E0B"/>`;
  } else if (/lens|optical|camera|projector|light source|led|lamp/.test(txt)) {
    art = `
      <circle cx="80" cy="50" r="32" fill="#161616" stroke="#F59E0B" stroke-width="2.5"/>
      <circle cx="80" cy="50" r="22" fill="#1E293B" stroke="#FBBF24" stroke-width="1.5"/>
      <circle cx="80" cy="50" r="11" fill="#0A0A0A" stroke="#E5E5E5" stroke-width="1.5"/>
      <circle cx="74" cy="44" r="3" fill="#FFF" opacity="0.85"/>`;
  } else if (/engine|piston|crank|cylinder|valve/.test(txt)) {
    art = `
      <rect x="52" y="16" width="56" height="30" rx="4" fill="#222" stroke="#F59E0B" stroke-width="2.5"/>
      <line x1="52" y1="24" x2="108" y2="24" stroke="#FBBF24" stroke-width="1.5"/>
      <line x1="52" y1="31" x2="108" y2="31" stroke="#FBBF24" stroke-width="1.5"/>
      <line x1="80" y1="46" x2="80" y2="72" stroke="#E5E5E5" stroke-width="6" stroke-linecap="round"/>
      <circle cx="80" cy="76" r="10" fill="#181818" stroke="#F59E0B" stroke-width="2.5"/>`;
  } else if (/brake|rotor|tire|tyre|wheel|drum/.test(txt)) {
    art = `
      <circle cx="80" cy="50" r="33" fill="#181818" stroke="#F59E0B" stroke-width="3"/>
      <circle cx="80" cy="50" r="23" fill="none" stroke="#A3A3A3" stroke-width="1.5" stroke-dasharray="5 4"/>
      <circle cx="80" cy="50" r="10" fill="#111" stroke="#F59E0B" stroke-width="2"/>
      <rect x="102" y="34" width="18" height="32" rx="4" fill="#F59E0B" opacity="0.85"/>`;
  } else if (/cool|fan|heat|coil|condenser|evaporator|radiator|compressor|heater|kettle/.test(txt)) {
    art = `
      <rect x="28" y="22" width="104" height="56" rx="6" fill="#161616" stroke="#F59E0B" stroke-width="2"/>
      <path d="M40 34 H120 M40 45 H120 M40 56 H120 M40 67 H120" stroke="#FBBF24" stroke-width="2.2" stroke-linecap="round"/>
      <circle cx="80" cy="50" r="14" fill="#0A0A0A" stroke="#E5E5E5" stroke-width="2"/>
      <circle cx="80" cy="50" r="4" fill="#F59E0B"/>`;
  } else if (/motor|stator|alternator|driver|speaker|magnet|audio|mic/.test(txt)) {
    art = `
      <circle cx="80" cy="50" r="31" fill="#181818" stroke="#F59E0B" stroke-width="2.5"/>
      <circle cx="80" cy="50" r="18" fill="#111" stroke="#FBBF24" stroke-width="2" stroke-dasharray="6 3"/>
      <circle cx="80" cy="50" r="7" fill="#F59E0B"/>
      <path d="M118 36 Q128 50 118 64 M126 28 Q140 50 126 72" fill="none" stroke="#E5E5E5" stroke-width="2" stroke-linecap="round"/>`;
  } else if (/antenna|wifi|wireless|radio|cable|port|base|connector|busbar/.test(txt)) {
    art = `
      <rect x="34" y="56" width="92" height="22" rx="4" fill="#1A1A1A" stroke="#F59E0B" stroke-width="2.5"/>
      <line x1="56" y1="56" x2="56" y2="22" stroke="#E5E5E5" stroke-width="3" stroke-linecap="round"/>
      <line x1="104" y1="56" x2="104" y2="22" stroke="#E5E5E5" stroke-width="3" stroke-linecap="round"/>
      <path d="M46 28 Q56 16 66 28 M94 28 Q104 16 114 28" fill="none" stroke="#F59E0B" stroke-width="2"/>`;
  } else if (/keycap|switch|plate|movement|gear|escapement|shutter|scroll/.test(txt)) {
    art = `
      <rect x="44" y="22" width="72" height="44" rx="7" fill="#1E1E1E" stroke="#F59E0B" stroke-width="2.5"/>
      <rect x="54" y="30" width="52" height="26" rx="4" fill="#121212" stroke="#737373" stroke-width="1.5"/>
      <path d="M68 66 L92 72 L68 78 L92 84" fill="none" stroke="#F59E0B" stroke-width="2.2" stroke-linecap="round"/>`;
  } else {
    // Structural Frame / Chassis / Casing / Housing
    art = `
      <polygon points="32,30 80,14 128,30 128,70 80,86 32,70" fill="#181818" stroke="#F59E0B" stroke-width="2.5"/>
      <polyline points="32,30 80,46 128,30" fill="none" stroke="#FBBF24" stroke-width="1.8"/>
      <line x1="80" y1="46" x2="80" y2="86" stroke="#FBBF24" stroke-width="1.8"/>`;
  }

  const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 160 100">
    <defs>
      <pattern id="g" width="16" height="16" patternUnits="userSpaceOnUse">
        <path d="M16 0H0V16" fill="none" stroke="#222222" stroke-width="0.8"/>
      </pattern>
    </defs>
    <rect width="160" height="100" rx="8" fill="#0F0F0F"/>
    <rect width="160" height="100" rx="8" fill="url(#g)"/>
    ${art}
  </svg>`;
  return "data:image/svg+xml;utf8," + encodeURIComponent(svg);
}