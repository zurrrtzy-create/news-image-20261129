#!/usr/bin/env python3
"""render_r1.py — news-image-20261129 draft r1 (revision).
Change 1: artwork reworked to be MORE REALISTIC — richer detail, depth,
shading, texture, lifelike scenes in every illustration and on the map.
Change 2: WHOLE-PAGE POLISH — smoother gradients, softer glows/shadows,
subtle vignette and paper grain, balanced contrast for easy reading.
Text is IDENTICAL to r0 (67 stories, same wording/numbers/dates/order).
Written from scratch in this session. PIL + real fonts only.
"""
import hashlib
import math
import random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1024, 1024
BASE = "/home/hatch/workspace/makefun/news-image-20261129"
FONTS = BASE + "/repo/fonts/"
OUT = BASE + "/work/entry-r1.png"

NAVY = (31, 42, 74)
NAVY_D = (22, 31, 56)
RED = (158, 32, 32)
RED_D = (143, 29, 29)
CREAM = (250, 246, 234)
PAPER = (247, 243, 230)
INK = (32, 32, 30)
GREY = (112, 110, 102)
GREEN = (46, 125, 87)
BAND = (240, 232, 213)
BORDER = (216, 207, 184)


def font(name, size):
    return ImageFont.truetype(FONTS + name, size)


def PF(s):
    return font("PlayfairDisplay.ttf", s)


def EB(s):
    return font("EBGaramond.ttf", s)


def EBI(s):
    return font("EBGaramond-Italic.ttf", s)


def vgrad(w, h, top, bottom):
    """Vertical gradient image."""
    img = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(img)
    for y in range(h):
        t = y / max(1, h - 1)
        c = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        d.line([(0, y), (w, y)], fill=c)
    return img


def hgrad(w, h, left, right):
    img = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(img)
    for x in range(w):
        t = x / max(1, w - 1)
        c = tuple(int(left[i] + (right[i] - left[i]) * t) for i in range(3))
        d.line([(x, 0), (x, h)], fill=c)
    return img


def glow(img, cx, cy, rx, ry, color, alpha):
    """Soft radial glow: concentric ellipses, fading outward."""
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    steps = 24
    for i in range(steps, 0, -1):
        t = i / steps
        a = int(alpha * (1 - t) * 0.55)
        d.ellipse([cx - rx * t, cy - ry * t, cx + rx * t, cy + ry * t],
                  fill=color + (a,))
    img.alpha_composite(layer)


def card_shadow(img, box, radius=6, blur=5, alpha=55, dy=3):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    x0, y0, x1, y1 = box
    d.rounded_rectangle([x0, y0 + dy, x1, y1 + dy], radius=radius,
                        fill=(45, 38, 24, alpha))
    layer = layer.filter(ImageFilter.GaussianBlur(blur))
    img.alpha_composite(layer)


def wrap(draw, text, fnt, maxw):
    words = text.split()
    lines, cur = [], ""
    for wd in words:
        t = (cur + " " + wd).strip()
        if draw.textlength(t, font=fnt) <= maxw:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def ribbon(draw, x, y, text, fill, maxw=None, size=11):
    """Pill ribbon with auto-shrink so the text always fits on one line."""
    f = EB(size)
    w = draw.textlength(text, font=f) + 14
    while maxw and w > maxw and size > 6:
        size -= 1
        f = EB(size)
        w = draw.textlength(text, font=f) + 14
    draw.rounded_rectangle([x, y, x + w, y + 16], radius=8, fill=fill)
    draw.text((x + 7, y + 2), text, font=f, fill=(255, 255, 255))
    return w


def badge(draw, cx, cy, r, num):
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=NAVY,
                 outline=(255, 255, 255), width=2)
    f = EB(13)
    tw = draw.textlength(str(num), font=f)
    draw.text((cx - tw / 2, cy - 8), str(num), font=f, fill=(255, 255, 255))


# ---------------------------------------------------------------- text data
TOP_STRIP = ("67 STORIES \u00b7 11 REGIONS \u00b7 20 FIELDS \u00b7 "
             "EVERY ONE FROM SUNDAY 29 NOVEMBER 2026")
MASTHEAD = "THE WORLD IN ONE DAY"
DATE_LINE = "SUNDAY 29 NOVEMBER 2026"
SUBHEAD = "Spain swings right \u00b7 Mines in the Strait of Hormuz \u00b7 M7.4 shakes Alaska"

CHIPS = [("MIDDLE EAST", 10), ("EUROPE", 8), ("N. AMERICA", 6), ("ASIA", 12),
         ("AFRICA", 9), ("LATIN AM.", 2), ("OCEANIA", 2), ("MARKETS", 2),
         ("TECH", 6), ("HEALTH", 1), ("SPORT", 9)]

STAT_BAND = [("184 / 350", "SPAIN: RIGHT-BLOC SEATS"),
             ("2", "TANKERS HIT BY MINES"),
             ("M7.4", "ALASKA QUAKE"),
             ("6,025", "EBOLA DEATHS IN DRC"),
             ("79.6%", "SPAIN ELECTION TURNOUT"),
             ("+5.6%", "S&P 500 THIS WEEK")]

HEROES = [
    dict(num=1, ribbon="184 OF 350", rfill=NAVY,
         dateline="1 \u00b7 MADRID \u00b7 SUN 29 NOV", tag="CONFIRMED",
         headline="SPAIN SWINGS RIGHT",
         body=("PP 132 and Vox 52 win a combined majority. S\u00e1nchez concedes "
               "after eight years. Vox enters national government for the "
               "first time since democracy."),
         why="Ends the EU's last heavyweight centre-left government.",
         source="Reuters \u00b7 EFE \u2014 CONFIRMED"),
    dict(num=2, ribbon="DRONE STOPPED", rfill=RED,
         dateline="2 \u00b7 STRAIT OF HORMUZ \u00b7 SUN 29 NOV", tag="CONFIRMED",
         headline="MINE DRONE DESTROYED",
         body=("A US aircraft destroys an IRGC sea drone as it tries to lay "
               "mines in the Strait of Hormuz, before any are laid. Transit "
               "routes stay clear."),
         why="The oil artery stays open \u2014 for now.",
         source="CENTCOM \u2014 CONFIRMED"),
    dict(num=3, ribbon="M7.4", rfill=RED,
         dateline="3 \u00b7 RAT ISLANDS, ALASKA \u00b7 SUN 29 NOV", tag="CONFIRMED",
         headline="M7.4 SHAKES ALASKA",
         body=("A magnitude 7.4 quake strikes the Rat Islands, 700 miles from "
               "mainland Alaska. A tsunami warning for the Aleutians is "
               "downgraded to an advisory."),
         why="The day's most dramatic event \u2014 no West Coast risk.",
         source="AP \u00b7 USGS \u2014 CONFIRMED"),
]

