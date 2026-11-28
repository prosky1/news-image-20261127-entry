# news27 v6.5 render — v5 layout reproduced fresh from slate27-v5.md.
# ONLY change vs v5: map pins enlarged (radius 13, white ring) for legibility.
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
NAVY = (13, 27, 62); GOLD = (232, 184, 75); CREAM = (247, 243, 232)
INK = (26, 26, 26); RED = (168, 30, 30); GREY = (90, 90, 90)
SERIF = "/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"
SANSB = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"

def F(p, s): return ImageFont.truetype(p, s)
img = Image.new("RGB", (W, H), CREAM)
d = ImageDraw.Draw(img)

def text(x, y, s, f, c=INK, anchor="la"):
    d.text((x, y), s, font=f, fill=c, anchor=anchor)

def wrap(s, f, wmax):
    words, lines, cur = s.split(), [], ""
    for wd in words:
        t = (cur + " " + wd).strip()
        if d.textlength(t, font=f) <= wmax: cur = t
        else: lines.append(cur); cur = wd
    if cur: lines.append(cur)
    return lines

def badge(x, y, s, bg):
    f = F(SANSB, 9); w = d.textlength(s, font=f) + 10
    d.rounded_rectangle([x - w, y, x, y + 14], 3, fill=bg)
    d.text((x - w / 2, y + 7), s, font=f, fill=(255, 255, 255), anchor="mm")

def pin(x, y, n, r=13):  # v6.5: enlarged pins (v5 ~9)
    d.ellipse([x - r, y - r, x + r, y + r], fill=(200, 30, 30), outline=(255, 255, 255), width=2)
    d.text((x, y), str(n), font=F(SANSB, 13 if n < 10 else 11), fill=(255, 255, 255), anchor="mm")

# ---- top bar ----
d.rectangle([0, 0, W, 30], fill=NAVY)
text(12, 15, "THE WORLD IN ONE DAY", F(SANSB, 15), GOLD, "lm")
text(W - 12, 15, "49 STORIES · 9 REGIONS", F(SANSB, 15), GOLD, "rm")

