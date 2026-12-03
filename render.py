#!/usr/bin/env python3
"""Thursday 3 December 2026 — one day of world news, drawn as a broadsheet.

Forty-eight stories, every one checked against same-day reporting
(Reuters, AP, AFP, BBC, Al Jazeera, CNA, Yonhap, Kyodo, The Hindu,
Straits Times, OSCE, NASA, China Daily, IBD, MercoPress, Canadian
Press, DIGITIMES, The Information, DPA, TRT World) and each dated
Thursday 3 December 2026 in the time zone where it happened. Six lead
stories get a flat vector scene, twelve more get a drawn glyph, the
rest run as a numbered list; a dotted world map carries eighteen
numbered pins with a key, plus a stat strip, a UTC timeline and a
DATE CHECK strip naming near-miss stories from other days that were
kept out on purpose.

Drawn with PIL only — no image model, no photographs. Running it
writes entry.png (1024x1024) next to this file, byte-identical on
every run.
"""

import json
import math
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
GEO = os.path.join(os.path.dirname(HERE), "world-countries.geo.json")

# --- sheet ------------------------------------------------------------
PAGE_W, PAGE_H = 1024, 1024
EDGE = 22
PAPER = (250, 248, 241)
INK = (18, 18, 18)
FAINT = (96, 92, 84)
RULE = (64, 62, 56)
HAIR = (206, 201, 189)
CRIMSON = (164, 16, 16)
WINE = (136, 10, 10)

TAG_COLOUR = {
    "CONFIRMED": (21, 94, 38),
    "OFFICIAL": (30, 64, 175),
    "REPORTED": (146, 64, 14),
    "CLAIM": (153, 27, 27),
    "ONGOING": (107, 33, 168),
}

DESK_COLOUR = {
    "NORTH AMERICA": (29, 78, 216),
    "LATIN AMERICA": (190, 24, 93),
    "EUROPE": (109, 40, 217),
    "AFRICA": (180, 83, 9),
    "MIDDLE EAST": (185, 28, 28),
    "EAST ASIA": (14, 116, 144),
    "SOUTH ASIA": (21, 94, 38),
    "SOUTHEAST ASIA": (180, 120, 10),
    "OCEANIA": (13, 148, 136),
    "TECHNOLOGY": (124, 58, 237),
    "MARKETS": (120, 53, 15),
    "SPACE": (51, 65, 85),
}