# (num, place, tag, tag_is_claim, ribbon, ribbon_fill, headline, body, source)
MEDIUMS = [
    (4, "MYANMAR", "CLAIM", True, "~50 KILLED", RED,
     "Airstrikes kill ~50 over the weekend",
     "Wedding venue and market hit; 3-day toll passes 70.",
     "AFP / AP \u2014 CLAIM (witness counts)"),
    (5, "UKRAINE", "CLAIM", True, "1,017 DOWNED", NAVY,
     "Drone war at record scale",
     "Russia claims 1,017 drones downed in one night.",
     "TASS \u2014 CLAIM"),
    (6, "PAKISTAN", "CONFIRMED", False, "TROOPS SENT", GREEN,
     "Troops sent to Saudi Arabia",
     "Sent to defend as Houthi attacks on Jeddah continue.",
     "TRENDS MENA \u2014 CONFIRMED"),
    (7, "DR CONGO", "CONFIRMED", False, "6,025 DEAD", RED,
     "Ebola deaths top 6,000",
     "6,025 dead, 12,254 cases \u2014 worst outbreak yet.",
     "Govt figures \u2014 CONFIRMED"),
    (8, "LOS ANGELES", "CONFIRMED", False, "M5.0", NAVY,
     "M5.0 quake, 100+ aftershocks",
     "Strongest LA-area quake since 2014; 15.84M felt it.",
     "CNN \u00b7 USGS \u2014 CONFIRMED"),
    (9, "TAIWAN", "CONFIRMED", False, "DPP \u00d72", NAVY,
     "DPP doubles its local posts",
     "DPP retakes Taichung; Beijing warns on reunification.",
     "Reuters \u2014 CONFIRMED"),
    (10, "GAZA", "CONFIRMED", False, "FORCE OK'D", NAVY,
     "Stabilisation force approved",
     "Caretaker cabinet approves pilot deployment into Gaza.",
     "Times of Israel \u2014 CONFIRMED"),
    (11, "MARKETS", "CONFIRMED", False, "+5.6% WK", GREEN,
     "Stocks rebound: S&P +5.6% week",
     "Dow 50,775; Nasdaq +6.7%; Brent $95.44; gold $3,669.",
     "Market data \u2014 CONFIRMED"),
    (12, "MEASLES", "CONFIRMED", False, "\u221291%", NAVY,
     "Measles deaths at historic low",
     "72,000 died in 2025, down 91% since 2000.",
     "WHO \u2014 CONFIRMED"),
    (13, "HORMUZ", "CLAIM", True, "2M BARRELS", RED,
     "Two tankers hit sea mines",
     "2M-barrel supertanker explodes; second tanker burns.",
     "IRNA \u2014 CLAIM"),
]

DATE_CHECK = ["Kuwait: Houthi drone kills 2 Italians (Thu 26 Nov)",
              "US Thanksgiving storm: 961,000 lose power (Thu 26 Nov)",
              "Macy's 100th parade postponed by weather (Thu 26 Nov)",
              "Riyadh: Houthi missile shot down (Fri 28 Nov)",
              "Kyiv: record 162-drone night (Fri 28 Nov)"]

# (num, headline, source, is_claim)
ALSO = [
    (14, "Houthis offer Saudi ceasefire terms via Oman", "Peter's World", True),
    (15, "Iran's currency crashes past 3M rials to the dollar", "Geopolitiki", True),
    (16, 'Trump warns Iran of "very traumatic" outcome if no deal', "Access24", True),
    (17, "Netanyahu\u2013Eisenkot unity talks end with no deal", "Geopolitiki", True),
    (18, "Gaza toll since Oct 2025 ceasefire passes 1,700", "Peter's World", True),
    (19, "Iraq jails seven French nationals for life over IS ties", "AppiSToS", True),
    (20, 'Trump hails S\u00e1nchez defeat as "great news"', "Fox News", False),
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
    (59, "Arsenal salvage 2\u20132 draw with Man City, stay six clear", "AP", False),
    (60, "Bournemouth's club-record 11th straight win", "AP", False),
    (61, "NFL Sunday: Jaguars 37\u201320 Titans, Vikings 28\u201314 Falcons", "Briefpixel", True),
    (62, "Georgia 63\u20130 Georgia Tech; Auburn wins Iron Bowl", "Briefpixel", True),
    (63, "NHK Trophy: Malinin wins; Shin Ji-a takes gold", "The Hear", True),
    (64, "Dunne wins Qatar F2 feature race, takes six-point lead", "Briefpixel", True),
    (65, "Survivor Series: Bloodline and Team Flair win WarGames", "Briefpixel", True),
    (66, "Gauthier ties NHL monthly goals record, 20 in Nov.", "Briefpixel", True),
    (67, "MLS playoffs: Dallas, LAFC and Cincinnati advance", "Briefpixel", True),
]

FOOTER_HOW = ("HOW SURE: OFFICIAL = government or primary statement \u00b7 "
              "CONFIRMED = reported by several outlets \u00b7 REPORTED = single "
              "source \u00b7 CLAIM = not independently verified")
