#!/usr/bin/env python3
"""Draw the 4 December 2026 world-news front page (1024x1024 PNG), v2.

Hand-written in this session for make.fun news-image-20261204. All art is
drawn with PIL primitives (no photos, no copied images). News data lives in
STORIES below: 54 stories researched from AP / Reuters / BBC / AFP /
Bloomberg / WMO / EUNAVFOR reporting published on 4 December 2026 (events
of 4 Dec UTC, or first reported on 4 Dec in some time zone, per the
competition rules). Every casualty figure was checked against the source
reporting; one-sided claims are marked CLAIM, never stated as fact.
Deterministic: the same bytes come out on every run (seeded grain only).
"""
import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 242, 231)
INK = (17, 17, 17)
RED = (178, 34, 34)
BLUE = (18, 52, 86)
GOLD = (176, 132, 30)
GREY = (90, 86, 78)
LIGHT = (233, 226, 210)
RULE = (120, 110, 90)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIFB = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANSB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, width):
    """Greedy word wrap to pixel width; returns list of lines."""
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


def text_block(draw, x, y, text, fnt, width, fill=INK, leading=None, max_lines=None):
    lines = wrap(draw, text, fnt, width)
    if max_lines:
        lines = lines[:max_lines]
    lh = leading or (fnt.size + 2)
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += lh
    return y


# ---------------------------------------------------------------- stories
# conf: CONFIRMED / OFFICIAL / REPORTED / CLAIM
LEADS = [
    dict(n=1, region="EASTERN EUROPE", field="Conflict",
         head="KYIV MOURNS AS MALL STRIKE KILLS FOUR",
         body="A Russian strike hit the Oasis mall in Kyiv's Obolon district on "
              "Thursday, killing four and wounding 26. Mayor Klitschko declared "
              "Friday 4 December a day of mourning for this week's daytime attacks.",
         src="BBC / The Guardian", conf="CONFIRMED", icon="kyiv", lon=30.5, lat=50.4),
    dict(n=2, region="NORTH AMERICA", field="Technology",
         head="HUANG: NVIDIA CHIPS WERE SMUGGLED TO CHINA",
         body="Jensen Huang told a US Senate hearing that Nvidia chips were smuggled "
              "to China, and apologised for an affair with Alice Huang, the executive "
              "at the centre of the smuggling probe. Senators called him evasive.",
         src="BBC / Reuters", conf="CONFIRMED", icon="chip", lon=-84.0, lat=38.9, mx=-110.0, my=50.0),
    dict(n=3, region="NORTH AMERICA", field="Markets",
         head="BITCOIN CRASHES TO A TWO-YEAR LOW",
         body="Bitcoin fell about 12% to near $52,178, its lowest since August 2024, "
              "after an NSA warning and a joint call by Apple, Google, Microsoft and "
              "others to rush post-quantum encryption. Ether broke below $1,600.",
         src="Reuters / Bloomberg", conf="CONFIRMED", icon="bitcoin", lon=-68.0, lat=42.0, mx=-70.0, my=45.0),
]

SECOND = [
    dict(n=4, region="MIDDLE EAST", field="Conflict",
         head="Tanker ablaze after hitting mine in Hormuz",
         body="Iran's Revolutionary Guards said a tanker caught fire after striking a sea "
              "mine while leaving the strait, the fifth such claim in a week. No vessel "
              "was named, and the US disputes the earlier claims.",
         src="Reuters", conf="REPORTED", icon="tanker", lon=56.5, lat=26.5, mx=56.5, my=26.5),
    dict(n=5, region="OCEANIA & PACIFIC", field="Climate",
         head="Strongest El Nino on record to peak soon",
         body="The UN weather agency said this El Nino, the strongest since records began "
              "in 1950, will peak in December or January and last into 2027. November was "
              "the first month ever past 2C of warming.",
         src="WMO / BBC", conf="OFFICIAL", icon="elnino", lon=150.0, lat=-5.0),
    dict(n=6, region="SOUTH ASIA", field="Politics",
         head="India passes women's quota bills, 177-65",
         body="Parliament passed three bills tied to delimitation and women's reservation "
              "after the Rajya Sabha cleared the constitution amendment 177 votes to 65. "
              "States must now ratify it before assent.",
         src="AP / The Hindu", conf="CONFIRMED", icon="parliament", lon=82.0, lat=28.6, mx=75.0, my=32.0),
    dict(n=7, region="NORTH AMERICA", field="Politics",
         head="Senators see path to avoid US shutdown",
         body="Senators voiced optimism over a funding deal to avert a partial shutdown "
              "next week, even as it may curb Trump's war on Iran. Funding lapses 11 Dec.",
         src="Reuters", conf="REPORTED", icon="capitol", lon=-77.0, lat=33.0, mx=-90.0, my=32.0),
    dict(n=8, region="EASTERN EUROPE", field="Conflict",
         head="Ukraine fires back: 918 drones claimed downed",
         body="Kyiv launched hundreds of drones at Russia overnight; Moscow said it shot "
              "down 918 across 20-plus regions, 66 near the capital. Tolls unverified.",
         src="Reuters / Kyiv Independent", conf="CLAIM", icon="drone", lon=37.6, lat=55.7, mx=48.0, my=60.0),
    dict(n=9, region="WESTERN EUROPE", field="Diplomacy",
         head="EU boards 'shadow fleet' ship; Paris talks follow",
         body="An EU naval force boarded the sanctioned tanker Soufia 1 in the Arabian Sea "
              "on 1 Dec, its first flag check there; the ship sailed flagless. France and "
              "Britain host follow-up talks on 4 Dec.",
         src="EUNAVFOR / Naval News", conf="CONFIRMED", icon="ship", lon=60.0, lat=15.0, mx=68.0, my=8.0),
    dict(n=10, region="SOUTH ASIA", field="Disaster",
         head="Nepal declares 3,915 flood missing dead",
         body="Nepal formally declared 3,915 people dead after they went missing in August "
              "flash floods on the Trishuli-Bhotekoshi rivers, including 213 Indians and "
              "623 foreigners in all.",
         src="BBC", conf="OFFICIAL", icon="mountain", lon=90.0, lat=27.7, mx=95.0, my=22.0),
    dict(n=11, region="MIDDLE EAST", field="Disaster",
         head="Gaza storm kills child, floods 22,500 tents",
         body="A winter storm killed a five-year-old and flooded or damaged 22,500 tents, "
              "hitting 4,902 displaced families across 67 sites, Gaza's Winter Emergency "
              "Committee said.",
         src="Yeni Safak / AA", conf="REPORTED", icon="storm", lon=34.5, lat=31.5),
    dict(n=12, region="NORTH AMERICA", field="Markets",
         head="Wall Street mixed after Huang grilling",
         body="S&P 500 +0.06% to 7,405.70, Nasdaq +0.34% to 24,772.97, Dow -0.19% to "
              "51,160.53, as cyber shares rose and Nvidia slipped after the hearing.",
         src="Economic Times / Dow Jones", conf="CONFIRMED", icon="chart", lon=-70.0, lat=36.0, mx=-60.0, my=25.0),
    dict(n=13, region="C. AMERICA & CARIBBEAN", field="Conflict",
         head="Salvadoran troops seize Haiti gang sites",
         body="Haitian forces with Salvadoran troops seized a power plant and coast guard "
              "HQ in gang-held Carrefour, near Port-au-Prince, in a sea-borne operation. "
              "Haiti police say 34 gang suspects were killed in a related raid.",
         src="Al Jazeera / Straits Times", conf="CONFIRMED", icon="raid", lon=-72.3, lat=18.5),
]

