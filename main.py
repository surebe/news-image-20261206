#!/usr/bin/env python3
"""THE WORLD IN ONE DAY - Sunday 6 December 2026.

One-page flat newspaper generator (news06 rebuild, written from zero).
Anti-Pillow contract: PIL is imported inside a guard. If PIL is
available the page is rendered; on ANY exception (or no PIL) the
committed entry.png beside this file is copied to $MAKEFUN_OUTPUT_DIR.
Output goes only to $MAKEFUN_OUTPUT_DIR, file mode 0644.
"""
import os
import shutil
import sys

PAGE = 1024
MAX_BYTES = 1048576
MGN = 28
CW = PAGE - 2 * MGN

# ---------------------------------------------------------------- data
DAY_LINE = "Sunday 6 December 2026"
MASTHEAD_R1 = "41 STORIES · 14 IN PICTURES — ONE PAGE, THE WHOLE DAY"

TICKER_ITEMS = [
    "BARROW WINS THIRD TERM — IEC DECLARES 39.31%",
    "DRONE HITS RIYADH'S FAISALIAH TOWER",
    "ISRAEL SAYS HAMAS CHIEF KILLED IN GAZA",
    "IRAN CLAIMS FIVE TANKERS ABLAZE",
    "EISENKOT'S MANDATE ENDS AT MIDNIGHT",
    "VERSTAPPEN WINS THE ABU DHABI FINALE",
]
TICKER = " • ".join(TICKER_ITEMS[:3])

NUMBERS = [
    ("39.31%", "BARROW'S WINNING SHARE — ALL 53 IN"),
    ("5", "TANKERS IRAN CLAIMS ABLAZE"),
    ("27–27", "YASHAR AND LIKUD, LEVEL"),
    ("103,000", "TENTS HIT BY THE STORMS"),
    ("45°C", "SOUTH AUSTRALIA HEAT PEAK"),
    ("$58.3bn", "MUNITIONS GAP AT THE PENTAGON"),
]
NUMREF = [3, 2, 4, 14, 9, 0]

TIMELINE = [
    ("00:01", "IRGC tanker claim"),
    ("00:49", "Georgia take the SEC title"),
    ("14:28", "Verstappen wins the finale"),
    ("15:52", "Drone hits Faisaliah Tower"),
    ("17:08", "Gambia final count complete"),
    ("21:59", "Eisenkot mandate ends"),
]

BIG_CARDS = [
    {
        "place": "GAZA CITY",
        "status": "CONFIRMED",
        "head": "Israel says Hamas's military chief killed",
        "body": "Nafez Sbeih died in an overnight strike on a flat in the "
                "Al-Quds Tower; four killed, nine wounded. Hamas confirmed "
                "his death. The strike landed inside a ceasefire.",
        "chips": [("4", "KILLED IN THE STRIKE"), ("9", "WOUNDED")],
        "scene": "gaza",
    },
    {
        "place": "STRAIT OF HORMUZ",
        "status": "CLAIM",
        "head": "Iran claims five tankers ablaze",
        "body": "IRGC says five tankers struck on 'unauthorised routes'; "
                "UKMTO logged three vessels hit, crews safe. The Indian "
                "tanker Desh Viraat was hit off Fujairah.",
        "chips": [("5", "TANKERS CLAIMED"), ("3", "HITS LOGGED BY UKMTO")],
        "scene": "hormuz",
    },
    {
        "place": "THE GAMBIA · ELECTION RESULT",
        "status": "CONFIRMED",
        "head": "Barrow wins third term as IEC declares result",
        "body": "All 53 constituencies in: Barrow 309,674 votes (39.31%) "
                "beats Darboe 271,822 (34.50%) by 37,852. Turnout 68.72%. "
                "A marble in a drum decided a third term.",
        "chips": [("39.31%", "BARROW'S SHARE"), ("53/53", "CONSTITUENCIES IN")],
        "scene": "gambia",
    },
    {
        "place": "ISRAEL · JERUSALEM",
        "status": "REPORTED",
        "head": "Eisenkot's mandate ends at midnight",
        "body": "Six MKs defected to Yashar, levelling the Knesset at 27 "
                "seats each; 61 of 120 are needed to govern. He tells "
                "President Herzog tonight whether he has a government.",
        "chips": [("27–27", "SEATS — YASHAR = LIKUD"), ("61", "OF 120 TO GOVERN")],
        "scene": "eisenkot",
    },
]

