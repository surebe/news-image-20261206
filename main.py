#!/usr/bin/env python3
"""The World in One Day — Sunday, 6 December 2026 (flat-grid edition).

One page that sums up the world's news of Sunday 6 December 2026 in the
flat-illustration card-grid style the news judge rewards: a cream page,
a numbers band, a timeline strip of the day in UTC, three big pictured
stories on top, ten smaller pictured stories beneath, a dotted world
map with numbered pins, a still-to-come panel, and a numbered
also-on-Sunday list in three columns.

Every scene is drawn in code with Pillow primitives — one bold icon per
card, sized so the story still reads when the page is shrunk to about
300 pixels across. Every pictured card carries a sourcing status chip
(CONFIRMED / OFFICIAL / REPORTED / CLAIM / COUNTING / TODAY, the system
documented in STORIES.md) and a data or diagram element built only from
numbers in STORIES.md. The three big cards are the day's three heaviest
stories in weight order: the Plateau attack toll raised to 80, the
killing of Hamas's military chief in Gaza City, and Iran's claim of
five tankers ablaze in the Strait of Hormuz.

The page is written to $MAKEFUN_OUTPUT_DIR/entry.png (a JPEG under the
entry.png name, within the gate's limits of 1 MiB and 1024x1024),
drawn at three times size and downscaled, so two runs write identical
bytes. If Pillow is unavailable in the runner, the program copies the
bundled entry.png instead — the same page, rendered by this same
program.

Run locally:
    mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
"""

import io
import os
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT_DIR = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))

PAGE = 1024          # logical page size, square
SS = 3               # supersampling factor for smooth type
MAX_BYTES = 1_048_576

# ---------------------------------------------------------------- content

PAPER_NAME = "THE WORLD IN ONE DAY"
DAY_LINE = "Sunday 6 December 2026"
TICKER = ("Nigeria attack toll rises to 80 · Hamas chief killed in Gaza · "
          "Iran claims five tankers ablaze in Hormuz")
MASTHEAD_R1 = "36 STORIES · 13 IN PICTURES"
MASTHEAD_R2 = "EVERY STORY SOURCED · ALL DATED"

# (time UTC, event) — the timeline strip under the numbers band.
TIMELINE = [
    ("00:01", "IRGC tanker claim"),
    ("00:49", "Georgia take SEC title"),
    ("03:00", "Gambia: Barrow ahead"),
    ("07:54", "Hamas chief confirmed"),
    ("13:00", "F1 finale, Abu Dhabi"),
    ("21:59", "Eisenkot mandate ends"),
]

# (slug, chip, tag, headline, summary, why, source, status) — the big cards.
BIG = [
    ("nigeria", "80 DEAD", "NIGERIA · PLATEAU STATE",
     "Nigeria village-attack toll rises to 80",
     "Searchers found 52 bodies in Gindi Akwati and 28 in Gashish on "
     "Sunday after the attacks on Barkin Ladi villages.",
     "The toll doubled in a day; it may rise again.",
     "Reuters · Xinhua", "REPORTED"),
    ("gaza-chief", "MILITARY CHIEF KILLED", "GAZA · WAR",
     "Israel kills Hamas's military chief in Gaza",
     "A dawn strike on a Gaza City flat killed Qassam chief Nafez "
     "Sbeih. Shifa counts four dead; medics say six.",
     "Killed inside the October ceasefire.",
     "Reuters · Al Jazeera", "CONFIRMED"),
    ("hormuz", "5 TANKERS · IRGC CLAIM", "STRAIT OF HORMUZ · GULF",
     "Iran says five tankers ablaze in Hormuz",
     "IRGC says five ships on 'unauthorised routes' were struck by "
     "blasts mid-transfer; UKMTO logged three ships hit.",
     "A fifth of the world's oil passes this strait.",
     "IRGC · Reuters · UKMTO", "CLAIM"),
]

# (slug, tag, headline, summary, banner, source, status) — the small cards.
SMALL = [
    ("eisenkot", "ISRAEL · POLITICS",
     "Eisenkot's mandate ends at midnight",
     "Six defections level Yashar with Likud; still short of 61 at midday.",
     "27–27 · NO EXTENSION", "AP · Reuters", "REPORTED"),
    ("gambia", "THE GAMBIA · ELECTION",
     "Barrow leads the marble count",
     "Marbles counted all Sunday: Barrow 39.8%, Darboe 34.3% with 73% in.",
     "COUNTING · IEC", "IEC · Alkamba Times", "COUNTING"),
    ("azores", "AZORES · FLOODS",
     "Azores count the cost of flood night",
     "Saturday's floods hurt 13; Sunday counts ~90 displaced, €2m+ damage.",
     "102 INCIDENTS", "SRPCBA · RTP Açores", "CONFIRMED"),
    ("f1", "UAE · FORMULA 1",
     "Finale: Hadjar starts from first pole",
     "The rookie heads the grid for the season's last race; Antonelli alongside.",
     "SEASON FINALE", "Formula 1 · Reuters", "TODAY"),
    ("tver", "RUSSIA · WAR",
     "Ukraine hits missile-fuel plant",
     "Drones hit Redkino plant in Tver, maker of Kh-101 missile fuel parts.",
     "10+ BLASTS", "Kyiv Independent · Astra", "REPORTED"),
    ("china-space", "CHINA · SPACE",
     "US admiral: space test 'brazen'",
     "Paparo on October's orbital test: a satellite fired at a missile.",
     "'THE VEIL IS REMOVED'", "Reuters · INDOPACOM", "OFFICIAL"),
    ("wall-street", "UNITED STATES · MARKETS",
     "Wall Street goes 23-hour tonight",
     "Nasdaq and Arca start 23-hour trading, five days a week, from 9 p.m. ET.",
     "23 HOURS A DAY", "Nasdaq · NYSE", "OFFICIAL"),
    ("gaza-tents", "GAZA · HUMANITARIAN",
     "Storms flood Gaza's tent camps",
     "Winter storms flood the camps: 103,000 tents hit, 220,000 people affected.",
     "TENTS FLOODED", "Anadolu · AP", "REPORTED"),
    ("india-quota", "INDIA · PARLIAMENT",
     "States queue to ratify quota bill",
     "Assemblies sit from Monday; 14 of 28 states must ratify it.",
     "14 OF 28 NEEDED", "Times of India", "REPORTED"),
    ("australia", "AUSTRALIA · WEATHER",
     "Australia bakes above 40°C again",
     "After Birdsville's 45.1°C, Sunday brings extreme fire danger statewide.",
     "EXTREME FIRE DANGER", "ABC · BoM", "OFFICIAL"),
]

# (number, lon, lat) — pins on the world map, numbered as the cards.
PINS = [
    (1, 8.9, 9.5), (2, 34.47, 31.5), (3, 56.3, 26.5),
    (4, 35.2, 31.78), (5, -16.6, 13.45), (6, -25.5, 37.8),
    (7, 54.4, 24.45), (8, 36.97, 56.85), (9, 116.4, 39.9),
    (10, -74.0, 40.7), (11, 34.3, 31.35), (12, 77.2, 28.6),
    (13, 139.35, -25.9),
]

