#!/usr/bin/env python3
"""news-image-20261127 v4 — render from scratch (PIL). 1024x1024 PNG."""
from PIL import Image, ImageDraw, ImageFont
import textwrap, os

W = H = 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

CREAM = (246, 240, 224); PAPER = (252, 249, 240); NAVY = (13, 32, 64)
NAVY2 = (22, 52, 96); RED = (168, 38, 32); GOLD = (201, 149, 40)
INK = (26, 26, 26); GREY = (90, 86, 76); LINE = (60, 56, 48)
WHITE = (255, 255, 255)

SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF_R = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SERIF_I = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
SANS_R = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"

def F(path, size): return ImageFont.truetype(path, size)

img = Image.new("RGB", (W, H), CREAM)
d = ImageDraw.Draw(img)

def tw(text, font):
    b = d.textbbox((0, 0), text, font=font); return b[2] - b[0]

def wrap(text, font, maxw, maxlines=3):
    words = text.split(); lines = []; cur = ""
    for w in words:
        t = (cur + " " + w).strip()
        if tw(t, font) <= maxw: cur = t
        else:
            if cur: lines.append(cur)
            cur = w
    if cur: lines.append(cur)
    return lines[:maxlines]

def draw_lines(x, y, lines, font, fill, lh):
    for ln in lines:
        d.text((x, y), ln, font=font, fill=fill); y += lh
    return y

BADGE = {"OFFICIAL": NAVY, "CONFIRMED": (30, 110, 60),
         "REPORTED": GOLD, "CLAIM": RED,
         "FORECAST": (120, 60, 160)}
BADGE_TXT = {"CONFIRMED": WHITE, "OFFICIAL": WHITE, "CLAIM": WHITE, "FORECAST": WHITE}

def badge(x, y, label, font):
    bg, fg = BADGE[label], BADGE_TXT.get(label, (30, 24, 8))
    w = tw(label, font) + 10
    d.rounded_rectangle([x, y, x + w, y + 13], 3, fill=bg)
    d.text((x + 5, y + 1), label, font=font, fill=fg)
    return w

def pin(cx, cy, n, r=9):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED, outline=WHITE, width=2)
    f = F(SANS_B, 10 if n < 10 else 9)
    d.text((cx - tw(str(n), f) / 2, cy - 6), str(n), font=f, fill=WHITE)

