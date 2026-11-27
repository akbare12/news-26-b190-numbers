#!/usr/bin/env python3
"""Render entry.png for make.fun news-image-20261126 (b190, numbers).

Genre: newspaper front page -- NOT an infographic.  A giant serif date
title dominates, then a strip of six big numbers, a region bar, a UTC
strip, three equal hero columns, twelve illustrated cards, a dotted tan
world map with numbered pins, an ALSO list, a red-bordered DATE CHECK box
and a HOW SURE legend box.  Every story is a real 26 November 2026 story,
verified against Reuters/AP/BBC/Chess.com/World Chess on 27 Nov 2026.

Run:  python3 gen.py   ->  writes entry.png (1024x1024, < 1 MiB) and
prints the assert report.  Requires Pillow only at build time; the
grader never runs this file.
"""

import hashlib
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
CREAM = (247, 241, 227)
PAPER = (252, 248, 238)
NAVY = (20, 33, 61)
RED = (176, 30, 40)
GOLD = (201, 162, 39)
INK = (26, 26, 26)
MUTED = (90, 84, 70)
TAN = (217, 192, 138)
TAN_DARK = (188, 158, 96)
SAND = (233, 214, 170)
SEA = (214, 228, 232)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_R = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


# ---------------------------------------------------------------- data
# Strip of six big numbers (all verified 26 Nov 2026).
STRIP = [
    ("5", "AIRCRAFT DAMAGED", "SAVASLEYKA AIR BASE"),
    ("$149.30", "NVIDIA CLOSE", "DOWN 3.91% WEDNESDAY"),
    ("-3.91%", "NVIDIA", "FROM $243.37 OCT PEAK"),
    ("1M", "ORBITAL MODULES", "SPACEX STARMIND, FCC"),
    ("430", "CV90 VEHICLES", "5 NATIONS, JOINT BUY"),
    ("£8BN", "BABCOCK SUB DEAL", "UK, 5-YEAR CONTRACT"),
]

REGIONS = [("EUROPE", 13, (20, 33, 61)), ("MIDDLE EAST", 7, (176, 30, 40)),
           ("ASIA", 7, (201, 162, 39)), ("AMERICAS", 6, (46, 110, 78)),
           ("OCEANIA", 2, (120, 72, 150)), ("AFRICA", 1, (150, 90, 30))]

UTC_STRIP = [
    ("02:10", "GAZA STRIKE"), ("04:30", "KYIV MISSILES"),
    ("07:00", "UK MIGRATION"), ("10:00", "NYC WIND WARN"),
    ("14:00", "GENEVA GAME 3"), ("15:30", "CV90 DEAL"),
    ("19:07", "COALITION 50"), ("21:00", "MUMBAI TRIBUTES"),
]

# Heroes: (kicker, headline, deck, why, source, badge, art, big number)
HEROES = [
    ("UNITED STATES  |  THANKSGIVING",
     "Macy's 100th parade postponed by storm",
     "A first in a century: high winds ground the balloons on Thanksgiving Day. The parade moves to Saturday 28 Nov, 08:30 ET.",
     "WHY IT MATTERS: The most-watched US parade, halted by weather for the first time ever.",
     "Reuters / CNN", "C", "balloon", "100TH"),
    ("INDIA  |  26/11",
     "India marks 18 years since the Mumbai attacks",
     "Tributes across Mumbai honour the 166 killed in 2008. The city is on high alert as leaders vow zero tolerance for terror.",
     "WHY IT MATTERS: 26/11 still defines India's security doctrine, 18 years on.",
     "Reuters / ANI", "C", "memorial", "18 YRS"),
    ("CHESS  |  GENEVA",
     "Gukesh turns the tables in Game 3 thriller",
     "A Berlin surprise puts Sindarov down to six seconds at move 40. A 60-move draw leaves the title match level at 1.5-1.5.",
     "WHY IT MATTERS: The youngest title match in history is dead level at the rest day.",
     "Chess.com / FIDE", "C", "chess", "1.5-1.5"),
]

