#!/usr/bin/env python3
"""Render r0 — 'The World in One Day — Sunday 29 November 2026'.

Flat bold vector newspaper front page, 1024x1024 PNG.
All stories drawn ONLY from work/research.md (66 numbered stories) plus the
Ukraine drone-war story from the same file's TOP 10 / stat band (a 67th
distinct story the file's numbered list omits). Page audits 1-67.
Fonts: EB Garamond (body) + Playfair Display (titles), OFL licensed.
No strokes/outlines on text anywhere — natural weights only; headlines use a
1px faux-bold offset draw, never a stroke.
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(os.path.dirname(HERE), "work")
FONTS = os.path.join(HERE, "fonts")
OUT = os.path.join(WORK, "entry-r0.png")

W, H = 1024, 1024
PAPER = (248, 244, 236)
NAVY = (22, 35, 63)
NAVY_LT = (38, 56, 92)
RED = (185, 28, 28)
RED_DK = (153, 27, 27)
INK = (26, 26, 26)
GRAY = (90, 90, 90)
RULE = (216, 205, 184)
BAND_BG = (239, 231, 211)
WHITE = (255, 255, 255)

_garamond = os.path.join(FONTS, "EBGaramond.ttf")
_garamond_it = os.path.join(FONTS, "EBGaramond-Italic.ttf")
_playfair = os.path.join(FONTS, "PlayfairDisplay.ttf")


def font(path, size):
    return ImageFont.truetype(path, size)


def gf(size):
    return font(_garamond, size)


def gfi(size):
    return font(_garamond_it, size)


def pf(size):
    return font(_playfair, size)


def text_w(draw, text, fnt):
    return draw.textlength(text, font=fnt)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap to a pixel width. Returns list of lines."""
    words = text.split()
    if not words:
        return []
    lines, cur = [], words[0]
    for wd in words[1:]:
        trial = cur + " " + wd
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            lines.append(cur)
            cur = wd
    lines.append(cur)
    return lines


def draw_bold(draw, xy, text, fnt, fill):
    """Faux-bold: draw twice with a 1px horizontal offset. Not a stroke."""
    x, y = xy
    draw.text((x, y), text, font=fnt, fill=fill)
    draw.text((x + 1, y), text, font=fnt, fill=fill)


def draw_wrapped(draw, x, y, lines, fnt, fill, lh, bold=False):
    for ln in lines:
        if bold:
            draw_bold(draw, (x, y), ln, fnt, fill)
        else:
            draw.text((x, y), ln, font=fnt, fill=fill)
        y += lh
    return y


def ribbon(draw, box, text, bg, fg, fnt, pad_x=7, pad_y=3):
    """Small coloured chip with text, auto-sized. Auto-shrinks the font so
    the text stays on one line when possible; only wraps as a last resort."""
    x0, y0, x1, y1 = box
    max_w = x1 - x0 - 2 * pad_x
    f = fnt
    for sz in range(fnt.size, 4, -1):
        tf = font(_garamond, sz)
        if draw.textlength(text, font=tf) <= max_w:
            f = tf
            break
    else:
        f = font(_garamond, 5)
    lines = wrap(draw, text, f, max_w)
    lh = f.size + 2
    h = len(lines) * lh + 2 * pad_y
    draw.rounded_rectangle([x0, y0, x1, y0 + h], radius=4, fill=bg)
    ty = y0 + pad_y
    for ln in lines:
        tw = draw.textlength(ln, font=f)
        draw_bold(draw, (x0 + (x1 - x0 - tw) / 2, ty), ln, f, fg)
        ty += lh
    return h


def rounded_panel(draw, box, fill, outline=None, radius=6, width=1):
    draw.rounded_rectangle(box, radius=radius, fill=fill,
                           outline=outline, width=width)


# ---------------------------------------------------------------- data ----
TOP_STRIP = ("67 STORIES  ·  11 REGIONS  ·  20 FIELDS  ·  "
             "EVERY ONE FROM SUNDAY 29 NOVEMBER 2026")
SUBHEAD = ("Spain swings right  ·  Mines in the Strait of Hormuz  ·  "
           "M7.4 shakes Alaska")
REGION_CHIPS = [
    ("MIDDLE EAST", 10), ("EUROPE", 8), ("N. AMERICA", 6), ("ASIA", 12),
    ("AFRICA", 9), ("LATIN AM.", 2), ("OCEANIA", 2), ("MARKETS", 2),
    ("TECH", 6), ("HEALTH", 1), ("SPORT", 9),
]
STAT_BAND = [
    ("184 / 350", "SPAIN: RIGHT-BLOC SEATS"),
    ("2", "TANKERS HIT BY MINES"),
    ("M7.4", "ALASKA QUAKE"),
    ("6,025", "EBOLA DEATHS IN DRC"),
    ("79.6%", "SPAIN ELECTION TURNOUT"),
    ("+5.6%", "S&P 500 THIS WEEK"),
]