# ---------- scenes (own flat illustrations) ----------
def scene(x0, y0, x1, y1, kind):
    import math
    w, h = x1 - x0, y1 - y0
    def X(f): return x0 + w * f
    def Y(f): return y0 + h * f
    if kind == "drone":
        # desert air-defence site: radar dish, drone, blast
        d.rectangle([x0, y0, x1, y1], fill=(240, 190, 110))
        d.rectangle([x0, Y(0.58), x1, y1], fill=(214, 150, 72))
        d.ellipse([X(0.82), Y(0.06), X(0.93), Y(0.40)], fill=(255, 222, 120))
        d.polygon([(x0, y1), (X(0.30), Y(0.64)), (X(0.55), y1)], fill=(198, 130, 60))
        d.polygon([(X(0.45), y1), (X(0.74), Y(0.68)), (x1, y1)], fill=(188, 120, 54))
        # radar tower + dish (bowl)
        bx = X(0.20)
        d.polygon([(bx-3, y1), (bx, Y(0.36)), (bx+3, y1)], fill=NAVY)
        d.chord([bx-w*0.09, Y(0.08), bx+w*0.09, Y(0.44)], 0, 180, fill=NAVY)
        d.line([bx, Y(0.26), bx+w*0.055, Y(0.13)], fill=NAVY, width=2)
        d.ellipse([bx+w*0.045, Y(0.10), bx+w*0.065, Y(0.16)], fill=NAVY)
        # site building
        d.rectangle([X(0.36), Y(0.68), X(0.50), y1], fill=(122, 98, 72))
        d.rectangle([X(0.40), Y(0.76), X(0.43), Y(0.88)], fill=(62, 50, 38))
        d.rectangle([X(0.45), Y(0.76), X(0.48), Y(0.88)], fill=(62, 50, 38))
        # drone
        cx, cy = X(0.66), Y(0.28)
        d.ellipse([cx-15, cy-4, cx+15, cy+4], fill=INK)
        d.line([cx-20, cy-9, cx+20, cy-9], fill=INK, width=3)
        d.ellipse([cx-24, cy-12, cx-17, cy-7], fill=INK); d.ellipse([cx+17, cy-12, cx+24, cy-7], fill=INK)
        # blast starburst under drone
        pts = []
        for i in range(16):
            a = i * math.pi / 8
            r = 15 if i % 2 == 0 else 6.5
            pts.append((cx + math.cos(a) * r, cy + h * 0.36 + math.sin(a) * r * 0.65))
        d.polygon(pts, fill=(255, 140, 40))
        d.ellipse([cx-6, cy+h*0.36-4, cx+6, cy+h*0.36+4], fill=(255, 212, 84))
    elif kind == "gaza":
        # city skyline with smoke plumes, rubble at base
        d.rectangle([x0, y0, x1, y1], fill=(206, 178, 140))
        d.rectangle([x0, Y(0.86), x1, y1], fill=(122, 102, 82))
        blds = [(0.03, 0.13, 0.55), (0.19, 0.14, 0.76), (0.36, 0.13, 0.60),
                (0.52, 0.15, 0.86), (0.70, 0.13, 0.56), (0.86, 0.12, 0.70)]
        for i, (bx, bw, bh) in enumerate(blds):
            col = (106, 93, 81) if i % 2 == 0 else (88, 77, 67)
            d.rectangle([X(bx), Y(1-bh), X(bx+bw), Y(0.90)], fill=col)
            for wy in (0.10, 0.26, 0.42):
                if 1 - bh + wy + 0.08 < 0.90:
                    d.rectangle([X(bx+0.03), Y(1-bh+wy), X(bx+0.055), Y(1-bh+wy+0.07)], fill=(220, 205, 170))
                    d.rectangle([X(bx+bw-0.055), Y(1-bh+wy), X(bx+bw-0.03), Y(1-bh+wy+0.07)], fill=(220, 205, 170))
        # smoke plumes over buildings 2 and 4
        for (sx, sw) in [(0.26, 0.16), (0.60, 0.20)]:
            d.ellipse([X(sx), Y(0.02), X(sx+sw), Y(0.30)], fill=(96, 91, 83))
            d.ellipse([X(sx+0.02), Y(0.16), X(sx+sw-0.02), Y(0.38)], fill=(112, 106, 97))
        # rubble
        for rx in (0.10, 0.30, 0.55, 0.78):
            d.polygon([(X(rx), y1), (X(rx+0.05), Y(0.84)), (X(rx+0.10), y1)], fill=(72, 61, 49))
    elif kind == "sale":
        d.rectangle([x0, y0, x1, y1], fill=(238, 228, 200))
        d.rectangle([X(0.08), Y(0.30), X(0.92), y1], fill=(250, 246, 234), outline=LINE, width=2)
        for i in range(5):
            sx = X(0.08) + i * (w * 0.84 / 5)
            d.polygon([(sx, Y(0.30)), (sx + w*0.84/5, Y(0.30)), (sx + w*0.84/5 - 4, Y(0.46)), (sx + 4, Y(0.46))],
                      fill=RED if i % 2 == 0 else WHITE)
        # door + windows
        d.rectangle([X(0.45), Y(0.62), X(0.55), y1], fill=(120, 140, 160), outline=LINE)
        d.rectangle([X(0.14), Y(0.56), X(0.34), Y(0.82)], fill=(200, 216, 228), outline=LINE)
        d.rectangle([X(0.66), Y(0.56), X(0.86), Y(0.82)], fill=(200, 216, 228), outline=LINE)
        # SALE sign
        d.rectangle([X(0.37), Y(0.48), X(0.63), Y(0.68)], fill=RED)
        f = F(SANS_B, 13); d.text((X(0.5) - tw("SALE", f)/2, Y(0.51)), "SALE", font=f, fill=WHITE)
        # shopping bags
        for gx in (0.18, 0.74):
            d.rectangle([X(gx), Y(0.70), X(gx+0.09), Y(0.98)], fill=(150, 60, 50))
            d.arc([X(gx+0.02), Y(0.62), X(gx+0.07), Y(0.74)], 180, 360, fill=(150, 60, 50), width=2)
    elif kind == "storm":
        d.rectangle([x0, y0, x1, y1], fill=(38, 52, 84))
        d.ellipse([X(0.08), Y(0.06), X(0.56), Y(0.44)], fill=(22, 32, 56))
        d.ellipse([X(0.44), Y(0.02), X(0.94), Y(0.40)], fill=(22, 32, 56))
        d.polygon([(X(0.53), Y(0.34)), (X(0.44), Y(0.64)), (X(0.52), Y(0.64)),
                   (X(0.44), Y(0.88)), (X(0.63), Y(0.58)), (X(0.55), Y(0.58))], fill=(255, 205, 40))
        for i in range(7):
            rx = X(0.10 + i * 0.12)
            d.line([rx, Y(0.50), rx - 6, Y(0.72)], fill=(140, 180, 220), width=2)
        # skyline silhouette
        for (bx, bw, bh) in [(0.02, 0.10, 0.22), (0.14, 0.08, 0.30), (0.24, 0.11, 0.20),
                             (0.62, 0.09, 0.28), (0.73, 0.12, 0.20), (0.87, 0.10, 0.26)]:
            d.rectangle([X(bx), Y(1-bh), X(bx+bw), y1], fill=(14, 20, 36))
    elif kind == "parliament":
        # NZ Beehive: stepped cone + flag
        d.rectangle([x0, y0, x1, y1], fill=(170, 200, 225))
        d.rectangle([x0, Y(0.88), x1, y1], fill=(96, 148, 96))
        cx = X(0.42)
        tiers = [(0.30, 0.88), (0.24, 0.72), (0.18, 0.56), (0.12, 0.40)]
        for twd, ty in tiers:
            d.rectangle([cx - w*twd/2, Y(ty - 0.16), cx + w*twd/2, Y(ty)], fill=(228, 222, 202), outline=LINE)
        d.line([cx, Y(0.24), cx, Y(0.06)], fill=INK, width=2)
        d.rectangle([cx, Y(0.06), cx + w*0.11, Y(0.17)], fill=RED)
        # wing building
        d.rectangle([X(0.62), Y(0.58), X(0.90), Y(0.88)], fill=(214, 206, 186), outline=LINE)
        d.polygon([(X(0.60), Y(0.58)), (X(0.76), Y(0.46)), (X(0.92), Y(0.58))], fill=(120, 110, 92))
    elif kind == "bars":
        d.rectangle([x0, y0, x1, y1], fill=(244, 238, 220))
        for i, (lab, frac) in enumerate([("2023", 0.95), ("2025", 0.22), ("2026", 0.08)]):
            by = y0 + h * (0.16 + i * 0.28)
            d.text((x0 + 5, by), lab, font=F(SANS_R, 8), fill=INK)
            d.rectangle([X(0.26), by + 1, X(0.26) + w * 0.62 * frac, by + 9], fill=RED if i == 2 else NAVY2)
        # down arrow at end of last bar
        ax, ay = X(0.26) + w * 0.62 * 0.08 + 8, y0 + h * 0.72 + 5
        d.polygon([(ax, ay - 5), (ax + 10, ay - 5), (ax + 5, ay + 5)], fill=RED)
    elif kind == "tanker":
        d.rectangle([x0, y0, x1, y1], fill=(84, 148, 186))
        d.rectangle([x0, Y(0.62), x1, y1], fill=(44, 98, 148))
        # listing hull (bow left higher than stern)
        d.polygon([(X(0.08), Y(0.48)), (X(0.88), Y(0.60)), (X(0.78), Y(0.76)), (X(0.18), Y(0.64))], fill=(150, 40, 34))
        d.rectangle([X(0.66), Y(0.36), X(0.79), Y(0.60)], fill=WHITE, outline=LINE)
        d.rectangle([X(0.70), Y(0.26), X(0.75), Y(0.36)], fill=(60, 60, 66))
        d.ellipse([X(0.68), Y(0.10), X(0.80), Y(0.26)], fill=(120, 122, 126))
        # waves + oil slick
        for wx in (0.06, 0.30, 0.55, 0.82):
            d.arc([X(wx), Y(0.78), X(wx + 0.14), Y(0.94)], 180, 360, fill=WHITE, width=2)
        d.ellipse([X(0.12), Y(0.82), X(0.46), Y(0.95)], fill=(24, 34, 44))
    elif kind == "court":
        d.rectangle([x0, y0, x1, y1], fill=(232, 224, 200))
        d.polygon([(X(0.08), Y(0.30)), (X(0.5), Y(0.08)), (X(0.92), Y(0.30))], fill=NAVY)
        d.ellipse([X(0.47), Y(0.20), X(0.53), Y(0.28)], fill=(255, 205, 90))
        for i in range(4):
            cxp = X(0.16 + i * 0.20)
            d.rectangle([cxp, Y(0.34), cxp + w * 0.08, Y(0.78)], fill=WHITE, outline=LINE)
        d.rectangle([X(0.46), Y(0.52), X(0.54), Y(0.78)], fill=NAVY)
        d.rectangle([X(0.10), Y(0.78), X(0.90), Y(0.85)], fill=NAVY)
        d.rectangle([X(0.06), Y(0.85), X(0.94), Y(0.93)], fill=NAVY)
    elif kind == "eu":
        d.rectangle([x0, y0, x1, y1], fill=NAVY2)
        for i in range(12):
            a = i * math.pi / 6
            sx, sy = X(0.5) + math.cos(a) * w * 0.30, Y(0.46) + math.sin(a) * h * 0.36
            d.ellipse([sx - 3.5, sy - 3.5, sx + 3.5, sy + 3.5], fill=(255, 205, 40))
        # summit table
        d.ellipse([X(0.26), Y(0.68), X(0.74), Y(0.88)], fill=(16, 30, 58), outline=(255, 205, 40), width=1)
        d.rectangle([X(0.35), Y(0.40), X(0.65), Y(0.58)], fill=RED)
        f = F(SANS_B, 8); d.text((X(0.5) - tw("NO DEAL", f)/2, Y(0.44)), "NO DEAL", font=f, fill=WHITE)
    elif kind == "strike":
        d.rectangle([x0, y0, x1, y1], fill=(240, 234, 214))
        # warehouse with sawtooth roof + chimney
        d.rectangle([X(0.06), Y(0.46), X(0.94), Y(0.94)], fill=(102, 102, 110))
        for i in range(3):
            rx = X(0.06 + i * 0.30)
            d.polygon([(rx, Y(0.46)), (rx + w * 0.16, Y(0.30)), (rx + w * 0.30, Y(0.46))], fill=(80, 80, 88))
        d.rectangle([X(0.80), Y(0.16), X(0.86), Y(0.40)], fill=(80, 80, 88))
        for i in range(4):
            d.rectangle([X(0.14 + i * 0.20), Y(0.58), X(0.22 + i * 0.20), Y(0.72)], fill=(210, 216, 222))
        # picket signs
        for px in (0.24, 0.47, 0.70):
            d.line([X(px), Y(0.96), X(px), Y(0.66)], fill=(70, 56, 40), width=2)
            d.rectangle([X(px - 0.07), Y(0.48), X(px + 0.07), Y(0.66)], fill=WHITE, outline=RED, width=1)
        d.rectangle([X(0.36), Y(0.06), X(0.64), Y(0.24)], fill=WHITE, outline=RED, width=2)
        f = F(SANS_B, 9); d.text((X(0.5) - tw("STRIKE", f)/2, Y(0.09)), "STRIKE", font=f, fill=RED)
    elif kind == "chess":
        d.rectangle([x0, y0, x1, y1], fill=(244, 238, 220))
        # board band (2 rows)
        sq = w / 8
        for r in range(2):
            for c in range(8):
                d.rectangle([x0 + c * sq, Y(0.78) + r * h * 0.11, x0 + (c + 1) * sq, Y(0.78) + (r + 1) * h * 0.11],
                            fill=(60, 44, 30) if (r + c) % 2 else (240, 228, 196))
        # knight silhouette (black), facing right
        kx, ky, ks = X(0.30), Y(0.06), h * 0.74
        kp = [(0.30, 1.00), (0.30, 0.72), (0.24, 0.52), (0.30, 0.34), (0.40, 0.18), (0.50, 0.06),
              (0.58, 0.02), (0.60, 0.12), (0.56, 0.22), (0.68, 0.30), (0.78, 0.44), (0.74, 0.54),
              (0.60, 0.50), (0.54, 0.62), (0.62, 0.82), (0.64, 1.00)]
        d.polygon([(kx + (px - 0.5) * ks * 0.9, ky + py * ks) for px, py in kp], fill=(40, 32, 24))
        d.ellipse([kx + ks * 0.02, ky + ks * 0.24, kx + ks * 0.08, ky + ks * 0.30], fill=(244, 238, 220))
        # king (white) with cross
        gx, gy, gs = X(0.68), Y(0.06), h * 0.74
        d.rectangle([gx - gs * 0.045, gy, gx + gs * 0.045, gy + gs * 0.16], fill=WHITE, outline=INK)
        d.rectangle([gx - gs * 0.10, gy + gs * 0.05, gx + gs * 0.10, gy + gs * 0.11], fill=WHITE, outline=INK)
        d.polygon([(gx - gs * 0.22, gy + gs * 0.42), (gx - gs * 0.18, gy + gs * 0.26), (gx - gs * 0.08, gy + gs * 0.36),
                   (gx, gy + gs * 0.24), (gx + gs * 0.08, gy + gs * 0.36), (gx + gs * 0.18, gy + gs * 0.26),
                   (gx + gs * 0.22, gy + gs * 0.42)], fill=WHITE, outline=INK)
        d.rectangle([gx - gs * 0.20, gy + gs * 0.42, gx + gs * 0.20, gy + gs * 0.50], fill=WHITE, outline=INK)
        d.polygon([(gx - gs * 0.16, gy + gs * 0.50), (gx + gs * 0.16, gy + gs * 0.50),
                   (gx + gs * 0.24, gy + gs * 0.88), (gx - gs * 0.24, gy + gs * 0.88)], fill=WHITE, outline=INK)
        d.rectangle([gx - gs * 0.26, gy + gs * 0.88, gx + gs * 0.26, gy + gs * 0.97], fill=WHITE, outline=INK)
    elif kind == "stocks":
        d.rectangle([x0, y0, x1, y1], fill=(226, 236, 224))
        for (bx, bw, bh) in [(0.04, 0.12, 0.42), (0.20, 0.10, 0.60), (0.34, 0.13, 0.36),
                             (0.52, 0.10, 0.52), (0.66, 0.12, 0.40), (0.82, 0.12, 0.56)]:
            d.rectangle([X(bx), Y(1 - bh), X(bx + bw), y1], fill=(150, 168, 150))
        pts = [(X(0.08), Y(0.82)), (X(0.32), Y(0.68)), (X(0.55), Y(0.74)), (X(0.86), Y(0.18))]
        d.line(pts, fill=(30, 140, 60), width=4)
        d.polygon([(X(0.86), Y(0.10)), (X(0.75), Y(0.24)), (X(0.90), Y(0.28))], fill=(30, 140, 60))
        f = F(SANS_B, 11); d.text((X(0.10), Y(0.08)), "+3.7%", font=f, fill=(30, 120, 55))
    elif kind == "jets":
        d.rectangle([x0, y0, x1, y1], fill=(168, 198, 228))
        d.rectangle([x0, Y(0.84), x1, y1], fill=(70, 130, 170))
        for (jx, jy, s) in [(0.26, 0.26, 1.0), (0.52, 0.44, 0.8), (0.72, 0.22, 0.7)]:
            cx, cy = X(jx), Y(jy)
            d.polygon([(cx + 15*s, cy), (cx - 6*s, cy - 3*s), (cx - 12*s, cy - 8*s), (cx - 9*s, cy),
                       (cx - 12*s, cy + 8*s), (cx - 6*s, cy + 3*s)], fill=NAVY)
            d.line([cx - 13*s, cy + 5*s, cx - 26*s, cy + 9*s], fill=WHITE, width=2)
        # Taiwan island
        d.polygon([(X(0.80), Y(0.60)), (X(0.86), Y(0.54)), (X(0.90), Y(0.64)),
                   (X(0.87), Y(0.82)), (X(0.81), Y(0.80))], fill=(70, 140, 90))

