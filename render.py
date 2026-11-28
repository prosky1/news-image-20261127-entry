#!/usr/bin/env python3
"""news-image-20261127 v6 - finalist-polish candidate (PIL, 1024x1024).

Fresh render written from work/slate27-v5.md (49 stories, 9 regions).
Top-10 permanent pattern unchanged; leads Kuwait / Storm / Gaza.
Polishes from work/FINALIST_STUDY26.md:
 1) 3 lead numbers dominate the stat sidebar.
 2) Dark high-contrast lead scenes + big number overlays (r01/r02 style).
 3) Medium decks get a second line.
 4) DATE CHECK opens with LEFT OUT, no defensive opener.
 5) Map pins enlarged.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

SIZE = 1024
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

CREAM = (246, 240, 224)
PAPER = (252, 249, 240)
NAVY = (13, 32, 64)
NAVY2 = (22, 52, 96)
RED = (168, 38, 32)
GOLD = (201, 149, 40)
GOLD_L = (255, 205, 90)
INK = (26, 26, 26)
GREY = (90, 86, 76)
LINE = (60, 56, 48)
WHITE = (255, 255, 255)
OCEAN = (196, 218, 234)
LAND = (242, 230, 192)

SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF_I = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
SANS_R = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"


def F(path, size):
    return ImageFont.truetype(path, int(size))


img = Image.new("RGB", (SIZE, SIZE), CREAM)
d = ImageDraw.Draw(img)


def tw(text, font):
    b = d.textbbox((0, 0), text, font=font)
    return b[2] - b[0]


def wrap(text, font, maxw, maxlines=3):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if tw(t, font) <= maxw:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines[:maxlines]


def draw_lines(x, y, lines, font, fill, lh):
    for ln in lines:
        d.text((x, y), ln, font=font, fill=fill)
        y += lh
    return y


BADGE_BG = {"OFFICIAL": NAVY, "CONFIRMED": (30, 110, 60), "REPORTED": GOLD,
            "CLAIM": RED, "FORECAST": (120, 60, 160)}
BADGE_FG = {"CONFIRMED": WHITE, "OFFICIAL": WHITE, "CLAIM": WHITE, "FORECAST": WHITE}


def badge(x, y, label, font):
    bg = BADGE_BG[label]
    fg = BADGE_FG.get(label, (30, 24, 8))
    w = tw(label, font) + 10
    d.rounded_rectangle([x, y, x + w, y + 13], 3, fill=bg)
    d.text((x + 5, y + 1), label, font=font, fill=fg)
    return w


def pin(cx, cy, n, r=9):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED, outline=WHITE, width=2)
    f = F(SANS_B, 11 if n < 10 else 10) if r >= 10 else F(SANS_B, 10 if n < 10 else 9)
    d.text((cx - tw(str(n), f) / 2, cy - (6 if r < 10 else 7)), str(n), font=f, fill=WHITE)


def burst(cx, cy, r_out, r_in, n=16, squash=0.7):
    pts = []
    for i in range(n):
        a = i * math.pi / (n / 2)
        r = r_out if i % 2 == 0 else r_in
        pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r * squash))
    d.polygon(pts, fill=(255, 140, 40), outline=(170, 70, 10))
    d.ellipse([cx - 6, cy - 4, cx + 6, cy + 4], fill=(255, 212, 84))


def overlay_bar(x0, y1, x1, text, font_size=12):
    """Dark strip at the bottom of a lead scene with a big number label."""
    bar_h = 17
    d.rectangle([x0, y1 - bar_h, x1, y1], fill=(8, 14, 28))
    f = F(SANS_B, font_size)
    d.text(((x0 + x1 - tw(text, f)) / 2, y1 - bar_h + 2), text, font=f, fill=GOLD_L)


# ---------------- scenes (flat vector, no letters except lead overlays) ----------------
def scene(x0, y0, x1, y1, kind, overlay=None):
    w, h = x1 - x0, y1 - y0

    def X(f):
        return x0 + w * f

    def Y(f):
        return y0 + h * f

    if kind == "drone":  # Kuwait — dark night desert, high contrast
        d.rectangle([x0, y0, x1, y1], fill=(16, 26, 48), outline=LINE, width=2)
        d.ellipse([X(0.80), Y(0.05), X(0.92), Y(0.34)], fill=(250, 230, 150), outline=(180, 150, 60), width=2)
        d.polygon([(x0, y1), (X(0.32), Y(0.62)), (X(0.58), y1)], fill=(92, 64, 30))
        d.polygon([(X(0.44), y1), (X(0.74), Y(0.66)), (x1, y1)], fill=(74, 52, 26))
        bx = X(0.20)
        d.polygon([(bx - 3, y1), (bx, Y(0.34)), (bx + 3, y1)], fill=(210, 220, 235))
        d.chord([bx - w * 0.09, Y(0.06), bx + w * 0.09, Y(0.42)], 0, 180, fill=(210, 220, 235), outline=INK, width=2)
        d.line([bx, Y(0.24), bx + w * 0.055, Y(0.11)], fill=(210, 220, 235), width=3)
        d.ellipse([bx + w * 0.045, Y(0.08), bx + w * 0.065, Y(0.14)], fill=(255, 205, 40))
        d.rectangle([X(0.36), Y(0.66), X(0.50), y1], fill=(40, 44, 58), outline=INK, width=2)
        d.rectangle([X(0.40), Y(0.74), X(0.43), Y(0.86)], fill=(255, 205, 90))
        d.rectangle([X(0.45), Y(0.74), X(0.48), Y(0.86)], fill=(255, 205, 90))
        cx, cy = X(0.66), Y(0.26)
        d.ellipse([cx - 15, cy - 4, cx + 15, cy + 4], fill=(235, 240, 248), outline=INK, width=1)
        d.line([cx - 20, cy - 9, cx + 20, cy - 9], fill=(235, 240, 248), width=3)
        d.ellipse([cx - 24, cy - 12, cx - 17, cy - 7], fill=(235, 240, 248))
        d.ellipse([cx + 17, cy - 12, cx + 24, cy - 7], fill=(235, 240, 248))
        burst(cx, cy + h * 0.34, 15, 6.5)
    elif kind == "storm":  # New York — dark storm, blackout skyline
        d.rectangle([x0, y0, x1, y1], fill=(12, 20, 40), outline=LINE, width=2)
        d.ellipse([X(0.06), Y(0.04), X(0.56), Y(0.42)], fill=(8, 12, 26), outline=(4, 6, 14), width=2)
        d.ellipse([X(0.42), Y(0.0), X(0.96), Y(0.38)], fill=(8, 12, 26), outline=(4, 6, 14), width=2)
        d.polygon([(X(0.53), Y(0.32)), (X(0.44), Y(0.60)), (X(0.52), Y(0.60)),
                   (X(0.44), Y(0.82)), (X(0.63), Y(0.54)), (X(0.55), Y(0.54))],
                  fill=(255, 205, 40), outline=(180, 140, 10), width=2)
        for i in range(7):
            rx = X(0.10 + i * 0.12)
            d.line([rx, Y(0.48), rx - 6, Y(0.68)], fill=(150, 190, 230), width=2)
        for (bx, bw, bh) in [(0.02, 0.10, 0.22), (0.14, 0.08, 0.30), (0.24, 0.11, 0.20),
                             (0.62, 0.09, 0.28), (0.73, 0.12, 0.20), (0.87, 0.10, 0.26)]:
            d.rectangle([X(bx), Y(1 - bh), X(bx + bw), y1], fill=(4, 6, 14), outline=(0, 0, 4), width=2)
        d.rectangle([X(0.16), Y(0.76), X(0.18), Y(0.82)], fill=(50, 64, 92))
        d.rectangle([X(0.64), Y(0.78), X(0.66), Y(0.84)], fill=(50, 64, 92))
    elif kind == "gaza":  # Gaza — dusk silhouettes, lit windows, burst
        d.rectangle([x0, y0, x1, y1], fill=(38, 34, 48), outline=LINE, width=2)
        d.rectangle([x0, Y(0.86), x1, y1], fill=(20, 18, 26))
        blds = [(0.03, 0.13, 0.55), (0.19, 0.14, 0.76), (0.36, 0.13, 0.60),
                (0.52, 0.15, 0.86), (0.70, 0.13, 0.56), (0.86, 0.12, 0.70)]
        for i, (bx, bw, bh) in enumerate(blds):
            col = (52, 48, 62) if i % 2 == 0 else (40, 37, 50)
            d.rectangle([X(bx), Y(1 - bh), X(bx + bw), Y(0.90)], fill=col, outline=INK, width=2)
            for wy in (0.10, 0.26, 0.42):
                if 1 - bh + wy + 0.08 < 0.90:
                    d.rectangle([X(bx + 0.03), Y(1 - bh + wy), X(bx + 0.055), Y(1 - bh + wy + 0.07)], fill=(255, 214, 120))
                    d.rectangle([X(bx + bw - 0.055), Y(1 - bh + wy), X(bx + bw - 0.03), Y(1 - bh + wy + 0.07)], fill=(255, 214, 120))
        burst(X(0.60), Y(0.22), w * 0.075, w * 0.032, n=14, squash=0.8)
        for (sx, sw) in [(0.26, 0.16), (0.58, 0.20)]:
            d.ellipse([X(sx), Y(0.02), X(sx + sw), Y(0.30)], fill=(24, 22, 30), outline=(10, 10, 14), width=2)
            d.ellipse([X(sx + 0.02), Y(0.16), X(sx + sw - 0.02), Y(0.38)], fill=(34, 32, 42))
        for rx in (0.10, 0.30, 0.55, 0.78):
            d.polygon([(X(rx), y1), (X(rx + 0.05), Y(0.84)), (X(rx + 0.10), y1)], fill=(14, 13, 18), outline=INK, width=2)
    elif kind == "sale":
        d.rectangle([x0, y0, x1, y1], fill=(238, 228, 200), outline=LINE, width=2)
        d.rectangle([X(0.08), Y(0.30), X(0.92), y1], fill=(250, 246, 234), outline=LINE, width=2)
        for i in range(5):
            sx = X(0.08) + i * (w * 0.84 / 5)
            d.polygon([(sx, Y(0.30)), (sx + w * 0.84 / 5, Y(0.30)), (sx + w * 0.84 / 5 - 4, Y(0.46)), (sx + 4, Y(0.46))],
                      fill=RED if i % 2 == 0 else WHITE, outline=LINE, width=2)
        d.rectangle([X(0.45), Y(0.62), X(0.55), y1], fill=(120, 140, 160), outline=LINE, width=2)
        d.rectangle([X(0.14), Y(0.56), X(0.34), Y(0.82)], fill=(200, 216, 228), outline=LINE, width=2)
        d.rectangle([X(0.66), Y(0.56), X(0.86), Y(0.82)], fill=(200, 216, 228), outline=LINE, width=2)
        for tx in (0.20, 0.50, 0.74):
            d.polygon([(X(tx), Y(0.58)), (X(tx + 0.09), Y(0.58)), (X(tx + 0.045), Y(0.70))], fill=RED, outline=INK, width=2)
            d.ellipse([X(tx + 0.038), Y(0.595), X(tx + 0.052), Y(0.62)], fill=WHITE)
        for gx in (0.18, 0.74):
            d.rectangle([X(gx), Y(0.70), X(gx + 0.09), Y(0.98)], fill=(150, 60, 50), outline=INK, width=2)
            d.arc([X(gx + 0.02), Y(0.62), X(gx + 0.07), Y(0.74)], 180, 360, fill=(150, 60, 50), width=2)
    elif kind == "parliament":
        d.rectangle([x0, y0, x1, y1], fill=(170, 200, 225), outline=LINE, width=2)
        d.rectangle([x0, Y(0.88), x1, y1], fill=(96, 148, 96))
        cx = X(0.42)
        for twd, ty in [(0.30, 0.88), (0.24, 0.72), (0.18, 0.56), (0.12, 0.40)]:
            d.rectangle([cx - w * twd / 2, Y(ty - 0.16), cx + w * twd / 2, Y(ty)], fill=(228, 222, 202), outline=LINE, width=2)
        d.line([cx, Y(0.24), cx, Y(0.06)], fill=INK, width=2)
        d.rectangle([cx, Y(0.06), cx + w * 0.11, Y(0.17)], fill=RED, outline=INK, width=2)
        d.rectangle([X(0.62), Y(0.58), X(0.90), Y(0.88)], fill=(214, 206, 186), outline=LINE, width=2)
        d.polygon([(X(0.60), Y(0.58)), (X(0.76), Y(0.46)), (X(0.92), Y(0.58))], fill=(120, 110, 92), outline=INK, width=2)
    elif kind == "bars":
        d.rectangle([x0, y0, x1, y1], fill=(244, 238, 220), outline=LINE, width=2)
        for i, frac in enumerate([0.95, 0.22, 0.08]):
            by = y0 + h * (0.16 + i * 0.28)
            d.rectangle([X(0.10), by + 1, X(0.10) + w * 0.78 * frac, by + 9],
                        fill=RED if i == 2 else NAVY2, outline=INK, width=2)
        ax, ay = X(0.10) + w * 0.78 * 0.08 + 8, y0 + h * 0.72 + 5
        d.polygon([(ax, ay - 5), (ax + 10, ay - 5), (ax + 5, ay + 5)], fill=RED, outline=INK, width=2)
    elif kind == "tanker":
        d.rectangle([x0, y0, x1, y1], fill=(84, 148, 186), outline=LINE, width=2)
        d.rectangle([x0, Y(0.62), x1, y1], fill=(44, 98, 148))
        d.polygon([(X(0.08), Y(0.48)), (X(0.88), Y(0.60)), (X(0.78), Y(0.76)), (X(0.18), Y(0.64))],
                  fill=(150, 40, 34), outline=INK, width=2)
        d.rectangle([X(0.66), Y(0.36), X(0.79), Y(0.60)], fill=WHITE, outline=LINE, width=2)
        d.rectangle([X(0.70), Y(0.26), X(0.75), Y(0.36)], fill=(60, 60, 66), outline=INK, width=2)
        d.ellipse([X(0.68), Y(0.10), X(0.80), Y(0.26)], fill=(120, 122, 126), outline=INK, width=2)
        for wx in (0.06, 0.30, 0.55, 0.82):
            d.arc([X(wx), Y(0.78), X(wx + 0.14), Y(0.94)], 180, 360, fill=WHITE, width=2)
        d.ellipse([X(0.12), Y(0.82), X(0.46), Y(0.95)], fill=(24, 34, 44), outline=INK, width=2)
    elif kind == "court":
        d.rectangle([x0, y0, x1, y1], fill=(232, 224, 200), outline=LINE, width=2)
        d.polygon([(X(0.08), Y(0.30)), (X(0.5), Y(0.08)), (X(0.92), Y(0.30))], fill=NAVY, outline=INK, width=2)
        d.ellipse([X(0.47), Y(0.20), X(0.53), Y(0.28)], fill=(255, 205, 90), outline=INK, width=2)
        for i in range(4):
            cxp = X(0.16 + i * 0.20)
            d.rectangle([cxp, Y(0.34), cxp + w * 0.08, Y(0.78)], fill=WHITE, outline=LINE, width=2)
        d.rectangle([X(0.46), Y(0.52), X(0.54), Y(0.78)], fill=NAVY, outline=INK, width=2)
        d.rectangle([X(0.10), Y(0.78), X(0.90), Y(0.85)], fill=NAVY, outline=INK, width=2)
        d.rectangle([X(0.06), Y(0.85), X(0.94), Y(0.93)], fill=NAVY, outline=INK, width=2)
    elif kind == "eu":
        d.rectangle([x0, y0, x1, y1], fill=NAVY2, outline=LINE, width=2)
        for i in range(12):
            a = i * math.pi / 6
            sx, sy = X(0.5) + math.cos(a) * w * 0.30, Y(0.42) + math.sin(a) * h * 0.32
            d.ellipse([sx - 3.5, sy - 3.5, sx + 3.5, sy + 3.5], fill=(255, 205, 40), outline=(180, 140, 10), width=1)
        d.ellipse([X(0.26), Y(0.66), X(0.74), Y(0.88)], fill=(16, 30, 58), outline=(255, 205, 40), width=2)
        for cxp in (0.34, 0.58):
            d.rectangle([X(cxp), Y(0.48), X(cxp + 0.08), Y(0.62)], fill=(90, 110, 150), outline=INK, width=2)
        d.line([X(0.44), Y(0.52), X(0.56), Y(0.60)], fill=RED, width=3)
        d.line([X(0.44), Y(0.60), X(0.56), Y(0.52)], fill=RED, width=3)
    elif kind == "strike":
        d.rectangle([x0, y0, x1, y1], fill=(240, 234, 214), outline=LINE, width=2)
        d.rectangle([X(0.06), Y(0.46), X(0.94), Y(0.94)], fill=(102, 102, 110), outline=INK, width=2)
        for i in range(3):
            rx = X(0.06 + i * 0.30)
            d.polygon([(rx, Y(0.46)), (rx + w * 0.16, Y(0.30)), (rx + w * 0.30, Y(0.46))], fill=(80, 80, 88), outline=INK, width=2)
        d.rectangle([X(0.80), Y(0.16), X(0.86), Y(0.40)], fill=(80, 80, 88), outline=INK, width=2)
        for i in range(4):
            d.rectangle([X(0.14 + i * 0.20), Y(0.58), X(0.22 + i * 0.20), Y(0.72)], fill=(210, 216, 222), outline=INK, width=2)
        for px in (0.24, 0.47, 0.70):
            d.line([X(px), Y(0.96), X(px), Y(0.66)], fill=(70, 56, 40), width=2)
            d.rectangle([X(px - 0.07), Y(0.48), X(px + 0.07), Y(0.66)], fill=WHITE, outline=RED, width=2)
            d.line([X(px - 0.05), Y(0.57), X(px + 0.05), Y(0.57)], fill=RED, width=2)
    elif kind == "chess":
        d.rectangle([x0, y0, x1, y1], fill=(244, 238, 220), outline=LINE, width=2)
        sq = w / 8
        for r in range(2):
            for c in range(8):
                d.rectangle([x0 + c * sq, Y(0.78) + r * h * 0.11, x0 + (c + 1) * sq, Y(0.78) + (r + 1) * h * 0.11],
                            fill=(60, 44, 30) if (r + c) % 2 else (240, 228, 196), outline=LINE, width=1)
        kx, ky, ks = X(0.30), Y(0.06), h * 0.74
        kp = [(0.30, 1.00), (0.30, 0.72), (0.24, 0.52), (0.30, 0.34), (0.40, 0.18), (0.50, 0.06),
              (0.58, 0.02), (0.60, 0.12), (0.56, 0.22), (0.68, 0.30), (0.78, 0.44), (0.74, 0.54),
              (0.60, 0.50), (0.54, 0.62), (0.62, 0.82), (0.64, 1.00)]
        d.polygon([(kx + (px - 0.5) * ks * 0.9, ky + py * ks) for px, py in kp], fill=(40, 32, 24), outline=INK, width=2)
        d.ellipse([kx + ks * 0.02, ky + ks * 0.24, kx + ks * 0.08, ky + ks * 0.30], fill=(244, 238, 220))
        gx, gy, gs = X(0.68), Y(0.06), h * 0.74
        d.rectangle([gx - gs * 0.045, gy, gx + gs * 0.045, gy + gs * 0.16], fill=WHITE, outline=INK, width=2)
        d.rectangle([gx - gs * 0.10, gy + gs * 0.05, gx + gs * 0.10, gy + gs * 0.11], fill=WHITE, outline=INK, width=2)
        d.polygon([(gx - gs * 0.22, gy + gs * 0.42), (gx - gs * 0.18, gy + gs * 0.26), (gx - gs * 0.08, gy + gs * 0.36),
                   (gx, gy + gs * 0.24), (gx + gs * 0.08, gy + gs * 0.36), (gx + gs * 0.18, gy + gs * 0.26),
                   (gx + gs * 0.22, gy + gs * 0.42)], fill=WHITE, outline=INK, width=2)
        d.rectangle([gx - gs * 0.20, gy + gs * 0.42, gx + gs * 0.20, gy + gs * 0.50], fill=WHITE, outline=INK, width=2)
        d.polygon([(gx - gs * 0.16, gy + gs * 0.50), (gx + gs * 0.16, gy + gs * 0.50),
                   (gx + gs * 0.24, gy + gs * 0.88), (gx - gs * 0.24, gy + gs * 0.88)], fill=WHITE, outline=INK, width=2)
        d.rectangle([gx - gs * 0.26, gy + gs * 0.88, gx + gs * 0.26, gy + gs * 0.97], fill=WHITE, outline=INK, width=2)
    elif kind == "stocks":
        d.rectangle([x0, y0, x1, y1], fill=(226, 236, 224), outline=LINE, width=2)
        for (bx, bw, bh) in [(0.04, 0.12, 0.42), (0.20, 0.10, 0.60), (0.34, 0.13, 0.36),
                             (0.52, 0.10, 0.52), (0.66, 0.12, 0.40), (0.82, 0.12, 0.56)]:
            d.rectangle([X(bx), Y(1 - bh), X(bx + bw), y1], fill=(150, 168, 150), outline=INK, width=2)
        pts = [(X(0.08), Y(0.82)), (X(0.32), Y(0.68)), (X(0.55), Y(0.74)), (X(0.86), Y(0.18))]
        d.line(pts, fill=(30, 140, 60), width=4)
        d.polygon([(X(0.86), Y(0.10)), (X(0.75), Y(0.24)), (X(0.90), Y(0.28))], fill=(30, 140, 60), outline=INK, width=2)
    elif kind == "jets":
        d.rectangle([x0, y0, x1, y1], fill=(168, 198, 228), outline=LINE, width=2)
        d.rectangle([x0, Y(0.84), x1, y1], fill=(70, 130, 170))
        for (jx, jy, s) in [(0.26, 0.26, 1.0), (0.52, 0.44, 0.8), (0.72, 0.22, 0.7)]:
            cx, cy = X(jx), Y(jy)
            d.polygon([(cx + 15 * s, cy), (cx - 6 * s, cy - 3 * s), (cx - 12 * s, cy - 8 * s), (cx - 9 * s, cy),
                       (cx - 12 * s, cy + 8 * s), (cx - 6 * s, cy + 3 * s)], fill=NAVY, outline=INK, width=2)
            d.line([cx - 13 * s, cy + 5 * s, cx - 26 * s, cy + 9 * s], fill=WHITE, width=2)
        d.polygon([(X(0.80), Y(0.60)), (X(0.86), Y(0.54)), (X(0.90), Y(0.64)),
                   (X(0.87), Y(0.82)), (X(0.81), Y(0.80))], fill=(70, 140, 90), outline=INK, width=2)
    if overlay:
        overlay_bar(x0, y1, x1, overlay[0], overlay[1] if len(overlay) > 1 else 12)


# ---------------- masthead ----------------
d.rectangle([0, 0, SIZE, 24], fill=NAVY)
d.text((14, 5), "THE WORLD IN ONE DAY", font=F(SANS_B, 13), fill=GOLD_L)
t = "49 STORIES · 9 REGIONS"
d.text((SIZE - 14 - tw(t, F(SANS_B, 13)), 5), t, font=F(SANS_B, 13), fill=GOLD_L)

mast = F(SERIF_B, 46)
mt = "Friday 27 November 2026"
d.text(((SIZE - tw(mt, mast)) / 2, 30), mt, font=mast, fill=NAVY)
deck = "Kuwait drone strike kills two Italians, Iran blamed · Thanksgiving storm cuts power to 961,000 · Ten killed in Gaza"
df = F(SERIF_I, 13.5)
d.text(((SIZE - tw(deck, df)) / 2, 84), deck, font=df, fill=RED)

regions = [("EUROPE 12", NAVY2), ("E. ASIA 6", (90, 60, 150)), ("AFRICA 6", (160, 110, 30)),
           ("S/SE ASIA 6", (30, 120, 110)), ("MIDDLE EAST 6", (150, 50, 90)), ("OCEANIA 5", (40, 110, 160)),
           ("N. AMERICA 4", RED), ("GLOBAL 3", (70, 70, 70)), ("LATIN AM. 1", (30, 130, 70))]
assert sum(int(r.split()[-1]) for r, _ in regions) == 49
cf = F(SANS_B, 10.5)
total = sum(tw(r, cf) + 18 for r, _ in regions) + 6 * (len(regions) - 1)
cx = (SIZE - total) / 2
for r, col in regions:
    w = tw(r, cf) + 18
    d.rounded_rectangle([cx, 106, cx + w, 124], 8, fill=col)
    d.text((cx + 9, 109), r, font=cf, fill=WHITE)
    cx += w + 6

d.rectangle([0, 130, SIZE, 150], fill=NAVY)
utc = [("00:26", "Chess Game 3 drawn"), ("01:00", "NZ final count"), ("01:30", "EU: no deal"),
       ("03:07", "Amazon strikes"), ("11:00", "Black Friday opens"), ("14:30", "Wall St opens")]
d.text((14, 134), "THE DAY IN UTC", font=F(SANS_B, 11), fill=GOLD_L)
ux = 140
for tm, lab in utc:
    d.text((ux, 134), tm, font=F(SANS_B, 11), fill=GOLD_L)
    ux += tw(tm, F(SANS_B, 11)) + 5
    d.text((ux, 135), lab, font=F(SANS_R, 10), fill=WHITE)
    ux += tw(lab, F(SANS_R, 10)) + 16

# ---------------- leads + numbers (polish 1 + 2) ----------------
LX0, LY0, LH = 12, 158, 214
NUMW = 218
LEADW = (SIZE - 24 - NUMW - 8) / 3
leads = [
    (1, "KUWAIT CITY", "DRONE STRIKE", "drone", ("2 KILLED", 13),
     "Kuwait says Iranian drone killed two Italians",
     "Two technicians die at an air-defence site Thu night 26 Nov; Tehran denies any role. Wires Fri.",
     "WHY IT MATTERS — First deadly spillover of the Iran war onto a Gulf ally.", "Reuters · BBC", "CLAIM"),
    (2, "NEW YORK", "STORM", "storm", ("961,000 WITHOUT POWER", 11),
     "Thanksgiving storm cuts power to 961,000 at peak",
     "961,000 lose power at Thu peak; 908,000 still out Fri 02:56 GMT as flights are hit.",
     "WHY IT MATTERS — Holiday travel chaos; outages run into Friday.", "Reuters · PowerOutage.us", "REPORTED"),
    (3, "GAZA CITY", "STRIKES", "gaza", ("10 KILLED THU", 12),
     "Israeli strikes kill 10 Thu; fresh shelling Fri",
     "Strikes Thu 26 Nov kill 10; fresh shelling injures civilians Fri. Hamas weighs reply.",
     "WHY IT MATTERS — Strikes strain the ceasefire; conditions worsen for the displaced.", "Reuters · Wafa", "REPORTED"),
]
kf = F(SANS_B, 10)
hf = F(SERIF_B, 15.5)
bf = F(SANS_R, 10)
sf = F(SANS_R, 9)
bff = F(SANS_B, 8)
for i, (n, city, kick, kind, ovl, head, body, why, src, bdg) in enumerate(leads):
    x0 = LX0 + i * (LEADW + 6)
    x1 = x0 + LEADW
    d.rectangle([x0, LY0, x1, LY0 + LH], fill=PAPER, outline=LINE, width=1)
    d.text((x0 + 7, LY0 + 4), city, font=kf, fill=NAVY)
    d.text((x1 - 7 - tw(kick, kf), LY0 + 4), kick, font=kf, fill=RED)
    scene(x0 + 1, LY0 + 19, x1 - 1, LY0 + 78, kind, overlay=ovl)
    pin(x1 - 13, LY0 + 30, n)
    y = draw_lines(x0 + 7, LY0 + 82, wrap(head, hf, LEADW - 14, 3), hf, INK, 18)
    y = draw_lines(x0 + 7, y + 1, wrap(body, bf, LEADW - 14, 3), bf, (50, 48, 44), 12)
    draw_lines(x0 + 7, y + 1, wrap(why, F(SANS_R, 9), LEADW - 14, 2), F(SANS_R, 9), RED, 11)
    d.text((x0 + 7, LY0 + LH - 16), src, font=sf, fill=GREY)
    badge(x1 - 7 - (tw(bdg, bff) + 10), LY0 + LH - 17, bdg, bff)

nx0 = SIZE - 12 - NUMW
d.rectangle([nx0, LY0, nx0 + NUMW, LY0 + LH], fill=NAVY)
d.text((nx0 + 10, LY0 + 7), "THE DAY IN NUMBERS", font=F(SANS_B, 11), fill=GOLD_L)
lead_stats = [("961,000", "without power at storm peak Thu"), ("2", "killed in the Kuwait drone attack"),
              ("10", "killed in Gaza strikes Thu")]
other_stats = [("$12.9bn", "Black Friday online sales FORECAST"),
               ("7,000t", "of diesel aboard the tanker off Ibiza"), ("€45bn", "Ukraine loan splitting EU leaders"),
               ("65/130", "NZ coalition seats, one short"), ("77,000", "UK net migration, lowest since 1997")]
sy = LY0 + 25
for num, lab in lead_stats:
    d.text((nx0 + 10, sy), num, font=F(SERIF_B, 20), fill=WHITE)
    d.text((nx0 + 10, sy + 20), lab, font=F(SANS_R, 8.5), fill=(215, 222, 238))
    sy += 29
d.line([nx0 + 10, sy + 1, nx0 + NUMW - 10, sy + 1], fill=GOLD, width=1)
sy += 5
for num, lab in other_stats:
    d.text((nx0 + 10, sy), num, font=F(SERIF_B, 12.5), fill=(225, 230, 242))
    d.text((nx0 + 10, sy + 13), lab, font=F(SANS_R, 7.8), fill=(185, 194, 214))
    sy += 19

# ---------------- mediums (polish 3: two-line decks) ----------------
MY0 = LY0 + LH + 8
MH = 108
MW = (SIZE - 24 - 4 * 6) / 5
mediums = [
    (4, "NEW YORK", "SHOPPING", "sale", "Black Friday opens: $12.9bn day ahead",
     "Adobe forecasts a record day; no tally yet. Fri.",
     "Forecast only — sales tally lands after weekend.", "Adobe · NRF", "FORECAST"),
    (5, "WELLINGTON", "ELECTION", "parliament", "NZ coalition falls one seat short: 65 of 130",
     "Final count Fri: one seat short.",
     "65 of 130 seats; Elections NZ official count.", "Elections NZ · Reuters", "OFFICIAL"),
    (6, "LONDON", "MIGRATION", "bars", "UK net migration at lowest since 1997",
     "ONS Thu 26 Nov: 77,000 net inflow.",
     "Lowest since 1997 on ONS data.", "ONS · Reuters", "OFFICIAL"),
    (7, "IBIZA", "DISASTER", "tanker", "Tanker capsizes off Ibiza with 7,000t diesel",
     "Wed night capsize; salvage Fri.",
     "7,000t diesel aboard; salvage under way Fri.", "Reuters · BBC", "CONFIRMED"),
    (8, "PARIS", "TRIAL", "court", "Depardieu to stand trial over 2018 rape claim",
     "Court ruling Thu 26 Nov orders trial.",
     "2018 allegation; trial ordered Thu.", "Reuters · BBC", "CONFIRMED"),
    (9, "BRUSSELS", "SUMMIT", "eu", "EU leaders fail on €45bn Ukraine loan",
     "No deal Fri 01:30 on budget + loan.",
     "€1.6tn budget and €45bn loan both stalled.", "Consilium · Reuters", "CONFIRMED"),
    (10, "BERLIN", "LABOUR", "strike", "Amazon workers strike in 20+ countries",
     "Walkouts Fri across 20+ countries.",
     "UNI Global coordinated action Fri.", "UNI Global · Sky", "CONFIRMED"),
    (11, "GENEVA", "CHESS", "chess", "Gukesh–Sindarov draw Game 3, level 1.5–1.5",
     "Played Thu 26 Nov; Fri rest day.",
     "Level 1.5–1.5 after Game 3 draw.", "ChessBase · FIDE", "CONFIRMED"),
    (12, "SHANGHAI", "MARKETS", "stocks", "China stocks surge Friday on Beijing pledge",
     "+3.7% Fri on Beijing support pledge.",
     "Beijing support pledge lifts Friday trade.", "Reuters", "CONFIRMED"),
    (13, "TAIPEI", "DEFENCE", "jets", "China sends 30 warplanes on eve of Taiwan vote",
     "30 warplanes Fri on eve of vote.",
     "Taiwan MND count; vote follows Fri.", "Reuters · MND", "CONFIRMED"),
]
mhf = F(SERIF_B, 10.5)
mdf = F(SANS_R, 7.8)
for i, (n, city, kick, kind, head, dek1, dek2, src, bdg) in enumerate(mediums):
    r, c = divmod(i, 5)
    x0 = 12 + c * (MW + 6)
    y0 = MY0 + r * (MH + 6)
    x1 = x0 + MW
    d.rectangle([x0, y0, x1, y0 + MH], fill=PAPER, outline=LINE, width=1)
    d.text((x0 + 5, y0 + 3), city, font=F(SANS_B, 8.5), fill=NAVY)
    d.text((x1 - 5 - tw(kick, F(SANS_B, 8.5)), y0 + 3), kick, font=F(SANS_B, 8.5), fill=RED)
    scene(x0 + 1, y0 + 15, x1 - 1, y0 + 49, kind)
    pin(x1 - 10, y0 + 23, n, r=7)
    yy = draw_lines(x0 + 5, y0 + 52, wrap(head, mhf, MW - 10, 2), mhf, INK, 11.5)
    dek = dek1 + " " + dek2
    draw_lines(x0 + 5, yy + 1, wrap(dek, mdf, MW - 10, 2), mdf, (50, 48, 44), 9.5)
    d.text((x0 + 5, y0 + MH - 11), src, font=F(SANS_R, 7.5), fill=GREY)
    badge(x1 - 5 - (tw(bdg, F(SANS_B, 7)) + 9), y0 + MH - 13, bdg, F(SANS_B, 7))

# ---------------- briefs + map (polish 5: bigger map pins) ----------------
BY0 = MY0 + 2 * MH + 6 + 14
d.text((12, BY0 - 13), "ALSO ON FRIDAY 27 NOVEMBER — 36 MORE STORIES", font=F(SANS_B, 11), fill=NAVY)
briefs = [
    "Kyiv — Russia launches 155 drones; 110 downed (Ukrinform)",
    "Christchurch — NZ 246/5 at stumps, Latham 59 (ESPNcricinfo)",
    "Hong Kong — Ferry hits Tsing Yi dock; 22–24 hurt (SCMP)",
    "Jakarta — Police arrest 3 over share scheme (Reuters)",
    "Ludza — Drone briefly violates Latvian airspace (Reuters)",
    "Rome — UN lists 16 hunger hotspots; Sudan risk (WFP)",
    "Detroit — Three NFL thrillers decided late (Elias)",
    "Washington — Hackers breach Air Force Cloud One (Reuters)",
    "Istanbul — Erdogan completes Mecca defence pact (Reuters)",
    "Ein al-Tina — IDF strikes Hezbollah rockets overnight (IDF)",
    "Lusaka — Zambia holds rate at 10.75% (Reuters)",
    "Nairobi — Kenya Airways seeks $1.5bn investor (Reuters)",
    "Tokyo — Core CPI +2.9%, fastest in 16 months (Reuters)",
    "Seoul — S Korea repatriates 6 N Korean fishermen (Reuters)",
    "Tokyo — Senate rejects censure 124–120 (Xinhua)",
    "New Delhi — India–US trade deal near done, Goyal says (Reuters)",
    "Mumbai — VW drags rivals into $1.2bn tax fight (Reuters)",
    "New Delhi — SEBI examines Tata–APL Apollo deal (Reuters)",
    "Kuala Lumpur — AirAsia delays salaries to month-end (Reuters)",
    "Canberra — Australia sanctions 2 over arson attacks (Reuters)",
    "Kyiv — Zelensky: strikes coordinated with partners (BBC)",
    "Rome — Ex-police chief's suicide note released (Reuters)",
    "Nairobi — Ex-governor Obado jailed 25 years (Nairobi News)",
    "Mombasa — Mackenzie convicted over 123 deaths (NTV)",
    "Lubero — Uganda to pull troops from DRC in 2 wks (Daily Express)",
    "Johannesburg — Power cut halts OR Tambo terminal (Sowetan)",
    "Canberra — Australia passes 20% gas reservation law (Reuters)",
    "Hanoi — CPTPP opens talks with UAE, Indonesia, PH (Reuters)",
    "Baghdad — Trump backs Iraqi PM's authority drive (Reuters)",
    "Rio — Police arrest 'Capitão Léo' over homicides (Jornal RJ)",
    "Doha — Bangladesh A post 232/8 in Rising Stars SF (Geo Super)",
    "London — Cyber incident knocks UK benefits offline (Reuters)",
    "Berlin — Bundestag passes €556bn budget 317–260 (Reuters)",
    "London — Tube strike: Friday disruption to 18:00 (TfL/RMT)",
    "Brisbane — England rout Australia for 108 in T20 (Reuters)",
    "Taiz — Strike kills 11, Houthi media say; authority denies (AP)",
]
assert len(briefs) == 36, len(briefs)
MAPW = 380
BFW = SIZE - 24 - MAPW - 10
COLW = BFW / 2
blf = F(SANS_R, 8.5)
bnf = F(SANS_B, 8.5)
rows = (len(briefs) + 1) // 2
ROW_H = 14.6
for i, txt in enumerate(briefs):
    col = 0 if i < rows else 1
    row = i if i < rows else i - rows
    x = 12 + col * COLW
    y = BY0 + 2 + row * ROW_H
    d.text((x, y), str(14 + i), font=bnf, fill=RED)
    t = txt
    while tw(t, blf) > COLW - 26 and len(t) > 10:
        t = t[:-1]
    if t != txt:
        t = t.rstrip() + "…"
    d.text((x + 22, y), t, font=blf, fill=INK)

mx0 = SIZE - 12 - MAPW
my0 = BY0 - 2
my1 = BY0 + rows * ROW_H + 6
d.rectangle([mx0, my0, mx0 + MAPW, my1], fill=OCEAN, outline=LINE, width=2)
d.rectangle([mx0, my0, mx0 + MAPW, my0 + 20], fill=NAVY)
d.text((mx0 + 9, my0 + 4), "WHERE IT HAPPENED", font=F(SANS_B, 10), fill=GOLD_L)
t = "pins = story numbers"
d.text((mx0 + MAPW - 9 - tw(t, F(SANS_R, 8)), my0 + 5), t, font=F(SANS_R, 8), fill=(200, 208, 224))
mw = MAPW - 16
ox = mx0 + 8
MAPH = my1 - my0 - 44
map_y0 = my0 + 26


def MP(lon, lat):
    return (ox + (lon + 180) / 360 * mw, map_y0 + (84 - lat) / 144 * MAPH)


CONTINENTS = [
    [(-168, 65), (-150, 60), (-140, 66), (-130, 70), (-115, 68), (-100, 69), (-90, 65), (-82, 66),
     (-78, 60), (-80, 50), (-84, 46), (-80, 42), (-75, 38), (-76, 34), (-81, 28), (-84, 29), (-92, 29),
     (-97, 26), (-96, 19), (-90, 21), (-87, 16), (-83, 9), (-79, 9), (-84, 11), (-92, 14), (-97, 17),
     (-104, 20), (-110, 24), (-114, 30), (-118, 34), (-122, 38), (-124, 46), (-130, 54), (-140, 60), (-155, 58)],
    [(-46, 60), (-42, 66), (-50, 70), (-55, 74), (-48, 79), (-30, 82), (-20, 78), (-25, 70), (-34, 64), (-42, 60)],
    [(-78, 7), (-72, 12), (-64, 10), (-55, 6), (-50, 0), (-44, -3), (-35, -8), (-39, -14), (-42, -23),
     (-49, -28), (-54, -34), (-62, -39), (-65, -45), (-68, -52), (-71, -54), (-73, -46), (-72, -35),
     (-70, -22), (-75, -15), (-80, -6), (-80, 1), (-78, 4)],
    [(-6, 35), (3, 37), (10, 37), (15, 32), (25, 32), (32, 31), (35, 24), (38, 20), (41, 12), (48, 11),
     (51, 10), (46, 2), (40, -6), (37, -14), (34, -22), (31, -29), (25, -34), (18, -33), (14, -24),
     (12, -16), (13, -10), (9, 0), (6, 4), (-2, 5), (-8, 5), (-13, 8), (-17, 15), (-17, 22), (-15, 28), (-9, 32)],
    [(44, -13), (49, -16), (49, -23), (46, -25), (44, -20)],
    [(-9, 37), (-9, 43), (-2, 49), (1, 51), (5, 53), (8, 55), (14, 54), (21, 56), (28, 59), (30, 64),
     (35, 66), (45, 68), (60, 69), (75, 72), (95, 76), (113, 73), (128, 72), (145, 72), (165, 69),
     (180, 66), (162, 60), (160, 53), (155, 59), (142, 55), (138, 46), (132, 43), (129, 36), (122, 39),
     (120, 34), (121, 28), (116, 23), (108, 21), (106, 16), (105, 9), (101, 12), (98, 12), (92, 21),
     (87, 21), (80, 13), (77, 8), (73, 18), (68, 23), (61, 25), (56, 26), (51, 28), (48, 30), (52, 25),
     (59, 22), (55, 17), (45, 12), (40, 15), (36, 33), (30, 36), (27, 40), (23, 36), (20, 40), (16, 39),
     (12, 44), (7, 44), (3, 42), (0, 39), (-6, 36)],
    [(5, 58), (8, 63), (13, 67), (18, 69), (25, 71), (31, 70), (28, 63), (24, 60), (20, 56), (12, 56), (7, 57)],
    [(-5, 50), (0, 51), (0, 53), (-2, 56), (-5, 58), (-5, 54)],
    [(-10, 52), (-6, 52), (-8, 55), (-10, 54)],
    [(-22, 64), (-15, 64), (-16, 66), (-22, 65)],
    [(130, 31), (135, 34), (139, 36), (141, 39), (140, 37), (136, 35), (132, 33)],
    [(140, 42), (144, 44), (141, 42)],
    [(95, 5), (100, 0), (106, -6), (101, -2), (98, 2)],
    [(106, -6), (114, -8), (108, -8)],
    [(109, 1), (117, 3), (119, 1), (113, -3), (110, -2)],
    [(119, 0), (123, 0), (121, -3), (119, -2)],
    [(131, -1), (141, -3), (150, -9), (142, -7), (133, -4)],
    [(120, 18), (122, 14), (120, 14)],
    [(122, 7), (126, 7), (122, 6)],
    [(80, 9), (82, 8), (81, 6)],
    [(120, 23), (121, 25), (120, 24)],
    [(113, -22), (115, -34), (122, -34), (129, -32), (135, -35), (140, -38), (147, -38), (153, -30),
     (151, -24), (146, -19), (142, -11), (141, -17), (136, -15), (132, -11), (126, -14), (119, -20), (114, -21)],
    [(173, -35), (178, -38), (174, -41), (172, -37)],
    [(172, -41), (172, -44), (168, -46), (169, -43)],
]
for poly in CONTINENTS:
    d.polygon([MP(lon, lat) for lon, lat in poly], fill=LAND, outline=NAVY2)
of = F(SANS_B, 7.5)
for lab, (lon, lat) in [("PACIFIC", (-152, -6)), ("ATLANTIC", (-12, -8)), ("INDIAN", (82, -20))]:
    px, py = MP(lon, lat)
    d.text((px - tw(lab, of) / 2, py), lab, font=of, fill=(80, 110, 150))

pinpos = {1: ((48.0, 29.4), (14, -9)), 2: ((-77.5, 42.8), (-17, -8)), 3: ((34.5, 31.5), (-6, 21)),
          4: ((-74.0, 40.7), (15, 6)), 5: ((174.8, -41.3), (-18, 7)), 6: ((-0.1, 51.5), (-18, -14)),
          7: ((1.4, 38.9), (-4, 23)), 8: ((2.35, 48.85), (-20, 4)), 9: ((4.35, 50.85), (5, -18)),
          10: ((13.4, 52.5), (18, -8)), 11: ((6.14, 46.2), (-21, 19)), 12: ((121.5, 31.2), (-13, -13)),
          13: ((121.6, 25.0), (16, 9))}
for n, ((lon, lat), (dx, dy)) in pinpos.items():
    tx, ty = MP(lon, lat)
    px, py = tx + dx, ty + dy
    if dx or dy:
        d.line([tx, ty, px, py], fill=RED, width=1)
        d.ellipse([tx - 1.8, ty - 1.8, tx + 1.8, ty + 1.8], fill=RED)
    pin(px, py, n, r=10.5)
d.text((mx0 + 9, my1 - 14), "Pins 1–13 = lead & medium stories · red dot = exact city",
       font=F(SANS_R, 7.5), fill=NAVY2)

# ---------------- DATE CHECK (polish 4: LEFT OUT first) + footer ----------------
DY = my1 + 8
d.rectangle([12, DY, SIZE - 12, DY + 50], outline=RED, width=2)
d.text((20, DY + 5), "DATE CHECK", font=F(SANS_B, 10), fill=RED)
dc = ("LEFT OUT (earlier dates): Bangkok refinery blast Thu 26 Nov · Macy's parade postponed Wed 25 Nov · "
      "Cairo tanker fire Wed 25 Nov · Hobart stadium cost first ABC 24 Nov · Trump GDP probe Thu 26 Nov · "
      "ECB De Cos pick Thu 26 Nov · Kim nuclear KCNA Thu 26 Nov · HK fire anniversary Thu 26 Nov. "
      "Seven consensus stories show their true dates on each card: Kuwait Thu night · Gaza toll Thu · "
      "storm Thu, 908,000 out Fri 02:56 GMT · UK migration Thu · Ibiza Wed night · Depardieu Thu · chess Thu. "
      "All other stories happened or were first reported Fri 27 Nov 2026 (any time zone).")
draw_lines(20, DY + 18, wrap(dc, F(SANS_R, 9), SIZE - 40, 3), F(SANS_R, 9), INK, 10.5)
fy = DY + 56
d.text((12, fy), "HOW SURE:  OFFICIAL = official act/data · CONFIRMED = 2+ outlets · REPORTED = attributed · CLAIM = one side's account · FORECAST = scheduled, no result yet",
       font=F(SANS_B, 8.5), fill=NAVY)
d.text((12, fy + 13), "Sources: Reuters · BBC · AP · ONS · Adobe · Elections NZ · Consilium · WFP · ESPNcricinfo — Scenes are drawn illustrations, not photographs.",
       font=F(SANS_R, 8.5), fill=GREY)

img.save(OUT, optimize=True)
print("saved", OUT, os.path.getsize(OUT), "bytes")