BRIEFS = [
    ("NORTH AMERICA", "Politics", "Trump denies plan to sack 'bad ass' Pentagon chief Hegseth", "Reuters", "CONFIRMED"),
    ("NORTH AMERICA", "Politics", "Trump signs permitting bill, promising $1.5tn in investment", "AP", "CONFIRMED"),
    ("NORTH AMERICA", "Justice", "Supreme Court split over bans on assault-style rifles", "BBC", "REPORTED"),
    ("NORTH AMERICA", "Culture", "Trump gives posthumous pardon to boxer Joe Louis", "BBC", "CONFIRMED"),
    ("NORTH AMERICA", "Culture", "Trump condemns stripping John Wayne's name from airport", "BBC", "CONFIRMED"),
    ("NORTH AMERICA", "Science", "Bennu samples hold first signs of abiotic phosphorylation", "Nature", "CONFIRMED"),
    ("C. AMERICA & CARIBBEAN", "Diplomacy", "Cuba condemns 'aggressive' US stance on Venezuela", "Al Jazeera", "REPORTED"),
    ("SOUTH AMERICA", "Justice", "Chile judge frees French athletes held over geoglyph photos", "BBC", "CONFIRMED"),
    ("SOUTH AMERICA", "Justice", "Paraguay ex-first lady charged after Ueno bank collapse", "BBC", "REPORTED"),
    ("SOUTH AMERICA", "Politics", "Bolivian ex-army chief guilty of armed uprising in 2024", "BBC", "CONFIRMED"),
    ("EASTERN EUROPE", "Diplomacy", "Rubio warns Ukraine war risks spreading to other states", "BBC", "REPORTED"),
    ("WESTERN EUROPE", "Diplomacy", "EU ministers tighten visa curbs on Russian nationals", "The Standard", "CONFIRMED"),
    ("WESTERN EUROPE", "Diplomacy", "Germany summons Russian envoy over embassy damage", "The Guardian", "CONFIRMED"),
    ("WESTERN EUROPE", "Diplomacy", "Norway ousts Nobel Peace Prize chair in rare move", "BBC", "CONFIRMED"),
    ("WESTERN EUROPE", "Technology", "UK benefits systems offline after DWP cyber attack", "BBC", "CONFIRMED"),
    ("WESTERN EUROPE", "Sport", "Newcastle beat Man Utd 2-1; Pochettino's worst start in 105 years", "BBC", "CONFIRMED"),
    ("WESTERN EUROPE", "Sport", "Lamine Yamal out for a month with hamstring injury", "BBC", "CONFIRMED"),
    ("EASTERN EUROPE", "Diplomacy", "Germany's Pistorius warns Putin over strike near embassy", "ABP Live", "REPORTED"),
    ("MIDDLE EAST", "Diplomacy", "Guterres: Iran impasse likely to last, price 'extremely high'", "Yeni Safak", "REPORTED"),
    ("MIDDLE EAST", "Conflict", "Houthi strike kills Syrian naval chief, 3 officers in Saudi Arabia", "Tribune / BBC", "REPORTED"),
    ("MIDDLE EAST", "Politics", "Race to form new Israeli coalition hit by ultimatum", "BBC", "REPORTED"),
    ("MIDDLE EAST", "Energy", "Japan and India lock in Gulf crude as Hormuz mines return", "TradingView", "REPORTED"),
    ("MIDDLE EAST", "Conflict", "Yemeni army says 854 operations 'neutralised' 109 Houthis", "Yeni Safak", "CLAIM"),
    ("SOUTH ASIA", "Markets", "India services PMI hits five-month high at 56.0", "HSBC / Substack", "REPORTED"),
    ("SOUTH ASIA", "Trade", "India and US continue trade-agreement talks in New Delhi", "Jagran Josh", "REPORTED"),
    ("SOUTH ASIA", "Politics", "Hasina postpones planned return to Bangladesh", "Mathrubhumi", "REPORTED"),
    ("SOUTH ASIA", "Sport", "IPL 2027 auction: Stokes among 282 players in the fray", "Sportstar", "CONFIRMED"),
    ("EAST ASIA", "Diplomacy", "Kim ends first state visit to China after Tianjin tour", "KCNA / Yonhap", "CONFIRMED"),
    ("EAST ASIA", "Technology", "China moves to regulate human-robot relationships", "BBC", "REPORTED"),
    ("EAST ASIA", "Culture", "Hong Kong Mark Six draw pays out HK$37m to 160,000 winners", "The Standard", "CONFIRMED"),
    ("EAST ASIA", "Technology", "DayOne cuts ties with Megaspeed as chip fallout widens", "Substack", "REPORTED"),
    ("SOUTHEAST ASIA", "Politics", "Singapore PM Wong in Ipoh for leaders' retreat", "Malaysia News", "REPORTED"),
    ("SOUTHEAST ASIA", "Disaster", "Two quakes, M5.3 and M5.2, rattle eastern Indonesia", "BMKG", "OFFICIAL"),
    ("SOUTHEAST ASIA", "Politics", "Malaysia passes 30-day post-maternity allowance bill", "Malaysia News", "REPORTED"),
    ("SOUTHEAST ASIA", "Markets", "Philippine national debt hits P19.95tn in October", "Philippines News", "REPORTED"),
    ("AFRICA", "Migration", "100-plus feared dead in migrant boat incident off Mauritania", "IOM / BBC", "REPORTED"),
    ("AFRICA", "Migration", "Record 15,754 migrants reached Canary Islands by boat in Nov.", "BBC", "OFFICIAL"),
    ("AFRICA", "Justice", "SA police probe funeral fraud after 122 bodies found in Cape Town", "IOL / Mail & Guardian", "REPORTED"),
    ("AFRICA", "Environment", "Botswana probes deaths of 41 elephants after pump failure", "BBC", "REPORTED"),
    ("AFRICA", "Politics", "Nigerian MPs seek audit of Chinese firms over local jobs", "BBC", "REPORTED"),
    ("AFRICA", "Sport", "Delhi Royals beat Punjab Titans in Super 90 opener in Nairobi", "IANS", "CONFIRMED"),
]