HEROES = [
    {
        "num": 1, "dateline": "MADRID · SUN 29 NOV", "tag": "CONFIRMED",
        "headline": "SPAIN SWINGS RIGHT",
        "body": ("PP 132 and Vox 52 win a combined majority; Sánchez concedes "
                 "after eight years. Vox enters national government for the "
                 "first time since democracy."),
        "why": "Ends the EU's last heavyweight centre-left government.",
        "source": "Reuters · EFE — CONFIRMED",
        "ribbon": "184 OF 350", "ribbon_bg": NAVY, "bg": (242, 223, 200),
        "scene": "spain",
    },
    {
        "num": 2, "dateline": "STRAIT OF HORMUZ · SUN 29 NOV", "tag": "CONFIRMED",
        "headline": "MINE DRONE DESTROYED",
        "body": ("A US aircraft destroys an IRGC sea drone as it tries to lay "
                 "mines in the Strait of Hormuz, before any are laid. Transit "
                 "routes stay clear."),
        "why": "The oil artery stays open — for now.",
        "source": "CENTCOM — CONFIRMED",
        "ribbon": "DRONE STOPPED", "ribbon_bg": RED, "bg": (15, 76, 92),
        "scene": "hormuz",
    },
    {
        "num": 3, "dateline": "RAT ISLANDS, ALASKA · SUN 29 NOV", "tag": "CONFIRMED",
        "headline": "M7.4 SHAKES ALASKA",
        "body": ("A magnitude 7.4 quake strikes the Rat Islands, 700 miles "
                 "from mainland Alaska. A tsunami warning for the Aleutians "
                 "is downgraded to an advisory."),
        "why": "The day's most dramatic event — no West Coast risk.",
        "source": "AP · USGS — CONFIRMED",
        "ribbon": "M7.4", "ribbon_bg": RED, "bg": (220, 232, 240),
        "scene": "alaska",
    },
]

MEDIUMS = [
    {"num": 4, "place": "MYANMAR", "tag": "CLAIM",
     "headline": "Airstrikes kill ~50 over the weekend",
     "body": "Wedding venue and market hit; 3-day toll passes 70.",
     "source": "AFP / AP — CLAIM (witness counts)",
     "ribbon": "~50 KILLED", "ribbon_bg": RED, "bg": (232, 168, 124),
     "scene": "myanmar"},
    {"num": 5, "place": "UKRAINE", "tag": "CLAIM",
     "headline": "Drone war at record scale",
     "body": "Russia claims 1,017 drones downed in one night.",
     "source": "Wires — CLAIM",
     "ribbon": "1,017 DOWNED", "ribbon_bg": NAVY, "bg": (27, 42, 74),
     "scene": "ukraine"},
    {"num": 6, "place": "PAKISTAN", "tag": "CONFIRMED",
     "headline": "Troops sent to Saudi Arabia",
     "body": "Send-off held as Houthi attacks on Jeddah continue.",
     "source": "TRENDS MENA — CONFIRMED",
     "ribbon": "TROOPS SENT", "ribbon_bg": (46, 125, 91), "bg": (46, 125, 91),
     "scene": "pakistan"},
    {"num": 7, "place": "DR CONGO", "tag": "CONFIRMED",
     "headline": "Ebola deaths top 6,000",
     "body": "6,025 dead, 12,254 cases — worst outbreak yet.",
     "source": "Govt figures — CONFIRMED",
     "ribbon": "6,025 DEAD", "ribbon_bg": RED, "bg": (31, 111, 107),
     "scene": "ebola"},
    {"num": 8, "place": "LOS ANGELES", "tag": "CONFIRMED",
     "headline": "M5.0 quake, 100+ aftershocks",
     "body": "Strongest LA-area quake since 2014; 15.84M felt it.",
     "source": "CNN · USGS — CONFIRMED",
     "ribbon": "M5.0", "ribbon_bg": RED, "bg": (201, 184, 163),
     "scene": "la"},
    {"num": 9, "place": "TAIWAN", "tag": "CONFIRMED",
     "headline": "DPP doubles its local posts",
     "body": "DPP retakes Taichung; Beijing warns on reunification.",
     "source": "Reuters — CONFIRMED",
     "ribbon": "DPP ×2", "ribbon_bg": NAVY, "bg": (191, 217, 232),
     "scene": "taiwan"},
    {"num": 10, "place": "GAZA", "tag": "CONFIRMED",
     "headline": "Stabilisation force approved",
     "body": "Caretaker cabinet approves pilot deployment into Gaza.",
     "source": "Times of Israel — CONFIRMED",
     "ribbon": "FORCE OK'D", "ribbon_bg": NAVY, "bg": (227, 213, 184),
     "scene": "gaza"},
    {"num": 11, "place": "MARKETS", "tag": "CONFIRMED",
     "headline": "Stocks rebound; S&P +5.6% week",
     "body": "Dow 50,775; Nasdaq +6.7%; Brent $95.44; gold $3,669.",
     "source": "Market data — CONFIRMED",
     "ribbon": "+5.6% WK", "ribbon_bg": (46, 125, 91), "bg": (216, 232, 200),
     "scene": "markets"},
    {"num": 12, "place": "MEASLES", "tag": "CONFIRMED",
     "headline": "Measles deaths at historic low",
     "body": "72,000 died in 2025, down 91% since 2000.",
     "source": "WHO — CONFIRMED",
     "ribbon": "-91%", "ribbon_bg": NAVY, "bg": (207, 224, 240),
     "scene": "measles"},
    {"num": 13, "place": "HORMUZ", "tag": "CLAIM",
     "headline": "Two tankers hit sea mines",
     "body": "2M-barrel supertanker explodes; second tanker burns.",
     "source": "IRNA — CLAIM",
     "ribbon": "2M BARRELS", "ribbon_bg": RED, "bg": (20, 60, 70),
     "scene": "tankers"},
]