# ---------- top bar + masthead ----------
d.rectangle([0, 0, W, 24], fill=NAVY)
d.text((14, 5), "THE WORLD IN ONE DAY", font=F(SANS_B, 13), fill=(255, 205, 90))
t = "47 STORIES · 9 REGIONS"
d.text((W - 14 - tw(t, F(SANS_B, 13)), 5), t, font=F(SANS_B, 13), fill=(255, 205, 90))

mast = F(SERIF_B, 46)
mt = "Friday 27 November 2026"
d.text(((W - tw(mt, mast)) / 2, 30), mt, font=mast, fill=NAVY)
deck = "Kuwait drone strike kills two Italians · Storm leaves 800,000 without power · Ten killed in Gaza"
df = F(SERIF_I, 14.5)
d.text(((W - tw(deck, df)) / 2, 84), deck, font=df, fill=RED)

regions = [("EUROPE 9", NAVY2), ("E. ASIA 7", (90, 60, 150)), ("AFRICA 6", (160, 110, 30)),
           ("S. ASIA 6", (30, 120, 110)), ("OCEANIA 6", (40, 110, 160)), ("MIDDLE EAST 5", (150, 50, 90)),
           ("N. AMERICA 4", RED), ("GLOBAL 3", (70, 70, 70)), ("S. AMERICA 1", (30, 130, 70))]