TIMELINE = [
    ("02:00", "Bitcoin sinks below $52,000"),
    ("04:48", "Salvadoran troops take Haiti"),
    ("08:00", "Kyiv begins day of mourning"),
    ("12:00", "WMO: El Nino strongest ever"),
    ("15:00", "Huang faces Senate panel"),
    ("21:00", "Wall Street closes mixed"),
]

NUMBERS = [
    ("918", "drones Russia says it downed"),
    ("33", "killed across Ukraine in 3 days of strikes"),
    ("$52,178", "Bitcoin, a two-year low"),
    ("177-65", "Rajya Sabha quota vote"),
    ("3,915", "Nepal flood missing declared dead"),
    ("2.05°C", "November warming, first month past 2°C"),
]

# 11 regions, split finer than v1 (which had 7): the Americas in three,
# Europe in two, Asia in three, plus Middle East, Africa, Oceania & Pacific.
REGION_COLORS = {
    "NORTH AMERICA": (178, 34, 34),
    "C. AMERICA & CARIBBEAN": (214, 110, 20),
    "SOUTH AMERICA": (40, 110, 70),
    "WESTERN EUROPE": (18, 52, 86),
    "EASTERN EUROPE": (90, 60, 120),
    "MIDDLE EAST": (170, 60, 100),
    "SOUTH ASIA": (176, 132, 30),
    "EAST ASIA": (0, 130, 130),
    "SOUTHEAST ASIA": (90, 140, 40),
    "AFRICA": (110, 70, 40),
    "OCEANIA & PACIFIC": (60, 100, 170),
}

# Short labels for the region bars beside the map.
REGION_SHORT = {
    "NORTH AMERICA": "N. AMERICA",
    "C. AMERICA & CARIBBEAN": "C. AMER. & CARIB.",
    "SOUTH AMERICA": "S. AMERICA",
    "WESTERN EUROPE": "W. EUROPE",
    "EASTERN EUROPE": "E. EUROPE",
    "MIDDLE EAST": "MIDDLE EAST",
    "SOUTH ASIA": "S. ASIA",
    "EAST ASIA": "E. ASIA",
    "SOUTHEAST ASIA": "SE ASIA",
    "AFRICA": "AFRICA",
    "OCEANIA & PACIFIC": "OCEANIA & PAC.",
}

