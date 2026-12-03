# Editorial Diagrams, Covers & Animated GIFs

## Count, Mix & Sizing
- Include **3 to 6 in-article visuals** (~1 per 400–500 words; never add decorative filler).
- Cover / thumbnail image (separate from the 3–6 in-article count): **always follow `references/thumbnail_cover.md`** (scroll-stopping hand-made editorial style, `1400×788` at 2× PNG = `2800×1576`, warm `#F2ECDF` paper + grain, max 4 big words, NO mini-diagrams or grid backgrounds).
- In-article static diagrams: **16:9 (`1600×900` at 2× PNG)**.
- Animated GIFs (when motion explains better than a static chart): **16:9 (`1280×720`, 24 eased frames at `0.20s`/frame)** assembled via `tools/pngs_to_gif.swift`.
- Mix from: Architecture diagram, Flow/Decision ladder (with centered `YES`/`NO` pills), Worked-example or animated GIF, and Comparison visual (since Medium has no tables).
- **Mandatory image captions & descriptions:** Always place an italic one-sentence caption directly below every image in the article body (`*Caption...*`) AND include a dedicated **Image captions & descriptions** section at the end of `post.md` (inside `## Author notes`) listing every image's filename, exact caption, and plain-English description/alt text so it is easy to paste into Medium when uploading images.
- Never print watermarks like "copyright-free original SVG" inside an image.

## Method & Reliability
- Prefer programmatic SVG rendered via headless Chrome (`blogs/<slug>/make_images.py`), keeping editable HTML/SVG sources in `blogs/<slug>/images/src/`.
- When batch-rendering GIF frames in Python, cap `ThreadPoolExecutor(max_workers=3)` and include 1 retry per Chrome call to prevent macOS headless Chrome `SIGABRT` flakes. Remove temporary `frames/` folders after assembling final GIFs.

## Themed Drafting-Sheet Visual Standard
Avoid AI-slop aesthetics (no neon glows, cyberpunk dark grids, 3D robots/brains, purple-blue gradients, or glossy glassmorphism).

Use this warm, ByteByteGo/Stripe editorial standard:
- **Themed drafting-sheet background:**
  - Warm paper base (`#FAF7F2`) with ultra-soft radial corner washes (e.g., teal `#2A9D8F` at `7.5%` top-right, amber `#D99B26` at `8%` bottom-left).
  - Subtle topic-matched structural grid (`128×128` hairline `#E4DDD0` with `#CFC6B6` corner ticks) layered over a fine `32×32` dot grid (`#DDD6C7`).
  - Outer hairline drafting frame (`#DFD7C8`) with corner L-brackets (`#BFB5A4`), faint top-corner technical stamps relevant to the topic, and an optional `-90°` rotated outer-margin ruler (`x=12`, `8.5px` monospace `#B8AEA0`) so it never touches foreground cards.
  - On covers only, optional low-opacity (`6%` fill / `22%` dashed stroke) thematic silhouette tiles in quiet zones.
- **Cards & depth:** Crisp `#FFFFFF` or softly tinted rounded cards with solid offset shadow (`+6px, +6px`, `#E5DFD3`) and dark slate ink borders (`#1E293B`, `2px–2.5px`).
- **Palette:**
  - Ink `#1E293B`, Muted `#64748B`
  - Teal: `#E6F4F1` fill / `#2A9D8F` border / `#135D54` text
  - Coral: `#FDECE8` fill / `#E06D53` border / `#8F3420` text
  - Amber: `#FEF5E1` fill / `#D99B26` border / `#855A0A` text
  - Optional Indigo (4th series only): `#EDE9FE` fill / `#6366F1` border / `#3730A3` text
  - Neutral Slate: `#EEF2F6` fill / `#94A3B8` border / `#475569` text
- **Typography (3-font pairing):**
  - `Avenir Next` / `Helvetica Neue` for headings, card headers, and labels.
  - `Menlo` / `Monaco` for code, IDs, flags, and metrics.
  - `Patrick Hand` (SIL OFL) loaded via absolute `file:///Users/suraj/Projects/medium_blogs/assets/fonts/PatrickHand-Regular.ttf` **only** for short margin callouts (never every label).
- **Zero-collision routing & inspection:** Route all arrows through dedicated corridors so no arrow crosses text or cards. Visually inspect every rendered PNG and representative GIF frames before finishing; fix and regenerate any overlap, clipped label, or awkward word wrap.

## Author Notes Image Log
For every image (in order of appearance), record in `## Author notes`:
- Position, Purpose, Prompt/SVG spec, Caption (marked "illustrative" for sample values), Alt text, and Origin/license.