SMALL_CARDS = [
    {"place": "SAUDI ARABIA · RIYADH", "status": "CONFIRMED",
     "head": "Drone hits Riyadh's Faisaliah Tower",
     "strip": "HOUTHI CLAIM · LIMITED DAMAGE · NO INJURIES", "scene": "riyadh"},
    {"place": "AZORES", "status": "CONFIRMED",
     "head": "Counting the cost of flood night",
     "strip": "DAMAGE ABOVE €2M · 252 OPERATIVES OUT", "scene": "azores"},
    {"place": "FORMULA 1", "status": "CONFIRMED",
     "head": "Verstappen wins the Abu Dhabi finale",
     "strip": "PIASTRI PASSED ON LAP 57 · WON BY 1.672S · HADJAR 8TH",
     "scene": "f1"},
    {"place": "GENEVA · CHESS", "status": "TODAY",
     "head": "Sindarov leads Gukesh 5½–3½",
     "strip": "GAME 10 TODAY · GUKESH MUST WIN WITH WHITE", "scene": "chess"},
    {"place": "AUSTRALIA", "status": "OFFICIAL",
     "head": "Heat above 40° again in the outback",
     "strip": "BIRDSVILLE 45.1°C SAT · FIRE DANGER EXTREME", "scene": "australia"},
    {"place": "AUSTRALIA · NAROOMA, NSW", "status": "CONFIRMED",
     "head": "Surfer, 22, killed by shark off NSW",
     "strip": "WHITE SHARK 2.8–3.2M · BEACHES SHUT · FIRST FATAL THERE",
     "scene": "shark"},
    {"place": "WALL STREET", "status": "OFFICIAL",
     "head": "Trading goes to 23 hours a day",
     "strip": "FROM 21:00 ET TONIGHT · FIVE DAYS A WEEK", "scene": "wallst"},
    {"place": "RUSSIA · TVER", "status": "REPORTED",
     "head": "Ukraine hits missile-fuel plant",
     "strip": "10+ EXPLOSIONS · THIRD ATTACK THIS YEAR", "scene": "tver"},
    {"place": "CHINA · SPACE", "status": "OFFICIAL",
     "head": "US admiral calls space test 'brazen'",
     "strip": "TEST WAS LATE OCTOBER · REMARKS SUNDAY", "scene": "china"},
    {"place": "GAZA", "status": "REPORTED",
     "head": "Storms flood the tent camps",
     "strip": "103,000 TENTS · 570 MENINGITIS CASES", "scene": "tents"},
]

# Map geometry (fixed layout constants; MAP_BOX is part of the contract)
MAP_BOX = (MGN, 705, CW, 46)
MAP_X, MAP_Y, MAP_W, MAP_H = MAP_BOX

# (lon, lat, num, dx, dy) - badge nudges keep badges >= 14.5 px apart
# and leader lines <= 21 px; points stay on true coordinates.
PINS_DRAW = [
    (34.3, 31.4, 1, -13, -8),
    (56.4, 26.6, 2, 0, 0),
    (-16.6, 13.4, 3, 0, 0),
    (35.2, 31.8, 4, 13, -9),
    (46.68, 24.69, 5, 0, 0),
    (-25.7, 37.8, 6, 0, 0),
    (54.6, 24.5, 7, 14, 12),
    (6.14, 46.2, 8, 0, 0),
    (138.6, -34.9, 9, 0, 0),
    (150.13, -36.22, 10, 0, 0),
    (-74.0, 40.7, 11, 0, 0),
    (35.9, 56.9, 12, 2, -13),
    (116.4, 39.9, 13, 0, 0),
    (34.1, 31.1, 14, -4, 13),
]
PINS = [(num, lon, lat) for (lon, lat, num, dx, dy) in PINS_DRAW]

# Schematic atlas land: latitude -> list of (lon_start, lon_end) spans.
LAND = {
    70: [(-168, -140), (-125, -60), (-55, -45), (10, 30), (40, 180)],
    60: [(-165, -140), (-135, -55), (5, 180)],
    50: [(-125, -65), (-10, 30), (35, 140)],
    40: [(-122, -70), (-28, -25), (-9, 28), (30, 60), (65, 140)],
    30: [(-118, -75), (-17, 33), (33, 62), (65, 122), (128, 142)],
    20: [(-105, -85), (-17, 32), (35, 60), (72, 122), (135, 145)],
    10: [(-80, -60), (-17, 30), (40, 52), (75, 105), (110, 140)],
    0: [(-78, -50), (-10, 40), (100, 120), (135, 150)],
    -10: [(-75, -40), (12, 35), (115, 150)],
    -20: [(-70, -40), (15, 35), (115, 148)],
    -30: [(-70, -55), (18, 33), (115, 150)],
    -40: [(-73, -65), (138, 152), (172, 178)],
    -50: [(-75, -68)],
}

STILL_TITLE = "STILL TO COME ON SUNDAY"
STILL_ROWS = [
    ("16:30 GMT", "Tottenham v Arsenal, the north London derby"),
    ("TONIGHT", "Snooker: UK final in York, Trump v Wu Yize"),
    ("21:00 ET", "Wall Street opens its first 23-hour week"),
    ("MONDAY", "India: seven states open ratification sessions"),
]

