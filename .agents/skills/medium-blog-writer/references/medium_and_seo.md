# Medium Formatting, HTML Conversion & SEO

## Medium-Safe Markdown Rules
Always comply with `topics_to_post/medium_formatting_guide.txt`.
- **Allowed:** `#`/`##`/`###` headings, bullets, numbered lists, **bold**, *italics*, inline code, fenced code blocks, block quotes (`>`), `---` dividers, images on their own line with an italic caption directly below.
- **Not allowed:** Markdown tables, raw HTML, LaTeX, task-list checkboxes, Mermaid blocks, deeper headings (`####`), or escaped dollar signs (`\$50` renders literally in Medium — write `$50`).

## HTML Conversion & TOC Verification
Medium does not parse raw Markdown. After finalizing `blogs/<slug>/post.md`, run:
```bash
python3 tools/md_to_medium_html.py blogs/<slug>/post.md blogs/<slug>/post.html
```
- The converter strips `## Author notes`, verifies all image paths exist, checks that every TOC `(#anchor)` matches a heading `id`, and converts fenced code blocks to `<pre><code>`.
- Author notes must remind the author that in-page TOC links are untested inside Medium until pasted into a draft (Medium may strip heading `id`s; if so, remove the hyperlinks and keep a plain list).
- Copy `tools/footer.md` verbatim after the closing section (separated by `---`, before `## Author notes`). Keep LinkedIn and `mailto:` links intact.

## Code Snippets
- Keep snippets short (<30 lines), use environment variables (never hardcoded secrets), use placeholder model names/endpoints, and label clearly as runnable or "illustrative — check your provider's docs".

## SEO & Medium Distribution
For full title, subtitle, and tag generation/auditing, follow **`references/titles_and_tags.md`**:
- **Title:** Under ~60 characters, strongest words first, honest (no `"eliminate"`, `"guaranteed"`, `"zero"`, `"secret"`, `"you won't believe"`), no ALL CAPS, no emoji, max one `?` or `:`, echoes thumbnail text when present.
- **Subtitle:** One sentence, 12–20 words, adds new info (benefit, method, or audience) without repeating the title.
- **First 150 words:** Include the main term and its plain-language definition.
- **5 Medium tags (in Author notes):** Use **1 Broad + 2 Mid-level + 2 Specific** real Medium tags (remind the author to verify current follower counts).
- **Optional Medium Story SEO settings (in Author notes):** Recommended SEO Title (<60 chars), Meta Description (<155 chars), and clean URL slug.
