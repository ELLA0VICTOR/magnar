// Icons: Lucide's (ISC licence), put in by build.mjs, and a few drawn here for things Lucide does not have. All on the same 24 by 24 square with the same line.
const OWN = {
  staff: '<path d="M3.5 20.5 20.5 3.5"/><path d="m6.5 14.5 3 3"/><path d="m14.5 6.500 3 3"/>',
  sticks: '<path d="M4 20 15.500 4"/><path d="M20 20 8.500 4"/><path d="m5.800 14.600 2.900 2.100"/><path d="m18.200 14.600-2.900 2.100"/>',
  rings: '<circle cx="8" cy="8.500" r="4.500"/><circle cx="16" cy="8.500" r="4.500"/><circle cx="12" cy="15.500" r="4.500"/>',
  weights: '<path d="M5 8c0-2.700 14-2.700 14 0v8c0 2.700-14 2.700-14 0z"/><path d="M5 8c0 2.700 14 2.700 14 0"/><path d="M9.500 10v8"/><path d="M14.500 10v8"/>',
  vest: '<path d="M8.500 3 5 5v16h14V5l-3.500-2L12 7z"/><path d="M5 12h14"/><path d="M5 16.500h14"/><path d="M12 7v14"/>',
  mail: '<path d="M8.500 3 4 5v16h16V5l-4.500-2L12 7z"/><path d="M8 11h.01M12 11h.01M16 11h.01M8 14.500h.01M12 14.500h.01M16 14.500h.01M8 18h.01M12 18h.01M16 18h.01"/>',
  bracers: '<path d="M8 3h8l1.500 18h-11z"/><path d="M7.600 8h8.800"/><path d="M7.200 12.500h9.600"/><path d="M6.900 17h10.200"/>',
  shins: '<path d="M8 3h7l1 11.500 4 3.500v3H8z"/><path d="M8 7.500h7.300"/><path d="M8 12h7.700"/>',
  jar: '<path d="M6.500 9h11v10a2 2 0 0 1-2 2h-7a2 2 0 0 1-2-2z"/><path d="M5.500 4h13v5h-13z"/><path d="M10 15h4"/>',
  charm: '<circle cx="12" cy="11" r="5.500"/><circle cx="12" cy="11" r="1.500"/><path d="M12 2v3.500"/><path d="M12 16.500V22"/><path d="M9.500 19v2.500"/><path d="M14.500 19v2.500"/>',
  mask: '<path d="M4 8c3 1 5-1 8-1s5 2 8 1v4c0 5-4 8-8 8s-8-3-8-8z"/><path d="M9 13h6"/><path d="M10 16h4"/>',
  'arrow-down': '<path d="M12 5v14"/><path d="m19 12-7 7-7-7"/>',
  jade: '<circle cx="12" cy="12" r="6.500" stroke-width="6"/>' };
export function icon(n) { const s = OWN[n] || globalThis.MAGNAR_DATA?.icons?.[n] || ''; return `<svg class="i" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${s}</svg>`; }