cf = F(SANS_B, 10.5); total = sum(tw(r, cf) + 18 for r, _ in regions) + 6 * (len(regions) - 1)
cx = (W - total) / 2
for r, col in regions:
    w = tw(r, cf) + 18
    d.rounded_rectangle([cx, 106, cx + w, 124], 8, fill=col)
    d.text((cx + 9, 109), r, font=cf, fill=WHITE); cx += w + 6

d.rectangle([0, 130, W, 150], fill=NAVY)
utc = [("00:26", "Chess Game 3 drawn"), ("01:00", "NZ final count"), ("01:30", "EU: no deal"),
       ("03:07", "Amazon strikes"), ("11:00", "Black Friday opens"), ("14:30", "Wall St opens")]
d.text((14, 134), "THE DAY IN UTC", font=F(SANS_B, 11), fill=(255, 205, 90))
ux = 140
for tm, lab in utc:
    d.text((ux, 134), tm, font=F(SANS_B, 11), fill=(255, 205, 90)); ux += tw(tm, F(SANS_B, 11)) + 5
    d.text((ux, 135), lab, font=F(SANS_R, 10), fill=WHITE); ux += tw(lab, F(SANS_R, 10)) + 16

# ---------- leads + numbers panel ----------
LX0, LY0, LH = 12, 158, 218
NUMW = 218; LEADW = (W - 24 - NUMW - 8) / 3
leads = [
    (1, "KUWAIT CITY", "DRONE STRIKE", "drone", "Kuwait says Iranian drone killed two Italians",
     "Two technicians die at an air-defence site Thu night; Tehran denies any role.",
     "WHY IT MATTERS — First deadly spillover of the Iran war onto a Gulf ally.", "Reuters · BBC", "CLAIM"),
    (2, "GAZA CITY", "STRIKES", "gaza", "Israeli strikes kill 10 in Gaza; Hamas weighs reply",
     "Strikes Thu night kill 10; fresh shelling injures civilians on Friday.",
     "WHY IT MATTERS — Strikes strain the ceasefire; conditions worsen for the displaced.", "Reuters · Wafa", "REPORTED"),
    (3, "NEW YORK", "SHOPPING", "sale", "Black Friday opens: $12.9bn day ahead",
     "Stores open Friday; Adobe forecasts a record $12.9bn online. No tally yet.",
     "WHY IT MATTERS — First hard read on US consumer spending into Christmas.", "Adobe · NRF", "FORECAST"),
]
kf = F(SANS_B, 10); hf = F(SERIF_B, 16); bf = F(SANS_R, 10); sf = F(SANS_R, 9); bff = F(SANS_B, 8)
for i, (n, city, kick, kind, head, body, why, src, bdg) in enumerate(leads):
    x0 = LX0 + i * (LEADW + 6); x1 = x0 + LEADW
    d.rectangle([x0, LY0, x1, LY0 + LH], fill=PAPER, outline=LINE, width=1)
    d.text((x0 + 7, LY0 + 4), city, font=kf, fill=NAVY)
    d.text((x1 - 7 - tw(kick, kf), LY0 + 4), kick, font=kf, fill=RED)
    scene(x0 + 1, LY0 + 19, x1 - 1, LY0 + 78, kind)
    pin(x1 - 13, LY0 + 30, n)
    y = draw_lines(x0 + 7, LY0 + 82, wrap(head, hf, LEADW - 14, 3), hf, INK, 18)
    y = draw_lines(x0 + 7, y + 1, wrap(body, bf, LEADW - 14, 3), bf, (50, 48, 44), 12)
    y = draw_lines(x0 + 7, y + 1, wrap(why, F(SANS_R, 9), LEADW - 14, 2), F(SANS_R, 9), RED, 11)
    d.text((x0 + 7, LY0 + LH - 16), src, font=sf, fill=GREY)
    badge(x1 - 7 - (tw(bdg, bff) + 10), LY0 + LH - 17, bdg, bff)

