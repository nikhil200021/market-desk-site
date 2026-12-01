# Design: The Market Desk by Nick

Replaced on 1 Dec 2026 at Nick's request (updated the same day: open layout with translucent tiles; every report opening built from its own content: a navy-tinted Sentinel-2 2016 satellite view of the place it covers, its chart values as glowing columns, its headline figure huge and faint, and a ticker of its figures) ("premium luxury, navy blue, blue and black gradient fade, motion, every part of the info a card that scrolls past, report first, form as an interrupt"). This brief is pinned by Nick and overrides earlier directions.

## World
- Ground: a fixed sky, navy (#0A1738) fading to black (#03050B), with three slowly drifting blue glows (#2F63F0, #2149B8, #173A9A) and a fine grain overlay.
- Layout: no boxes. Sections sit open on the sky, heading on the left, content on the right, divided by faint hairlines. Information lives in small translucent glass tiles (gradient rgba(130,160,255,.13) to rgba(8,16,40,.18), 1px ice border, 20px radius) that float slowly and tilt toward the pointer.
- Text: #EEF2FC, secondary #B4C0DC, tertiary #8492B5. Accent: ice blue #B9CEFF; buttons: blue gradient #4D7DF6 to #2D5BD8, pill shaped.
- City accents: Dubai #8DB6FF, Abu Dhabi #7FDCCB (chip dots only). Chart colours are the editions' own (gold, teal, grey, copper), which read on the dark ground.

## Type
- Cormorant Garamond (display, headings, figures; italic for straps and units), matching Nick's Instagram carousels.
- Inter (text, labels, forms).

## Flow (every report page, home included)
1. Hero card: city and date chips, headline, strap, Nick's read with a drop cap, byline, and a market line that draws itself.
2. The numbers: KPI tiles that count up.
3. Main chart: bars grow in.
4. Interrupt: "The full report continues." form card with a 3D report cover and an animated light border. Netlify form `report-request`.
5. Locked section: detail charts and "What I am watching next", blurred until the visitor leaves details (remembered in the browser), then the PDF downloads.
6. Previous / next report.
Home adds: the other city's latest report, launches carousel, about Nick, recent reports.

## Motion
Cards rise, sharpen and fade in once as they enter; as a card passes the top it softens and settles back. Header turns to glass on scroll; a thin reading-progress line runs under it. Everything is static under reduced motion.

## Copy
No buy, buyer, purchase, money, cash or cheapest in site copy; no em dashes.