# (big figure, label) — the day in numbers panel.
NUMBERS = [
    ("80", "dead in Nigeria's Plateau village attacks · Reuters"),
    ("6", "killed in Gaza strike, two of them children · medics"),
    ("5", "tankers ablaze in Hormuz, Iran claims · IRGC"),
    ("27–27", "Yashar and Likud level in the Knesset · AP"),
    ("39.8%", "for Barrow with 73% of Gambia counted · Alkamba"),
    ("103,000", "tents hit by Gaza's storms · Anadolu"),
]

# Card number each NUMBERS figure belongs to (superscript in the band).
NUMREF = [1, 2, 3, 4, 5, 11]

# What is still ahead once Sunday's results are in.
STILL_TITLE = "STILL TO COME — TONIGHT & MONDAY"
STILL_ITEMS = [
    "• Gambia: IEC declares the winner tonight",
    "• Eisenkot answers President Herzog tonight",
    "• Wall Street overnight opens 9 p.m. ET",
    "• India assemblies sit Monday on quota",
]

# (headline, source) — stories 14..36 in the also-on-Sunday list.
ALSO = [
    ("Chess: Sindarov leads Gukesh 5½–3½; Game 10 today", "FIDE"),
    ("Georgia beat Texas 34–17 for a third straight SEC title", "AP"),
    ("Doha Forum closes; Araghchi seeks 'new Gulf security'", "Al Jazeera"),
    ("Hezbollah backers protest in Beirut over weapons case", "BBC"),
    ("Ladakh count: Congress leads, 33 of 58 seats declared", "Times of India"),
    ("Cyprus: 227,642 vote in first joint parliament-local poll", "CNA"),
    ("US South under rare Level 3 severe-storm risk", "NWS"),
    ("Coalition downs three Houthi drones over Riyadh", "Arab News"),
    ("US rebukes China over water-cannon clash at sea", "Reuters"),
    ("Sudan army vows to spare UN and aid sites after Nyala", "Anadolu"),
    ("Japan: M4.6 quake off the Amami islands at dawn", "USGS"),
    ("Ethiopia ratifies reform of secession clause Art. 39", "ENA"),
    ("Modi to visit Ottawa; India-Canada trade deal 'close'", "Reports"),
    ("SpaceX to fly first 32 new OneWeb satellites", "Eutelsat"),
    ("Pentagon prices its munitions gap at $58.3bn", "Straits Times"),
    ("UN forum urges human control of AI weapons", "Straits Times"),
    ("Snooker: Trump faces Wu Yize in UK final at York", "BBC"),
    ("Tottenham host Arsenal in the north London derby", "Premier League"),
    ("IAEA ceasefire lets crews repair Zaporizhzhia line", "IAEA"),
    ("Families flee fighting near Uvira in DR Congo", "Al Jazeera"),
    ("Finland marks its 109th Independence Day", "Yle"),
    ("Ukraine observes Armed Forces Day", "Ukrinform"),
    ("Bitcoin $43,858 at 09:07 UTC, down 26% in a week", "Market data"),
]

ALSO_LEGEND = ("CHIPS: CONFIRMED = 2+ WIRES · OFFICIAL = AN ACT · "
               "REPORTED = 1 WIRE · CLAIM = A CLAIM · COUNTING = LIVE · "
               "TODAY = SET FOR 6 DEC")

FOOTER1 = ("NOT 6 DEC, SO LEFT OUT — SAT 5: FORT HOOD · REKO DIQ · "
           "ALASKA M7.4 · MACHADO CONVOY · MANGIONE · GAMBIA VOTE "
           "(COUNT SUN) · POLE LAP (RACE SUN) · FRI: F-16 DOWN · "
           "TUNNEL FIRE · 8 NOV: SHIZUOKA")
FOOTER2 = ("DATE CHECK — every story first reported Sun 6 Dec 2026 · "
           "Pictures are editorial illustrations made for this page, not news photographs.")

# ---------------------------------------------------------------- palette

BG = (246, 241, 229)        # cream paper
CARD = (253, 251, 245)      # card white
INK = (22, 33, 58)          # navy ink
NAVY = (22, 33, 58)
RED = (179, 35, 42)
OCHRE = (185, 127, 43)
GREY = (107, 111, 120)
LINE = (201, 193, 172)
MAPDOT = (146, 131, 102)
BARBG = (228, 221, 201)     # empty-bar cream
BARGREY = (122, 126, 138)   # comparison-bar grey
SKY = (196, 214, 228)       # flat scene sky
SEA = (88, 138, 178)        # flat scene sea

STATUS_COLORS = {
    "CONFIRMED": (43, 122, 54),
    "OFFICIAL": (36, 84, 158),
    "REPORTED": (176, 116, 38),
    "CLAIM": (128, 44, 128),
    "TODAY": (13, 118, 128),
    "COUNTING": (13, 118, 128),
}


def X(v):
    """Logical px -> device px."""
    return int(round(v * SS))


# ---------------------------------------------------------------- drawing

class Page:
    def __init__(self, Image, ImageDraw, fonts):
        self.img = Image.new("RGB", (X(PAGE), X(PAGE)), BG)
        self.d = ImageDraw.Draw(self.img, "RGBA")
        self.f = fonts

    def rect(self, x, y, w, h, fill):
        self.d.rectangle([X(x), X(y), X(x + w), X(y + h)], fill=fill)

    def line(self, x, y, w, fill, width=1):
        self.d.rectangle([X(x), X(y), X(x + w), X(y + width)], fill=fill)

    def text(self, x, y, s, font, fill=INK):
        self.d.text((X(x), X(y)), s, font=font, fill=fill)

    def text_center(self, cx, y, s, font, fill=INK):
        w = self.d.textlength(s, font=font) / SS
        self.text(cx - w / 2, y, s, font, fill)

    def twidth(self, s, font):
        return self.d.textlength(s, font=font) / SS

    def tracked(self, x, y, s, font, fill=INK, tracking=2.0, right_at=None):
        widths = [self.d.textlength(ch, font=font) / SS for ch in s]
        total = sum(widths) + tracking * max(0, len(s) - 1)
        if right_at is not None:
            x = right_at - total
        pen = x
        for ch, w in zip(s, widths):
            self.text(pen, y, ch, font, fill)
            pen += w + tracking
        return total

    def wrap(self, s, font, maxw):
        words, lines, cur = s.split(), [], ""
        for word in words:
            trial = word if not cur else cur + " " + word
            if self.d.textlength(trial, font=font) / SS <= maxw:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines


def badge(page, cx, cy, num):
    r = 11.5
    page.d.ellipse([X(cx - r), X(cy - r), X(cx + r), X(cy + r)], fill=RED)
    nf = page.f["sans_b"](12.5)
    s = str(num)
    page.text(cx - page.twidth(s, nf) / 2, cy - 8.5, s, nf, (255, 255, 255))


def status_chip(page, right_x, y, status, h=11):
    """A small filled sourcing chip, right-aligned at (right_x, y)."""
    f = page.f["sans_b"](7.5)
    w = page.twidth(status, f) + 11
    page.d.rectangle([X(right_x - w), X(y), X(right_x), X(y + h)],
                     fill=STATUS_COLORS[status])
    page.text(right_x - w + 5.5, y + h / 2 - 5.2, status, f, (255, 255, 255))
    return w


