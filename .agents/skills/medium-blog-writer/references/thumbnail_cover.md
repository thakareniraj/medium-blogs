# Scroll-Stopping Medium Thumbnail (Hand-Made Editorial Style)

Use this specification for **every blog cover / thumbnail image** (separate from in-article technical diagrams, which follow `diagrams_and_gifs.md`).

## Role
Act as a senior editorial designer creating ONE original, high-click-through thumbnail image for a Medium article. It must look human-designed, not AI-generated, and contain zero copyrighted material.

## Required Inputs (Ask the author for any that are missing; never assume)
- `ARTICLE_TITLE`: exact title
- `HOOK_PHRASE`: 2–4 words, the provocative core of the title (e.g. `"YOUR LLM IS LYING"`)
- `MYTH_OR_CLAIM` *(optional)*: a common belief the article challenges (e.g. `"100% ACCURATE"`)
- `BADGE_TEXT` *(optional)*: 3–5 words (e.g. `"5 LAYERS THAT STOP IT"`)
- `ACCENT_COLOR`: one hex color (e.g. `#E5391F`)
- `AUTHOR_HANDLE` *(optional)*: name or `"none"`
- `OUTPUT_SIZES`: `1400x788` (main 16:9), `1080x1080` (feed square crop), optional `1200x630` (social share card)

## Research-Based Rules
1. **Size:** `1400x788` (16:9), exported as PNG at **2× resolution (`2800x1576`)**, under 25 MB. Also check/export `1080x1080` feed crop when needed.
2. **Center safe zone:** Medium crops thumbnails into a small square in feeds, so keep every important element inside the **middle 60%** of the canvas.
3. **Word limit:** At most **4 big words** (hook phrase) plus **ONE small supporting line**. More than 4–5 words becomes unreadable at feed size.
4. **Contrast:** Dark ink on light paper (or the reverse) plus **ONE accent color**. Never more than 2 colors plus a neutral.
5. **One focal point:** No infographics, no flow diagrams, no lists, no tiny text.
6. **Mobile test:** Mentally (or visually) shrink the rendered PNG to ~160px wide. The hook must still be readable in one second — if not, simplify.

## Style Recipe (Follow Closely)
- **Background:** Warm paper (`#F2ECDF`) with subtle film grain (SVG `feTurbulence`, ~9% opacity). Flat color — no gradients, no glow, no glossy 3D, no stock photos, no generic robot or brain icons, no faces.
- **Typography:** `Inter` (SIL OFL, free to use), weight `900`, `letter-spacing: -0.045em`, `line-height: 0.92`, ~`178px` for the hook lines. Center the hook and rotate about `-2deg` so it feels hand-placed.
- **Accent:** Color **ONLY** the single most provocative word (e.g. `"LYING"`).
- **Hand-drawn feel:** Draw underlines and strike-throughs as slightly uneven SVG bezier brush strokes (`stroke-linecap="round"`, 2 overlapping strokes of different thickness). Never use perfectly straight lines.
- **Hook device:** Above the headline, place `MYTH_OR_CLAIM` in quotes, grey (`#6B6358`), weight `800`, ~`30px`, crossed out with a thick accent-colored hand-drawn strike-through.
- **Below the headline:** A small italic supporting line (e.g. `"to you."`) plus a dark pill badge with `BADGE_TEXT` in letter-spaced uppercase.
- **Banned:** Ghost labels, grid backgrounds, corner coordinates, neon glows, emoji, gradients, drop shadows, more than 3 text sizes.

## Copyright & Safety
- Draw everything from scratch (HTML/CSS/inline SVG).
- Use only open-license fonts (`Inter`, or other SIL OFL fonts).
- No logos, brand marks, characters, stock images, or real people.

## How to Build
1. Create one self-contained HTML file (saved in `blogs/<slug>/images/src/cover.html`) with absolute-positioned `div`s and inline SVG brush strokes + `feTurbulence` paper grain.
2. **CRITICAL SVG RULE:** Always put quotes around every SVG attribute value (e.g., `filter="url(#n)"`, `seed="7"`). Unquoted values make the filter fail and render the image black.
3. Render with Playwright Chromium (`device_scale_factor=2`) or headless Chrome (`--headless=new --force-device-scale-factor=2 --window-size=1400,788 --screenshot=...`) to output `blogs/<slug>/images/cover.png` (`2800x1576`).
4. Visually inspect the rendered PNG (confirm warm cream `#F2ECDF` background, not black/transparent, and check legibility at ~160px feed width) and regenerate if anything looks off.