DATE_CHECK = [
    "Kuwait: Houthi drone kills 2 Italians (Thu 26 Nov)",
    "US Thanksgiving storm: 961,000 lose power (Thu 26 Nov)",
    "Macy's 100th parade postponed by weather (Thu 26 Nov)",
    "Riyadh: Houthi missile shot down (Fri 28 Nov)",
    "Kyiv: record 162-drone night (Fri 28 Nov)",
]

ALSO = [
    (14, "Houthis offer Saudi ceasefire terms via Oman", "Peter's World", True),
    (15, "Iran's currency crashes past 3M rials to the dollar", "Geopolitiki", True),
    (16, "Trump warns Iran of “very traumatic” outcome if no deal", "Access24", True),
    (17, "Netanyahu–Eisenkot unity talks end with no deal", "Geopolitiki", False),
    (18, "Gaza toll since Oct 2025 ceasefire passes 1,700", "Peter's World", True),
    (19, "Iraq jails seven French nationals for life over IS ties", "AppiSToS", True),
    (20, "Trump hails Sánchez defeat as “great news”", "Fox News", False),
    (21, "France slides into technical recession; deficit 5.6% of GDP", "INSEE", False),
    (22, "Eurozone holds at 51.7 PMI as Germany surges", "ING", False),
    (23, "Germany borrows big for defence; factories shed 177,000 jobs", "Sonar21", True),
    (24, "Norse Atlantic files for bankruptcy, cancels all flights", "Sonar21", True),
    (25, "Red weather warnings across Greece and the Balkans", "GODS", True),
    (26, "College Board hacked with AI tool; names, emails exposed", "NPR", False),
    (27, "Hackers breach US Air Force Cloud One platform", "Erudite", True),
    (28, "AI agents set Black Friday spending record", "Apex Wire", True),
    (29, "Musk doubles SpaceX shares for every US child to two, $18B", "Certi", True),
    (30, "Duterte to face ICC trial from Monday over drug-war killings", "Reuters", False),
    (31, "Shenzhou-23 undocks from Tiangong with Pakistani aboard", "PiQ", True),
    (32, "Japan PM Takaichi approval slips to 60% in Nikkei poll", "The Hear", True),
    (33, "Kim Jong Un may visit China in early December to meet Xi", "The Hear", True),
    (34, "Two killed in Bangladesh clashes after Hasina vow", "PiQ", True),
    (35, "South Korea and Cambodia detain 289 scam suspects", "PiQ", True),
    (36, "Vessels collide off Incheon; Seoul PM orders rescue", "PiQ", True),
    (37, "Hong Kong holds second Election Committee vote since 2021", "PiQ", True),
    (38, "India's Astrobase raises $75M for reusable rockets", "Apex Wire", True),
    (39, "Japan's EV subsidy budget runs out early", "PiQ", True),
    (40, "Uganda launches Africa's first Phase I Moderna Ebola trial", "NRB", True),
    (41, "Ghana seizes 2.75 tonnes of cocaine at Tema port", "World Watch", True),
    (42, "Suspected armed groups kill 14 in Borgu, Nigeria", "World Watch", True),
    (43, "At least 24 dead after boat capsizes in Bayelsa, Nigeria", "Radio Gen.", True),
    (44, "Sudan drone strikes kill 19; 383,000 flee Kordofan", "Radio Gen.", True),
    (45, "South Sudan extends voter registration to 5 Dec", "Radio Gen.", True),
    (46, "Mauritania rescues over 3,000 migrants in ten days", "World Watch", True),
    (47, "AU backs Ethiopia's dialogue proposal on Sudan", "Radio Gen.", True),
    (48, "Honduras bus plunges into ravine, killing 9, injuring 28", "Reuters", False),
    (49, "Guatemala arrests ex-colonel over civil-war massacre", "News Brief", True),
    (50, "Victoria election: ABC projects Coalition victory", "AppiSToS", True),
    (51, "Broc Feeney wins first Supercars title in Adelaide", "Briefpixel", True),
    (52, "Oil and gold climb; Brent $95.44, gold $3,669", "Coinbell", False),
    (53, "SpaceX denies Iran used Starlink in attacks on US forces", "Apex Wire", False),
    (54, "FCC clears SpaceX's 1 million orbital AI satellites", "Apex Wire", True),
    (55, "OpenAI countersues Apple over AI hardware secrets", "Apex Wire", True),
    (56, "Nvidia halts AI server shipments to four SE Asian states", "SlykTech", True),
    (57, "Samsung to debut first humanoid robot at CES 2027", "Apex Wire", True),
    (58, "DeepMind chief credits RSI for Gemini leap", "SurpriseArticle", True),
    (59, "Arsenal salvage 2–2 draw with Man City, stay six clear", "AP", False),
    (60, "Bournemouth's club-record 11th straight win", "AP", False),
    (61, "NFL Sunday: Jaguars 37–20 Titans, Vikings 28–14 Falcons", "Briefpixel", True),
    (62, "Georgia 63–0 Georgia Tech; Auburn wins Iron Bowl", "Briefpixel", True),
    (63, "NHK Trophy: Malinin wins; Shin Ji-a takes gold", "The Hear", True),
    (64, "Dunne wins Qatar F2 feature race, takes six-point lead", "Briefpixel", True),
    (65, "Survivor Series: Bloodline and Team Flair win WarGames", "Briefpixel", True),
    (66, "Gauthier ties NHL monthly goals record, 20 in Nov.", "Briefpixel", True),
    (67, "MLS playoffs: Dallas, LAFC and Cincinnati advance", "Briefpixel", True),
]