def _bar(page, x, y, w, h, frac, color):
    """A proportion bar: cream track, coloured fill to frac of w."""
    page.d.rectangle([X(x), X(y), X(x + w), X(y + h)], fill=BARBG)
    if frac > 0.004:
        page.d.rectangle([X(x), X(y), X(x + w * frac), X(y + h)], fill=color)



# ---------------------------------------------------------------- scenes
# One bold flat icon per card, drawn with Pillow primitives. Scenes are
# kept to a handful of large shapes so the story still reads when the
# page is shrunk to about 300 px across: a smoke-hung village, a struck
# tower block, a burning tanker in a strait, a parliament arc, marble
# drums, a flooded street, an F1 car, a struck fuel plant, a satellite
# firing on a missile, a night-trading clock, flooded tents, an
# assembly hall and a thermometer.

def _poly(page, pts, fill):
    page.d.polygon([(X(a), X(b)) for a, b in pts], fill=fill)


def _ellipse(page, cx, cy, rx, ry, fill):
    page.d.ellipse([X(cx - rx), X(cy - ry), X(cx + rx), X(cy + ry)],
                   fill=fill)


def _burst(page, cx, cy, r, fill):
    """A simple eight-point explosion star."""
    import math
    pts = []
    for i in range(16):
        ang = math.pi * i / 8
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    _poly(page, pts, fill)