nx0 = W - 12 - NUMW
d.rectangle([nx0, LY0, nx0 + NUMW, LY0 + LH], fill=NAVY)
d.text((nx0 + 10, LY0 + 7), "THE DAY IN NUMBERS", font=F(SANS_B, 11), fill=(255, 205, 90))
stats = [("800,000", "left without power by the storm"), ("2", "killed in the Kuwait drone attack"),
         ("10", "killed in Gaza strikes Thu night"), ("$12.9bn", "Black Friday online sales FORECAST"),
         ("7,000t", "of diesel aboard the tanker off Ibiza"), ("€45bn", "Ukraine loan splitting EU leaders")]
sy = LY0 + 26
for num, lab in stats:
    d.text((nx0 + 10, sy), num, font=F(SERIF_B, 19), fill=WHITE)
    d.text((nx0 + 10, sy + 21), lab, font=F(SANS_R, 8.5), fill=(200, 208, 224)); sy += 28

# ---------- medium cards ----------
MY0 = LY0 + LH + 8; MH = 104; MW = (W - 24 - 4 * 6) / 5
mediums = [
    (4, "NEW YORK", "STORM", "storm", "Thanksgiving storm leaves 800,000 without power", "Reuters", "REPORTED"),
    (5, "WELLINGTON", "ELECTION", "parliament", "NZ coalition falls one seat short: 65 of 130", "Elections NZ · Reuters", "OFFICIAL"),
    (6, "LONDON", "MIGRATION", "bars", "UK net migration at lowest since 1997", "ONS · Reuters", "OFFICIAL"),
    (7, "IBIZA", "DISASTER", "tanker", "Tanker capsizes off Ibiza with 7,000t diesel", "Reuters · BBC", "CONFIRMED"),
    (8, "PARIS", "TRIAL", "court", "Depardieu to stand trial over 2018 rape claim", "Reuters · BBC", "CONFIRMED"),
    (9, "BRUSSELS", "SUMMIT", "eu", "EU leaders fail on €45bn Ukraine loan", "Consilium · Reuters", "CONFIRMED"),
    (10, "BERLIN", "LABOUR", "strike", "Amazon workers strike in 20+ countries", "UNI Global · Sky", "CONFIRMED"),
    (11, "GENEVA", "CHESS", "chess", "Gukesh–Sindarov draw Game 3, level 1.5–1.5", "ChessBase · FIDE", "CONFIRMED"),
    (12, "SHANGHAI", "MARKETS", "stocks", "China stocks surge Friday on Beijing pledge", "Reuters", "CONFIRMED"),
    (13, "TAIPEI", "DEFENCE", "jets", "China sends 30 warplanes on eve of Taiwan vote", "Reuters · MND", "CONFIRMED"),
]
mhf = F(SERIF_B, 11.5)
for i, (n, city, kick, kind, head, src, bdg) in enumerate(mediums):
    r, c = divmod(i, 5)
    x0 = 12 + c * (MW + 6); y0 = MY0 + r * (MH + 6); x1 = x0 + MW
    d.rectangle([x0, y0, x1, y0 + MH], fill=PAPER, outline=LINE, width=1)
    d.text((x0 + 5, y0 + 3), city, font=F(SANS_B, 8.5), fill=NAVY)
    d.text((x1 - 5 - tw(kick, F(SANS_B, 8.5)), y0 + 3), kick, font=F(SANS_B, 8.5), fill=RED)
    scene(x0 + 1, y0 + 15, x1 - 1, y0 + 56, kind)
    pin(x1 - 10, y0 + 24, n, r=7)
    draw_lines(x0 + 5, y0 + 59, wrap(head, mhf, MW - 10, 2), mhf, INK, 13)
    d.text((x0 + 5, y0 + MH - 12), src, font=F(SANS_R, 7.5), fill=GREY)
    badge(x1 - 5 - (tw(bdg, F(SANS_B, 7)) + 9), y0 + MH - 13, bdg, F(SANS_B, 7))