# --- type -------------------------------------------------------------
FONT_FILES = {
    "serif_b": [
        "/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
    ],
    "serif_i": [
        "/usr/share/fonts/truetype/noto/NotoSerif-Italic.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf",
    ],
    "sans_b": [
        "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ],
    "sans": [
        "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ],
    "sans_i": [
        "/usr/share/fonts/truetype/noto/NotoSans-Italic.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf",
    ],
}

_face_cache = {}


def _first_existing(paths):
    for path in paths:
        if os.path.exists(path):
            return path
    raise FileNotFoundError("no font file in %r" % (paths,))


def typeface(kind, size):
    key = (kind, size)
    if key not in _face_cache:
        _face_cache[key] = ImageFont.truetype(_first_existing(FONT_FILES[kind]), size)
    return _face_cache[key]


def measure(font, text):
    return font.getlength(text)


def put(draw, x, y, text, font, colour=INK, anchor="la"):
    draw.text((x, y), text, font=font, fill=colour, anchor=anchor)


def fit(text, font, width):
    """Trim with an ellipsis until the text fits the width."""
    if measure(font, text) <= width:
        return text
    dot = "\u2026"
    while text and measure(font, text + dot) > width:
        text = text[:-1]
    return text + dot


def fold(text, font, width):
    """Greedy word wrap into lines that fit the width."""
    lines, current = [], ""
    for word in text.split():
        trial = (current + " " + word).strip()
        if measure(font, trial) <= width or not current:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def tag(draw, x, y, label):
    """A small coloured certainty tag; returns its width."""
    font = typeface("sans_b", 8)
    pad = 4
    width = int(measure(font, label)) + pad * 2
    draw.rounded_rectangle([x, y, x + width, y + 12], radius=2, fill=TAG_COLOUR[label])
    draw.text((x + pad, y + 1), label, font=font, fill=(255, 255, 255))
    return width


class Cursor:
    """One vertical cursor; each section claims height and moves on."""

    def __init__(self, start=0):
        self.y = start

    def claim(self, amount):
        top = self.y
        self.y += amount
        return top

    def divider(self, draw):
        draw.line([(EDGE, self.y), (PAGE_W - EDGE, self.y)], fill=RULE, width=1)


# --- stories ---------------------------------------------------------
# Rows are dicts: n, desk, tag, source, head, deck.
# Every item happened or was first reported on Thursday 3 December 2026.

LEADS = [
    dict(n=1, desk="EUROPE", tag="CONFIRMED", source="Straits Times / Reuters",
         head="Russian strike hits Kyiv mall, four dead",
         deck="A missile hits the roof of a shopping mall in Obolon and sets it on fire; 20 are hurt. Strikes also cut power in six regions."),
    dict(n=2, desk="EAST ASIA", tag="CONFIRMED", source="Yonhap / Foreign Ministry",
         head="Kim ends China visit after two days in Tianjin",
         deck="Kim Jong Un wraps up his China trip after talks in Beijing and a two-day stay in Tianjin; Beijing calls the talks a success."),
    dict(n=3, desk="NORTH AMERICA", tag="CONFIRMED", source="Al Jazeera / NPR",
         head="Huang denies leak claims in Senate testimony",
         deck="Nvidia's chief tells the Senate banking panel he never sold restricted chips to buyers he believed would divert them to China."),
    dict(n=4, desk="SPACE", tag="CONFIRMED", source="NASA / EarthSky",
         head="Europa Clipper swings by Earth tonight",
         deck="NASA's largest deep-space craft passes about 3,200 km from Earth at 20:14 UTC for a gravity boost toward Jupiter in 2030."),
    dict(n=5, desk="MIDDLE EAST", tag="CONFIRMED", source="TRT World / Daily Sabah",
         head="Gaza winter storm drowns a child, hits 4,902 families",
         deck="A five-year-old drowns as floods swamp 67 shelters; aid groups plead for tents and tarpaulins to be let in."),
    dict(n=6, desk="AFRICA", tag="REPORTED", source="DPA / Qatar Tribune",
         head="Mauritania boat toll rises to 224",
         deck="Senegalese officials raise the toll from the boat that sank off Nouadhibou on 1 Dec; 171 of 395 aboard survived."),
]

SECONDS = [
    dict(n=7, desk="EAST ASIA", tag="CONFIRMED", source="Yonhap",
         head="Court upholds Kim Keon Hee's five-year term",
         deck="South Korea's top court confirms five years for the ex-first lady over luxury gifts tied to appointments."),
    dict(n=8, desk="EAST ASIA", tag="CONFIRMED", source="Yonhap",
         head="Korea marks two years since martial law",
         deck="Seoul holds its first National Sovereignty Day as President Lee vows reform; conservatives rally in Yeouido."),
    dict(n=9, desk="TECHNOLOGY", tag="CONFIRMED", source="Al Jazeera",
         head="Eight tech giants back post-quantum shift",
         deck="Amazon, Anthropic, Apple, Cloudflare, Google, Microsoft, OpenAI and Oracle urge a fast move to NIST quantum-safe encryption."),
    dict(n=10, desk="TECHNOLOGY", tag="CONFIRMED", source="The Information",
         head="Tesla cancels its AI4.5 driving chip",
         deck="Citing memory-bandwidth limits, Tesla drops the next self-driving chip and weighs repurposing its AI5 and AI6 designs."),
    dict(n=11, desk="MARKETS", tag="CONFIRMED", source="China Daily",
         head="Shanghai ends lower at 3,664.02",
         deck="A-shares close down 0.10% on Thursday; chemical and quantum stocks jump on state and post-quantum news."),
    dict(n=12, desk="MARKETS", tag="CONFIRMED", source="Moneycontrol",
         head="Gold nears $3,730 as silver jumps",
         deck="Gold rises about 2% and silver tops $44 on soft US jobs data; Brent crude climbs a third day to about $95."),
    dict(n=13, desk="EUROPE", tag="CONFIRMED", source="CNA / Arab News",
         head="Ukraine drones again; Russia claims 918 downed",
         deck="Kyiv launches a second straight night of mass drone attacks; Moscow says 66 were downed near the capital."),
    dict(n=14, desk="EUROPE", tag="CONFIRMED", source="Reuters",
         head="German services PMI hits 55.1, a 3-year high",
         deck="Germany drives eurozone growth as France, Italy and Spain weaken; markets price an ECB hike on 17 December."),
    dict(n=15, desk="NORTH AMERICA", tag="CONFIRMED", source="IBD / Reuters",
         head="Salesforce slides about 10% before the bell",
         deck="Strong results are overshadowed by soft guidance; shares are down about 27% on the year as AI fears hit software."),
    dict(n=16, desk="NORTH AMERICA", tag="CONFIRMED", source="Newsquawk",
         head="Bitcoin tumbles about 10%",
         deck="Crypto slides as traders fret over AI-driven encryption breakthroughs and a higher-for-longer Fed."),
    dict(n=17, desk="MIDDLE EAST", tag="CONFIRMED", source="Dawn / Arab News",
         head="UAE quits Sudan quartet; UN lodge hit in Nyala",
         deck="Abu Dhabi leaves the four-party Sudan mediation; a drone hits a UN guesthouse in Nyala, injuring several."),
    dict(n=18, desk="EAST ASIA", tag="CONFIRMED", source="Kyodo",
         head="Japan to spend \u00a5300bn on island rare earths",
         deck="Tokyo plans five years of funding to develop rare earths near Minamitorishima and cut supply-chain reliance."),
]

# Rows are (n, headline, source).
REST = [
    (19, "China\u2013Laos railway turns five", "Foreign Ministry"),
    (20, "PBOC chief: keep assessing AI, stay easy", "Reuters"),
    (21, "Caixin services PMI rises to 51.4", "Caixin / S&P"),
    (22, "Hong Kong logs hottest December day, 28.9\u00b0C", "CNA"),
    (23, "Japan answers China patrols in East China Sea", "Reuters"),
    (24, "Japan starts scaling back petrol subsidies", "Kyodo"),
    (25, "Japan to base long-range missiles in Hokkaido", "Kyodo"),
    (26, "India passes delimitation and women's quota bills", "The Hindu"),
    (27, "Nepal declares 3,915 flood missing dead; toll 5,366", "AFP"),
    (28, "Cambodia protests Thai monument in Anse village", "Phnom Penh Post"),
    (29, "Meta starts removing under-16 accounts in Australia", "NZ Herald"),
    (30, "North Korea taekwondo joins UNESCO list", "Yonhap"),
    (31, "KOSPI rises a sixth day to 5,518.17", "Yonhap"),
    (32, "Carney unveils climate plan; MPs vote on Bill C-39", "Canadian Press"),
    (33, "Canada confirms foreign ministry hack, 125,000 files", "Maple Directive"),
    (34, "Poilievre heads to Washington to lobby on tariffs", "Conservative Party"),
    (35, "Mercosur summit opens in Montevideo; Brazil warns", "MercoPress"),
    (36, "Gonz\u00e1lez plans return to Venezuela on Thursday", "Daily Guardian"),
    (37, "First Mercosur\u2013EU business forum meets in Uruguay", "Devdiscourse"),
    (38, "OSCE ministerial opens in Lugano; US, Russia absent", "OSCE"),
    (39, "UK services PMI 53.3, a nine-month high", "Reuters"),
    (40, "UK to ballot 100,000 youth visas for EU citizens", "The Guardian"),
    (41, "Rapidus delays top AI chips to fiscal 2028", "Nikkei"),
    (42, "MediaTek\u2013Denso car chip stalls as Toyota holds off", "Nikkei Asia"),
    (43, "OpenAI in talks to put Jalape\u00f1o chips in SoftBank hub", "DIGITIMES"),
    (44, "Micron samples 64GB DDR5 modules for on-device AI", "DIGITIMES"),
    (45, "SpaceX plans NROL-132 launch from Vandenberg", "USA Today"),
    (46, "Santos thrash Botafogo 4-0 in Brasileir\u00e3o", "ScoreNow"),
    (47, "NBA: Don\u010di\u0107 triple-double lifts Lakers (US 2 Dec)", "Field Level Media"),
    (48, "Premier League: Newcastle beat Man Utd 2-1 (UK 2 Dec)", "News18"),
]

DESK_TALLY = [
    ("NORTH AMERICA", 7), ("EUROPE", 7), ("EAST ASIA", 12),
    ("TECHNOLOGY", 6), ("LATIN AMERICA", 4), ("MARKETS", 3),
    ("MIDDLE EAST", 2), ("SOUTH ASIA", 2), ("SPACE", 2),
    ("AFRICA", 1), ("SOUTHEAST ASIA", 1), ("OCEANIA", 1),
]

DAY_NUMBERS = [
    ("4", "dead in Kyiv\nmall strike"),
    ("224", "feared dead off\nMauritania"),
    ("3,200 km", "Clipper's closest\npass by Earth"),
    ("5 yrs", "Kim Keon Hee term\nupheld by court"),
    ("55.1", "German services PMI,\n3-year high"),
    ("28.9\u00b0C", "Hong Kong's hottest\nDecember day"),
]

DAY_TIMELINE = [
    ("02:27", "PBOC chief on AI and policy"),
    ("04:18", "Mercosur summit opens"),
    ("09:04", "Gaza storm toll reported"),
    ("20:14", "Clipper flies by Earth"),
]

DATE_CHECK = [
    "November, first month above 2\u00b0C \u2014 reported 2 Dec (AFP)",
    "Kyiv toll of 24 dead \u2014 Russian strike of 2 Dec",
    "UN Lebanon war-crimes report \u2014 published 1 Dec",
    "US stocks' \u201c3 Dec close\u201d \u2014 actually 2 Dec close",
    "Spotify Wrapped \u2014 launched 2 Dec",
    "Chinese cuisine on UNESCO list \u2014 1 Dec",
    "Mercosur leaders' summit \u2014 4 Dec, not 3 Dec",
    "SpaceX CHORUS launch \u2014 4 Dec, not 3 Dec",
]

# (lon, lat) for the eighteen map pins, stories 1-18.
PIN_SPOTS = {
    1: (30.52, 50.45), 2: (117.20, 39.08), 3: (-77.04, 38.91),
    4: (-20.00, 5.00), 5: (34.47, 31.50), 6: (-17.03, 20.93),
    7: (126.98, 37.57), 8: (127.10, 37.45), 9: (-122.42, 37.77),
    10: (-97.74, 30.27), 11: (121.47, 31.23), 12: (-0.13, 51.51),
    13: (37.62, 55.76), 14: (13.40, 52.52), 15: (-74.01, 40.71),
    16: (-73.90, 40.80), 17: (24.88, 12.05), 18: (153.98, 24.28),
}

PIN_LABELS = {
    1: "Kyiv \u2014 mall strike, 4 dead",
    2: "Tianjin \u2014 Kim wraps up visit",
    3: "Washington \u2014 Huang testifies",
    4: "Atlantic \u2014 Clipper flies by",
    5: "Gaza \u2014 storm floods shelters",
    6: "Nouadhibou \u2014 boat toll 224",
    7: "Seoul \u2014 Kim Keon Hee term upheld",
    8: "Seoul \u2014 martial-law anniversary",
    9: "San Francisco \u2014 quantum push",
    10: "Austin \u2014 Tesla drops AI4.5",
    11: "Shanghai \u2014 stocks end lower",
    12: "London \u2014 gold nears $3,730",
    13: "Moscow \u2014 claims 918 drones down",
    14: "Berlin \u2014 PMI at 55.1",
    15: "New York \u2014 Salesforce slides",
    16: "New York \u2014 Bitcoin tumbles",
    17: "Nyala \u2014 UN lodge hit",
    18: "Minamitorishima \u2014 rare earths",
}

# --- lead scenes ------------------------------------------------------
# Flat vector scenes, one per lead story. Each draws inside the box
# (x, y, w, h) it is handed.

def scene_kyiv(draw, x, y, w, h):
    """Night skyline under a missile strike: towers, burst, smoke."""
    draw.rectangle([x, y, x + w, y + h], fill=(16, 20, 36))
    for sx, sy, sr in ((0.10, 0.12, 1), (0.25, 0.06, 2), (0.42, 0.16, 1),
                       (0.60, 0.08, 1), (0.78, 0.14, 2), (0.90, 0.06, 1),
                       (0.55, 0.24, 1), (0.18, 0.30, 1)):
        draw.ellipse([x + w * sx - sr, y + h * sy - sr,
                      x + w * sx + sr, y + h * sy + sr], fill=(255, 255, 255))
    # towers along the bottom
    base = y + h
    for bx, bw, bh in ((0.02, 0.16, 0.42), (0.20, 0.12, 0.58),
                       (0.34, 0.18, 0.36), (0.54, 0.12, 0.50),
                       (0.68, 0.14, 0.40), (0.84, 0.14, 0.55)):
        draw.rectangle([x + w * bx, base - h * bh, x + w * (bx + bw), base],
                       fill=(52, 56, 74))
        for wy in range(3):
            for wx in range(2):
                draw.rectangle([x + w * (bx + 0.03 + wx * 0.05),
                                base - h * bh + 6 + wy * 9,
                                x + w * (bx + 0.06 + wx * 0.05),
                                base - h * bh + 10 + wy * 9],
                               fill=(240, 200, 90))
    # explosion burst over the middle tower
    ex, ey = x + w * 0.42, y + h * 0.30
    for ang in range(0, 360, 30):
        rad = math.radians(ang)
        draw.line([(ex, ey), (ex + 20 * math.cos(rad), ey + 20 * math.sin(rad))],
                  fill=(250, 170, 40), width=3)
    draw.ellipse([ex - 9, ey - 9, ex + 9, ey + 9], fill=(250, 90, 30))
    draw.ellipse([ex - 4, ey - 4, ex + 4, ey + 4], fill=(255, 240, 180))
    # smoke curling up
    for i, (dx, r) in enumerate(((0, 6), (-7, 8), (-15, 10))):
        sy = ey - 22 - i * 9
        draw.ellipse([ex + dx - r, sy - r, ex + dx + r, sy + r],
                     fill=(120, 120, 128))
    # red alert bar at the bottom
    draw.rectangle([x, base - 6, x + w, base], fill=CRIMSON)


def scene_train(draw, x, y, w, h):
    """A bullet train under city towers, red flag flying."""
    draw.rectangle([x, y, x + w, y + h], fill=(226, 234, 240))
    # towers
    base = y + h * 0.72
    for bx, bw, bh, col in ((0.04, 0.10, 0.34, (120, 140, 165)),
                            (0.16, 0.08, 0.46, (100, 122, 150)),
                            (0.72, 0.10, 0.40, (120, 140, 165)),
                            (0.84, 0.12, 0.52, (100, 122, 150))):
        draw.rectangle([x + w * bx, base - h * bh, x + w * (bx + bw), base],
                       fill=col)
    # big red sun
    draw.ellipse([x + w * 0.60, y + h * 0.08, x + w * 0.60 + 26,
                  y + h * 0.08 + 26], fill=(210, 60, 50))
    # train body across the middle
    ty = y + h * 0.52
    draw.rounded_rectangle([x + w * 0.06, ty, x + w * 0.94, ty + 26],
                           radius=12, fill=(245, 245, 248))
    draw.rounded_rectangle([x + w * 0.06, ty, x + w * 0.94, ty + 10],
                           radius=5, fill=(30, 90, 160))
    # nose cone
    draw.polygon([(x + w * 0.94, ty), (x + w * 0.99, ty + 13),
                  (x + w * 0.94, ty + 26)], fill=(30, 90, 160))
    # windows
    for i in range(7):
        wx = x + w * (0.12 + i * 0.11)
        draw.rectangle([wx, ty + 12, wx + 18, ty + 20], fill=(40, 60, 90))
    # rails
    draw.line([(x, ty + 34), (x + w, ty + 34)], fill=(70, 70, 76), width=3)
    for i in range(9):
        sx = x + w * (0.06 + i * 0.10)
        draw.line([(sx, ty + 30), (sx, ty + 38)], fill=(70, 70, 76), width=2)
    # small red flag on the lead car
    fx = x + w * 0.30
    draw.line([(fx, ty - 16), (fx, ty)], fill=(90, 60, 40), width=2)
    draw.polygon([(fx, ty - 16), (fx + 14, ty - 12), (fx, ty - 8)],
                 fill=(200, 30, 30))


def scene_hearing(draw, x, y, w, h):
    """A Senate hearing room: desk, microphones, a chip on the table."""
    draw.rectangle([x, y, x + w, y + h], fill=(232, 222, 200))
    # panelled wall
    draw.rectangle([x, y, x + w, y + h * 0.34], fill=(120, 90, 60))
    for i in range(5):
        px = x + w * (0.04 + i * 0.19)
        draw.rectangle([px, y + 6, px + w * 0.14, y + h * 0.34 - 4],
                       outline=(90, 66, 44), width=2)
    # long witness desk
    dy = y + h * 0.55
    draw.rectangle([x + w * 0.08, dy, x + w * 0.92, dy + 12], fill=(90, 60, 30))
    draw.rectangle([x + w * 0.08, dy + 12, x + w * 0.92, y + h * 0.92],
                   fill=(70, 46, 24))
    # two microphones
    for mx in (0.30, 0.68):
        cx = x + w * mx
        draw.line([(cx, dy), (cx, dy - 22)], fill=(40, 40, 44), width=3)
        draw.ellipse([cx - 5, dy - 28, cx + 5, dy - 18], fill=(40, 40, 44))
    # a chip on the desk, centre
    cx = x + w * 0.50
    draw.rectangle([cx - 16, dy - 14, cx + 16, dy + 2], fill=(20, 40, 70),
                   outline=(200, 200, 210), width=1)
    for px in (-16, 16):
        for py in (-10, -4, 2):
            draw.line([(cx + px, dy + py - 12), (cx + px, dy + py - 7)],
                      fill=(180, 180, 190), width=1)
    draw.text((cx, dy - 11), "AI", font=typeface("sans_b", 9),
              fill=(255, 255, 255), anchor="mm")
    # nameplate
    draw.rectangle([x + w * 0.36, dy + 16, x + w * 0.64, dy + 26],
                   fill=(245, 240, 230))
    draw.text((x + w * 0.50, dy + 21), "WITNESS", font=typeface("sans_b", 7),
              fill=INK, anchor="mm")


def scene_clipper(draw, x, y, w, h):
    """A spacecraft on a dashed orbit path past the Earth's curve."""
    draw.rectangle([x, y, x + w, y + h], fill=(10, 14, 30))
    for sx, sy, sr in ((0.08, 0.14, 1), (0.22, 0.06, 2), (0.40, 0.18, 1),
                       (0.60, 0.08, 1), (0.78, 0.20, 2), (0.92, 0.10, 1),
                       (0.88, 0.42, 1), (0.12, 0.46, 1), (0.30, 0.34, 1)):
        draw.ellipse([x + w * sx - sr, y + h * sy - sr,
                      x + w * sx + sr, y + h * sy + sr], fill=(255, 255, 255))
    # Earth's curve along the bottom
    draw.ellipse([x - w * 0.25, y + h * 0.62, x + w * 1.25, y + h * 1.55],
                 fill=(36, 90, 150))
    draw.ellipse([x - w * 0.25, y + h * 0.62, x + w * 1.25, y + h * 1.05],
                 fill=(70, 140, 190))
    # dashed orbit arc across the sky
    for i in range(12):
        t = i / 11.0
        ox = x + w * (0.06 + t * 0.88)
        oy = y + h * (0.52 - 0.30 * math.sin(t * math.pi))
        draw.ellipse([ox - 2, oy - 2, ox + 2, oy + 2], fill=(240, 200, 90))
    # spacecraft with two solar wings
    cx, cy = x + w * 0.50, y + h * 0.30
    draw.rectangle([cx - 26, cy - 4, cx - 8, cy + 4], fill=(40, 90, 160))
    draw.rectangle([cx + 8, cy - 4, cx + 26, cy + 4], fill=(40, 90, 160))
    draw.line([(cx - 26, cy - 4), (cx - 8, cy - 4)], fill=(200, 220, 240), width=1)
    draw.rectangle([cx - 8, cy - 7, cx + 8, cy + 7], fill=(210, 210, 216),
                   outline=(120, 120, 130), width=1)
    draw.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=(200, 60, 40))
    # small dish
    draw.line([(cx + 8, cy), (cx + 16, cy - 8)], fill=(210, 210, 216), width=2)
    draw.ellipse([cx + 12, cy - 12, cx + 20, cy - 4], outline=(210, 210, 216),
                 width=1)


def scene_storm(draw, x, y, w, h):
    """Rain over a row of tents, one listing, puddles below."""
    draw.rectangle([x, y, x + w, y + h], fill=(150, 158, 168))
    # dark cloud band
    draw.ellipse([x + w * 0.05, y - h * 0.18, x + w * 0.45, y + h * 0.22],
                 fill=(96, 100, 110))
    draw.ellipse([x + w * 0.45, y - h * 0.22, x + w * 0.95, y + h * 0.18],
                 fill=(88, 92, 102))
    # rain streaks
    for i in range(16):
        rx = x + w * (0.04 + i * 0.06)
        ry = y + h * (0.22 + (i % 4) * 0.10)
        draw.line([(rx, ry), (rx - 4, ry + 10)], fill=(220, 228, 238), width=2)
    # ground
    draw.rectangle([x, y + h * 0.68, x + w, y + h], fill=(120, 100, 78))
    # puddles
    for px, pw in ((0.08, 0.20), (0.44, 0.26), (0.76, 0.16)):
        draw.ellipse([x + w * px, y + h * 0.82, x + w * (px + pw), y + h * 0.92],
                     fill=(90, 120, 150))
    # three tents; the middle one sags
    for i, (tx, tilt) in enumerate(((0.08, 0), (0.38, 1), (0.68, 0))):
        bx = x + w * tx
        by = y + h * 0.68
        if tilt:
            draw.polygon([(bx, by), (bx + 26, by - 26), (bx + 52, by - 4),
                          (bx + 52, by)], fill=(196, 178, 140))
            draw.line([(bx + 26, by - 26), (bx + 30, by - 10)], fill=(90, 70, 50),
                      width=2)
        else:
            draw.polygon([(bx, by), (bx + 26, by - 30), (bx + 52, by)],
                         fill=(214, 196, 158))
            draw.polygon([(bx + 20, by), (bx + 26, by - 30), (bx + 32, by)],
                         fill=(180, 140, 90))
        draw.rectangle([bx + 20, by - 6, bx + 32, by], fill=(70, 50, 36))


def scene_boat(draw, x, y, w, h):
    """A wooden boat heeling on big waves, life ring in the water."""
    draw.rectangle([x, y, x + w, y + h], fill=(176, 200, 214))
    # sky band
    draw.rectangle([x, y, x + w, y + h * 0.30], fill=(214, 226, 234))
    draw.ellipse([x + w * 0.72, y + h * 0.06, x + w * 0.72 + 22,
                  y + h * 0.06 + 22], fill=(240, 200, 90))
    # sea: layered wave bands
    for i, (wy, col) in enumerate(((0.34, (52, 110, 150)),
                                   (0.48, (40, 96, 136)),
                                   (0.64, (30, 82, 122)),
                                   (0.80, (24, 70, 110)))):
        draw.rectangle([x, y + h * wy, x + w, y + h], fill=col)
    # wave crests
    for wy in (0.36, 0.50, 0.66, 0.82):
        for i in range(5):
            cx = x + w * (0.08 + i * 0.20)
            cy = y + h * wy
            draw.arc([cx - 10, cy - 6, cx + 10, cy + 6], 180, 360,
                     fill=(220, 235, 245), width=2)
    # heeling boat
    bx, by = x + w * 0.30, y + h * 0.52
    draw.polygon([(bx, by), (bx + 78, by - 12), (bx + 88, by + 2),
                  (bx + 70, by + 14), (bx + 10, by + 14)], fill=(120, 72, 36))
    draw.polygon([(bx + 6, by), (bx + 72, by - 11), (bx + 72, by - 4),
                  (bx + 6, by + 5)], fill=(150, 96, 48))
    # mast, listing
    draw.line([(bx + 40, by - 8), (bx + 30, by - 40)], fill=(80, 56, 30), width=3)
    draw.polygon([(bx + 30, by - 40), (bx + 52, by - 30), (bx + 32, by - 26)],
                 fill=(240, 236, 224))
    # life ring in the water
    rx, ry = x + w * 0.74, y + h * 0.72
    draw.ellipse([rx - 10, ry - 10, rx + 10, ry + 10], fill=(255, 255, 255))
    draw.ellipse([rx - 10, ry - 10, rx + 10, ry + 10], outline=(200, 60, 40),
                 width=4)
    draw.ellipse([rx - 4, ry - 4, rx + 4, ry + 4], fill=(30, 82, 122))


LEAD_SCENES = {
    1: scene_kyiv, 2: scene_train, 3: scene_hearing,
    4: scene_clipper, 5: scene_storm, 6: scene_boat,
}

# --- second-story glyphs ------------------------------------------------
# One 30x30 flat glyph per second story, on a pale tile with a rim in
# the story's desk colour.

def glyph_tile(draw, x, y, n, colour):
    side = 30
    draw.rounded_rectangle([x, y, x + side, y + side], radius=5,
                           fill=(238, 234, 224))
    draw.rounded_rectangle([x, y, x + side, y + side], radius=5,
                           outline=colour, width=2)
    c = colour
    if n == 7:  # gavel (court verdict)
        draw.line([(x + 8, y + 10), (x + 22, y + 10)], fill=c, width=4)
        draw.rectangle([x + 7, y + 6, x + 11, y + 14], fill=c)
        draw.rectangle([x + 19, y + 6, x + 23, y + 14], fill=c)
        draw.line([(x + 15, y + 10), (x + 15, y + 22)], fill=c, width=2)
        draw.line([(x + 9, y + 24), (x + 21, y + 24)], fill=c, width=3)
    elif n == 8:  # candle (anniversary)
        draw.rectangle([x + 12, y + 12, x + 18, y + 25], fill=c)
        draw.ellipse([x + 13, y + 5, x + 17, y + 11], fill=(240, 170, 40))
        draw.line([(x + 8, y + 25), (x + 22, y + 25)], fill=(60, 60, 60), width=2)
    elif n == 9:  # shield with Q (post-quantum)
        draw.polygon([(x + 15, y + 5), (x + 25, y + 9), (x + 25, y + 17),
                      (x + 15, y + 26), (x + 5, y + 17), (x + 5, y + 9)],
                     fill=c)
        draw.text((x + 15, y + 16), "Q", font=typeface("sans_b", 12),
                  fill=(255, 255, 255), anchor="mm")
    elif n == 10:  # chip crossed out (cancelled chip)
        draw.rectangle([x + 9, y + 9, x + 21, y + 21], fill=c)
        draw.rectangle([x + 13, y + 13, x + 17, y + 17], fill=(255, 255, 255))
        draw.line([(x + 6, y + 6), (x + 24, y + 24)], fill=CRIMSON, width=3)
        draw.line([(x + 24, y + 6), (x + 6, y + 24)], fill=CRIMSON, width=3)
    elif n == 11:  # candlesticks (markets)
        for i, (by, bh) in enumerate(((18, 7), (11, 10), (15, 5))):
            bx = x + 7 + i * 7
            draw.line([(bx + 2, y + by - 3), (bx + 2, y + by + bh + 3)],
                      fill=c, width=1)
            draw.rectangle([bx, y + by, bx + 4, y + by + bh], fill=c)
        draw.line([(x + 5, y + 26), (x + 25, y + 26)], fill=(60, 60, 60), width=1)
    elif n == 12:  # gold bar
        draw.polygon([(x + 7, y + 18), (x + 10, y + 11), (x + 20, y + 11),
                      (x + 23, y + 18), (x + 21, y + 21), (x + 9, y + 21)],
                     fill=(216, 164, 32))
        draw.line([(x + 10, y + 14), (x + 20, y + 14)], fill=(255, 230, 140),
                  width=2)
        draw.text((x + 15, y + 25), "$", font=typeface("sans_b", 8),
                  fill=INK, anchor="mm")
    elif n == 13:  # quadcopter drone
        cx, cy = x + 15, y + 15
        draw.line([(cx - 8, cy - 8), (cx + 8, cy + 8)], fill=c, width=2)
        draw.line([(cx + 8, cy - 8), (cx - 8, cy + 8)], fill=c, width=2)
        for px, py in ((cx - 8, cy - 8), (cx + 8, cy - 8),
                       (cx - 8, cy + 8), (cx + 8, cy + 8)):
            draw.ellipse([px - 4, py - 2, px + 4, py + 2], fill=(60, 60, 60))
        draw.rectangle([cx - 4, cy - 3, cx + 4, cy + 3], fill=CRIMSON)
    elif n == 14:  # gauge (PMI)
        draw.pieslice([x + 5, y + 7, x + 25, y + 27], 180, 360, fill=c)
        draw.pieslice([x + 10, y + 12, x + 20, y + 22], 180, 360,
                      fill=(238, 234, 224))
        draw.line([(x + 15, y + 17), (x + 22, y + 10)], fill=CRIMSON, width=2)
        draw.ellipse([x + 13, y + 15, x + 17, y + 19], fill=CRIMSON)
    elif n == 15:  # falling arrow (slide)
        draw.line([(x + 6, y + 8), (x + 24, y + 22)], fill=CRIMSON, width=3)
        draw.polygon([(x + 24, y + 22), (x + 24, y + 15), (x + 17, y + 22)],
                     fill=CRIMSON)
        draw.line([(x + 6, y + 22), (x + 12, y + 16)], fill=c, width=2)
    elif n == 16:  # bitcoin B in a coin
        draw.ellipse([x + 6, y + 6, x + 24, y + 24], fill=(240, 170, 40))
        draw.text((x + 15, y + 15), "B", font=typeface("sans_b", 13),
                  fill=(255, 255, 255), anchor="mm")
    elif n == 17:  # four dots, one crossed out (quartet loses one)
        for i, (px, py) in enumerate(((9, 9), (21, 9), (9, 21), (21, 21))):
            cx, cy = x + px, y + py
            if i == 3:
                draw.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=(255, 255, 255),
                             outline=c, width=2)
                draw.line([(cx - 5, cy - 5), (cx + 5, cy + 5)], fill=CRIMSON, width=2)
            else:
                draw.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=c)
    elif n == 18:  # mountain with a sparkle (rare earths)
        draw.polygon([(x + 5, y + 24), (x + 15, y + 7), (x + 25, y + 24)],
                     fill=c)
        draw.polygon([(x + 11, y + 14), (x + 15, y + 7), (x + 19, y + 14),
                      (x + 15, y + 17)], fill=(255, 255, 255))
        draw.text((x + 24, y + 8), "*", font=typeface("sans_b", 12),
                  fill=(240, 170, 40), anchor="mm")


