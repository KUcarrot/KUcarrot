"""Build the profile's illustrated village from data/journey.json."""
import argparse
import io
import json
import math
import random
import xml.etree.ElementTree as ET
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
INK = "#35483f"
WOOD = "#88563c"
CREAM = "#fff7df"
WHITE = "#fffef2"
GLASS = "#497586"
GOLD = "#ffbf46"


def load_timeline():
    data = json.loads((ROOT / "data/journey.json").read_text(encoding="utf-8"))
    x = time = 0
    for stop in data["stops"]:
        start, end = stop["pause"]
        if not (x < stop["x"] < 1440 and time < start < end < data["duration"] - 2):
            raise ValueError(f"Check position and timing of {stop['id']}")
        x, time = stop["x"], end
    return data


def paint(fill, edge=None, width=2):
    stroke = f' stroke="{edge}" stroke-width="{width}"' if edge else ""
    return f' fill="{fill}"{stroke}/>'


def path(d, fill, edge=None, width=2):
    return f'<path d="{d}"' + paint(fill, edge, width)


def line(d, edge, width=2):
    return path(d, "none", edge, width)


def box(x, y, w, h, r, fill, edge=None, width=2):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}"' + paint(fill, edge, width)


def oval(x, y, rx, ry, fill, edge=None, width=2):
    return f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}"' + paint(fill, edge, width)


def dot(x, y, r, fill, edge=None, width=2):
    return oval(x, y, r, r, fill, edge, width)


def group(content, x=0, y=0, scale=1, angle=0):
    return f'<g transform="translate({x} {y}) rotate({angle}) scale({scale})">{content}</g>\n'


def use(name, x, y, scale=1, angle=0):
    return f'<use href="#{name}" transform="translate({x} {y}) rotate({angle}) scale({scale})"/>'


def label(x, y, value, size, weight=700, color=INK, anchor="middle"):
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-weight="{weight}" '
            f'font-size="{size}" fill="{color}">{escape(value)}</text>')


def tree(light, mid, dark, fruit):
    s = oval(3, -2, 31, 7, "#85b462")
    s += path("M-12 0Q-5 -16 -9 -48H10Q6 -12 15 0Q3 5 -12 0", "#955c3b", "#775239")
    s += line("M-4 -7L-2 -26M2 -13L7 -21", "#cf8b50", 4)
    canopy = ("M-32 -34C-54 -36 -57 -64 -42 -73Q-46 -94 -25 -99"
              "C-22 -126 22 -128 28 -101Q47 -97 43 -74C64 -59 49 -30 30 -33"
              "Q14 -20 1 -30Q-19 -21 -32 -34Z")
    s += path(canopy, dark, "#44784e", 2)
    s += group(path(canopy, mid), -2, -14, .88)
    s += path("M-40 -69Q-43 -92 -22 -96Q-17 -121 8 -116Q25 -112 26 -94"
              "Q40 -92 37 -78Q29 -83 21 -77Q14 -69 2 -76Q-10 -61 -22 -71Q-35 -74 -40 -69", light)
    for x, y in [(-22,-79), (0,-101), (20,-60), (-16,-45), (31,-85), (4,-67), (-37,-60)]:
        s += group(path("M-1 0Q-13 -1 -10 -7Q-4 -8 -1 0M1 1Q1 -9 9 -10Q11 -3 1 1", "#dcf189" if y < -70 else light), x, y)
    if fruit:
        for x, y in [(-25,-61), (9,-87), (26,-48), (-6,-44)]:
            s += group(line("M0 0l2 -9", WOOD, 2) + dot(0,0,6,"#df5340","#b34934",1)
                       + dot(-1,-2,4,"#ff7950") + dot(-2,-3,1.6,"#ffe8a0"), x, y)
    return s