# ---------- briefs + map ----------
BY0 = MY0 + 2 * MH + 6 + 14
d.text((12, BY0 - 13), "ALSO ON FRIDAY 27 NOVEMBER — 34 MORE STORIES", font=F(SANS_B, 11), fill=NAVY)
briefs = [
    "Kyiv — Russia launches 155 drones; 110 downed (Ukrinform)",
    "Christchurch — NZ 246/5 at stumps, Latham 59 (ESPNcricinfo)",
    "Hong Kong — Ferry hits Tsing Yi dock; 22–24 hurt (SCMP)",
    "Jakarta — Police arrest 3 over share scheme (Reuters)",
    "Ludza — Drone briefly violates Latvian airspace (Reuters)",
    "Rome — UN lists 16 hunger hotspots; Sudan risk (WFP)",
    "Detroit — Three NFL thrillers decided in final minute (Elias)",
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
    "Perth — Lyon set to be dropped for Perth Test (ESPNcricinfo)",
    "Hobart — Stadium to proceed despite $1.23bn cost (ABC)",
    "Kyiv — Zelensky: strikes coordinated with partners (BBC)",
    "Rome — Ex-police chief's suicide note released (Reuters)",
    "Nairobi — Ex-governor Obado jailed 25 years (Nairobi News)",
    "Mombasa — Mackenzie convicted over 123 deaths (NTV)",
    "Lubero — Uganda to pull troops from DRC in 2 weeks (Daily Express)",
    "Johannesburg — Power cut halts OR Tambo terminal (Sowetan)",
    "Canberra — Australia passes 20% gas reservation law (Reuters)",
    "Hanoi — CPTPP opens talks with UAE, Indonesia, Philippines (Reuters)",
    "Baghdad — Trump backs Iraqi PM's authority drive (Reuters)",
    "Rio — Police arrest 'Capitão Léo' over homicides (Jornal RJ)",
    "Doha — Bangladesh A post 232/8 in Rising Stars SF (Geo Super)",
    "Seoul — N. Korea crossed MDL ~40 times, lawmaker says (Yonhap)",
]
MAPW = 352; BFW = W - 24 - MAPW - 10; COLW = BFW / 2
blf = F(SANS_R, 8.5); bnf = F(SANS_B, 8.5)
rows = (len(briefs) + 1) // 2
for i, txt in enumerate(briefs):
    col = 0 if i < rows else 1; row = i if i < rows else i - rows
    x = 12 + col * COLW; y = BY0 + 2 + row * 16.5
    d.text((x, y), str(14 + i), font=bnf, fill=RED)
    t = txt
    while tw(t, blf) > COLW - 26 and len(t) > 10: t = t[:-1]
    if t != txt: t = t.rstrip() + "…"
    d.text((x + 22, y), t, font=blf, fill=INK)

mx0 = W - 12 - MAPW; my0 = BY0 - 2; my1 = BY0 + rows * 16.5 + 4
d.rectangle([mx0, my0, mx0 + MAPW, my1], fill=NAVY)
d.text((mx0 + 9, my0 + 5), "WHERE IT HAPPENED", font=F(SANS_B, 10), fill=(255, 205, 90))
t = "pins = story numbers"
d.text((mx0 + MAPW - 9 - tw(t, F(SANS_R, 8)), my0 + 6), t, font=F(SANS_R, 8), fill=(200, 208, 224))
mw = MAPW - 16
ox = mx0 + 8
MAPH = 186
map_y0 = my0 + 48
def MP(lon, lat):
    return (ox + (lon + 180) / 360 * mw, map_y0 + (84 - lat) / 144 * MAPH)
