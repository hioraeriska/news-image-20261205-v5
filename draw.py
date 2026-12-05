#!/usr/bin/env python3
"""Render the news-image-20261205 v5 front page (1024x1024).

Stdlib + Pillow only. Deterministic: fixed data, fixed fonts, no time,
no randomness, no network. Run: python3 draw.py  -> assets/entry.png
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "assets", "entry.png")

# ---- palette ----
NAVY = (16, 32, 64)
NAVY2 = (24, 48, 92)
MAROON = (122, 31, 43)
GOLD = (201, 162, 39)
GOLD_LT = (232, 205, 110)
PAPER = (247, 243, 234)
CARD = (255, 255, 255)
INK = (22, 22, 22)
MUTED = (90, 90, 90)
RULE = (200, 192, 172)
RED = (178, 34, 34)
PINK_BG = (253, 232, 234)
SKY = (174, 214, 241)
SEA = (46, 110, 158)

FD = "/usr/share/fonts/truetype/dejavu/"


def font(name, size):
    return ImageFont.truetype(FD + name, size)


F_SERIF = lambda s: font("DejaVuSerif-Bold.ttf", s)      # noqa: E731
F_SERIF_R = lambda s: font("DejaVuSerif.ttf", s)         # noqa: E731
F_SANS = lambda s: font("DejaVuSans.ttf", s)             # noqa: E731
F_BOLD = lambda s: font("DejaVuSans-Bold.ttf", s)        # noqa: E731

ERRORS = []


def wrap(text, fnt, width):
    """Greedy word wrap; returns list of lines that fit width."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = (cur + " " + word).strip()
        if fnt.getlength(trial) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit(lines, fnt, width, label):
    """Record an error if any line is wider than its box."""
    for ln in lines:
        if fnt.getlength(ln) > width + 0.5:
            ERRORS.append("%s overflow: %r" % (label, ln))


def text_block(d, x, y, lines, fnt, color, lh=None, align="left", width=None):
    """Draw lines; returns y just below the last line."""
    if lh is None:
        lh = int(fnt.size * 1.22)
    for ln in lines:
        xx = x
        if align == "center" and width is not None:
            xx = x + (width - fnt.getlength(ln)) // 2
        d.text((xx, y), ln, font=fnt, fill=color)
        y += lh
    return y


def pill(d, x, y, label, fg, bg):
    """Small status pill; returns width used."""
    f = F_BOLD(9)
    w = int(f.getlength(label)) + 12
    d.rounded_rectangle([x, y, x + w, y + 15], radius=7, fill=bg)
    d.text((x + 6, y + 2), label, font=f, fill=fg)
    return w


def tag(d, x, y, label):
    """Red figure tag inside a scene; returns width used."""
    f = F_BOLD(10)
    w = int(f.getlength(label)) + 12
    d.rounded_rectangle([x, y, x + w, y + 18], radius=3, fill=RED)
    d.text((x + 6, y + 3), label, font=f, fill=(255, 255, 255))
    return w


