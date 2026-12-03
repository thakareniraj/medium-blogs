#!/usr/bin/env python3
"""Convert a blog .md (article part only) into clean HTML for pasting into Medium.

Usage: python3 md_to_medium_html.py blogs/post.md blogs/post.html
Open the .html in a browser, select all, copy, paste into Medium's editor.
Headings become real headings, '---' / '· · ·' lines become Medium dividers.
Everything from '## Author notes' onward is left out.
"""
import html
import re
import sys


def inline(text):
    text = html.escape(text, quote=False)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<!\*)\*(?!\s)(.+?)(?<!\s)\*(?!\*)", r"<em>\1</em>", text)
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', text)
    return text


def slug(text):
    """GitHub-style heading slug: lowercase, drop punctuation, spaces to hyphens."""
    text = re.sub(r"[`*_]", "", text).lower()
    text = re.sub(r"[^a-z0-9 \-]", "", text)
    return text.strip().replace(" ", "-")


def check_anchors(md):
    """Fail loudly if any [text](#anchor) link has no matching heading."""
    seen, ids = {}, set()
    for m in re.finditer(r"^#{2,3}\s+(.*)$", md, re.M):
        s = slug(m.group(1))
        n = seen.get(s, 0)
        seen[s] = n + 1
        ids.add(s if n == 0 else f"{s}-{n}")
    bad = [a for a in re.findall(r"\]\(#([^)]+)\)", md) if a not in ids]
    if bad:
        sys.exit("Broken TOC links (no matching heading): " + ", ".join(bad))


def check_images(md, base_dir):
    """Fail loudly if an image file referenced in the post doesn't exist."""
    import os
    missing = [r for r in re.findall(r"!\[[^\]]*\]\(([^)]+)\)", md)
               if not os.path.exists(os.path.join(base_dir, r))]
    if missing:
        sys.exit("Missing image files: " + ", ".join(missing))


def convert(md):
    md = md.split("## Author notes")[0]
    check_anchors(md)
    seen = {}
    out, para, items, list_tag = [], [], [], None
    in_code, code_lines = False, []

    def flush_para():
        if para:
            out.append("<p>" + inline(" ".join(para)) + "</p>")
            para.clear()

    def flush_list():
        nonlocal list_tag
        if items:
            out.append(f"<{list_tag}>" + "".join(f"<li>{inline(i)}</li>" for i in items) + f"</{list_tag}>")
            items.clear()
        list_tag = None

    for raw in md.splitlines():
        line = raw.strip()
        if line.startswith("```"):
            flush_para(); flush_list()
            if in_code:
                out.append("<pre><code>" + html.escape("\n".join(code_lines)) + "</code></pre>")
                code_lines.clear()
                in_code = False
            else:
                in_code = True
            continue
        if in_code:
            code_lines.append(raw)
            continue
        if not line:
            flush_para(); flush_list(); continue
        if line in ("---", "· · ·"):
            flush_para(); flush_list(); out.append("<hr>"); continue
        m = re.match(r"^(#{1,3})\s+(.*)$", line)
        if m:
            flush_para(); flush_list()
            level = len(m.group(1))
            sid = slug(m.group(2))
            n = seen.get(sid, 0)
            seen[sid] = n + 1
            if n:
                sid = f"{sid}-{n}"
            out.append(f'<h{level} id="{sid}">{inline(m.group(2))}</h{level}>')
            continue
        m = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)$", line)
        if m:
            flush_para(); flush_list()
            out.append(f'<p><img src="{m.group(2)}" alt="{html.escape(m.group(1))}"></p>')
            continue
        if line.startswith(">"):
            flush_para(); flush_list()
            out.append("<blockquote>" + inline(line.lstrip("> ").strip()) + "</blockquote>")
            continue
        m = re.match(r"^(?:[-*]|\d+\.)\s+(.*)$", line)
        if m:
            flush_para()
            tag = "ol" if re.match(r"^\d+\.", line) else "ul"
            if list_tag and list_tag != tag:
                flush_list()
            list_tag = tag
            items.append(m.group(1))
            continue
        flush_list()
        para.append(line)
    flush_para(); flush_list()
    while out and out[-1] == "<hr>":
        out.pop()
    return "\n".join(out)


if __name__ == "__main__":
    src, dst = sys.argv[1], sys.argv[2]
    import os
    text = open(src, encoding="utf-8").read()
    check_images(text.split("## Author notes")[0], os.path.dirname(os.path.abspath(src)))
    body = convert(text)
    page = ('<!DOCTYPE html><html><head><meta charset="utf-8"><title>Medium paste</title>'
            '<style>body{max-width:700px;margin:40px auto;font-family:Georgia,serif;line-height:1.6}'
            'img{max-width:100%}</style></head><body>\n' + body + "\n</body></html>")
    open(dst, "w", encoding="utf-8").write(page)
    print("wrote", dst)