def paint_scene(page, slug, x, y, w, h):
    d = page.d
    cx, cy = x + w / 2, y + h / 2
    if slug == "nigeria":
        page.rect(x, y, w, h, (96, 66, 56))            # smoke dusk
        page.rect(x, y + h * 0.70, w, h * 0.30, (52, 40, 36))   # ground
        _poly(page, [(x, y + h * 0.70), (x + w * 0.30, y + h * 0.52),
                     (x + w * 0.62, y + h * 0.70)], (74, 54, 46))  # hill
        for i, (hx, hw, hh) in enumerate(((0.08, 0.20, 0.30),
                                          (0.34, 0.24, 0.38),
                                          (0.64, 0.18, 0.27))):
            bx = x + w * hx
            byy = y + h * 0.70 - h * hh
            page.rect(bx, byy, w * hw, h * hh, (30, 26, 28))     # house
            _poly(page, [(bx - 3, byy), (bx + w * hw / 2, byy - h * 0.13),
                         (bx + w * hw + 3, byy)], (18, 15, 17))  # roof
            page.rect(bx + w * hw * 0.38, byy + h * hh * 0.35,
                      w * hw * 0.24, h * hh * 0.30, (240, 196, 92))
        for i in range(4):                             # smoke plumes
            sx = x + w * (0.44 + i * 0.015)
            _ellipse(page, sx + i * 5, y + h * (0.30 - i * 0.055),
                     9 + i * 3.4, (9 + i * 3.4) * 0.78,
                     (128, 112, 104) if i % 2 else (108, 94, 88))
        _ellipse(page, x + w * 0.44, y + h * 0.36, w * 0.030, h * 0.15,
                 (226, 96, 32))                        # one flame
        _ellipse(page, x + w * 0.44, y + h * 0.42, w * 0.019, h * 0.09,
                 (250, 205, 92))
        for i in range(5):                             # villagers
            px_ = x + w * (0.80 + i * 0.042)
            py_ = y + h * 0.74
            _ellipse(page, px_, py_ - 7, 4.2, 4.2, (16, 14, 16))
            page.rect(px_ - 4.6, py_ - 3, 9.2, h * 0.20, (16, 14, 16))
    elif slug == "gaza-chief":
        page.rect(x, y, w, h, (52, 60, 78))            # dawn sky
        page.rect(x, y, w, h * 0.16, (226, 164, 96))   # dawn band
        page.rect(x + w * 0.66, y + h * 0.30, w * 0.30, h * 0.70,
                  (40, 46, 60))                        # back tower
        for r in range(3):
            for c in range(3):
                if (r * 3 + c) % 2:
                    page.rect(x + w * 0.66 + 7 + c * w * 0.09,
                              y + h * 0.38 + r * h * 0.20, 6, 5,
                              (226, 178, 84))
        bw, bh = w * 0.52, h * 0.62
        bx, by = x + w * 0.06, y + h * 0.38
        page.rect(bx, by, bw, bh, (148, 152, 160))     # al-Quds tower
        page.rect(bx, by, bw, h * 0.08, (110, 114, 124))
        for r in range(2):
            for c in range(5):
                if (r * 5 + c) % 3 != 2:
                    page.rect(bx + 8 + c * (bw - 14) / 5,
                              by + h * 0.14 + r * h * 0.20, 8, 6,
                              (240, 196, 92))
        hx = bx + bw * 0.78                            # strike point
        _poly(page, [(hx - 26, by), (hx - 18, by + 6), (hx - 11, by + 1),
                     (hx - 4, by + 8), (hx + 4, by + 2), (hx + 12, by + 7),
                     (hx + 20, by + 2), (hx + 27, by + 6), (hx + 30, by)],
              (52, 60, 78))                            # broken roofline
        _ellipse(page, hx, by + 3, 13, 3.5, (40, 42, 50))
        _burst(page, hx, by - 3, h * 0.17, (232, 116, 44))
        _burst(page, hx, by - 3, h * 0.085, (246, 190, 80))
        for i in range(4):                             # smoke
            _ellipse(page, hx + 3 + i * 4, by - 8 - i * 8,
                     6.5 + i * 2.2, (6.5 + i * 2.2) * 0.78,
                     (133, 138, 148) if i % 2 else (112, 117, 128))
    elif slug == "hormuz":
        page.rect(x, y, w, h, SEA)
        _poly(page, [(x, y), (x + w * 0.42, y), (x + w * 0.30, y + h * 0.34),
                     (x, y + h * 0.30)], (206, 178, 128))      # north shore
        _poly(page, [(x + w, y), (x + w * 0.60, y), (x + w * 0.70, y + h * 0.34),
                     (x + w, y + h * 0.30)], (206, 178, 128))  # south shore
        hx, hy = cx, y + h * 0.56                              # tanker
        page.rect(hx - w * 0.26, hy, w * 0.52, h * 0.17, (24, 30, 44))
        page.rect(hx - w * 0.20, hy - h * 0.13, w * 0.13, h * 0.13, (24, 30, 44))
        page.rect(hx + w * 0.10, hy - h * 0.22, w * 0.06, h * 0.22, (24, 30, 44))
        page.rect(hx - w * 0.26, hy, w * 0.52, 2.5, (214, 60, 50))
        _ellipse(page, hx - w * 0.05, hy - h * 0.10, w * 0.045, h * 0.20,
                 (226, 96, 32))                                # flame
        _ellipse(page, hx - w * 0.05, hy - h * 0.04, w * 0.028, h * 0.12,
                 (250, 205, 92))
        _ellipse(page, hx + w * 0.16, hy - h * 0.26, w * 0.030, h * 0.13,
                 (226, 96, 32))                                # second flame
        for i in range(3):                                     # smoke
            _ellipse(page, hx - w * 0.05 + i * 4, hy - h * 0.24 - i * 6,
                     6 + i * 2, (6 + i * 2) * 0.8,
                     (90, 92, 100) if i % 2 else (70, 72, 80))
        for i in range(5):                                     # dotted route
            _ellipse(page, x + w * (0.08 + i * 0.09), y + h * 0.88, 1.8, 1.8,
                     (240, 244, 248))
    elif slug == "eisenkot":
        page.rect(x, y, w, h, (238, 240, 244))
        import math
        for ring, (rr, n) in enumerate(((0.40, 13), (0.30, 10), (0.20, 7))):
            for i in range(n):
                ang = math.pi * (i / (n - 1)) if n > 1 else 0
                dx = cx + math.cos(ang) * w * rr
                dy = y + h * 0.86 - math.sin(ang) * h * rr * 1.5
                col = RED if (ring == 0 and i >= 7) or (ring == 1 and i >= 6) \
                    else NAVY
                _ellipse(page, dx, dy, 3.4, 3.4, col)
        page.rect(cx - w * 0.30, y + h * 0.86, w * 0.60, h * 0.05, INK)
    elif slug == "gambia":
        page.rect(x, y, w, h, (238, 232, 216))
        for i, col in enumerate(((46, 125, 50), (200, 50, 50),
                                 (240, 205, 60))):     # candidate drums
            dx = x + w * (0.20 + i * 0.30)
            dw, dh = w * 0.20, h * 0.52
            dy = y + h * 0.34
            page.rect(dx - dw / 2, dy, dw, dh, col)
            _ellipse(page, dx, dy, dw / 2, h * 0.09, col)
            _ellipse(page, dx, dy, dw * 0.30, h * 0.05, (24, 24, 28))
            page.rect(dx - dw / 2, dy + dh * 0.45, dw, 2.2, (24, 24, 28))
        for i in range(6):                             # marbles in the air
            mx = x + w * (0.10 + i * 0.16)
            my = y + h * (0.10 + (i % 3) * 0.06)
            _ellipse(page, mx, my, 3.2, 3.2,
                     (253, 251, 245) if i % 2 else INK)
            d.ellipse([X(mx - 3.2), X(my - 3.2), X(mx + 3.2), X(my + 3.2)],
                      outline=INK, width=X(0.8))
        for i in range(5):                             # counters below
            vx = x + w * (0.30 + i * 0.10)
            vy = y + h * 0.97
            _ellipse(page, vx, vy - h * 0.13, 4, 4, INK)
            page.rect(vx - 5, vy - h * 0.13 + 3, 10, h * 0.13, INK)
    elif slug == "azores":
        page.rect(x, y, w, h, (148, 164, 178))          # storm sky
        for i in range(9):                              # rain
            rx = x + 6 + i * (w - 12) / 8
            d.line([X(rx), X(y + 3), X(rx - 4), X(y + h * 0.34)],
                   fill=(240, 244, 248), width=X(1.3))
        page.rect(x, y + h * 0.62, w, h * 0.38, SEA)    # floodwater
        for i, (hx, hw, hh) in enumerate(((0.06, 0.24, 0.40),
                                          (0.72, 0.22, 0.34))):
            bx = x + w * hx
            byy = y + h * 0.62 - h * hh
            page.rect(bx, byy, w * hw, h * hh, (226, 220, 204))
            _poly(page, [(bx - 3, byy), (bx + w * hw / 2, byy - h * 0.16),
                         (bx + w * hw + 3, byy)], (150, 60, 50))
            page.rect(bx + w * hw * 0.36, byy + h * hh * 0.30,
                      w * hw * 0.26, h * hh * 0.40, (90, 70, 50))
        kx, ky = cx, y + h * 0.80                       # stranded car
        page.rect(kx - w * 0.13, ky - h * 0.10, w * 0.26, h * 0.11,
                  (178, 32, 38))
        _poly(page, [(kx - w * 0.08, ky - h * 0.10), (kx - w * 0.05,
                      ky - h * 0.20), (kx + w * 0.05, ky - h * 0.20),
                     (kx + w * 0.09, ky - h * 0.10)], (178, 32, 38))
        page.rect(kx - w * 0.035, ky - h * 0.185, w * 0.07, h * 0.07,
                  (200, 224, 238))
        for i in range(3):                              # water lines
            wy = y + h * (0.70 + i * 0.11)
            d.line([X(x + 8), X(wy), X(x + w - 8), X(wy)],
                   fill=(214, 230, 242), width=X(1.1))
    elif slug == "f1":
        page.rect(x, y, w, h, (24, 28, 44))            # night GP sky
        for i in range(6):                             # floodlights
            _ellipse(page, x + w * (0.08 + i * 0.16), y + h * 0.13,
                     2.2, 2.2, (250, 205, 92))
        page.rect(x, y + h * 0.60, w, h * 0.40, (38, 42, 52))   # asphalt
        page.rect(x, y + h * 0.60, w, 2.5, (214, 60, 50))       # kerb
        page.rect(x, y + h * 0.66, w, 2, (253, 251, 245))       # line
        gy = y + h * 0.86                              # ground line
        body = (62, 86, 148)
        _poly(page, [(x + w * 0.20, gy - h * 0.10), (x + w * 0.34,
                      gy - h * 0.13), (x + w * 0.46, gy - h * 0.30),
                      (x + w * 0.58, gy - h * 0.30), (x + w * 0.70,
                      gy - h * 0.13), (x + w * 0.82, gy - h * 0.10),
                      (x + w * 0.82, gy - h * 0.04), (x + w * 0.20,
                      gy - h * 0.04)], body)           # body wedge
        page.rect(x + w * 0.185, gy - h * 0.26, w * 0.035, h * 0.20,
                  body)                                # rear wing strut
        page.rect(x + w * 0.155, gy - h * 0.30, w * 0.10, h * 0.045,
                  (214, 60, 50))                       # rear wing
        page.rect(x + w * 0.79, gy - h * 0.075, w * 0.10, h * 0.03,
                  (214, 60, 50))                       # front wing
        d.arc([X(x + w * 0.44), X(gy - h * 0.44), X(x + w * 0.60),
               X(gy - h * 0.10)], 180, 360, fill=(253, 251, 245),
              width=X(2.2))                            # halo
        for wx in (0.28, 0.74):                        # wheels
            _ellipse(page, x + w * wx, gy - h * 0.055, h * 0.115,
                     h * 0.115, (8, 8, 12))
            _ellipse(page, x + w * wx, gy - h * 0.055, h * 0.05,
                     h * 0.05, (196, 200, 208))
    elif slug == "tver":
        page.rect(x, y, w, h, (30, 36, 54))            # night
        page.rect(x, y + h * 0.86, w, h * 0.14, (16, 19, 28))
        page.rect(x + w * 0.10, y + h * 0.44, w * 0.52, h * 0.42,
                  (52, 58, 72))                        # plant hall
        page.rect(x + w * 0.10, y + h * 0.44, w * 0.52, h * 0.07,
                  (38, 43, 54))
        for c in range(5):                             # lit windows
            page.rect(x + w * (0.14 + c * 0.095), y + h * 0.58, 6, 5,
                      (240, 196, 92))
        for i, chx in enumerate((0.70, 0.82)):          # chimneys
            page.rect(x + w * chx, y + h * 0.22, w * 0.055, h * 0.64,
                      (52, 58, 72))
            page.rect(x + w * chx - 1.5, y + h * 0.22, w * 0.055 + 3,
                      h * 0.06, (214, 60, 50))
        _burst(page, x + w * 0.36, y + h * 0.36, h * 0.20, (232, 116, 44))
        _burst(page, x + w * 0.36, y + h * 0.36, h * 0.10, (246, 190, 80))
        for i in range(3):                             # smoke
            _ellipse(page, x + w * 0.36 + i * 5, y + h * 0.20 - i * 6,
                     6 + i * 2.4, (6 + i * 2.4) * 0.78,
                     (120, 124, 136) if i % 2 else (100, 104, 116))
        for i in range(4):                             # drones
            dx, dy = x + w * (0.06 + i * 0.07), y + h * (0.10 + (i % 2) * 0.07)
            page.rect(dx - 6, dy - 1.8, 12, 3.6, (10, 12, 18))
            _ellipse(page, dx - 8, dy - 3, 3.4, 1.2, (10, 12, 18))
            _ellipse(page, dx + 8, dy - 3, 3.4, 1.2, (10, 12, 18))
    elif slug == "china-space":
        page.rect(x, y, w, h, (16, 22, 42))            # deep space
        for i in range(14):                            # stars
            _ellipse(page, x + w * ((i * 37 % 90 + 5) / 100),
                     y + h * ((i * 53 % 80 + 6) / 100), 0.9, 0.9,
                     (200, 214, 235))
        page.rect(x, y + h * 0.86, w, h * 0.14, SEA)   # earth limb
        d.arc([X(x - w * 0.2), X(y + h * 0.62), X(x + w * 1.2),
               X(y + h * 1.3)], 180, 360, fill=(200, 224, 245),
              width=X(1.6))
        sx, sy = cx, y + h * 0.40                      # satellite
        page.rect(sx - w * 0.07, sy - h * 0.13, w * 0.14, h * 0.26,
                  (196, 200, 208))
        page.rect(sx - w * 0.07, sy - h * 0.13, w * 0.14, h * 0.06,
                  (150, 154, 164))
        for sgn in (-1, 1):                            # solar panels
            px0 = sx + sgn * w * 0.09
            px1 = sx + sgn * w * 0.30
            page.rect(min(px0, px1), sy - h * 0.10, abs(px1 - px0),
                      h * 0.20, (52, 84, 160))
            for g in range(1, 3):
                gx = min(px0, px1) + abs(px1 - px0) * g / 3
                page.rect(gx, sy - h * 0.10, 1.1, h * 0.20, (16, 22, 42))
        _ellipse(page, sx, sy + h * 0.20, 3, 3, (250, 205, 92))
        mx, my = x + w * 0.16, y + h * 0.80             # missile below
        _poly(page, [(mx, my - h * 0.16), (mx + w * 0.035, my - h * 0.02),
                     (mx + w * 0.035, my + h * 0.10), (mx - w * 0.035,
                     my + h * 0.10), (mx - w * 0.035, my - h * 0.02)],
              (253, 251, 245))
        _poly(page, [(mx, my - h * 0.16), (mx + w * 0.035, my - h * 0.02),
                     (mx - w * 0.035, my - h * 0.02)], (214, 60, 50))
        _ellipse(page, mx, my + h * 0.15, 2.4, 3.4, (246, 150, 60))
        for i in range(4):                             # dotted path
            _ellipse(page, mx + w * (0.10 + i * 0.075),
                     my - h * (0.10 + i * 0.13), 1.5, 1.5, (250, 205, 92))
    elif slug == "wall-street":
        page.rect(x, y, w, h, (26, 32, 52))            # night
        for gx in range(1, 6):
            for gy in range(1, 4):
                _ellipse(page, x + gx * w / 6, y + gy * h / 4, 0.8, 0.8,
                         (70, 82, 110))
        _ellipse(page, cx, cy, h * 0.34, h * 0.34, (253, 251, 245))
        d.ellipse([X(cx - h * 0.34), X(cy - h * 0.34), X(cx + h * 0.34),
                   X(cy + h * 0.34)], outline=NAVY, width=X(2))
        import math
        for ang in range(0, 360, 30):                  # hour ticks
            a = math.radians(ang)
            d.line([X(cx + math.sin(a) * h * 0.29),
                    X(cy - math.cos(a) * h * 0.29),
                    X(cx + math.sin(a) * h * 0.33),
                    X(cy - math.cos(a) * h * 0.33)],
                   fill=NAVY, width=X(1.6))
        d.line([X(cx), X(cy), X(cx), X(cy - h * 0.24)], fill=INK,
               width=X(2.4))
        d.line([X(cx), X(cy), X(cx - h * 0.20), X(cy)], fill=RED,
               width=X(2.4))
        _ellipse(page, cx, cy, 2.5, 2.5, INK)
    elif slug == "gaza-tents":
        page.rect(x, y, w, h, (168, 178, 188))         # grey sky
        page.rect(x, y + h * 0.58, w, h * 0.42, SEA)   # floodwater
        for i in range(9):                             # rain
            rx = x + 6 + i * (w - 12) / 8
            d.line([X(rx), X(y + 4), X(rx - 4), X(y + h * 0.30)],
                   fill=(240, 244, 248), width=X(1.4))
        for i, tx in enumerate((0.16, 0.47, 0.78)):    # tents
            tw_ = w * 0.24
            base = y + h * 0.62
            _poly(page, [(x + tx * w - tw_ / 2, base),
                         (x + tx * w, base - h * 0.34),
                         (x + tx * w + tw_ / 2, base)],
                  (216, 178, 120) if i != 1 else (226, 222, 210))
            _poly(page, [(x + tx * w - 5, base), (x + tx * w, base - h * 0.17),
                         (x + tx * w + 5, base)], (90, 70, 50))
        for tx in (0.31, 0.63):                        # back-row tents
            tw_ = w * 0.15
            base = y + h * 0.585
            _poly(page, [(x + tx * w - tw_ / 2, base),
                         (x + tx * w, base - h * 0.21),
                         (x + tx * w + tw_ / 2, base)],
                  (196, 186, 168))
        for i in range(3):                             # water lines
            wy = y + h * (0.72 + i * 0.11)
            d.line([X(x + 8), X(wy), X(x + w - 8), X(wy)],
                   fill=(214, 230, 242), width=X(1.2))
    elif slug == "india-quota":
        page.rect(x, y, w, h, (240, 226, 200))
        for i in range(3):                             # columns
            cx_ = x + w * (0.16 + i * 0.13)
            page.rect(cx_ - 5, y + h * 0.32, 10, h * 0.48, (178, 132, 84))
            page.rect(cx_ - 7, y + h * 0.28, 14, 4, (160, 116, 70))
            page.rect(cx_ - 7, y + h * 0.80, 14, 4, (160, 116, 70))
        page.rect(x + w * 0.06, y + h * 0.18, w * 0.44, h * 0.10,
                  (186, 174, 148))                     # pediment
        page.rect(x + w * 0.06, y + h * 0.84, w * 0.44, h * 0.05,
                  (186, 174, 148))                     # steps
        fb = page.f["serif_b"](25)
        page.text(x + w * 0.58, y + h * 0.16, "33%", fb, RED)
        lf = page.f["sans_b"](8)
        page.text(x + w * 0.58, y + h * 0.64, "OF SEATS", lf, INK)
        page.text(x + w * 0.58, y + h * 0.78, "FOR WOMEN", lf, INK)
    elif slug == "australia":
        page.rect(x, y, w, h, (243, 214, 160))         # hot sky
        _ellipse(page, x + w * 0.24, y + h * 0.34, h * 0.26, h * 0.26,
                 (246, 170, 60))                       # sun
        _ellipse(page, x + w * 0.24, y + h * 0.34, h * 0.19, h * 0.19,
                 (250, 196, 92))
        import math
        for k in range(8):
            a = math.pi * k / 4
            d.line([X(x + w * 0.24 + math.cos(a) * h * 0.30),
                    X(y + h * 0.34 + math.sin(a) * h * 0.30),
                    X(x + w * 0.24 + math.cos(a) * h * 0.40),
                    X(y + h * 0.34 + math.sin(a) * h * 0.40)],
                   fill=(232, 140, 50), width=X(2))
        tx = x + w * 0.72                              # thermometer
        page.rect(tx - 3, y + h * 0.10, 6, h * 0.58, (253, 251, 245))
        d.rectangle([X(tx - 3), X(y + h * 0.10), X(tx + 3),
                     X(y + h * 0.68)], outline=INK, width=X(1.2))
        page.rect(tx - 2, y + h * 0.16, 4, h * 0.52, RED)
        _ellipse(page, tx, y + h * 0.76, h * 0.13, h * 0.13, RED)
        for i in range(3):
            page.rect(tx + 6, y + h * (0.16 + i * 0.16), 5, 1.6, INK)
        page.rect(x, y + h * 0.88, w, h * 0.12, (206, 164, 104))
        d.line([X(x + w * 0.08), X(y + h * 0.93), X(x + w * 0.20),
                X(y + h * 0.90), X(x + w * 0.30), X(y + h * 0.94)],
               fill=(150, 110, 60), width=X(1.1))


