# UI Context

Style: Neubrutalism (colorful, raw, constructed)

## Colors

### Core palette
- Background: #FDF7F0 (warm cream — never pure white)
- Sidebar/Header: #1A3A32 (deep pine teal — rich dark color)
- Card fill: #FFFFFF (pure white cards over warm cream bg)

### Accent palette
- Primary: #EF476F (vibrant coral pink) — primary buttons, active states, key actions
- Secondary: #FFD166 (warm golden yellow) — secondary actions, badges, highlights
- Accent: #06D6A0 (bright teal/mint) — success states, toggle active, indicators
- Info: #118AB2 (deep ocean blue) — info badges, links, secondary highlights

### Text & borders
- Text: #1A1A2E (near-black with navy tint — never pure #000)
- Text secondary: #4A4A5A (medium tone, never grayed out with opacity)
- Borders: #1A1A2E, always solid, never gray
- Error: #E63946 | Warning: #FFB800 | Success: #06D6A0

### Usage rules
- Use **coral (#EF476F)** for the primary call-to-action (Save, Confirm)
- Use **gold (#FFD166)** for highlight/badge elements and secondary buttons
- Use **teal (#06D6A0)** for success states and active indicators
- Use **deep pine (#1A3A32)** for sidebar/dark header areas
- Never use pure black (#000) or pure white (#FFF) — always the navy-tinted or warm variants

## Borders & Shadows

- All interactive elements (buttons, cards, inputs, modals): **3px solid #1A1A2E** border
- No border-radius, or max 4px on large containers only — sharp corners by default
- Offset hard shadow, no blur: `box-shadow: 6px 6px 0px #1A1A2E`
- On hover/active: shift element + reduce shadow to simulate "pressing down"
  - e.g. `transform: translate(2px, 2px); box-shadow: 3px 3px 0px #1A1A2E`
- Sidebar uses no shadow — it's flush against the edge

## Typography

- Bold, high-contrast sans-serif (e.g. Helvetica, Inter Bold, Space Grotesk)
- Headings: extra bold (700-900 weight), large size jumps between levels
- Logo/title: extra bold, all-caps or title case, prominent
- Body text: 500-600 weight minimum — avoid thin/light weights entirely
- No subtle gray text — secondary text uses a darker tone (#4A4A5A), not opacity tricks

## Layout

- **Sidebar + Main** layout for the dashboard: colored sidebar on the left, content on the right
- Visible grid structure — sections clearly blocked off with borders, not whitespace alone
- Flat design — no gradients, no soft shadows, no glassmorphism
- Components should look "raw" and constructed, not polished/floating
- No illustrations — use bold color blocks, icons (text/emoji-based), and typography instead

## Components

- **Sidebar:** solid dark fill (#1A3A32), flush with edge, logo stacked vertically
- **Buttons:** solid fill (coral/gold/teal) + black border + hard shadow; no rounded pill shapes
- **Cards:** white fill, black border, hard shadow (6px offset), sharp corners
- **Inputs/Dropdowns:** white fill, black border, flat background, focus state = thicker border or accent-colored outline (no glow)
- **Badges/tags:** solid color fill, black border, bold text, no rounded-full
- **Section labels:** bold uppercase text, small, with decorative border line

## Motion

- Snappy, minimal transitions (100-150ms)
- Use translate + shadow-shrink for "press" feedback, not opacity fades
- Avoid easing curves that feel soft (no ease-in-out cubic-bezier smoothness) — prefer linear or sharp ease-out

## Don'ts

- No soft drop shadows or blur effects
- No gradients
- No pastel colors
- No rounded-full buttons or avatars (use square/slightly rounded)
- No illustrations or decorative SVG art
- No pure black (#000) or pure white (#FFF)
- No flat boring sections — every block should feel "constructed" with borders and shadows
