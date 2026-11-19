# Niftyfi.sh Design Spec

Zac's personal design system: a dark, compact, glanceable style of floating rounded blocks.
It started in a sim racing overlay and applies to any UI: dashboards, Home Assistant, web apps, widgets.
Give this file to Claude at the start of a design job so the result matches the set.

Colours are hex, with opacity given separately where it matters. Sizes are pixels at the size the UI is actually shown.

---

## How to work with me

- Mock up visual changes (fonts, colours, sizes, layout) in a preview first. Don't build until I've confirmed.
- Previews: one HTML file I open in my own browser. Keep editing that file, and tell me the path if you create a new one.
- Explain what a command or script does before you run it. Read-only looking around is fine if you say what it is.
- When I ask for a change, make it. Don't offer it back to me as an option.
- Don't change settings in other apps or systems unless I ask. Back things up first.

---

## Principles

1. **Float, don't fill.** No big solid backgrounds. Each group of information is its own rounded block, slightly see-through (85%), sitting on whatever is behind it.
2. **Nothing moves.** Fixed slots and fixed widths. Missing data leaves its slot empty; neighbours never shift. If something must grow, it grows away from its anchor edge.
3. **Label above value.** Small grey label on top, larger value underneath, both centred. Leave units out unless essential; if one is needed, make it small (e.g. "57" with a small "%").
4. **Colour means something.** Each semantic colour has one job. Everything decorative stays neutral slate and grey.
5. **Readable at a glance.** Big enough to read in a split second from a distance. Prefer fewer, larger items to many small ones.
6. **Show only what applies.** Hide or blank things that don't apply right now, but keep their space so the layout doesn't jump.
7. **Stable ordering.** Paired or related items keep a fixed order, and it matches physical reality where there is one (left control on the left).
8. **Crisp.** Design at the size it will be shown and snap edges to whole pixels.

---

## Colour

Dark only so far. There is no light theme.

### Surfaces
| Token | Hex | Opacity | Use |
|---|---|---|---|
| panel | `#0F1318` | 85% | Every block and panel (dark slate) |
| highlight | `#28384A` | 94% | The "you / selected / current" row or item |
| divider | `#2A313A` | 100% | Lines between cells and sections |
| neutral-tab | `#3A424D` | 100% | Neutral markers and tabs |
| transparent | `#000000` | 0% | Always transparent *black*. Transparent white causes pale halos on anti-aliased edges |

### Text
| Token | Hex | Use |
|---|---|---|
| text | `#E6E8EB` | Main values |
| text-2 | `#D5D9DE` | Names, headings |
| text-3 | `#9AA3AD` | Secondary values |
| label | `#8A939E` | Block labels |
| muted | `#7C8591` | Inactive or background items |
| ink | `#15181C` | Text on light or coloured fills |
| white | `#FFFFFF` | The single most important name or item (e.g. "you") |

### Accents
| Token | Hex | Use |
|---|---|---|
| amber | `#F5B83D` | The one accent. "Just changed" highlight, as a fill at 22% opacity |
| light-slate | `#8FA4BF` | "This is you / yours" marker, control hints |

### Semantic (one meaning each)
| Token | Hex | Meaning |
|---|---|---|
| green | `#3DDC84` | Good, gaining, best, ahead |
| red | `#FF6B5E` | Bad, losing, behind |
| blue | `#4DB2FF` | Informational, cold or wet |
| purple | `#C77DFF` | Overall best / record |
| yellow | `#FFE04C` | Active right now (solid fill with ink text) |
| warn-orange | `#FF8C00` | Warning, approaching a limit |
| alert-red | `#CC3333` | Limit reached, critical (as a fill at 85%) |

Warning and alert fills use the same 85% opacity as panels.

### Tinted pills
A category or status pill uses its colour at full strength for the text, on a background of the same colour at 20% opacity.
Example set: `#2F9BFF` · `#3DDC84` · `#F5D547` · `#FF9F1C` · `#FF5A4E` · `#B066FF`.

### CSS starting point
```css
:root {
  --panel: rgb(15 19 24 / 0.85);
  --highlight: rgb(40 56 74 / 0.94);
  --divider: #2A313A;
  --neutral-tab: #3A424D;
  --text: #E6E8EB; --text-2: #D5D9DE; --text-3: #9AA3AD;
  --label: #8A939E; --muted: #7C8591; --ink: #15181C;
  --amber: #F5B83D; --light-slate: #8FA4BF;
  --green: #3DDC84; --red: #FF6B5E; --blue: #4DB2FF; --purple: #C77DFF;
  --yellow: #FFE04C; --warn: #FF8C00; --alert: rgb(204 51 51 / 0.85);
}
```

---

## Typography

- Family: **Chakra Petch** (Google Fonts, OFL). Squared, technical, dashboard feel. Weights used: Regular, Medium, SemiBold, Bold.
- Rejected: Arame Mono, Segoe UI and other plain system sans fonts ("not dashboardy").

| Role | Size | Weight | Colour |
|---|---|---|---|
| Heading / feature text | 16.8px (step down to 14.7 / 12.6 when long) | Medium, capitals, slightly spaced | text-2 |
| Value | 17.5px | SemiBold | text |
| Body / list text | 14.7px | Regular; SemiBold for emphasis | varies |
| Label | 11.9px | Medium | label |
| Detail | 11.9px | Regular; SemiBold for pills | varies |
| Status tag (e.g. OUT, LIVE) | 10.5px | Bold, capitals | semantic colour |