FOOTER_SRC = ("Every story happened or was first reported on Sunday 29 November "
              "2026. No speculation shown as fact. Sources: Reuters \u00b7 AP \u00b7 "
              "CENTCOM \u00b7 WHO \u00b7 USGS \u00b7 INSEE \u00b7 S&P Global \u00b7 Fox News \u00b7 "
              "Times of Israel \u00b7 CNN \u00b7 NPR")


def draw_top(img, d):
    """Top strip, masthead, subhead, region chips, stat band."""
    # soft vertical gradient strip instead of a flat slab
    strip = vgrad(W, 26, (38, 50, 86), (26, 35, 62))
    img.paste(strip, (0, 0))
    f = EB(13)
    tw = d.textlength(TOP_STRIP, font=f)
    d.text(((W - tw) / 2, 6), TOP_STRIP, font=f, fill=(235, 238, 245))
    # masthead: warm paper glow behind the title
    glow(img, W // 2, 62, 330, 46, (255, 252, 240), 60)
    d = ImageDraw.Draw(img)
    f1 = PF(42)
    tw = d.textlength(MASTHEAD, font=f1)
    d.text(((W - tw) / 2, 26), MASTHEAD, font=f1, fill=NAVY_D)
    f2 = PF(30)
    tw = d.textlength(DATE_LINE, font=f2)
    d.text(((W - tw) / 2, 76), DATE_LINE, font=f2, fill=NAVY_D)
    d.line([(8, 118), (W - 8, 118)], fill=RED, width=2)
    f3 = EBI(16)
    tw = d.textlength(SUBHEAD, font=f3)
    d.text(((W - tw) / 2, 124), SUBHEAD, font=f3, fill=RED)
    # region chips, centred row
    f4 = EB(11)
    widths = []
    for name, n in CHIPS:
        t = "%s %d" % (name, n)
        widths.append(d.textlength(t, font=f4) + 16)
    gap = 8
    total = sum(widths) + gap * (len(CHIPS) - 1)
    x = (W - total) / 2
    y = 144
    for (name, n), w in zip(CHIPS, widths):
        t = "%s %d" % (name, n)
        d.rounded_rectangle([x, y, x + w, y + 20], radius=10,
                            outline=NAVY, width=1, fill=(255, 255, 255))
        d.text((x + 8, y + 4), t, font=f4, fill=NAVY)
        x += w + gap
    # stat band: soft gradient + hairline dividers
    band = vgrad(W - 16, 48, (243, 236, 217), (233, 223, 198))
    img.paste(band, (8, 168))
    d = ImageDraw.Draw(img)
    d.rectangle([8, 168, W - 8, 216], outline=BORDER, width=1)
    colw = (W - 16) / 6
    for i, (num, label) in enumerate(STAT_BAND):
        cx = 8 + colw * i + colw / 2
        f5 = PF(26)
        tw = d.textlength(num, font=f5)
        d.text((cx - tw / 2, 172), num, font=f5, fill=NAVY_D)
        f6 = EB(9)
        tw = d.textlength(label, font=f6)
        d.text((cx - tw / 2, 200), label, font=f6, fill=GREY)
        if i:
            d.line([(8 + colw * i, 174), (8 + colw * i, 210)],
                   fill=(205, 196, 172), width=1)


# ---------------------------------------------------------------- hero art
# Each hero art function draws into a fresh RGB image of the art box
# (328 x 128) with layered gradients, shading, texture and depth.

def art_spain(w, h):
    """Parliament hemicycle, ballot box and waving Spanish flag."""
    img = vgrad(w, h, (253, 240, 214), (240, 220, 188)).convert("RGBA")
    d = ImageDraw.Draw(img)
    # warm radial light from top-left
    glow(img, 60, 10, 190, 90, (255, 250, 225), 70)
    d = ImageDraw.Draw(img)
    # floor shadow under the hemicycle
    d.ellipse([40, 108, 290, 126], fill=(214, 196, 158, 255))
    # hemicycle: 5 arcs of seats, party colours, each dot shaded
    cx, cy = w // 2, 138
    parties = [(43, 108, 176), (47, 158, 68), (192, 57, 43), (120, 120, 118)]
    counts = [132, 52, 116, 50]  # PP, Vox, PSOE, others (scaled to dots)
    rnd = random.Random(11)
    dot_i = 0
    total_dots = 5 * 34
    flat = []
    for c, n in zip(parties, counts):
        flat += [c] * int(n / 350.0 * total_dots)
    while len(flat) < total_dots:
        flat.append((120, 120, 118))
    rnd.shuffle(flat)
    for row in range(5):
        r = 100 - row * 10
        n = 34 - row
        for i in range(n):
            ang = math.pi * (0.08 + 0.84 * i / max(1, n - 1))
            px = cx - r * math.cos(ang)
            py = cy - r * math.sin(ang) * 0.58
            col = flat[dot_i % len(flat)]
            dot_i += 1
            d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=col)
            d.ellipse([px - 3, py + 1, px + 3, py + 3],
                      fill=(tuple(max(0, v - 45) for v in col)))
    # speaker's desk at the front of the arc
    d.rounded_rectangle([cx - 26, 112, cx + 26, 124], radius=3, fill=(122, 84, 52))
    d.rectangle([cx - 26, 112, cx + 26, 116], fill=(150, 108, 70))
    # ballot box, left, with 3D shading; a white ballot with a red header
    # slides into a dark slot on the box top
    bx, by = 14, 62
    d.rectangle([bx, by + 6, bx + 46, by + 52], fill=(238, 236, 228))
    d.rectangle([bx, by + 6, bx + 46, by + 12], fill=(214, 212, 202))
    d.rectangle([bx + 46, by + 6, bx + 52, by + 52], fill=(196, 194, 184))
    d.rectangle([bx + 10, by + 6, bx + 30, by + 9], fill=(70, 68, 64))
    d.polygon([(bx + 12, by + 8), (bx + 28, by + 8), (bx + 30, by - 12),
               (bx + 14, by - 12)], fill=(252, 252, 248))
    d.polygon([(bx + 12, by + 8), (bx + 28, by + 8), (bx + 29, by - 2),
               (bx + 13, by - 2)], fill=(252, 252, 248))
    d.polygon([(bx + 14, by - 12), (bx + 30, by - 12), (bx + 29, by - 4),
               (bx + 13, by - 4)], fill=(186, 44, 40))
    d.line([(bx + 6, by + 52), (bx + 56, by + 52)], fill=(150, 148, 138), width=1)
    # Spanish flag, right, waving with fold shading
    fx, fy = 258, 30
    pole_x = fx + 62
    d.line([(pole_x, fy - 8), (pole_x, fy + 78)], fill=(90, 80, 66), width=3)
    d.ellipse([pole_x - 3, fy - 12, pole_x + 3, fy - 6], fill=(196, 164, 60))
    for s in range(6):
        x0 = fx + s * 10
        wave = int(4 * math.sin(s * 1.1))
        d.polygon([(x0, fy + wave), (x0 + 10, fy + wave),
                   (x0 + 10, fy + 14 + wave), (x0, fy + 14 + wave)],
                  fill=(198, 52, 40) if s % 2 == 0 else (214, 64, 48))
        d.polygon([(x0, fy + 14 + wave), (x0 + 10, fy + 14 + wave),
                   (x0 + 10, fy + 34 + wave), (x0, fy + 34 + wave)],
                  fill=(246, 214, 92) if s % 2 == 0 else (250, 226, 120))
        d.polygon([(x0, fy + 34 + wave), (x0 + 10, fy + 34 + wave),
                   (x0 + 10, fy + 48 + wave), (x0, fy + 48 + wave)],
                  fill=(198, 52, 40) if s % 2 == 0 else (214, 64, 48))
    d.ellipse([fx - 4, fy + 74, fx + 70, fy + 82], fill=(214, 196, 158, 255))
    return img