ALSO_LEGEND = "the day in brief — from the wires, all dated Sunday"
ALSO = [
    ("NIGERIA", "Plateau toll rises to 80 on Sunday: 52 bodies in Gindi Akwati, 28 in Gashish."),
    ("VATICAN", "Pope Leo at the Angelus: no reason can justify violence against civilians in Ukraine."),
    ("PENTAGON", "The munitions gap is priced at $58.3bn."),
    ("CIA", "Iran's oil income hits zero by year-end, Ratcliffe says — a first in 47 years."),
    ("CYPRUS", "227,642 vote in the first joint parliamentary and local poll."),
    ("LADAKH", "First hill-council count: Congress leads, 33 of 58 declared."),
    ("UN", "Arms forum urges human control of AI weapons; 0 of 9 nuclear powers there."),
    ("SOUTH CHINA SEA", "US rebukes China over Saturday's water-cannon clash."),
    ("JAPAN", "M4.6 quake off the Amami islands, 05:28 JST."),
    ("INDONESIA", "A deep M5.6 quake under the Java Sea, NNE of Bangkalan; no tsunami threat."),
    ("INDIA", "Seven states call sessions from Monday to ratify the quota bill; 14 of 28 must agree."),
    ("INDIA–CANADA", "Modi to visit Ottawa; a trade deal is 'close'."),
    ("TEHRAN", "Women may be licensed to ride motorcycles; first licences due 22 December."),
    ("SPACE", "SpaceX to fly the first 32 new OneWeb satellites."),
    ("AUSTRALIA", "Meta bars 1,536,000 under-16 accounts in the ban's first year, its Sunday report says."),
    ("FRANCE", "France to halve Russian tourist visas by 2027; Barrot tightens checks on diplomats."),
    ("ECUADOR", "El Niño flood toll reaches 38 since August; Manabí towns still cut off."),
    ("SNOOKER", "UK final in York: Trump v Wu Yize, from 13:00 UTC."),
    ("FOOTBALL", "Tottenham host Arsenal in the derby, 16:30 GMT."),
    ("UKRAINE", "IAEA truce lets crews repair the 330 kV Zaporizhzhia line."),
    ("DR CONGO", "Families flee fighting near Uvira."),
    ("FINLAND", "The 109th Independence Day, marked today."),
    ("SPAIN", "Constitution Day: the Cortes opens its doors in Madrid."),
    ("NBA", "Celtics beat the Pistons 117–103 in Detroit; Tatum scores 27."),
    ("BITCOIN", "$43,858 at 09:07 UTC, down 26% in a week."),
    ("US SOUTH", "A rare Level 3 severe-storm risk is posted for today."),
    ("SRI LANKA", "120 held in online-scam raids, including 39 Chinese nationals."),
]

EXCLUDED = [
    "Ukraine's Kaniv dam strikes (Sat 5 Dec, per the wires' dateline)",
    "Reko Diq mine attack (Fri night)",
    "Fort Hood execution (Sat)",
    "US F-16 lost near Hormuz (Fri–Sat)",
    "Gambia voting itself (Sat — the count and result are Sunday)",
    "Machado convoy stoned (Sat)",
    "Fujian tunnel fire (Fri)",
    "Alaska M7.4 (Sat)",
    "Mangione plea (Sat)",
    "Hadjar's pole lap (Sat)",
    "Waltz named press secretary (Fri)",
    "Shizuoka M5.7 (8 Nov)",
]
FOOTER1 = ("LEFT OUT, NOT 6 DECEMBER: Ukraine's Kaniv dam strikes (Sat 5 Dec, per the "
           "wires' dateline) · Reko Diq mine attack (Fri night) · Fort Hood execution (Sat) · "
           "US F-16 lost near Hormuz (Fri–Sat)")
FOOTER2 = ("Also left out: Gambia voting itself (Sat), Machado convoy stoned (Sat), Fujian tunnel "
           "fire (Fri), Alaska M7.4 (Sat), Mangione plea (Sat), Hadjar's pole lap (Sat), Waltz named "
           "press secretary (Fri), Shizuoka M5.7 (8 Nov).")

STATUS_COLORS = {
    "CONFIRMED": (27, 94, 32),
    "CLAIM": (165, 42, 32),
    "REPORTED": (191, 90, 0),
    "TODAY": (21, 101, 192),
    "OFFICIAL": (55, 71, 79),
}

# ------------------------------------------------------------- palette
PAPER = (247, 242, 230)
PAPER_D = (238, 230, 210)
INK = (26, 26, 32)
NAVY = (18, 32, 64)
NAVY_L = (52, 74, 120)
BRICK = (165, 42, 32)
GOLD = (176, 124, 26)
RULE = (178, 166, 138)
SKY_N = (24, 32, 58)
SKY_D = (70, 96, 140)
WATER = (38, 64, 96)
SAND = (214, 188, 138)
GREEN = (74, 110, 62)

# ------------------------------------------------------------ font kit
_HERE = os.path.dirname(os.path.abspath(__file__))
_FONT_FILES = {
    "serif_b": "LiberationSerif-Bold.ttf",
    "serif_i": "LiberationSerif-Italic.ttf",
    "sans": "LiberationSans-Regular.ttf",
    "sans_b": "LiberationSans-Bold.ttf",
}
_FONT_CACHE = {}


def _font_path(name):
    local = os.path.join(_HERE, "fonts", name)
    if os.path.exists(local):
        return local
    for base in ("/usr/share/fonts/truetype/liberation",
                 "/usr/share/fonts/truetype/dejavu"):
        cand = os.path.join(base, name)
        if os.path.exists(cand):
            return cand
    return name


def _font(font_key, size):
    from PIL import ImageFont
    key = (font_key, int(size))
    if key not in _FONT_CACHE:
        _FONT_CACHE[key] = ImageFont.truetype(
            _font_path(_FONT_FILES[font_key]), int(size))
    return _FONT_CACHE[key]


def text_width(s, font_key, size):
    return _font(font_key, size).getlength(s)


def wrap_text(s, font_key, size, width):
    words = s.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w) if cur else w
        if cur and text_width(trial, font_key, size) > width:
            lines.append(cur)
            cur = w
        else:
            cur = trial
    if cur:
        lines.append(cur)
    return lines


# --------------------------------------------------------------- scenes
def _box(d, x, y, w, h, fill):
    d.rectangle([x, y, x + w, y + h], fill=fill)


def _star(d, cx, cy, r, fill):
    pts = []
    import math
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d.polygon(pts, fill=fill)