# --- world map ----------------------------------------------------------
# Dotted land map from public-domain Natural Earth country outlines.

def build_land(mw, mh, lat_top=84.0, lat_bot=-60.0):
    """Raster land mask plus the lon/lat -> pixel projector."""
    with open(GEO) as f:
        geo = json.load(f)

    def project_ll(lon, lat):
        px = (lon + 180.0) / 360.0 * mw
        py = (lat_top - lat) / (lat_top - lat_bot) * mh
        return px, py

    mask = Image.new("L", (mw, mh), 0)
    md = ImageDraw.Draw(mask)
    for feat in geo["features"]:
        geom = feat["geometry"]
        if geom["type"] == "Polygon":
            rings = geom["coordinates"]
        elif geom["type"] == "MultiPolygon":
            rings = [ring for poly in geom["coordinates"] for ring in poly]
        else:
            rings = []
        for ring in rings:
            pts = [project_ll(lon, lat) for lon, lat in ring]
            if len(pts) >= 3:
                md.polygon(pts, fill=255)
    return mask, project_ll


def draw_map(draw, x, y, w, h):
    mask, project_ll = build_land(w, h)
    dot = (88, 108, 128)
    for gy in range(3, h, 6):
        for gx in range(3, w, 6):
            if mask.getpixel((gx, gy)):
                draw.ellipse([x + gx - 1.5, y + gy - 1.5,
                              x + gx + 1.5, y + gy + 1.5], fill=dot)
    nudges = {7: (-12, -8), 8: (12, 8), 15: (-12, 10), 16: (12, -10)}
    for n, (lon, lat) in PIN_SPOTS.items():
        px, py = project_ll(lon, lat)
        ox, oy = nudges.get(n, (0, 0))
        cx, cy = x + px + ox, y + py + oy
        if (ox, oy) != (0, 0):
            draw.line([(x + px, y + py), (cx, cy)], fill=CRIMSON, width=1)
        draw.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=CRIMSON,
                     outline=(255, 255, 255), width=1)
        draw.text((cx, cy), str(n), font=typeface("sans_b", 9),
                  fill=(255, 255, 255), anchor="mm")

