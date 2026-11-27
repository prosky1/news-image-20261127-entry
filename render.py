#!/usr/bin/env python3
"""Render the news-image-20261127 v3 front page (1024x1024) with PIL.

Written from scratch for build-v3. Draws a broadsheet-style page:
masthead, stat band, UTC strip, region chips, 3 lead cards with drawn
scenes, 10 medium cards, 18 one-line briefs, a real world map with
numbered pins, a framed DATE CHECK box and a HOW SURE legend.
"""
import math
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
PAPER = (247, 243, 232)
INK = (26, 26, 46)
NAVY = (20, 33, 61)
RED = (176, 42, 48)
GOLD = (201, 162, 39)
CREAM = (255, 252, 244)
GREY = (90, 90, 100)
LINE = (60, 60, 70)

SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"

def F(path, size):
    return ImageFont.truetype(path, size)

def tw(draw, text, font):
    return draw.textlength(text, font=font)

def wrap(draw, text, font, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if tw(draw, t, font) <= max_w or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines

def fit(draw, text, font, max_w):
    """Shrink-free fit: truncate with ellipsis only if truly needed."""
    if tw(draw, text, font) <= max_w:
        return text
    while text and tw(draw, text + "…", font) > max_w:
        text = text[:-1]
    return text + "…"

def pin(draw, cx, cy, num, r=11):
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED, outline=(255, 255, 255), width=2)
    f = F(SANS_B, 11 if num < 10 else 9)
    s = str(num)
    w = tw(draw, s, f)
    draw.text((cx - w / 2, cy - 7), s, font=f, fill=(255, 255, 255))

BADGE_COLORS = {
    "OFFICIAL": (20, 33, 61),
    "CONFIRMED": (46, 125, 50),
    "REPORTED": (156, 39, 176),
    "FORECAST": (230, 126, 34),
    "CLAIM": (176, 42, 48),
}

def badge(draw, x, y, label):
    f = F(SANS_B, 9)
    w = tw(draw, label, f) + 10
    draw.rounded_rectangle([x, y, x + w, y + 15], radius=3, fill=BADGE_COLORS[label])
    draw.text((x + 5, y + 2), label, font=f, fill=(255, 255, 255))
    return w