def art_hormuz(w, h):
    """Strait at dusk: tanker, mine-laying drone boat, sea mine, sun glow."""
    img = vgrad(w, h, (16, 62, 78), (10, 44, 60)).convert("RGBA")
    d = ImageDraw.Draw(img)
    # dusk sun glow top-right
    glow(img, w - 40, 8, 120, 60, (255, 190, 110), 90)
    d = ImageDraw.Draw(img)
    d.ellipse([w - 58, -6, w - 22, 30], fill=(255, 214, 140))
    d.ellipse([w - 52, 0, w - 28, 24], fill=(255, 232, 180))
    # distant coastline haze
    d.polygon([(0, 62), (70, 52), (150, 60), (210, 50), (w, 58), (w, 66),
               (0, 66)], fill=(38, 88, 100))
    # sea: layered wave bands with foam highlights
    for i, y in enumerate(range(66, h, 9)):
        shade = 14 + i * 3
        d.line([(0, y), (w, y)], fill=(shade, 58 + i * 2, 74), width=3)
        for x in range(0, w, 46):
            off = (x * 7 + i * 13) % 46
            d.arc([x + off - 8, y - 3, x + off + 8, y + 5], 200, 340,
                  fill=(150 + i * 4, 200, 210), width=1)
    # tanker: hull with shading, deck, containers, funnel
    tx, ty = 30, 74
    d.polygon([(tx, ty), (tx + 150, ty), (tx + 138, ty + 22), (tx + 10, ty + 22)],
              fill=(24, 30, 44))
    d.polygon([(tx, ty), (tx + 150, ty), (tx + 150, ty + 4), (tx, ty + 4)],
              fill=(178, 44, 36))
    d.rectangle([tx + 18, ty - 16, tx + 46, ty], fill=(196, 74, 52))
    d.rectangle([tx + 18, ty - 16, tx + 46, ty - 11], fill=(214, 96, 72))
    for j, cc in enumerate([(58, 122, 160), (196, 150, 60), (120, 150, 90)]):
        cx0 = tx + 56 + j * 26
        d.rectangle([cx0, ty - 14, cx0 + 22, ty], fill=cc)
        d.rectangle([cx0, ty - 14, cx0 + 22, ty - 10], fill=tuple(min(255, v + 30) for v in cc))
    d.rectangle([tx + 128, ty - 22, tx + 140, ty], fill=(150, 40, 34))
    # hull reflection
    for i in range(5):
        d.line([(tx + 12 + i * 4, ty + 26 + i * 4),
                (tx + 128 - i * 6, ty + 26 + i * 4)],
               fill=(120, 150, 165), width=1)
    # mine-laying drone boat with wake
    ux, uy = 218, 92
    d.polygon([(ux, uy), (ux + 44, uy), (ux + 38, uy + 10), (ux + 6, uy + 10)],
              fill=(150, 152, 146))
    d.rectangle([ux + 12, uy - 8, ux + 24, uy], fill=(120, 122, 116))
    d.line([(ux + 18, uy - 8), (ux + 18, uy - 16)], fill=(90, 92, 86), width=2)
    d.ellipse([ux + 16, uy - 19, ux + 20, uy - 15], fill=(200, 60, 50))
    for i in range(4):
        d.arc([ux - 14 - i * 8, uy - 6 + i * 2, ux + 52 + i * 8, uy + 22],
              20, 160, fill=(180, 210, 215), width=1)
    # sea mine: spiked sphere, half-submerged, with highlight
    mx, my = 288, 104
    for ang in range(0, 360, 30):
        a = math.radians(ang)
        d.line([(mx + 7 * math.cos(a), my + 7 * math.sin(a)),
                (mx + 13 * math.cos(a), my + 13 * math.sin(a))],
               fill=(10, 12, 16), width=2)
    d.ellipse([mx - 8, my - 8, mx + 8, my + 8], fill=(16, 18, 22))
    d.ellipse([mx - 5, my - 6, mx - 1, my - 2], fill=(90, 95, 105))
    d.arc([mx - 14, my - 2, mx + 14, my + 10], 10, 170, fill=(170, 205, 210), width=1)
    # birds
    for bx, by in [(90, 26), (120, 18), (150, 30)]:
        d.arc([bx - 5, by - 4, bx, by + 2], 200, 340, fill=(220, 225, 225), width=1)
        d.arc([bx, by - 4, bx + 5, by + 2], 200, 340, fill=(220, 225, 225), width=1)
    return img