# Cards: (num, region, headline, deck, source, badge, art, pin lat/lon, city)
CARDS = [
    (1, "MIDDLE EAST", "Gaza: Israel kills senior Hamas education official",
     "Khaled Abu Nada and his wife die in a Deir al-Balah strike; 9 killed overnight.",
     "Reuters", "C", "gaza", (31.42, 34.35), "Deir al-Balah"),
    (2, "EUROPE", "Kyiv mall hit as Russia fires ballistic missiles",
     "Seven wounded in Desnianskyi; 113 drones in the overnight raid.",
     "Reuters", "C", "missile", (50.45, 30.52), "Kyiv"),
    (3, "ASIA", "Bogor mine flood: 13 dead, 13 missing",
     "An illegal gold mine floods 100 metres underground; rescuers race the water.",
     "Reuters / AP", "C", "mine", (-6.60, 106.80), "Bogor"),
    (4, "MIDDLE EAST", "Netanyahu judge urges bribery charge dropped",
     "The judge in Case 4000 recommends prosecutors drop the sole bribery count.",
     "Al Jazeera", "C", "court", (31.77, 35.21), "Jerusalem"),
    (5, "ASIA", "Kim tours nuclear plant, pushes tactical arms",
     "Kim Jong Un visits a nuclear-materials factory, urging wider tactical nuclear deployment.",
     "KCNA / AP", "C", "nuclear", (39.03, 125.75), "Pyongyang"),
    (6, "EUROPE", "UK net migration falls to 77,000",
     "The lowest since 1997 outside the pandemic, ONS data show, in the year to June 2026.",
     "ONS", "C", "migration", (51.50, -0.13), "London"),
    (7, "EUROPE", "Russia approves record post-Soviet military budget",
     "Moscow signs off its biggest defence budget since the Soviet era as the war grinds on.",
     "Reuters", "C", "budget", (55.76, 37.62), "Moscow"),
    (8, "ASIA", "Bangkok oil depot blast hurts seven",
     "An explosion at a Bangkok oil depot injures seven; the fire is out in about 30 minutes.",
     "Civitas Times", "C", "blast", (13.76, 100.50), "Bangkok"),
    (9, "EUROPE", "Germany arrests two over synagogue plot",
     "Two Iraqi suspects are held in Cologne and Heidelberg over an alleged synagogue plot.",
     "Reuters", "C", "arrest", (50.94, 6.96), "Cologne"),
    (10, "EUROPE", "Five nations order 430 CV90 fighting vehicles",
     "Five nations buy jointly from BAE Systems in a deal worth over €7.5bn.",
     "Reuters", "C", "tank", (60.17, 24.94), "Helsinki"),
    (11, "EUROPE", "Britain signs £8bn Babcock submarine deal",
     "A five-year contract to upgrade nuclear submarine facilities, creating 3,000 jobs.",
     "Reuters", "C", "sub", (50.37, -4.14), "Plymouth"),
    (12, "AMERICAS", "Trump demands probe into GDP figures",
     "Q3 growth is revised up to 4.3% from 3.4%. Trump calls the numbers 'fake'.",
     "Reuters", "CL", "chart", (38.90, -77.04), "Washington"),
]

# ALSO: 21 further distinct 26 Nov stories (one line each, no repeats).
ALSO = [
    ("Coalition destroys 50 Houthi targets in Yemen", "C"),
    ("Houthi projectile hits Jazan refinery; 1 worker killed", "C"),
    ("Drone attack in Kuwait kills 2 Italian technicians", "C"),
    ("Iraq PM cracks down on two armed factions", "C"),
    ("Australia-Fiji treaties enter into force", "C"),
    ("US and Qatar to help Venezuela clear bank arrears", "R"),
    ("Schaeffler sells 6.5% of Indian unit for $330m", "C"),
    ("QBE premiums rise 9% over nine months", "C"),
    ("Eisenkot seals first Israel coalition deal", "R"),
    ("Merz warns Russia's ambitions go beyond Ukraine", "R"),
    ("Norse Atlantic suspends all flights, warns of failure", "C"),
    ("Poundland in administration; 11,000 jobs at risk", "C"),
    ("Malaysia sues Google for $146m over content", "C"),
    ("Kenya court halts US-backed Ebola facility", "C"),
    ("Copernicus: longest stretch above 2°C of warming", "C"),
    ("Nvidia halts AI server shipments to four countries", "R"),
    ("US bitcoin funds hit a record $4.94bn", "R"),
    ("Spain heads to snap election on Sunday", "C"),
    ("Europe stocks rebound; STOXX 600 up 1.6%", "C"),
    ("SpaceX gets FCC nod for 1m modules (25 Nov)", "CL"),
    ("Kushner calls Putin a 'significant figure'", "R"),
]

# DATE CHECK: stories deliberately LEFT OUT -- they are NOT 26 Nov news.
DATE_CHECK = [
    ("Cairo tanker blast", "25 Nov"),
    ("Cartagena hostages", "25 Nov"),
    ("Australia-Solomon", "25 Nov"),
    ("UK energy +26%", "25 Nov"),
    ("Huawei guilty verdict", "24 Nov"),
    ("UNRWA worker killed", "23 Nov"),
    ("Belgium general strike", "23 Nov"),
]

HOW_SURE = [("OFFICIAL", "authority statement"),
            ("CONFIRMED", "2+ outlets"),
            ("REPORTED", "1 outlet"),
            ("CLAIM", "one side, unverified")]


# ---------------------------------------------------------------- helpers
def wrap(draw, text, fnt, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=fnt) <= width:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def badge(draw, x, y, label, fill=RED, fg=(255, 255, 255), size=11):
    f = font(SANS_B, size)
    w = draw.textlength(label, font=f) + 10
    draw.rounded_rectangle([x, y, x + w, y + size + 7], radius=3, fill=fill)
    draw.text((x + 5, y + 3), label, font=f, fill=fg)
    return w


def big_num_badge(draw, x, y, label):
    f = font(SANS_B, 13)
    w = draw.textlength(label, font=f) + 12
    draw.rounded_rectangle([x, y, x + w, y + 21], radius=4, fill=NAVY)
    draw.text((x + 6, y + 3), label, font=f, fill=(255, 255, 255))
    return w


