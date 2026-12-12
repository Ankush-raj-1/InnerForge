const ICONS = {
  brand: `<svg class="brand-emblem" viewBox="0 0 64 32" fill="none" xmlns="http://www.w3.org/2000/svg">
    <path d="M32 28L24 18L14 23L18 14L4 12L17 7L24 12L28 4L32 9L36 4L40 12L47 7L60 12L46 14L50 23L40 18L32 28Z" fill="#E5A00D"/>
  </svg>`,
  brain: `<svg class="side-svg" viewBox="0 0 64 64" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
    <path d="M24 14a8 8 0 0 0-8 8c-4 1-6 5-6 9a8 8 0 0 0 4 7 8 8 0 0 0 8 10h6V14h-4z"/>
    <path d="M40 14a8 8 0 0 1 8 8c4 1 6 5 6 9a8 8 0 0 1-4 7 8 8 0 0 1-8 10h-6V14h4z"/>
    <path d="M22 26c3 0 5 2 5 5M42 26c-3 0-5 2-5 5M20 38c3 0 5-2 6-4M44 38c-3 0-5-2-6-4"/>
  </svg>`,
  mechanical: `<svg class="side-svg" viewBox="0 0 64 64" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
    <circle cx="26" cy="26" r="9"/><circle cx="26" cy="26" r="3"/>
    <path d="M26 11v4M26 37v4M11 26h4M37 26h4M15.4 15.4l2.8 2.8M33.8 33.8l2.8 2.8M36.6 15.4l-2.8 2.8M18.2 33.8l-2.8 2.8"/>
    <circle cx="44" cy="44" r="7"/><circle cx="44" cy="44" r="2"/>
    <path d="M44 33v3M44 52v3M33 44h3M52 44h3"/>
  </svg>`,
  electrical: `<svg class="side-svg" viewBox="0 0 64 64" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
    <polygon points="34 10 18 35 30 35 28 54 46 28 33 28 34 10"/>
    <circle cx="12" cy="18" r="2.5"/><path d="M14.5 18H22"/>
    <circle cx="52" cy="46" r="2.5"/><path d="M42 46H49.5"/>
  </svg>`,
  circuit: `<svg class="side-svg" viewBox="0 0 64 64" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
    <rect x="20" y="20" width="24" height="24" rx="3"/>
    <rect x="27" y="27" width="10" height="10" rx="1"/>
    <path d="M26 10v10M38 10v10M26 44v10M38 44v10M10 26h10M10 38h10M44 26h10M44 38h10"/>
  </svg>`,
  components: `<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="7" y="7" width="10" height="10" rx="1"/><path d="M9 3v4M15 3v4M9 17v4M15 17v4M3 9h4M3 15h4M17 9h4M17 15h4"/></svg>`,
  manufacturing: `<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.6 1.6 0 0 0 .3 1.8l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.6 1.6 0 0 0-1.8-.3 1.6 1.6 0 0 0-1 1.5V21a2 2 0 1 1-4 0v-.1a1.6 1.6 0 0 0-1-1.5 1.6 1.6 0 0 0-1.8.3l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1a1.6 1.6 0 0 0 .3-1.8 1.6 1.6 0 0 0-1.5-1H3a2 2 0 1 1 0-4h.1a1.6 1.6 0 0 0 1.5-1 1.6 1.6 0 0 0-.3-1.8l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1a1.6 1.6 0 0 0 1.8.3h.1a1.6 1.6 0 0 0 1-1.5V3a2 2 0 1 1 4 0v.1a1.6 1.6 0 0 0 1 1.5 1.6 1.6 0 0 0 1.8-.3l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1a1.6 1.6 0 0 0-.3 1.8v.1a1.6 1.6 0 0 0 1.5 1H21a2 2 0 1 1 0 4h-.1a1.6 1.6 0 0 0-1.5 1Z"/></svg>`,
  alignment: `<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polygon points="12 2 2 7 12 12 22 7 12 2"/><polyline points="2 12 12 17 22 12"/><polyline points="2 17 12 22 22 17"/></svg>`,
  back: `<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M19 12H5M12 19l-7-7 7-7"/></svg>`,
  shield: `<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>`,
  arrow: `<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M5 12h14M13 5l7 7-7 7"/></svg>`
};

function getCategoryIcon(cat = "") {
  const c = cat.toLowerCase();
  if (c.includes("car") || c.includes("auto")) return `<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M5 17h14M3 13l2-5h14l2 5v4H3v-4z"/><circle cx="7.5" cy="17.5" r="1.5"/><circle cx="16.5" cy="17.5" r="1.5"/></svg>`;
  if (c.includes("bike")) return `<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="5.5" cy="17.5" r="3.5"/><circle cx="18.5" cy="17.5" r="3.5"/><path d="M15 6h3l2 5-5 6H9l2-7h4z"/></svg>`;
  if (c.includes("military") || c.includes("aviation")) return `<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 2L4 19l8-4 8 4L12 2z"/></svg>`;
  if (c.includes("engine") || c.includes("mechanical")) return ICONS.manufacturing;
  if (c.includes("audio")) return `<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 18v-6a9 9 0 0 1 18 0v6"/><path d="M21 19a2 2 0 0 1-2 2h-1a2 2 0 0 1-2-2v-3a2 2 0 0 1 2-2h3zM3 19a2 2 0 0 0 2 2h1a2 2 0 0 0 2-2v-3a2 2 0 0 0-2-2H3z"/></svg>`;
  return ICONS.components;
}