# ---- masthead ----
text(W // 2, 62, "Friday 27 November 2026", F(SERIF, 44), NAVY, "ma")
text(W // 2, 112, "Kuwait drone strike kills two Italians, Iran blamed · Thanksgiving storm cuts power to 961,000 · Ten killed in Gaza",
     F(SERIF, 12), RED, "ma")
regions = [("EUROPE 12", (40, 90, 160)), ("E. ASIA 6", (70, 60, 140)), ("AFRICA 6", (200, 110, 30)),
           ("S/SE ASIA 6", (40, 140, 110)), ("MIDDLE EAST 6", (150, 60, 110)), ("OCEANIA 5", (60, 120, 180)),
           ("N. AMERICA 4", (180, 60, 60)), ("GLOBAL 3", (90, 90, 90)), ("LATIN AM. 1", (60, 150, 80))]
f = F(SANSB, 11); widths = [d.textlength(r, font=f) + 18 for r, _ in regions]
x = (W - sum(widths) - 8 * 6) / 2
for (r, c), w in zip(regions, widths):
    d.rounded_rectangle([x, 132, x + w, 150], 8, fill=c)
    d.text((x + w / 2, 141), r, font=f, fill=(255, 255, 255), anchor="mm"); x += w + 6

# ---- UTC strip ----
d.rectangle([0, 158, W, 182], fill=NAVY)
text(12, 170, "THE DAY IN UTC", F(SANSB, 12), GOLD, "lm")
items = [("00:26", "Chess Game 3 drawn"), ("01:00", "NZ final count"), ("01:30", "EU: no deal"),
         ("03:07", "Amazon strikes"), ("11:00", "Black Friday opens"), ("14:30", "Wall St opens")]
x = 150
for t, s in items:
    text(x, 170, t, F(SANSB, 11), GOLD, "lm"); x += d.textlength(t, font=F(SANSB, 11)) + 6
    text(x, 170, s, F(SANS, 11), (255, 255, 255), "lm"); x += d.textlength(s, font=F(SANS, 11)) + 16

# ---- scene helpers ----
def card(x, y, w, h, city, tag, scene, head, sub, src, bd, bdcol, n, big=False):
    d.rectangle([x, y, x + w, y + h], fill=(255, 255, 255), outline=(150, 150, 150), width=1)
    text(x + 6, y + 4, city, F(SANSB, 10 if big else 8), INK)
    text(x + w - 6, y + 4, tag, F(SANSB, 10 if big else 8), RED, "ra")
    sy = y + (18 if big else 14); sh = 62 if big else 40
    scene(x + 4, sy, w - 8, sh)
    pin(x + w - 16, sy + 12, n, 12 if big else 10)
    hy = sy + sh + 4
    for ln in wrap(head, F(SERIF, 17 if big else 12), w - 12):
        text(x + 6, hy, ln, F(SERIF, 17 if big else 12)); hy += 20 if big else 14
    for ln in wrap(sub, F(SANS, 8.5 if big else 7), w - 12)[:6 if big else 3]:
        text(x + 6, hy, ln, F(SANS, 8.5 if big else 7), GREY); hy += 10.5 if big else 9
    text(x + 6, y + h - 16, src, F(SANS, 8 if big else 6), GREY)
    badge(x + w - 4, y + h - 18, bd, bdcol)

def sc_drone(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(250, 225, 190))
    d.polygon([(x + w * .55, y + h * .8), (x + w * .8, y + h * .15), (x + w * .9, y + h * .8)], fill=(200, 90, 40))
    d.ellipse([x + w * .18, y + h * .3, x + w * .34, y + h * .5], fill=(60, 60, 60))
    d.line([(x + w * .34, y + h * .4), (x + w * .6, y + h * .55)], fill=(60, 60, 60), width=2)

def sc_storm(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(30, 40, 90))
    for i in range(5):
        cx = x + w * (.15 + .18 * i)
        d.ellipse([cx - 22, y + 4, cx + 22, y + 22], fill=(200, 205, 220))
    d.polygon([(x + w * .5, y + h * .35), (x + w * .44, y + h * .7), (x + w * .5, y + h * .7), (x + w * .46, y + h * .95)], fill=GOLD)

def sc_gaza(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(215, 200, 170))
    for i, bh in enumerate([.55, .75, .45, .65]):
        bx = x + w * (.08 + .22 * i)
        d.rectangle([bx, y + h * (1 - bh), bx + w * .16, y + h], fill=(110, 95, 80))
    d.ellipse([x + w * .6, y + h * .1, x + w * .75, y + h * .3], fill=(240, 120, 40))

def sc_shop(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(240, 230, 210))
    d.polygon([(x + 8, y + h * .35), (x + w - 8, y + h * .35), (x + w - 16, y + h * .55), (x + 16, y + h * .55)], fill=(180, 40, 40))
    d.rectangle([x + w * .3, y + h * .55, x + w * .7, y + h], fill=(120, 90, 60))

def sc_ballot(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(200, 220, 240))
    d.rectangle([x + w * .3, y + h * .45, x + w * .7, y + h * .95], fill=(40, 70, 130))
    d.rectangle([x + w * .38, y + h * .12, x + w * .62, y + h * .5], fill=(255, 255, 255), outline=(120, 120, 120))

def sc_chart(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(235, 240, 235))
    pts = [(x + w * .1, y + h * .8), (x + w * .4, y + h * .55), (x + w * .65, y + h * .65), (x + w * .9, y + h * .3)]
    d.line(pts, fill=(200, 40, 40), width=3)

def sc_tanker(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(170, 205, 235))
    d.polygon([(x + w * .15, y + h * .55), (x + w * .85, y + h * .55), (x + w * .75, y + h * .8), (x + w * .3, y + h * .8)], fill=(50, 60, 70))
    d.rectangle([x + w * .45, y + h * .3, x + w * .6, y + h * .55], fill=(50, 60, 70))

def sc_court(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(225, 220, 205))
    d.polygon([(x + w * .15, y + h * .3), (x + w * .85, y + h * .3), (x + w * .5, y + h * .1)], fill=(130, 115, 90))
    for i in range(4):
        cx = x + w * (.25 + .17 * i)
        d.rectangle([cx, y + h * .35, cx + 6, y + h * .9], fill=(130, 115, 90))

def sc_summit(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(220, 230, 245))
    d.ellipse([x + w * .2, y + h * .45, x + w * .8, y + h * .85], fill=(90, 70, 50))
    for i in range(5):
        cx = x + w * (.28 + .11 * i)
        d.ellipse([cx - 5, y + h * .3, cx + 5, y + h * .42], fill=(60, 60, 60))

def sc_boxes(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(240, 235, 220))
    for i, (bx, by) in enumerate([(.15, .5), (.4, .5), (.65, .5), (.27, .2), (.52, .2)]):
        d.rectangle([x + w * bx, y + h * by, x + w * (bx + .2), y + h * (by + .3)], fill=(190, 150, 90), outline=(140, 110, 60))

def sc_chess(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(210, 210, 210))
    s = h / 4
    for r in range(4):
        for c in range(4):
            if (r + c) % 2: d.rectangle([x + w * .3 + c * s, y + r * s, x + w * .3 + (c + 1) * s, y + (r + 1) * s], fill=(70, 70, 70))

def sc_skyline(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(225, 235, 240))
    for i, bh in enumerate([.4, .7, .55, .85, .5]):
        bx = x + w * (.1 + .17 * i)
        d.rectangle([bx, y + h * (1 - bh), bx + w * .12, y + h], fill=(80, 110, 140))
    d.line([(x + w * .1, y + h * .75), (x + w * .9, y + h * .35)], fill=(200, 40, 40), width=3)

def sc_jets(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(190, 215, 240))
    for cx, cy in [(.3, .4), (.55, .6), (.75, .3)]:
        px, py = x + w * cx, y + h * cy
        d.polygon([(px, py), (px + 26, py + 5), (px, py + 10), (px + 6, py + 5)], fill=(40, 50, 70))

# ---- leads + stat band ----
LY, LH, LW = 190, 232, 244
card(8, LY, LW, LH, "KUWAIT CITY", "DRONE STRIKE", sc_drone,
     "Kuwait says Iranian drone killed two Italians",
     "Two technicians die at an air-defence site Thu night 26 Nov; Tehran denies any role. Wires Fri. WHY IT MATTERS — First deadly spillover of the Iran war onto a Gulf ally.",
     "Reuters · BBC", "CLAIM", (120, 60, 140), 1, big=True)
card(260, LY, LW, LH, "NEW YORK", "STORM", sc_storm,
     "Thanksgiving storm cuts power to 961,000 at peak",
     "961,000 lose power at Thu peak; 908,000 still out Fri 02:56 GMT as flights are hit. WHY IT MATTERS — Holiday travel chaos; outages run into Friday.",
     "Reuters · PowerOutage.us", "REPORTED", (200, 130, 30), 2, big=True)
card(512, LY, LW, LH, "GAZA CITY", "STRIKES", sc_gaza,
     "Israeli strikes kill 10 Thu; fresh shelling Fri",
     "Strikes Thu 26 Nov kill 10; fresh shelling injures civilians Fri. Hamas weighs reply. WHY IT MATTERS — Strikes strain the ceasefire; conditions worsen for the displaced.",
     "Reuters · Wafa", "REPORTED", (200, 130, 30), 3, big=True)

SX = 764
d.rectangle([SX, LY, W - 8, LY + LH], fill=NAVY)
text(SX + 10, LY + 8, "THE DAY IN NUMBERS", F(SANSB, 12), GOLD)
stats = [("961,000", "without power at storm peak Thu"), ("2", "killed in the Kuwait drone attack"),
         ("10", "killed in Gaza strikes Thu"), ("$12.9bn", "Black Friday online sales FORECAST"),
         ("7,000t", "of diesel aboard the tanker off Ibiza"), ("€45bn", "Ukraine loan splitting EU leaders"),
         ("65/130", "NZ coalition seats, one short"), ("77,000", "UK net migration, lowest since 1997")]
sy = LY + 30
for num, lab in stats:
    text(SX + 10, sy, num, F(SERIF, 15), (255, 255, 255)); sy += 17
    text(SX + 10, sy, lab, F(SANS, 7), (200, 205, 220)); sy += 9

# ---- mediums ----
meds = [
    ("NEW YORK", "SHOPPING", sc_shop, "Black Friday opens: $12.9bn day ahead", "Adobe forecasts a record day; no tally yet. Fri.", "Adobe · NRF", "FORECAST", (140, 100, 160)),
    ("WELLINGTON", "ELECTION", sc_ballot, "NZ coalition falls one seat short: 65 of 130", "Final count Fri: one seat short.", "Elections NZ · Reuters", "OFFICIAL", (40, 110, 60)),
    ("LONDON", "MIGRATION", sc_chart, "UK net migration at lowest since 1997", "ONS Thu 26 Nov: 77,000 net inflow.", "ONS · Reuters", "OFFICIAL", (40, 110, 60)),
    ("IBIZA", "DISASTER", sc_tanker, "Tanker capsizes off Ibiza with 7,000t diesel", "Wed night capsize; salvage Fri.", "Reuters · BBC", "CONFIRMED", (40, 110, 60)),
    ("PARIS", "TRIAL", sc_court, "Depardieu to stand trial over 2018 rape claim", "Court ruling Thu 26 Nov orders trial.", "Reuters · BBC", "CONFIRMED", (40, 110, 60)),
    ("BRUSSELS", "SUMMIT", sc_summit, "EU leaders fail on €45bn Ukraine loan", "No deal Fri 01:30 on budget + loan.", "Consilium · Reuters", "CONFIRMED", (40, 110, 60)),
    ("BERLIN", "LABOUR", sc_boxes, "Amazon workers strike in 20+ countries", "Walkouts Fri across 20+ countries.", "UNI Global · Sky News", "CONFIRMED", (40, 110, 60)),
    ("GENEVA", "CHESS", sc_chess, "Gukesh–Sindarov draw Game 3, level 1.5–1.5", "Played Thu 26 Nov; Fri rest day.", "ChessBase · FIDE", "CONFIRMED", (40, 110, 60)),
    ("SHANGHAI", "MARKETS", sc_skyline, "China stocks surge Friday on Beijing pledge", "+3.7% Fri on Beijing support pledge.", "Reuters · MarketWatch", "CONFIRMED", (40, 110, 60)),
    ("TAIPEI", "DEFENCE", sc_jets, "China sends 30 warplanes on eve of Taiwan vote", "30 warplanes Fri on eve of vote.", "Reuters · MND", "CONFIRMED", (40, 110, 60)),
]
MW, MH, MY = 196, 118, 430
for i, m in enumerate(meds):
    card(8 + (i % 5) * (MW + 6), MY + (i // 5) * (MH + 6), MW, MH, *m, 4 + i)

# ---- briefs ----
BY = 684
text(8, BY, "ALSO ON FRIDAY 27 NOVEMBER — 36 MORE STORIES", F(SANSB, 12), INK)
briefs = [
    (14, "Kyiv — Russia launches 155 drones; 110 downed (Ukrinform)"),
    (15, "Christchurch — NZ 246/5 at stumps, Latham 59 (ESPNcricinfo)"),
    (16, "Hong Kong — Ferry hits dock off Tsing Yi; 22–24 hurt (SCMP)"),
    (17, "Jakarta — Police arrest 3 over Dian Swastatika scheme (Reuters)"),
    (18, "Ludza — Drone briefly violates Latvian airspace Fri (Reuters)"),
    (19, "Rome — UN lists 16 hunger hotspots; Sudan famine risk (Reuters)"),
    (20, "Detroit — Three NFL Thanksgiving thrillers decided late (Elias)"),
    (21, "Washington — Hackers breach Air Force Cloud One (Reuters)"),
    (22, "Istanbul — Erdogan completes Mecca defence pact (Reuters)"),
    (23, "Ein al-Tina — IDF strikes Hezbollah Radwan rockets (Ynet)"),
    (24, "Lusaka — Zambia holds rate at 10.75% (Reuters)"),
    (25, "Nairobi — Kenya Airways seeks $1.5bn investor (Reuters)"),
    (26, "Tokyo — Core CPI +2.9%, fastest in 16 months (Reuters)"),
    (27, "Seoul — S Korea repatriates 6 N Korean fishermen (Reuters)"),
    (28, "Tokyo — Senate rejects censure by 4 votes, 124–120 (Xinhua)"),
    (29, "New Delhi — India–US trade deal \"close\" (Reuters)"),
    (30, "Mumbai — VW drags Mercedes, BMW into $1.2bn tax fight (Reuters)"),
    (31, "New Delhi — SEBI examines Tata Steel–APL Apollo deal (Reuters)"),
    (32, "Kuala Lumpur — AirAsia delays salaries to month-end (Reuters)"),
    (33, "Canberra — Australia sanctions 2 over arson attacks (Reuters)"),
    (34, "Kyiv — Zelensky: strikes abroad coordinated with partners (BBC)"),
    (35, "Rome — Ex-police chief's suicide note released Fri (Reuters)"),
    (36, "Nairobi — Ex-governor Obado jailed 25 years (Nairobi News)"),
    (37, "Mombasa — Cult leader Mackenzie convicted over 123 deaths (NTV)"),
    (38, "Lubero — Uganda to pull troops from Lubero, DRC, in 2 wks (Reuters)"),
    (39, "Johannesburg — Power cut halts OR Tambo terminal Fri (Sowetan)"),
    (40, "Canberra — Australia passes 20% domestic gas law (Reuters)"),
    (41, "Hanoi — CPTPP opens accession talks with UAE, Indonesia (Reuters)"),
    (42, "Baghdad — Trump backs Iraqi PM's authority drive (Reuters)"),
    (43, "Rio — Police arrest 'Capitão Léo' over militia homicides (Jornal RJ)"),
    (44, "Doha — Bangladesh A post 232/8 in Rising Stars SF (Geo Super)"),
    (45, "London — Cyber incident knocks UK benefits offline (Reuters)"),
    (46, "Berlin — Bundestag passes €556bn 2027 budget, 317–260 (Reuters)"),
    (47, "London — Tube strike: Friday disruption to 18:00 (TfL/RMT)"),
    (48, "Brisbane — England rout Australia for 108 in T20 (Reuters)"),
    (49, "Taiz — Strike kills 11 in al-Turbah, Houthi media say (AP)"),
]
fb = F(SANS, 7.5)
for i, (n, s) in enumerate(briefs):
    cx = 8 if i < 18 else 316; cy = BY + 16 + (i % 18) * 11.5
    text(cx, cy, str(n), F(SANSB, 7.5), RED)
    text(cx + 18, cy, s, fb)

# ---- map (pins enlarged in v6.5) ----
MX, MY2, MW2, MH2 = 624, 684, 392, 218
d.rectangle([MX, MY2, MX + MW2, MY2 + MH2], fill=(205, 222, 240), outline=(150, 150, 150))
text(MX + 8, MY2 + 6, "WHERE IT HAPPENED", F(SANSB, 11), NAVY)
text(MX + MW2 - 8, MY2 + 6, "pins = story numbers", F(SANS, 8), GREY, "ra")
# continents (stylised world map, equirectangular-ish)
land = (140, 175, 120)
d.polygon([(MX+25,MY2+45),(MX+60,MY2+32),(MX+110,MY2+30),(MX+140,MY2+48),(MX+135,MY2+75),(MX+120,MY2+95),(MX+105,MY2+120),(MX+90,MY2+105),(MX+70,MY2+110),(MX+55,MY2+85),(MX+35,MY2+70)], fill=land)  # N America
d.polygon([(MX+105,MY2+125),(MX+135,MY2+122),(MX+150,MY2+145),(MX+140,MY2+185),(MX+122,MY2+195),(MX+112,MY2+160)], fill=land)  # S America
d.polygon([(MX+192,MY2+50),(MX+205,MY2+38),(MX+225,MY2+42),(MX+245,MY2+38),(MX+255,MY2+55),(MX+240,MY2+72),(MX+225,MY2+68),(MX+215,MY2+78),(MX+205,MY2+70),(MX+195,MY2+62)], fill=land)  # Europe
d.polygon([(MX+200,MY2+85),(MX+235,MY2+82),(MX+260,MY2+95),(MX+255,MY2+140),(MX+240,MY2+168),(MX+222,MY2+150),(MX+210,MY2+120)], fill=land)  # Africa
d.polygon([(MX+250,MY2+40),(MX+300,MY2+32),(MX+350,MY2+35),(MX+368,MY2+60),(MX+355,MY2+95),(MX+330,MY2+105),(MX+315,MY2+125),(MX+300,MY2+100),(MX+278,MY2+105),(MX+262,MY2+85),(MX+255,MY2+60)], fill=land)  # Asia
d.polygon([(MX+318,MY2+142),(MX+355,MY2+138),(MX+368,MY2+158),(MX+352,MY2+175),(MX+325,MY2+168)], fill=land)  # Oceania
text(MX + 30, MY2 + 150, "PACIFIC", F(SANS, 8), (120, 150, 180))
text(MX + 160, MY2 + 120, "ATLANTIC", F(SANS, 8), (120, 150, 180))
text(MX + 285, MY2 + 150, "INDIAN", F(SANS, 8), (120, 150, 180))
pins = {1: (MX+284, MY2+100), 2: (MX+100, MY2+78), 3: (MX+264, MY2+116), 4: (MX+122, MY2+60),
        5: (MX+372, MY2+168), 6: (MX+205, MY2+52), 7: (MX+212, MY2+82), 8: (MX+232, MY2+72),
        9: (MX+240, MY2+52), 10: (MX+252, MY2+64), 11: (MX+246, MY2+86), 12: (MX+338, MY2+86),
        13: (MX+350, MY2+108)}
for n, (px, py) in pins.items():
    pin(px, py, n, r=13)
text(MX + 8, MY2 + MH2 - 14, "Pins 1–13 = lead & medium stories · red dot = exact city", F(SANS, 7), GREY)

# ---- date check + footer ----
DY = 912
d.rectangle([8, DY, W - 8, DY + 52], outline=RED, width=1)
text(14, DY + 4, "DATE CHECK", F(SANSB, 11), RED)
dc = ("Every story happened or was first reported on Friday 27 November 2026 (in any time zone); component dates are shown on each card. "
      "LEFT OUT (earlier dates): Bangkok refinery blast Thu 26 Nov · Macy's parade postponed Wed 25 Nov · Cairo tanker fire Wed 25 Nov · "
      "Hobart stadium cost first ABC 24 Nov · Trump GDP probe Thu 26 Nov · ECB De Cos pick Thu 26 Nov 23:50 · Kim nuclear KCNA Thu 26 Nov · HK fire anniversary Thu 26 Nov.")
yy = DY + 20
for ln in wrap(dc, F(SANS, 8), W - 32)[:3]:
    text(14, yy, ln, F(SANS, 8)); yy += 11
text(8, 972, "HOW SURE: OFFICIAL = official act/data · CONFIRMED = 2+ outlets · REPORTED = attributed · CLAIM = one side's account · FORECAST = scheduled, no result yet", F(SANS, 8))
text(8, 986, "Sources: Reuters · BBC · AP · ONS · Adobe · Elections NZ · Consilium · WFP · ESPNcricinfo — Scenes are drawn illustrations, not photographs.", F(SANS, 8), GREY)

img.save("/home/hatch/workspace/make-fun/news-image-20261127/build-v65/entry.png")
print("saved")
