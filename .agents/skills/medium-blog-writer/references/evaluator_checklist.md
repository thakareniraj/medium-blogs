# Evaluator Pass & Final Self-Check

After drafting and generating visuals, switch roles: act as a skeptical editor trying to spot AI-written prose and sloppy diagrams. Fix everything flagged before returning the draft.

## Text Audit
1. Check for banned words/clichés (`references/voice_and_honesty.md`), theatrical scenario openers ("Picture this", "Imagine a...", "Envision..."), em-dash overload, and awkward in-body meta-disclaimers ("This is a hypothetical illustration...").
2. Check for repeated signpost phrases, monotonous boilerplate headings (`"Before we start"`, `"X in layman's terms"`), overly long openers or analogies, identical bold-lead-in lists across sections, "Not X, it's Y" (>1), rule-of-three habits, tidy morals, and self-praise.
3. Verify every claim/number is attributed to the right primary source and no statistics or personal stories were invented.
4. Check for human elements: honest opinions, trade-offs/uncertainty, and confirm there are **no** `[Author's note: ...]` or experience placeholders left in the body.
5. Check Medium safety: no tables, no raw HTML, no Mermaid, no `\$` escapes, word count in target range, `tools/footer.md` included verbatim.

## Image Audit
1. Visually inspect every rendered PNG (and key GIF frames) against the self-check in `references/diagrams_and_gifs.md` and `references/thumbnail_cover.md`.
2. Confirm background is warm cream (`#F2ECDF`), NOT black or transparent (check that all SVG attributes like `filter="url(#n)"` and `seed="7"` are quoted).
3. Confirm minimum font size (`22px` tags, `26px+` body, `56–64px` title), zero clipped/overlapping text, plain-language main text (jargon in tags only), ONE accent + ONE highlight color, <=4 hand-drawn touches, and ZERO grids, corner coordinates, drop shadows, gradients, or monospace chips.
4. Confirm every image has a crisp one-line caption directly below it in the article body AND a matching entry in the **Image captions & descriptions** section at the end of `post.md`, sample numbers are marked "illustrative" in captions, no watermark text appears inside images, and all images are original.

## Final Reporting
- Be honest: state that the audit is a judgment call (an LLM cannot run a real AI-detector or plagiarism checker) and remind the author to run Copyscape/Grammarly and read aloud once before publishing.
- Output a short summary: **what was flagged**, **what was fixed**, and **what remains for the author** (upload images with captions, verify links in Medium draft, confirm tag follower counts).
- Explicitly confirm compliance with `topics_to_post/medium_formatting_guide.txt`.
