#!/usr/bin/env python3
"""Editorial Drafting-Sheet Visuals for the AI Evaluation (Precision, Recall, F1 & Beyond) blog.
Outputs 4 retina 2x PNGs into:
  /Users/suraj/Projects/medium_blogs/blogs/ai-evaluation-precision-recall/images/
"""
from concurrent.futures import ThreadPoolExecutor
import html
import os
import shutil
import subprocess
import tempfile

BASE = "/Users/suraj/Projects/medium_blogs/blogs/ai-evaluation-precision-recall"
OUT = os.path.join(BASE, "images")
SRC = os.path.join(OUT, "src")
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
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
            f'<text x="34" y="36" font-size="10.5" fill="#B5AA98" class="mono" letter-spacing="1.1">EVAL_SUITE // METRICS_MAP</text>',
            f'<text x="{w-34}" y="36" font-size="10.5" fill="#B5AA98" text-anchor="end" class="mono" letter-spacing="1.1">PRECISION · RECALL · F1 · PASS@K</text>',
        ]
        for idx, ay in enumerate(range(128, h - 60, 128)):
            lbl = f"EV-{idx:02d}"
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
        udir = tempfile.mkdtemp(prefix="agy_eval_")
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


# =========================================================================
# 1. COVER IMAGE (1600 x 800)
# =========================================================================
def draw_cover(C):
    for tx, ty, tw, th, lbl, col in [
        (534, 86, 86, 54, "F1", TEAL_BD),
        (556, 646, 94, 54, "pass^k", INDIGO_BD),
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
    C.pill(210, 146, "AI EVALUATION · METRICS", fill=TEAL_BG, stroke=TEAL_BD, tc=TEAL_TX, size=14, h=34)
    C.text(72, 244, "AI Evaluation", size=60, weight="800", anchor="start", fill=INK)
    C.text(72, 316, "Explained", size=60, weight="800", anchor="start", fill=TEAL_BD)
    C.text(74, 378, "Precision, Recall, F1, Faithfulness,", size=24, weight="500", anchor="start", fill=MUTED)
    C.text(74, 412, "and pass@k — without relying on vibes", size=24, weight="500", anchor="start", fill=MUTED)

    C.pill(144, 514, "Precision", fill=TEAL_BG, stroke=TEAL_BD, tc=TEAL_TX, size=15, h=34)
    C.pill(280, 514, "Recall & F1", fill=AMBER_BG, stroke=AMBER_BD, tc=AMBER_TX, size=15, h=34)
    C.pill(440, 514, "pass@k / pass^k", fill=INDIGO_BG, stroke=INDIGO_BD, tc=INDIGO_TX, size=15, h=34)

    C.text(74, 624, "25 real test cases beat eyeballing 3 chats every single time.", size=21, anchor="start", fill=MUTED, font="hand")

    # Right Window: 3 Evaluation Pillars
    C.card(668, 76, 872, 648, fill=WHITE, stroke=INK, sw=2.4, r=18)
    C.top_strip(668, 76, 872, 46, "THREE PILLARS OF MODERN AI EVALUATION",
                fill=SLATE_BG, stroke=INK, tc=INK, r=18, dots=True)

    pillars = [
        (
            154, TEAL_BG, TEAL_BD, TEAL_TX, "01 · RETRIEVAL & CLASSIFICATION",
            "Precision · Recall · F1",
            "Did search pull the right docs without stuffing the prompt with noise?",
            "P = 75%   R = 60%   F1 = 66.7%",
        ),
        (
            336, AMBER_BG, AMBER_BD, AMBER_TX, "02 · RAG GENERATION QUALITY",
            "Faithfulness & Answer Relevance",
            "Does every claim in the answer trace back to retrieved sources?",
            "Groundedness check · LLM-as-a-Judge",
        ),
        (
            518, INDIGO_BG, INDIGO_BD, INDIGO_TX, "03 · MULTI-STEP AGENT RELIABILITY",
            "pass@k vs. pass^k · Tool Accuracy",
            "Can it succeed once (capability) — or 3 times in a row (consistency)?",
            "80% per run  ->  pass^3 = 51%",
        ),
    ]
    for py, bg, bd, tc, tag, heading, desc, metric in pillars:
        C.card(704, py, 800, 152, fill=bg, stroke=bd, sw=2.2, r=14, shadow=False)
        C.text(732, py + 32, tag, size=12.5, weight="800", anchor="start", fill=tc, ls=0.9)
        C.text(732, py + 66, heading, size=22, weight="800", anchor="start", fill=INK)
        C.text(732, py + 98, desc, size=15.5, anchor="start", fill=MUTED, weight="500")
        C.pill(1312, py + 124, metric, fill=WHITE, stroke=bd, tc=tc, size=13, mono=True, h=28, px=12)


# =========================================================================
# 2. WORKED EXAMPLE: PRECISION, RECALL, F1 (1600 x 900)
# =========================================================================
def draw_precision_recall(C):
    C.title(
        "Precision vs. Recall vs. F1: One Concrete RAG Query",
        "10 relevant docs exist in your database; your retriever returns 8 chunks (illustrative)",
    )

    # Left: Visual Document Pool (12 doc tiles: 6 Hits, 2 False Alarms, 4 Missed)
    C.card(66, 126, 760, 560, fill=WHITE, stroke=INK, sw=2.4, r=18)
    C.top_strip(66, 126, 760, 44, "RETRIEVED CHUNKS vs. TRUE RELEVANT DOCS",
                fill=SLATE_BG, stroke=INK, tc=INK, r=18)

    # Top box: Retrieved by Search (8 docs = 6 Teal Hits + 2 Coral False Alarms)
    C.card(96, 196, 700, 232, fill=TEAL_BG, stroke=TEAL_BD, sw=2.0, r=14, shadow=False, dash="7 5")
    C.text(120, 228, "RETURNED BY RETRIEVER (8 DOCS)", size=13.5, weight="800", anchor="start", fill=TEAL_TX, ls=0.8)

    for i in range(6):
        rr, cc = divmod(i, 3)
        dx = 122 + cc * 144
        dy = 250 + rr * 78
        C.card(dx, dy, 126, 62, fill=WHITE, stroke=TEAL_BD, sw=2.2, r=10, shadow=False)
        C.text(dx + 63, dy + 28, f"Doc #{i+1}", size=15, weight="800", font="mono", fill=INK)
        C.text(dx + 63, dy + 50, "HIT (TP)", size=12.5, weight="800", font="mono", fill=TEAL_TX)

    for j in range(2):
        dx = 584
        dy = 250 + j * 78
        C.card(dx, dy, 186, 62, fill=CORAL_BG, stroke=CORAL_BD, sw=2.2, r=10, shadow=False)
        C.text(dx + 93, dy + 28, f"Noise #{j+1}", size=15, weight="800", font="mono", fill=INK)
        C.text(dx + 93, dy + 50, "FALSE ALARM (FP)", size=12, weight="800", font="mono", fill=CORAL_TX)

    # Bottom box: Missed Relevant Docs (4 Amber False Negatives)
    C.card(96, 456, 700, 160, fill=AMBER_BG, stroke=AMBER_BD, sw=2.0, r=14, shadow=False, dash="7 5")
    C.text(120, 488, "MISSED RELEVANT DOCS — NEVER RETRIEVED (4 DOCS)", size=13.5, weight="800", anchor="start", fill=AMBER_TX, ls=0.8)
    for k in range(4):
        dx = 122 + k * 166
        C.card(dx, 514, 146, 76, fill=WHITE, stroke=AMBER_BD, sw=2.2, r=10, shadow=False)
        C.text(dx + 73, 546, f"Doc #{k+7}", size=15, weight="800", font="mono", fill=INK)
        C.text(dx + 73, 572, "MISSED (FN)", size=12.5, weight="800", font="mono", fill=AMBER_TX)

    C.text(446, 660, "True relevant total = 6 hits + 4 missed = 10 docs", size=18, fill=MUTED, font="hand")

    # Right: 3 Metric Formula & Bar Cards
    metrics = [
        (
            126, TEAL_BG, TEAL_BD, TEAL_TX, "PRECISION (HOW CLEAN?)",
            "6 / 8  =  75.0%", 0.75,
            "Hits / All Returned Docs",
            "Measures noise: 2 of 8 chunks were irrelevant.",
        ),
        (
            326, AMBER_BG, AMBER_BD, AMBER_TX, "RECALL (HOW COMPLETE?)",
            "6 / 10  =  60.0%", 0.60,
            "Hits / All True Relevant Docs",
            "Measures coverage: 4 useful docs were missed.",
        ),
        (
            526, INDIGO_BG, INDIGO_BD, INDIGO_TX, "F1 SCORE (BALANCED MEAN)",
            "66.7%", 0.667,
            "2 * (P * R) / (P + R)",
            "Drops sharply if either Precision or Recall tanks.",
        ),
    ]
    for my, bg, bd, tc, badge, val, frac, formula, note in metrics:
        C.card(866, my, 668, 174, fill=WHITE, stroke=INK, sw=2.3, r=16)
        C.top_strip(866, my, 668, 38, badge, fill=bg, stroke=bd, tc=tc, r=16)
        C.text(896, my + 82, val, size=28, weight="800", anchor="start", font="mono", fill=INK)
        C.pill(1372, my + 74, formula, fill=bg, stroke=bd, tc=tc, size=13.5, mono=True, h=30, px=12)
        # Progress bar
        C.add(f'<rect x="896" y="{my+102}" width="608" height="16" rx="6" fill="{SLATE_BG}" stroke="{SLATE_BD}" stroke-width="1.3"/>')
        C.add(f'<rect x="896" y="{my+102}" width="{608*frac:.1f}" height="16" rx="6" fill="{bd}"/>')
        C.text(896, my + 148, note, size=16, anchor="start", fill=MUTED, weight="600")

    # Bottom takeaway strip
    C.card(66, 738, 1468, 100, fill=CORAL_BG, stroke=CORAL_BD, sw=2.2, r=16)
    C.pill(216, 788, "THE TRADE-OFF", fill=WHITE, stroke=CORAL_BD, tc=CORAL_TX, size=14, h=32)
    C.text(366, 778, "Returning every doc in your DB gives 100% Recall and terrible Precision.", size=18.5, weight="800", anchor="start", fill=INK)
    C.text(366, 810, "Returning only 1 ultra-safe doc gives 100% Precision and terrible Recall. F1 keeps both honest.", size=16.5, anchor="start", fill=CORAL_TX, weight="600")


# =========================================================================
# 3. THREE LAYERS OF AI EVALUATION (1600 x 900)
# =========================================================================
def draw_eval_layers(C):
    C.title(
        "The Three Layers of Modern AI Evaluation",
        "Grade each stage separately so you know whether to fix search, the prompt, or the agent loop",
    )

    cols = [
        (
            70, TEAL_BG, TEAL_BD, TEAL_TX, "LAYER 1 · RETRIEVAL",
            "Did Search Find the Facts?",
            [
                ("Context Precision", "Are top retrieved chunks relevant?"),
                ("Context Recall", "Were all needed facts fetched?"),
                ("MRR / NDCG", "Did the best doc rank at #1?"),
            ],
            "Fix: chunking, hybrid search, reranker",
        ),
        (
            575, AMBER_BG, AMBER_BD, AMBER_TX, "LAYER 2 · GENERATION",
            "Did the LLM Stay Honest?",
            [
                ("Faithfulness", "Do all claims match retrieved docs?"),
                ("Answer Relevance", "Did it actually answer the user?"),
                ("Schema / Format", "Is JSON/output structurally valid?"),
            ],
            "Fix: prompt wording, grounding, model",
        ),
        (
            1080, INDIGO_BG, INDIGO_BD, INDIGO_TX, "LAYER 3 · AGENTS",
            "Did the Workflow Succeed?",
            [
                ("pass@k (Capability)", "Succeeds at least once in k tries"),
                ("pass^k (Consistency)", "Succeeds on all k tries in a row"),
                ("Tool & Cost Checks", "Right tool args · bounded tokens"),
            ],
            "Fix: tool schemas, guardrails, max_steps",
        ),
    ]

    cw, ch, y0 = 450, 562, 132
    for i, (x, bg, bd, tc, badge, heading, items, fix_txt) in enumerate(cols):
        C.card(x, y0, cw, ch, fill=WHITE, stroke=INK, sw=2.4, r=18)
        C.top_strip(x, y0, cw, 44, badge, fill=bg, stroke=bd, tc=tc, r=18)
        C.text(x + cw / 2, y0 + 88, heading, size=22.5, weight="800", fill=INK)

        for j, (t, s) in enumerate(items):
            iy = y0 + 122 + j * 114
            C.card(x + 26, iy, cw - 52, 92, fill=bg, stroke=bd, sw=1.8, r=12, shadow=False)
            C.text(x + cw / 2, iy + 38, t, size=18, weight="800", fill=INK)
            C.text(x + cw / 2, iy + 68, s, size=15, fill=tc, weight="600")

        C.card(x + 26, y0 + 478, cw - 52, 56, fill=SLATE_BG, stroke=SLATE_BD, sw=1.5, r=10, shadow=False)
        C.text(x + cw / 2, y0 + 511, fix_txt, size=13.5, font="mono", weight="700", fill=SLATE_TX)

        if i < 2:
            C.arrow(x + cw + 4, y0 + 280, x + cw + 51, y0 + 280, color=INK, sw=2.6, marker="arr-ink")

    # Bottom grader tier bar
    C.card(70, 738, 1460, 100, fill=WHITE, stroke=INK, sw=2.2, r=16)
    C.pill(216, 788, "HOW TO GRADE", fill=TEAL_BG, stroke=TEAL_BD, tc=TEAL_TX, size=14, h=32)
    C.text(370, 778, "1. Code graders first (unit tests, regex, JSON)   ·   2. LLM-as-a-Judge for nuance (calibrated vs. humans)",
           size=17.5, weight="800", anchor="start", fill=INK)
    C.text(370, 810, "3. Human review to build your 25–50 case golden dataset and audit judge drift.",
           size=16.5, anchor="start", fill=MUTED, weight="600")


# =========================================================================
# 4. DECISION GUIDE (1600 x 900)
# =========================================================================
def draw_decision(C):
    C.title(
        "Which Metric Should You Optimize First?",
        "Let the real-world cost of a mistake decide whether Recall, Precision, or Consistency comes first",
    )

    qx, qw, qh = 110, 660, 114
    ox, ow, oh = 980, 510, 114

    rows = [
        (
            158,
            "Q1. Is missing a true case dangerous (fraud, medical, legal)?",
            "YES", AMBER_BG, AMBER_BD, AMBER_TX, "arr-amber",
            "NO", TEAL_BG, TEAL_BD, TEAL_TX, "arr-teal",
            "Optimize Recall First",
            "Catch every true match — accept a few false alarms",
            AMBER_BG, AMBER_BD, AMBER_TX,
        ),
        (
            366,
            "Q2. Do false alarms hurt users (spam filter, auto-refunds)?",
            "YES", CORAL_BG, CORAL_BD, CORAL_TX, "arr-coral",
            "NO", TEAL_BG, TEAL_BD, TEAL_TX, "arr-teal",
            "Optimize Precision First",
            "Only act when highly confident — minimize noise",
            CORAL_BG, CORAL_BD, CORAL_TX,
        ),
        (
            574,
            "Q3. Are you shipping an unattended multi-step AI agent?",
            "YES", INDIGO_BG, INDIGO_BD, INDIGO_TX, "arr-indigo",
            "NO", TEAL_BG, TEAL_BD, TEAL_TX, "arr-teal",
            "Track pass^k + Tool Accuracy",
            "Measure consistency across repeated runs, not 1 lucky pass",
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

    C.card(ox, 740, ow, 112, fill=TEAL_BG, stroke=TEAL_BD, sw=2.4, r=16)
    C.text(ox + ow / 2, 788, "Track F1 + RAG Faithfulness", size=22, weight="800", fill=INK)
    C.text(ox + ow / 2, 820, "Balance clean retrieval with grounded, non-hallucinated replies", size=15, weight="600", fill=TEAL_TX)

    C.text(115, 842, "Start small: 25 real user queries in a CSV beats zero evals.",
           size=21, anchor="start", fill=MUTED, font="hand")


def build_all():
    os.makedirs(SRC, exist_ok=True)
    specs = [
        ("cover", draw_cover, 1600, 800),
        ("fig1_precision_recall", draw_precision_recall, 1600, 900),
        ("fig2_eval_layers", draw_eval_layers, 1600, 900),
        ("fig3_decision_guide", draw_decision, 1600, 900),
    ]
    jobs = []
    for name, fn, w, h in specs:
        C = Canvas(w, h)
        fn(C)
        hp = os.path.join(SRC, f"{name}.html")
        pp = os.path.join(OUT, f"{name}.png")
        C.render_html(hp)
        jobs.append((hp, pp, w, h))
    with ThreadPoolExecutor(max_workers=3) as ex:
        list(ex.map(lambda j: chrome_shot(j[0], j[1], j[2], j[3], scale=2), jobs))
    for _, pp, _, _ in jobs:
        print("wrote", pp)


if __name__ == "__main__":
    build_all()