LAND = (232, 220, 188)
CONTINENTS = [
    # North America (incl. Central America)
    [(-168,65),(-162,61),(-158,56),(-152,59),(-146,60),(-140,66),(-137,69),(-130,70),(-122,70),(-114,68),
     (-106,68),(-98,69),(-93,66),(-89,64),(-86,66),(-82,66),(-80,63),(-78,60),(-79,57),(-81,55),(-82,52),
     (-80,50),(-83,48),(-87,46),(-86,44),(-83,43),(-80,42),(-76,40),(-74,39),(-75,36),(-76,34),(-79,33),
     (-81,31),(-81,27),(-80,25),(-82,26),(-84,28),(-85,29),(-89,29),(-93,29),(-97,28),(-97,24),(-96,20),
     (-94,18),(-91,19),(-90,21),(-88,21),(-87,18),(-88,15),(-86,12),(-83,9),(-79,9),(-78,7),(-80,8),
     (-84,10),(-87,13),(-91,13),(-94,15),(-96,15),(-97,17),(-102,18),(-105,20),(-108,23),(-110,24),
     (-113,29),(-115,32),(-117,33),(-120,34),(-122,37),(-124,40),(-124,44),(-124,47),(-123,49),
     (-128,52),(-132,56),(-136,58),(-140,60),(-146,61),(-152,60),(-158,58),(-162,59),(-166,61)],
    # Greenland
    [(-46,60),(-43,62),(-42,65),(-45,69),(-50,70),(-54,71),(-56,74),(-54,77),(-50,79),(-42,80),
     (-34,81),(-26,82),(-20,80),(-19,77),(-22,73),(-26,70),(-30,67),(-34,64),(-39,61),(-43,60)],
    # South America
    [(-78,7),(-75,10),(-72,12),(-68,11),(-64,10),(-60,8),(-55,6),(-51,4),(-50,0),(-44,-3),(-38,-5),
     (-35,-8),(-37,-11),(-39,-13),(-40,-20),(-42,-23),(-46,-24),(-49,-28),(-52,-32),(-54,-34),(-57,-38),
     (-62,-39),(-65,-41),(-65,-45),(-67,-49),(-68,-52),(-68,-55),(-71,-54),(-73,-50),(-73,-46),(-73,-40),
     (-72,-35),(-71,-30),(-70,-25),(-70,-20),(-70,-18),(-75,-15),(-77,-12),(-80,-6),(-81,-3),(-80,0),(-78,3)],
    # Africa
    [(-6,35),(-2,35),(3,37),(10,37),(11,34),(15,32),(20,32),(25,32),(30,31),(32,31),(34,28),(35,24),
     (37,22),(38,20),(39,15),(41,12),(43,12),(46,11),(48,11),(51,12),(51,10),(48,5),(46,2),(42,-2),
     (40,-6),(39,-10),(37,-14),(36,-18),(34,-22),(33,-26),(31,-29),(28,-33),(25,-34),(20,-35),(18,-33),
     (16,-29),(14,-24),(13,-20),(12,-16),(13,-12),(12,-8),(10,-4),(9,0),(9,4),(6,4),(3,6),(-2,5),(-5,5),
     (-8,5),(-11,7),(-13,8),(-16,12),(-17,15),(-17,20),(-16,24),(-15,28),(-12,30),(-9,32)],
    # Madagascar
    [(44,-13),(47,-14),(49,-16),(50,-19),(49,-23),(47,-25),(45,-25),(44,-22),(43,-18)],
    # Eurasia (Europe + Asia)
    [(-9,37),(-9,43),(-2,44),(-1,46),(-2,49),(-5,48),(-4,49),(-1,50),(1,51),(3,52),(5,53),(8,54),(8,55),
     (10,54),(14,54),(18,56),(21,56),(24,58),(28,59),(30,60),(28,62),(30,64),(32,66),(30,68),(33,69),
     (35,65),(40,65),(44,67),(50,68),(55,68),(60,69),(68,71),(75,72),(85,73),(95,76),(105,77),(113,73),
     (120,73),(128,72),(135,71),(145,72),(155,71),(165,69),(175,68),(180,66),(178,65),(170,66),(162,62),
     (160,58),(162,55),(160,52),(156,52),(155,59),(150,60),(142,59),(142,55),(142,52),(141,49),(138,46),
     (135,45),(132,43),(130,42),(128,38),(129,36),(127,35),(126,38),(124,40),(122,41),(121,40),(118,39),
     (120,38),(122,37),(120,35),(119,35),(120,34),(122,31),(121,29),(120,27),(118,25),(116,23),(113,22),
     (110,21),(108,22),(106,21),(108,19),(106,17),(109,14),(107,12),(105,9),(103,10),(101,13),(100,10),
     (101,6),(103,2),(100,7),(98,12),(95,16),(92,21),(89,22),(87,21),(85,19),(82,16),(80,13),(80,10),
     (77,8),(76,10),(75,13),(73,18),(72,20),(70,22),(68,23),(66,25),(61,25),(60,25),(57,27),(54,26),
     (51,28),(48,30),(50,29),(52,26),(56,26),(57,24),(59,22),(58,20),(55,17),(52,15),(48,14),(45,12),
     (43,12),(40,15),(38,21),(35,24),(34,28),(36,33),(36,36),(30,36),(27,37),(27,40),(26,40),(23,36),
     (22,37),(21,38),(20,40),(19,40),(18,40),(16,38),(16,40),(15,40),(13,42),(12,44),(10,44),(8,44),
     (7,44),(6,43),(3,42),(3,40),(0,39),(-1,38),(-2,37),(-6,36)],
    # Scandinavia
    [(5,58),(5,60),(6,62),(8,63),(11,65),(13,67),(15,68),(18,69),(21,70),(25,71),(28,71),(31,70),
     (30,66),(28,63),(26,61),(24,60),(22,58),(20,56),(18,56),(16,57),(14,56),(12,56),(10,57),(7,57)],
    # Britain & Ireland
    [(-5,50),(-4,50),(-2,51),(0,51),(1,52),(0,53),(-1,54),(-2,56),(-3,58),(-5,58),(-6,57),(-5,55),(-4,54),(-5,52)],
    [(-10,52),(-8,52),(-6,52),(-6,54),(-8,55),(-10,54)],
    # Iceland
    [(-22,64),(-19,63),(-15,64),(-14,65),(-16,66),(-20,66),(-23,65)],
    # Japan (Honshu + Hokkaido)
    [(130,31),(132,33),(135,34),(137,35),(139,36),(140,37),(141,39),(141,41),(140,40),(139,38),(137,37),(135,35),(133,34),(131,33)],
    [(140,42),(142,43),(144,44),(143,42),(141,42)],
    # Indonesia: Sumatra, Java, Borneo, Sulawesi, New Guinea
    [(95,5),(98,3),(100,0),(103,-3),(106,-6),(104,-5),(101,-2),(98,1)],
    [(106,-6),(110,-7),(114,-8),(114,-9),(108,-8),(106,-7)],
    [(109,1),(113,2),(117,3),(119,1),(117,-2),(113,-3),(110,-2)],
    [(119,0),(121,1),(123,0),(121,-3),(119,-2)],
    [(131,-1),(136,-2),(141,-3),(146,-5),(150,-9),(147,-8),(142,-7),(137,-6),(132,-3)],
    # Philippines
    [(120,18),(121,16),(122,14),(121,13),(120,14),(120,16)],
    [(122,7),(124,8),(126,7),(125,6),(122,6)],
    # Sri Lanka, Taiwan
    [(80,9),(82,8),(81,6),(80,7)],
    [(120,23),(121,24),(121,25),(120,24)],
    # Australia
    [(113,-22),(114,-28),(115,-34),(118,-35),(122,-34),(126,-32),(129,-32),(132,-32),(135,-35),(136,-35),
     (138,-36),(140,-38),(145,-38),(147,-38),(150,-37),(153,-32),(153,-27),(151,-24),(149,-20),(146,-19),
     (143,-15),(142,-11),(142,-14),(141,-17),(140,-18),(139,-17),(136,-15),(135,-12),(133,-12),(132,-11),
     (130,-13),(128,-14),(126,-14),(124,-16),(122,-17),(119,-20),(116,-20),(114,-21)],
    # New Zealand
    [(173,-35),(176,-37),(178,-38),(176,-40),(174,-41),(173,-39),(172,-37)],
    [(172,-41),(174,-42),(172,-44),(170,-45),(168,-46),(167,-45),(169,-43),(171,-42)],
]
for poly in CONTINENTS:
    d.polygon([MP(lon, lat) for lon, lat in poly], fill=LAND)