# ------------------------------------------------------- illustrations ----
# Every scene is flat vector art drawn with PIL primitives, each on its own
# coloured backdrop (never a shared white backdrop).

def _poly(d, pts, fill):
    d.polygon(pts, fill=fill)


def scene_spain(d, x, y, w, h):
    import math
    cx, cy = x + w // 2, y + h - 14
    cols = ([(31, 78, 156)] * 19 + [(192, 57, 43)] * 16 +
            [(30, 122, 70)] * 8 + [(130, 130, 130)] * 7)
    # two arcs of seat dots, outer row then inner row
    for row, (r, n) in enumerate(((66, 27), (46, 23))):
        for i in range(n):
            ang = math.pi * (1 - i / max(n - 1, 1))
            px = cx + r * math.cos(ang)
            py = cy - r * math.sin(ang) * 0.62
            c = cols[(row * 27 + i) % len(cols)]
            d.ellipse([px - 4, py - 4, px + 4, py + 4], fill=c)
    # ballot box, bottom left
    bx, by = x + 14, y + h - 46
    d.rectangle([bx, by, bx + 52, by + 34], fill=WHITE, outline=NAVY, width=2)
    d.rectangle([bx + 12, by + 6, bx + 40, by + 10], fill=NAVY)
    d.polygon([(bx + 26, by - 16), (bx + 34, by - 2), (bx + 18, by - 2)],
              fill=(192, 57, 43))
    # small Spanish flag, bottom right (clear of the hemicycle arc and
    # the number badge at top right)
    fx, fy = x + w - 62, y + h - 48
    d.rectangle([fx, fy, fx + 48, fy + 8], fill=(192, 57, 43))
    d.rectangle([fx, fy + 8, fx + 48, fy + 18], fill=(255, 214, 0))
    d.rectangle([fx, fy + 18, fx + 48, fy + 26], fill=(192, 57, 43))
    d.line([fx + 2, fy + 26, fx + 2, fy + 44], fill=INK, width=2)


def scene_hormuz(d, x, y, w, h):
    # waves
    for wy, ww in ((y + h - 34, 2), (y + h - 22, 2), (y + h - 10, 3)):
        d.arc([x - 20, wy - 12, x + w + 20, wy + 12], 180, 360,
              fill=(120, 190, 205), width=ww)
    # tanker
    tx, ty = x + 30, y + h - 62
    d.polygon([(tx, ty + 18), (tx + 150, ty + 18), (tx + 138, ty + 34),
               (tx + 8, ty + 34)], fill=(30, 30, 34))
    d.rectangle([tx + 95, ty - 6, tx + 128, ty + 18], fill=(220, 220, 220))
    d.rectangle([tx + 132, ty - 12, tx + 142, ty + 18], fill=(185, 28, 28))
    d.rectangle([tx, ty + 18, tx + 150, ty + 23], fill=(185, 28, 28))
    # sea mine, spiked
    mx, my = x + w - 78, y + h - 52
    for ang in range(0, 360, 45):
        import math
        a = math.radians(ang)
        d.line([mx + 10 * math.cos(a), my + 10 * math.sin(a),
                mx + 17 * math.cos(a), my + 17 * math.sin(a)],
               fill=(20, 20, 20), width=2)
    d.ellipse([mx - 10, my - 10, mx + 10, my + 10], fill=(20, 20, 20))
    # plane top right
    px, py = x + w - 92, y + 16
    d.polygon([(px, py + 8), (px + 34, py), (px + 34, py + 16)], fill=WHITE)
    d.polygon([(px + 8, py + 8), (px + 20, py + 2), (px + 20, py + 14)],
              fill=(200, 210, 220))


