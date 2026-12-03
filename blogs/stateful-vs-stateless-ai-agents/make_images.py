#!/usr/bin/env python3
"""Editorial Drafting-Sheet Visuals for Stateful vs. Stateless AI Agents.
Outputs 3 retina 2x PNGs + 1 smooth 24-frame GIF into:
  /Users/suraj/Projects/medium_blogs/blogs/stateful-vs-stateless-ai-agents/images/
"""
from concurrent.futures import ThreadPoolExecutor
import html
import os
import shutil
import subprocess
import sys
import tempfile

BASE = "/Users/suraj/Projects/medium_blogs/blogs/stateful-vs-stateless-ai-agents"
OUT = os.path.join(BASE, "images")
SRC = os.path.join(OUT, "src")
FRAMES = os.path.join(OUT, "frames")
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
SWIFT_GIF = "/Users/suraj/Projects/medium_blogs/tools/pngs_to_gif.swift"
FONT_URL = "file:///Users/suraj/Projects/medium_blogs/assets/fonts/PatrickHand-Regular.ttf"

# Warm Editorial Palette
PAPER = "#FAF7F2"
DOT = "#DDD6C7"
SHADOW = "#E5DFD3"
WHITE = "#FFFFFF"
INK = "#1E293B"
MUTED = "#64748B"
LINE_SOFT = "#E2DCD0"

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


