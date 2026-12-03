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
- **Title:** Under ~65 characters; front-load the primary search phrase engineers actually type (e.g., `"How vLLM Works: ..."`, `"AI Agents vs. Agentic AI: ..."`).
- **Subtitle:** Concrete reader benefit.
- **First 150 words:** Include the main term and its plain-language definition.
- **5 Medium tags (in Author notes):** Use a **2 Broad + 2 Mid-tier + 1 Niche** mix (avoid wasting slots on ultra-low-follower tags; keep niche terms in the title/headings for Google SEO).
- **Optional Medium Story SEO settings (in Author notes):** Include a recommended SEO Title (<60 chars), Meta Description (<155 chars), and clean URL slug.