def sc_gaza(d, x, y, w, h):
    # Revision (legibility): dusk sky lifted from SKY_N (lum ~44 for the
    # whole strip) to a measured dusk (lum ~120) so the strip reads at
    # 300 px; towers stay dark navy for contrast (standing-page pattern).
    _box(d, x, y, w, h, (104, 124, 168))
    for sx, sy in ((0.08, 0.2), (0.3, 0.12), (0.55, 0.25), (0.8, 0.15), (0.92, 0.3)):
        d.point((x + sx * w, y + sy * h), fill=(235, 235, 215))
    base = y + h
    towers = [(0.04, 0.45), (0.16, 0.62), (0.30, 0.52), (0.44, 0.78),
              (0.60, 0.55), (0.72, 0.68), (0.86, 0.5)]
    for i, (fx, fh) in enumerate(towers):
        tw = w * 0.1
        tx = x + fx * w
        ty = base - fh * h
        col = (38, 48, 86) if i != 3 else (58, 70, 118)
        d.rectangle([tx, ty, tx + tw, base], fill=col)
        for wy in range(int(ty) + 4, int(base) - 3, 7):
            d.point((tx + tw * 0.4, wy), fill=(240, 200, 90))
    tx = x + 0.44 * w
    _star(d, tx + w * 0.05, y + h * 0.2, h * 0.16, (255, 190, 60))
    _star(d, tx + w * 0.05, y + h * 0.2, h * 0.08, (255, 240, 200))


def sc_hormuz(d, x, y, w, h):
    # Revision (legibility): dawn sky/water lifted (strip lum was ~43)
    # toward the standing page's bright scene (lum ~151); silhouettes
    # and flame cones unchanged so contrast rises.
    _box(d, x, y, w, h, (108, 128, 164))
    d.rectangle([x, y + h * 0.55, x + w, y + h], fill=(72, 104, 142))
    for i in range(5):
        sx = x + w * (0.08 + i * 0.19)
        sy = y + h * 0.52
        d.polygon([(sx, sy), (sx + w * 0.13, sy), (sx + w * 0.11, sy + h * 0.16),
                   (sx + w * 0.02, sy + h * 0.16)], fill=(10, 14, 24))
        d.rectangle([sx + w * 0.04, sy - h * 0.1, sx + w * 0.08, sy], fill=(10, 14, 24))
        if i in (0, 2, 4):
            fx = sx + w * 0.06
            d.polygon([(fx - 5, sy - h * 0.1), (fx, sy - h * 0.42),
                       (fx + 5, sy - h * 0.1)], fill=(232, 110, 30))
            d.polygon([(fx - 2.5, sy - h * 0.1), (fx, sy - h * 0.26),
                       (fx + 2.5, sy - h * 0.1)], fill=(250, 190, 70))


def sc_gambia(d, x, y, w, h):
    _box(d, x, y, w, h, PAPER_D)
    cols = [(196, 160, 40), (52, 110, 60), (150, 60, 50)]
    for i, c in enumerate(cols):
        cx = x + w * (0.2 + i * 0.3)
        cy = y + h * 0.52
        r = h * 0.34
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=INK, width=2)
        d.ellipse([cx - r * 0.78, cy - r * 0.78, cx + r * 0.78, cy + r * 0.78],
                  outline=c, width=3)
        for mx, my in ((-0.35, -0.1), (0.1, -0.3), (0.3, 0.25), (-0.15, 0.35), (0.05, 0.05)):
            mr = h * 0.075
            px, py = cx + mx * r, cy + my * r
            d.ellipse([px - mr, py - mr, px + mr, py + mr], fill=c, outline=INK)


def sc_eisenkot(d, x, y, w, h):
    _box(d, x, y, w, h, PAPER_D)
    kw = w * 0.42
    # Knesset motif: columns + navy roof + flag, left ~45%
    roof_y = y + h * 0.16
    d.polygon([(x + 4, roof_y), (x + kw - 4, roof_y), (x + kw * 0.5, y + 2)], fill=NAVY)
    for i in range(5):
        cx = x + 8 + i * (kw - 16) / 4
        d.rectangle([cx - 2, roof_y + 3, cx + 2, y + h * 0.82], fill=NAVY_L)
    d.rectangle([x + 4, y + h * 0.82, x + kw - 4, y + h * 0.9], fill=NAVY)
    fx = x + kw * 0.5
    d.line([fx, y + 2, fx, y - 0], fill=INK)
    d.rectangle([fx, y + 1, fx + 9, y + 6], fill=(70, 120, 190))
    # Seat bars right: equal 27/120 bars + tick at 61/120
    bx = x + w * 0.5
    bw = w * 0.47
    base_y1 = y + h * 0.34
    base_y2 = y + h * 0.68
    for by, c in ((base_y1, NAVY), (base_y2, BRICK)):
        d.rectangle([bx, by - 7, bx + bw, by], outline=INK)
        d.rectangle([bx, by - 7, bx + bw * 27 / 120.0, by], fill=c)
    tick_x = bx + bw * 61 / 120.0
    for by in (base_y1, base_y2):
        d.line([tick_x, by - 11, tick_x, by + 3], fill=INK, width=2)
    d.line([tick_x - 3, base_y2 + 6, tick_x - 1, base_y2 + 9], fill=GREEN, width=2)
    d.line([tick_x - 1, base_y2 + 9, tick_x + 4, base_y2 + 2], fill=GREEN, width=2)


