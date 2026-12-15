# Readable Static Explainer Images & Optional GIFs (Hand-Made Editorial Style)

Use this specification for **every in-article static explainer PNG** (for cover/thumbnail images, follow `references/thumbnail_cover.md`).

## Role
Act as a senior editorial designer building ONE static PNG per concept for a mixed audience (beginners to engineers). It must look human-designed, not AI-generated, must NOT look like a corporate template or infographic poster, and must contain nothing copyrighted.

## Required Inputs (Ask the author for anything missing; never assume)
- `TOPIC`: e.g. the 5 layers that stop an LLM from making things up
- `ITEMS`: 3–5 steps or points. For each: plain-language name (**max 5 words**), one plain sentence (**max 9 words**), optional expert tag (**1–3 words**)
- `MYTH` *(optional)*: a common wrong belief + `TRUTH`: one short sentence
- `KEY_PHRASE`: the single phrase to highlight with a marker
- `TITLE`: **max 6 words**, with **ONE word** in the accent color
- `TAKEAWAY`: one italic closing line (**max 10 words**)
- `ACCENT_COLOR`: one hex color + `HIGHLIGHT_COLOR`: one hex color
- `AUTHOR_HANDLE` *(optional)*: name or `"none"`
- `SIZE`: **`1400x788`** (same as the thumbnail). Never change it unless the author says so.

## Layout (Landscape `1400x788`)
- **Left panel (~380px wide):** Title, hand-drawn uneven underline, tilted `MYTH` box (`-1.6deg`), and italic takeaway line.
- **Right area (~880px wide):** `ITEMS` stacked vertically, one per row (~`140px` per row). Each row = numbered circle (`68px`) + plain name (`36px`, weight `900`) + optional expert tag pill (`22px`) on the same line, and the plain sentence (`27px`) underneath.
- **Organic offset:** Shift each row `4–10px` left or right so the column is not a rigid sterile grid.
- **No shrinking for 6+ items:** If there are 6 or more items, split into **two images** instead of shrinking fonts.
- Other layouts (before/after, two columns) are allowed, as long as every readability and style rule below still holds.

## Readability Rules
- Medium displays images at ~`700px` wide, so **minimum font size is `26px`** (expert tags may be `22px`). Titles: **`56–64px`**.
- **Max 5 words** per item name and **max 9 words** per plain sentence. Zero jargon in main text — technical terms go in the small tag only.
- Dark ink on cream paper; grey only for tags. Never rely on color alone to carry meaning.
- Fill the canvas cleanly; no half-empty boxes with tiny text.
- **Mobile test:** Check at 50% scale — titles and item names must remain effortlessly readable.

## Style (Anti-AI, Anti-Template)
- **Palette:** Paper `#F2ECDF`, Card `#FBF8F1`, Ink `#14110F`, **ONE accent color**, **ONE highlight color**. Flat fills only — zero gradients, glows, drop shadows, glossy, or 3D effects.
- **Paper grain:** Subtle paper texture via inline SVG `<feTurbulence>` filter (~`9%` opacity).
- **Font:** **`Inter`** (SIL OFL) only, weights `900 / 800 / 700 / 600`.
- **Hand-made touches (use 3–4 max):** uneven bezier underline under the title, strike-through on the myth text, marker highlight behind `KEY_PHRASE`, hand-drawn circle around a key number, or a tilted bordered box. All strokes slightly uneven with `stroke-linecap="round"`.
- **STRICTLY BANNED:** Grid backgrounds, tech tags (`// STACK`), corner coordinates, ghost labels, five different pastel colors, identical cards in a perfect grid, drop shadows, gradients, emoji, robot/brain icons, stock images, logos, people, and monospace chips.

## Build Method
1. Build one self-contained HTML file (saved in `blogs/<slug>/images/src/`) with absolute-positioned `div`s and inline SVG at `1400x788`.
2. **CRITICAL SVG RULE:** Always put quotes around **every** SVG attribute value (e.g., `filter="url(#n)"`, `seed="7"`). Unquoted attribute values cause the SVG filter to fail and render the image black.
3. Render with **Playwright Chromium** (`device_scale_factor=2`, screenshot the main `1400x788` element) — or headless Google Chrome (`--force-device-scale-factor=2 --window-size=1400,788`) if Playwright is unavailable — to save a crisp **`2800x1576` PNG** under 25 MB.
4. **Optional animated GIFs:** When motion explains a mechanism better than a static image, use the same `#F2ECDF` warm-paper + `Inter` + zero-grid editorial palette at 24 smooth frames (`0.20s`/frame) assembled via `tools/pngs_to_gif.swift`, and remove temporary `frames/` afterward.

## Mandatory Self-Check (Inspect Every Rendered PNG Before Delivering)
- [ ] Background is warm cream (`#F2ECDF`), not black or transparent
- [ ] Nothing overflows or is clipped; zero overlapping text
- [ ] Smallest text is `22px` (tags) and everything else is `26px` or larger
- [ ] Main text is plain-language; jargon appears only in small tags
- [ ] Only ONE accent color and ONE highlight color (plus cream/ink/grey)
- [ ] At most 4 hand-drawn touches; strokes look slightly uneven with round caps
- [ ] Zero grids, corner coordinates, drop shadows, gradients, monospace chips, or copyrighted elements

Fix any failure before delivering.

## Required Outputs (Article Body + Author Notes)
- In the article body: place every image on its own line with a **one-line italic caption** directly underneath (`*Caption...*`).
- At the end of `post.md` (inside `## Author notes`): include a dedicated **Image captions & descriptions** section listing each image's filename (`explainer_1400x788.png` etc.), **Alt text** (1–2 sentences describing what the image shows), and **Caption** (one line for Medium).