def definitions():
    s = '<defs><clipPath id="frame"><rect width="1440" height="420" rx="21"/></clipPath>'
    for name, top, bottom in [("sky", "#8dd9f1", "#f9fbdc"), ("lawn", "#9cd574", "#d9e87d"),
                              ("glass", "#447083", "#a3dcdd"), ("trail", "#f7cc85", "#ffe4ac")]:
        s += (f'<linearGradient id="{name}" x2="0%" y2="100%">'
              f'<stop stop-color="{top}"/><stop offset="1" stop-color="{bottom}"/></linearGradient>')
    items = {
        "oak": tree("#bbdf60", "#86c84d", "#539948", True),
        "lime": tree("#98d965", "#65b95c", "#408c55", False),
        "pine": box(-6,-42,12,42,3,WOOD) + "".join(
            group(path("M-35 0Q-14 -26 0 -65Q12 -29 35 0Q15 13 0 6Q-19 13 -35 0", color,"#488757")
                  + line("M-14 -8l6 -6M4 -19l5 9", "#abd872",4), 0,y,k)
            for y,k,color in [(-20,1,"#438964"),(-49,.88,"#59aa6c"),(-74,.68,"#7bc573")]),
        "cloud": path("M0 0Q-6 -14 16 -14C22 -40 56 -38 62 -20Q86 -28 91 -10Q113 -11 112 0Z", "#fffff3"),
        "shrub": path("M-29 0Q-35 -19 -18 -18C-18 -41 13 -40 16 -23Q34 -25 31 -1Q9 10 -29 0", "#529b4d", "#48874a")
                 + path("M-25 -10Q-25 -18 -15 -16Q-10 -40 9 -26Q12 -20 12 -16Q25 -23 27 -10Q9 -1 -1 -9Q-16 -3 -25 -10", "#97cf4d")
                 + line("M-6 -18l-4 -4M0 -17l6 -6M15 -9l4 -3","#d7ed71",3),
        "grass": path("M0 0Q-12 -1 -11 -8Q-5 -8 0 0Q-3 -14 2 -12Q5 -8 2 0Q9 -9 12 -5Q10 1 0 0", "#78b75b"),
        "spark": path("M0 -8Q1 -1 7 0Q1 1 0 8Q-1 1 -7 0Q-1 -1 0 -8", WHITE)
    }
    for i, color in enumerate([WHITE, "#ff8064", "#ffdc45", "#ff9abd"]):
        petals = "".join(group(oval(0,-4,2.9,4,color),angle=a) for a in range(0,360,72))
        items[f"flower{i}"] = (line("M0 0v-10", "#519451") + use("grass",0,0,.82)
                               + group(petals + dot(0,0,3,"#f39829"),0,-11))
    return s + "".join(f'<g id="{name}">{art}</g>\n' for name,art in items.items()) + "</defs>\n"


def draw_sky(data):
    s = box(0,0,1440,190,0,"url(#sky)")
    for a in range(0,360,30):
        s += group(line("M0 -32v-7","#fff7ae",4),1274,42,1,a)
    s += dot(1274,42,26,"#ffdc60","#fffaac",4)
    for x,y,k in [(408,32,.65),(642,37,.59),(817,76,.95),(1099,55,.9),(1319,70,.83)]:
        s += use("cloud",x,y,k)
    for x,y,k in [(540,33,1),(571,23,.7),(1054,58,.84),(1080,45,.55),(777,49,.75)]:
        s += group(line("M-9 -3Q-4 -5 0 2Q4 -5 9 -3","#478093",2.5),x,y,k)
    s += group(line("M-8 6l5 14h6l5 -14",WOOD,1.6) + box(-5,18,10,8,2,"#c98646",WOOD,1)
               + path("M-7 11C-48 -28 48 -28 7 11Z","#f87853","#bf5840")
               + path("M-3 10Q-16 -14 0 -18Q16 -14 3 10",CREAM) + box(-7,9,14,4,1,GOLD),982,42,1.2,8)
    s += path("M0 122Q70 58 188 113Q287 57 399 107Q503 37 627 105Q729 12 870 113"
              "Q998 51 1100 116Q1207 51 1296 105Q1371 70 1440 78V199H0Z","#94d6bc")
    s += path("M0 101Q71 77 203 129Q317 99 469 147Q573 57 734 133Q851 85 982 118"
              "Q1113 58 1194 129Q1338 80 1440 122V205H0Z","#84c594")
    s += label(30,37,data["title"],34,800,"#254e48","start")
    s += label(32,62,data["subtitle"],19,600,"#315b57","start")
    return s