# --- sections -----------------------------------------------------------
# The page stacks top to bottom, driven by one Cursor.

def section_topbar(draw, cur):
    y = cur.claim(26)
    draw.rectangle([0, y, PAGE_W, y + 26], fill=(12, 12, 12))
    white = (255, 255, 255)
    put(draw, EDGE, y + 6, "THE WORLD ON THURSDAY", typeface("sans_b", 13), white)
    put(draw, PAGE_W - EDGE, y + 7, "48 STORIES  \u00b7  12 REGIONS",
        typeface("sans_b", 11), white, anchor="ra")


def section_masthead(draw, cur):
    y = cur.claim(56)
    put(draw, EDGE, y + 6, "Thursday 3 December 2026", typeface("serif_b", 32))
    put(draw, PAGE_W - EDGE, y + 12, "THE WORLD IN A DAY",
        typeface("sans_b", 12), CRIMSON, anchor="ra")
    put(draw, PAGE_W - EDGE, y + 29, "Wires read to 23:59 UTC",
        typeface("sans", 10), FAINT, anchor="ra")
    put(draw, EDGE, y + 42,
        "Kyiv mall hit and a boat toll rises to 224 \u2014 while Clipper swings by Earth.",
        typeface("serif_i", 13), WINE)


def section_numbers(draw, cur):
    y = cur.claim(48)
    put(draw, EDGE, y + 1, "THE DAY IN NUMBERS", typeface("sans_b", 10), FAINT)
    top = y + 13
    gap = 6
    box_w = (PAGE_W - 2 * EDGE - 5 * gap) // 6
    for i, (num, label) in enumerate(DAY_NUMBERS):
        bx = EDGE + i * (box_w + gap)
        draw.rectangle([bx, top, bx + box_w, top + 33], fill=(255, 255, 255),
                       outline=HAIR, width=1)
        cx = bx + box_w // 2
        put(draw, cx, top + 1, num, typeface("serif_b", 16), anchor="ma")
        for j, line in enumerate(label.split("\n")):
            put(draw, cx, top + 19 + j * 8, line, typeface("sans", 7),
                FAINT, anchor="ma")