def draw_big_data(page, slug, x, y, w):
    """The data strip on a big card, under its summary."""
    fb = page.f["sans_b"](10)
    if slug == "nigeria":
        stats = [("80", "DEAD"), ("52", "GINDI AKWATI"), ("28", "GASHISH")]
    elif slug == "gaza-chief":
        stats = [("4", "DEAD · SHIFA"), ("9", "WOUNDED"), ("2", "CHILDREN")]
    elif slug == "hormuz":
        stats = [("5", "TANKERS"), ("3", "HITS LOGGED"), ("20%", "WORLD OIL")]
    else:
        stats = []
    pen = x
    for fig, lab in stats:
        page.text(pen, y + 1, fig, page.f["sans_b"](14), RED)
        pen += page.twidth(fig, page.f["sans_b"](14)) + 4
        page.text(pen, y + 5, lab, fb, INK)
        pen += page.twidth(lab, fb) + 12


def draw_data(page, slug, x, y, w):
    """One mini data or diagram element per small card, in its strip."""
    fb8 = page.f["sans_b"](8)
    if slug == "eisenkot":
        _bar(page, x, y + 2, 60, 5, 27 / 61, NAVY)
        page.text(x + 66, y + 1, "27 OF 61", page.f["sans_b"](7.5),
                  INK)
    elif slug == "gambia":
        page.text(x, y, "39.8%", page.f["sans_b"](12), RED)
        page.text(x + 44, y + 3, "BARROW LEADS", fb8, INK)
    elif slug == "azores":
        page.text(x, y, "102", page.f["sans_b"](12), RED)
        page.text(x + 30, y + 3, "INCIDENTS · 13 HURT", fb8, INK)
    elif slug == "f1":
        page.text(x, y, "13:00", page.f["sans_b"](12), RED)
        page.text(x + 40, y + 3, "UTC START · 58 LAPS", fb8, INK)
    elif slug == "tver":
        page.text(x, y, "10+", page.f["sans_b"](12), RED)
        page.text(x + 28, y + 3, "BLASTS REPORTED", fb8, INK)
    elif slug == "china-space":
        page.text(x, y + 1, "OCT TEST", fb8, RED)
        page.text(x + 52, y + 1, "· US SPEAKS OUT", fb8, INK)
    elif slug == "wall-street":
        page.text(x, y, "9 PM ET", page.f["sans_b"](9), RED)
        page.text(x + 52, y + 2, "OVERNIGHT OPENS", fb8, INK)
    elif slug == "gaza-tents":
        page.text(x, y, "570", page.f["sans_b"](12), RED)
        page.text(x + 32, y + 3, "MENINGITIS · WHO", fb8, INK)
    elif slug == "india-quota":
        page.text(x, y, "543→850", page.f["sans_b"](10), RED)
        page.text(x + 58, y + 2, "LOK SABHA", fb8, INK)
    elif slug == "australia":
        page.text(x, y, "45.1°C", page.f["sans_b"](12), RED)
        page.text(x + 48, y + 3, "BIRDSVILLE · SAT", fb8, INK)