def road_y(x):
    return round(286 + 5*math.sin((x-120)*math.pi/360), 1)


def garden_positions(data):
    centers = [stop["x"] for stop in data["stops"]]
    return [14, *((a + b) // 2 for a, b in zip(centers, centers[1:])), 1426]


def draw_background(data):
    rng = random.Random(19)
    s = draw_sky(data)
    for x in range(0,1490,24):
        s += use("pine",x,rng.randrange(173,196),rng.randrange(41,75)/100)
    s += box(0,177,1440,243,0,"url(#lawn)")
    for x in range(0,1440,45):
        s += use("shrub",x,193,1.3)
    for i,x in enumerate(garden_positions(data)):
        s += use("pine",x-51,201,.9) + use("pine",x+49,201,.78)
        s += use("lime" if i%2 else "oak",x,219,1.04 if i%2 else .97)
    for y in (205,218):
        s += box(0,y,1440,8,2,"#e6ad66","#ab7748",1.5) + box(0,y,1440,3,1,"#ffdc92")
    for x in range(0,1450,26):
        s += group(path("M-6 0v-31l6 -6 6 6V0Z","#ffde9b","#aa7446",1.5)
                   + line("M-3 -28v25",CREAM,2) + dot(1,-21,1.6,WOOD),x,230)
    for stop in data["stops"]:
        x = stop["x"]
        s += group(path("M-18 -42h36L33 1H-33Z","#f6d593"),x,int(road_y(x)))
    for _ in range(115):
        x = rng.randrange(1440)
        s += use("grass",x,rng.randrange(231,257),rng.choice([.42,.65,.8]))
    def edge(offset,reverse=False):
        xs = list(range(0,1441,20))
        return " ".join(f"{x} {road_y(x)+offset}" for x in (xs[::-1] if reverse else xs))
    s += path("M"+edge(-26)+"L"+edge(30,True)+"Z","#9cc658")
    s += path("M"+edge(-22)+"L"+edge(26,True)+"Z","url(#trail)","#e8b878",2)
    s += line("M"+edge(-19),"#ffebac",3)
    for _ in range(230):
        x = rng.randrange(1440)
        y = road_y(x) + rng.randrange(-15,24)
        s += oval(x,y,rng.choice([2,3,5,7]),rng.choice([1,1.5,2]),rng.choice(["#efbd78","#fff0bc","#f7ca86"]))
    for x in range(0,1450,14):
        s += use("grass",x,rng.randint(320,343),rng.choice([.48,.66,.84]))
    for x in range(0,1480,43):
        s += use("shrub",x,rng.randint(356,369),rng.choice([.76,.98,1.14]))
    for x in garden_positions(data):
        for y in (375,403):
            s += use("grass",x,y,.9)
        s += use("flower0",x+3,396,.8)
    return s


def garden(data):
    rng = random.Random(63)
    s = ""
    for i,x in enumerate(garden_positions(data)):
        s += use("shrub",x-20,239,.86) + use("shrub",x+18,236,.75)
        if i in (1,4):
            s += group(oval(0,0,36,5,"#85b462") + line("M-21 -20v18M21 -20v18",WOOD,6)
                       + box(-28,-29,56,9,2,"#df9352",WOOD) + box(-30,-16,60,8,2,"#f7bf68",WOOD)
                       + line("M-27 -14h54","#ffe4a4"),x,247)
        elif i in (2,3):
            s += group(box(-4,-55,8,57,3,INK) + box(-10,-70,20,23,4,"#ffe097",INK,3)
                       + path("M-14 -69L0 -82L14 -69Z","#536768",INK) + dot(0,-82,3,GOLD)
                       + line("M0 -66v14",WHITE,4) + box(-9,-5,18,6,2,INK),x,243)
        else:
            s += group(path("M-17 0Q-16 -18 -2 -15Q10 -17 16 -1Q-2 5 -17 0","#99977d")
                       + oval(-3,-10,9,4,"#d7d5b0"),x,248)
        for dx in [-42,-31,-20,14,24,38]:
            s += use("flower"+str(rng.randrange(4)),x+dx,rng.randrange(246,261),rng.choice([.68,.9,1]))
        for dx in [-14,0,15]:
            s += use("flower"+str(rng.randrange(4)),x+dx,rng.randint(331,346),.89)
    return s


def window(x, y, w=20, h=28):
    return group(box(-w/2,0,w,h,6,"url(#glass)",CREAM,3)
                 + line(f"M0 1v{h-1}M{-w/2} 10h{w}",CREAM)
                 + box(-w/2-3,h,w+6,4,2,"#ffdf9f",WOOD,1),x,y)


def door(x, y, color=WOOD):
    return group(box(-18,-48,36,53,16,color,CREAM,4)
                 + path("M-12 -28v-3a12 12 0 0 1 24 0v3Z","#ffe493")
                 + line("M0 -45v45M-11 -21v15M11 -21v15","#582f29",1.5)
                 + dot(-4,-16,2,GOLD) + dot(4,-16,2,GOLD)
                 + box(-22,-3,44,7,2,"#dfb882",WOOD,1.5) + box(-26,2,52,6,2,CREAM,WOOD,1.5),x,y)


def books(x, y):
    return group("".join(group(box(-17,-6,34,8,2,color,WOOD,1.5) + box(-15,-4,26,4,1,CREAM),
                               i%2*4,-i*8,1,-6 if i==2 else 0)
                         for i,color in enumerate(["#bd5541","#598e89","#eaa53b"])),x,y)


def campus():
    s = path("M-79 234V151H58L81 163V225L58 234Z","#d6895e",WOOD,3)
    s += box(-77,156,135,76,1,"#f5c683") + box(-77,157,135,14,0,"#e09c64")
    s += path("M-87 163L-65 120H65L89 163Z","#c2483f","#843f33",3)
    s += path("M-87 162L-65 121H45L63 162Z","#ea6747")
    for y in (131,142,153):
        s += line(f"M{-66-(y-121)//2} {y}H{43+(y-121)//2}","#c24b3a",3)
    s += line("M-86 163H87","#ffda92",4)
    for x in [-59,-35,32,55]:
        s += window(x,176,16,30)
        s += box(x-9,216,12,5,1,"#df915c")
    s += group(window(0,0,12,25),73,179)
    for x in (-52,44):
        s += group(path("M-13 0v-17l13 -12 13 12V0Z",CREAM,WOOD)
                   + line("M-16 -16L0 -30L16 -16","#984137",5)+dot(0,-12,7,GLASS),x,150)
    s += box(-27,120,49,114,2,"#ffe3ac",WOOD,2.5) + box(13,122,8,108,0,"#dc9b66")
    s += line("M-30 163h55M-28 173h51","#bd6741",5)
    s += line("M-4 92V72",WOOD,3) + path("M-3 73q12 -6 25 1l-6 6 5 6q-12 -6 -24 -1Z","#dc5142")
    s += path("M-36 124L-4 84L29 124Z","#d84a36","#8f402d",3) + path("M-4 86L-14 121H-31Z","#ff9361")
    s += box(-35,121,63,6,2,CREAM,WOOD) + dot(-4,145,15,WHITE,"#ab6135",3)
    s += line("M-4 135v10l7 3",INK,3) + dot(-4,145,2,GOLD)
    return s + door(-4,233) + books(-56,236)


def office():
    s = box(-57,115,125,119,6,"#637985","#394b54",3)
    s += box(-72,121,117,113,4,"#e6dec5","#415961",3)
    s += path("M45 127L68 119V224L45 234Z","#a39985")
    s += path("M-79 131L-65 103H53L76 119L50 131Z","#344656","#314652",3)
    s += path("M-76 127L-64 104H53L47 127Z","#576979")
    s += line("M-76 131H48L74 120","#f5bd61",4)
    for x in range(-57,47,16):
        s += line(f"M{x} 109l-6 14","#718895",3)
    for x in [-56,-28,0,28]:
        s += window(x,143,21,29)
    for x in [55,65]:
        s += box(x,135,6,28,2,GLASS) + box(x,177,6,28,2,GLASS)
    s += box(-71,188,116,39,2,"url(#glass)",INK)
    for x in range(-62,45,17):
        s += line(f"M{x} 189v36",CREAM,3)
    s += box(-82,181,135,12,4,"#42586a",INK) + line("M-78 184H50","#7793a3",3)
    s += door(-18,233,"#455765")
    card = (box(-23,-15,46,30,5,"#324456","#ffdf85",3) + box(-17,-6,10,8,2,GOLD)
            + line("M-16 8h17M6 8h8",WHITE,2) + dot(11,-6,4,"#f4845a") + dot(15,-6,4,GOLD))
    return s + group(card,-14,111,1.18,-10)


def observatory():
    s = box(-78,156,153,77,6,"#bc7050",WOOD,3)
    s += box(-80,152,160,12,3,"#765870",INK) + box(-74,166,145,7,1,"#a55c47")
    for x in (-62,-40,53):
        s += window(x,176,16,28)
    s += path("M-28 158V121A45 45 0 0 1 62 121V158Z","#6b709b","#464862",3)
    s += path("M-25 142V122A43 43 0 0 1 32 83Q-3 90 0 142Z","#9e9fcb")
    s += line("M-18 119Q-16 102 -1 94","#d2cfeb",5)
    s += path("M12 79Q41 88 41 131H19Q19 95 5 81Z","#343d5c")
    s += group(box(-3,-9,51,18,4,"#8ea2b2",INK,3)+box(35,-13,17,26,3,"#56687a",INK,3)
               + box(41,-12,6,24,1,GOLD)+line("M3 -4h28",WHITE,3),30,115,1,-34)
    s += box(-27,137,88,94,5,"#e3a566",WOOD,2)
    s += box(-25,141,67,89,3,"#f8d998") + box(-34,130,102,12,4,"#555674",INK)
    s += line("M-30 133H64","#adb6db",3)
    for x in (-12,9,30,51):
        s += window(x,150,14,22)
    s += door(10,233,"#655066") + books(-58,236)
    laptop = (box(-21,-27,42,28,3,"#b6d5df",INK,2) + box(-17,-23,34,20,1,"#375873")
              + line("M-12 -9l7 -6 6 4 10 -8","#8beac2",3)+box(-25,0,50,5,2,WHITE,INK))
    return s + group(laptop,54,234)


def studio():
    s = box(-75,154,142,78,7,"#fcbe75",WOOD,3) + box(-68,157,115,74,2,"#ffe1a4")
    s += box(42,106,22,50,3,"#d2724b",WOOD) + box(39,102,28,10,3,"#faaf68",WOOD)
    s += path("M-90 166Q-73 155 -60 115Q-56 102 -38 102H40Q55 102 61 119Q71 151 84 165Z","#277873",INK,3)
    s += path("M-88 164Q-70 146 -60 114Q-55 103 -35 103H23Q39 153 58 164Z","#32aa96")
    for y in (117,130,143,155):
        s += line(f"M{-58-(y-117)//2} {y}H{26+(y-117)//2}","#6cd3ac",4)
    s += path("M-41 157v-16a25 25 0 0 1 50 0v16Z","#ffe5a6",WOOD,2)
    s += dot(-16,142,14,GLASS,WHITE,4)+line("M-16 130v24m-12 -12h24",WHITE,3)
    s += window(21,179,49,35) + door(-38,233,"#277873")
    for i in range(8):
        x = -74+i*16
        s += path(f"M{x} 162h16l5 15q-8 13 -16 0Z",CREAM if i%2 else "#f58855",WOOD,1)
    s += line("M-73 162H54","#895336",3)
    robot = (line("M0 -32v-14M-14 -13l-8 -6M14 -13l7 -10",INK,4) + dot(0,-45,4,"#ff8457",INK)
             + box(-12,-21,24,23,6,"#efac3b",INK) + box(-20,-38,40,27,10,WHITE,INK,2.5)
             + box(-15,-33,30,16,7,"#305262") + dot(-7,-25,3,"#80ffe1") + dot(7,-25,3,"#80ffe1")
             + box(-6,-7,12,5,2,WHITE))
    s += group(robot,61,237,1.05)
    s += path("M62 175Q43 175 43 159Q43 143 65 143H77Q94 143 94 159Q94 176 74 175L63 184Z",WHITE,INK,2.5)
    return s + "".join(dot(x,159,3,"#268479") for x in (58,69,80))


def energy():
    s = path("M-76 224L-65 122H-60L-54 224Z",WHITE,"#638391")
    for a in (15,135,255):
        s += group(path("M0 0Q-11 -9 -1 -52Q6 -57 5 -14Z",WHITE,"#638391",2),-63,125,1,a)
    s += dot(-63,125,8,"#98cce0",INK) + dot(-63,125,4,WHITE)
    s += box(-78,176,152,56,6,"#aed7de",INK,3) + box(-82,169,159,13,4,"#457eaf",INK)
    for x in (-62,-43,60):
        s += window(x,190,14,23)
    s += path("M-35 141H57V225Q9 244 -35 225Z","#93bacc","#416389",3)
    s += path("M-33 145H36V232Q3 238 -33 224Z","#f7f2d8")
    s += path("M-42 151Q-35 105 9 105Q57 105 65 151Q17 167 -42 151Z","#417eb6",INK,3)
    s += path("M-39 149Q-30 107 10 107Q32 115 37 152Q3 158 -39 149Z","#70b2e1")
    s += line("M-26 132Q-19 118 -4 116","#b8e4fa",5)
    s += path("M-36 157Q17 170 58 156V182Q7 195 -36 181Z",GLASS,CREAM,3)
    for x in (-23,-6,11,28,45):
        s += line(f"M{x} 163v20",WHITE,3)
    s += door(6,233,"#396491") + dot(6,149,25,"#285e8e",WHITE,4)
    s += path("M11 127L-9 152H3L-1 171L22 143H9Z","#ffda49","#ce882f",1.5)
    return s


BUILDINGS = {"campus": campus, "office": office,
             "observatory": observatory, "studio": studio, "energy": energy}


def draw_building(stop):
    s = oval(3,234,94,11,"#94bf60") + oval(1,233,81,8,"#85a850")
    s += BUILDINGS[stop["building"]]()
    return f'<g transform="translate({stop["x"]} 5) scale(1 .945)">{s}</g>'


def animate(data, attribute, frames):
    """SMIL keyframes use seconds everywhere except at the SVG boundary."""
    duration = data["duration"]
    key_times = ";".join(f"{time / duration:.7f}" for time, value in frames)
    values = ";".join(str(value) for time, value in frames)
    if attribute in ("translate", "rotate"):
        tag = f'animateTransform attributeName="transform" type="{attribute}"'
    else:
        tag = f'animate attributeName="{attribute}"'
    return (f'<{tag} dur="{duration}s" repeatCount="indefinite" '
            f'keyTimes="{key_times}" values="{values}"/>\n')


def build_animation(data):
    # Each leg of the route contains a whole number of strides, ending in neutral pose.
    duration = data["duration"]
    route = [(0, -40)]
    for stop in data["stops"]:
        route.extend((time, stop["x"]) for time in stop["pause"])
    route += [(duration - 2, 1480), (duration - 1.5, 1480), (duration - .5, -40), (duration, -40)]
    positions = []
    poses = [(0, 0)]
    for (t0, x0), (t1, x1) in zip(route, route[1:]):
        moving = x1 > x0
        steps = max(1, round((t1 - t0) / .55)) * 8 if moving else 1
        for i in range(steps):
            x = x0 + (x1 - x0) * i / steps
            positions.append((t0 + (t1-t0)*i/steps, f"{x:.2f} {road_y(x)+20:.1f}"))
            swing = round(math.sin((i+1)*math.pi/4), 3) if moving else 0
            poses.append((t0 + (t1-t0)*(i+1)/steps, swing))
    positions.append((duration, positions[0][1]))
    travel = animate(data, "translate", positions)
    fade = animate(data, "opacity", [(0,0),(.55,1),(duration-2.6,1),(duration-2,0),(duration,0)])
    bob = animate(data, "translate", [(t, f"0 {-2*abs(v):.1f}") for t,v in poses])

    def swing(degrees):
        return animate(data, "rotate", [(t, round(degrees*v,1)) for t,v in poses])

    actor = draw_character(swing, bob)
    return '<g id="traveller">' + travel + fade + group(oval(0,0,24,5,"#d4a565") + actor,0,0,.94) + "</g>"


def highlight(data, stop):
    start, end = stop["pause"]
    opacity = animate(data, "opacity", [(0,0),(start-.18,0),(start+.12,1),
                                        (end-.12,1),(end+.18,0),(data["duration"],0)])
    s = box(-103,342,206,70,15,"none","#ffac21",5)
    s += use("spark",-108,334,1.25) + use("spark",108,334,1.25)
    return f'<g class="highlight" opacity="0">{opacity}{s}</g>'


def draw_sign(data, stop):
    planned = stop["status"] == "planned"
    edge = "#537788" if planned else WOOD
    s = box(-103,346,206,70,15,"#986238",edge,2)
    s += box(-103,342,206,70,15,"#ffd892",edge,3)
    s += box(-99,347,198,60,11,"#fff9e8")
    if planned:
        s += '<rect x="-98" y="347" rx="11" width="196" height="59" stroke="#618399" stroke-width="2" stroke-dasharray="5 5" fill="none"/>'
    for x in (-93,93):
        s += dot(x,378,3,"#ba8852") + dot(x-1,377,1,"#ffe6a2")
    s += highlight(data,stop)
    s += box(-94,323,188,29,14,("#446781" if planned else "#346451"),CREAM,3)
    s += label(0,343,stop["date"],17,700,WHITE)
    s += label(0,375,stop["name"],21,750)
    s += label(0,398,stop["role"],18,600)
    return group(s,stop["x"],0)


def draw_character(swing, bob):
    # Local origin at the feet, facing right.
    skin, hair, outline = "#ffcb91", "#81442b", "#522f25"
    leg = (box(-4,0,8,13,3,"#20605d",outline,1.7)
           + box(-5,9,14,7,3,"#96482e",outline,1.8) + line("M-3 14h10",CREAM,1.8))
    arm = dot(0,13,4.2,skin,outline,1.8) + box(-5,-1,10,12,4,CREAM,outline,1.8)
    body = (path("M-9 -34Q3 -38 9 -33L12 -16Q-1 -12 -12 -16Z",CREAM,outline,2)
            + line("M-5 -28L2 -17","#c57539",3) + path("M-6 -33L4 -24L10 -34","#ed683c",outline,1.5))
    bag = (box(-20,-32,14,19,5,"#e5963d",outline,2)
           + box(-22,-27,11,10,3,"#ffbf55",outline,1.7) + dot(-16,-23,1.6,CREAM))
    head = (oval(-1,-48,22,20,hair,outline,2.5)
            + path("M-11 -52Q17 -66 21 -48C30 -34 12 -28 0 -30Q-16 -30 -11 -52",skin,outline,2)
            + dot(-10,-40,5,skin,outline,1.5)
            + path("M-21 -43Q-31 -53 -20 -60Q-19 -70 -6 -68Q3 -76 14 -66Q26 -65 24 -54"
                   "Q23 -49 15 -51L10 -56Q10 -48 1 -47L0 -53Q-3 -46 -9 -44L-11 -39L-16 -43Z",hair,outline,2)
            + line("M-15 -60Q-12 -64 -7 -63M-3 -64l4 -1","#b96b3c",3)
            + oval(4,-43,2.3,3.6,outline) + oval(17,-44,2,3.4,outline)
            + dot(4,-44,1,WHITE) + oval(0,-38,4,2.3,"#ff916c")
            + line("M9 -38q2 3 5 -1",outline,1.7))
    def limb(part, x, y, angle):
        return group("<g>" + swing(angle) + part + "</g>", x, y)
    lower = limb(leg,5,-16,31) + limb(leg,-5,-16,-31)
    upper = limb(arm,7,-30,-36) + body + bag + limb(arm,-6,-30,36) + head
    return f'<g id="legs">{lower}</g><g id="upper">{bob}{upper}</g>'


def description(data):
    return "Career journey: " + " → ".join(
        f"{p['date']} {p['name']} {p['role']}" for p in data["stops"])


def scene(data):
    stops = data["stops"]
    s = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1440 420" width="1440" height="420" '
         'font-family="system-ui, -apple-system, Arial, sans-serif" stroke-linecap="round" stroke-linejoin="round" '
         'role="img" aria-labelledby="title description">\n'
         f'<title id="title">{escape(data["title"])}</title><desc id="description">{escape(description(data))}</desc>\n')
    s += definitions() + '<g clip-path="url(#frame)">\n' + draw_background(data)
    s += "".join(draw_building(p) for p in stops) + garden(data)
    s += "".join(draw_sign(data,p) for p in stops)
    s += build_animation(data)
    return s + "</g></svg>\n"


def render_fallback(svg, data, preview):
    from PIL import Image
    from playwright.sync_api import sync_playwright

    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome")
        page = browser.new_page(viewport={"width": 1440, "height": 420})
        page.set_content('<style>body{margin:0}svg{display:block;width:100%;height:auto}</style>' + svg)
        page.evaluate("document.querySelector('svg').pauseAnimations()")

        def capture(seconds):
            page.evaluate("t => document.querySelector('svg').setCurrentTime(t)", seconds)
            return Image.open(io.BytesIO(page.screenshot(omit_background=True))).convert("RGBA")

        start, end = data["stops"][len(data["stops"]) // 2]["pause"]
        still = capture((start + end) / 2)
        still.save(ASSETS / "journey-banner-static.png")
        if preview:
            browser.close()
            return

        # A shared palette keeps the scenery steady and allows small GIF frame deltas.
        page.set_viewport_size({"width": 1200, "height": 350})
        sample = capture((start + end) / 2)
        background = capture(0).convert("RGB")
        mask = sample.getchannel("A").point(lambda a: 255 if a < 128 else 0)
        palette = sample.convert("RGB").quantize(colors=255)
        frames, delays = [], []
        delay = 80
        for ms in range(0, data["duration"] * 1000, delay):
            t = ms / 1000
            if any(a+.12 <= t-delay/1000 and t <= b-.12 for a,b in (p["pause"] for p in data["stops"])):
                delays[-1] += delay
                continue
            # Chrome may rasterize static edges slightly differently between paints.
            # Copy only the animated regions over a pristine frame, including during fades.
            shot = capture(t).convert("RGB")
            regions = page.evaluate("""() => Array.from(
                document.querySelectorAll('#traveller, .highlight')
            ).filter(el => Number(getComputedStyle(el).opacity) > 0).map(el => {
                const r = el.getBoundingClientRect()
                return [Math.floor(r.left)-4, Math.floor(r.top)-4,
                        Math.ceil(r.right)+4, Math.ceil(r.bottom)+4]
            })""")
            combined = background.copy()
            for region in regions:
                combined.paste(shot.crop(region), region)
            frame = combined.quantize(palette=palette, dither=Image.Dither.NONE)
            frame.paste(255, mask=mask)
            frames.append(frame)
            delays.append(delay)
        browser.close()
    frames[0].save(ASSETS / "journey-banner.gif", save_all=True, append_images=frames[1:],
                   loop=0, duration=delays, transparency=255, disposal=1, optimize=False)


def update_alt(data):
    import re
    readme = ROOT / "README.md"
    text = readme.read_text(encoding="utf-8")
    alt = description(data).replace("[", r"\[").replace("]", r"\]")
    updated = re.sub(r"^!\[.*?\](?=\(\./assets/journey-banner\.(?:gif|svg)\))",
                     lambda match: f"![{alt}]", text, count=1, flags=re.MULTILINE)
    if updated != text:
        readme.write_text(updated, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preview", action="store_true", help="Render just the static PNG")
    args = parser.parse_args()
    data = load_timeline()
    svg = scene(data)
    ET.fromstring(svg)
    ASSETS.mkdir(exist_ok=True)
    if not args.preview:
        (ASSETS / "journey-banner.svg").write_text(svg, encoding="utf-8")
    render_fallback(svg, data, args.preview)
    if not args.preview:
        update_alt(data)


if __name__ == "__main__":
    main()