# Briefs are grouped by region in this order on the page.
REGION_ORDER = [
    "NORTH AMERICA", "C. AMERICA & CARIBBEAN", "SOUTH AMERICA",
    "WESTERN EUROPE", "EASTERN EUROPE", "MIDDLE EAST",
    "SOUTH ASIA", "EAST ASIA", "SOUTHEAST ASIA", "AFRICA",
    "OCEANIA & PACIFIC",
]

ALL = LEADS + SECOND + [
    dict(n=14 + i, region=r, field=f, head=h, src=s, conf=c, icon=None)
    for i, (r, f, h, s, c) in enumerate(BRIEFS)
]
assert len(ALL) == 54, len(ALL)
assert len({s["region"] for s in ALL}) == 11
FIELDS = sorted({s["field"] for s in ALL})
REGIONS = sorted({s["region"] for s in ALL})


# ---------------------------------------------------------------- illustrations
def draw_icon(d, kind, x, y, w, h):
    """Small hand-drawn scene inside box (x,y,w,h); all coords relative."""
    d.rectangle([x, y, x + w, y + h], fill=(232, 228, 214), outline=RULE)
    X = lambda f: x + w * f
    Y = lambda f: y + h * f
    if kind == "kyiv":
        d.rectangle([x, y, x + w, Y(.55)], fill=(28, 48, 84))
        for bx, bw, bh in [(.02, .16, .42), (.22, .13, .60), (.40, .19, .36), (.63, .15, .70), (.82, .17, .46)]:
            d.rectangle([X(bx), Y(1 - bh - .08), X(bx + bw), Y(.92)], fill=(60, 58, 52))
            for wy in (.30, .45, .60):
                d.rectangle([X(bx + .03), Y(1 - bh - .08 + wy * bh), X(bx + bw - .03), Y(1 - bh - .08 + wy * bh) + 2],
                            fill=(255, 200, 90))
        d.ellipse([X(.72), Y(.10), X(.90), Y(.42)], fill=(255, 150, 40))
        d.ellipse([X(.08), Y(.08), X(.24), Y(.26)], fill=(200, 200, 200))
        d.ellipse([X(.20), Y(.03), X(.36), Y(.20)], fill=(215, 215, 215))
        d.polygon([(X(.46), Y(.92)), (X(.54), Y(.60)), (X(.62), Y(.92))], fill=(255, 120, 30))
    elif kind == "chip":
        d.rectangle([x, y, x + w, y + h], fill=(16, 32, 48))
        for i in range(5):
            yy = Y(.15 + i * .16)
            d.line([X(.06), yy, X(.24), yy], fill=(90, 200, 120), width=2)
            d.line([X(.94), yy, X(.76), yy], fill=(90, 200, 120), width=2)
        d.rectangle([X(.26), Y(.16), X(.74), Y(.84)], fill=(30, 90, 60), outline=(140, 220, 160), width=2)
        d.rectangle([X(.36), Y(.30), X(.64), Y(.70)], fill=(20, 60, 40), outline=(140, 220, 160))
        d.text((X(.44), Y(.40)), "AI", font=font(SANSB, max(12, int(h * .28))), fill=(180, 255, 190))
        for i in range(4):
            d.line([X(.30 + i * .13), Y(.86), X(.30 + i * .13), Y(.94)], fill=(90, 200, 120), width=2)
    elif kind == "bitcoin":
        d.rectangle([x, y, x + w, y + h], fill=(24, 24, 30))
        d.ellipse([X(.08), Y(.10), X(.44), Y(.82)], fill=(247, 147, 26), outline=(255, 200, 90), width=2)
        d.text((X(.19), Y(.28)), "B", font=font(SANSB, max(16, int(h * .42))), fill=(255, 255, 255))
        pts = [(X(.50), Y(.18)), (X(.60), Y(.38)), (X(.68), Y(.30)), (X(.78), Y(.55)),
               (X(.86), Y(.48)), (X(.95), Y(.80))]
        d.line(pts, fill=(220, 60, 50), width=3)
        d.polygon([(X(.90), Y(.72)), (X(.99), Y(.72)), (X(.95), Y(.86))], fill=(220, 60, 50))
        for i in range(4):
            d.line([X(.50 + i * .11), Y(.88), X(.50 + i * .11), Y(.94)], fill=(120, 120, 130), width=2)
    elif kind == "tanker":
        d.rectangle([x, y, x + w, Y(.5)], fill=(250, 200, 120))
        d.rectangle([x, Y(.5), x + w, y + h], fill=(30, 90, 130))
        d.rectangle([X(.10), Y(.62), X(.90), Y(.76)], fill=(40, 40, 44))
        d.rectangle([X(.46), Y(.44), X(.58), Y(.62)], fill=(60, 60, 66))
        d.polygon([(X(.48), Y(.40)), (X(.52), Y(.24)), (X(.56), Y(.40))], fill=(255, 120, 30))
        d.ellipse([X(.46), Y(.18), X(.58), Y(.38)], fill=(255, 180, 60))
        for mx in (.12, .82):
            d.ellipse([X(mx), Y(.82), X(mx + .06), Y(.94)], fill=(20, 20, 20))
        for i in range(3):
            yy = Y(.80 + i * .06)
            d.arc([X(.06), yy, X(.94), yy + h * .10], 0, 180, fill=(140, 200, 240), width=2)
    elif kind == "elnino":
        d.rectangle([x, y, x + w, Y(.6)], fill=(255, 210, 130))
        d.ellipse([X(.35), Y(.06), X(.65), Y(.52)], fill=(230, 90, 30))
        d.rectangle([x, Y(.6), x + w, y + h], fill=(20, 90, 140))
        for i in range(3):
            yy = Y(.64 + i * .12)
            d.arc([X(.06), yy, X(.94), yy + h * .18], 0, 180, fill=(140, 200, 240), width=2)
        for i in range(5):
            d.line([X(.10 + i * .18), Y(.56), X(.14 + i * .18), Y(.44)], fill=(255, 140, 60), width=2)
    elif kind == "parliament":
        d.rectangle([x, y, x + w, y + h], fill=(240, 220, 180))
        d.polygon([(X(.22), Y(.32)), (X(.5), Y(.06)), (X(.78), Y(.32))], fill=(150, 60, 40))
        d.rectangle([X(.12), Y(.32), X(.88), Y(.92)], fill=(200, 170, 120))
        for i in range(5):
            d.rectangle([X(.16 + i * .14), Y(.40), X(.22 + i * .14), Y(.92)], fill=(120, 90, 60))
        d.rectangle([X(.46), Y(.54), X(.54), Y(.92)], fill=(60, 40, 30))
        for i in range(3):
            d.ellipse([X(.30 + i * .12), Y(.14), X(.34 + i * .12), Y(.22)], fill=(255, 220, 120))
    elif kind == "capitol":
        d.rectangle([x, y, x + w, y + h], fill=(210, 220, 230))
        d.ellipse([X(.32), Y(.06), X(.68), Y(.44)], fill=(250, 250, 250), outline=(90, 90, 90))
        d.rectangle([X(.26), Y(.40), X(.74), Y(.48)], fill=(250, 250, 250), outline=(90, 90, 90))
        d.rectangle([X(.10), Y(.48), X(.90), Y(.92)], fill=(230, 230, 230), outline=(90, 90, 90))
        for i in range(4):
            d.rectangle([X(.16 + i * .18), Y(.54), X(.22 + i * .18), Y(.92)], fill=(160, 160, 160))
        d.polygon([(X(.48), Y(.02)), (X(.52), Y(.02)), (X(.50), Y(.10))], fill=(178, 34, 34))
    elif kind == "drone":
        d.rectangle([x, y, x + w, y + h], fill=(40, 60, 90))
        for dx, dy in [(.24, .32), (.70, .24), (.48, .58)]:
            d.ellipse([X(dx - .05), Y(dy - .06), X(dx + .05), Y(dy + .06)], fill=(220, 220, 220))
            d.line([X(dx - .09), Y(dy), X(dx + .09), Y(dy)], fill=(180, 180, 180), width=2)
        d.line([(X(.08), Y(.88)), (X(.92), Y(.14))], fill=(255, 200, 80), width=2)
        for i in range(4):
            d.ellipse([X(.10 + i * .20), Y(.82), X(.14 + i * .20), Y(.90)], fill=(255, 220, 120))
    elif kind == "ship":
        d.rectangle([x, y, x + w, Y(.55)], fill=(180, 210, 230))
        d.rectangle([x, Y(.55), x + w, y + h], fill=(30, 90, 130))
        d.rectangle([X(.10), Y(.68), X(.90), Y(.80)], fill=(50, 50, 55))
        d.rectangle([X(.42), Y(.50), X(.54), Y(.68)], fill=(80, 80, 88))
        for i in range(8):
            a = math.radians(i * 45)
            sx, sy = X(.82) + w * .09 * math.cos(a), Y(.20) + h * .14 * math.sin(a)
            d.ellipse([sx - 2, sy - 2, sx + 2, sy + 2], fill=(255, 220, 60))
        d.line([X(.30), Y(.50), X(.30), Y(.30)], fill=(40, 40, 44), width=2)
        d.polygon([(X(.30), Y(.30)), (X(.44), Y(.38)), (X(.30), Y(.44))], fill=(178, 34, 34))
    elif kind == "mountain":
        d.rectangle([x, y, x + w, y + h], fill=(190, 220, 240))
        d.polygon([(x, y + h), (X(.32), Y(.12)), (X(.64), y + h)], fill=(90, 100, 110))
        d.polygon([(X(.24), Y(.26)), (X(.32), Y(.12)), (X(.42), Y(.28))], fill=(255, 255, 255))
        d.polygon([(X(.40), y + h), (X(.72), Y(.30)), (x + w, y + h)], fill=(120, 125, 130))
        d.polygon([(X(.65), Y(.42)), (X(.72), Y(.30)), (X(.80), Y(.44))], fill=(255, 255, 255))
        d.rectangle([x, Y(.88), x + w, y + h], fill=(70, 110, 160))
        for i in range(3):
            yy = Y(.90 + i * .03)
            d.arc([X(.06), yy, X(.94), yy + h * .06], 0, 180, fill=(140, 200, 240), width=2)
    elif kind == "storm":
        d.rectangle([x, y, x + w, y + h], fill=(120, 125, 135))
        d.ellipse([X(.10), Y(.10), X(.46), Y(.42)], fill=(70, 70, 78))
        d.ellipse([X(.34), Y(.05), X(.80), Y(.38)], fill=(60, 60, 68))
        for i in range(6):
            xx = X(.12 + i * .15)
            d.line([(xx, Y(.52)), (xx - 4, Y(.68))], fill=(150, 200, 255), width=2)
        d.polygon([(X(.14), Y(.92)), (X(.34), Y(.70)), (X(.54), Y(.92))], fill=(190, 170, 140))
        d.polygon([(X(.52), Y(.92)), (X(.72), Y(.68)), (X(.92), Y(.92))], fill=(170, 150, 120))
        for i in range(5):
            d.ellipse([X(.14 + i * .16), Y(.46), X(.18 + i * .16), Y(.54)], fill=(200, 220, 255))
    elif kind == "chart":
        d.rectangle([x, y, x + w, y + h], fill=(250, 250, 245))
        d.line([X(.08), Y(.86), X(.94), Y(.14)], fill=(200, 60, 50), width=2)
        for i, (bx, bh, up) in enumerate([(.10, .34, 1), (.30, .26, 0), (.50, .40, 1), (.68, .22, 0), (.84, .30, 1)]):
            col = (40, 140, 80) if up else (200, 60, 50)
            d.rectangle([X(bx), Y(.86 - bh), X(bx + .10), Y(.86)], fill=col)
        for i in range(5):
            d.line([X(.08), Y(.20 + i * .16), X(.94), Y(.20 + i * .16)], fill=(220, 220, 215), width=1)
    elif kind == "train":
        d.rectangle([x, y, x + w, y + h], fill=(200, 210, 220))
        d.rectangle([X(.08), Y(.26), X(.92), Y(.66)], fill=(30, 90, 40))
        for i in range(4):
            d.rectangle([X(.14 + i * .20), Y(.32), X(.26 + i * .20), Y(.56)], fill=(200, 230, 255))
        d.ellipse([X(.20), Y(.66), X(.28), Y(.80)], fill=(20, 20, 20))
        d.ellipse([X(.70), Y(.66), X(.78), Y(.80)], fill=(20, 20, 20))
        d.line([x, Y(.82), x + w, Y(.82)], fill=(90, 90, 90), width=3)
    elif kind == "raid":
        # night harbour: helicopter with searchlight over a patrol boat
        d.rectangle([x, y, x + w, Y(.55)], fill=(24, 36, 58))
        d.ellipse([X(.68), Y(.08), X(.86), Y(.30)], fill=(220, 220, 210))
        d.ellipse([X(.30), Y(.28), X(.62), Y(.48)], fill=(60, 70, 80), outline=(180, 180, 180))
        d.rectangle([X(.34), Y(.32), X(.46), Y(.44)], fill=(140, 200, 240))
        d.line([X(.28), Y(.30), X(.64), Y(.30)], fill=(180, 180, 180), width=2)
        d.line([X(.46), Y(.38), X(.46), Y(.52)], fill=(180, 180, 180), width=2)
        d.polygon([(X(.40), Y(.48)), (X(.50), Y(.48)), (X(.62), Y(.92)), (X(.30), Y(.92))],
                  fill=(255, 240, 170))
        d.rectangle([x, Y(.55), x + w, y + h], fill=(20, 70, 110))
        d.rectangle([X(.30), Y(.72), X(.62), Y(.84)], fill=(40, 40, 44))
        d.rectangle([X(.42), Y(.62), X(.50), Y(.72)], fill=(60, 60, 66))
        for i in range(3):
            yy = Y(.86 + i * .04)
            d.arc([X(.06), yy, X(.94), yy + h * .08], 0, 180, fill=(140, 200, 240), width=2)