# ocean labels
of = F(SANS_B, 7.5)
for lab, (lon, lat) in [("PACIFIC", (-152, -6)), ("ATLANTIC", (-12, -8)), ("INDIAN", (82, -20))]:
    px, py = MP(lon, lat)
    d.text((px - tw(lab, of) / 2, py), lab, font=of, fill=(110, 132, 166))
# story pins: true lon/lat + pixel offset with leader line to exact spot
pinpos = {1: ((48.0, 29.4), (13, -8)),    # Kuwait City
          2: ((34.5, 31.5), (-5, 19)),    # Gaza City
          3: ((-74.0, 40.7), (13, 5)),    # New York (Black Friday)
          4: ((-77.5, 42.8), (-15, -7)),  # New York state (storm)
          5: ((174.8, -41.3), (-16, 6)),  # Wellington
          6: ((-0.1, 51.5), (-16, -12)),  # London
          7: ((1.4, 38.9), (-3, 21)),     # Ibiza
          8: ((2.35, 48.85), (-18, 3)),   # Paris
          9: ((4.35, 50.85), (4, -16)),   # Brussels
          10: ((13.4, 52.5), (16, -7)),   # Berlin
          11: ((6.14, 46.2), (-19, 17)),  # Geneva
          12: ((121.5, 31.2), (-11, -11)),  # Shanghai
          13: ((121.6, 25.0), (14, 8))}   # Taipei
for n, ((lon, lat), (dx, dy)) in pinpos.items():
    tx, ty = MP(lon, lat)
    px, py = tx + dx, ty + dy
    if dx or dy:
        d.line([tx, ty, px, py], fill=(255, 205, 90), width=1)
        d.ellipse([tx - 1.8, ty - 1.8, tx + 1.8, ty + 1.8], fill=(255, 205, 90))
    pin(px, py, n, r=8)
d.text((mx0 + 9, my1 - 15), "Pins 1–13 = lead & medium stories · gold dot = exact city",
       font=F(SANS_R, 7.5), fill=(170, 184, 206))

# ---------- DATE CHECK + footer ----------
DY = my1 + 8
d.rectangle([12, DY, W - 12, DY + 52], outline=RED, width=2)
d.text((20, DY + 5), "DATE CHECK", font=F(SANS_B, 10), fill=RED)
dc = ("Happened or first reported Fri 27 Nov 2026 — except six consensus stories shown with true dates: "
      "Kuwait strike Thu night 26 Nov (wires Fri) · Gaza toll Thu night · storm Thu, outages Fri · "
      "UK migration ONS Thu 26 Nov · Ibiza capsize Wed night 25 Nov · Depardieu + chess Thu 26 Nov. "
      "LEFT OUT (earlier): Bangkok refinery blast Thu 26 Nov · Macy's parade postponed Wed 25 Nov · Cairo tanker fire Wed 25 Nov.")
draw_lines(20, DY + 19, wrap(dc, F(SANS_R, 9), W - 40, 3), F(SANS_R, 9), INK, 11)
fy = DY + 58
d.text((12, fy), "HOW SURE:  OFFICIAL = official act/data · CONFIRMED = 2+ outlets · REPORTED = attributed · CLAIM = one side's account · FORECAST = scheduled, no result yet",
       font=F(SANS_B, 8.5), fill=NAVY)
d.text((12, fy + 13), "Sources: Reuters · BBC · AP · ONS · Adobe · Elections NZ · Consilium · WFP · ESPNcricinfo — Scenes are drawn illustrations, not photographs.",
       font=F(SANS_R, 8.5), fill=GREY)

img.save(OUT, optimize=True)
print("saved", OUT, os.path.getsize(OUT), "bytes")