- Labels at about 11px in Regular look crunchy. Use Medium and about 12px minimum.
- Scale the whole set up together for viewing distance (e.g. a wall tablet across the room). Keep the ratios.

### Numbers
- Use fixed-width digits for anything that changes (`font-variant-numeric: tabular-nums` on the web), so values don't jiggle.
- Punctuation (`:` `.` space) can be narrower; keep `/` and `~` full width.
- Negative numbers use the true minus `−` (U+2212), never a hyphen: in Chakra Petch it's the same width and height as `+`, so `+6.3` and `−1.3` line up.
- Spaces around `/` in the top bar: `12 / 30`, `P5 / 18`. `~` means estimated: `12 / ~30`. Incidents stay tight: `4/17`.

---

## Size and spacing

Reference build: a 717 × 385px overlay read at a glance on a large monitor.

| Element | Value |
|---|---|
| Gap between stacked rows of blocks | 4px |
| Gap between blocks side by side | 6px |
| Block height (label + value) | 41px |
| Block inner padding | 3px |
| Block corner radius | 7px |
| Label box | 14px tall, 3px from block top |
| Value box | 21px tall, 17px from block top |
| Cell divider | 1px wide (2px if the UI might be scaled down), inset 8px top and bottom |
| Large panel | 8px radius, 8px padding top and bottom |
| List row | 28px tall, 4px side margin |
| Highlighted row | 5px radius |
| Edge tab | 24 × 24px, flush to the panel's left edge, rounded on the right side only (4px) |
| Pill | about 3–5px radius |

Tight and dense: small gaps, generous text. Lines thinner than 2px can vanish when a UI is scaled down.

---

## Components

### Block
A rounded panel with cells side by side. Each cell has a label on top and a value below, centred, at a fixed width, with thin dividers between cells.

### List with a highlighted row
- Rows at a fixed height. The "you / current" row gets the highlight fill and white text.
- A pinned top row (e.g. the leader or a summary) sits above a divider and keeps its space even when empty.
- Colour carries status: muted for inactive, semantic colours for ahead/behind/best.

### Edge tab
A small square tab flush to the left edge of a panel, carrying a number or category colour. Neutral grey by default, light slate for "you".

### Slots
- A fixed number of equal-width slots, showing only the items that apply right now.
- Order is fixed and meaningful (matches physical layout or pairs).
- Marker for "controlled by left / right": the label turns light slate, and a 2px track runs along the bottom of the slot with the controlling side's half lit (left half = left, right half = right). The faint half is light slate at 25%, amber at 35% on a just-changed slot. It stays inside the slot's highlight area and clear of text and dividers. Rejected: arrows in the label (took label space, labels clipped), separate L/R tag boxes, changing colours per mode, side rails, corner brackets, and word-sized pills (long labels barely move).
- Slot highlights (just changed, active) fill the whole slot top to bottom between the dividers. On the first and last slot they run out to the block's edge with the block's corner radius, so no strip of the block shows around them.
- Dividers are an exact 2px (never left to rounding, which mixes 1px and 2px lines).
- Marks never overlap text, dividers or the edge of a highlight. Shorten a label rather than crowd it (e.g. "Valve", not "R Valve").
- Just changed: amber fill at 22% for 4 seconds. Pull the item into view if it was hidden.
- Active right now: solid yellow fill with ink text.

### Label pill (status on a label)
To show a mode is on (e.g. "auto"), put the label itself on a small text-3 pill with ink text, rather than adding a separate tag.

### Sector strip
- A row of equal segments across the top of a block, above its labels. The block grows taller for it, and its neighbours line up with the block's bottom.
- Uses the standard racing colours, even where they differ from the semantic table: purple for beating every other car in your class this session (a first time with nobody to beat is green), green for your best, yellow for slower than your best.
- The sector you're in is light slate at 55%, and the ones still to come are neutral-tab at 60%.
- A finished lap stays up for 4 seconds before the strip resets.
- Sectors with pit road or missed frames in them get no colour.

### Warning block
- Normal until 75% of a limit.
- 75% and up: 3px outline in warn-orange, blending to red at 100%.
- A new event: 3 second fill flash in the current warning colour.
- Grows away from its anchor edge to fit long text.
- Rejected: fills that fade in from 50% or 0%, and panel-to-red fades.

### Alert block
The whole block background turns alert-red (85%) when something is critical (e.g. running out).

### Pop-out
A full-height panel that slides out from the right edge when there is something urgent to show, and slides away after.

---

## Motion and timing

| Behaviour | Timing |
|---|---|
| Pop-out slide | 250ms, ease-out |
| Text fade in/out | 250ms |
| "Just changed" highlight | 4s |
| Warning flash | 3s |
| Brief "active" hold (so flickers are visible) | 300ms |

- Swap content in place instead of closing and reopening.
- Show patterns and detail only once something has fully opened.
- Trends: sample slowly (about every 400ms) and ignore tiny changes, so arrows don't flicker.
- Hide the whole UI when it has nothing relevant to show.