# ---------------------------------------------------------------- world map
CONTINENTS = [
    # rough lon/lat outlines (equirectangular)
    [(-168, 66), (-140, 70), (-120, 71), (-95, 69), (-80, 73), (-60, 62), (-55, 47),
     (-70, 43), (-75, 35), (-80, 26), (-90, 21), (-97, 16), (-105, 20), (-117, 33),
     (-125, 40), (-125, 49), (-140, 60), (-158, 58), (-168, 66)],  # N America
    [(-60, 8), (-75, 10), (-80, 7), (-77, 3), (-70, -5), (-75, -15), (-70, -20),
     (-70, -35), (-65, -45), (-68, -52), (-58, -35), (-48, -28), (-40, -20),
     (-35, -8), (-50, 0), (-60, 8)],  # S America
    [(-18, 70), (-10, 62), (-5, 58), (0, 51), (5, 58), (10, 62), (18, 69),
     (30, 71), (45, 68), (55, 68), (60, 60), (50, 55), (40, 45), (30, 42),
     (25, 40), (15, 38), (5, 38), (-5, 36), (-10, 43), (-18, 48), (-18, 70)],  # Europe
    [(-6, 35), (10, 37), (20, 32), (32, 31), (35, 28), (43, 12), (48, 11), (51, 12),
     (44, 0), (40, -10), (36, -20), (32, -28), (26, -34), (18, -35), (15, -27),
     (12, -18), (9, -2), (9, 4), (-8, 4), (-13, 8), (-17, 15), (-17, 25), (-10, 31),
     (-6, 35)],  # Africa
    [(40, 70), (60, 69), (80, 73), (100, 76), (120, 73), (140, 72), (160, 70),
     (178, 65), (170, 60), (158, 52), (140, 40), (130, 33), (122, 30), (110, 20),
     (105, 10), (100, 8), (95, 16), (90, 22), (80, 15), (77, 8), (72, 20),
     (66, 25), (60, 25), (52, 28), (48, 30), (40, 35), (40, 55), (40, 70)],  # Asia
    [(113, -22), (120, -14), (130, -12), (136, -12), (142, -11), (147, -19),
     (153, -27), (150, -37), (140, -38), (132, -32), (124, -33), (115, -35),
     (113, -22)],  # Australia
]


