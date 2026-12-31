"""Small line symbols used by the gallery. No external icon font."""
from html import escape

SHAPES = {
 'arrow':'<path d="M4 12h16m-7-7 7 7-7 7"/>',
 'next':'<path d="m9 5 7 7-7 7"/>',
 'back':'<path d="M20 12H4m7 7-7-7 7-7"/>',
 'out':'<path d="M6 18 19 5M6 5h13v13"/>',
 'close':'<path d="M5 5 19 19M19 5 5 19"/>',
 'plus':'<path d="M4 12h16M12 4v16"/>',
 'bookmark':'<path d="M6 4a1.5 1.5 0 011.5-1.5h9A1.5 1.5 0 0118 4v17l-6-4-6 4Z"/>',
 'check':'<path d="m4 12 5 5L20 6"/>',
 'download':'<path d="M12 3v12m-5-5 5 5 5-5M3.5 16v3a2 2 0 0 0 2 2h13a2 2 0 0 0 2-2v-3"/>',
 'expand':'<path d="M3 9V4h5m8 0h5v5M3 15v5h5m8 0h5v-5"/>',
 'copy':'<rect x="8" y="8" width="13" height="13" rx="3"/><path d="M15 5a2 2 0 0 0-2-2H5a2 2 0 0 0-2 2v8a2 2 0 0 0 2 2"/>',
 'link':'<path d="m9 15 6-6m-5-2 3-3a5 5 0 0 1 7 7l-3 3M7 10l-3 3a5 5 0 0 0 7 7l3-3"/>',
 'search':'<circle cx="10.5" cy="10.5" r="7"/><path d="m16 16 5 5"/>',
 'book':'<path d="M12 6c-3-2-6-2-10-2v14c4 0 7 0 10 2 3-2 6-2 10-2V4c-4 0-7 0-10 2Zm0 0v14"/>',
 'dawn':'<path d="M3 17h18M6 20h12M7 17a5 5 0 0 1 10 0M12 9V2M9 5l3-3 3 3M5 11 3 9m16 2 2-2"/>',
 'day':'<circle cx="12" cy="12" r="4.6"/><path d="M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5m11 11L19 19M5 19l1.5-1.5m11-11L19 5"/>',
 'dusk':'<path d="M3 17h18M6 20h12M7 17a5 5 0 0 1 10 0M12 9V2M9 6l3 3 3-3M5 11 3 9m16 2 2-2"/>',
 'night':'<path d="M20.7 14.1a9 9 0 1 1-10.8-10.8 8.4 8.4 0 0 0 10.8 10.8Z"/><path d="M17 2v6m-3-3h6"/>',
 'play':'<path d="m7 4 13 8-13 8Z" fill="currentColor" stroke-width="1"/>',
 'spark':'<path d="M12 1C10.5 9 9 10.5 1 12c8 1.5 9.5 3 11 11 1.5-8 3-9.5 11-11-8-1.5-9.5-3-11-11Z" fill="currentColor" stroke="none"/>',
 'eye':'<path d="M2 12q10-15 20 0-10 15-20 0Z"/><circle cx="12" cy="12" r="3.3"/>',
 'github':'<path fill="currentColor" stroke="none" d="M12 1a11.17 11.17 0 0 0-3.51 21.78c.56.1.76-.24.76-.54v-2.11c-3.1.67-3.76-1.31-3.76-1.31-.51-1.3-1.24-1.64-1.24-1.64-1.01-.69.08-.68.08-.68 1.13.09 1.72 1.16 1.72 1.16.99 1.71 2.61 1.22 3.25.93.1-.72.39-1.22.71-1.5-2.48-.28-5.09-1.24-5.09-5.52 0-1.22.43-2.22 1.16-3-.12-.28-.51-1.42.11-2.96 0 0 .95-.31 3.08 1.14a10.8 10.8 0 0 1 5.61 0c2.14-1.45 3.08-1.14 3.08-1.14.62 1.54.23 2.68.11 2.96.73.78 1.16 1.78 1.16 3 0 4.29-2.61 5.24-5.1 5.52.4.35.76 1.03.76 2.08v3.07c0 .3.2.65.77.54A11.17 11.17 0 0 0 12 1Z"/>'
}
def icon(name):
    return f'<svg class="ic i-{escape(name)}" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{SHAPES[name]}</svg>'