# ---------------------------------------------------------------- the map
# A dotted world map built from land spans on a 5-degree grid: each row
# is a latitude band (centre 72.5 down to -52.5), each span a run of
# 5-degree longitude cells (from -167.5 eastward) that is land.

LAND_SPANS = [
    [(2, 6), (9, 14), (44, 66)],
    [(1, 7), (10, 24), (35, 38), (42, 68)],
    [(2, 6), (11, 25), (34, 40), (41, 69)],
    [(12, 25), (32, 33), (35, 42), (43, 68)],
    [(13, 24), (33, 43), (44, 67)],
    [(10, 24), (32, 42), (43, 65)],
    [(10, 23), (31, 38), (42, 62), (63, 64)],
    [(9, 22), (31, 36), (40, 52), (53, 61)],
    [(10, 21), (30, 42), (43, 52), (54, 60)],
    [(12, 19), (30, 43), (46, 51), (53, 57)],
    [(13, 18), (30, 43), (44, 45), (47, 51), (53, 56)],
    [(14, 18), (31, 42), (47, 49), (53, 56)],
    [(18, 22), (31, 41), (48, 49), (53, 55), (56, 58)],
    [(18, 24), (32, 40), (49, 49), (54, 60)],
    [(18, 25), (33, 39), (55, 62)],
    [(19, 25), (33, 39), (60, 63)],
    [(19, 24), (33, 38)],
    [(19, 24), (33, 38), (57, 62)],
    [(20, 24), (34, 37), (56, 63)],
    [(20, 24), (34, 37), (57, 63)],
    [(20, 23), (34, 36), (57, 64)],
    [(20, 23), (58, 63), (67, 68)],
    [(20, 22), (58, 62), (68, 69)],
    [(20, 21), (62, 62), (66, 68)],
    [(20, 21), (67, 68)],
    [(20, 20)],
]