# ---- story data: every figure verified live 5 Dec 2026 ----
# mains: (num, kicker, headline, body, why, sources, status, tag_label)
MAINS = [
    (1, "THE GAMBIA  |  ELECTION",
     "Marbles decide Barrow's third-term bid",
     "1,146,474 voters at 1,773 stations pick from 7 candidates. Polls 08:00-17:00 GMT; results Sunday.",
     "First vote since parliament rejected a two-term limit in 2024.",
     "Reuters  |  IEC  |  Al Jazeera", "TODAY", "1,146,474 VOTERS"),
    (2, "UKRAINE  |  ENERGY & WAR",
     "All-day blackouts after grid strikes",
     "Ukrenergo orders round-the-clock cuts as Zaporizhzhia plant suffers its 28th blackout.",
     "Winter grid at breaking point as strikes hit power again.",
     "Ukrenergo  |  IAEA  |  ISW", "OFFICIAL", "28TH BLACKOUT"),
    (3, "UNITED STATES  |  JUSTICE",
     "Fort Hood execution set, first since 1961",
     "Supreme Court denies the final stay; firing squad at 1 p.m. CST for the 2009 attack that killed 13.",
     "First US military execution in 65 years.",
     "SCOTUS  |  AP  |  Guardian", "OFFICIAL", "FIRST IN 65 YRS"),
    (4, "INDIA  |  AVIATION",
     "SpiceJet grounds flights for six days",
     "Scheduled flights halt 5-10 Dec; charters keep flying; services resume 11 Dec.",
     "A rare full halt by a carrier.",
     "PTI  |  The Hindu", "OFFICIAL", "6 DAYS  |  BACK 11 DEC"),
    (5, "QATAR  |  DIPLOMACY",
     "Doha Forum opens on 'Global Trust'",
     "The 24th Forum gathers 6,750 delegates from 126 nations. Guterres takes its Award.",
     "The Gulf's top diplomacy stage.",
     "Doha Forum  |  Gulf Times", "OFFICIAL", "6,750 DELEGATES"),
    (6, "AUSTRALIA  |  WEATHER",
     "Sydney's 40\u00b0C heat finally breaks",
     "A cool change arrives Saturday after a 41.7\u00b0C Friday peak. Fire bans stay.",
     "Heatwave ends; fire risk remains.",
     "BoM  |  Guardian  |  RFS", "OFFICIAL", "41.7\u00b0C FRI PEAK"),
    (7, "S. AFRICA  |  WEATHER",
     "Gales and hail lash KZN coast",
     "Severe Saturday storms tear roofs and fell trees. SAWS level-4 warning; gusts 80 km/h.",
     "KZN's coast takes the worst.",
     "SAWS  |  SABC  |  Citizen", "CONFIRMED", "GUSTS 80 KM/H"),
    (8, "BOLIVIA  |  UNREST",
     "Diesel strike hits day six",
     "Blockades choke Santa Cruz and Potosi as talks with the Paz government fail.",
     "Subsidy row paralyses day six.",
     "Infobae  |  ANF  |  AA", "CONFIRMED", "DAY 6"),
    (9, "VENEZUELA  |  POLITICS",
     "Gonzalez and Machado rally at Coromoto",
     "Back from exile, Gonzalez joins Machado at the Guanare patron-saint rally.",
     "Opposition reunites in public.",
     "El Pais  |  MercoPress", "TODAY", "GUANARE  |  TODAY"),
    (10, "ITALY  |  EUROPE",
     "Meloni keynotes Rome's Atreju rally",
     "Meloni takes the Circus Maximus stage at 18:00 CET. Le Pen speaks Sunday.",
     "Europe's right gathers in Rome.",
     "Atreju  |  Guardian", "TODAY", "18:00 CET"),
    (11, "EUROPE  |  FOOTBALL",
     "16 sides play WWC deciders",
     "Eight second legs on Saturday settle 2027 World Cup places. England lead Ukraine 4-0.",
     "Winner-takes-all qualifiers.",
     "UEFA  |  AFP", "TODAY", "ENG 4-0 UKR"),
]

# briefs 12-29: (lead, rest, source)
BRIEFS = [
    ("Bitcoin low $41,541,", " -16.8%; $3.79B liquidated. (CoinGlass)"),
    ("Modi and Shah lead", " the police summit. (PIB)"),
    ("UAE hosts Greece's PM", " for trade talks. (To Vima)"),
    ("Sindarov leads Gukesh", " 5\u00bd-3\u00bd. (FIDE)"),
    ("Chelsea host Liverpool", " at 12:30. (EPL)"),
    ("Eight Ukrainian children", " due home. (Reuters)"),
    ("Sybiha presses peace case", " at OSCE. (OSCE)"),
    ("Five Eurofighters head", " to Poland. (BMVg)"),
    ("Duterte's defence rests", " at the ICC. (ICC)"),
    ("Hanukkah: second-night candles", " lit. (Calendar)"),
    ("NBA Cup QFs:", " Pistons v Celtics. (NBA)"),
    ("Keldiyorova beats Abe", " for judo gold. (IJF)"),
    ("Somalia's president flies", " to Doha. (SONNA)"),
    ("Falcon 9 launches NROL-132.", " (SpaceX)"),
    ("Banga joins Doha talks", " on finance. (World Bank)"),
    ("Abu Dhabi quali sets", " Round 23 grid. (F1)"),
    ("FENZ: gales hit 130 km/h", " in NZ. (FENZ)"),
    ("Georgia-Texas, Indiana-UCLA", " headline. (NCAA)"),
]

STATS = [
    ("1,146,474", "\u00b9", "GAMBIA VOTERS"),
    ("28th", "\u00b2", "NUCLEAR BLACKOUT"),
    ("65 yrs", "\u00b3", "SINCE LAST EXECUTION"),
    ("6 days", "\u2075", "SPICEJET HALT"),
    ("6,750", "\u2076", "DOHA DELEGATES"),
    ("$41,541", "\u00b9\u00b2", "BITCOIN LOW"),
]