# ---------------------------------------------------------------- world map
# Simplified continent outlines as (lon, lat) polygons, equirectangular.
CONTINENTS = [
    # North America
    [(-168, 66), (-150, 70), (-130, 70), (-115, 69), (-100, 69), (-90, 69),
     (-82, 66), (-78, 62), (-75, 58), (-65, 50), (-56, 47), (-60, 44),
     (-70, 42), (-74, 39), (-76, 35), (-80, 32), (-81, 26), (-84, 30),
     (-89, 30), (-94, 29), (-97, 26), (-97, 22), (-94, 18), (-90, 15),
     (-83, 9), (-79, 9), (-81, 13), (-87, 16), (-92, 15), (-97, 16),
     (-105, 20), (-110, 23), (-114, 29), (-117, 33), (-122, 37),
     (-124, 46), (-128, 51), (-133, 57), (-145, 60), (-158, 58),
     (-165, 60), (-168, 66)],
    # South America
    [(-79, 9), (-72, 12), (-64, 10), (-52, 5), (-44, -2), (-35, -8),
     (-39, -13), (-40, -21), (-48, -26), (-53, -33), (-58, -39),
     (-65, -41), (-65, -45), (-67, -50), (-69, -54), (-71, -54),
     (-73, -50), (-74, -44), (-73, -37), (-71, -30), (-70, -20),
     (-70, -18), (-75, -15), (-77, -12), (-80, -5), (-80, 1), (-77, 4),
     (-79, 9)],
    # Africa
    [(-6, 35), (10, 37), (20, 32), (30, 31), (35, 28), (38, 22),
     (40, 15), (43, 12), (48, 11), (51, 10), (48, 5), (41, -2),
     (40, -10), (38, -18), (35, -24), (33, -27), (28, -33), (20, -35),
     (17, -32), (14, -22), (12, -15), (13, -8), (9, -1), (9, 4),
     (-4, 5), (-8, 5), (-13, 8), (-17, 15), (-17, 21), (-16, 27),
     (-10, 31), (-6, 35)],
    # Europe
    [(-9, 43), (-2, 44), (0, 46), (-5, 48), (-1, 50), (2, 51), (5, 53),
     (8, 55), (8, 57), (10, 59), (5, 59), (5, 61), (10, 64), (14, 67),
     (18, 69), (25, 71), (31, 70), (40, 68), (50, 69), (60, 69),
     (60, 60), (50, 52), (40, 48), (30, 46), (23, 40), (19, 42),
     (15, 44), (12, 44), (14, 42), (16, 40), (18, 40), (16, 38),
     (12, 44), (8, 44), (3, 43), (0, 39), (-2, 37), (-6, 36), (-9, 37),
     (-9, 43)],
    # Asia (mainland)
    [(60, 69), (75, 72), (90, 75), (105, 77), (120, 73), (135, 72),
     (150, 70), (165, 69), (178, 66), (178, 64), (170, 60), (160, 55),
     (156, 51), (150, 45), (142, 42), (140, 38), (135, 35), (129, 33),
     (122, 31), (120, 25), (114, 22), (108, 15), (106, 9), (103, 2),
     (100, 6), (98, 10), (95, 16), (92, 16), (89, 22), (86, 20),
     (80, 13), (77, 8), (72, 20), (68, 23), (66, 25), (61, 25),
     (57, 26), (52, 26), (50, 29), (48, 30), (43, 12), (38, 22),
     (35, 28), (36, 36), (30, 36), (27, 37), (30, 41), (36, 41),
     (41, 41), (48, 42), (50, 44), (54, 51), (60, 55), (60, 69)],
    # SE Asia islands (rough blobs)
    [(95, 5), (103, -2), (110, -3), (115, -3), (120, -2), (125, -1),
     (130, -3), (136, -2), (141, -3), (141, -8), (133, -4), (126, -4),
     (120, -6), (114, -7), (108, -7), (101, -4), (95, 2), (95, 5)],
    # Australia
    [(113, -22), (114, -28), (115, -34), (118, -35), (124, -33),
     (129, -32), (132, -32), (135, -35), (138, -35), (140, -38),
     (145, -38), (147, -38), (150, -37), (153, -30), (153, -27),
     (151, -24), (149, -20), (146, -19), (142, -11), (142, -14),
     (141, -17), (139, -17), (136, -15), (135, -12), (132, -11),
     (126, -14), (122, -17), (117, -20), (113, -22)],
    # New Zealand (two small islands)
    [(173, -35), (176, -37), (178, -38), (176, -40), (174, -41),
     (172, -40), (173, -35)],
    [(167, -46), (168, -47), (170, -44), (172, -43), (174, -41),
     (172, -40), (169, -43), (167, -45), (167, -46)],
    # UK + Japan dots
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 55), (0, 52), (-2, 50), (-5, 50)],
    [(130, 31), (133, 34), (137, 35), (140, 36), (141, 40), (141, 44),
     (143, 44), (140, 38), (136, 34), (132, 33), (130, 31)],
]

PINS = {
    1: (176.5, -38.5), 2: (4.35, 50.85), 3: (-98, 39), 4: (30.5, 50.45),
    5: (34.3, 31.35), 6: (170.5, -45.5), 7: (10, 51), 8: (121.5, 31.2),
    9: (114.2, 22.3), 10: (106.8, -6.2), 11: (124.5, 24.0),
    12: (27.7, 56.5), 13: (12.5, 41.9),
}

def draw_map(draw, x0, y0, mw, mh):
    draw.rounded_rectangle([x0, y0, x0 + mw, y0 + mh], radius=6,
                           fill=(27, 48, 87), outline=LINE, width=1)
    def proj(lon, lat):
        return (x0 + (lon + 180) / 360 * mw, y0 + (90 - lat) / 180 * mh)
    for poly in CONTINENTS:
        pts = [proj(lon, lat) for lon, lat in poly]
        draw.polygon(pts, fill=(232, 222, 196), outline=(150, 140, 110))
    for num, (lon, lat) in PINS.items():
        cx, cy = proj(lon, lat)
        pin(draw, cx, cy, num, r=9)

# ---------------------------------------------------------------- scenes
def scene_nz(d, x, y, w, h):
    # Parliament scene: sky, Beehive-like tower with flag, seat dots row.
    d.rectangle([x, y, x + w, y + h], fill=(135, 186, 224))
    d.rectangle([x, y + h - 14, x + w, y + h], fill=(74, 124, 59))
    bx = x + w // 2
    d.polygon([(bx - 30, y + h - 14), (bx - 20, y + 20), (bx + 20, y + 20),
               (bx + 30, y + h - 14)], fill=(215, 205, 185), outline=INK)
    d.rectangle([bx - 2, y + 6, bx + 2, y + 20], fill=INK)
    d.polygon([(bx + 2, y + 6), (bx + 16, y + 10), (bx + 2, y + 14)], fill=RED)
    for i in range(4):
        yy = y + 27 + i * 7
        d.line([bx - 23 + i * 2, yy, bx + 23 - i * 2, yy], fill=(120, 110, 90), width=1)
    # seat dots: 130 seats as 2 rows of 65, 65 navy (coalition) + 65 pale
    for i in range(130):
        row, col = divmod(i, 65)
        dx = x + 18 + col * (w - 36) / 64
        dy = y + h - 30 + row * 8
        c = NAVY if i < 65 else (240, 240, 240)
        d.ellipse([dx - 2, dy - 2, dx + 2, dy + 2], fill=c, outline=INK)