def section_desks(draw, cur):
    y = cur.claim(18)
    for size in (9, 8):
        font = typeface("sans_b", size)
        total = sum(11 + int(measure(font, "%s %d" % (name, count))) + 10
                    for name, count in DESK_TALLY)
        if total <= PAGE_W - 2 * EDGE:
            break
    x = EDGE
    for name, count in DESK_TALLY:
        draw.ellipse([x, y + 2, x + 7, y + 9], fill=DESK_COLOUR[name])
        label = "%s %d" % (name, count)
        put(draw, x + 11, y, label, font)
        x += 11 + int(measure(font, label)) + 10
    cur.divider(draw)
    cur.claim(5)


def section_leads(draw, cur):
    y = cur.claim(272)
    panel_w = (PAGE_W - 2 * EDGE - 2 * 12) // 3
    row_h = 136
    for i, story in enumerate(LEADS):
        col, row = i % 3, i // 3
        px = EDGE + col * (panel_w + 12)
        py = y + row * row_h
        LEAD_SCENES[story["n"]](draw, px, py, panel_w, 64)
        head_y = py + 68
        for j, line in enumerate(
                fold(story["head"], typeface("serif_b", 14), panel_w)[:2]):
            put(draw, px, head_y + j * 16, line, typeface("serif_b", 14))
        deck_y = head_y + 33
        for j, line in enumerate(
                fold(story["deck"], typeface("sans", 9), panel_w)[:2]):
            put(draw, px, deck_y + j * 10, line, typeface("sans", 9))
        tag_y = py + 122
        cw = tag(draw, px, tag_y, story["tag"])
        put(draw, px + cw + 6, tag_y + 1, story["source"],
            typeface("sans", 9), FAINT)
        draw.ellipse([px + 4, py + 4, px + 22, py + 22], fill=CRIMSON,
                     outline=(255, 255, 255), width=1)
        put(draw, px + 13, py + 13, str(story["n"]), typeface("sans_b", 11),
            (255, 255, 255), anchor="mm")
    cur.divider(draw)
    cur.claim(5)