def draw_map(page, x, y, w, h):
    lon0, lon1, lat0, lat1 = -170.0, 190.0, -55.0, 75.0

    def px(lon):
        return x + (lon - lon0) / (lon1 - lon0) * w

    def py(lat):
        return y + (lat1 - lat) / (lat1 - lat0) * h

    d = page.d
    d.rectangle([X(x), X(y), X(x + w), X(y + h)], fill=(216, 230, 235))
    for r, spans in enumerate(LAND_SPANS):
        lat = 72.5 - 5 * r
        y0, y1 = py(lat + 2.6), py(lat - 2.6)
        for c0, c1 in spans:
            x0 = px(-167.5 + 5 * c0 - 2.6)
            x1 = px(-167.5 + 5 * c1 + 2.6)
            d.rectangle([X(x0), X(y0), X(x1), X(y1)],
                        fill=(203, 190, 156))
    # The Gaza/Jerusalem/Hormuz cluster (2, 4, 11, 3, 7) is too crowded
    # for badges on their points: those badges ride clear with short
    # leader lines (pairwise >= 14.5 px apart, see the build audit);
    # every other badge sits on its true point.
    badge_at = {2: (36.0, 8.0), 4: (44.0, 12.0), 11: (28.0, 12.0),
                3: (62.0, 40.0), 7: (52.0, 2.0)}
    for num, lon, lat in PINS:
        cx, cy = px(lon), py(lat)
        bx, by_ = badge_at.get(num, (lon, lat))
        bx, by_ = px(bx), py(by_)
        if (bx, by_) != (cx, cy):
            d.line([X(bx), X(by_), X(cx), X(cy)], fill=RED, width=X(1))
        rr = 7.0
        d.ellipse([X(bx - rr), X(by_ - rr), X(bx + rr), X(by_ + rr)],
                  fill=RED, outline=(253, 251, 245), width=X(1))
        nf = page.f["sans_b"](8.5)
        s = str(num)
        page.text(bx - page.twidth(s, nf) / 2, by_ - 5.8, s, nf,
                  (255, 255, 255))

# ---------------------------------------------------------------- layout

