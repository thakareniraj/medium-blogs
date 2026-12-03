#!/usr/bin/env python3
"""Editorial Drafting-Sheet Visuals for the Eliminate LLM Hallucinations blog.
Outputs 3 retina 2x PNGs + 1 smooth 24-frame GIF into:
  /Users/suraj/Projects/medium_blogs/blogs/eliminate-llm-hallucinations/images/
"""
from concurrent.futures import ThreadPoolExecutor
import html
import os
import shutil
import subprocess
import sys
import tempfile

BASE = "/Users/suraj/Projects/medium_blogs/blogs/eliminate-llm-hallucinations"
OUT = os.path.join(BASE, "images")
SRC = os.path.join(OUT, "src")
FRAMES = os.path.join(OUT, "frames")
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
SWIFT_GIF = "/Users/suraj/Projects/medium_blogs/tools/pngs_to_gif.swift"
FONT_URL = "file:///Users/suraj/Projects/medium_blogs/assets/fonts/PatrickHand-Regular.ttf"

PAPER = "#FAF7F2"
DOT = "#DDD6C7"
SHADOW = "#E5DFD3"
WHITE = "#FFFFFF"
INK = "#1E293B"
MUTED = "#64748B"

TEAL_BG = "#E6F4F1"
TEAL_BD = "#2A9D8F"
TEAL_TX = "#135D54"

CORAL_BG = "#FDECE8"
CORAL_BD = "#E06D53"
CORAL_TX = "#8F3420"

AMBER_BG = "#FEF5E1"
AMBER_BD = "#D99B26"
AMBER_TX = "#855A0A"

INDIGO_BG = "#EDE9FE"
INDIGO_BD = "#6366F1"
INDIGO_TX = "#3730A3"

SLATE_BG = "#EEF2F6"
SLATE_BD = "#94A3B8"
SLATE_TX = "#475569"


def ease(t):
    return t * t * (3.0 - 2.0 * t)


class Canvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.parts = []
        self.defs = [
            f'<pattern id="dotgrid" width="32" height="32" patternUnits="userSpaceOnUse">'
            f'<circle cx="16" cy="16" r="1.15" fill="{DOT}"/></pattern>',
            f'<pattern id="pagegrid" width="128" height="128" patternUnits="userSpaceOnUse">'
            f'<rect width="128" height="128" fill="none" stroke="#E4DDD0" stroke-width="0.9"/>'
            f'<path d="M 124 0 L 128 0 L 128 4 M 0 124 L 0 128 L 4 128" fill="none" stroke="#CFC6B6" stroke-width="1.2"/>'
            f'</pattern>',
            '<radialGradient id="wash-teal" cx="88%" cy="14%" r="48%">'
            '<stop offset="0%" stop-color="#2A9D8F" stop-opacity="0.075"/>'
            '<stop offset="100%" stop-color="#2A9D8F" stop-opacity="0"/>'
            '</radialGradient>',
            '<radialGradient id="wash-amber" cx="12%" cy="88%" r="48%">'
            '<stop offset="0%" stop-color="#D99B26" stop-opacity="0.08"/>'
            '<stop offset="100%" stop-color="#D99B26" stop-opacity="0"/>'
            '</radialGradient>',
        ]
        for name, col in [
            ("ink", INK), ("teal", TEAL_BD), ("coral", CORAL_BD),
            ("amber", AMBER_BD), ("indigo", INDIGO_BD), ("muted", MUTED), ("slate", SLATE_BD),
        ]:
            self.defs.append(
                f'<marker id="arr-{name}" viewBox="0 0 12 12" refX="10" refY="6" '
                f'markerWidth="7.5" markerHeight="7.5" orient="auto-start-reverse">'
                f'<path d="M 1 1.5 L 10.5 6 L 1 10.5 z" fill="{col}"/></marker>'
            )

    def add(self, s):
        self.parts.append(s)

    def card(self, x, y, w, h, fill=WHITE, stroke=INK, sw=2.2, r=16, shadow=True, dash=None):
        if shadow:
            self.add(
                f'<rect x="{x+6:.1f}" y="{y+6:.1f}" width="{w:.1f}" height="{h:.1f}" '
                f'rx="{r}" fill="{SHADOW}"/>'
            )
        da = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{da}/>'
        )

    def top_strip(self, x, y, w, h, title, fill=SLATE_BG, stroke=INK, tc=INK, r=16, dots=False):
        self.add(
            f'<path d="M {x} {y+r} Q {x} {y} {x+r} {y} L {x+w-r} {y} Q {x+w} {y} {x+w} {y+r} '
            f'L {x+w} {y+h} L {x} {y+h} Z" fill="{fill}"/>'
        )
        self.add(f'<line x1="{x}" y1="{y+h}" x2="{x+w}" y2="{y+h}" stroke="{stroke}" stroke-width="1.6"/>')
        if dots:
            for i, c in enumerate([CORAL_BD, AMBER_BD, TEAL_BD]):
                self.add(f'<circle cx="{x+22+i*16}" cy="{y+h/2:.1f}" r="5" fill="{c}"/>')
        self.text(x + w / 2, y + h * 0.65, title, size=14, weight="800", fill=tc, ls=1.0)

    def pill(self, cx, cy, label, fill=TEAL_BG, stroke=TEAL_BD, tc=TEAL_TX, size=14, mono=False, h=30, px=14):
        font = "mono" if mono else "sans"
        factor = 0.62 if mono else 0.56
        w = max(len(label) * size * factor + px * 2, 52)
        x, y = cx - w / 2, cy - h / 2
        self.add(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h}" rx="{h/2:.1f}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="1.8"/>'
        )
        self.text(cx, cy + size * 0.35, label, size=size, fill=tc, weight="700", font=font)
        return w

    def text(self, x, y, s, size=18, anchor="middle", fill=INK, weight="500", font="sans", lh=1.34, ls=0):
        ls_a = f' letter-spacing="{ls}"' if ls else ""
        lines = s if isinstance(s, list) else [s]
        tsp = []
        for i, line in enumerate(lines):
            dy = 0 if i == 0 else size * lh
            tsp.append(f'<tspan x="{x}" dy="{dy:.1f}">{html.escape(line)}</tspan>')
        self.add(
            f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
            f'text-anchor="{anchor}" fill="{fill}" class="{font}"{ls_a}>'
            + "".join(tsp) + "</text>"
        )

    def title(self, main, sub, y1=54, y2=86):
        self.text(self.w / 2, y1, main, size=33, weight="800", fill=INK)
        self.text(self.w / 2, y2, sub, size=17, weight="500", fill=MUTED)

    def arrow(self, x1, y1, x2, y2, color=INK, sw=2.4, marker="arr-ink", dash=None):
        da = f' stroke-dasharray="{dash}"' if dash else ""
        mk = f' marker-end="url(#{marker})"' if marker else ""
        self.add(
            f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'stroke="{color}" stroke-width="{sw}" stroke-linecap="round"{da}{mk}/>'
        )

    def path(self, d, color=INK, sw=2.4, marker="arr-ink", dash=None):
        da = f' stroke-dasharray="{dash}"' if dash else ""
        mk = f' marker-end="url(#{marker})"' if marker else ""
        self.add(
            f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}" '
            f'stroke-linecap="round" stroke-linejoin="round"{da}{mk}/>'
        )

    def packet(self, cx, cy, label, fill=TEAL_BD, r=14):
        self.add(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r+6}" fill="{fill}" fill-opacity="0.22"/>')
        self.add(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="{fill}" stroke="{INK}" stroke-width="2.0"/>')
        self.text(cx, cy + 4.5, label, size=11, weight="800", fill=WHITE, font="mono")

    def step_bar(self, steps, active_idx, y=652):
        total_w = 1140
        sx = (self.w - total_w) / 2
        sw = total_w / len(steps)
        self.card(sx, y, total_w, 44, fill=WHITE, stroke=INK, sw=1.8, r=12, shadow=False)
        for i, lbl in enumerate(steps):
            bx = sx + i * sw
            is_act = i == active_idx
            if is_act:
                self.add(
                    f'<rect x="{bx+5:.1f}" y="{y+5}" width="{sw-10:.1f}" height="34" rx="8" fill="{INK}"/>'
                )
            self.text(
                bx + sw / 2, y + 27, f"{i+1}. {lbl}",
                size=14, weight=("700" if is_act else "600"),
                fill=(WHITE if is_act else MUTED),
            )

    def _bg_decor(self):
        w, h = self.w, self.h
        out = [
            f'<rect width="{w}" height="{h}" fill="{PAPER}"/>',
            f'<rect width="{w}" height="{h}" fill="url(#wash-teal)"/>',
            f'<rect width="{w}" height="{h}" fill="url(#wash-amber)"/>',
            f'<rect width="{w}" height="{h}" fill="url(#pagegrid)"/>',
            f'<rect width="{w}" height="{h}" fill="url(#dotgrid)"/>',
            f'<rect x="18" y="18" width="{w-36}" height="{h-36}" rx="12" fill="none" stroke="#DFD7C8" stroke-width="1.2"/>',
            f'<path d="M 18 42 L 18 18 L 42 18 M {w-42} 18 L {w-18} 18 L {w-18} 42 '
            f'M 18 {h-42} L 18 {h-18} L 42 {h-18} M {w-42} {h-18} L {w-18} {h-18} L {w-18} {h-42}" '
            f'fill="none" stroke="#BFB5A4" stroke-width="2.0" stroke-linecap="round"/>',
            f'<text x="34" y="36" font-size="10.5" fill="#B5AA98" class="mono" letter-spacing="1.1">GROUNDING // TRUTH_STACK</text>',
            f'<text x="{w-34}" y="36" font-size="10.5" fill="#B5AA98" text-anchor="end" class="mono" letter-spacing="1.1">RAG · CITATIONS · ABSTENTION · EVALS</text>',
        ]
        for idx, ay in enumerate(range(128, h - 60, 128)):
            lbl = f"L-{idx:02d}"
            out.append(f'<line x1="18" y1="{ay}" x2="25" y2="{ay}" stroke="#C8BFAE" stroke-width="1.2"/>')
            out.append(
                f'<text x="12" y="{ay}" font-size="8.5" fill="#B8AEA0" text-anchor="middle" '
                f'class="mono" transform="rotate(-90 12 {ay})">{lbl}</text>'
            )
        return "\n".join(out)

    def render_html(self, html_path):
        svg = (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
            f'viewBox="0 0 {self.w} {self.h}">'
            f'<defs>{"".join(self.defs)}</defs>'
            + self._bg_decor()
            + "\n".join(self.parts)
            + "</svg>"
        )
        page = (
            "<!DOCTYPE html><html><head><meta charset='utf-8'><style>"
            f"@font-face{{font-family:'PH';src:url('{FONT_URL}');}}"
            f"html,body{{margin:0;padding:0;background:{PAPER};overflow:hidden}}"
            ".sans{font-family:'Avenir Next','Helvetica Neue',sans-serif;}"
            ".mono{font-family:'Menlo','Monaco',monospace;}"
            ".hand{font-family:'PH',cursive,sans-serif;}"
            "</style></head><body>" + svg + "</body></html>"
        )
        with open(html_path, "w", encoding="utf-8") as f:
            f.write(page)


def chrome_shot(html_path, png_path, w, h, scale=2):
    for attempt in range(2):
        udir = tempfile.mkdtemp(prefix="agy_hall_")
        try:
            subprocess.run(
                [
                    CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                    f"--user-data-dir={udir}",
                    f"--force-device-scale-factor={scale}",
                    f"--window-size={w},{h}",
                    "--virtual-time-budget=3000",
                    f"--screenshot={png_path}",
                    "file://" + html_path,
                ],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            return
        except subprocess.CalledProcessError:
            if attempt == 1:
                raise
        finally:
            shutil.rmtree(udir, ignore_errors=True)


def build_png(name, draw_fn, w=1600, h=900):
    os.makedirs(SRC, exist_ok=True)
    C = Canvas(w, h)
    draw_fn(C)
    hp = os.path.join(SRC, name + ".html")
    pp = os.path.join(OUT, name + ".png")
    C.render_html(hp)
    chrome_shot(hp, pp, w, h, scale=2)
    print("wrote", pp)


def build_gif(name, n_frames, delay, draw_fn, w=1280, h=720):
    os.makedirs(SRC, exist_ok=True)
    fdir = os.path.join(FRAMES, name)
    os.makedirs(fdir, exist_ok=True)
    jobs = []
    for f in range(n_frames):
        C = Canvas(w, h)
        draw_fn(C, f, n_frames)
        hp = os.path.join(fdir, f"frame_{f:02d}.html")
        pp = os.path.join(fdir, f"frame_{f:02d}.png")
        C.render_html(hp)
        jobs.append((hp, pp))
    with ThreadPoolExecutor(max_workers=3) as ex:
        list(ex.map(lambda j: chrome_shot(j[0], j[1], w, h, scale=1), jobs))
    out_gif = os.path.join(OUT, name + ".gif")
    subprocess.run(["swift", SWIFT_GIF, out_gif, str(delay)] + [j[1] for j in jobs],
                   check=True, stdout=subprocess.DEVNULL)
    print("wrote", out_gif)


# =========================================================================
# 1. COVER IMAGE (1600 x 800)
# =========================================================================
def draw_cover(C):
    for tx, ty, tw, th, lbl, col in [
        (532, 86, 92, 54, "QUOTE", TEAL_BD),
        (556, 646, 92, 54, "VERIFY", AMBER_BD),
    ]:
        C.add(
            f'<rect x="{tx}" y="{ty}" width="{tw}" height="{th}" rx="10" '
            f'fill="{col}" fill-opacity="0.06" stroke="{col}" stroke-opacity="0.22" '
            f'stroke-width="1.4" stroke-dasharray="5 4"/>'
        )
        C.add(
            f'<text x="{tx+tw/2:.1f}" y="{ty+th/2+4:.1f}" font-size="13" font-weight="700" '
            f'text-anchor="middle" fill="{col}" fill-opacity="0.28" class="mono">{lbl}</text>'
        )

    # Left Hero
    C.pill(216, 142, "PRODUCTION LLM ENGINEERING", fill=CORAL_BG, stroke=CORAL_BD, tc=CORAL_TX, size=13.5, h=34)
    C.text(72, 236, "Eliminating", size=58, weight="800", anchor="start", fill=INK)
    C.text(72, 306, "LLM", size=58, weight="800", anchor="start", fill=INK)
    C.text(72, 376, "Hallucinations", size=58, weight="800", anchor="start", fill=TEAL_BD)
    C.text(74, 434, "Why 0% is a myth — and the 5 real", size=23.5, weight="500", anchor="start", fill=MUTED)
    C.text(74, 468, "layers that cut fabrication near zero", size=23.5, weight="500", anchor="start", fill=MUTED)

    C.pill(144, 554, "RAG + Recall", fill=TEAL_BG, stroke=TEAL_BD, tc=TEAL_TX, size=14.5, h=34)
    C.pill(294, 554, "Citations", fill=AMBER_BG, stroke=AMBER_BD, tc=AMBER_TX, size=14.5, h=34)
    C.pill(446, 554, "Grounding", fill=INDIGO_BG, stroke=INDIGO_BD, tc=INDIGO_TX, size=14.5, h=34)

    C.text(74, 650, "Fix the pipeline, not just the system prompt.", size=21, anchor="start", fill=MUTED, font="hand")

    # Right Window: 5 Stacked Defense Layers
    C.card(668, 76, 872, 648, fill=WHITE, stroke=INK, sw=2.4, r=18)
    C.top_strip(668, 76, 872, 46, "FIVE LAYERS THAT PUSH HALLUCINATIONS NEAR ZERO",
                fill=SLATE_BG, stroke=INK, tc=INK, r=18, dots=True)

    stack = [
        ("01", "High-Recall RAG", "Fetch verified source chunks at query time", TEAL_BG, TEAL_BD, TEAL_TX),
        ("02", "Quote-First Citations", "Extract verbatim proof before writing the reply", AMBER_BG, AMBER_BD, AMBER_TX),
        ("03", "Explicit Abstention", "Reward 'I don't know' when context is missing", CORAL_BG, CORAL_BD, CORAL_TX),
        ("04", "Grounding Guardrail", "Verify every claim against retrieved docs", INDIGO_BG, INDIGO_BD, INDIGO_TX),
        ("05", "Faithfulness Evals", "Catch regressions on a 30–50 case test set", SLATE_BG, SLATE_BD, SLATE_TX),
    ]
    for i, (num, title, desc, bg, bd, tc) in enumerate(stack):
        sy = 148 + i * 102
        C.card(710, sy, 788, 82, fill=bg, stroke=bd, sw=2.1, r=14, shadow=False)
        C.card(728, sy + 16, 54, 50, fill=WHITE, stroke=bd, sw=1.8, r=10, shadow=False)
        C.text(755, sy + 48, num, size=18, weight="800", font="mono", fill=tc)
        C.text(806, sy + 36, title, size=20, weight="800", anchor="start", fill=INK)
        C.text(806, sy + 64, desc, size=15.5, anchor="start", fill=tc, weight="600")
        if i < 4:
            C.arrow(1104, sy + 84, 1104, sy + 100, color=INK, sw=2.0, marker="arr-ink")

    C.text(1104, 692, "Each layer catches what the previous layer missed", size=19, fill=MUTED, font="hand")


# =========================================================================
# 2. FIVE LAYERS ARCHITECTURE PNG (1600 x 900)
# =========================================================================
def draw_five_layers(C):
    C.title(
        "The 5-Layer Hallucination Defense Pipeline",
        "From user query to verified answer: how each layer cuts down guesswork",
    )

    # 5 horizontal connected pipeline stages
    stages = [
        (
            62, TEAL_BG, TEAL_BD, TEAL_TX, "LAYER 1", "High-Recall RAG",
            ["Hybrid search +", "reranker fetches", "exact policy", "paragraphs."],
            "Fix: Recall@k",
        ),
        (
            364, AMBER_BG, AMBER_BD, AMBER_TX, "LAYER 2", "Quote-First",
            ["LLM extracts", "verbatim quotes", "before drafting", "final reply."],
            "Verifiable proof",
        ),
        (
            666, CORAL_BG, CORAL_BD, CORAL_TX, "LAYER 3", "Abstention",
            ["Low score or", "missing facts ->", "return safe", "'I don't know'."],
            "No bluffing",
        ),
        (
            968, INDIGO_BG, INDIGO_BD, INDIGO_TX, "LAYER 4", "Grounding Gate",
            ["Verifier checks", "every claim vs.", "retrieved text", "before sending."],
            "Blocks fabrications",
        ),
        (
            1270, SLATE_BG, SLATE_BD, SLATE_TX, "LAYER 5", "Offline Evals",
            ["30–50 golden", "cases incl. 10+", "unanswerable", "test prompts."],
            "Stops regressions",
        ),
    ]

    cw, ch, y0 = 266, 510, 146
    for i, (x, bg, bd, tc, badge, heading, lines, foot) in enumerate(stages):
        C.card(x, y0, cw, ch, fill=WHITE, stroke=INK, sw=2.3, r=16)
        C.top_strip(x, y0, cw, 42, badge, fill=bg, stroke=bd, tc=tc, r=16)
        C.text(x + cw / 2, y0 + 90, heading, size=21, weight="800", fill=INK)
        C.text(x + cw / 2, y0 + 150, lines, size=17.5, fill=MUTED, lh=1.55)
        C.card(x + 22, y0 + 422, cw - 44, 62, fill=bg, stroke=bd, sw=1.8, r=10, shadow=False)
        C.text(x + cw / 2, y0 + 459, foot, size=15, font="mono", weight="800", fill=tc)

        if i < 4:
            C.arrow(x + cw + 4, y0 + 255, x + cw + 32, y0 + 255, color=INK, sw=2.5, marker="arr-ink")

    # Bottom contrast bar: Why common myths fail
    C.card(62, 710, 1474, 122, fill=CORAL_BG, stroke=CORAL_BD, sw=2.2, r=16)
    C.pill(216, 771, "WHY MYTHS FAIL", fill=WHITE, stroke=CORAL_BD, tc=CORAL_TX, size=13.5, h=32)
    C.text(
        372, 756,
        "temperature = 0 reduces randomness, NOT falsehoods — it just repeats the same guess consistently.",
        size=18, weight="800", anchor="start", fill=INK,
    )
    C.text(
        372, 792,
        "ALL-CAPS prompts cannot supply missing private facts. Only grounding + verification stops bluffing.",
        size=16.5, anchor="start", fill=CORAL_TX, weight="600",
    )


# =========================================================================
# 3. DECISION GUIDE PNG (1600 x 900)
# =========================================================================
def draw_decision(C):
    C.title(
        "Which Hallucination Fix Should You Build First?",
        "Label 20 bad answers first — then apply the exact layer that fixes your root cause",
    )

    qx, qw, qh = 110, 660, 114
    ox, ow, oh = 980, 510, 114

    rows = [
        (
            158,
            "Q1. Was the true fact missing from the prompt / retrieved docs?",
            "YES", TEAL_BG, TEAL_BD, TEAL_TX, "arr-teal",
            "NO", CORAL_BG, CORAL_BD, CORAL_TX, "arr-coral",
            "Fix RAG Retrieval First",
            "Better chunking, hybrid search, reranker & Recall@k",
            TEAL_BG, TEAL_BD, TEAL_TX,
        ),
        (
            366,
            "Q2. Was the fact in the prompt, yet the LLM still guessed?",
            "YES", AMBER_BG, AMBER_BD, AMBER_TX, "arr-amber",
            "NO", CORAL_BG, CORAL_BD, CORAL_TX, "arr-coral",
            "Add Quote-First + Abstention",
            "Extract verbatim quotes first + reward 'I don't know'",
            AMBER_BG, AMBER_BD, AMBER_TX,
        ),
        (
            574,
            "Q3. Is a single wrong claim costly (billing, legal, medical)?",
            "YES", INDIGO_BG, INDIGO_BD, INDIGO_TX, "arr-indigo",
            "NO", TEAL_BG, TEAL_BD, TEAL_TX, "arr-teal",
            "Add a Grounding Guardrail",
            "Verify every claim against sources before returning",
            INDIGO_BG, INDIGO_BD, INDIGO_TX,
        ),
    ]

    for i, (y, qtxt, h_lbl, h_bg, h_bd, h_tc, h_mk, v_lbl, v_bg, v_bd, v_tc, v_mk, ot, osb, obg, obd, otc) in enumerate(rows):
        C.card(qx, y, qw, qh, fill=WHITE, stroke=INK, sw=2.4, r=16)
        C.text(qx + qw / 2, y + 64, qtxt, size=19.5, weight="700", fill=INK)

        mid_y = y + qh / 2
        C.arrow(qx + qw + 4, mid_y, ox - 8, mid_y, color=h_bd, sw=2.6, marker=h_mk)
        C.pill((qx + qw + ox) / 2, mid_y, h_lbl, fill=h_bg, stroke=h_bd, tc=h_tc, size=14, h=30, px=16)

        C.card(ox, y, ow, oh, fill=obg, stroke=obd, sw=2.4, r=16)
        C.text(ox + ow / 2, y + 48, ot, size=22, weight="800", fill=INK)
        C.text(ox + ow / 2, y + 82, osb, size=15.5, weight="600", fill=otc)

        cx = qx + qw / 2
        if i < len(rows) - 1:
            ny = rows[i + 1][0]
            C.arrow(cx, y + qh + 4, cx, ny - 8, color=v_bd, sw=2.6, marker=v_mk)
            C.pill(cx, (y + qh + ny) / 2, v_lbl, fill=v_bg, stroke=v_bd, tc=v_tc, size=14, h=30, px=16)
        else:
            C.path(f"M {cx} {y+qh+4} L {cx} 796 L {ox-8} 796", color=v_bd, sw=2.6, marker=v_mk)
            C.pill(cx, 740, v_lbl, fill=v_bg, stroke=v_bd, tc=v_tc, size=14, h=30, px=16)

    C.card(ox, 740, ow, 112, fill=SLATE_BG, stroke=SLATE_BD, sw=2.4, r=16)
    C.text(ox + ow / 2, 788, "Lock In With Faithfulness Evals", size=21.5, weight="800", fill=INK)
    C.text(ox + ow / 2, 820, "Run 30–50 golden cases on every prompt or model change", size=15, weight="600", fill=SLATE_TX)

    C.text(115, 842, "One afternoon labeling 20 errors beats a month of random prompt tweaks.",
           size=20.5, anchor="start", fill=MUTED, font="hand")


# =========================================================================
# 4. ANIMATED GIF: BARE LLM vs. GROUNDED PIPELINE (1280 x 720, 24 frames)
# =========================================================================
def draw_hallucination_flow(C, f, N):
    stage = min(3, f // 6)
    sub = ease((f % 6) / 5.0)
    C.title(
        "Bare LLM vs. Grounded Pipeline",
        'User: "Can I get a full refund 45 days after buying an annual plan?"  (real policy: 30 days)',
        y1=50, y2=79,
    )

    # --- LEFT PANEL: BARE LLM ---
    C.card(46, 104, 576, 524, fill=WHITE, stroke=INK, sw=2.2, r=18)
    C.top_strip(46, 104, 576, 40, "BARE LLM (NO GROUNDING)",
                fill=CORAL_BG, stroke=CORAL_BD, tc=CORAL_TX, r=18)

    C.card(86, 166, 496, 68, fill=SLATE_BG, stroke=SLATE_BD, sw=1.7, r=12, shadow=False)
    C.text(334, 196, "1. Model has no access to your policy doc", size=15.5, weight="800", fill=INK)
    C.text(334, 220, "Relies on generic SaaS patterns from training data", size=13.5, font="mono", fill=MUTED)

    s2 = stage >= 1
    C.card(86, 266, 496, 82, fill=(CORAL_BG if s2 else SLATE_BG),
           stroke=(CORAL_BD if s2 else SLATE_BD), sw=(2.3 if s2 else 1.4), r=12, shadow=False)
    C.text(334, 298, ("2. Training rewards guessing over 'I don't know'" if s2 else "2. Predicting next likely tokens..."),
           size=15.5, weight="800", fill=(CORAL_TX if s2 else MUTED))
    C.text(334, 326, ("temperature=0 still outputs the same confident bluff" if s2 else "..."),
           size=13.5, font="mono", fill=(INK if s2 else MUTED))

    s3 = stage >= 2
    C.card(86, 380, 496, 82, fill=(CORAL_BG if s3 else SLATE_BG),
           stroke=(CORAL_BD if s3 else SLATE_BD), sw=(2.3 if s3 else 1.4), r=12, shadow=False)
    C.text(334, 412, ("3. Replies with a fabricated policy!" if s3 else "3. Generating response..."),
           size=15.5, weight="800", fill=(CORAL_TX if s3 else MUTED))
    C.text(334, 440, ('"Yes! Annual plans include a 60-day full refund."' if s3 else "..."),
           size=13.5, font="mono", fill=(CORAL_TX if s3 else MUTED))

    s4 = stage >= 3
    C.card(86, 492, 496, 72, fill=(CORAL_BG if s4 else SLATE_BG),
           stroke=(CORAL_BD if s4 else SLATE_BD), sw=2.2, r=12, shadow=False)
    C.text(334, 524, ("HALLUCINATION: promised a refund you don't offer" if s4 else "No retrieval · no citation · no verification"),
           size=15.5, weight="800", fill=(CORAL_TX if s4 else MUTED))
    C.text(334, 550, "Sounds polite and confident — 100% wrong", size=13.5, font="mono", fill=INK)
    C.text(334, 602, "Confident tone makes hallucinations hard for users to spot", size=17, fill=CORAL_TX, font="hand")

    # --- RIGHT PANEL: GROUNDED PIPELINE ---
    C.card(658, 104, 576, 524, fill=WHITE, stroke=INK, sw=2.2, r=18)
    C.top_strip(658, 104, 576, 40, "GROUNDED 5-LAYER PIPELINE",
                fill=TEAL_BG, stroke=TEAL_BD, tc=TEAL_TX, r=18)

    C.card(698, 166, 496, 68, fill=TEAL_BG, stroke=TEAL_BD, sw=(2.6 if stage == 0 else 1.9), r=12, shadow=False)
    C.text(946, 196, "1. RAG retrieves billing_policy.md (section 4.2)", size=15.5, weight="800", fill=INK)
    C.text(946, 220, 'Chunk: "Full refunds within 30 days of purchase."', size=13.5, font="mono", fill=TEAL_TX)

    C.card(698, 266, 496, 82, fill=(AMBER_BG if s2 else SLATE_BG),
           stroke=(AMBER_BD if s2 else SLATE_BD), sw=(2.6 if stage == 1 else 1.8), r=12, shadow=False)
    C.text(946, 298, ("2. Quote-first extraction locks in exact rule" if s2 else "2. Extracting verbatim quote..."),
           size=15.5, weight="800", fill=(AMBER_TX if s2 else MUTED))
    C.text(946, 326, ('Quote: "within 30 days" -> 45 > 30 (ineligible)' if s2 else "..."),
           size=13.5, font="mono", fill=(INK if s2 else MUTED))

    C.card(698, 380, 496, 82, fill=(INDIGO_BG if s3 else SLATE_BG),
           stroke=(INDIGO_BD if s3 else SLATE_BD), sw=(2.6 if stage == 2 else 1.8), r=12, shadow=False)
    C.text(946, 412, ("3. Grounding Guardrail verifies claim vs. chunk" if s3 else "3. Verifying faithfulness..."),
           size=15.5, weight="800", fill=(INDIGO_TX if s3 else MUTED))
    C.text(946, 440, ("Grounded = PASS (100% supported by section 4.2)" if s3 else "..."),
           size=13.5, font="mono", fill=(INDIGO_TX if s3 else MUTED))

    if stage == 0:
        C.packet(946, 166 + 68 * sub, "RAG", fill=TEAL_BD, r=14)
    elif stage == 1:
        C.packet(946, 236 + 34 * sub, "QT", fill=AMBER_BD, r=14)
    elif stage == 2:
        C.packet(946, 350 + 34 * sub, "CHK", fill=INDIGO_BD, r=14)

    C.card(698, 492, 496, 72, fill=(TEAL_BG if s4 else SLATE_BG),
           stroke=(TEAL_BD if s4 else SLATE_BD), sw=2.2, r=12, shadow=False)
    C.text(946, 524, ('SAFE: "Refunds apply within 30 days [Sec 4.2]"' if s4 else "Verified against real source text"),
           size=15.5, weight="800", fill=(TEAL_TX if s4 else MUTED))
    C.text(946, 550, "Accurate, cited, and auditable in eval logs", size=13.5, font="mono", fill=INK)
    C.text(946, 602, "No doc found? Abstain cleanly instead of guessing", size=17, fill=TEAL_TX, font="hand")

    C.step_bar(["Retrieve source", "Quote vs. Bluff", "Verify grounding", "Fake vs. Cited"], stage)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    pngs = {
        "cover": (draw_cover, 1600, 800, "cover"),
        "layers": (draw_five_layers, 1600, 900, "fig1_five_layers"),
        "decision": (draw_decision, 1600, 900, "fig2_decision_guide"),
    }
    gifs = {
        "flow": (draw_hallucination_flow, 24, 0.20, "hallucination_flow"),
    }
    pick = sys.argv[1:] or (list(pngs) + list(gifs))
    for k in pick:
        if k in pngs:
            fn, w, h, nm = pngs[k]
            build_png(nm, fn, w, h)
        elif k in gifs:
            fn, nf, dl, nm = gifs[k]
            build_gif(nm, nf, dl, fn)
        else:
            sys.exit(f"Unknown target: {k}")