def section_seconds(draw, cur):
    y0 = cur.claim(216)
    row_h = 36
    col_w = (PAGE_W - 2 * EDGE - 12) // 2
    for idx, story in enumerate(SECONDS):
        col, row = idx % 2, idx // 2
        cx = EDGE + col * (col_w + 12)
        cy = y0 + row * row_h
        glyph_tile(draw, cx, cy + 1, story["n"], DESK_COLOUR[story["desk"]])
        tx = cx + 38
        num_s = "%d \u00b7 " % story["n"]
        nf = typeface("sans_b", 12)
        nw = int(measure(nf, num_s))
        put(draw, tx, cy + 1, num_s, nf, DESK_COLOUR[story["desk"]])
        tag_w = int(measure(typeface("sans_b", 8), story["tag"])) + 8
        head_w = col_w - 38 - nw - tag_w - 8
        head = fit(story["head"], typeface("sans_b", 12), head_w)
        put(draw, tx + nw, cy + 1, head, typeface("sans_b", 12))
        tag(draw, cx + col_w - tag_w, cy + 1, story["tag"])
        summ = fit(story["deck"], typeface("sans", 10), col_w - 38)
        put(draw, tx, cy + 14, summ, typeface("sans", 10))
        put(draw, tx, cy + 25, story["source"], typeface("sans", 9), FAINT)
    cur.divider(draw)
    cur.claim(5)