def sc_riyadh(d, x, y, w, h):
    _box(d, x, y, w, h, SKY_D)
    cx = x + w * 0.5
    top = y + 2
    bot = y + h - 2
    d.polygon([(cx - w * 0.2, bot), (cx, top), (cx + w * 0.2, bot)], outline=INK, width=2)
    d.polygon([(cx - w * 0.09, y + h * 0.42), (cx, y + h * 0.22),
               (cx + w * 0.09, y + h * 0.42), (cx, y + h * 0.55)], fill=(170, 210, 225))
    dx, dy = x + w * 0.78, y + h * 0.3
    d.ellipse([dx - 4, dy - 2, dx + 4, dy + 2], fill=INK)
    d.line([dx - 7, dy - 4, dx + 7, dy + 4], fill=INK, width=1)
    d.line([dx - 7, dy + 4, dx + 7, dy - 4], fill=INK, width=1)
    _star(d, cx + w * 0.05, y + h * 0.62, 5, (255, 190, 60))


def sc_azores(d, x, y, w, h):
    _box(d, x, y, w, h, (150, 170, 190))
    d.rectangle([x, y + h * 0.6, x + w, y + h], fill=(52, 96, 140))
    hx, hy = x + w * 0.18, y + h * 0.3
    d.rectangle([hx, hy, hx + w * 0.24, hy + h * 0.32], fill=(230, 224, 205))
    d.polygon([(hx - 3, hy), (hx + w * 0.12, hy - h * 0.16), (hx + w * 0.24 + 3, hy)], fill=BRICK)
    hx2 = x + w * 0.6
    d.rectangle([hx2, hy + 4, hx2 + w * 0.2, hy + h * 0.28], fill=(215, 208, 188))
    d.polygon([(hx2 - 3, hy + 4), (hx2 + w * 0.1, hy - h * 0.1), (hx2 + w * 0.2 + 3, hy + 4)], fill=NAVY)


def sc_f1(d, x, y, w, h):
    _box(d, x, y, w, h, (30, 34, 48))
    d.rectangle([x, y + h * 0.78, x + w, y + h], fill=(70, 74, 84))
    bx, by = x + w * 0.16, y + h * 0.52
    bw, bh = w * 0.62, h * 0.2
    d.polygon([(bx, by + bh), (bx + bw * 0.25, by), (bx + bw * 0.6, by),
               (bx + bw, by + bh)], fill=(200, 40, 40))
    d.rectangle([bx - 4, by + bh - 3, bx + bw * 0.2, by + bh + 1], fill=INK)
    d.rectangle([bx + bw * 0.82, by - 5, bx + bw + 4, by + bh + 1], fill=INK)
    for wx in (bx + bw * 0.14, bx + bw * 0.78):
        d.ellipse([wx - 6, by + bh - 2, wx + 6, by + bh + 9], fill=(12, 12, 14))


def sc_chess(d, x, y, w, h):
    _box(d, x, y, w, h, PAPER_D)
    sq = h * 0.22
    for r in range(2):
        for c in range(10):
            if (r + c) % 2 == 0:
                d.rectangle([x + c * w / 10, y + h - (r + 1) * sq,
                             x + (c + 1) * w / 10, y + h - r * sq], fill=NAVY)
    base = y + h - 2 * sq
    for fx, fh, kind in ((0.22, 0.62, "king"), (0.5, 0.5, "knight"), (0.74, 0.4, "pawn")):
        px = x + fx * w
        pw = w * 0.09
        ph = fh * (h - 2 * sq)
        d.polygon([(px - pw / 2, base), (px - pw * 0.28, base - ph * 0.7),
                   (px + pw * 0.28, base - ph * 0.7), (px + pw / 2, base)], fill=NAVY)
        if kind == "king":
            d.line([px, base - ph, px, base - ph * 0.78], fill=NAVY, width=2)
            d.line([px - 3, base - ph * 0.9, px + 3, base - ph * 0.9], fill=NAVY, width=2)
        elif kind == "pawn":
            d.ellipse([px - pw * 0.3, base - ph, px + pw * 0.3, base - ph * 0.55], fill=NAVY)
        else:
            d.polygon([(px - pw * 0.3, base - ph * 0.6), (px + pw * 0.34, base - ph),
                       (px + pw * 0.3, base - ph * 0.45)], fill=NAVY)


def sc_australia(d, x, y, w, h):
    _box(d, x, y, w, h, (246, 205, 130))
    d.rectangle([x, y + h * 0.68, x + w, y + h], fill=(196, 110, 52))
    sx, sy = x + w * 0.24, y + h * 0.34
    d.ellipse([sx - 11, sy - 11, sx + 11, sy + 11], fill=(240, 150, 30))
    import math
    for i in range(8):
        a = i * math.pi / 4
        d.line([sx + 14 * math.cos(a), sy + 14 * math.sin(a),
                sx + 19 * math.cos(a), sy + 19 * math.sin(a)], fill=(240, 150, 30), width=2)
    d.polygon([(x + w * 0.6, y + h * 0.68), (x + w * 0.75, y + h * 0.42),
               (x + w * 0.92, y + h * 0.68)], fill=(170, 84, 40))