def art_alaska(w, h):
    """Layered snowy ranges, seismograph trace, warning triangle."""
    img = vgrad(w, h, (214, 230, 240), (176, 198, 214)).convert("RGBA")
    d = ImageDraw.Draw(img)
    glow(img, 270, 6, 110, 46, (255, 246, 214), 80)
    d = ImageDraw.Draw(img)
    d.ellipse([252, -8, 296, 30], fill=(255, 240, 190))
    # soft clouds
    for cx, cy, cw in [(60, 22, 46), (150, 14, 60), (210, 30, 40)]:
        d.ellipse([cx, cy, cx + cw, cy + 12], fill=(255, 255, 255))
        d.ellipse([cx + 10, cy - 5, cx + cw - 8, cy + 8], fill=(245, 248, 250))
    # far range
    d.polygon([(0, 96), (60, 52), (110, 84), (170, 46), (230, 88), (290, 58),
               (w, 92), (w, h), (0, h)], fill=(158, 178, 196))
    d.polygon([(60, 52), (78, 66), (96, 54), (110, 84)], fill=(240, 244, 248))
    d.polygon([(170, 46), (188, 62), (206, 50), (230, 88)], fill=(240, 244, 248))
    # mid range with rock texture strokes
    d.polygon([(0, 112), (80, 66), (140, 104), (210, 62), (270, 100), (w, 78),
               (w, h), (0, h)], fill=(110, 132, 156))
    d.polygon([(80, 66), (98, 82), (116, 70), (140, 104)], fill=(238, 242, 246))
    d.polygon([(210, 62), (228, 78), (246, 66), (270, 100)], fill=(238, 242, 246))
    rnd = random.Random(5)
    for _ in range(26):
        x = rnd.randint(10, w - 10)
        y = rnd.randint(84, 118)
        d.line([(x, y), (x + rnd.randint(4, 10), y + 2)], fill=(88, 108, 132), width=1)
    # near range, darkest, with snow cap
    d.polygon([(0, h), (0, 118), (120, 92), (200, 116), (280, 96), (w, 112),
               (w, h)], fill=(74, 94, 120))
    d.polygon([(120, 92), (138, 106), (156, 96), (200, 116)], fill=(226, 234, 240))
    # seismograph trace across the foothills
    pts = []
    x = 6
    y = 108
    rnd = random.Random(9)
    while x < w - 6:
        pts.append((x, y))
        x += rnd.randint(5, 9)
        y += rnd.choice([-14, -8, -3, 2, 6, 12, 18, -20])
        y = max(88, min(122, y))
    d.line(pts, fill=(196, 40, 36), width=2, joint="curve")
    # warning triangle, bottom-right, with soft shadow
    tx, ty = w - 52, h - 44
    d.polygon([(tx, ty + 34), (tx + 44, ty + 34), (tx + 22, ty)],
              fill=(246, 196, 40), outline=(30, 30, 30), width=2)
    f = EB(20)
    d.text((tx + 18, ty + 12), "!", font=f, fill=(30, 30, 30))
    return img


def draw_hero(img, x, y, hero, art_fn):
    """One hero card: art box on top, text below. Text identical to r0."""
    d = ImageDraw.Draw(img)
    w = 328
    card_shadow(img, (x, y, x + w, y + 244), radius=6, blur=5, alpha=55)
    d.rounded_rectangle([x, y, x + w, y + 244], radius=6,
                        fill=CREAM, outline=BORDER, width=1)
    art = art_fn(w, 128).convert("RGBA")
    img.paste(art, (x, y))
    d = ImageDraw.Draw(img)
    ribbon(d, x + 8, y + 8, hero["ribbon"], hero["rfill"], maxw=150)
    badge(d, x + w - 18, y + 18, 11, hero["num"])
    ty = y + 132
    f_dl = EB(11)
    d.text((x + 8, ty), hero["dateline"], font=f_dl, fill=NAVY)
    tw = d.textlength(hero["tag"], font=f_dl)
    d.text((x + w - 8 - tw, ty), hero["tag"], font=f_dl, fill=RED)
    f_h = PF(19)
    d.text((x + 8, ty + 16), hero["headline"], font=f_h, fill=NAVY_D)
    f_b = EB(12)
    lines = wrap(d, hero["body"], f_b, w - 16)
    ly = ty + 42
    for ln in lines[:3]:
        d.text((x + 8, ly), ln, font=f_b, fill=INK)
        ly += 14
    f_w = EBI(12)
    d.text((x + 8, y + 218), "Why it matters: " + hero["why"], font=f_w, fill=GREY)
    f_s = EB(10)
    d.text((x + 8, y + 234), hero["source"], font=f_s, fill=GREY)


# ---------------------------------------------------------------- medium art
# Each scene is 60 x 60: small but detailed, with depth, shading and a
# distinct backdrop per panel (never one uniform white).

def _scene_base(top, bottom):
    return vgrad(60, 60, top, bottom).convert("RGBA")


def art_myanmar():
    img = _scene_base((232, 140, 90), (120, 60, 90))
    d = ImageDraw.Draw(img)
    glow(img, 30, 8, 40, 22, (255, 200, 130), 70)
    d = ImageDraw.Draw(img)
    d.ellipse([42, 4, 56, 18], fill=(255, 226, 170))
    for bx, bw, bh in [(2, 12, 34), (16, 10, 44), (28, 14, 28), (44, 10, 38)]:
        d.rectangle([bx, 60 - bh, bx + bw, 60], fill=(52, 34, 52))
        for wy in range(60 - bh + 5, 56, 8):
            for wx in range(bx + 2, bx + bw - 2, 5):
                d.rectangle([wx, wy, wx + 2, wy + 3], fill=(255, 200, 110))
    # smoke plume rising from the middle block
    for i, (sx, sy, sr) in enumerate([(22, 22, 5), (20, 14, 7), (24, 6, 9)]):
        d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr],
                  fill=(150, 140, 150, 200 - i * 40))
    return img