def qbezier(p0, p1, p2, t):
    u = 1.0 - t
    return (
        u * u * p0[0] + 2 * u * t * p1[0] + t * t * p2[0],
        u * u * p0[1] + 2 * u * t * p1[1] + t * t * p2[1],
    )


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

    def text(self, x, y, s, size=18, anchor="middle", fill=INK, weight="500", font="sans", lh=1.32, ls=0):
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

    def title(self, main, sub, y1=56, y2=88):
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

    def packet(self, cx, cy, label, fill=TEAL_BD, r=15):
        self.add(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r+6}" fill="{fill}" fill-opacity="0.22"/>')
        self.add(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="{fill}" stroke="{INK}" stroke-width="2.0"/>')
        self.text(cx, cy + 4.5, label, size=11.5, weight="800", fill=WHITE, font="mono")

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
            f'<text x="34" y="36" font-size="10.5" fill="#B5AA98" class="mono" letter-spacing="1.1">AGENT_RUNTIME // STATE_MODEL</text>',
            f'<text x="{w-34}" y="36" font-size="10.5" fill="#B5AA98" text-anchor="end" class="mono" letter-spacing="1.1">THREAD_ID &amp; CHECKPOINTS</text>',
        ]
        for idx, ay in enumerate(range(128, h - 60, 128)):
            lbl = f"T+{idx:02d}"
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
        udir = tempfile.mkdtemp(prefix="agy_state_")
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
    # Subtle background state-checkpoint silhouettes
    for tx, ty, tw, th, lbl, col in [
        (535, 86, 86, 56, "chk#1", TEAL_BD),
        (575, 650, 86, 56, "tid:92", AMBER_BD),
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
    C.pill(210, 146, "AI AGENTS · ARCHITECTURE", fill=TEAL_BG, stroke=TEAL_BD, tc=TEAL_TX, size=14, h=34)
    C.text(72, 240, "Stateful vs.", size=58, weight="800", anchor="start", fill=INK)
    C.text(72, 310, "Stateless", size=58, weight="800", anchor="start", fill=INK)
    C.text(72, 380, "AI Agents", size=58, weight="800", anchor="start", fill=TEAL_BD)
    C.text(74, 440, "Where memory lives, how checkpoints", size=24, weight="500", anchor="start", fill=MUTED)
    C.text(74, 474, "work, and when stateless wins", size=24, weight="500", anchor="start", fill=MUTED)

    C.pill(148, 560, "Checkpoints", fill=AMBER_BG, stroke=AMBER_BD, tc=AMBER_TX, size=15, h=34)
    C.pill(302, 560, "Thread State", fill=INDIGO_BG, stroke=INDIGO_BD, tc=INDIGO_TX, size=15, h=34)
    C.pill(460, 560, "Scaling", fill=CORAL_BG, stroke=CORAL_BD, tc=CORAL_TX, size=15, h=34)

    # Right Split Window
    C.card(668, 76, 872, 648, fill=WHITE, stroke=INK, sw=2.4, r=18)
    C.top_strip(668, 76, 872, 46, "ONE-SHOT ISOLATION  vs.  PERSISTENT CHECKPOINTING",
                fill=SLATE_BG, stroke=INK, tc=INK, r=18, dots=True)

    # Top half: Stateless
    C.card(704, 152, 800, 224, fill=SLATE_BG, stroke=SLATE_BD, sw=2.0, r=14, shadow=False)
    C.pill(814, 190, "STATELESS AGENT", fill=WHITE, stroke=SLATE_BD, tc=SLATE_TX, size=13.5, h=30)
    C.text(1355, 196, "clears memory after reply", size=19, fill=CORAL_TX, font="hand")

    C.card(734, 232, 180, 96, fill=WHITE, stroke=INK, sw=2.0, r=12, shadow=False)
    C.text(824, 272, "Request", size=18, weight="800", fill=INK)
    C.text(824, 300, '"Cancel it"', size=14, font="mono", fill=MUTED)

    C.arrow(918, 280, 988, 280, color=INK, sw=2.4, marker="arr-ink")

    C.card(994, 232, 220, 96, fill=WHITE, stroke=INK, sw=2.0, r=12, shadow=False)
    C.text(1104, 272, "LLM + Tools", size=18, weight="800", fill=INK)
    C.text(1104, 300, "context = empty", size=14, font="mono", fill=CORAL_TX)

    C.arrow(1218, 280, 1288, 280, color=CORAL_BD, sw=2.4, marker="arr-coral")

    C.card(1294, 232, 184, 96, fill=CORAL_BG, stroke=CORAL_BD, sw=2.0, r=12, shadow=False)
    C.text(1386, 272, "No Context", size=18, weight="800", fill=CORAL_TX)
    C.text(1386, 300, '"Which order?"', size=14, font="mono", fill=INK)

    # Bottom half: Stateful
    C.card(704, 404, 800, 286, fill=TEAL_BG, stroke=TEAL_BD, sw=2.2, r=14, shadow=False)
    C.pill(810, 442, "STATEFUL AGENT", fill=WHITE, stroke=TEAL_BD, tc=TEAL_TX, size=13.5, h=30)
    C.text(1348, 448, "loads & saves checkpoints", size=19, fill=TEAL_TX, font="hand")

    C.card(734, 480, 180, 90, fill=WHITE, stroke=INK, sw=2.0, r=12, shadow=False)
    C.text(824, 518, "Request", size=18, weight="800", fill=INK)
    C.text(824, 544, "thread_id: 92", size=13.5, font="mono", fill=TEAL_TX)

    C.arrow(918, 525, 988, 525, color=TEAL_BD, sw=2.4, marker="arr-teal")

    C.card(994, 480, 220, 90, fill=WHITE, stroke=TEAL_BD, sw=2.2, r=12, shadow=False)
    C.text(1104, 518, "LLM + Tools", size=18, weight="800", fill=INK)
    C.text(1104, 544, "order #4821 loaded", size=13.5, font="mono", fill=TEAL_TX)

    C.arrow(1218, 525, 1288, 525, color=TEAL_BD, sw=2.4, marker="arr-teal")

    C.card(1294, 480, 184, 90, fill=WHITE, stroke=TEAL_BD, sw=2.0, r=12, shadow=False)
    C.text(1386, 518, "Resumes", size=18, weight="800", fill=TEAL_TX)
    C.text(1386, 544, "pause / confirm", size=13.5, font="mono", fill=INK)

    # State Store bar below stateful agent
    C.arrow(1065, 574, 1065, 614, color=AMBER_BD, sw=2.2, marker="arr-amber")
    C.arrow(1143, 614, 1143, 574, color=AMBER_BD, sw=2.2, marker="arr-amber")
    C.card(884, 618, 440, 52, fill=AMBER_BG, stroke=AMBER_BD, sw=2.0, r=10, shadow=False)
    C.text(1104, 649, "State Store (Postgres / Redis / Thread API)", size=14.5, weight="700", font="mono", fill=AMBER_TX)


# =========================================================================
# 2. ARCHITECTURE PNG (1600 x 900)
# =========================================================================
def draw_architecture(C):
    C.title(
        "Architecture: Where Agent State Actually Lives",
        "LLMs themselves are stateless; stateful agents add a persistence layer around every turn",
    )

    # LEFT PANEL: STATELESS
    C.card(60, 124, 680, 720, fill=WHITE, stroke=INK, sw=2.4, r=18)
    C.top_strip(60, 124, 680, 44, "STATELESS AI AGENT (ZERO SHARED MEMORY)",
                fill=SLATE_BG, stroke=INK, tc=INK, r=18)

    C.card(210, 206, 380, 76, fill=SLATE_BG, stroke=SLATE_BD, sw=2.0, r=12, shadow=False)
    C.text(400, 238, "Self-Contained Request", size=18, weight="800", fill=INK)
    C.text(400, 264, "prompt + all needed context in payload", size=14, font="mono", fill=SLATE_TX)
    C.arrow(400, 286, 400, 332, color=INK, sw=2.3, marker="arr-ink")

    # Load Balancer -> 2 identical workers
    C.card(240, 338, 320, 54, fill=TEAL_BG, stroke=TEAL_BD, sw=2.0, r=10, shadow=False)
    C.text(400, 371, "Any Worker Behind Load Balancer", size=16, weight="700", fill=TEAL_TX)

    C.arrow(320, 396, 230, 452, color=TEAL_BD, sw=2.2, marker="arr-teal")
    C.arrow(480, 396, 570, 452, color=TEAL_BD, sw=2.2, marker="arr-teal")

    for wx, lbl in [(115, "Worker A"), (455, "Worker B")]:
        C.card(wx, 458, 230, 114, fill=WHITE, stroke=INK, sw=2.1, r=14, shadow=False)
        C.text(wx + 115, 494, lbl, size=18, weight="800", fill=INK)
        C.text(wx + 115, 522, "LLM API + Tools", size=14.5, font="mono", fill=TEAL_TX, weight="700")
        C.text(wx + 115, 550, "RAM cleared on return", size=13.5, fill=MUTED)

    C.arrow(400, 578, 400, 636, color=INK, sw=2.3, marker="arr-ink")

    C.card(190, 642, 420, 78, fill=TEAL_BG, stroke=TEAL_BD, sw=2.2, r=12, shadow=False)
    C.text(400, 675, "Response Returned -> Memory Wiped", size=17.5, weight="800", fill=INK)
    C.text(400, 702, "No DB lookups · easy horizontal scaling", size=14, fill=TEAL_TX, weight="600")

    C.text(400, 792, "Ideal for extraction, classification, and one-shot tasks", size=20, fill=MUTED, font="hand")

    # RIGHT PANEL: STATEFUL
    C.card(790, 124, 750, 720, fill=WHITE, stroke=INK, sw=2.4, r=18)
    C.top_strip(790, 124, 750, 44, "STATEFUL AI AGENT (PERSISTENT & RESUMABLE)",
                fill=AMBER_BG, stroke=AMBER_BD, tc=AMBER_TX, r=18)

    C.card(945, 202, 440, 74, fill=SLATE_BG, stroke=SLATE_BD, sw=2.0, r=12, shadow=False)
    C.text(1165, 234, "Incoming Turn + Thread ID", size=18, weight="800", fill=INK)
    C.text(1165, 259, '{thread_id: "92", msg: "Cancel it"}', size=14, font="mono", fill=SLATE_TX)
    C.arrow(1165, 280, 1165, 326, color=INK, sw=2.3, marker="arr-ink")

    # Stateful Agent Runtime
    C.card(905, 332, 520, 134, fill=TEAL_BG, stroke=TEAL_BD, sw=2.4, r=16, shadow=False)
    C.text(1165, 370, "Stateful Agent Runtime", size=22, weight="800", fill=INK)
    C.text(1165, 400, "Hydrates history -> calls LLM/tools -> saves snapshot", size=15, fill=TEAL_TX, weight="600")
    C.pill(1040, 438, "step checkpointing", fill=WHITE, stroke=TEAL_BD, tc=INK, size=13.5, mono=True, h=28)
    C.pill(1290, 438, "HITL pause/resume", fill=WHITE, stroke=TEAL_BD, tc=INK, size=13.5, mono=True, h=28)

    # Bidirectional arrows to 2 persistence layers
    C.arrow(1020, 470, 1020, 534, color=AMBER_BD, sw=2.4, marker="arr-amber")
    C.arrow(1056, 534, 1056, 470, color=AMBER_BD, sw=2.4, marker="arr-amber")
    C.text(944, 507, "load / save", size=13.5, font="mono", fill=AMBER_TX, weight="700")

    C.arrow(1286, 470, 1286, 534, color=INDIGO_BD, sw=2.4, marker="arr-indigo")
    C.arrow(1322, 534, 1322, 470, color=INDIGO_BD, sw=2.4, marker="arr-indigo")
    C.text(1396, 507, "recall", size=13.5, font="mono", fill=INDIGO_TX, weight="700")

    # Checkpointer Store (Short-Term / Thread)
    C.card(836, 540, 320, 142, fill=AMBER_BG, stroke=AMBER_BD, sw=2.2, r=14, shadow=False)
    C.text(996, 578, "Thread Checkpointer", size=18, weight="800", fill=INK)
    C.text(996, 606, "Postgres · SQLite · Redis", size=14, font="mono", fill=AMBER_TX, weight="700")
    C.text(996, 636, "Or provider thread ID", size=14, fill=MUTED)
    C.text(996, 660, "(e.g. previous_response_id)", size=13, font="mono", fill=MUTED)

    # Long-Term Memory Store
    C.card(1184, 540, 310, 142, fill=INDIGO_BG, stroke=INDIGO_BD, sw=2.2, r=14, shadow=False)
    C.text(1339, 578, "Long-Term Memory", size=18, weight="800", fill=INK)
    C.text(1339, 606, "Vector DB · User Profile", size=14, font="mono", fill=INDIGO_TX, weight="700")
    C.text(1339, 636, "Optional cross-session", size=14, fill=MUTED)
    C.text(1339, 660, "facts & preferences", size=14, fill=MUTED)

    # Bottom status banner
    C.card(865, 718, 600, 68, fill=CORAL_BG, stroke=CORAL_BD, sw=2.0, r=12, shadow=False)
    C.text(1165, 748, "Trade-off: extra DB latency, token growth & state cleanup", size=16, weight="800", fill=CORAL_TX)
    C.text(1165, 773, "Needs trimming, TTLs, and per-thread concurrency locks", size=14, fill=INK)

    C.text(1165, 818, "Required for multi-turn chat, approvals, and crash recovery", size=19, fill=MUTED, font="hand")


# =========================================================================
# 3. DECISION GUIDE PNG (1600 x 900)
# =========================================================================
def draw_decision(C):
    C.title(
        "Which One Should You Build? A Quick Decision Path",
        "Stay stateless by default — add only as much persistence as your workflow actually needs",
    )

    qx, qw, qh = 110, 660, 114
    ox, ow, oh = 980, 510, 114

    rows = [
        (
            158,
            "Q1. Does every request stand on its own (one-shot)?",
            "YES", TEAL_BG, TEAL_BD, TEAL_TX, "arr-teal",
            "NO", CORAL_BG, CORAL_BD, CORAL_TX, "arr-coral",
            "Stateless AI Agent",
            "Cheapest · zero DB · scales behind any LB",
            TEAL_BG, TEAL_BD, TEAL_TX,
        ),
        (
            366,
            "Q2. Do you only need short-term chat continuity?",
            "YES", TEAL_BG, TEAL_BD, TEAL_TX, "arr-teal",
            "NO", CORAL_BG, CORAL_BD, CORAL_TX, "arr-coral",
            "Session-Stateful Agent",
            "Trimmed history in Redis or provider thread ID",
            AMBER_BG, AMBER_BD, AMBER_TX,
        ),
        (
            574,
            "Q3. Need HITL pauses, crash recovery, or long workflows?",
            "YES", TEAL_BG, TEAL_BD, TEAL_TX, "arr-teal",
            "NO", CORAL_BG, CORAL_BD, CORAL_TX, "arr-coral",
            "Durable Stateful (Checkpointed)",
            "DB snapshots per step (e.g. Postgres checkpointer)",
            INDIGO_BG, INDIGO_BD, INDIGO_TX,
        ),
    ]

    for i, (y, qtxt, h_lbl, h_bg, h_bd, h_tc, h_mk, v_lbl, v_bg, v_bd, v_tc, v_mk, ot, osb, obg, obd, otc) in enumerate(rows):
        C.card(qx, y, qw, qh, fill=WHITE, stroke=INK, sw=2.4, r=16)
        C.text(qx + qw / 2, y + 64, qtxt, size=20.5, weight="700", fill=INK)

        mid_y = y + qh / 2
        C.arrow(qx + qw + 4, mid_y, ox - 8, mid_y, color=h_bd, sw=2.6, marker=h_mk)
        C.pill((qx + qw + ox) / 2, mid_y, h_lbl, fill=h_bg, stroke=h_bd, tc=h_tc, size=14, h=30, px=16)

        C.card(ox, y, ow, oh, fill=obg, stroke=obd, sw=2.4, r=16)
        C.text(ox + ow / 2, y + 48, ot, size=22.5, weight="800", fill=INK)
        C.text(ox + ow / 2, y + 82, osb, size=16, weight="600", fill=otc)

        cx = qx + qw / 2
        if i < len(rows) - 1:
            ny = rows[i + 1][0]
            C.arrow(cx, y + qh + 4, cx, ny - 8, color=v_bd, sw=2.6, marker=v_mk)
            C.pill(cx, (y + qh + ny) / 2, v_lbl, fill=v_bg, stroke=v_bd, tc=v_tc, size=14, h=30, px=16)
        else:
            C.path(f"M {cx} {y+qh+4} L {cx} 796 L {ox-8} 796", color=v_bd, sw=2.6, marker=v_mk)
            C.pill(cx, 740, v_lbl, fill=v_bg, stroke=v_bd, tc=v_tc, size=14, h=30, px=16)

    C.card(ox, 740, ow, 112, fill=SLATE_BG, stroke=SLATE_BD, sw=2.4, r=16)
    C.text(ox + ow / 2, 788, "Stateless + External Context", size=22, weight="800", fill=INK)
    C.text(ox + ow / 2, 820, "Pass fetched DB rows in prompt, skip session state", size=15.5, weight="600", fill=SLATE_TX)

    C.text(115, 842, "Rule of thumb: stateless is your default until continuity pays for its complexity.",
           size=21, anchor="start", fill=MUTED, font="hand")


# =========================================================================
# 4. ANIMATED GIF: 2-TURN TRACE (1280 x 720, 24 frames @ 0.20s)
# =========================================================================
def draw_state_turns(C, f, N):
    stage = min(3, f // 6)
    sub = ease((f % 6) / 5.0)
    C.title(
        "Stateless vs. Stateful Across Two Turns",
        'Turn 1: "Check order #4821"   ->   Turn 2: "Cancel it"   (illustrative trace)',
        y1=46, y2=76,
    )

    # --- LEFT PANEL: STATELESS ---
    C.card(46, 104, 576, 524, fill=WHITE, stroke=INK, sw=2.2, r=18)
    C.top_strip(46, 104, 576, 40, "STATELESS AGENT (NO PERSISTENCE)",
                fill=CORAL_BG, stroke=CORAL_BD, tc=CORAL_TX, r=18)

    # Turn 1 bubble
    C.card(74, 166, 520, 74, fill=SLATE_BG, stroke=SLATE_BD, sw=1.7, r=12, shadow=False)
    C.pill(134, 203, "TURN 1", fill=WHITE, stroke=SLATE_BD, tc=SLATE_TX, size=12.5, h=26, px=10)
    C.text(196, 198, 'User: "Check status of order #4821"', size=15, weight="700", anchor="start", font="mono", fill=INK)
    C.text(196, 224, 'Agent: "Order #4821 is pending."  [OK]', size=14.5, weight="700", anchor="start", font="mono", fill=TEAL_TX)

    # Memory wipe box
    wiped = stage >= 1
    C.card(124, 266, 420, 68, fill=(CORAL_BG if wiped else SLATE_BG),
           stroke=(CORAL_BD if wiped else SLATE_BD), sw=(2.2 if wiped else 1.5), r=12, shadow=False, dash="6 4")
    C.text(334, 296, ("RAM CLEARED AFTER RESPONSE" if wiped else "Working memory (temporary)..."),
           size=14.5, weight="800", font="mono", fill=(CORAL_TX if wiped else MUTED))
    C.text(334, 320, ("order_id = None · history = []" if wiped else "order_id = 4821"),
           size=13.5, font="mono", fill=(INK if wiped else TEAL_TX))

    # Turn 2 bubble
    t2 = stage >= 2
    C.card(74, 364, 520, 92, fill=(WHITE if t2 else SLATE_BG),
           stroke=(CORAL_BD if t2 else SLATE_BD), sw=(2.2 if t2 else 1.4), r=12, shadow=False)
    C.pill(134, 410, "TURN 2", fill=(CORAL_BG if t2 else WHITE), stroke=(CORAL_BD if t2 else SLATE_BD),
           tc=(CORAL_TX if t2 else MUTED), size=12.5, h=26, px=10)
    C.text(196, 398, ('User: "Cancel it."' if t2 else "Waiting for Turn 2..."),
           size=15, weight="700", anchor="start", font="mono", fill=(INK if t2 else MUTED))
    if stage >= 3:
        C.text(196, 428, 'Agent: "Which order ID?"  [LOST CONTEXT]', size=14.5, weight="800", anchor="start", font="mono", fill=CORAL_TX)
    elif stage == 2:
        C.text(196, 428, "LLM sees empty history -> confused...", size=14, anchor="start", font="mono", fill=CORAL_TX)

    # Bottom summary pill
    C.card(74, 488, 520, 74, fill=(CORAL_BG if stage >= 3 else SLATE_BG),
           stroke=(CORAL_BD if stage >= 3 else SLATE_BD), sw=2.0, r=12, shadow=False)
    C.text(334, 520, ("Turn 2 fails unless user repeats #4821" if stage >= 3 else "Every request starts from a blank slate"),
           size=16, weight="800", fill=(CORAL_TX if stage >= 3 else MUTED))
    C.text(334, 546, "Zero DB cost, but zero memory across turns", size=14, fill=INK)
    C.text(334, 602, "Great for one-shot jobs — breaks on follow-ups", size=17, fill=CORAL_TX, font="hand")

    # --- RIGHT PANEL: STATEFUL ---
    C.card(658, 104, 576, 524, fill=WHITE, stroke=INK, sw=2.2, r=18)
    C.top_strip(658, 104, 576, 40, "STATEFUL AGENT (THREAD CHECKPOINTER)",
                fill=TEAL_BG, stroke=TEAL_BD, tc=TEAL_TX, r=18)

    # Turn 1 bubble
    C.card(686, 166, 520, 74, fill=TEAL_BG, stroke=TEAL_BD, sw=1.8, r=12, shadow=False)
    C.pill(746, 203, "TURN 1", fill=WHITE, stroke=TEAL_BD, tc=TEAL_TX, size=12.5, h=26, px=10)
    C.text(808, 198, 'User (tid:92): "Check order #4821"', size=15, weight="700", anchor="start", font="mono", fill=INK)
    C.text(808, 224, 'Agent: "Order #4821 is pending."  [SAVED]', size=14.5, weight="700", anchor="start", font="mono", fill=TEAL_TX)

    # State Store Box
    saved = stage >= 1
    C.card(736, 266, 420, 68, fill=AMBER_BG, stroke=AMBER_BD, sw=(2.6 if stage in (1, 2) else 2.0), r=12, shadow=False)
    C.text(946, 295, "STATE STORE · thread_id = 92", size=14, weight="800", font="mono", fill=AMBER_TX)
    C.text(946, 320, ('chk#1: {order: 4821, status: "pending"}' if saved else "writing checkpoint..."),
           size=13.5, font="mono", fill=INK)

    # Animated packet between Turn 1 -> Store (stage 1) or Store -> Turn 2 (stage 2)
    if stage == 1:
        py = 242 + 24 * sub
        C.packet(946, py, "SV", fill=AMBER_BD, r=13)
    elif stage == 2:
        py = 336 + 26 * sub
        C.packet(946, py, "LD", fill=TEAL_BD, r=13)

    # Turn 2 bubble
    C.card(686, 364, 520, 92, fill=(TEAL_BG if t2 else SLATE_BG),
           stroke=(TEAL_BD if t2 else SLATE_BD), sw=(2.2 if t2 else 1.4), r=12, shadow=False)
    C.pill(746, 410, "TURN 2", fill=WHITE, stroke=(TEAL_BD if t2 else SLATE_BD),
           tc=(TEAL_TX if t2 else MUTED), size=12.5, h=26, px=10)
    C.text(808, 398, ('User (tid:92): "Cancel it."' if t2 else "Waiting for Turn 2..."),
           size=15, weight="700", anchor="start", font="mono", fill=(INK if t2 else MUTED))
    if stage >= 3:
        C.text(808, 428, 'Agent: "Confirm cancel #4821?"  [PAUSED]', size=14.5, weight="800", anchor="start", font="mono", fill=TEAL_TX)
    elif stage == 2:
        C.text(808, 428, "Hydrating chk#1 -> knows order #4821...", size=14, anchor="start", font="mono", fill=TEAL_TX)

    # Bottom summary pill
    C.card(686, 488, 520, 74, fill=(TEAL_BG if stage >= 3 else SLATE_BG),
           stroke=(TEAL_BD if stage >= 3 else SLATE_BD), sw=2.0, r=12, shadow=False)
    C.text(946, 520, ("Context preserved + safe HITL checkpoint" if stage >= 3 else "Persists snapshots across turns & restarts"),
           size=16, weight="800", fill=(TEAL_TX if stage >= 3 else MUTED))
    C.text(946, 546, "Can pause for approval and resume later", size=14, fill=INK)
    C.text(946, 602, "Continuity + crash recovery, at the cost of state ops", size=17, fill=TEAL_TX, font="hand")

    C.step_bar(["Turn 1: Lookup #4821", "Save vs. Wipe memory", "Turn 2: 'Cancel it'", "Lost vs. Resumed"], stage)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    pngs = {
        "cover": (draw_cover, 1600, 800, "cover"),
        "arch": (draw_architecture, 1600, 900, "architecture"),
        "decision": (draw_decision, 1600, 900, "decision_guide"),
    }
    gifs = {
        "turns": (draw_state_turns, 24, 0.20, "state_turns"),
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