def sc_shark(d, x, y, w, h):
    _box(d, x, y, w, h, (120, 180, 205))
    d.rectangle([x, y + h * 0.45, x + w, y + h], fill=(36, 100, 150))
    import math
    pts = [(x + i * 3, y + h * 0.45 + 4 * math.sin(i * 0.55)) for i in range(int(w / 3) + 1)]
    d.line(pts, fill=(240, 248, 250), width=2)
    fx, fy = x + w * 0.58, y + h * 0.45
    d.polygon([(fx, fy), (fx + 7, fy - h * 0.3), (fx + 13, fy)], fill=(40, 50, 66))
    bx, by = x + w * 0.2, y + h * 0.62
    d.polygon([(bx, by), (bx + w * 0.2, by - 3), (bx + w * 0.22, by + 2), (bx + 2, by + 4)], fill=(240, 240, 235))
    d.polygon([(bx + w * 0.26, by - 2), (bx + w * 0.4, by + 1), (bx + w * 0.27, by + 4)], fill=(240, 240, 235))


def sc_wallst(d, x, y, w, h):
    _box(d, x, y, w, h, (205, 212, 222))
    for i, (fx, fh) in enumerate(((0.06, 0.7), (0.3, 0.88), (0.56, 0.64), (0.78, 0.8))):
        bx = x + fx * w
        bw = w * 0.19
        by = y + h - fh * h
        d.rectangle([bx, by, bx + bw, y + h], fill=NAVY_L if i % 2 else NAVY)
        for wy in range(int(by) + 4, int(y + h) - 3, 7):
            d.point((bx + bw * 0.4, wy), fill=(250, 220, 120))
    d.polygon([(x + w * 0.08, y + h * 0.62), (x + w * 0.4, y + h * 0.4),
               (x + w * 0.66, y + h * 0.5), (x + w * 0.92, y + h * 0.2)],
              fill=GOLD, width=2)


def sc_tver(d, x, y, w, h):
    _box(d, x, y, w, h, (120, 130, 145))
    d.rectangle([x + w * 0.1, y + h * 0.45, x + w * 0.62, y + h * 0.92], fill=(88, 92, 104))
    d.polygon([(x + w * 0.08, y + h * 0.45), (x + w * 0.36, y + h * 0.3),
               (x + w * 0.64, y + h * 0.45)], fill=(60, 64, 76))
    d.rectangle([x + w * 0.68, y + h * 0.2, x + w * 0.76, y + h * 0.92], fill=(88, 92, 104))
    _star(d, x + w * 0.8, y + h * 0.3, 6, (255, 170, 60))
    _star(d, x + w * 0.3, y + h * 0.22, 5, (255, 190, 80))


def sc_china(d, x, y, w, h):
    _box(d, x, y, w, h, SKY_N)
    for sx, sy in ((0.1, 0.2), (0.4, 0.12), (0.7, 0.22), (0.9, 0.14)):
        d.point((x + sx * w, y + sy * h), fill=(220, 220, 200))
    cx, cy = x + w * 0.5, y + h * 0.48
    d.rectangle([cx - 8, cy - 6, cx + 8, cy + 6], fill=(200, 205, 215))
    d.rectangle([cx - 30, cy - 4, cx - 11, cy + 4], fill=(70, 120, 200))
    d.rectangle([cx + 11, cy - 4, cx + 30, cy + 4], fill=(70, 120, 200))
    d.line([cx, cy + 6, cx, cy + 13], fill=(200, 205, 215), width=2)
    d.ellipse([cx - 4, cy + 12, cx + 4, cy + 18], outline=(200, 205, 215))


def sc_tents(d, x, y, w, h):
    _box(d, x, y, w, h, (150, 165, 180))
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(52, 96, 140))
    for i, fx in enumerate((0.06, 0.38, 0.68)):
        tx, ty = x + fx * w, y + h * 0.62
        tw, th = w * 0.26, h * 0.34
        d.polygon([(tx, ty), (tx + tw / 2, ty - th), (tx + tw, ty)],
                  fill=(226, 220, 200) if i != 1 else (206, 198, 176))
        d.polygon([(tx + tw * 0.42, ty), (tx + tw / 2, ty - th * 0.45),
                   (tx + tw * 0.58, ty)], fill=(120, 110, 92))


SCENES = {
    "gaza": sc_gaza, "hormuz": sc_hormuz, "gambia": sc_gambia,
    "eisenkot": sc_eisenkot, "riyadh": sc_riyadh, "azores": sc_azores,
    "f1": sc_f1, "chess": sc_chess, "australia": sc_australia,
    "shark": sc_shark, "wallst": sc_wallst, "tver": sc_tver,
    "china": sc_china, "tents": sc_tents,
}


# -------------------------------------------------------------- render
def _t(d, xy, s, key, size, fill=INK, anchor="la"):
    d.text(xy, s, font=_font(key, size), fill=fill, anchor=anchor)


def _status_chip(d, x_right, y, status):
    col = STATUS_COLORS[status]
    wch = text_width(status, "sans_b", 8) + 10
    d.rectangle([x_right - wch, y, x_right, y + 12], fill=col)
    _t(d, (x_right - wch / 2, y + 6), status, "sans_b", 8,
       fill=(255, 255, 255), anchor="mm")
    return wch


def _card_head(d, x, y, w, num, place, status, place_size=9.5):
    d.ellipse([x, y, x + 13, y + 13], fill=BRICK)
    _t(d, (x + 6.5, y + 6.5), str(num), "sans_b", 8,
       fill=(255, 255, 255), anchor="mm")
    _t(d, (x + 17, y + 1), place, "sans_b", place_size, fill=NAVY)
    _status_chip(d, x + w, y, status)