def scene_alaska(d, x, y, w, h):
    # mountains
    _poly(d, [(x + 10, y + h - 20), (x + 90, y + 22), (x + 170, y + h - 20)],
          fill=(255, 255, 255))
    _poly(d, [(x + 120, y + h - 20), (x + 210, y + 8), (x + 300, y + h - 20)],
          fill=(176, 196, 214))
    _poly(d, [(x + 90, y + 22), (x + 108, y + 44), (x + 72, y + 44)],
          fill=(220, 232, 240))
    # seismic zigzag
    pts = []
    for i in range(13):
        px = x + 12 + i * (w - 24) / 12
        py = y + h - 44 + (10 if i % 2 == 0 else -10)
        pts.append((px, py))
    d.line(pts, fill=RED, width=3, joint="curve")
    # warning triangle
    tx, ty = x + w - 66, y + 12
    _poly(d, [(tx + 24, ty), (tx + 48, ty + 42), (tx, ty + 42)],
          fill=(255, 214, 0))
    d.polygon([(tx + 24, ty + 6), (tx + 43, ty + 38), (tx + 5, ty + 38)],
              fill=(255, 214, 0), outline=INK)
    d.text((tx + 20, ty + 14), "!", font=gf(16), fill=INK)


def scene_myanmar(d, x, y, w, h):
    d.rectangle([x + 6, y + 55, x + 26, y + h - 4], fill=(90, 50, 40))
    d.rectangle([x + 30, y + 40, x + 52, y + h - 4], fill=(120, 60, 44))
    d.rectangle([x + 40, y + 28, x + 46, y + 40], fill=(120, 60, 44))
    for sx, sy, sr in ((x + 34, y + 18, 7), (x + 42, y + 8, 9), (x + 50, y + 2, 6)):
        d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(200, 190, 180))
    d.rectangle([x + 8, y + h - 4, x + w - 8, y + h], fill=(70, 40, 32))


def scene_ukraine(d, x, y, w, h):
    cx, cy = x + 8, y + h - 8
    for r in (22, 40, 58):
        d.arc([cx - r, cy - r, cx + r, cy + r], 270, 360,
              fill=(90, 140, 190), width=2)
    for dx, dy in ((30, 22), (44, 34), (52, 16), (38, 52), (56, 44)):
        d.ellipse([x + dx - 2, y + dy - 2, x + dx + 2, y + dy + 2],
                  fill=WHITE)
    d.ellipse([x + 46 - 3, y + 28 - 3, x + 46 + 3, y + 28 + 3], fill=RED)


def scene_pakistan(d, x, y, w, h):
    cx, cy = x + w // 2, y + h // 2 + 4
    d.ellipse([cx - 22, cy - 22, cx + 22, cy + 22], fill=WHITE)
    d.ellipse([cx - 13, cy - 22, cx + 31, cy + 22], fill=(46, 125, 91))
    d.polygon([(cx + 8, cy - 12), (cx + 12, cy - 4), (cx + 20, cy - 4),
               (cx + 14, cy + 1), (cx + 16, cy + 9), (cx + 8, cy + 4),
               (cx, cy + 9), (cx + 2, cy + 1), (cx - 6, cy - 4),
               (cx + 2, cy - 4)], fill=WHITE)


def scene_ebola(d, x, y, w, h):
    cx, cy = x + w // 2, y + h // 2
    import math
    for ang in range(0, 360, 30):
        a = math.radians(ang)
        d.line([cx + 14 * math.cos(a), cy + 14 * math.sin(a),
                cx + 21 * math.cos(a), cy + 21 * math.sin(a)],
               fill=(255, 255, 255), width=2)
    d.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], fill=(230, 240, 235))
    d.rectangle([cx - 8, cy - 2, cx + 8, cy + 2], fill=RED)
    d.rectangle([cx - 2, cy - 8, cx + 2, cy + 8], fill=RED)


def scene_la(d, x, y, w, h):
    base = y + h - 6
    for bx, bw, bh in ((4, 12, 46), (18, 10, 62), (30, 14, 38),
                       (46, 10, 54), (58, 8, 30)):
        d.rectangle([x + bx, base - bh, x + bx + bw, base], fill=(70, 70, 78))
    d.line([(x + 30, y + 8), (x + 36, y + 30), (x + 28, y + 52),
            (x + 38, y + 74), (x + 32, y + 96)], fill=RED, width=3)


def scene_taiwan(d, x, y, w, h):
    bx, by = x + 10, y + h - 52
    d.rectangle([bx, by, bx + 42, by + 40], fill=WHITE, outline=NAVY, width=2)
    d.rectangle([bx + 10, by + 6, bx + 32, by + 10], fill=NAVY)
    d.line([(bx + 6, by + 20), (bx + 16, by + 30), (bx + 36, by + 8)],
           fill=(30, 122, 70), width=4)
    d.ellipse([x + 8, y + 8, x + 20, y + 20], fill=(192, 57, 43))
    d.ellipse([x + 40, y + 4, x + 50, y + 14], fill=(31, 78, 156))