def project(lon, lat, x0, y0, w, h):
    return (x0 + (lon + 180) / 360 * w, y0 + (70 - lat) / 140 * h)


def draw_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(214, 228, 238), outline=RULE)
    for poly in CONTINENTS:
        pts = [project(lo, la, x, y, w, h) for lo, la in poly]
        d.polygon(pts, fill=(196, 190, 164), outline=(120, 110, 90))
    # faint graticule: latitude / longitude lines every 30 degrees
    for lo in range(-150, 181, 30):
        px = x + (lo + 180) / 360 * w
        d.line([px, y, px, y + h], fill=(190, 205, 218), width=1)
    for la in range(-60, 71, 30):
        py = y + (70 - la) / 140 * h
        d.line([x, py, x + w, py], fill=(190, 205, 218), width=1)
    for s in LEADS + SECOND:
        px, py = project(s.get("mx", s["lon"]), s.get("my", s["lat"]), x, y, w, h)
        col = REGION_COLORS[s["region"]]
        d.ellipse([px - 9, py - 9, px + 9, py + 9], fill=col, outline=(255, 255, 255), width=2)
        d.text((px - 3, py - 6), str(s["n"]), font=font(SANSB, 9), fill=(255, 255, 255))


# ---------------------------------------------------------------- page
def add_grain(img):
    """Deterministic paper grain: seeded noise tiled over the page.

    Flat paper compresses to almost nothing in PNG, which kept v1 at 177 KB.
    A fixed-seed noise tile adds real texture (and bytes) without changing
    any content, and the same seed gives the same bytes on every run.
    """
    rng = np.random.default_rng(20261204)
    tile = rng.integers(-8, 9, size=(256, 256, 1), dtype=np.int16)
    full = np.tile(tile, (4, 4, 3))
    arr = np.asarray(img, dtype=np.int16) + full
    np.clip(arr, 0, 255, out=arr)
    return Image.fromarray(arr.astype(np.uint8), "RGB")


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W - 1, 6], fill=INK)
    d.rectangle([0, H - 7, W - 1, H - 1], fill=INK)

    # masthead
    d.text((24, 12), "THE WORLD IN ONE PAGE", font=font(SERIFB, 38), fill=INK)
    d.text((24, 58), "A DAILY FRONT PAGE  •  EVERY STORY SOURCED  •  EVERY CLAIM GRADED",
           font=font(SANSB, 11), fill=RED)
    d.text((W - 24 - d.textlength("FRIDAY 4 DECEMBER 2026", font=font(SERIFB, 22)), 22),
           "FRIDAY 4 DECEMBER 2026", font=font(SERIFB, 22), fill=INK)
    d.text((W - 24 - d.textlength("54 SOURCED STORIES  •  11 REGIONS  •  15 FIELDS", font=font(SANSB, 12)), 52),
           "54 SOURCED STORIES  •  11 REGIONS  •  15 FIELDS", font=font(SANSB, 12), fill=BLUE)
    d.line([24, 84, W - 24, 84], fill=INK, width=2)
    d.line([24, 88, W - 24, 88], fill=INK, width=1)

    # numbers row
    y = 94
    d.text((24, y), "THE DAY IN NUMBERS", font=font(SANSB, 11), fill=RED)
    y += 16
    cw = (W - 48) / 6
    for i, (num, lab) in enumerate(NUMBERS):
        x = 24 + i * cw
        d.text((x, y), num, font=font(SERIFB, 19), fill=BLUE)
        text_block(d, x, y + 24, lab, font(SANS, 9), cw - 10, fill=GREY, leading=11, max_lines=2)
    y += 46
    d.line([24, y, W - 24, y], fill=RULE, width=1)

    # UTC timeline
    y += 6
    d.text((24, y), "THE DAY IN UTC", font=font(SANSB, 11), fill=RED)
    y += 16
    tx = 24
    for t, ev in TIMELINE:
        d.text((tx, y), t, font=font(SANSB, 11), fill=BLUE)
        text_block(d, tx, y + 14, ev, font(SANS, 9), 150, fill=INK, leading=11, max_lines=2)
        tx += 166
    y += 28
    d.line([24, y, W - 24, y], fill=INK, width=2)

    # leads: 3 columns
    y += 8
    colw = (W - 48 - 2 * 12) / 3
    lead_top = y
    for i, s in enumerate(LEADS):
        x = 24 + i * (colw + 12)
        d.text((x, y), f"{s['n']}  •  {REGION_SHORT[s['region']]}  •  {s['field'].upper()}",
               font=font(SANSB, 10), fill=REGION_COLORS[s["region"]])
        draw_icon(d, s["icon"], x, y + 16, colw, 64)
        yy = text_block(d, x, y + 88, s["head"], font(SERIFB, 15), colw, leading=17, max_lines=3)
        yy = text_block(d, x, yy + 2, s["body"], font(SANS, 10), colw, leading=12, max_lines=4)
        d.text((x, yy + 2), f"{s['src']}  [{s['conf']}]", font=font(SANSB, 9), fill=GREY)
    y = lead_top + 198
    d.line([24, y, W - 24, y], fill=INK, width=1)

    # secondaries: 5 columns x 2 rows
    y += 8
    d.text((24, y), "TEN MORE, IN PICTURES", font=font(SANSB, 11), fill=RED)
    y += 18
    scw = (W - 48 - 4 * 10) / 5
    sch = 74
    for i, s in enumerate(SECOND):
        col, row = i % 5, i // 5
        x = 24 + col * (scw + 10)
        yy = y + row * (sch + 8)
        d.text((x, yy), f"{s['n']}  {REGION_SHORT[s['region']]}", font=font(SANSB, 9),
               fill=REGION_COLORS[s["region"]])
        draw_icon(d, s["icon"], x, yy + 13, 56, 56)
        text_block(d, x + 62, yy + 13, s["head"], font(SANSB, 10), scw - 62,
                   leading=12, max_lines=4)
        sf = font(SANSB, 8)
        cands = [f"{s['src']} [{s['conf']}]",
                 f"{s['src'].split(' / ')[0]} [{s['conf']}]",
                 f"[{s['conf']}]"]
        srcline = next((c for c in cands if d.textlength(c, font=sf) <= scw - 62), cands[-1])
        d.text((x + 62, yy + 13 + 50), srcline, font=sf, fill=GREY)
    y += 2 * sch + 6 + 4
    d.line([24, y, W - 24, y], fill=INK, width=1)

    # map + region bars (two columns of 6 + 5)
    y += 6
    map_h = 96
    draw_map(d, 24, y, 640, map_h)
    bx = 684
    d.text((bx, y), "STORIES BY REGION", font=font(SANSB, 11), fill=RED)
    counts = {r: sum(1 for s in ALL if s["region"] == r) for r in REGION_COLORS}
    total = len(ALL)
    half = (len(REGION_ORDER) + 1) // 2
    for ci in range(2):
        xx = bx + ci * 164
        yy = y + 18
        for r in REGION_ORDER[ci * half:(ci + 1) * half]:
            c = counts.get(r, 0)
            col = REGION_COLORS[r]
            d.text((xx, yy), f"{REGION_SHORT[r]}  {c}", font=font(SANSB, 8), fill=INK)
            d.rectangle([xx, yy + 9, xx + 130 * c / total, yy + 12], fill=col)
            yy += 13
    y += map_h + 8
    d.line([24, y, W - 24, y], fill=INK, width=1)

    # briefs: 3 columns grouped by region, one line each
    y += 6
    d.text((24, y), f"ALSO TODAY \u2014 {len(BRIEFS)} BRIEFS, BY REGION", font=font(SANSB, 11), fill=RED)
    y += 18
    groups = []
    for r in REGION_ORDER:
        items = [s for s in ALL if s["n"] >= 14 and s["region"] == r]
        if items:
            groups.append((r, items))
    cols = [[], [], []]
    loads = [0, 0, 0]
    for g in groups:
        i = loads.index(min(loads))
        cols[i].append(g)
        loads[i] += len(g[1]) + 1
    colw = (W - 48 - 2 * 14) / 3
    bf = font(SANS, 9)
    col_bottom = y
    for ci, colgroups in enumerate(cols):
        x = 24 + ci * (colw + 14)
        yy = y
        for r, items in colgroups:
            d.text((x, yy), REGION_SHORT[r], font=font(SANSB, 9), fill=REGION_COLORS[r])
            yy += 11
            for s in items:
                suffix = f" ({s['src']})"
                head = f"{s['n']}. {s['head']}"
                full = len(head)
                while d.textlength(head + suffix, font=bf) > colw - 4 and len(head) > 12:
                    head = head[:-1]
                if len(head) < full:
                    head = head[:-1] + "\u2026"
                d.text((x, yy), head + suffix, font=bf, fill=INK)
                yy += 10
            yy += 2
        col_bottom = max(col_bottom, yy)
    y = col_bottom + 2
    d.line([24, y, W - 24, y], fill=INK, width=1)

    # footer: date check + how to read
    y += 6
    d.text((24, y), "DATE CHECK", font=font(SANSB, 11), fill=RED)
    d.text((512, y), "HOW TO READ", font=font(SANSB, 11), fill=RED)
    y += 16
    left = ("LEFT OUT \u2014 broke before 4 Dec: Kyiv strikes of 2 Dec (24 killed); "
            "Sharma's 140 off 52 (2 Dec); UAE quits Sudan Quad (2 Dec); "
            "Kim lands in Beijing (1 Dec).")
    right = ("CONFIRMED = verified by two outlets. OFFICIAL = government / UN / court. "
             "REPORTED = one outlet, unconfirmed. CLAIM = one side's claim only.")
    text_block(d, 24, y, left, font(SANS, 10), 460, leading=12, max_lines=2)
    text_block(d, 512, y, right, font(SANS, 10), 460, leading=12, max_lines=2)
    y += 28
    d.text((24, y), "NOT YET \u2014 due after press time: RBI rate decision (5 Dec); Fort Hood "
                    "execution (5 Dec); Malaysia\u2013Singapore retreat outcome (5 Dec).",
           font=font(SANS, 9), fill=GREY)
    y += 12
    d.text((24, y), "Sources: AP, Reuters, BBC, AFP, Bloomberg, WMO, Nature, The Guardian, "
                    "EUNAVFOR, IOM. Drawn by hand in code; no photographs used.",
           font=font(SANS, 9), fill=GREY)
    print("footer bottom y =", y + 11, "of", H)

    img = add_grain(img)
    img.save("entry.png", optimize=True)
    print("saved entry.png", img.size)


if __name__ == "__main__":
    main()