def scene_eu(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(30, 52, 110))
    # circle of 12 gold stars
    cx, cy = x + w // 2, y + h // 2 - 6
    for i in range(12):
        a = i * math.pi / 6
        sx, sy = cx + 44 * math.cos(a), cy + 30 * math.sin(a)
        star = []
        for k in range(10):
            aa = -math.pi / 2 + k * math.pi / 5
            rr = 7 if k % 2 == 0 else 3
            star.append((sx + rr * math.cos(aa), sy + rr * math.sin(aa)))
        d.polygon(star, fill=GOLD)
    # empty negotiating table
    d.ellipse([cx - 52, cy + 34, cx + 52, cy + 52], fill=(240, 235, 220), outline=INK)
    f = F(SANS_B, 12)
    s = "NO DEAL"
    d.text((cx - tw(d, s, f) / 2, cy + 38), s, font=f, fill=RED)

def scene_blackfriday(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(250, 244, 230))
    # storefront with awning + SALE sign + price tags
    d.rectangle([x + 14, y + 22, x + w - 14, y + h - 10], fill=(255, 255, 255), outline=INK, width=2)
    for i in range(8):
        col = RED if i % 2 == 0 else (255, 255, 255)
        xx = x + 14 + i * (w - 28) / 8
        d.polygon([(xx, y + 22), (xx + (w - 28) / 8, y + 22), (xx + (w - 28) / 8 - 3, y + 36), (xx + 3, y + 36)], fill=col, outline=INK)
    f = F(SANS_B, 20)
    s = "SALE"
    d.rectangle([x + w // 2 - 38, y + 44, x + w // 2 + 38, y + 72], fill=RED)
    d.text((x + w // 2 - tw(d, s, f) / 2, y + 48), s, font=f, fill=(255, 255, 255))
    f2 = F(SANS_B, 11)
    for tx, tag in [(x + 30, "-50%"), (x + w - 62, "-30%")]:
        d.polygon([(tx, y + h - 34), (tx + 30, y + h - 34), (tx + 30, y + h - 18), (tx, y + h - 18)], fill=GOLD, outline=INK)
        d.text((tx + 3, y + h - 31), tag, font=f2, fill=INK)

def scene_drones(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(18, 24, 48))
    d.rectangle([x, y + h - 12, x + w, y + h], fill=(40, 40, 55))
    for sx, sy in [(x + 20, y + 18), (x + 55, y + 12), (x + 90, y + 22), (x + 130, y + 14)]:
        d.ellipse([sx, sy, sx + 3, sy + 3], fill=(255, 255, 200))
    for dx, dy in [(x + 34, y + 30), (x + 84, y + 24), (x + 126, y + 34)]:
        d.line([dx - 9, dy, dx + 9, dy], fill=(200, 200, 200), width=2)
        d.line([dx, dy - 5, dx, dy + 5], fill=(200, 200, 200), width=2)
        d.ellipse([dx - 3, dy - 3, dx + 3, dy + 3], fill=(255, 120, 80))
    d.line([x + 10, y + h - 12, x + 84, y + 26], fill=GOLD, width=2)
    d.ellipse([x + 80, y + 20, x + 90, y + 30], fill=(255, 170, 60))

def scene_gaza(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(240, 214, 180))
    d.rectangle([x, y + h - 14, x + w, y + h], fill=(170, 140, 100))
    for bx, bh in [(x + 12, 18), (x + 44, 26), (x + 78, 21), (x + 110, 28), (x + 140, 19)]:
        d.rectangle([bx, y + h - 14 - bh, bx + 24, y + h - 14], fill=(150, 130, 105), outline=INK)
    d.arc([x + 20, y + 2, x + 120, y + 52], 180, 330, fill=RED, width=2)
    d.ellipse([x + 118, y + 34, x + 128, y + 44], fill=(255, 140, 60))

def scene_cricket(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(86, 160, 80))
    d.ellipse([x + 18, y + 8, x + w - 18, y + h - 8], outline=(255, 255, 255), width=2)
    d.rectangle([x + w // 2 - 10, y + 16, x + w // 2 + 10, y + h - 16], fill=(222, 200, 160), outline=INK)
    d.ellipse([x + w // 2 + 22, y + 30, x + w // 2 + 32, y + 40], fill=(200, 30, 30), outline=INK)
    f = F(SANS_B, 13)
    s = "246/5"
    d.rectangle([x + 8, y + 6, x + 8 + tw(d, s, f) + 8, y + 26], fill=NAVY)
    d.text((x + 12, y + 9), s, font=f, fill=(255, 255, 255))

def scene_amazon(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(220, 228, 238))
    d.rectangle([x + 16, y + 14, x + w - 16, y + h - 10], fill=(160, 170, 185), outline=INK, width=2)
    d.polygon([(x + 10, y + 14), (x + w // 2, y + 5), (x + w - 10, y + 14)], fill=(90, 100, 120), outline=INK)
    f = F(SANS_B, 10)
    s = "STRIKE"
    d.rectangle([x + w // 2 - 30, y + 19, x + w // 2 + 30, y + 35], fill=(255, 255, 255), outline=RED, width=2)
    d.text((x + w // 2 - tw(d, s, f) / 2, y + 22), s, font=f, fill=RED)
    for px in [x + 34, x + w // 2 - 4, x + w - 42]:
        d.ellipse([px, y + h - 26, px + 8, y + h - 18], fill=INK)
        d.rectangle([px + 2, y + h - 18, px + 6, y + h - 8], fill=INK)

def scene_shanghai(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(200, 220, 245))
    for bx, bh in [(x + 14, 20), (x + 42, 30), (x + 70, 24), (x + 98, 34), (x + 126, 26)]:
        d.rectangle([bx, y + h - 12 - bh, bx + 20, y + h - 12], fill=(70, 100, 150), outline=INK)
    pts = [(x + 12, y + h - 16), (x + 52, y + h - 24), (x + 92, y + h - 32), (x + w - 16, y + 12)]
    d.line(pts, fill=(30, 160, 60), width=4)
    d.polygon([(x + w - 16, y + 14), (x + w - 28, y + 16), (x + w - 18, y + 26)], fill=(30, 160, 60))
    f = F(SANS_B, 13)
    d.text((x + 10, y + 8), "+3.7%", font=f, fill=(25, 130, 50))

def scene_ferry(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(170, 210, 235))
    d.rectangle([x, y + h - 20, x + w, y + h], fill=(60, 120, 180))
    d.polygon([(x + 24, y + h - 20), (x + 34, y + h - 34), (x + 118, y + h - 34),
               (x + 128, y + h - 20)], fill=(245, 245, 245), outline=INK)
    d.rectangle([x + 44, y + h - 46, x + 104, y + h - 34], fill=(255, 255, 255), outline=INK)
    d.rectangle([x + w - 34, y + 18, x + w - 12, y + h - 14], fill=(120, 120, 130), outline=INK)
    d.ellipse([x + 122, y + h - 40, x + 134, y + h - 28], fill=(255, 150, 60))

def scene_jakarta(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(238, 232, 214))
    d.rectangle([x + 24, y + 14, x + w - 24, y + h - 8], fill=(255, 255, 255), outline=INK, width=2)
    for i in range(4):
        cx = x + 38 + i * 26
        d.rectangle([cx, y + 20, cx + 10, y + h - 12], fill=(200, 190, 160), outline=INK)
    d.polygon([(x + 18, y + 16), (x + w // 2, y + 6), (x + w - 18, y + 16)], fill=NAVY, outline=INK)
    f = F(SANS_B, 10)
    s = "3 ARRESTED"
    d.rectangle([x + w // 2 - 40, y + h - 26, x + w // 2 + 40, y + h - 10], fill=(255, 255, 255), outline=RED)
    d.text((x + w // 2 - tw(d, s, f) / 2, y + h - 23), s, font=f, fill=RED)

def scene_taiwan(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(175, 205, 240))
    d.rectangle([x, y + h - 16, x + w, y + h], fill=(70, 130, 190))
    d.line([x + w // 2, y + 6, x + w // 2, y + h - 6], fill=RED, width=2)
    for jx, jy in [(x + 28, y + 12), (x + 62, y + 20), (x + 102, y + 10), (x + 130, y + 22)]:
        d.polygon([(jx, jy), (jx + 16, jy + 4), (jx + 4, jy + 8)], fill=(40, 50, 80), outline=INK)
    f = F(SANS_B, 10)
    s = "30 AIRCRAFT"
    d.rectangle([x + 8, y + h - 30, x + 8 + tw(d, s, f) + 8, y + h - 14], fill=(255, 255, 255), outline=NAVY)
    d.text((x + 12, y + h - 27), s, font=f, fill=NAVY)

def scene_latvia(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(24, 30, 58))
    d.ellipse([x + w - 36, y + 10, x + w - 18, y + 28], fill=(240, 240, 210))
    dx, dy = x + w // 2, y + 32
    d.line([dx - 14, dy, dx + 14, dy], fill=(210, 210, 210), width=3)
    d.line([dx, dy - 8, dx, dy + 8], fill=(210, 210, 210), width=3)
    d.ellipse([dx - 4, dy - 4, dx + 4, dy + 4], fill=(255, 90, 70))
    d.rectangle([x, y + h - 16, x + w, y + h], fill=(45, 60, 45))
    f = F(SANS_B, 10)
    s = "ALERT 01:30"
    d.rectangle([x + 10, y + h - 36, x + 10 + tw(d, s, f) + 8, y + h - 20], fill=(230, 126, 34))
    d.text((x + 14, y + h - 33), s, font=f, fill=(255, 255, 255))

def scene_hunger(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(246, 238, 210))
    for gx in [x + 30, x + 58, x + 86, x + 114]:
        d.line([gx, y + h - 10, gx, y + 22], fill=(180, 140, 40), width=3)
        for k in range(4):
            yy = y + 24 + k * 8
            d.line([gx, yy, gx - 7, yy - 6], fill=(180, 140, 40), width=2)
            d.line([gx, yy, gx + 7, yy - 6], fill=(180, 140, 40), width=2)
    f = F(SANS_B, 14)
    s = "16 HOTSPOTS"
    d.rectangle([x + w // 2 - 52, y + h - 28, x + w // 2 + 52, y + h - 8], fill=RED)
    d.text((x + w // 2 - tw(d, s, f) / 2, y + h - 25), s, font=f, fill=(255, 255, 255))

SCENES = {
    1: scene_nz, 2: scene_eu, 3: scene_blackfriday, 4: scene_drones,
    5: scene_gaza, 6: scene_cricket, 7: scene_amazon, 8: scene_shanghai,
    9: scene_ferry, 10: scene_jakarta, 11: scene_taiwan, 12: scene_latvia,
    13: scene_hunger,
}

# ---------------------------------------------------------------- story data
# (num, city, region, badge, headline, summary, source, why)
LEADS = [
    (1, "WELLINGTON", "OCEANIA", "OFFICIAL",
     "NZ coalition falls one seat short: 65 of 130",
     "Final count declared Friday: National 40, ACT 13, NZ First 12 = 65. Majority is 66 — Opportunity (7) decides who governs.",
     "Elections NZ · Reuters",
     "WHY IT MATTERS: No government yet; kingmaker talks decide the next PM."),
    (2, "BRUSSELS", "EUROPE", "CONFIRMED",
     "EU leaders fail on €1.6tn budget, €45bn loan",
     "27 leaders end summit with no deal after 12–14 hours; Friday session cancelled. 24 of 27 back the Ukraine loan.",
     "Consilium · Reuters",
     "WHY IT MATTERS: Ukraine funding and the 2028–34 budget both stall to December."),
    (3, "UNITED STATES", "N. AMERICA", "FORECAST",
     "Black Friday opens: $12.9bn day ahead",
     "Stores open Friday for the biggest shopping day. Adobe forecasts $12.9bn online (+9.2%) — no sales tally yet.",
     "Adobe · NRF · Barron's",
     "WHY IT MATTERS: First hard read on US consumer spending into Christmas."),
]

MEDIUMS = [
    (4, "KYIV", "EUROPE", "REPORTED", "Russia launches 155 drones; 110 downed",
     "Overnight 26–27 Nov; hits at 27 locations (Ukraine says).", "Ukrinform · Air Force"),
    (5, "GAZA", "MIDDLE EAST", "CONFIRMED", "Fresh shelling Friday injures civilians",
     "2 hurt in Khan Younis (1 serious), 3 in Gaza City on Friday.", "Fana/Petra · Gaza Herald"),
    (6, "CHRISTCHURCH", "OCEANIA", "CONFIRMED", "NZ 246/5 at stumps: Latham, Blundell 50s",
     "Day 1 v India: Latham 59, Blundell 53* (50th Test).", "ESPNcricinfo · Reuters"),
    (7, "GLOBAL", "GLOBAL", "CONFIRMED", "Amazon workers strike in 20+ countries",
     "11 German sites (most ever at once) as Black Friday peaks.", "ver.di · Sky News"),
    (8, "SHANGHAI", "EAST ASIA", "CONFIRMED", "China stocks surge on Beijing pledge",
     "Shanghai +3.7% (best in 2+ years); STAR 50 about +12%.", "Reuters · MarketWatch"),
    (9, "HONG KONG", "EAST ASIA", "CONFIRMED", "Ferry hits dock off Tsing Yi; 22–24 hurt",
     "Shenzhen-bound ferry, 35 passengers; 4 seriously injured.", "SCMP · Xinhua"),
    (10, "JAKARTA", "S & SE ASIA", "CONFIRMED", "Police arrest 3 over share scheme",
     "Alleged Dian Swastatika manipulation; ~IDR10tn profit claimed.", "Reuters · IDNFinancials"),
    (11, "TAIPEI", "EAST ASIA", "CONFIRMED", "China sends 30 warplanes on vote eve",
     "26 crossed the median line on final campaign day.", "Reuters · Taiwan MND"),
    (12, "LUDZA", "EUROPE", "CONFIRMED", "Drone briefly violates Latvian airspace",
     "Orange alert 01:30–01:55; NATO jets deployed, no damage.", "Reuters · Armed Forces"),
    (13, "ROME", "GLOBAL", "OFFICIAL", "UN lists 16 hunger hotspots; Sudan risk",
     "FAO–WFP: worse Dec–May; famine risk in 13 Sudan areas.", "WFP · Reuters"),
]

BRIEFS = [
    (14, "Detroit/Dallas/Buffalo", "Three NFL thrillers decided in final minute", "Elias"),
    (15, "Washington", "Hackers breach Air Force Cloud One, Reuters reports", "Reuters"),
    (16, "Istanbul", "Erdogan completes Mecca defence pact ratification", "Reuters"),
    (17, "Ein al-Tina", "IDF strikes Hezbollah Radwan rockets overnight", "IDF"),
    (18, "Lusaka", "Zambia holds rate at 10.75% as inflation stays in band", "Reuters"),
    (19, "Nairobi", "Kenya Airways seeks $1.5bn strategic investor", "Reuters"),
    (20, "Tokyo", "Core CPI +2.9%, fastest in 16 months (08:30 JST Fri)", "Reuters"),
    (21, "Seoul", "S Korea repatriates 6 North Korean fishermen", "Reuters"),
    (22, "Tokyo", "Senate rejects censure by 4 votes, 124–120", "Xinhua"),
    (23, "New Delhi", "India–US trade deal “close to culmination,” Goyal says", "Reuters"),
    (24, "Mumbai", "VW drags Mercedes, BMW into $1.2bn India tax fight", "Reuters"),
    (25, "New Delhi", "SEBI examines Tata Steel–APL Apollo $3.5bn deal", "Reuters"),
    (26, "Kuala Lumpur", "AirAsia delays salaries to month-end until March", "Reuters"),
    (27, "Canberra", "Australia sanctions 2 over Iran-linked arson attacks", "Reuters"),
    (28, "Perth", "Lyon set to be dropped for Perth Test, reports say", "ESPNcricinfo"),
    (29, "Hobart", "Stadium to proceed despite $1.23bn cost", "ABC"),
    (30, "Kyiv", "Zelensky: strikes abroad coordinated with partners", "BBC"),
    (31, "Rome", "Ex-police chief's suicide note released Friday", "Reuters"),
]

STATS = [
    ("65 / 130", "NZ coalition seats —\none short of majority"),
    ("€45bn", "Ukraine loan backed by\n24 EU states, no deal yet"),
    ("$12.9bn", "Black Friday online sales\nFORECAST (Adobe)"),
    ("155", "Russian drones overnight\n110 downed, Ukraine says"),
    ("16", "UN hunger hotspots\nDec 2026–May 2027 (was 13)"),
    ("+3.7%", "Shanghai Composite Friday\nbiggest gain in 2+ years"),
]

REGIONS = [
    ("GLOBAL", 2, (70, 70, 70)), ("N. AMERICA", 3, (30, 90, 160)),
    ("LATIN AMERICA", 0, (170, 170, 170)), ("EUROPE", 5, (46, 125, 50)),
    ("MIDDLE EAST", 3, (156, 39, 176)), ("AFRICA", 2, (230, 126, 34)),
    ("EAST ASIA", 6, (176, 42, 48)), ("S & SE ASIA", 5, (0, 130, 130)),
    ("OCEANIA", 5, (20, 33, 61)),
]

def card_frame(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=CREAM, outline=LINE, width=1)

def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 16  # margin
    inner = W - 2 * M

    # top bar
    d.rectangle([0, 0, W, 30], fill=NAVY)
    d.text((M, 7), "THE WORLD IN ONE DAY", font=F(SANS_B, 15), fill=GOLD)
    claim = "31 STORIES · 8 REGIONS · EVERY ONE DATED FRIDAY 27 NOVEMBER 2026"
    f = F(SANS_B, 13)
    d.text((W - M - tw(d, claim, f), 8), claim, font=f, fill=GOLD)

    # masthead
    y = 36
    f = F(SERIF_B, 50)
    s = "Friday 27 November 2026"
    d.text(((W - tw(d, s, f)) / 2, y), s, font=f, fill=INK)
    y += 58
    f = F(SERIF, 15)
    s = "NZ coalition one seat short  ·  EU summit ends without a deal  ·  Black Friday opens — $12.9bn forecast, no tally yet"
    d.text(((W - tw(d, s, f)) / 2, y), s, font=f, fill=RED)
    y += 26
    d.line([M, y, W - M, y], fill=INK, width=3)
    d.line([M, y + 4, W - M, y + 4], fill=INK, width=1)
    y += 10

    # stat band (6 numbers)
    sw = inner / 6
    for i, (num, lab) in enumerate(STATS):
        x = M + i * sw
        if i > 0:
            d.line([x, y, x, y + 56], fill=(180, 175, 160), width=1)
        fn = F(SERIF_B, 28)
        d.text((x + (sw - tw(d, num, fn)) / 2, y), num, font=fn, fill=NAVY)
        fl = F(SANS, 10)
        ly = y + 34
        for ln in lab.split("\n"):
            d.text((x + (sw - tw(d, ln, fl)) / 2, ly), ln, font=fl, fill=GREY)
            ly += 12
    y += 62
    d.line([M, y, W - M, y], fill=INK, width=1)
    y += 6

    # UTC strip
    f = F(SANS_B, 11)
    d.text((M, y), "THE DAY IN UTC", font=f, fill=RED)
    strip = ("01:00 NZ results declared  ·  01:30 Brussels: no EU deal  ·  01:21 HK ferry hits dock  ·  "
             "05:00 Amazon strikes  ·  11:00 US stores open  ·  14:30 US markets open")
    d.text((M + 108, y), strip, font=F(SANS, 11), fill=INK)
    y += 20

    # region chips
    x = M
    f = F(SANS_B, 10)
    for name, cnt, col in REGIONS:
        label = f"{name} {cnt}"
        wch = tw(d, label, f) + 16
        d.rounded_rectangle([x, y, x + wch, y + 18], radius=4, fill=col)
        d.text((x + 8, y + 3), label, font=f, fill=(255, 255, 255))
        x += wch + 6
    y += 26

    # ---- 3 LEAD cards
    gap = 8
    cw = (inner - 2 * gap) / 3
    ch = 196
    for i, (num, city, region, bd, head, summ, src, why) in enumerate(LEADS):
        x = M + i * (cw + gap)
        card_frame(d, x, y, cw, ch)
        # header strip
        d.rectangle([x, y, x + cw, y + 20], fill=NAVY)
        d.text((x + 8, y + 4), f"{num} · {city} · {region}", font=F(SANS_B, 11), fill=(255, 255, 255))
        # scene
        SCENES[num](d, x + 1, y + 21, cw - 2, 72)
        pin(d, x + cw - 16, y + 36, num, r=12)
        # headline
        fh = F(SERIF_B, 16)
        hy = y + 98
        for ln in wrap(d, head, fh, cw - 16)[:2]:
            d.text((x + 8, hy), ln, font=fh, fill=INK)
            hy += 20
        # summary
        fs = F(SANS, 11)
        for ln in wrap(d, summ, fs, cw - 16)[:3]:
            d.text((x + 8, hy + 2), ln, font=fs, fill=(50, 50, 60))
            hy += 14
        # why it matters
        fw = F(SANS_B, 10)
        for ln in wrap(d, why, fw, cw - 16)[:2]:
            d.text((x + 8, hy + 4), ln, font=fw, fill=RED)
            hy += 13
        # source + badge at bottom
        badge(d, x + cw - 8 - (tw(d, bd, F(SANS_B, 9)) + 10), y + ch - 22, bd)
        d.text((x + 8, y + ch - 20), src, font=F(SANS, 10), fill=GREY)
    y += ch + 8

    # ---- 10 MEDIUM cards (2 rows x 5)
    mw5 = (inner - 4 * gap) / 5
    mh = 124
    for row in range(2):
        for col in range(5):
            num, city, region, bd, head, summ, src = MEDIUMS[row * 5 + col]
            x = M + col * (mw5 + gap)
            yy = y + row * (mh + gap)
            card_frame(d, x, yy, mw5, mh)
            d.rectangle([x, yy, x + mw5, yy + 17], fill=NAVY)
            d.text((x + 6, yy + 3), f"{num} · {city}", font=F(SANS_B, 10), fill=(255, 255, 255))
            SCENES[num](d, x + 1, yy + 18, mw5 - 2, 42)
            pin(d, x + mw5 - 13, yy + 30, num, r=10)
            fh = F(SERIF_B, 11.5)
            hy = yy + 62
            for ln in wrap(d, head, fh, mw5 - 12)[:2]:
                d.text((x + 6, hy), ln, font=fh, fill=INK)
                hy += 13
            fs = F(SANS, 9.5)
            for ln in wrap(d, summ, fs, mw5 - 12)[:2]:
                d.text((x + 6, hy + 1), ln, font=fs, fill=(50, 50, 60))
                hy += 10
            badge(d, x + mw5 - 6 - (tw(d, bd, F(SANS_B, 9)) + 10), yy + mh - 20, bd)
            d.text((x + 6, yy + mh - 18), fit(d, src, F(SANS, 9), mw5 - 70), font=F(SANS, 9), fill=GREY)
    y += 2 * mh + gap + 8

    # ---- briefs (left) + map (right)
    map_w, map_h = 392, 176
    brief_w = inner - map_w - 12
    d.text((M, y), "ALSO ON FRIDAY 27 NOVEMBER — BRIEF 14–31", font=F(SANS_B, 12), fill=INK)
    d.text((M + brief_w + 12, y), "WHERE IT HAPPENED — PINS = STORY NUMBERS 1–13", font=F(SANS_B, 11), fill=INK)
    y += 18
    fb = F(SANS, 10.5)
    fb_b = F(SANS_B, 10.5)
    by = y
    for num, city, head, src in BRIEFS:
        s_num = f"{num}"
        d.text((M, by), s_num, font=fb_b, fill=RED)
        line = f"{city} — {head} ({src})"
        d.text((M + 24, by), fit(d, line, fb, brief_w - 24), font=fb, fill=INK)
        by += 11
    draw_map(d, M + brief_w + 12, y, map_w, map_h)
    y = max(by, y + map_h) + 6

    # ---- DATE CHECK framed box
    d.rectangle([M, y, W - M, y + 56], outline=RED, width=2)
    d.text((M + 10, y + 4), "DATE CHECK", font=F(SANS_B, 12), fill=RED)
    fc = F(SANS, 10.5)
    lines = [
        "Every story here happened, or was first reported, on Friday 27 November 2026 (local time / UTC as shown).",
        "LEFT OUT as earlier news: Kuwait drone strike + Iran denial (Thu 26 Nov) · UK net migration 77,000 (Thu 26 Nov) · Ibiza tanker capsize (Wed 25 Nov)",
        "· Depardieu ruling (Thu 26 Nov) · Bangkok refinery blast (Thu 26 Nov) · Anand Mohan judgment (Thu 26 Nov). Latin America: no 27 Nov story passed the 2-source check.",
    ]
    ly = y + 20
    for ln in lines:
        d.text((M + 10, ly), fit(d, ln, fc, inner - 20), font=fc, fill=INK)
        ly += 12
    y += 62

    # ---- footer: HOW SURE + sources
    f = F(SANS_B, 10)
    d.text((M, y), "HOW SURE:", font=f, fill=INK)
    leg = "OFFICIAL = official act/data  ·  CONFIRMED = 2+ outlets  ·  REPORTED = attributed, 2 URLs  ·  FORECAST = scheduled, no result yet  ·  No CLAIM headlines on this page."
    d.text((M + 66, y), leg, font=F(SANS, 10), fill=INK)
    y += 15
    src_line = "Sources: Elections NZ · Reuters · Consilium · Adobe/NRF · WFP · ESPNcricinfo · SCMP/Xinhua · Ukrinform · Fana/Wafa — Scenes are drawn illustrations, not photographs."
    d.text((M, y), src_line, font=F(SANS, 9.5), fill=GREY)

    img.save("entry.png", optimize=True)
    print("wrote entry.png", img.size)

if __name__ == "__main__":
    main()