def art_ukraine():
    img = _scene_base((14, 24, 52), (30, 48, 88)).convert("RGBA")
    d = ImageDraw.Draw(img)
    rnd = random.Random(3)
    for _ in range(26):
        x, y = rnd.randint(2, 58), rnd.randint(2, 40)
        d.ellipse([x, y, x + 1, y + 1], fill=(255, 255, 255))
    # radar sweep
    d.arc([6, 10, 54, 58], 180, 330, fill=(90, 200, 120), width=2)
    d.arc([14, 18, 46, 50], 180, 330, fill=(90, 200, 120), width=1)
    d.line([(30, 34), (48, 16)], fill=(120, 230, 150), width=2)
    # drone dots with red lights
    for dx, dy in [(14, 12), (40, 8), (50, 26), (22, 20)]:
        d.ellipse([dx - 1, dy - 1, dx + 1, dy + 1], fill=(200, 220, 230))
        d.ellipse([dx + 2, dy, dx + 3, dy + 1], fill=(230, 60, 50))
    # horizon glow
    d.rectangle([0, 52, 60, 60], fill=(70, 90, 120))
    d.polygon([(0, 52), (60, 52), (60, 60), (0, 60)], fill=(58, 76, 104))
    return img


def art_pakistan():
    img = _scene_base((16, 110, 70), (10, 84, 52)).convert("RGBA")
    d = ImageDraw.Draw(img)
    for i in range(6):
        d.line([(0, 8 + i * 9), (60, 4 + i * 9)], fill=(22, 122, 80), width=1)
    # white crescent + star
    d.ellipse([18, 14, 44, 40], fill=(255, 255, 255))
    d.ellipse([23, 16, 46, 38], fill=(16, 110, 70))
    d.polygon([(40, 20), (42, 25), (47, 25), (43, 28), (44, 33), (40, 30),
               (36, 33), (37, 28), (33, 25), (38, 25)], fill=(255, 255, 255))
    return img


def art_drc():
    img = _scene_base((22, 110, 110), (14, 78, 84)).convert("RGBA")
    d = ImageDraw.Draw(img)
    # medical tent with shading
    d.polygon([(6, 44), (30, 20), (54, 44)], fill=(238, 240, 234))
    d.polygon([(30, 20), (54, 44), (42, 44)], fill=(214, 220, 210))
    d.rectangle([10, 44, 50, 56], fill=(226, 230, 222))
    d.rectangle([26, 46, 34, 56], fill=(120, 60, 50))
    # red cross sign
    d.rectangle([44, 6, 56, 10], fill=(255, 255, 255))
    d.rectangle([48, 2, 52, 14], fill=(255, 255, 255))
    d.rectangle([46, 8, 54, 10], fill=(200, 40, 40))
    d.rectangle([48, 4, 52, 12], fill=(200, 40, 40))
    # vaccine vial
    d.rectangle([8, 30, 14, 44], fill=(200, 220, 230))
    d.rectangle([9, 26, 13, 30], fill=(180, 60, 60))
    return img


def art_la():
    img = _scene_base((250, 196, 140), (214, 150, 110)).convert("RGBA")
    d = ImageDraw.Draw(img)
    d.ellipse([40, 6, 54, 20], fill=(255, 226, 160))
    for bx, bw, bh in [(2, 10, 26), (14, 8, 34), (24, 12, 22), (38, 9, 30),
                       (48, 10, 20)]:
        d.rectangle([bx, 52 - bh, bx + bw, 52], fill=(90, 70, 66))
        for wy in range(52 - bh + 4, 50, 7):
            d.rectangle([bx + 2, wy, bx + 4, wy + 2], fill=(255, 210, 130))
    # cracked ground: red fault zigzag
    d.polygon([(0, 52), (60, 52), (60, 60), (0, 60)], fill=(120, 96, 84))
    d.line([(4, 53), (14, 57), (22, 53), (32, 58), (44, 54), (56, 57)],
           fill=(196, 50, 40), width=2)
    return img


def art_taiwan():
    img = _scene_base((214, 232, 242), (180, 210, 226)).convert("RGBA")
    d = ImageDraw.Draw(img)
    for gy in range(6, 60, 12):
        d.line([(0, gy), (60, gy)], fill=(196, 220, 232), width=1)
    # ballot box with green check
    d.rectangle([12, 22, 48, 54], fill=(250, 250, 248))
    d.rectangle([12, 22, 48, 28], fill=(226, 230, 232))
    d.rectangle([12, 54, 48, 56], fill=(200, 204, 206))
    d.line([(18, 38), (26, 47), (42, 26)], fill=(40, 160, 90), width=4)
    d.rectangle([26, 12, 34, 22], fill=(240, 240, 238))
    return img


def art_gaza():
    img = _scene_base((238, 228, 204), (214, 202, 172)).convert("RGBA")
    d = ImageDraw.Draw(img)
    for gy in range(4, 60, 10):
        d.line([(0, gy), (60, gy)], fill=(200, 188, 156), width=1)
    for gx in range(4, 60, 10):
        d.line([(gx, 0), (gx, 60)], fill=(200, 188, 156), width=1)
    # building blueprint with windows
    d.rectangle([14, 14, 46, 56], outline=(90, 80, 64), width=2)
    for wy in range(20, 52, 9):
        for wx in range(19, 44, 9):
            d.rectangle([wx, wy, wx + 5, wy + 5], fill=(140, 160, 190))
    d.rectangle([14, 14, 46, 20], fill=(150, 170, 200))
    # small blue flag
    d.line([(46, 14), (46, 4)], fill=(90, 80, 64), width=1)
    d.polygon([(46, 4), (56, 7), (46, 10)], fill=(60, 110, 180))
    return img