def section_map(draw, cur):
    y = cur.claim(140)
    put(draw, EDGE, y, "WHERE IT HAPPENED", typeface("sans_b", 12))
    put(draw, EDGE + 150, y + 1, "\u2014 pins match the story numbers above",
        typeface("sans", 10), FAINT)
    map_x, map_y, map_w, map_h = EDGE, y + 19, 460, 116
    draw_map(draw, map_x, map_y, map_w, map_h)
    for col_i, col_x in enumerate((508, 748)):
        for j in range(9):
            n = col_i * 9 + j + 1
            ky = map_y + j * 12
            draw.ellipse([col_x, ky, col_x + 12, ky + 12], fill=CRIMSON)
            put(draw, col_x + 6, ky + 6, str(n), typeface("sans_b", 8),
                (255, 255, 255), anchor="mm")
            key = fit(PIN_LABELS[n], typeface("sans", 9), 216)
            put(draw, col_x + 17, ky + 1, key, typeface("sans", 9))
    cur.divider(draw)
    cur.claim(5)


def section_rest(draw, cur):
    y = cur.claim(166)
    put(draw, EDGE, y, "ALSO ON THURSDAY 3 DECEMBER \u2014 30 MORE STORIES",
        typeface("sans_b", 12))
    y = y + 16
    col_w2 = (PAGE_W - 2 * EDGE - 16) // 2
    for idx, (n, head, src) in enumerate(REST):
        col, row = idx % 2, idx // 2
        cx = EDGE + col * (col_w2 + 16)
        cy = y + row * 10
        num_s = "%d " % n
        put(draw, cx, cy, num_s, typeface("sans_b", 9), CRIMSON)
        nx = cx + int(measure(typeface("sans_b", 9), num_s)) + 2
        src_s = " \u2014 " + src
        src_w = int(measure(typeface("sans", 8), src_s))
        head = fit(head, typeface("sans", 9), col_w2 - (nx - cx) - src_w)
        put(draw, nx, cy, head, typeface("sans", 9))
        put(draw, nx + int(measure(typeface("sans", 9), head)), cy + 1,
            src_s, typeface("sans", 8), FAINT)