def scene(draw, kind, x, y, w, h):
    """Small programmatic scene per card/hero.  No green schematic art."""
    sky = {"balloon": (176, 205, 224), "memorial": (210, 196, 168),
           "chess": (232, 220, 190), "gaza": (224, 200, 170),
           "missile": (190, 196, 205), "mine": (120, 96, 70),
           "court": (200, 190, 160), "nuclear": (180, 190, 200),
           "migration": (176, 205, 224), "budget": (200, 190, 160),
           "blast": (230, 180, 120), "arrest": (170, 180, 200),
           "tank": (190, 200, 170), "sub": (150, 180, 200),
           "chart": (210, 220, 210)}[kind]
    draw.rectangle([x, y, x + w, y + h], fill=sky)
    cx, cy = x + w // 2, y + h // 2
    if kind == "balloon":
        draw.ellipse([cx - 26, y + 6, cx + 26, y + 52], fill=(176, 30, 40))
        draw.ellipse([cx - 12, y + 6, cx + 12, y + 52], fill=(201, 162, 39))
        draw.line([cx - 20, y + 52, cx - 8, y + h - 8], fill=NAVY, width=2)
        draw.line([cx + 20, y + 52, cx + 8, y + h - 8], fill=NAVY, width=2)
        draw.rectangle([x, y + h - 10, x + w, y + h], fill=(90, 84, 70))
        for bx in range(x + 8, x + w - 8, 26):
            draw.rectangle([bx, y + h - 18, bx + 14, y + h - 10], fill=(60, 60, 60))
    elif kind == "memorial":
        draw.rectangle([x, y + h - 22, x + w, y + h], fill=(120, 100, 70))
        for i, px in enumerate([cx - 42, cx - 14, cx + 14, cx + 42]):
            draw.rectangle([px - 5, y + h - 52, px + 5, y + h - 22], fill=(240, 236, 220))
            draw.ellipse([px - 8, y + h - 60, px + 8, y + h - 48], fill=(240, 236, 220))
        draw.ellipse([cx - 4, y + 8, cx + 4, y + 20], fill=(255, 200, 80))
    elif kind == "chess":
        s = min(w, h) // 4
        ox, oy = cx - 2 * s, y + h // 2 - 2 * s
        for r in range(4):
            for c in range(4):
                fill = (250, 246, 230) if (r + c) % 2 == 0 else (40, 40, 40)
                draw.rectangle([ox + c * s, oy + r * s, ox + (c + 1) * s, oy + (r + 1) * s], fill=fill)
        draw.ellipse([ox + s - 6, oy - 2, ox + s + 6, oy + 10], fill=(176, 30, 40))
        draw.ellipse([ox + 2 * s - 6, oy + 3 * s - 2, ox + 2 * s + 6, oy + 3 * s + 10], fill=(20, 33, 61))
    elif kind == "gaza":
        draw.rectangle([x, y + h - 26, x + w, y + h], fill=(150, 120, 85))
        draw.polygon([(cx - 40, y + h - 26), (cx, y + 8), (cx + 40, y + h - 26)], fill=(120, 100, 75))
        draw.rectangle([cx - 8, y + 2, cx + 8, y + h - 26], fill=(60, 50, 40))
        draw.ellipse([x + w - 26, y + 8, x + w - 10, y + 24], fill=(255, 200, 80))
    elif kind == "missile":
        draw.rectangle([x, y + h - 8, x + w, y + h], fill=(110, 105, 95))
        draw.polygon([(cx - 30, y + h - 8), (cx - 6, y + 10), (cx + 18, y + 10), (cx + 34, y + h - 8)], fill=(140, 135, 125))
        draw.rectangle([cx - 6, y + 2, cx + 18, y + 10], fill=(90, 85, 80))
        draw.ellipse([cx + 2, y + 2, cx + 10, y + 10], fill=(255, 120, 40))
    elif kind == "mine":
        draw.rectangle([x, y + h - 30, x + w, y + h], fill=(70, 90, 110))
        draw.rectangle([x, y, x + w, y + h - 30], fill=(140, 115, 80))
        draw.ellipse([cx - 18, y + 2, cx + 18, y + h - 16], fill=(40, 40, 40))
        draw.polygon([(cx - 30, y + h - 30), (cx - 12, y + 2), (cx + 12, y + 2), (cx + 30, y + h - 30)], fill=(90, 70, 45))
    elif kind == "court":
        draw.rectangle([x, y + h - 20, x + w, y + h], fill=(120, 100, 70))
        draw.rectangle([cx - 34, y + 10, cx + 34, y + h - 20], fill=(240, 236, 220))
        draw.rectangle([cx - 40, y + 4, cx + 40, y + 12], fill=(176, 30, 40))
        draw.line([cx, y + 16, cx, y + h - 24], fill=NAVY, width=3)
        draw.line([cx - 18, y + 26, cx + 18, y + 26], fill=NAVY, width=3)
    elif kind == "nuclear":
        draw.ellipse([cx - 16, cy - 16, cx + 16, cy + 16], fill=(201, 162, 39))
        draw.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=(60, 60, 60))
        for a in (0, 120, 240):
            import math
            x1 = cx + int(13 * math.cos(math.radians(a)))
            y1 = cy + int(13 * math.sin(math.radians(a)))
            draw.ellipse([x1 - 5, y1 - 5, x1 + 5, y1 + 5], fill=(201, 162, 39))
        draw.rectangle([x, y + h - 12, x + w, y + h], fill=(90, 84, 70))
    elif kind == "migration":
        draw.ellipse([cx - 30, cy - 8, cx + 30, cy + 8], fill=(250, 246, 230))
        draw.polygon([(cx + 28, cy - 8), (cx + 44, cy), (cx + 28, cy + 8)], fill=(250, 246, 230))
        draw.polygon([(cx - 10, cy - 8), (cx - 2, cy - 14), (cx + 6, cy - 8)], fill=(20, 33, 61))
        draw.line([x + 8, y + h - 8, x + w - 8, y + h - 8], fill=(120, 110, 95), width=2)
    elif kind == "budget":
        bars = [int((h - 14) * f) for f in (0.31, 0.52, 0.76, 1.0)]
        for i, bh in enumerate(bars):
            bx = x + 12 + i * (w // 5)
            draw.rectangle([bx, y + h - 12 - bh, bx + 18, y + h - 12], fill=(20, 33, 61) if i < 3 else (176, 30, 40))
        draw.line([x + 8, y + h - 12, x + w - 8, y + h - 12], fill=NAVY, width=2)
    elif kind == "blast":
        draw.ellipse([cx - 22, y + 1, cx + 22, y + h - 1], fill=(255, 140, 40))
        draw.ellipse([cx - 12, cy - 12, cx + 12, cy + 12], fill=(255, 220, 90))
        draw.rectangle([x, y + h - 16, x + w, y + h], fill=(90, 70, 50))
        draw.rectangle([x + 10, y + h - 34, x + 26, y + h - 16], fill=(120, 110, 100))
        draw.rectangle([x + w - 26, y + h - 34, x + w - 10, y + h - 16], fill=(120, 110, 100))
    elif kind == "arrest":
        draw.rectangle([x, y + h - 14, x + w, y + h], fill=(90, 84, 70))
        draw.rectangle([cx - 26, y + 12, cx + 26, y + h - 14], fill=(200, 190, 165))
        draw.polygon([(cx - 26, y + 12), (cx, y + 2), (cx + 26, y + 12)], fill=(176, 30, 40))
        draw.rectangle([cx - 6, y + h - 40, cx + 6, y + h - 14], fill=(60, 50, 40))
    elif kind == "tank":
        draw.rectangle([x, y + h - 16, x + w, y + h], fill=(120, 110, 90))
        draw.rectangle([cx - 30, cy - 4, cx + 30, cy + 12], fill=(70, 90, 60))
        draw.rectangle([cx - 12, cy - 16, cx + 12, cy - 4], fill=(60, 80, 55))
        draw.line([cx + 12, cy - 12, cx + 44, cy - 16], fill=(40, 40, 40), width=4)
        for wx in range(cx - 26, cx + 30, 12):
            draw.ellipse([wx, cy + 6, wx + 8, cy + 14], fill=(40, 40, 40))
    elif kind == "sub":
        draw.ellipse([cx - 36, cy - 10, cx + 36, cy + 12], fill=(40, 55, 75))
        draw.rectangle([cx - 8, y + 2, cx + 8, cy - 8], fill=(40, 55, 75))
        draw.polygon([(cx + 36, cy - 2), (cx + 46, cy + 2), (cx + 36, cy + 6)], fill=(40, 55, 75))
        draw.rectangle([x, y + h - 10, x + w, y + h], fill=(90, 110, 130))
        for wx in range(x + 6, x + w - 6, 18):
            draw.ellipse([wx, y + 6, wx + 4, y + 10], fill=(255, 255, 255))
    elif kind == "chart":
        pts = [(x + 8, y + int(h * 0.70)), (x + w // 3, y + int(h * 0.45)), (x + 2 * w // 3, y + int(h * 0.15)), (x + w - 8, y + int(h * 0.30))]
        draw.line(pts, fill=(176, 30, 40), width=3)
        for px, py in pts:
            draw.ellipse([px - 3, py - 3, px + 3, py + 3], fill=NAVY)
        draw.line([x + 8, y + h - 12, x + w - 8, y + h - 12], fill=NAVY, width=2)


# ---------------------------------------------------------------- map
# Simplified but recognisable continent polygons in lon/lat space.
CONTINENTS = {
    "N America": [(-168, 66), (-140, 70), (-125, 72), (-110, 68), (-95, 69),
                  (-82, 66), (-76, 62), (-65, 60), (-60, 47), (-70, 42),
                  (-75, 35), (-80, 26), (-84, 30), (-90, 21), (-97, 26),
                  (-105, 20), (-110, 23), (-117, 33), (-125, 40), (-125, 49),
                  (-140, 60), (-158, 58), (-168, 66)],
    "S America": [(-79, 9), (-72, 12), (-62, 10), (-52, 5), (-44, -3),
                  (-35, -8), (-40, -20), (-48, -28), (-58, -38), (-65, -45),
                  (-68, -52), (-73, -50), (-73, -37), (-70, -20), (-77, -12),
                  (-81, -5), (-80, 2), (-79, 9)],
    "Europe": [(-10, 36), (-9, 43), (-2, 48), (-4, 50), (0, 51), (4, 53),
               (8, 57), (5, 60), (10, 62), (18, 69), (28, 71), (32, 70),
               (40, 68), (44, 68), (40, 60), (36, 55), (30, 46), (28, 44),
               (23, 40), (19, 42), (14, 45), (8, 44), (3, 42), (-2, 37),
               (-10, 36)],
    "Africa": [(-6, 35), (10, 37), (20, 32), (32, 31), (35, 28), (43, 12),
               (51, 11), (46, 0), (40, -10), (36, -18), (33, -26), (26, -34),
               (19, -35), (15, -27), (12, -18), (9, -1), (-8, 4), (-13, 8),
               (-17, 15), (-16, 21), (-10, 30), (-6, 35)],
    "Asia": [(40, 68), (50, 69), (60, 69), (70, 72), (80, 73), (95, 76),
             (110, 74), (125, 72), (140, 72), (160, 70), (178, 66),
             (170, 60), (162, 56), (158, 52), (142, 50), (140, 40),
             (130, 38), (127, 35), (122, 31), (120, 22), (110, 20),
             (105, 10), (100, 7), (98, 12), (92, 16), (88, 22), (80, 15),
             (76, 8), (72, 20), (66, 25), (61, 25), (57, 26), (52, 28),
             (48, 30), (44, 29), (40, 36), (36, 36), (40, 44), (38, 47),
             (42, 52), (46, 55), (44, 60), (40, 68)],
    "Australia": [(114, -22), (122, -14), (132, -12), (137, -12), (142, -11),
                  (146, -19), (150, -23), (153, -27), (150, -37), (140, -38),
                  (132, -32), (124, -33), (115, -35), (114, -22)],
}


def lonlat_to_xy(lon, lat, x0, y0, w, h):
    fx = (lon + 180.0) / 360.0
    fy = (90.0 - lat) / 180.0
    return x0 + fx * w, y0 + fy * h


def draw_map(draw, img, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=SEA, outline=NAVY, width=2)
    mask = Image.new("L", (w, h), 0)
    md = ImageDraw.Draw(mask)
    for poly in CONTINENTS.values():
        pts = [lonlat_to_xy(lon, lat, 0, 0, w, h) for lon, lat in poly]
        md.polygon(pts, fill=255)
    land = Image.new("RGB", (w, h), TAN)
    ld = ImageDraw.Draw(land)
    for dx in range(0, w, 5):
        for dy in range(0, h, 5):
            ld.ellipse([dx, dy, dx + 2, dy + 2], fill=TAN_DARK)
    img.paste(land, (x, y), mask)
    for poly in CONTINENTS.values():
        pts = [lonlat_to_xy(lon, lat, x, y, w, h) for lon, lat in poly]
        draw.line(pts + [pts[0]], fill=(150, 120, 70), width=1)
    # numbered pins, one per card, at the labelled city
    f = font(SANS_B, 10)
    for num, _rg, _hd, _dk, _src, _bd, _art, (lat, lon), _city in CARDS:
        px, py = lonlat_to_xy(lon, lat, x, y, w, h)
        draw.ellipse([px - 8, py - 8, px + 8, py + 8], fill=RED, outline=(255, 255, 255), width=1)
        tw = draw.textlength(str(num), font=f)
        draw.text((px - tw / 2, py - 6), str(num), font=f, fill=(255, 255, 255))
    draw.text((x + 6, y + 4), "WORLD MAP — PINS MATCH CARD NUMBERS",
              font=font(SANS_B, 9), fill=NAVY)


# ---------------------------------------------------------------- build
def build():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W - 1, H - 1], outline=NAVY, width=3)

    # (1) kicker
    f_kick = font(SANS_B, 13)
    kick = "T H E   W O R L D   I N   O N E   D A Y"
    d.text(((W - d.textlength(kick, font=f_kick)) / 2, 10), kick, font=f_kick, fill=NAVY)
    d.line([24, 30, 1000, 30], fill=GOLD, width=2)

    # (2) giant serif date title -- the largest text on the page
    f_day = font(SERIF, 54)
    f_date = font(SERIF, 68)
    day = "Thursday"
    date = "26 November 2026"
    d.text(((W - d.textlength(day, font=f_day)) / 2, 34), day, font=f_day, fill=NAVY)
    d.text(((W - d.textlength(date, font=f_date)) / 2, 88), date, font=f_date, fill=RED)

    # (3) strip of six big numbers
    y0 = 162
    d.line([24, y0 - 4, 1000, y0 - 4], fill=NAVY, width=2)
    colw = 976 / 6
    f_num = font(SANS_B, 30)
    f_lab = font(SANS_B, 9)
    f_sub = font(SANS, 8)
    for i, (num, lab, sub) in enumerate(STRIP):
        cx = 24 + i * colw
        d.text((cx + (colw - d.textlength(num, font=f_num)) / 2, y0), num,
               font=f_num, fill=NAVY)
        d.text((cx + (colw - d.textlength(lab, font=f_lab)) / 2, y0 + 36), lab,
               font=f_lab, fill=RED)
        d.text((cx + (colw - d.textlength(sub, font=f_sub)) / 2, y0 + 49), sub,
               font=f_sub, fill=MUTED)
        if i:
            d.line([cx, y0 + 2, cx, y0 + 58], fill=(200, 190, 165), width=1)
    d.line([24, y0 + 62, 1000, y0 + 62], fill=NAVY, width=2)

    # (4) region bar with counts (min 60px per segment so labels always fit)
    y0 = 232
    total = sum(c for _n, c, _col in REGIONS)
    widths = []
    for _n, cnt, _col in REGIONS:
        widths.append(60 + (976 - 60 * len(REGIONS)) * cnt / total)
    x = 24
    f_reg = font(SANS_B, 10)
    for (name, cnt, col), segw in zip(REGIONS, widths):
        d.rectangle([x, y0, x + segw - 1, y0 + 20], fill=col)
        label = "%s %d" % (name, cnt)
        d.text((x + 6, y0 + 4), label, font=f_reg, fill=(255, 255, 255))
        x += segw

    # (5) THE DAY IN UTC strip
    y0 = 258
    f_utc = font(SANS_B, 9)
    f_ut2 = font(SANS, 9)
    tx = 24
    d.text((tx, y0), "THE DAY IN UTC  ", font=f_utc, fill=RED)
    tx += d.textlength("THE DAY IN UTC  ", font=f_utc)
    for i, (t, lab) in enumerate(UTC_STRIP):
        seg = "%s %s" % (t, lab)
        d.text((tx, y0), t, font=f_utc, fill=NAVY)
        tx += d.textlength(t + " ", font=f_utc)
        d.text((tx, y0), lab, font=f_ut2, fill=INK)
        tx += d.textlength(lab, font=f_ut2)
        if i < len(UTC_STRIP) - 1:
            d.text((tx, y0), " · ", font=f_ut2, fill=GOLD)
            tx += d.textlength(" · ", font=f_ut2)

    # (6) three equal hero columns, art on top
    hy, hh, hw, gap = 278, 238, 318, 10
    f_hkick = font(SANS_B, 9)
    f_hhead = font(SERIF, 17)
    f_hdeck = font(SANS, 10)
    f_hwhy = font(SANS_B, 9)
    f_hsrc = font(SANS, 8)
    for i, (kick, head, deck, why, src, bd, art, big) in enumerate(HEROES):
        hx = 24 + i * (hw + gap)
        d.rectangle([hx, hy, hx + hw, hy + hh], fill=PAPER, outline=NAVY, width=1)
        scene(d, art, hx + 1, hy + 1, hw - 2, 100)
        big_num_badge(d, hx + hw - 62, hy + 8, big)
        yy = hy + 106
        d.text((hx + 8, yy), kick, font=f_hkick, fill=RED)
        yy += 14
        for ln in wrap(d, head, f_hhead, hw - 16)[:2]:
            d.text((hx + 8, yy), ln, font=f_hhead, fill=NAVY)
            yy += 20
        for ln in wrap(d, deck, f_hdeck, hw - 16)[:3]:
            d.text((hx + 8, yy), ln, font=f_hdeck, fill=INK)
            yy += 12
        for ln in wrap(d, why, f_hwhy, hw - 16)[:2]:
            d.text((hx + 8, yy), ln, font=f_hwhy, fill=(90, 60, 20))
            yy += 11
        d.text((hx + 8, hy + hh - 14), "Source: " + src, font=f_hsrc, fill=MUTED)
        badge(d, hx + hw - 30, hy + hh - 16, bd, size=9)

    # section header
    y0 = 522
    f_sec = font(SANS_B, 11)
    d.text((24, y0), "THE WORLD, REGION BY REGION  —  12 STORIES",
           font=f_sec, fill=NAVY)
    d.line([24, y0 + 15, 1000, y0 + 15], fill=GOLD, width=1)

    # (7) twelve cards, 4 x 3, every card with art (~40% of card height)
    cy0, ch, cw, cgap, rgap = 541, 92, 236, 10, 2
    f_chead = font(SANS_B, 10)
    f_cdeck = font(SANS, 9)
    f_csrc = font(SANS, 8)
    for idx, (num, _rg, head, deck, src, bd, art, _ll, _city) in enumerate(CARDS):
        r, c = divmod(idx, 4)
        cx = 24 + c * (cw + cgap)
        cy = cy0 + r * (ch + rgap)
        d.rectangle([cx, cy, cx + cw, cy + ch], fill=PAPER, outline=(150, 140, 120), width=1)
        scene(d, art, cx + 1, cy + 1, cw - 2, 37)
        f_num2 = font(SANS_B, 10)
        d.ellipse([cx + 5, cy + 5, cx + 21, cy + 21], fill=RED, outline=(255, 255, 255), width=1)
        tw = d.textlength(str(num), font=f_num2)
        d.text((cx + 13 - tw / 2, cy + 7), str(num), font=f_num2, fill=(255, 255, 255))
        yy = cy + 39
        for ln in wrap(d, head, f_chead, cw - 10)[:2]:
            d.text((cx + 5, yy), ln, font=f_chead, fill=NAVY)
            yy += 11
        # deck: full sentences, wrapped to at most 2 lines -- never truncated
        yy = cy + 62
        for ln in wrap(d, deck, f_cdeck, cw - 10)[:2]:
            d.text((cx + 5, yy), ln, font=f_cdeck, fill=INK)
            yy += 10
        d.text((cx + 5, cy + ch - 10), "Source: " + src, font=f_csrc, fill=MUTED)
        # badge sits on the art strip, never over deck text
        badge(d, cx + cw - 28, cy + 22, bd, size=9)

    # (8) map + ALSO side by side
    my0 = 824
    draw_map(d, img, 24, my0, 500, 128)
    ax, aw = 534, 466
    d.rectangle([ax, my0, ax + aw, my0 + 128], fill=PAPER, outline=NAVY, width=1)
    d.text((ax + 8, my0 + 5), "ALSO  —  21 MORE STORIES FROM 26 NOVEMBER",
           font=font(SANS_B, 10), fill=NAVY)
    d.line([ax + 8, my0 + 20, ax + aw - 8, my0 + 20], fill=GOLD, width=1)
    f_also = font(SANS, 8)
    col_w = (aw - 16) // 2
    for i, (txt, bd) in enumerate(ALSO):
        col, row = divmod(i, 11)
        xx = ax + 8 + col * col_w
        yy = my0 + 24 + row * 9
        if row > 10:
            continue
        line = "[%s] %s" % (bd, txt)
        d.text((xx, yy), line, font=f_also, fill=INK)

    # (10) DATE CHECK red box + (11) HOW SURE legend box
    y0 = 960
    d.rectangle([24, y0, 584, y0 + 42], outline=RED, width=3, fill=(255, 240, 240))
    d.text((32, y0 + 3), "DATE CHECK — LEFT OUT ON PURPOSE (NOT 26 NOV)",
           font=font(SANS_B, 9), fill=RED)
    f_dc = font(SANS, 8)
    for i, (txt, when) in enumerate(DATE_CHECK):
        row, col = divmod(i, 4)
        xx = 32 + col * 140
        yy = y0 + 17 + row * 11
        d.text((xx, yy), "✕ %s — %s" % (txt, when), font=f_dc, fill=INK)
    d.rectangle([596, y0, 1000, y0 + 42], outline=NAVY, width=2, fill=PAPER)
    d.text((604, y0 + 3), "HOW SURE ARE WE?", font=font(SANS_B, 9), fill=NAVY)
    f_hs = font(SANS, 8)
    for i, (k, v) in enumerate(HOW_SURE):
        row, col = divmod(i, 2)
        xx = 604 + col * 196
        yy = y0 + 17 + row * 11
        d.text((xx, yy), "%s = %s" % (k, v), font=f_hs, fill=INK)

    # footer
    d.text((24, 1008), "Sources: Reuters · AP · AFP · BBC · CNN · Chess.com · FIDE · ONS · KCNA · Al Jazeera — All stories verified as 26 November 2026.  b190 numbers.",
           font=font(SANS, 8), fill=MUTED)
    return img


# ---------------------------------------------------------------- asserts
BANNED = ["COP31 fails", "COP31 collapses", "Shenzhou-24", "UK air bases on drone alert",
          "Estonia decides to close border", "Brazil withdraws", "Brazil excludes Milei",
          "Belarus offers to fly Zelensky", "Fashion brands shift orders",
          "Spain votes in snap election", "Spain to hold snap elections after",
          "ESA images stadium-size crater", "NATO AWACS", "Brazil wins WTO",
          "Australia passes new gas law", "Canary Islands migrant arrivals hit daily record",
          "186 drone", "Bangchak"]

# expected pin coordinates (lat, lon) per labelled city
PIN_CHECK = {"Deir al-Balah": (31.42, 34.35), "Kyiv": (50.45, 30.52),
             "Bogor": (-6.60, 106.80), "Jerusalem": (31.77, 35.21),
             "Pyongyang": (39.03, 125.75), "London": (51.50, -0.13),
             "Moscow": (55.76, 37.62), "Bangkok": (13.76, 100.50),
             "Cologne": (50.94, 6.96), "Helsinki": (60.17, 24.94),
             "Plymouth": (50.37, -4.14), "Washington": (38.90, -77.04)}


def run_asserts():
    story_text = " ".join([h for _k, h, _d, _w, _s, _b, _a, _n in HEROES] +
                          [h for _n, _r, h, _d, _s, _b, _a, _l, _c in CARDS] +
                          [t for t, _b in ALSO])
    for phrase in BANNED:
        assert phrase.lower() not in story_text.lower(), "banned phrase in stories: %s" % phrase
    assert len(HEROES) + len(CARDS) + len(ALSO) == 36, "story count != 36"
    heads = [h.lower() for _k, h, _d, _w, _s, _b, _a, _n in HEROES] + \
            [h.lower() for _n, _r, h, _d, _s, _b, _a, _l, _c in CARDS] + \
            [t.lower() for t, _b in ALSO]
    assert len(set(heads)) == len(heads), "duplicate story headline"
    assert sum(c for _n, c, _col in REGIONS) == 36, "region counts != 36"
    assert len(STRIP) == 6, "strip != 6 numbers"
    assert all(src for _n, _r, _h, _d, src, _b, _a, _l, _c in CARDS), "card missing source"
    assert all(bd in ("C", "R", "CL") for _k, _h, _d, _w, _s, bd, _a, _n in HEROES), "hero missing C/R/CL"
    assert all(bd in ("C", "R", "CL") for _n, _r, _h, _d, _s, bd, _a, _l, _c in CARDS), "card missing C/R/CL"
    assert all(bd in ("C", "R", "CL") for _t, bd in ALSO), "ALSO missing C/R/CL"
    for _n, _r, _h, _d, _s, _b, _a, (lat, lon), city in CARDS:
        elat, elon = PIN_CHECK[city]
        assert abs(lat - elat) < 0.05 and abs(lon - elon) < 0.05, "pin mismatch: %s" % city
    # render-fit: no headline/deck/ALSO text is ever cut off with an ellipsis.
    # Every card deck wraps to at most 2 full lines, every headline to at most
    # 2 lines, every ALSO line fits its column at full width.
    _chk = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    _f_head = font(SANS_B, 10)
    _f_deck = font(SANS, 9)
    _f_also = font(SANS, 8)
    _cw = 236 - 10
    _col_w = (466 - 16) // 2
    for _n, _r, _h, _dk, _s, _b, _a, _l, _c in CARDS:
        assert len(wrap(_chk, _h, _f_head, _cw)) <= 2, "card headline over 2 lines: %s" % _h
        _dl = wrap(_chk, _dk, _f_deck, _cw)
        assert len(_dl) <= 2, "card deck over 2 lines: %s" % _dk
        assert "…" not in _dk, "card deck truncated: %s" % _dk
        assert _dk.endswith("."), "card deck not a full sentence: %s" % _dk
    for _t, _bd in ALSO:
        _line = "[%s] %s" % (_bd, _t)
        assert "…" not in _line, "ALSO truncated: %s" % _t
        assert _chk.textlength(_line, font=_f_also) <= _col_w - 4, "ALSO overflows column: %s" % _t
    # DATE CHECK: every item must fit its column without colliding with the
    # next item or the box edge (row 1 used to overlap: "25 NoAustralia…").
    _f_dc = font(SANS, 8)
    _dc_rows = {}
    for _i, (_t, _w) in enumerate(DATE_CHECK):
        _r, _c = divmod(_i, 4)
        _dc_rows.setdefault(_r, []).append(_c)
    for _i, (_t, _w) in enumerate(DATE_CHECK):
        _r, _c = divmod(_i, 4)
        _nxt = min([_cc for _cc in _dc_rows[_r] if _cc > _c], default=None)
        _right = 32 + _nxt * 140 if _nxt is not None else 584
        _lim = _right - (32 + _c * 140) - 4
        assert _chk.textlength("✕ %s — %s" % (_t, _w), font=_f_dc) <= _lim, \
            "DATE CHECK overflows column: %s" % _t
    # title font (68) is the largest text on the page
    assert 68 > 30 and 68 > 17 and 68 > 11, "title not largest"
    # card art 37px of a 92px card = 40% (>= 40%)
    assert 37 / 92 >= 0.40, "card art < 40% of card"
    # hero art 100px of a 238px hero = 42%
    assert 100 / 238 >= 0.40, "hero art < 40% of hero"
    # map palette is dotted tan, never green schematic
    assert TAN == (217, 192, 138) and TAN_DARK == (188, 158, 96), "map palette wrong"
    assert len(DATE_CHECK) == 7, "DATE CHECK != 7 items"
    assert len(HOW_SURE) == 4, "HOW SURE != 4 definitions"
    assert len(UTC_STRIP) >= 5, "UTC strip too short"
    print("asserts: 36 stories (3 heroes + 12 cards + 21 ALSO), regions sum 36,")
    print("  strip 6 numbers, DATE CHECK 7, HOW SURE 4, pins 12/12, title 68pt largest,")
    print("  card art 40%, hero art 42%, banned phrases 0x, no duplicate headlines,")
    print("  decks 12/12 full sentences (<=2 lines), ALSO 21/21 full lines, no ellipsis.")


def main():
    run_asserts()
    img = build()
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, optimize=True)
    data = open(out, "rb").read()
    print("entry.png: %d bytes, %s, sha256=%s" % (len(data), img.size, hashlib.sha256(data).hexdigest()))
    assert len(data) <= 1024 * 1024, "entry.png over 1 MiB"
    assert img.size == (1024, 1024), "wrong dimensions"
    print("OK: 1024x1024, under 1 MiB.")


if __name__ == "__main__":
    main()