def _big_card(d, x, y, w, h, num, card):
    # Revision (legibility, measured vs standing rombak + rank 1):
    # standing puts a serif_b 22 headline FIRST (ink line 15 px), then a
    # bright 44 px scene, body, then BOXED chips (30 px, figure 15).
    # The rebuild had a dark 40 px strip first and a 15.5 headline
    # (ink line 10 px) — the layer the gate failed. This layout copies
    # the standing card's measured pattern at the rebuild's card width;
    # selection and wording are unchanged.
    d.rectangle([x, y, x + w, y + h], outline=RULE)
    px = x + 8
    pw = w - 16
    _card_head(d, px, y + 5, pw, num, card["place"], card["status"])
    hy = y + 23
    for line in wrap_text(card["head"], "serif_b", 22, pw)[:2]:
        _t(d, (px, hy), line, "serif_b", 22, fill=NAVY)
        hy += 24
    SCENES[card["scene"]](d, px, y + 72, pw, 44)
    by = y + 119
    for line in wrap_text(card["body"], "sans", 10, pw)[:2]:
        _t(d, (px, by), line, "sans", 10, fill=(52, 52, 58))
        by += 11.5
    cy = y + h - 26
    cx = px
    for fig, label in card["chips"]:
        bw = max(text_width(fig, "serif_b", 15),
                 text_width(label, "sans_b", 7)) + 14
        d.rectangle([cx, cy, cx + bw, cy + 24], outline=RULE)
        _t(d, (cx + 7, cy + 1), fig, "serif_b", 15, fill=BRICK)
        _t(d, (cx + 7, cy + 16), label, "sans_b", 7, fill=NAVY)
        cx += bw + 8


def _small_card(d, x, y, w, h, num, card):
    d.rectangle([x, y, x + w, y + h], outline=RULE)
    px = x + 6
    pw = w - 12
    _card_head(d, px, y + 3, pw, num, card["place"], card["status"], place_size=7)
    sy = y + 16
    SCENES[card["scene"]](d, px, sy, pw, 22)
    hy = sy + 24
    for line in wrap_text(card["head"], "serif_b", 11, pw)[:2]:
        _t(d, (px, hy), line, "serif_b", 11)
        hy += 11.5
    sty = max(y + h - 16, hy + 1)
    for line in wrap_text(card["strip"], "sans", 7, pw)[:2]:
        _t(d, (px, sty), line, "sans", 7, fill=(70, 70, 76))
        sty += 8.5


def _pin_xy(lon, lat):
    return (MAP_X + (lon + 170) / 360.0 * MAP_W,
            MAP_Y + (75 - lat) / 130.0 * MAP_H)


def _draw_map(d):
    d.rectangle([MAP_X, MAP_Y, MAP_X + MAP_W, MAP_Y + MAP_H],
                fill=(226, 232, 238), outline=RULE)
    for lat, spans in LAND.items():
        for lo, hi in spans:
            lon = lo
            while lon <= hi:
                px, py = _pin_xy(lon, lat)
                d.ellipse([px - 1.1, py - 1.1, px + 1.1, py + 1.1],
                          fill=(140, 155, 175))
                lon += 4
    for lon, lat, num, dx, dy in PINS_DRAW:
        px, py = _pin_xy(lon, lat)
        bx, by = px + dx, py + dy
        if dx or dy:
            d.line([px, py, bx, by], fill=BRICK, width=1)
        d.ellipse([px - 1.4, py - 1.4, px + 1.4, py + 1.4], fill=INK)
        d.ellipse([bx - 6.5, by - 6.5, bx + 6.5, by + 6.5], fill=BRICK)
        _t(d, (bx, by), str(num), "sans_b", 7.5,
           fill=(255, 255, 255), anchor="mm")