def scene_gaza(d, x, y, w, h):
    d.rectangle([x + 8, y + 42, x + 54, y + h - 4], fill=(245, 240, 228),
                outline=(150, 140, 120), width=1)
    for wy in (52, 64, 76):
        d.rectangle([x + 14, y + wy, x + 24, y + wy + 7], fill=(120, 130, 150))
        d.rectangle([x + 34, y + wy, x + 44, y + wy + 7], fill=(120, 130, 150))
    d.line([x + 50, y + 12, x + 50, y + 42], fill=INK, width=2)
    d.polygon([(x + 50, y + 12), (x + 50, y + 26), (x + 30, y + 19)],
              fill=(120, 180, 220))


def scene_markets(d, x, y, w, h):
    # (cx, body_top, body_bottom, wick_top, up) — all y offsets, top < bottom
    candles = [(8, 58, 74, 52, True), (18, 50, 66, 44, True),
               (28, 54, 70, 48, False), (38, 42, 58, 36, True),
               (48, 32, 48, 26, True)]
    for cx, top, bot, wick, up in candles:
        col = (30, 122, 70) if up else (192, 57, 43)
        d.line([x + cx + 3, y + wick, x + cx + 3, y + bot + 6], fill=col,
               width=1)
        d.rectangle([x + cx, y + top, x + cx + 6, y + bot], fill=col)
    d.line([(x + 4, y + 78), (x + 20, y + 66), (x + 36, y + 70),
            (x + 52, y + 48)], fill=NAVY, width=2)


def scene_measles(d, x, y, w, h):
    cx, cy = x + w // 2, y + h // 2 + 6
    _poly(d, [(cx, cy - 26), (cx + 18, cy - 18), (cx + 18, cy + 2),
              (cx, cy + 22), (cx - 18, cy + 2), (cx - 18, cy - 18)],
          fill=(255, 255, 255))
    d.line([(cx - 14, cy - 14), (cx - 4, cy - 4), (cx + 12, cy - 18)],
           fill=(30, 122, 70), width=4)
    d.rectangle([cx + 2, cy - 34, cx + 8, cy - 22], fill=(120, 130, 150))
    d.line([cx + 5, cy - 34, cx + 5, cy - 42], fill=(120, 130, 150), width=2)