def art_markets():
    img = _scene_base((226, 240, 214), (200, 224, 186)).convert("RGBA")
    d = ImageDraw.Draw(img)
    for gy in range(8, 60, 11):
        d.line([(0, gy), (60, gy)], fill=(190, 210, 176), width=1)
    # candlesticks with wicks
    candles = [(8, 30, 40, (40, 160, 90)), (18, 26, 34, (40, 160, 90)),
               (28, 38, 44, (200, 60, 50)), (38, 20, 26, (40, 160, 90)),
               (48, 12, 20, (40, 160, 90))]
    for cx, top, bot, col in candles:
        d.line([(cx + 3, top - 5), (cx + 3, bot + 5)], fill=(90, 90, 80), width=1)
        d.rectangle([cx, top, cx + 6, bot], fill=col)
    d.line([(4, 46), (20, 36), (34, 40), (56, 16)], fill=(30, 90, 60), width=2)
    return img


def art_measles():
    img = _scene_base((216, 232, 244), (186, 210, 230)).convert("RGBA")
    d = ImageDraw.Draw(img)
    # shield with soft shading
    d.polygon([(30, 8), (50, 14), (50, 32), (30, 52), (10, 32), (10, 14)],
              fill=(250, 250, 248))
    d.polygon([(30, 8), (50, 14), (50, 32), (30, 52)],
              fill=(232, 236, 240))
    d.polygon([(30, 8), (50, 14), (50, 32), (30, 52), (10, 32), (10, 14)],
              outline=(120, 140, 160), width=1)
    d.line([(20, 30), (27, 38), (41, 20)], fill=(40, 160, 90), width=4)
    # vial
    d.rectangle([44, 40, 52, 54], fill=(200, 220, 230))
    d.rectangle([45, 37, 51, 40], fill=(180, 60, 60))
    return img


def art_tanker():
    img = _scene_base((12, 52, 66), (8, 36, 50)).convert("RGBA")
    d = ImageDraw.Draw(img)
    for i, y in enumerate(range(34, 60, 7)):
        d.line([(0, y), (60, y)], fill=(30 + i * 4, 70 + i * 3, 86), width=2)
    # tanker silhouette
    d.polygon([(6, 34), (50, 34), (46, 44), (10, 44)], fill=(14, 18, 26))
    d.rectangle([14, 26, 24, 34], fill=(150, 50, 40))
    # flames with yellow cores
    for fx, fh, fc in [(16, 18, (240, 120, 30)), (26, 24, (250, 150, 40)),
                       (36, 16, (240, 110, 26))]:
        d.polygon([(fx - 5, 34), (fx, 34 - fh), (fx + 5, 34)], fill=fc)
        d.polygon([(fx - 2, 34), (fx, 34 - fh + 8), (fx + 2, 34)],
                  fill=(255, 220, 110))
    # smoke
    for sx, sy, sr in [(20, 6, 6), (28, 2, 8), (36, 8, 5)]:
        d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(120, 120, 120, 180))
    return img


MEDIUM_ART = {4: art_myanmar, 5: art_ukraine, 6: art_pakistan, 7: art_drc,
              8: art_la, 9: art_taiwan, 10: art_gaza, 11: art_markets,
              12: art_measles, 13: art_tanker}


def draw_medium(img, x, y, m):
    num, place, tag, is_claim, rib, rfill, headline, body, source = m
    d = ImageDraw.Draw(img)
    w, h = 196, 98
    card_shadow(img, (x, y, x + w, y + h), radius=5, blur=4, alpha=45)
    d.rounded_rectangle([x, y, x + w, y + h], radius=5, fill=CREAM,
                        outline=BORDER, width=1)
    rw = ribbon(d, x + 4, y + 4, rib, rfill, maxw=64)
    hx = x + 4 + rw + 8
    f_h = EB(10)
    d.text((hx, y + 5), "%d \u00b7 %s" % (num, place), font=f_h, fill=NAVY)
    tw = d.textlength(tag, font=f_h)
    d.text((x + w - 6 - tw, y + 5), tag, font=f_h,
           fill=RED if is_claim else GREEN)
    art = MEDIUM_ART[num]().convert("RGBA")
    img.paste(art, (x + 4, y + 23))
    d = ImageDraw.Draw(img)
    d.rectangle([x + 4, y + 23, x + 64, y + 83], outline=BORDER, width=1)
    f_t = PF(13)
    lines = wrap(d, headline, f_t, 118)
    ly = y + 23
    for ln in lines[:2]:
        d.text((x + 70, ly), ln, font=f_t, fill=NAVY_D)
        ly += 15
    f_b = EB(10)
    lines = wrap(d, body, f_b, 118)
    ly = y + 56
    for ln in lines[:2]:
        d.text((x + 70, ly), ln, font=f_b, fill=INK)
        ly += 12
    d.text((x + 70, y + 85), source, font=EB(9), fill=GREY)


def draw_mediums(img):
    for row in range(2):
        for i in range(5):
            m = MEDIUMS[row * 5 + i]
            draw_medium(img, 8 + i * 204, 466 + row * 106, m)


# ---------------------------------------------------------------- map + check
CONTINENTS = [
    [(18, 18), (60, 8), (105, 12), (120, 22), (95, 32), (70, 44), (45, 40), (22, 32)],
    [(128, 6), (142, 4), (146, 12), (132, 14)],
    [(95, 48), (125, 46), (140, 58), (128, 76), (108, 72), (96, 60)],
    [(300, 14), (330, 8), (352, 14), (340, 26), (318, 28), (300, 22)],
    [(300, 34), (330, 30), (352, 38), (348, 58), (322, 66), (306, 52)],
    [(360, 10), (450, 6), (520, 12), (560, 22), (520, 34), (470, 40), (420, 36), (380, 28)],
    [(520, 62), (560, 60), (572, 68), (540, 74), (522, 70)],
]
PINS = {1: (312, 22), 2: (398, 32), 3: (52, 12), 4: (462, 38), 5: (338, 16),
        6: (410, 30), 7: (322, 52), 8: (38, 30), 9: (492, 34), 10: (330, 28),
        11: (92, 26), 12: (318, 20), 13: (410, 38)}