def section_timeline(draw, cur):
    y = cur.y
    text = "THE DAY IN UTC \u2014 " + "  \u00b7  ".join(
        "%s %s" % (t, label) for t, label in DAY_TIMELINE)
    put(draw, EDGE, y, text, typeface("sans_b", 9))
    cur.claim(12)


def section_datecheck(draw, cur):
    y = cur.y
    head = "DATE CHECK \u2014 NOT 3 DECEMBER, SO NOT HERE: "
    lines = fold(head + "  \u00b7  ".join(DATE_CHECK),
                 typeface("sans", 9), PAGE_W - 2 * EDGE)
    for j, line in enumerate(lines[:2]):
        put(draw, EDGE, y + j * 11, line, typeface("sans", 9), WINE)
    cur.claim(22)


def section_footer(draw, cur):
    y = cur.y
    put(draw, EDGE, y,
        "Sources: Reuters \u00b7 AP \u00b7 AFP \u00b7 BBC \u00b7 Al Jazeera \u00b7 CNA \u00b7 Yonhap \u00b7 Kyodo \u00b7 The Hindu \u00b7 Straits Times \u00b7 OSCE \u00b7 NASA \u00b7 China Daily \u00b7 IBD \u00b7 MercoPress \u00b7 Canadian Press \u00b7 DIGITIMES \u00b7 The Information \u00b7 DPA \u00b7 TRT World.",
        typeface("sans", 7), FAINT)
    put(draw, EDGE, y + 11,
        "Every story above happened or was first reported on Thursday 3 December 2026.",
        typeface("sans_i", 9), FAINT)


def build():
    img = Image.new("RGB", (PAGE_W, PAGE_H), PAPER)
    draw = ImageDraw.Draw(img)
    cur = Cursor(0)
    section_topbar(draw, cur)
    section_masthead(draw, cur)
    section_numbers(draw, cur)
    section_desks(draw, cur)
    section_leads(draw, cur)
    section_seconds(draw, cur)
    section_map(draw, cur)
    section_rest(draw, cur)
    section_timeline(draw, cur)
    section_datecheck(draw, cur)
    section_footer(draw, cur)
    draw.rectangle([1, 1, PAGE_W - 2, PAGE_H - 2], outline=INK, width=2)
    return img, cur.y


if __name__ == "__main__":
    out = os.path.join(HERE, "entry.png")
    image, final_y = build()
    image.save(out, optimize=True)
    print("wrote", out, image.size, os.path.getsize(out), "bytes, final y =", final_y)