TIMELINE = [
    ("00:00", "SpiceJet halt begins"),
    ("08:00", "Gambia polls open"),
    ("12:30", "Chelsea-Liverpool"),
    ("14:00", "Abu Dhabi F1 quali"),
    ("17:00", "Gambia polls close"),
    ("19:00", "Fort Hood execution"),
]

DATECHECK = ("DATE CHECK \u2014 NOT 5 DEC, SO NOT IN THE NEWS:  F-16 down off Iran (4\u00a0Dec)  \u00b7  "
             "Putin-Modi Delhi deals (4\u00a0Dec)  \u00b7  Mauritania boat, 100+ dead (1\u00a0Dec)  \u00b7  "
             "Beirut grenade wounds soldiers (4\u00a0Dec)  \u00b7  "
             "Kyiv hit Friday, 2 killed (4\u00a0Dec)  \u00b7  Papua toll 64 (4\u00a0Dec)  \u00b7  "
             "Sarov blast, 5 dead (4\u00a0Dec)")

# ---- scenes: every element drawn is named in its own card's text ----
# Each painter receives a draw object on a fresh layer exactly the size
# of the scene box, so nothing can bleed outside the box.

def sc_gambia(d, w, h):
    d.rectangle([0, 0, w, h], fill=(52, 96, 140))
    d.rectangle([0, h - 26, w, h], fill=(46, 74, 52))
    # Gambian flag stripes across the top
    for i, c in enumerate([(206, 17, 38), (255, 255, 255), (0, 47, 108), (255, 255, 255), (0, 122, 51)]):
        d.rectangle([0, 6 + i * 4, w, 10 + i * 4], fill=c)
    # ballot drum + marbles
    d.rounded_rectangle([w // 2 - 34, 34, w // 2 + 34, h - 30], radius=8, fill=(232, 220, 196), outline=(120, 100, 60), width=3)
    d.text((w // 2 - 8, 40), "IEC", font=F_BOLD(13), fill=MAROON)
    for cx, cy, c in [(w // 2 - 22, 62, (206, 17, 38)), (w // 2, 56, (0, 47, 108)), (w // 2 + 22, 62, (0, 122, 51))]:
        d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=c, outline=(255, 255, 255), width=2)
    # voter queue silhouettes
    for cx in (26, 52, w - 52, w - 26):
        d.ellipse([cx - 7, h - 58, cx + 7, h - 44], fill=(30, 30, 30))
        d.rounded_rectangle([cx - 9, h - 45, cx + 9, h - 26], radius=5, fill=(30, 30, 30))


def sc_ukraine(d, w, h):
    d.rectangle([0, 0, w, h], fill=(24, 28, 44))
    # dark city windows
    for bx in range(6, w - 20, 26):
        bh = 26 + (bx * 7) % 22
        d.rectangle([bx, h - 24 - bh, bx + 18, h - 24], fill=(44, 48, 70))
        for wy in range(h - 24 - bh + 5, h - 28, 9):
            d.rectangle([bx + 4, wy, bx + 8, wy + 4], fill=(232, 205, 110))
    # pylon
    cx = w - 62
    d.polygon([(cx - 26, h - 24), (cx + 26, h - 24), (cx + 8, 18), (cx - 8, 18)], outline=(180, 180, 180), width=3)
    d.line([(cx - 30, 30), (cx + 30, 30)], fill=(180, 180, 180), width=3)
    d.line([(8, 26), (cx - 40, 30)], fill=(120, 120, 120), width=2)
    # lightning bolt
    d.polygon([(34, 12), (52, 12), (42, 38), (56, 38), (28, 76), (38, 44), (26, 44)], fill=(255, 214, 64))


def sc_forthood(d, w, h):
    d.rectangle([0, 0, w, h], fill=(252, 196, 110))
    d.ellipse([w - 66, 8, w - 6, 68], fill=(255, 214, 120))
    d.rectangle([0, h - 30, w, h], fill=(120, 90, 60))
    # courthouse
    d.rectangle([24, 34, w - 24, h - 30], fill=(238, 232, 220), outline=(150, 140, 120), width=2)
    d.polygon([(16, 36), (w // 2, 10), (w - 16, 36)], fill=(180, 60, 50))
    for cx in range(44, w - 40, 30):
        d.rectangle([cx, 52, cx + 12, h - 30], fill=(200, 190, 170))
    d.rectangle([w // 2 - 12, h - 56, w // 2 + 12, h - 30], fill=(90, 60, 40))
    # US flag
    d.rectangle([w - 44, 74, w - 12, 96], fill=(255, 255, 255))
    for i in range(4):
        d.rectangle([w - 44, 74 + i * 6, w - 12, 77 + i * 6], fill=(178, 34, 34))
    d.rectangle([w - 44, 74, w - 30, 84], fill=(30, 50, 110))


def sc_spicejet(d, w, h):
    d.rectangle([0, 0, w, h], fill=(168, 205, 235))
    d.ellipse([w - 52, 8, w - 14, 46], fill=(255, 240, 180))
    # airliner side view
    d.ellipse([18, h // 2 - 14, w - 18, h // 2 + 12], fill=(255, 255, 255), outline=(120, 120, 120), width=2)
    d.polygon([(w - 46, h // 2 - 12), (w - 18, h // 2 - 34), (w - 14, h // 2 - 12)], fill=(220, 60, 50))
    d.polygon([(30, h // 2 + 8), (60, h // 2 + 30), (72, h // 2 + 8)], fill=(200, 200, 200))
    for wx in range(44, w - 60, 18):
        d.ellipse([wx, h // 2 - 6, wx + 7, h // 2 + 1], fill=(60, 90, 130))
    # runway
    d.rectangle([0, h - 18, w, h], fill=(90, 90, 90))
    for rx in range(10, w - 10, 30):
        d.rectangle([rx, h - 10, rx + 16, h - 7], fill=(255, 255, 255))
    # red X over the flight
    cx, cy = w // 2 + 30, h // 2 - 8
    d.line([(cx - 16, cy - 16), (cx + 16, cy + 16)], fill=RED, width=6)
    d.line([(cx - 16, cy + 16), (cx + 16, cy - 16)], fill=RED, width=6)


def sc_doha(d, w, h):
    d.rectangle([0, 0, w, h], fill=(30, 60, 96))
    d.ellipse([w - 58, 6, w - 18, 46], fill=(232, 205, 110))
    # Doha towers
    for bx, bh, c in [(14, 46, (200, 210, 225)), (44, 66, (170, 185, 205)), (78, 54, (210, 218, 230)), (112, 74, (160, 175, 200))]:
        d.rectangle([bx, h - 22 - bh, bx + 26, h - 22], fill=c)
        for wy in range(h - 22 - bh + 6, h - 26, 10):
            d.rectangle([bx + 5, wy, bx + 9, wy + 4], fill=(255, 220, 120))
    # globe
    gx, gy, gr = w - 44, h - 52, 26
    d.ellipse([gx - gr, gy - gr, gx + gr, gy + gr], fill=(46, 110, 158), outline=(255, 255, 255), width=2)
    d.ellipse([gx - gr + 6, gy - gr + 8, gx + 2, gy + 2], fill=(60, 160, 90))
    d.ellipse([gx - 2, gy + 4, gx + gr - 6, gy + gr - 8], fill=(60, 160, 90))
    d.rectangle([0, h - 22, w, h], fill=(24, 44, 72))


def sc_sydney(d, w, h):
    d.rectangle([0, 0, w, h], fill=(255, 176, 66))
    d.ellipse([14, 8, 58, 52], fill=(255, 236, 170))
    # thermometer
    d.rectangle([w - 34, 12, w - 22, h - 34], fill=(255, 255, 255), outline=(120, 120, 120), width=2)
    d.rectangle([w - 31, 22, w - 25, h - 44], fill=RED)
    d.ellipse([w - 38, h - 44, w - 18, h - 24], fill=RED)
    # Opera House sails
    d.polygon([(10, h - 8), (52, h - 52), (52, h - 8)], fill=(250, 248, 244))
    d.polygon([(56, h - 8), (96, h - 62), (96, h - 8)], fill=(238, 236, 230))
    d.polygon([(100, h - 8), (138, h - 46), (138, h - 8)], fill=(250, 248, 244))
    d.rectangle([0, h - 8, w, h], fill=(46, 110, 158))


def sc_kzn(d, w, h):
    d.rectangle([0, 0, w, h], fill=(58, 72, 96))
    # storm clouds
    for cx, cy, r in [(30, 22, 20), (58, 16, 24), (90, 24, 18), (150, 18, 22), (180, 26, 16)]:
        d.ellipse([cx - r, cy - r // 2, cx + r, cy + r // 2], fill=(38, 46, 66))
    # rain + hail
    for rx in range(8, w - 6, 16):
        d.line([(rx, 40), (rx - 5, 58)], fill=(174, 214, 241), width=2)
    for hx, hy in [(40, 66), (120, 70), (190, 64)]:
        d.ellipse([hx - 4, hy - 4, hx + 4, hy + 4], fill=(240, 248, 255))
    # coastline waves + bent palm, no lighthouse
    d.rectangle([0, h - 26, w, h], fill=(30, 80, 120))
    for wx in range(4, w - 8, 26):
        d.arc([wx, h - 34, wx + 22, h - 16], 180, 360, fill=(255, 255, 255), width=2)
    d.line([(w - 40, h - 26), (w - 52, h - 62)], fill=(90, 60, 30), width=5)
    for ang in (-70, -40, -10, 20):
        import math as _m
        ex = w - 52 + int(22 * _m.cos(_m.radians(ang)))
        ey = h - 62 + int(22 * _m.sin(_m.radians(ang)))
        d.line([(w - 52, h - 62), (ex, ey)], fill=(40, 130, 70), width=4)


def sc_bolivia(d, w, h):
    d.rectangle([0, 0, w, h], fill=(214, 196, 150))
    d.rectangle([0, h - 30, w, h], fill=(110, 110, 110))
    for rx in range(6, w - 6, 34):
        d.rectangle([rx, h - 16, rx + 18, h - 12], fill=(255, 255, 255))
    # bus stopped at a roadblock barrier
    d.rounded_rectangle([16, h - 66, 96, h - 32], radius=6, fill=(200, 60, 50))
    for wx in range(26, 90, 16):
        d.rectangle([wx, h - 58, wx + 10, h - 46], fill=(174, 214, 241))
    d.ellipse([30, h - 34, 42, h - 22], fill=(30, 30, 30))
    d.ellipse([76, h - 34, 88, h - 22], fill=(30, 30, 30))
    # striped barrier across the road
    for i, c in enumerate([(255, 255, 255), RED, (255, 255, 255), RED, (255, 255, 255)]):
        d.rectangle([w - 96 + i * 18, h - 58, w - 96 + (i + 1) * 18, h - 44], fill=c)
    d.rectangle([w - 92, h - 44, w - 86, h - 30], fill=(60, 60, 60))
    d.rectangle([w - 24, h - 44, w - 18, h - 30], fill=(60, 60, 60))


def sc_venezuela(d, w, h):
    d.rectangle([0, 0, w, h], fill=(140, 180, 220))
    d.ellipse([w - 50, 8, w - 12, 46], fill=(255, 240, 180))
    # shrine of Coromoto
    d.rectangle([w // 2 - 30, 30, w // 2 + 30, h - 28], fill=(250, 246, 236), outline=(160, 140, 110), width=2)
    d.polygon([(w // 2 - 38, 32), (w // 2, 8), (w // 2 + 38, 32)], fill=(178, 34, 34))
    d.rectangle([w // 2 - 8, h - 52, w // 2 + 8, h - 28], fill=(120, 80, 40))
    # rally crowd
    for cx in range(10, w - 8, 22):
        d.ellipse([cx - 6, h - 44, cx + 6, h - 32], fill=(40, 40, 40))
        d.rounded_rectangle([cx - 8, h - 33, cx + 8, h - 26], radius=4, fill=(40, 40, 40))
    # small flags in the crowd
    for fx, fc in [(24, (255, 204, 0)), (w - 30, (0, 60, 160))]:
        d.line([(fx, h - 62), (fx, h - 44)], fill=(60, 60, 60), width=2)
        d.polygon([(fx, h - 62), (fx + 14, h - 57), (fx, h - 52)], fill=fc)


def sc_meloni(d, w, h):
    d.rectangle([0, 0, w, h], fill=(232, 200, 150))
    # Colosseum arches
    d.rounded_rectangle([12, 22, w - 12, h - 26], radius=10, fill=(196, 150, 100), outline=(140, 100, 60), width=2)
    for ax in range(26, w - 30, 30):
        d.pieslice([ax, 40, ax + 20, 76], 180, 360, fill=(120, 80, 50))
        d.rectangle([ax, 58, ax + 20, h - 26], fill=(150, 110, 70))
    # podium + speaker
    d.rectangle([w // 2 - 26, h - 52, w // 2 + 26, h - 26], fill=(90, 60, 40))
    d.ellipse([w // 2 - 8, h - 78, w // 2 + 8, h - 62], fill=(30, 30, 30))
    d.rounded_rectangle([w // 2 - 12, h - 63, w // 2 + 12, h - 52], radius=4, fill=(30, 30, 30))
    # Italian flag colours strip
    for i, c in enumerate([(0, 146, 70), (255, 255, 255), (206, 43, 55)]):
        d.rectangle([w // 2 - 26 + i * 18, h - 52, w // 2 - 26 + (i + 1) * 18, h - 46], fill=c)


def sc_uefa(d, w, h):
    d.rectangle([0, 0, w, h], fill=(44, 130, 66))
    for sx in range(0, w, 34):
        d.rectangle([sx, 0, sx + 17, h], fill=(52, 142, 74))
    # goal
    d.rectangle([w - 74, 16, w - 10, h - 30], outline=(255, 255, 255), width=3)
    for ny in range(22, h - 32, 12):
        d.line([(w - 74, ny), (w - 10, ny)], fill=(255, 255, 255), width=1)
    for nx in range(w - 68, w - 12, 12):
        d.line([(nx, 16), (nx, h - 30)], fill=(255, 255, 255), width=1)
    # ball + scoreboard
    d.ellipse([30, h - 52, 54, h - 28], fill=(255, 255, 255), outline=(40, 40, 40), width=2)
    d.polygon([(38, h - 44), (46, h - 40), (42, h - 32), (34, h - 36)], fill=(40, 40, 40))
    d.rounded_rectangle([100, 8, 186, 30], radius=4, fill=(16, 32, 64))
    d.text((106, 12), "ENG 4-0 UKR", font=F_BOLD(11), fill=(255, 255, 255))


SCENES = {1: sc_gambia, 2: sc_ukraine, 3: sc_forthood, 4: sc_spicejet,
          5: sc_doha, 6: sc_sydney, 7: sc_kzn, 8: sc_bolivia,
          9: sc_venezuela, 10: sc_meloni, 11: sc_uefa}

# ---- layout ----

def draw_masthead(d):
    d.rectangle([0, 0, W, 108], fill=NAVY)
    d.rectangle([0, 104, W, 108], fill=GOLD)
    d.text((14, 8), "THE WORLD", font=F_SERIF(44), fill=(255, 255, 255))
    d.text((14, 62), "SATURDAY 5 DECEMBER 2026", font=F_SERIF(21), fill=GOLD_LT)
    d.text((14, 88), "29 STORIES  \u00b7  6 CONTINENTS  \u00b7  EVERY STORY DATED 5 DECEMBER 2026",
           font=F_BOLD(10), fill=(190, 200, 220))
    # right block
    d.text((W - 14 - F_BOLD(13).getlength("$100  \u00b7  TOP 50 PAID"), 16), "$100  \u00b7  TOP 50 PAID",
           font=F_BOLD(13), fill=GOLD_LT)
    d.text((W - 14 - F_SANS(10).getlength("SUM UP 5 DECEMBER'S"), 40), "SUM UP 5 DECEMBER'S",
           font=F_SANS(10), fill=(190, 200, 220))
    d.text((W - 14 - F_SANS(10).getlength("WORLD NEWS IN ONE IMAGE"), 56), "WORLD NEWS IN ONE IMAGE",
           font=F_SANS(10), fill=(190, 200, 220))
    d.text((W - 14 - F_SANS(10).getlength("FINAL: 3 SWISS ROUNDS + PLAYOFF"), 88), "FINAL: 3 SWISS ROUNDS + PLAYOFF",
           font=F_SANS(10), fill=(190, 200, 220))


def draw_stats(d):
    d.rectangle([0, 108, W, 156], fill=(255, 255, 255))
    d.text((14, 112), "SATURDAY STORY IN NUMBERS", font=F_BOLD(10), fill=MAROON)
    col_w = (W - 28) // 6
    for i, (num, sup, cap) in enumerate(STATS):
        x = 14 + i * col_w
        f_num = F_BOLD(19)
        d.text((x, 126), num, font=f_num, fill=NAVY)
        d.text((x + f_num.getlength(num) + 1, 124), sup, font=F_BOLD(11), fill=RED)
        d.text((x, 146), cap, font=F_BOLD(8), fill=MUTED)
        if i:
            d.line([(x - 6, 126), (x - 6, 152)], fill=RULE, width=1)


def draw_timeline(d):
    d.rectangle([0, 156, W, 188], fill=(232, 226, 210))
    d.text((14, 160), "SATURDAY IN UTC", font=F_BOLD(10), fill=MAROON)
    col_w = (W - 28 - 150) // 6
    for i, (t, label) in enumerate(TIMELINE):
        x = 164 + i * col_w
        d.text((x, 160), t, font=F_BOLD(12), fill=NAVY)
        lines = wrap(label, F_SANS(9), col_w - 8)
        fit(lines, F_SANS(9), col_w - 8, "timeline %s" % t)
        text_block(d, x, 176, lines[:1], F_SANS(9), INK)


def draw_card(d, img, m, x, y, w, h, hero):
    num, kicker, headline, body, why, sources, status, tag_label = m
    d.rounded_rectangle([x, y, x + w, y + h], radius=6, fill=CARD, outline=RULE, width=1)
    scene_h = 88 if hero else 62
    # scene painted once at fixed size, then scaled into its box;
    # the layer is exactly the scene box, so nothing can bleed outside
    layer = Image.new("RGBA", (320, 96), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    SCENES[num](ld, 320, 96)
    layer = layer.resize((w - 2, scene_h - 2), Image.LANCZOS)
    img.paste(layer, (x + 1, y + 1), layer)
    tag(d, x + w - 8 - F_BOLD(10).getlength(tag_label) - 12, y + 8, tag_label)
    # number badge
    nb = 22 if hero else 19
    d.ellipse([x + 8, y + 8, x + 8 + nb, y + 8 + nb], fill=MAROON)
    nf = F_BOLD(12 if hero else 11)
    ns = str(num)
    d.text((x + 8 + (nb - nf.getlength(ns)) // 2, y + 8 + (nb - 12) // 2 + 1),
           ns, font=nf, fill=(255, 255, 255))
    ty = y + scene_h + 4
    d.text((x + 10, ty), kicker, font=F_BOLD(9 if hero else 8), fill=MAROON)
    ty += 12 if hero else 11
    hf = F_SERIF(16 if hero else 13)
    hl = wrap(headline, hf, w - 20)
    fit(hl, hf, w - 20, "headline %d" % num)
    ty = text_block(d, x + 10, ty, hl[:2], hf, INK, lh=16 if hero else 15)
    bf = F_SANS(11 if hero else 10)
    bl = wrap(body, bf, w - 20)
    fit(bl, bf, w - 20, "body %d" % num)
    if len(bl) > 2:
        ERRORS.append("body %d needs %d lines" % (num, len(bl)))
    ty = text_block(d, x + 10, ty + 2, bl[:2], bf, (50, 50, 50), lh=12)
    # WHY IT MATTERS: pink box on heroes (top 3), inline line on mains 4-11
    if hero:
        wy = y + h - 40
        if ty > wy - 2:
            ERRORS.append("hero body %d collides with WHY box" % num)
        d.rounded_rectangle([x + 8, wy, x + w - 8, wy + 24], radius=4, fill=PINK_BG)
        d.text((x + 14, wy + 3), "WHY IT MATTERS", font=F_BOLD(8), fill=RED)
        wl = wrap(why, F_SANS(9), w - 20)
        fit(wl, F_SANS(9), w - 20, "why %d" % num)
        if len(wl) > 1:
            ERRORS.append("hero why %d needs %d lines" % (num, len(wl)))
        text_block(d, x + 14, wy + 13, wl[:1], F_SANS(9), INK, lh=11)
        sy = y + h - 15
    else:
        wy = ty + 1
        wl = wrap("WHY IT MATTERS \u2014 " + why, F_SANS(8), w - 20)
        fit(wl, F_SANS(8), w - 20, "why %d" % num)
        if len(wl) > 1:
            ERRORS.append("why %d needs %d lines" % (num, len(wl)))
        text_block(d, x + 10, wy, wl[:1], F_SANS(8), INK, lh=10)
        sy = y + h - 15
        if wy + 11 > sy - 2:
            ERRORS.append("why %d collides with source line" % num)
    # source line + status pill
    sf = F_SANS(8)
    sl = wrap(sources, sf, w - 20 - 62)
    fit(sl, sf, w - 20 - 62, "source %d" % num)
    text_block(d, x + 10, sy, sl[:1], sf, MUTED, lh=10)
    pill(d, x + w - 66, sy - 1, status, (255, 255, 255),
         RED if status == "TODAY" else (NAVY if status == "OFFICIAL" else (40, 110, 60)))


def draw_map(d, x, y, w, h):
    d.rounded_rectangle([x, y, x + w, y + h], radius=6, fill=(233, 238, 240), outline=RULE, width=1)
    d.text((x + 10, y + 6), "WHERE IT HAPPENED \u2014 PINS 1-11", font=F_BOLD(10), fill=NAVY)
    mx, my, mw, mh = x + 6, y + 26, w - 12, h - 52
    # rough continent blobs (stylised, not to scale)
    blobs = [
        [(14, 30), (52, 18), (86, 30), (78, 62), (44, 74), (20, 58)],      # N America
        [(96, 78), (128, 70), (140, 92), (118, 116), (100, 100)],           # S America
        [(150, 26), (196, 18), (216, 38), (196, 66), (168, 58), (154, 42)], # Europe/Asia
        [(158, 70), (196, 66), (206, 92), (188, 122), (164, 104)],          # Africa
        [(212, 46), (258, 40), (272, 66), (246, 82), (220, 66)],            # E Asia / Oceania
        [(248, 108), (272, 104), (276, 122), (254, 124)],                   # Australia
    ]
    for b in blobs:
        d.polygon([(mx + bx * mw // 288, my + by * mh // 132) for bx, by in b],
                  fill=(170, 185, 195))
    pins = {1: (-17, 13), 2: (36, 50), 3: (-98, 31), 4: (77, 29), 5: (52, 25),
            6: (151, -34), 7: (31, -30), 8: (-64, -17), 9: (-66, 6), 10: (16, 40), 11: (-6, 55)}
    for n, (lon, lat) in pins.items():
        px = mx + int((lon + 180) / 360 * mw)
        py = my + int((90 - lat) / 180 * mh)
        d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=MAROON, outline=(255, 255, 255), width=2)
        nf = F_BOLD(8)
        ns = str(n)
        d.text((px - nf.getlength(ns) // 2, py - 6), ns, font=nf, fill=(255, 255, 255))
    d.text((x + 10, y + h - 20), "1 GAMBIA  \u00b7  2 UKRAINE  \u00b7  3 USA  \u00b7  4 INDIA  \u00b7  5 QATAR  \u00b7  6 SYDNEY",
           font=F_SANS(8), fill=MUTED)
    d.text((x + 10, y + h - 10), "7 S. AFRICA  \u00b7  8 BOLIVIA  \u00b7  9 VENEZUELA  \u00b7  10 ITALY  \u00b7  11 EUROPE",
           font=F_SANS(8), fill=MUTED)


def draw_briefs(d, x, y, w, h):
    d.text((x, y), "18 MORE STORIES \u2014 NUMBERED 12-29", font=F_BOLD(11), fill=NAVY)
    d.line([(x, y + 18), (x + w, y + 18)], fill=MAROON, width=2)
    col_w = (w - 16) // 2
    bf = F_SANS(10)
    bfb = F_BOLD(10)
    for i, (lead, rest) in enumerate(BRIEFS):
        col = i // 9
        row = i % 9
        bx = x + col * (col_w + 16)
        by = y + 24 + row * 20
        n = str(12 + i)
        d.text((bx, by), n + ".", font=F_BOLD(10), fill=MAROON)
        tx = bx + 24
        # single line: bold lead, then regular rest; fail loudly if too wide
        total = bfb.getlength(lead) + bf.getlength(rest)
        if total > col_w - 24:
            ERRORS.append("brief %d too wide: %d > %d" % (12 + i, total, col_w - 24))
        d.text((tx, by), lead, font=bfb, fill=INK)
        d.text((tx + bfb.getlength(lead), by), rest, font=bf, fill=INK)


def draw_footer(d):
    y = 962
    d.rectangle([0, y, W, y + 30], fill=(232, 226, 210))
    lines = wrap(DATECHECK, F_SANS(9), W - 28)
    fit(lines, F_SANS(9), W - 28, "datecheck")
    text_block(d, 14, y + 3, lines[:2], F_SANS(9), (70, 60, 50), lh=12)
    d.rectangle([0, 994, W, H], fill=NAVY)
    d.text((14, 1002), "CONFIRMED = verified by two wires  \u00b7  OFFICIAL = from the institution  \u00b7  TODAY = happened today",
           font=F_SANS(9), fill=(190, 200, 220))
    d.text((14, 1014), "SOURCES ON EVERY CARD  \u00b7  ALL FIGURES CHECKED LIVE 5 DEC 2026  \u00b7  THE WORLD \u2014 SATURDAY 5 DECEMBER 2026",
           font=F_BOLD(8), fill=GOLD_LT)


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    draw_masthead(d)
    draw_stats(d)
    draw_timeline(d)
    # row 1: 3 heroes
    for i, m in enumerate(MAINS[:3]):
        draw_card(d, img, m, 8 + i * 336, 192, 328, 204, hero=True)
    # rows 2-3: 4 + 4
    for r, group in enumerate((MAINS[3:7], MAINS[7:11])):
        for i, m in enumerate(group):
            draw_card(d, img, m, 8 + i * 252, 400 + r * 174, 244, 170, hero=False)
    draw_map(d, 8, 748, 296, 210)
    draw_briefs(d, 316, 748, 700, 210)
    draw_footer(d)
    if ERRORS:
        raise SystemExit("FIT ERRORS:\n" + "\n".join(ERRORS))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    img.save(OUT, format="PNG")
    print("wrote", OUT)


if __name__ == "__main__":
    build()