def draw_map_check(img):
    d = ImageDraw.Draw(img)
    # map panel with soft ocean gradient
    card_shadow(img, (8, 678, 648, 792), radius=6, blur=5, alpha=50)
    d.rounded_rectangle([8, 678, 648, 792], radius=6, fill=(226, 234, 238),
                        outline=BORDER, width=1)
    ocean = vgrad(624, 80, (220, 232, 238), (200, 218, 228))
    img.paste(ocean, (16, 700))
    d = ImageDraw.Draw(img)
    d.text((16, 684), "STORY LOCATOR \u2014 WHERE IT HAPPENED", font=EB(12),
           fill=NAVY)
    # continents with coastline shading
    for poly in CONTINENTS:
        pts = [(16 + px, 700 + py) for px, py in poly]
        d.polygon(pts, fill=(223, 230, 210), outline=(157, 179, 143), width=1)
        inner = [(16 + px + 2, 700 + py + 2) for px, py in poly]
        d.polygon(inner, outline=(200, 212, 186), width=1)
    for ex, ey in [(480, 48), (500, 52), (468, 54)]:
        d.ellipse([16 + ex - 3, 700 + ey - 2, 16 + ex + 3, 700 + ey + 2],
                  fill=(223, 230, 210), outline=(157, 179, 143))
    # numbered pins with soft shadow
    f_p = EB(9)
    for n, (px, py) in PINS.items():
        cx, cy = 16 + px, 700 + py
        d.ellipse([cx - 6, cy - 5, cx + 6, cy + 7], fill=(120, 40, 40))
        d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=RED,
                  outline=(255, 255, 255), width=1)
        tw = d.textlength(str(n), font=f_p)
        d.text((cx - tw / 2, cy - 5), str(n), font=f_p, fill=(255, 255, 255))
    d.text((16, 782), "Red pins 1\u201313 mark the pictured stories.",
           font=EBI(10), fill=GREY)
    # DATE CHECK panel: deep red gradient + soft inner glow
    panel = vgrad(360, 114, (150, 30, 30), (132, 24, 24)).convert("RGBA")
    img.paste(panel, (656, 678))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([656, 678, 1016, 792], radius=6, outline=(120, 20, 20),
                        width=1)
    glow(img, 836, 690, 170, 40, (255, 120, 100), 40)
    d = ImageDraw.Draw(img)
    d.text((668, 686), "DATE CHECK \u2014 LEFT OUT ON PURPOSE", font=PF(15),
           fill=(255, 255, 255))
    ly = 710
    for item in DATE_CHECK:
        d.text((668, ly), "\u2013  " + item, font=EB(11), fill=(245, 235, 235))
        ly += 13
    lines = wrap(d, ("All 67 stories on this page happened or were first "
                     "reported on Sunday 29 November 2026."),
                 EBI(10), 336)
    ly = 776
    for ln in lines:
        d.text((668, ly), ln, font=EBI(10), fill=(232, 214, 214))
        ly += 12


# ---------------------------------------------------------------- also + footer
def draw_also(img):
    d = ImageDraw.Draw(img)
    d.line([(8, 800), (W - 8, 800)], fill=BORDER, width=1)
    d.text((8, 806), "ALSO ON SUNDAY \u2014 STORIES 14\u201367, EVERY ONE NUMBERED",
           font=PF(15), fill=NAVY_D)
    f_n = EB(9)
    for col in range(3):
        x = 8 + col * 340
        for r in range(18):
            num, headline, source, claim = ALSO[col * 18 + r]
            y = 830 + r * 9
            size = 9
            while size > 7:
                f = EB(size)
                parts = [("%d. " % num, RED), (headline + " ", INK),
                         ("(%s)" % source, GREY)]
                if claim:
                    parts.append((" \u2014 CLAIM", RED))
                total = sum(d.textlength(t, font=f) for t, _ in parts)
                if total <= 328:
                    break
                size -= 1
            f = EB(size)
            cx = x
            for t, colr in parts:
                d.text((cx, y), t, font=f, fill=colr)
                cx += d.textlength(t, font=f)


def draw_footer(img):
    d = ImageDraw.Draw(img)
    d.text((8, 994), FOOTER_HOW, font=EB(10), fill=GREY)
    d.text((8, 1008), FOOTER_SRC, font=EB(10), fill=GREY)


# ---------------------------------------------------------------- polish + main
def polish(img):
    """Paper grain (tiled, low alpha) + gentle vignette."""
    rnd = random.Random(21)
    tile = Image.new("L", (256, 256))
    px = tile.load()
    for yy in range(256):
        for xx in range(256):
            px[xx, yy] = rnd.randint(0, 255)
    tile = tile.filter(ImageFilter.GaussianBlur(1))
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
    grain = Image.merge("RGBA", (tile, tile, tile,
                                 Image.new("L", (256, 256), 7)))
    for yy in range(0, H, 256):
        for xx in range(0, W, 256):
            ov.paste(grain, (xx, yy))
    img.alpha_composite(ov)
    # vignette: darken the corners, keep the centre bright
    mask = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(mask)
    cx, cy = W / 2, H / 2
    maxr = math.hypot(cx, cy)
    for r in range(int(maxr), 0, -6):
        a = int(22 * (r / maxr) ** 2)
        md.ellipse([cx - r, cy - r * 0.92, cx + r, cy + r * 0.92], fill=a)
    dark = Image.new("RGBA", (W, H), (32, 26, 16, 255))
    img.paste(dark, (0, 0), mask)


def main():
    img = Image.new("RGBA", (W, H), PAPER + (255,))
    d = ImageDraw.Draw(img)
    draw_top(img, d)
    for i, hero in enumerate(HEROES):
        art_fn = [art_spain, art_hormuz, art_alaska][i]
        draw_hero(img, 8 + i * 340, 218, hero, art_fn)
    draw_mediums(img)
    draw_map_check(img)
    draw_also(img)
    draw_footer(img)
    polish(img)
    img.convert("RGB").save(OUT, optimize=True)
    data = open(OUT, "rb").read()
    print("saved", OUT, len(data), "bytes")
    print("sha256", hashlib.sha256(data).hexdigest())


if __name__ == "__main__":
    main()
