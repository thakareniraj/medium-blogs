# Technical Medium Blogs & Editorial Visual Pipeline

A self-contained workspace for researching, writing, illustrating, auditing, and exporting technical Medium blog posts on AI engineering, LLMs, and system design.

## Repository Structure

```text
medium_blogs/
├── .agents/skills/medium-blog-writer/   # Modular Antigravity skill (voice, visuals, thumbnails, SEO, audit)
├── assets/
│   └── fonts/PatrickHand-Regular.ttf    # Open-license (SIL OFL) handwriting font for diagram callouts
├── tools/
│   ├── footer.md                        # Reusable author bio footer
│   ├── md_to_medium_html.py             # Medium-safe Markdown -> HTML converter (validates TOC & images)
│   └── pngs_to_gif.swift                # macOS Swift script to assemble 24-frame animated GIFs
├── topics_to_post/
│   ├── medium_formatting_guide.txt      # Medium editor formatting cheat sheet
│   ├── topics.txt                       # Topic backlog
│   └── prompt_*.md                      # Topic-specific prompt templates
└── blogs/
    └── <post-slug>/
        ├── post.md                      # Article + clickable TOC + footer + Author notes
        ├── post.html                    # Paste-ready Medium HTML (Author notes stripped)
        ├── make_images.py               # Programmatic SVG-to-PNG / 24-frame GIF generator
        └── images/                      # Final 2x PNGs, GIFs, and editable src/ HTML files
```

## Included Blogs

- **Stateful vs. Stateless AI Agents:** `blogs/stateful-vs-stateless-ai-agents/`
- **AI Evaluation (Precision, Recall, F1 & Beyond):** `blogs/ai-evaluation-precision-recall/`
- **Eliminating LLM Hallucinations:** `blogs/eliminate-llm-hallucinations/`

## Common Workflows

### 1. Convert a Markdown draft to Medium-ready HTML
Medium does not parse raw Markdown directly. Convert any post to HTML, open it in a browser, copy the rendered page, and paste it into Medium's editor:

```bash
python3 tools/md_to_medium_html.py blogs/<post-slug>/post.md blogs/<post-slug>/post.html
```

The converter automatically strips `## Author notes`, checks that all referenced images exist, validates every clickable TOC anchor, and converts fenced code blocks to `<pre><code>`.

### 2. Regenerate Editorial Diagrams & GIFs
Each blog folder contains a self-contained `make_images.py` script that renders 2× retina PNGs (and optional 24-frame animated GIFs via `tools/pngs_to_gif.swift`) using headless Google Chrome:

```bash
python3 blogs/<post-slug>/make_images.py
```

## Author

**Niraj Thakare** — [LinkedIn](https://www.linkedin.com/in/niraj-thakare-953571222/) · [Email](mailto:nirajthakare26@gmail.com)