def scene_tankers(d, x, y, w, h):
    tx, ty = x + 4, y + h - 44
    d.polygon([(tx, ty + 12), (tx + 48, ty + 12), (tx + 43, ty + 24),
               (tx + 4, ty + 24)], fill=(30, 30, 34))
    d.rectangle([tx + 30, ty - 2, tx + 42, ty + 12], fill=(200, 200, 200))
    for fx, fy, fs in ((tx + 14, ty - 26, 12), (tx + 22, ty - 34, 16),
                       (tx + 30, ty - 24, 10)):
        _poly(d, [(fx, fy + fs), (fx + fs // 2, fy), (fx + fs, fy + fs)],
              fill=(240, 140, 30))
    mx, my = x + w - 14, y + 20
    for ang in range(0, 360, 45):
        import math
        a = math.radians(ang)
        d.line([mx + 6 * math.cos(a), my + 6 * math.sin(a),
                mx + 10 * math.cos(a), my + 10 * math.sin(a)],
               fill=(200, 200, 200), width=2)
    d.ellipse([mx - 6, my - 6, mx + 6, my + 6], fill=(200, 200, 200))


SCENES = {
    "spain": scene_spain, "hormuz": scene_hormuz, "alaska": scene_alaska,
    "myanmar": scene_myanmar, "ukraine": scene_ukraine,
    "pakistan": scene_pakistan, "ebola": scene_ebola, "la": scene_la,
    "taiwan": scene_taiwan, "gaza": scene_gaza, "markets": scene_markets,
    "measles": scene_measles, "tankers": scene_tankers,
}

# Map data (panel-local coords, panel 620x152, origin top-left of map area)
CONTINENTS = [
    [(28, 19), (95, 7), (150, 12), (168, 25), (150, 44), (120, 47),
     (95, 61), (60, 58), (35, 41), (22, 27)],          # N America
    [(105, 66), (135, 61), (150, 76), (140, 106), (120, 112), (105, 89)],
    [(285, 24), (320, 12), (345, 19), (350, 32), (330, 43), (300, 41),
     (282, 32)],                                       # Europe
    [(290, 53), (335, 49), (358, 66), (348, 95), (325, 104), (302, 81),
     (288, 64)],                                       # Africa
    [(350, 12), (560, 7), (595, 24), (580, 47), (540, 58), (505, 61),
     (480, 49), (450, 53), (420, 44), (395, 34), (370, 27), (352, 20)],
    [(515, 95), (555, 90), (572, 102), (545, 112), (518, 107)],  # Oceania
]
PINS = [(1, 295, 38), (2, 440, 53), (3, 45, 15), (4, 505, 58), (5, 375, 25),
        (6, 330, 81), (7, 85, 49), (8, 555, 53), (9, 415, 64), (10, 150, 47),
        (11, 318, 49), (12, 462, 66), (13, 335, 17)]


# ------------------------------------------------------------- layout -----
def draw_header(d):
    # top strip
    d.rectangle([0, 0, W, 26], fill=NAVY)
    f = gf(13)
    tw = d.textlength(TOP_STRIP, font=f)
    d.text(((W - tw) / 2, 6), TOP_STRIP, font=f, fill=WHITE)
    # masthead
    f1 = pf(30)
    t1 = "THE WORLD IN ONE DAY"
    d.text(((W - d.textlength(t1, font=f1)) / 2, 27), t1, font=f1, fill=NAVY)
    f2 = pf(36)
    t2 = "SUNDAY 29 NOVEMBER 2026"
    d.text(((W - d.textlength(t2, font=f2)) / 2, 55), t2, font=f2, fill=INK)
    d.line([16, 98, W - 16, 98], fill=RED, width=2)
    # red italic subhead
    f3 = gfi(15)
    d.text(((W - d.textlength(SUBHEAD, font=f3)) / 2, 104), SUBHEAD,
           font=f3, fill=RED_DK)
    # region chips, centred row
    f4 = gf(10)
    widths = []
    for name, n in REGION_CHIPS:
        widths.append(d.textlength(f"{name} {n}", font=f4) + 16)
    total = sum(widths) + 6 * (len(widths) - 1)
    x = (W - total) / 2
    y = 122
    for (name, n), wd in zip(REGION_CHIPS, widths):
        d.rounded_rectangle([x, y, x + wd, y + 22], radius=11,
                            outline=NAVY, width=1)
        d.text((x + 8, y + 5), f"{name} {n}", font=f4, fill=NAVY)
        x += wd + 6
    # stat band
    d.rectangle([16, 146, W - 16, 194], fill=BAND_BG)
    d.line([16, 146, W - 16, 146], fill=RULE, width=1)
    d.line([16, 194, W - 16, 194], fill=RULE, width=1)
    cell_w = (W - 32) / 6
    for i, (num, label) in enumerate(STAT_BAND):
        cx = 16 + i * cell_w
        if i:
            d.line([cx, 152, cx, 188], fill=RULE, width=1)
        fn = pf(22)
        nw = d.textlength(num, font=fn)
        d.text((cx + (cell_w - nw) / 2, 151), num, font=fn, fill=NAVY)
        fl = gf(8)
        lw = d.textlength(label, font=fl)
        d.text((cx + (cell_w - lw) / 2, 178), label, font=fl, fill=GRAY)


def draw_hero(d, hero, x, y):
    w, h = 322, 248
    d.rectangle([x, y, x + w, y + h], outline=RULE, width=1)
    # illustration with its own backdrop
    d.rectangle([x + 1, y + 1, x + w - 1, y + 130], fill=hero["bg"])
    SCENES[hero["scene"]](d, x + 1, y + 1, w - 2, 129)
    ribbon(d, (x + 9, y + 9, x + 129, y + 31), hero["ribbon"],
           hero["ribbon_bg"], WHITE, gf(10))
    # number badge, top right of illustration
    bx, by = x + w - 32, y + 8
    d.ellipse([bx, by, bx + 22, by + 22], fill=NAVY)
    nb = str(hero["num"])
    d.text((bx + 11 - d.textlength(nb, font=gf(11)) / 2, by + 4), nb,
           font=gf(11), fill=WHITE)
    yy = y + 136
    # dateline + tag
    dl = f"{hero['num']} · {hero['dateline']}"
    draw_bold(d, (x + 8, yy), dl, gf(9), NAVY)
    tw = d.textlength(dl, font=gf(9)) + 8
    d.text((x + 8 + tw + 4, yy), hero["tag"], font=gf(9), fill=RED)
    yy += 16
    # headline
    hl = wrap(d, hero["headline"], pf(17), w - 16)
    yy = draw_wrapped(d, x + 8, yy, hl, pf(17), INK, 20, bold=True)
    yy += 3
    # body
    bl = wrap(d, hero["body"], gf(11), w - 16)
    yy = draw_wrapped(d, x + 8, yy, bl, gf(11), INK, 13)
    yy += 4
    # why it matters
    wl = wrap(d, "Why it matters: " + hero["why"], gfi(10), w - 16)
    yy = draw_wrapped(d, x + 8, yy, wl, gfi(10), (90, 40, 40), 12)
    yy += 3
    d.text((x + 8, yy), hero["source"], font=gf(8), fill=GRAY)


def draw_medium(d, med, x, y):
    w, h = 192, 100
    d.rectangle([x, y, x + w, y + h], outline=RULE, width=1)
    # illustration, left column, own backdrop
    d.rectangle([x + 1, y + 1, x + 62, y + h - 1], fill=med["bg"])
    SCENES[med["scene"]](d, x + 1, y + 1, 61, h - 2)
    ribbon(d, (x + 4, y + 4, x + 59, y + 18), med["ribbon"],
           med["ribbon_bg"], WHITE, gf(7))
    tx = x + 68
    twd = w - 74
    yy = y + 6
    draw_bold(d, (tx, yy), f"{med['num']} · {med['place']}", gf(9), NAVY)
    tw = d.textlength(f"{med['num']} · {med['place']}", font=gf(9))
    d.text((tx + tw + 4, yy), med["tag"], font=gf(8),
           fill=RED if med["tag"] == "CLAIM" else (30, 122, 70))
    yy += 14
    hl = wrap(d, med["headline"], pf(12), twd)
    yy = draw_wrapped(d, tx, yy, hl[:2], pf(12), INK, 14, bold=True)
    yy += 2
    bl = wrap(d, med["body"], gf(9), twd)
    yy = draw_wrapped(d, tx, yy, bl[:2], gf(9), INK, 11)
    yy += 3
    d.text((tx, yy), med["source"], font=gf(7), fill=GRAY)


def draw_map(d, x, y):
    w, h = 620, 152
    d.rectangle([x, y, x + w, y + h], outline=RULE, width=1, fill=(232, 237, 240))
    d.text((x + 10, y + 7), "STORY LOCATOR — WHERE IT HAPPENED",
           font=gf(10), fill=NAVY)
    ox, oy = x, y + 22
    for poly in CONTINENTS:
        pts = [(ox + px, oy + py) for px, py in poly]
        d.polygon(pts, fill=(198, 206, 190), outline=(160, 170, 150))
    for num, px, py in PINS:
        cx, cy = ox + px, oy + py
        d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=RED,
                  outline=WHITE, width=1)
        nb = str(num)
        d.text((cx - d.textlength(nb, font=gf(8)) / 2, cy - 5), nb,
               font=gf(8), fill=WHITE)
    d.text((x + 10, y + h - 16),
           "Red pins 1–13 mark the pictured stories.",
           font=gf(8), fill=GRAY)


def draw_date_check(d, x, y):
    w, h = 364, 152
    d.rectangle([x, y, x + w, y + h], fill=RED_DK)
    d.text((x + 12, y + 9), "DATE CHECK — LEFT OUT ON PURPOSE",
           font=gf(12), fill=WHITE)
    yy = y + 32
    for item in DATE_CHECK:
        d.text((x + 12, yy), "–  " + item, font=gf(9), fill=WHITE)
        yy += 14
    d.line([x + 12, yy + 2, x + w - 12, yy + 2], fill=(255, 255, 255), width=1)
    yy += 8
    fl = wrap(d, "All 67 stories on this page happened or were first "
                 "reported on Sunday 29 November 2026.",
              gf(9), w - 24)
    draw_wrapped(d, x + 12, yy, fl, gf(9), WHITE, 12)


def draw_also(d):
    d.text((16, 830), "ALSO ON SUNDAY — STORIES 14–67, EVERY ONE NUMBERED",
           font=gf(11), fill=NAVY)
    d.line([16, 846, W - 16, 846], fill=RULE, width=1)
    col_w, col_x = 320, [16, 352, 688]
    fnum, fbody, fsrc, ftag = gf(8), gf(8), gf(8), gf(8)
    per_col = 18
    for ci in range(3):
        chunk = ALSO[ci * per_col:(ci + 1) * per_col]
        yy = 852
        for num, headline, src, claim in chunk:
            x = col_x[ci]
            ntxt = f"{num}."
            d.text((x, yy), ntxt, font=fnum, fill=NAVY)
            nx = x + d.textlength(ntxt, font=fnum) + 3
            line = f"{headline} ({src})"
            if claim:
                line += " — CLAIM"
            # safety: truncate headline so the line fits one row
            while (d.textlength(line, font=fbody) > col_w - (nx - x)
                   and len(headline) > 20):
                headline = headline.rsplit(" ", 1)[0]
                line = f"{headline} ({src})"
                if claim:
                    line += " — CLAIM"
            d.text((nx, yy), line, font=fbody, fill=INK)
            if claim:
                cw = d.textlength(line, font=fbody)
                d.text((nx + cw - d.textlength(" — CLAIM", font=ftag), yy),
                       " — CLAIM", font=ftag, fill=RED)
            yy += 8
    # footer
    d.line([16, 992, W - 16, 992], fill=RULE, width=1)
    d.text((16, 997),
           "HOW SURE:  OFFICIAL = government or primary statement  ·  "
           "CONFIRMED = reported by several outlets  ·  REPORTED = single "
           "source  ·  CLAIM = not independently verified",
           font=gf(9), fill=GRAY)
    d.text((16, 1011),
           "Every story happened or was first reported on Sunday 29 November "
           "2026. No speculation shown as fact. Sources: Reuters · AP · "
           "CENTCOM · WHO · USGS · INSEE · S&P Global · Fox News · Times of "
           "Israel · CNN · NPR",
           font=gf(8), fill=GRAY)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    draw_header(d)
    for i, hero in enumerate(HEROES):
        draw_hero(d, hero, 16 + i * 333, 200)
    for i, med in enumerate(MEDIUMS):
        row, col = divmod(i, 5)
        draw_medium(d, med, 16 + col * 200, 456 + row * 108)
    draw_map(d, 16, 672)
    draw_date_check(d, 644, 672)
    draw_also(d)
    img.save(OUT, "PNG", optimize=True)
    print("saved", OUT)


if __name__ == "__main__":
    main()