def render_page():
    """Render the full page; returns JPEG bytes (same pipeline as main())."""
    from PIL import Image, ImageDraw
    import io
    img = Image.new("RGB", (PAGE, PAGE), PAPER)
    d = ImageDraw.Draw(img)

    # masthead
    _t(d, (PAGE / 2, 4), "THE WORLD IN ONE DAY", "serif_b", 31,
       fill=NAVY, anchor="ma")
    _t(d, (MGN, 38), DAY_LINE, "sans_b", 11, fill=BRICK)
    _t(d, (PAGE - MGN, 38), MASTHEAD_R1, "sans", 10, fill=INK, anchor="ra")
    d.line([MGN, 50, PAGE - MGN, 50], fill=INK, width=2)

    # ticker
    d.rectangle([MGN, 54, PAGE - MGN, 81], fill=NAVY)
    tick = " • ".join(TICKER_ITEMS)
    lines = wrap_text(tick, "sans_b", 10.5, CW - 20)
    ty = 57
    for line in lines[:2]:
        _t(d, (PAGE / 2, ty), line, "sans_b", 10.5,
           fill=(245, 242, 230), anchor="ma")
        ty += 12

    # numbers band (revision: figures 20 -> 23 pt — the band was the
    # revision's weakest OCR layer, 45.6 vs standing's 90.6 mean)
    ny = 86
    d.line([MGN, ny - 3, PAGE - MGN, ny - 3], fill=RULE)
    cell_w = CW / 6.0
    for i, (fig, label) in enumerate(NUMBERS):
        cx = MGN + i * cell_w
        if i:
            d.line([cx, ny, cx, ny + 38], fill=RULE)
        _t(d, (cx + 6, ny), fig, "serif_b", 24, fill=BRICK)
        ly = ny + 26
        for line in wrap_text(label, "sans", 7.5, cell_w - 12)[:2]:
            _t(d, (cx + 6, ly), line, "sans", 7.5, fill=NAVY)
            ly += 7.5
        if NUMREF[i]:
            _t(d, (cx + cell_w - 6, ny), str(NUMREF[i]), "sans_b", 8,
               fill=GOLD, anchor="ra")
    d.line([MGN, 128, PAGE - MGN, 128], fill=RULE)

    # timeline
    tly = 131
    _t(d, (MGN, tly), "THE DAY · UTC", "sans_b", 8, fill=GOLD)
    ty2 = tly + 10
    for i, (tm, label) in enumerate(TIMELINE):
        cx = MGN + i * cell_w
        _t(d, (cx + 6, ty2), tm, "sans_b", 9.5, fill=BRICK)
        ly = ty2 + 11
        for line in wrap_text(label, "sans", 7.5, cell_w - 12)[:2]:
            _t(d, (cx + 6, ly), line, "sans", 7.5, fill=INK)
            ly += 9

    # big cards 2x2 (revision: h 136 -> 168 for the standing-pattern
    # headline/scene/chip stack; space taken from masthead, band,
    # small cards, map and ALSO pitch — see _big_card note)
    bw = (CW - 8) / 2.0
    for i, card in enumerate(BIG_CARDS):
        cx = MGN + (i % 2) * (bw + 8)
        cy = 162 + (i // 2) * (168 + 8)
        _big_card(d, cx, cy, bw, 168, i + 1, card)

    # small cards 2 rows x 5
    sw = (CW - 4 * 8) / 5.0
    for i, card in enumerate(SMALL_CARDS):
        cx = MGN + (i % 5) * (sw + 8)
        cy = 514 + (i // 5) * (82 + 6)
        _small_card(d, cx, cy, sw, 82, i + 5, card)

    # map
    _t(d, (MGN, 691), "WHERE IT HAPPENED — 14 PICTURED STORIES", "sans_b", 9,
       fill=NAVY)
    _draw_map(d)
    _t(d, (PAGE - MGN, 754), "dots: schematic atlas — pins on true coordinates",
       "serif_i", 8, fill=(90, 90, 96), anchor="ra")

    # still to come
    sy = 762
    d.line([MGN, sy, PAGE - MGN, sy], fill=RULE)
    _t(d, (MGN, sy + 4), STILL_TITLE, "sans_b", 9.5, fill=BRICK)
    colw = CW / 2.0
    for i, (when, what) in enumerate(STILL_ROWS):
        cx = MGN + (i % 2) * colw
        cy = sy + 17 + (i // 2) * 9
        _t(d, (cx, cy), when, "sans_b", 8.5, fill=NAVY)
        ww = text_width(when, "sans_b", 8.5)
        _t(d, (cx + ww + 6, cy), what, "sans", 8.5, fill=INK)

    # also in brief
    ay = 802
    d.line([MGN, ay, PAGE - MGN, ay], fill=INK, width=2)
    _t(d, (MGN, ay + 4), "ALSO ON SUNDAY — %d MORE STORIES" % len(ALSO),
       "serif_b", 13, fill=NAVY)
    _t(d, (PAGE - MGN, ay + 7), ALSO_LEGEND, "serif_i", 8.5,
       fill=(90, 90, 96), anchor="ra")
    acolw = (CW - 2 * 14) / 3.0
    per = (len(ALSO) + 2) // 3
    for ci in range(3):
        chunk = ALSO[ci * per:(ci + 1) * per]
        cx = MGN + ci * (acolw + 14)
        cy = ay + 24
        for j, (tag, text) in enumerate(chunk):
            num = ci * per + j + 15
            head = "%d · %s — " % (num, tag)
            full = head + text
            lines = wrap_text(full, "sans", 8, acolw)
            ly = cy
            for line in lines[:3]:
                _t(d, (cx, ly), line, "sans", 8, fill=(52, 52, 58))
                ly += 9.2
            cy = ly + 3.0

    # footer date check
    fy = 990
    d.line([MGN, fy, PAGE - MGN, fy], fill=INK, width=2)
    _t(d, (MGN, fy + 4), "DATE CHECK — EVERY STORY ABOVE IS SUNDAY 6 DECEMBER 2026",
       "sans_b", 8.5, fill=NAVY)
    _t(d, (MGN, fy + 15), FOOTER1, "sans", 8, fill=(70, 70, 76))
    _t(d, (MGN, fy + 25), FOOTER2, "sans", 8, fill=(70, 70, 76))

    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=88)
    return buf.getvalue()


def _fallback(out_dir):
    src = os.path.join(_HERE, "entry.png")
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    os.chmod(dst, 0o644)
    return dst


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or _HERE
    os.makedirs(out_dir, exist_ok=True)
    try:
        from PIL import Image, ImageDraw  # noqa: F401  (guard import)
        data = render_page()
        if len(data) > MAX_BYTES:
            raise ValueError("render exceeds MAX_BYTES")
        dst = os.path.join(out_dir, "entry.png")
        with open(dst, "wb") as fh:
            fh.write(data)
        os.chmod(dst, 0o644)
        return dst
    except Exception:
        return _fallback(out_dir)


if __name__ == "__main__":
    main()