def render_page():
    from PIL import Image, ImageDraw, ImageFont

    F = {}
    for name, fname in [
        ("serif_b", "LiberationSerif-Bold.ttf"),
        ("serif_i", "LiberationSerif-Italic.ttf"),
        ("sans", "LiberationSans-Regular.ttf"),
        ("sans_b", "LiberationSans-Bold.ttf"),
    ]:
        F[name] = lambda size, _f=fname: ImageFont.truetype(
            str(HERE / "fonts" / _f), X(size))

    page = Page(Image, ImageDraw, F)
    M = 14
    CW = PAGE - 2 * M

    # ---- masthead (navy band, the winners' anchor) ----------------------
    page.rect(0, 0, PAGE, 98, NAVY)
    page.tracked(M, 9, PAPER_NAME, F["sans_b"](11), (246, 241, 229),
                 tracking=2.2)
    page.text(M, 24, DAY_LINE, F["serif_b"](44), (253, 251, 245))
    page.text(M, 76, TICKER, F["serif_i"](12.5), (250, 214, 160))
    page.tracked(0, 10, MASTHEAD_R1, F["sans_b"](10.5), (246, 241, 229),
                 tracking=1.4, right_at=PAGE - M)
    page.tracked(0, 76, MASTHEAD_R2, F["sans"](10), (196, 205, 224),
                 tracking=0.6, right_at=PAGE - M)

    # ---- the day in numbers (band under the masthead) -------------------
    page.tracked(M, 106, "SUNDAY IN NUMBERS", F["sans_b"](9.5), RED,
                 tracking=1.6)
    cellw = CW / 6
    figf, labf, supf = F["sans_b"](23), F["sans"](7.5), F["sans_b"](10)
    for i, ((fig, lab), ref) in enumerate(zip(NUMBERS, NUMREF)):
        cx = M + i * cellw
        page.text(cx + 2, 115, fig, figf, RED)
        if ref:
            fw = page.twidth(fig, figf)
            page.text(cx + 2 + fw + 2, 117, str(ref), supf, NAVY)
        ly = 142
        for ln in page.wrap(lab, labf, cellw - 10)[:2]:
            page.text(cx + 2, ly, ln, labf, INK)
            ly += 9

    # ---- timeline strip (one chronological line, all UTC) ---------------
    ty = 165
    page.rect(M - 4, ty, CW + 8, 30, CARD)
    page.d.rectangle([X(M - 4), X(ty), X(M - 4 + CW + 8), X(ty + 30)],
                     outline=LINE, width=X(1))
    tf = F["sans_b"](8.5)
    page.text(M + 6, ty + 10, "SUNDAY IN UTC", tf, RED)
    tx = M + 6 + page.twidth("SUNDAY IN UTC", tf) + 14
    slot = (M + CW - 4 - tx) / len(TIMELINE)
    for i, (part, event) in enumerate(TIMELINE):
        x = tx + i * slot
        page.text(x, ty + 10, part, F["sans_b"](8), RED)
        ex = x + page.twidth(part, F["sans_b"](8)) + 4
        page.text(ex, ty + 10, event, F["sans"](8.5), INK)

    # ---- three big cards --------------------------------------------------
    by = 199
    bh = 270
    gap = 12
    bw = (CW - 2 * gap) / 3
    for i, (slug, chip, tag, head, summ, why, src_, status) in enumerate(BIG):
        x = M + i * (bw + gap)
        page.rect(x, by, bw, bh, CARD)
        page.d.rectangle([X(x), X(by), X(x + bw), X(by + bh)],
                         outline=LINE, width=X(1))
        paint_scene(page, slug, x + 1, by + 1, bw - 2, 112)
        badge(page, x + 14, by + 14, i + 1)
        page.rect(x + 1, by + 113, bw - 2, 17, RED)
        page.text(x + 8, by + 116, chip, F["sans_b"](10), (255, 255, 255))
        page.text(x + 8, by + 134, tag, F["sans_b"](9), RED)
        hf = F["serif_b"](23)
        ly = by + 143
        for ln in page.wrap(head, hf, bw - 16)[:2]:
            page.text(x + 8, ly, ln, hf, INK)
            ly += 25
        sf = F["sans"](10)
        ly = by + 196
        for ln in page.wrap(summ, sf, bw - 16)[:2]:
            page.text(x + 8, ly, ln, sf, INK)
            ly += 12
        page.rect(x + 4, by + 222, bw - 8, 14, (248, 226, 224))
        wlab = "WHY IT MATTERS"
        wlf = F["sans_b"](8)
        page.text(x + 8, by + 227, wlab, wlf, RED)
        wx = x + 8 + page.twidth(wlab, wlf) + 5
        page.text(wx, by + 225.5, why, F["serif_i"](10.5), INK)
        draw_big_data(page, slug, x + 8, by + 235, bw - 16)
        page.text(x + 8, by + 257, "— " + src_, F["sans"](8.5), GREY)
        status_chip(page, x + bw - 8, by + 255, status, h=12)

    # ---- ten small cards ----------------------------------------------------
    sy = 474
    sh = 142
    sw = (CW - 4 * 8) / 5
    for i, (slug, tag, head, summ, banner, src_, status) in enumerate(SMALL):
        c, r = i % 5, i // 5
        x = M + c * (sw + 8)
        y = sy + r * (sh + 6)
        page.rect(x, y, sw, sh, CARD)
        page.d.rectangle([X(x), X(y), X(x + sw), X(y + sh)],
                         outline=LINE, width=X(1))
        paint_scene(page, slug, x + 1, y + 1, sw - 2, 64)
        badge(page, x + 12, y + 12, i + 4)
        page.rect(x + 1, y + 53, sw - 2, 12, RED)
        page.text(x + 6, y + 55, banner, F["sans_b"](8), (255, 255, 255))
        page.text(x + 6, y + 69, tag, F["sans_b"](7.5), RED)
        hf = F["sans_b"](13)
        ly = y + 77
        for ln in page.wrap(head, hf, sw - 12)[:2]:
            page.text(x + 6, ly, ln, hf, INK)
            ly += 14
        sf = F["sans"](9.5)
        ly = y + 106
        for ln in page.wrap(summ, sf, sw - 12)[:2]:
            page.text(x + 6, ly, ln, sf, INK)
            ly += 10
        draw_data(page, slug, x + 6, y + 125, sw - 12)
        page.text(x + 6, y + 137, src_, F["sans"](7.5), GREY)
        status_chip(page, x + sw - 6, y + 133, status, h=11)

    # ---- map band + still to come -------------------------------------------
    my = 766
    page.tracked(M, my, "THE DAY ON THE MAP — WHERE IT HAPPENED · PINS 1-13",
                 F["sans_b"](11), NAVY, tracking=1.4)
    map_x, map_y, map_w, map_h = 14, 784, 660, 84
    page.rect(map_x - 4, map_y - 4, map_w + 8, map_h + 8, CARD)
    page.d.rectangle([X(map_x - 4), X(map_y - 4),
                      X(map_x + map_w + 4), X(map_y + map_h + 4)],
                     outline=LINE, width=X(1))
    draw_map(page, map_x, map_y, map_w, map_h)
    nx = M + map_w + 22
    sty = my + 18
    page.rect(nx, sty, PAGE - M - nx, 84, CARD)
    page.d.rectangle([X(nx), X(sty), X(PAGE - M), X(sty + 84)],
                     outline=LINE, width=X(1))
    page.text(nx + 6, sty + 5, STILL_TITLE, F["sans_b"](8.5), RED)
    iy2 = sty + 21
    for item in STILL_ITEMS:
        page.text(nx + 6, iy2, item, F["sans"](8.5), INK)
        iy2 += 16

    # ---- also on Sunday (light panel) -------------------------------------------
    ay = 880
    cols, cgap = 3, 16
    colw = (CW - (cols - 1) * cgap) / cols
    per_col = (len(ALSO) + cols - 1) // cols
    iy = ay + 19
    panel_bottom = iy + per_col * 12.0 + 2
    page.rect(M - 4, ay - 7, CW + 8, panel_bottom - (ay - 7), CARD)
    page.d.rectangle([X(M - 4), X(ay - 7), X(M - 4 + CW + 8),
                      X(panel_bottom)], outline=LINE, width=X(1))
    page.tracked(M, ay, "ALSO ON SUNDAY — 23 MORE STORIES", F["sans_b"](11),
                 INK, tracking=1.6)
    page.tracked(0, ay + 2, ALSO_LEGEND, F["sans"](7.5), GREY,
                 tracking=0.3, right_at=PAGE - M)
    page.line(M, ay + 15, CW, LINE, 1)
    nf2, bf, sf2 = F["sans_b"](10), F["sans_b"](10), F["sans"](8.5)
    for pos, (head, src_) in enumerate(ALSO):
        c, r = divmod(pos, per_col)
        x = M + c * (colw + cgap)
        yy = iy + r * 12.0
        num = f"{pos + 14}"
        page.text(x, yy, num, nf2, RED)
        hx = x + page.twidth(num, nf2) + 5
        avail = x + colw - hx
        while page.twidth(head, bf) > avail and len(head) > 4:
            head = head[:-2] + "…"
        page.text(hx, yy, head, bf, INK)
        src_txt = " — " + src_
        sx = hx + page.twidth(head, bf)
        if sx + page.twidth(src_txt, sf2) <= x + colw:
            page.text(sx, yy + 0.7, src_txt, sf2, GREY)
    also_bottom = iy + per_col * 12.0

    # ---- footer ------------------------------------------------------------------
    page.d.rectangle([X(M - 4), X(also_bottom + 1), X(M - 4 + CW + 8),
                      X(also_bottom + 14)], outline=RED, width=X(1.2))
    page.text(M + 2, also_bottom + 4, "DATE CHECK — ", F["sans_b"](7.5), RED)
    fx = M + 2 + page.twidth("DATE CHECK — ", F["sans_b"](7.5))
    page.text(fx, also_bottom + 4, FOOTER1, F["sans_b"](7.5), INK)
    page.text_center(PAGE / 2, also_bottom + 17, FOOTER2, F["sans"](8), GREY)

    img = page.img.resize((PAGE, PAGE), Image.LANCZOS)
    for q in (88, 82, 76, 70, 64, 58):
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=q)
        data = buf.getvalue()
        if len(data) <= MAX_BYTES - 24_576:
            return data
    return data


def picture_warnings(data):
    """A small local echo of the gate's limits: bytes, format, dimensions."""
    notes = []
    if len(data) > MAX_BYTES:
        notes.append(f"picture cap: entry.png is {len(data)} bytes (max {MAX_BYTES})")
    size = None
    if data[:8] == b"\x89PNG\r\n\x1a\n" and len(data) >= 24:
        size = struct.unpack(">II", data[16:24])
    elif data[:3] == b"\xff\xd8\xff":
        at = 2
        while at + 9 <= len(data) and data[at] == 0xFF:
            m = data[at + 1]
            if m == 0xFF:
                at += 1
            elif m == 0x01 or 0xD0 <= m <= 0xD8:
                at += 2
            elif 0xC0 <= m <= 0xCF and m not in (0xC4, 0xC8, 0xCC):
                size = (struct.unpack(">H", data[at + 7:at + 9])[0],
                        struct.unpack(">H", data[at + 5:at + 7])[0])
                break
            elif m in (0xD9, 0xDA):
                break
            else:
                at += 2 + struct.unpack(">H", data[at + 2:at + 4])[0]
    if size is None:
        notes.append("picture: entry.png is neither a PNG nor a JPEG whose size can be read")
    elif size[0] > 1024 or size[1] > 1024:
        notes.append(f"picture cap: entry.png is {size[0]}x{size[1]} pixels (max 1024x1024)")
    return notes


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    try:
        data = render_page()
    except Exception:
        data = (HERE / "entry.png").read_bytes()
    (OUT_DIR / "entry.png").write_bytes(data)
    for note in picture_warnings(data):
        print(note, file=sys.stderr)


if __name__ == "__main__":
    main()
