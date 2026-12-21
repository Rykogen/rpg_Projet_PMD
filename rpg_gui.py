import io
import math
import random
import re
import sys
from contextlib import redirect_stdout

import pygame

import rpg_game as g

g.COLORS = False

W, H = 1000, 700
FPS = 60

# colors
PANEL = (26, 32, 28)
EDGE = (64, 78, 66)
TEXT = (228, 234, 226)
DIM = (140, 152, 142)
GREEN = (116, 204, 126)
RED = (228, 98, 92)
YELLOW = (242, 204, 92)
CYAN = (112, 204, 224)
GOLD = (255, 214, 102)
BTN = (46, 92, 64)
BTN_OFF = (44, 48, 46)

MOVE_KEYS = {
    pygame.K_UP: "north", pygame.K_z: "north", pygame.K_w: "north",
    pygame.K_DOWN: "south", pygame.K_s: "south",
    pygame.K_LEFT: "west", pygame.K_q: "west", pygame.K_a: "west",
    pygame.K_RIGHT: "east", pygame.K_d: "east",
}

HERO_POS = (260, 356)
ENEMY_POS = (740, 356)
ENEMY_SCALE = {"Goblin": 1.9, "Wolf": 2.0, "Orc": 1.7, "Skeleton": 1.8, "Dragon": 0.9}

# helpers
FONTS = {}

def load_fonts():
    names = "segoeui,arial,helveticaneue,dejavusans,freesans"
    for key, size, bold in [("sm", 15, False), ("f", 18, False), ("b", 19, True),
                            ("big", 30, True), ("huge", 50, True), ("title", 72, True)]:
        FONTS[key] = pygame.font.SysFont(names, size, bold=bold)

def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))

def shade(c, f):
    return tuple(max(0, min(255, int(v * f))) for v in c)

def txt(surf, s, key, color, pos, anchor="topleft", alpha=None):
    img = FONTS[key].render(str(s), True, color)
    if alpha is not None:
        img.set_alpha(alpha)
    r = img.get_rect(**{anchor: pos})
    surf.blit(img, r)
    return r

def wrap(s, key, width):
    lines, cur = [], ""
    for word in s.split(" "):
        trial = (cur + " " + word).strip()
        if FONTS[key].size(trial)[0] <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines or [""]

def panel(surf, rect, title=None):
    pygame.draw.rect(surf, PANEL, rect, border_radius=10)
    pygame.draw.rect(surf, EDGE, rect, 2, border_radius=10)
    if title:
        txt(surf, title, "sm", DIM, (rect.x + 14, rect.y + 8))

def bar(surf, rect, ratio, color, label=None):
    rect = pygame.Rect(rect)
    ratio = max(0, min(1, ratio))
    pygame.draw.rect(surf, (12, 14, 13), rect, border_radius=6)
    if ratio > 0:
        pygame.draw.rect(surf, color, (rect.x, rect.y, max(6, int(rect.w * ratio)), rect.h), border_radius=6)
    pygame.draw.rect(surf, EDGE, rect, 1, border_radius=6)
    if label:
        txt(surf, label, "sm", (255, 255, 255), rect.center, "center")

def hp_color(ratio):
    return GREEN if ratio > 0.5 else YELLOW if ratio > 0.25 else RED

def capture(fn, *args):
    buf = io.StringIO()
    with redirect_stdout(buf):
        result = fn(*args)
    lines = []
    for raw in buf.getvalue().splitlines():
        t = raw.strip()
        if t and not set(t) <= set("=-"):
            lines.append(t)
    return result, lines

def place_name(place):
    kind = type(place).__name__
    if kind == "Start":
        return "Starting Point"
    if kind == "BossLair":
        return "The King's Lair"
    return re.sub(r"(?<!^)(?=[A-Z])", " ", kind)

def group_items(inventory):
    groups = {}
    for i, it in enumerate(inventory):
        if it.name in groups:
            groups[it.name][1] += 1
        else:
            groups[it.name] = [it.name, 1, i]
    return list(groups.values())

def group_weapons(weapons):
    groups = {}
    for i, w in enumerate(weapons):
        if w.name not in groups:
            groups[w.name] = [w.name, w.damage, i]
    return list(groups.values())

# scenery
FOREST = ((24, 70, 40), (40, 100, 55))
THEMES = {
    "Start":         dict(sky=((250, 214, 150), (160, 205, 175)), ground=(72, 122, 62), tree=FOREST, n=7),
    "Clearing":      dict(sky=((140, 200, 235), (205, 232, 205)), ground=(98, 162, 74), tree=FOREST, n=4, tags={"flowers"}),
    "DarkWoods":     dict(sky=((18, 22, 38), (52, 58, 72)), ground=(26, 34, 30), tree=((12, 20, 18), (24, 36, 32)), n=10, tags={"mist"}),
    "TallTrees":     dict(sky=((60, 100, 82), (120, 170, 122)), ground=(50, 90, 50), tree=FOREST, n=8, tags={"tall"}),
    "WetCave":       dict(sky=((24, 34, 50), (44, 60, 78)), ground=(44, 54, 64), tags={"cave", "drops"}),
    "Stream":        dict(sky=((160, 210, 235), (208, 232, 220)), ground=(88, 142, 80), tree=FOREST, n=5, tags={"stream"}),
    "CollapsedCave": dict(sky=((50, 42, 38), (80, 70, 62)), ground=(72, 62, 54), tags={"cave", "rubble"}),
    "HollowOak":     dict(sky=((224, 192, 142), (172, 192, 142)), ground=(88, 112, 58), tree=FOREST, n=4, tags={"oak"}),
    "Marsh":         dict(sky=((122, 142, 122), (172, 182, 152)), ground=(72, 88, 58), tree=((50, 70, 46), (70, 94, 58)), n=4, tags={"marsh", "mist"}),
    "Pond":          dict(sky=((104, 124, 134), (162, 172, 162)), ground=(62, 82, 66), tree=FOREST, n=5, tags={"pond"}),
    "BossLair":      dict(sky=((38, 6, 10), (124, 32, 22)), ground=(34, 14, 14), tags={"lair"}),
}
_scene_cache = {}

def draw_tree(surf, x, base, height, cols):
    dark, light = cols
    tw = max(3, int(height * 0.09))
    pygame.draw.rect(surf, (74, 52, 34), (x - tw // 2, base - int(height * 0.25), tw, int(height * 0.25)))
    for i in range(3):
        half = height * (0.21 + 0.06 * i)
        y_top = base - height + i * height * 0.22
        y_bot = y_top + height * 0.45
        pygame.draw.polygon(surf, dark if i % 2 == 0 else light,
                            [(x, y_top), (x - half, y_bot), (x + half, y_bot)])

def render_scene(kind, size):
    w, h = size
    th = THEMES[kind]
    tags = th.get("tags", set())
    rnd = random.Random(kind)
    surf = pygame.Surface(size)
    hor = int(h * 0.62)

    top, bot = th["sky"]
    for y in range(h):
        pygame.draw.line(surf, lerp(top, bot, min(1, y / hor)), (0, y), (w, y))
    ground = th["ground"]
    for y in range(hor, h):
        pygame.draw.line(surf, lerp(ground, shade(ground, 0.55), (y - hor) / (h - hor)), (0, y), (w, y))

    if "lair" in tags:
        pts, x = [(0, hor)], 0
        while x < w:
            x += rnd.randint(40, 90)
            pts.append((x, hor - rnd.randint(40, 170)))
            x += rnd.randint(30, 70)
            pts.append((x, hor - rnd.randint(0, 30)))
        pts.append((w, hor))
        pygame.draw.polygon(surf, (20, 6, 8), pts)
        glow = pygame.Surface(size, pygame.SRCALPHA)
        pygame.draw.circle(glow, (255, 80, 30, 55), (w // 2, hor - 30), int(h * 0.45))
        surf.blit(glow, (0, 0))
        for dx in (-26, 26):
            pygame.draw.ellipse(surf, (255, 200, 40), (w // 2 + dx - 11, hor - 62, 22, 10))
        for _ in range(45):
            pygame.draw.circle(surf, (255, rnd.randint(90, 170), 40), (rnd.randint(0, w), rnd.randint(0, h)), rnd.randint(1, 2))
    elif "cave" in tags:
        pygame.draw.ellipse(surf, shade(top, 0.4), (w * 0.22, hor - 160, w * 0.56, 230))
        x = 0
        while x < w:
            bw, bh = rnd.randint(30, 70), rnd.randint(30, 110)
            pygame.draw.polygon(surf, shade(top, 0.6), [(x, 0), (x + bw, 0), (x + bw // 2, bh)])
            x += bw - rnd.randint(0, 15)
        if "rubble" in tags:
            for _ in range(14):
                bx, by, r = rnd.randint(0, w), rnd.randint(hor, h - 10), rnd.randint(14, 38)
                pts = [(bx + math.cos(a) * r * rnd.uniform(0.7, 1.1), by + math.sin(a) * r * 0.7 * rnd.uniform(0.7, 1.1))
                       for a in [i * math.pi / 3 for i in range(6)]]
                pygame.draw.polygon(surf, rnd.choice([(92, 82, 74), (110, 98, 88), (70, 62, 56)]), pts)
        if "drops" in tags:
            for _ in range(18):
                dx, dy = rnd.randint(0, w), rnd.randint(30, hor)
                pygame.draw.ellipse(surf, (140, 190, 235), (dx, dy, 5, 9))
            pygame.draw.ellipse(surf, (60, 100, 150), (w * 0.3, h * 0.82, w * 0.4, 36))
    else:
        if "stream" in tags:
            up = [(x, hor + 40 + int(math.sin(x / 60) * 10)) for x in range(0, w + 20, 20)]
            dn = [(x, hor + 95 + int(math.sin(x / 60 + 1) * 10)) for x in range(w, -20, -20)]
            pygame.draw.polygon(surf, (70, 140, 204), up + dn)
            for k in range(3):
                pygame.draw.lines(surf, (180, 220, 245), False,
                                  [(x, hor + 55 + k * 14 + int(math.sin(x / 40 + k) * 5)) for x in range(0, w, 15)], 2)
        if "pond" in tags:
            pygame.draw.ellipse(surf, (46, 74, 70), (w * 0.28 - 6, hor + 26, w * 0.44 + 12, h * 0.27 + 12))
            pygame.draw.ellipse(surf, (66, 104, 112), (w * 0.28, hor + 32, w * 0.44, h * 0.27))
            for _ in range(6):
                pygame.draw.ellipse(surf, (70, 130, 70), (w * 0.3 + rnd.random() * w * 0.34, hor + 50 + rnd.random() * h * 0.18, 26, 12))
        if "marsh" in tags:
            for _ in range(6):
                pygame.draw.ellipse(surf, (58, 76, 52), (rnd.randint(0, w - 120), rnd.randint(hor + 10, h - 40), rnd.randint(90, 170), 34))
        if "flowers" in tags:
            for _ in range(60):
                pygame.draw.circle(surf, rnd.choice([(240, 120, 150), (250, 230, 110), (255, 255, 255)]),
                                   (rnd.randint(0, w), rnd.randint(hor + 10, h - 6)), 3)

        cols, n = th["tree"], th["n"]
        tall = "tall" in tags
        for i in range(n):
            x = int((i + rnd.random() * 0.8) * w / n)
            draw_tree(surf, x, hor + 8, int(h * (0.44 if tall else 0.32)), (shade(cols[0], 0.8), shade(cols[1], 0.8)))
        if "oak" in tags:
            ox, base = int(w * 0.72), h - 20
            pygame.draw.rect(surf, (88, 62, 40), (ox - 50, base - int(h * 0.55), 100, int(h * 0.55)), border_radius=14)
            pygame.draw.ellipse(surf, (26, 16, 10), (ox - 24, base - int(h * 0.38), 48, 80))
            for cx_, cy_, r in [(0, -0.7, 95), (-80, -0.62, 70), (80, -0.62, 70), (0, -0.55, 70)]:
                pygame.draw.circle(surf, (50, 100, 52), (ox + cx_, base + int(h * cy_)), r)
        for x in (0.04, 0.13, 0.89, 0.97):
            draw_tree(surf, int(w * x), h - 8, int(h * (1.1 if tall else 0.85)), cols)
        if "mist" in tags:
            fog = pygame.Surface(size, pygame.SRCALPHA)
            for _ in range(7):
                pygame.draw.ellipse(fog, (235, 240, 235, 38), (rnd.randint(-80, w - 100), rnd.randint(hor - 40, h - 60), 320, 70))
            surf.blit(fog, (0, 0))
    return surf

def get_scene(kind, size):
    key = (kind, size)
    if key not in _scene_cache:
        _scene_cache[key] = render_scene(kind, size)
    return _scene_cache[key]

def shadow(surf, cx, cy, w):
    sh = pygame.Surface((w, int(w * 0.22)), pygame.SRCALPHA)
    pygame.draw.ellipse(sh, (0, 0, 0, 90), sh.get_rect())
    surf.blit(sh, (cx - w // 2, cy - int(w * 0.11)))

# characters
def draw_hero(surf, cx, cy, weapon, s=1.5):
    def rect(col, dx, dy, w, h, r=0):
        pygame.draw.rect(surf, col, (cx + dx * s, cy + dy * s, w * s, h * s), border_radius=int(r * s))

    def line(col, a, b, w=3):
        pygame.draw.line(surf, col, (cx + a[0] * s, cy + a[1] * s), (cx + b[0] * s, cy + b[1] * s), max(1, int(w * s)))

    skin = (236, 190, 150)
    shadow(surf, cx, cy, int(70 * s))
    rect((84, 60, 40), -11, -24, 9, 24)
    rect((84, 60, 40), 2, -24, 9, 24)
    rect((54, 110, 70), -16, -56, 32, 36, 6)
    rect((120, 80, 40), -16, -38, 32, 5)
    pygame.draw.circle(surf, skin, (cx, cy - 68 * s), 14 * s)
    pygame.draw.circle(surf, (96, 60, 34), (cx, cy - 71 * s), 14 * s, draw_top_left=True, draw_top_right=True)
    pygame.draw.circle(surf, (30, 30, 30), (cx + 5 * s, cy - 67 * s), max(1, 1.8 * s))
    hand = (24, -40)
    line(skin, (14, -50), hand, 6)
    if weapon == "Knife":
        line((205, 210, 222), hand, (36, -62), 3)
    elif weapon == "Axe":
        line((120, 84, 50), hand, (42, -92), 4)
        pygame.draw.polygon(surf, (170, 176, 186), [(cx + 42 * s, cy - 94 * s), (cx + 64 * s, cy - 100 * s),
                                                    (cx + 60 * s, cy - 72 * s), (cx + 44 * s, cy - 80 * s)])
    elif weapon == "Legendary Sword":
        glow = pygame.Surface((int(120 * s), int(120 * s)), pygame.SRCALPHA)
        pygame.draw.circle(glow, (255, 220, 100, 60), glow.get_rect().center, int(52 * s))
        surf.blit(glow, (cx + 16 * s - 8, cy - 130 * s))
        line((255, 226, 120), hand, (52, -106), 5)
        line((150, 100, 40), (18, -48), (36, -44), 4)
    else:
        line((218, 224, 238), hand, (46, -92), 4)
        line((140, 100, 50), (17, -47), (34, -46), 4)

def draw_enemy(surf, name, cx, cy, s):
    def circ(col, dx, dy, r):
        pygame.draw.circle(surf, col, (int(cx + dx * s), int(cy + dy * s)), max(1, int(r * s)))

    def rect(col, dx, dy, w, h, r=0):
        pygame.draw.rect(surf, col, (int(cx + dx * s), int(cy + dy * s), max(1, int(w * s)), max(1, int(h * s))), border_radius=int(r * s))

    def ell(col, dx, dy, w, h):
        pygame.draw.ellipse(surf, col, (int(cx + dx * s), int(cy + dy * s), max(1, int(w * s)), max(1, int(h * s))))

    def poly(col, pts):
        pygame.draw.polygon(surf, col, [(cx + px * s, cy + py * s) for px, py in pts])

    def line(col, a, b, w=3):
        pygame.draw.line(surf, col, (cx + a[0] * s, cy + a[1] * s), (cx + b[0] * s, cy + b[1] * s), max(1, int(w * s)))

    shadow(surf, cx, cy, int((160 if name == "Dragon" else 90) * s))
    if name == "Goblin":
        skin = (112, 176, 82)
        rect((70, 50, 30), -14, -28, 10, 28)
        rect((70, 50, 30), 4, -28, 10, 28)
        rect((120, 84, 50), -20, -66, 40, 42, 8)
        line(skin, (-20, -58), (-34, -36), 7)
        line(skin, (20, -58), (34, -38), 7)
        line((205, 205, 215), (34, -38), (46, -64), 4)
        poly(skin, [(-14, -84), (-42, -92), (-16, -70)])
        poly(skin, [(14, -84), (42, -92), (16, -70)])
        circ(skin, 0, -80, 18)
        for dx in (-7, 7):
            circ((255, 232, 80), dx, -82, 4)
            circ((20, 20, 20), dx, -82, 1.6)
        rect((50, 24, 24), -7, -70, 14, 3)
    elif name == "Wolf":
        fur, dark = (122, 124, 134), (84, 86, 96)
        for dx in (-42, -26, 14, 30):
            rect(dark, dx, -34, 10, 34)
        ell(fur, -50, -76, 104, 48)
        poly(fur, [(46, -58), (86, -92), (74, -50)])
        poly(fur, [(-70, -94), (-62, -118), (-50, -94)])
        ell(fur, -82, -100, 46, 38)
        poly(fur, [(-78, -90), (-116, -74), (-78, -66)])
        circ((20, 20, 24), -116, -74, 4)
        circ((255, 80, 50), -66, -88, 4)
        poly((250, 250, 250), [(-100, -70), (-96, -62), (-92, -70)])
    elif name == "Orc":
        skin = (82, 124, 66)
        rect((60, 45, 30), -22, -34, 16, 34)
        rect((60, 45, 30), 6, -34, 16, 34)
        line(skin, (-30, -76), (-48, -44), 11)
        line(skin, (30, -76), (48, -48), 11)
        line((112, 82, 50), (48, -48), (62, -112), 9)
        circ((92, 66, 42), 62, -116, 13)
        rect((104, 72, 52), -30, -90, 60, 58, 10)
        rect((70, 50, 34), -30, -50, 60, 6)
        circ(skin, 0, -106, 23)
        for dx in (-8, 8):
            circ((255, 90, 60), dx, -108, 3.5)
        line((30, 40, 24), (-14, -116), (-3, -112), 4)
        line((30, 40, 24), (14, -116), (3, -112), 4)
        poly((245, 245, 235), [(-11, -96), (-15, -80), (-5, -94)])
        poly((245, 245, 235), [(11, -96), (15, -80), (5, -94)])
    elif name == "Skeleton":
        bone = (232, 230, 216)
        line(bone, (-8, 0), (-8, -40), 6)
        line(bone, (8, 0), (8, -40), 6)
        line(bone, (0, -42), (0, -84), 6)
        for i in range(4):
            line(bone, (-18, -76 + i * 9), (18, -76 + i * 9), 4)
        line(bone, (-18, -78), (-34, -46), 5)
        line(bone, (18, -78), (34, -52), 5)
        line((190, 196, 210), (34, -52), (52, -100), 4)
        circ(bone, 0, -96, 17)
        rect(bone, -10, -84, 20, 10, 3)
        for dx in (-6, 6):
            circ((24, 24, 28), dx, -98, 4)
        line((60, 60, 60), (-6, -80), (6, -80), 2)
    elif name == "Dragon":
        red, dark, belly = (170, 40, 38), (112, 22, 28), (224, 174, 92)
        poly(dark, [(10, -140), (60, -230), (100, -205), (132, -250), (166, -180), (70, -128)])
        poly(red, [(70, -110), (190, -60), (214, -92), (196, -36), (60, -56)])
        rect(dark, -52, -62, 26, 62, 6)
        rect(dark, 22, -62, 26, 62, 6)
        ell(red, -86, -156, 180, 104)
        ell(belly, -62, -128, 104, 66)
        poly(red, [(-70, -120), (-118, -210), (-76, -224), (-30, -132)])
        ell(red, -160, -236, 96, 52)
        poly(red, [(-150, -226), (-190, -200), (-130, -194)])
        poly((235, 225, 200), [(-120, -246), (-98, -280), (-100, -240)])
        circ((255, 220, 60), -126, -222, 6)
        circ((30, 10, 10), -126, -222, 2.4)
        circ((20, 10, 10), -186, -204, 3)
    else:
        circ((150, 80, 160), 0, -40, 40)

# game
class Game:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("The Forest - RPG")
        self.screen = pygame.display.set_mode((W, H))
        self.clock = pygame.time.Clock()
        load_fonts()
        self.state = "menu"
        self.name_text = ""
        self.toast = None
        self.floaters = []
        self.banner = None
        self.log = []
        self.hit_until = {"hero": 0, "enemy": 0}
        self.now = 0
        self.click = None
        self.mouse = (0, 0)
        self.hero = self.map = self.place = self.previous = None
        self.enemy = self.saved_stats = None
        self.phase = ""
        self.enemy_at = 0
        self.is_boss = False
        self.result = ""
        self.visited = set()

    def classify(self, t):
        if "damage" in t.lower() or "attacks" in t.lower():
            return RED
        if t.startswith(("You drink", "Attack increased", "Defense increased", "Equipped", "You found", "HP restored")) or "added to" in t:
            return GREEN
        if t.startswith(("You escaped", "Nothing happens")):
            return YELLOW
        return TEXT

    def add_log(self, lines, color=None):
        if isinstance(lines, str):
            lines = [lines]
        for t in lines:
            self.log.append((t, color or self.classify(t)))
        del self.log[:-100]

    def add_combat_log(self, lines, attacker_is_hero):
        for t in lines:
            low = t.lower()
            if "attacks" in low:
                color = GREEN if attacker_is_hero else RED
            elif "damage" in low:
                color = YELLOW if attacker_is_hero else RED
            elif "hp" in low:
                color = DIM
            else:
                color = TEXT
            self.log.append((t, color))
        del self.log[:-100]

    def float(self, text, x, y, color):
        self.floaters.append(dict(text=text, x=x, y=y, color=color, born=self.now, life=1000))

    def hit(self, who, dmg):
        self.hit_until[who] = self.now + 320
        x = HERO_POS[0] if who == "hero" else ENEMY_POS[0]
        self.float(f"-{dmg}", x, 230, RED if who == "hero" else YELLOW)

    def new_game(self, name):
        name = name or "Bob"
        self.hero = g.player(name, 100, 20, 10, 1)
        self.map = g.Map()
        self.place = self.map.places[0]
        self.previous = None
        self.visited = {(0, 0)}
        self.log = []
        self.add_log(f"{name}, you wake up in the middle of a forest.")
        self.add_log("Your bag contains only one item: a knife.")
        self.add_log("Gain XP, find new weapons and beat the boss to escape.", YELLOW)
        self.add_log(self.place.description, CYAN)
        self.state = "explore"

    def try_move(self, command):
        try:
            new_place = self.map.move(self.place, command)
        except ValueError:
            return
        if new_place is None:
            self.add_log("Trees block your way.", YELLOW)
            return
        self.previous, self.place = self.place, new_place
        self.visited.add((new_place.x, new_place.y))
        if isinstance(new_place, g.BossLair):
            for sentence in new_place.description.split(". "):
                self.add_log(sentence.rstrip(".") + ".", RED)
        else:
            self.add_log(new_place.description, CYAN)
        self.random_event()

    def random_event(self):
        place, hero = self.place, self.hero
        if isinstance(place, g.BossLair):
            self.start_combat(g.boss("Dragon", 300, 40, 25, 10, 500), "You found the final boss!")
            return
        if not place.random_events:
            return
        roll = random.randint(1, 100)
        cx, cy = 330, 150
        if roll <= 40:
            enemy = g.generate_monster()
            self.start_combat(enemy, f"A wild {enemy.name} appears!")
        elif roll <= 70:
            found = g.generate_item()
            hero.add_item(found)
            self.add_log(f"You found: {found.name}", GREEN)
            self.float("+ " + found.name, cx, cy, GREEN)
        elif roll <= 90:
            found = g.generate_weapon()
            self.add_log(f"You found a weapon: {found.name} (damage +{found.damage})", GREEN)
            self.float("+ " + found.name, cx, cy, GOLD)
            _, lines = capture(self.take_weapon, found)
            self.add_log(lines)
        else:
            self.add_log("Nothing happens. Keep exploring!", DIM)

    def take_weapon(self, w):
        hero = self.hero
        hero.weapons.append(w)
        if w.damage > hero.equipped_weapon.damage:
            hero.equipped_weapon = w
            print(f"You equip {w.name} (damage {w.damage}).")
        else:
            print(f"{w.name} goes in your bag (you keep {hero.equipped_weapon.name}).")

    def start_combat(self, enemy, text):
        self.enemy = enemy
        self.saved_stats = (self.hero.attack, self.hero.defense)
        self.is_boss = isinstance(enemy, g.boss)
        self.add_log("---", DIM)
        self.add_log(text, RED if self.is_boss else YELLOW)
        self.add_log(f"COMBAT : {enemy.name} (Lv {enemy.level})  HP {enemy.hp}  ATK {enemy.attack}  DEF {enemy.defense}", YELLOW)
        self.phase = "intro"
        self.state = "combat"

    def combat_attack(self):
        before = self.enemy.hp
        _, lines = capture(self.hero.attack_target, self.enemy)
        self.add_combat_log(lines, attacker_is_hero=True)
        self.hit("enemy", before - self.enemy.hp)
        self.end_player_turn()

    def use_item(self, index):
        hero = self.hero
        before = hero.hp
        ok, lines = capture(hero.use_item, index)
        self.add_log(lines)
        if not ok:
            return
        if hero.hp > before:
            self.float(f"+{hero.hp - before}", HERO_POS[0], 230, GREEN)
        else:
            self.float("Boost!", HERO_POS[0], 230, CYAN)
        self.end_player_turn()

    def end_player_turn(self):
        if self.enemy.is_alive():
            self.phase = "enemy_wait"
            self.enemy_at = self.now + 800
        else:
            self.end_combat("victory")

    def enemy_turn(self):
        hero = self.hero
        before = hero.hp
        _, lines = capture(self.enemy.attack_target, hero)
        self.add_combat_log(lines, attacker_is_hero=False)
        self.hit("hero", before - hero.hp)
        if hero.is_alive():
            self.phase = "player"
        else:
            self.end_combat("defeat")

    def end_combat(self, result):
        hero = self.hero
        hero.attack, hero.defense = self.saved_stats
        if result == "escape":
            self.add_log("You escaped!", YELLOW)
            if isinstance(self.place, g.BossLair) and self.previous is not None:
                self.add_log("You run back out of the lair...", YELLOW)
                self.place = self.previous
                self.add_log(self.place.description, CYAN)
            self.state = "explore"
        elif result == "victory":
            self.add_log(f"VICTORY! You defeated {self.enemy.name}.", GREEN)
            level_before = hero.level
            _, lines = capture(hero.gain_xp, self.enemy.xp_reward)
            self.add_log(lines, GOLD)
            if hero.level > level_before:
                self.banner = (f"LEVEL UP!   Level {hero.level}", self.now + 2800)
                self.float("LEVEL UP!", HERO_POS[0], 200, GOLD)
            self.phase = "victory"
        else:
            self.add_log("DEFEAT...", RED)
            self.phase = "defeat"

    def leave_combat(self):
        if self.phase == "victory":
            if self.is_boss:
                self.result, self.state = "win", "end"
            else:
                self.state = "explore"
        elif self.phase == "defeat":
            self.result, self.state = "defeat", "end"

    # events
    def on_key(self, e):
        s = self.state
        if s == "name":
            if e.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                self.new_game(self.name_text.strip())
            elif e.key == pygame.K_ESCAPE:
                self.state = "menu"
            elif e.key == pygame.K_BACKSPACE:
                self.name_text = self.name_text[:-1]
            elif e.unicode and e.unicode.isprintable() and len(self.name_text) < 14:
                self.name_text += e.unicode
        elif s == "explore":
            if e.key in MOVE_KEYS:
                self.try_move(MOVE_KEYS[e.key])
            elif e.key == pygame.K_ESCAPE:
                self.state = "menu"
        elif s == "combat":
            if e.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                if self.phase == "intro":
                    self.phase = "player"
                elif self.phase in ("victory", "defeat"):
                    self.leave_combat()
        elif s in ("about", "end") and e.key in (pygame.K_ESCAPE, pygame.K_RETURN):
            self.state = "menu"

    def update(self):
        self.now = pygame.time.get_ticks()
        self.floaters = [f for f in self.floaters if self.now - f["born"] < f["life"]]
        if self.state == "combat" and self.phase == "enemy_wait" and self.now >= self.enemy_at:
            self.enemy_turn()

    # widgets
    def button(self, rect, label, enabled=True, color=BTN, font="b"):
        rect = pygame.Rect(rect)
        hover = enabled and rect.collidepoint(self.mouse)
        col = BTN_OFF if not enabled else (lerp(color, (255, 255, 255), 0.18) if hover else color)
        pygame.draw.rect(self.screen, col, rect, border_radius=8)
        pygame.draw.rect(self.screen, GOLD if hover else EDGE, rect, 2, border_radius=8)
        txt(self.screen, label, font, TEXT if enabled else DIM, rect.center, "center")
        if enabled and self.click and rect.collidepoint(self.click):
            self.click = None
            return True
        return False

    def draw_log(self, rect):
        panel(self.screen, rect, "Journal")
        line_h = 22
        inner_w = rect.w - 28
        rows = []
        for t, c in self.log[-40:]:
            for seg in wrap(t, "f", inner_w):
                rows.append((seg, c))
        top = rect.y + 32
        max_rows = (rect.h - 40) // line_h
        rows = rows[-max_rows:]
        for i, (seg, c) in enumerate(rows):
            fade = 0.5 + 0.5 * (i + 1) / len(rows)
            txt(self.screen, seg, "f", lerp(PANEL, c, fade), (rect.x + 14, top + i * line_h))

    def draw_floaters(self):
        for f in self.floaters:
            age = self.now - f["born"]
            a = max(0, 255 - int(255 * age / f["life"]))
            y = f["y"] - age * 0.05
            txt(self.screen, f["text"], "big", (0, 0, 0), (f["x"] + 2, y + 2), "center", a)
            txt(self.screen, f["text"], "big", f["color"], (f["x"], y), "center", a)

    def draw_banner(self):
        if self.banner and self.now < self.banner[1] and self.state != "menu":
            band = pygame.Surface((W, 96), pygame.SRCALPHA)
            band.fill((0, 0, 0, 175))
            self.screen.blit(band, (0, 300))
            txt(self.screen, self.banner[0], "huge", GOLD, (W // 2, 348), "center")

    def draw_topbar(self, label, color, with_menu=True):
        txt(self.screen, "THE FOREST", "big", GOLD, (20, 10))
        txt(self.screen, label, "b", color, (210, 17))
        if with_menu and self.button((880, 10, 100, 34), "Menu", font="f"):
            self.state = "menu"

    def draw(self):
        self.screen.fill((14, 18, 16))
        {"menu": self.draw_menu, "name": self.draw_name, "about": self.draw_about,
         "explore": self.draw_explore, "combat": self.draw_combat, "end": self.draw_end}[self.state]()
        self.draw_floaters()
        self.draw_banner()

    def backdrop(self, kind, alpha=130):
        self.screen.blit(get_scene(kind, (W, H)), (0, 0))
        veil = pygame.Surface((W, H), pygame.SRCALPHA)
        veil.fill((0, 0, 0, alpha))
        self.screen.blit(veil, (0, 0))

    # screens
    def draw_menu(self):
        self.backdrop("Start")
        txt(self.screen, "THE FOREST", "title", GOLD, (W // 2, 140), "center")
        txt(self.screen, "A turn-based RPG  -  find weapons, gain XP, beat the boss", "f", TEXT, (W // 2, 200), "center")
        x = W // 2 - 170
        if self.button((x, 260, 340, 52), "Create New Game"):
            self.name_text = ""
            self.state = "name"
        if self.button((x, 328, 340, 52), "Load Saved Game"):
            self.toast = ("Coming version!", self.now + 1800)
        if self.button((x, 396, 340, 52), "About"):
            self.state = "about"
        if self.button((x, 464, 340, 52), "Exit", color=(110, 46, 46)):
            pygame.quit()
            sys.exit()
        if self.toast and self.now < self.toast[1]:
            txt(self.screen, self.toast[0], "b", YELLOW, (W // 2, 545), "center")
        txt(self.screen, "ZQSD / arrows to move  |  Mouse to fight", "sm", DIM, (W // 2, H - 28), "center")

    def draw_name(self):
        self.backdrop("Start", 150)
        box = pygame.Rect(W // 2 - 260, 210, 520, 250)
        panel(self.screen, box)
        txt(self.screen, "Enter your name", "big", GOLD, (box.centerx, box.y + 42), "center")
        field = pygame.Rect(box.x + 60, box.y + 82, box.w - 120, 46)
        pygame.draw.rect(self.screen, (12, 14, 13), field, border_radius=8)
        pygame.draw.rect(self.screen, GOLD, field, 2, border_radius=8)
        shown = self.name_text + ("|" if (self.now // 500) % 2 == 0 else "")
        if self.name_text or shown:
            txt(self.screen, shown, "big", TEXT, (field.x + 14, field.y + 6))
        if not self.name_text:
            txt(self.screen, "Bob", "big", (80, 90, 82), (field.x + 30, field.y + 6))
        txt(self.screen, "Press Enter to start (empty = Bob)", "sm", DIM, (box.centerx, box.y + 146), "center")
        if self.button((box.x + 60, box.y + 176, 180, 44), "Start"):
            self.new_game(self.name_text.strip())
        if self.button((box.right - 240, box.y + 176, 180, 44), "Back", color=(70, 74, 72)):
            self.state = "menu"

    def draw_about(self):
        self.backdrop("Start", 170)
        box = pygame.Rect(W // 2 - 340, 90, 680, 520)
        panel(self.screen, box)
        txt(self.screen, "About", "huge", GOLD, (box.centerx, box.y + 50), "center")
        y = box.y + 100
        story = ("You are Bob. You wake up in the middle of a forest with a bag containing only a knife. "
                 "Gain XP, find new weapons and beat the boss to escape the forest.")
        for seg in wrap(story, "f", box.w - 80):
            txt(self.screen, seg, "f", TEXT, (box.x + 40, y))
            y += 26
        y += 14
        txt(self.screen, "Controls", "b", CYAN, (box.x + 40, y))
        y += 32
        for t in ["Move : Z Q S D, arrow keys, or the N / W / S / E buttons",
                  "Each new place may hold a monster, an item, a weapon... or nothing",
                  "Combat : Attack, use an item (boosts last until the end of the fight) or escape",
                  "Click a weapon in the side panel to equip it",
                  "Esc : back to the menu"]:
            for seg in wrap("-  " + t, "f", box.w - 80):
                txt(self.screen, seg, "f", TEXT, (box.x + 40, y))
                y += 26
        if self.button((box.centerx - 90, box.bottom - 70, 180, 44), "Back"):
            self.state = "menu"

    # explore
    def draw_stats(self, rect):
        h = self.hero
        panel(self.screen, rect)
        txt(self.screen, h.name, "b", TEXT, (rect.x + 14, rect.y + 10))
        txt(self.screen, f"Level {h.level}", "b", CYAN, (rect.right - 14, rect.y + 10), "topright")
        r = h.hp / h.max_hp
        bar(self.screen, (rect.x + 14, rect.y + 42, rect.w - 28, 20), r, hp_color(r), f"HP  {h.hp} / {h.max_hp}")
        bar(self.screen, (rect.x + 14, rect.y + 70, rect.w - 28, 16), h.xp / h.xp_required, (110, 140, 230), f"XP  {h.xp} / {h.xp_required}")
        w = h.equipped_weapon
        txt(self.screen, f"Attack   {h.attack}  (+{w.damage})", "f", TEXT, (rect.x + 14, rect.y + 100))
        txt(self.screen, f"Defense  {h.defense}", "f", TEXT, (rect.x + 14, rect.y + 124))
        txt(self.screen, f"Weapon   {w.name}", "f", GOLD, (rect.x + 14, rect.y + 148))

    def draw_minimap(self, rect):
        panel(self.screen, rect, "Map")
        cell = 36
        ox, oy = rect.x + 16, rect.y + 34
        for gx in range(-2, 3):
            for gy in range(-1, 4):
                px, py = ox + (gx + 2) * cell, oy + (3 - gy) * cell
                r = pygame.Rect(px, py, cell - 3, cell - 3)
                place = self.map.get_place(gx, gy)
                if place and (gx, gy) in self.visited:
                    ground = THEMES[type(place).__name__]["ground"]
                    pygame.draw.rect(self.screen, lerp(ground, (255, 255, 255), 0.2), r, border_radius=5)
                else:
                    pygame.draw.rect(self.screen, (34, 40, 36), r, border_radius=5)
                if place is self.place:
                    pygame.draw.rect(self.screen, GOLD, r, 3, border_radius=5)
                    pygame.draw.circle(self.screen, GOLD, r.center, 6)
        tx = rect.x + 16 + 5 * cell + 14
        txt(self.screen, "You are here", "sm", DIM, (tx, rect.y + 40))
        for i, seg in enumerate(wrap(place_name(self.place), "b", rect.right - tx - 10)):
            txt(self.screen, seg, "b", CYAN, (tx, rect.y + 62 + i * 24))
        txt(self.screen, f"Explored {len(self.visited)} / {len(self.map.places)}", "sm", DIM, (tx, rect.y + 150))

    def draw_inventory(self, rect):
        hero = self.hero
        panel(self.screen, rect, "Weapons (click to equip)")
        for i, (name, dmg, idx) in enumerate(group_weapons(hero.weapons)):
            r = pygame.Rect(rect.x + 12 + (i % 2) * 150, rect.y + 30 + (i // 2) * 32, 144, 28)
            equipped = hero.equipped_weapon.name == name
            if self.button(r, f"{name} +{dmg}", color=(80, 66, 30) if equipped else (40, 56, 46), font="sm"):
                _, lines = capture(hero.equip_weapon, idx)
                self.add_log(lines)
        txt(self.screen, "Items (used during combat)", "sm", DIM, (rect.x + 14, rect.y + 96))
        groups = group_items(hero.inventory)
        if not groups:
            txt(self.screen, "empty", "f", DIM, (rect.x + 14, rect.y + 120))
        for i, (name, count, _) in enumerate(groups[:4]):
            txt(self.screen, f"{name}  x{count}", "f", TEXT, (rect.x + 14, rect.y + 118 + i * 21))

    def draw_explore(self):
        self.draw_topbar(place_name(self.place), CYAN)
        scene = pygame.Rect(20, 56, 620, 340)
        kind = type(self.place).__name__
        self.screen.blit(get_scene(kind, scene.size), scene.topleft)
        pygame.draw.rect(self.screen, EDGE, scene, 2)
        bob = int(math.sin(self.now / 320) * 3)
        draw_hero(self.screen, scene.centerx, scene.y + 300 + bob, self.hero.equipped_weapon.name, 1.55)
        txt(self.screen, "Move: Z Q S D / arrows   -   Esc: menu", "sm", (255, 255, 255), (scene.x + 12, scene.bottom - 24))
        bx, by = scene.right - 136, scene.bottom - 92
        for label, cmd, (dx, dy) in [("N", "north", (44, 0)), ("W", "west", (0, 44)), ("S", "south", (44, 44)), ("E", "east", (88, 44))]:
            if self.button((bx + dx, by + dy, 40, 40), label, color=(30, 60, 44)):
                self.try_move(cmd)
        self.draw_log(pygame.Rect(20, 408, 620, 276))
        self.draw_stats(pygame.Rect(660, 56, 320, 176))
        self.draw_minimap(pygame.Rect(660, 244, 320, 222))
        self.draw_inventory(pygame.Rect(660, 478, 320, 206))

    # combat
    def draw_fighter_card(self, rect, name, level, hp, max_hp, extra, name_color=TEXT):
        card = pygame.Surface(rect.size, pygame.SRCALPHA)
        pygame.draw.rect(card, (8, 10, 9, 170), card.get_rect(), border_radius=10)
        self.screen.blit(card, rect.topleft)
        txt(self.screen, name, "b", name_color, (rect.x + 12, rect.y + 8))
        txt(self.screen, f"Lv {level}", "b", CYAN, (rect.right - 12, rect.y + 8), "topright")
        r = hp / max_hp
        bar(self.screen, (rect.x + 12, rect.y + 36, rect.w - 24, 18), r, hp_color(r), f"{hp} / {max_hp}")
        txt(self.screen, extra, "sm", DIM, (rect.x + 12, rect.y + 60))

    def draw_combat(self):
        hero, enemy = self.hero, self.enemy
        self.draw_topbar("COMBAT", RED, with_menu=False)
        arena = pygame.Rect(20, 56, 960, 344)
        self.screen.blit(get_scene(type(self.place).__name__, arena.size), arena.topleft)
        veil = pygame.Surface(arena.size, pygame.SRCALPHA)
        veil.fill((0, 0, 0, 70))
        self.screen.blit(veil, arena.topleft)
        pygame.draw.rect(self.screen, EDGE, arena, 2)

        def shake(who):
            return int(math.sin(self.now * 0.08) * 10) if self.now < self.hit_until[who] else 0

        if hero.is_alive():
            draw_hero(self.screen, HERO_POS[0] + shake("hero"), HERO_POS[1], hero.equipped_weapon.name, 1.9)
        if enemy.is_alive():
            bob = int(math.sin(self.now / 300) * 3)
            draw_enemy(self.screen, enemy.name, ENEMY_POS[0] + shake("enemy"), ENEMY_POS[1] + bob,
                       ENEMY_SCALE.get(enemy.name, 1.6))
        boosted = (hero.attack, hero.defense) != self.saved_stats
        self.draw_fighter_card(pygame.Rect(34, 68, 300, 84), hero.name, hero.level, hero.hp, hero.max_hp,
                               f"ATK {hero.attack + hero.equipped_weapon.damage}   DEF {hero.defense}" + ("   (boosted)" if boosted else ""))
        self.draw_fighter_card(pygame.Rect(arena.right - 334, 68, 300, 84), enemy.name, enemy.level, enemy.hp, enemy.max_hp,
                               f"ATK {enemy.attack}   DEF {enemy.defense}   XP reward {enemy.xp_reward}",
                               RED if self.is_boss else TEXT)

        self.draw_log(pygame.Rect(20, 412, 580, 272))
        box = pygame.Rect(612, 412, 368, 272)
        titles = {"intro": "Encounter", "player": "Your turn", "enemy_wait": "Enemy turn...", "items": "Choose an item",
                  "victory": "Victory!", "defeat": "Defeat..."}
        panel(self.screen, box, titles[self.phase])
        x, w = box.x + 20, box.w - 40
        if self.phase == "intro":
            msg = self.log[-2][0] if len(self.log) > 1 else ""
            for i, seg in enumerate(wrap(msg, "b", w)):
                txt(self.screen, seg, "b", RED if self.is_boss else YELLOW, (x, box.y + 50 + i * 26))
            txt(self.screen, "Get ready to fight.", "f", DIM, (x, box.y + 130))
            if self.button((x, box.y + 196, w, 52), "Begin fight  (Enter)"):
                self.phase = "player"
        elif self.phase == "player":
            if self.button((x, box.y + 40, w, 54), f"Attack with {hero.equipped_weapon.name}"):
                self.combat_attack()
            elif self.button((x, box.y + 106, w, 54), "Use an item", enabled=bool(hero.inventory)):
                self.phase = "items"
            elif self.button((x, box.y + 172, w, 54), "Escape", color=(100, 60, 40)):
                self.end_combat("escape")
        elif self.phase == "enemy_wait":
            txt(self.screen, f"{enemy.name} is attacking...", "b", YELLOW, (box.centerx, box.centery), "center")
        elif self.phase == "items":
            groups = group_items(hero.inventory)
            for i, (name, count, idx) in enumerate(groups):
                if self.button((x, box.y + 34 + i * 46, w, 40), f"{name}   x{count}"):
                    self.use_item(idx)
                    break
            if self.button((x, box.y + 34 + len(groups) * 46 + 4, w, 38), "Cancel", color=(70, 74, 72), font="f"):
                self.phase = "player"
        elif self.phase == "victory":
            txt(self.screen, f"You defeated {enemy.name}.", "b", GREEN, (x, box.y + 54))
            txt(self.screen, f"XP gained : {enemy.xp_reward}", "b", GOLD, (x, box.y + 88))
            txt(self.screen, f"HP : {hero.hp} / {hero.max_hp}", "f", TEXT, (x, box.y + 122))
            if self.button((x, box.y + 196, w, 52), "Continue  (Enter)"):
                self.leave_combat()
        elif self.phase == "defeat":
            txt(self.screen, f"{enemy.name} was too strong...", "b", RED, (x, box.y + 54))
            if self.button((x, box.y + 196, w, 52), "Continue  (Enter)", color=(110, 46, 46)):
                self.leave_combat()

    # end
    def draw_end(self):
        win = self.result == "win"
        self.backdrop("Clearing" if win else "DarkWoods", 110 if win else 160)
        title, color = ("CONGRATULATIONS!", GREEN) if win else ("GAME OVER", RED)
        sub = "You defeated the boss and escaped the forest!" if win else "You died in the forest..."
        txt(self.screen, title, "title", color, (W // 2, 250), "center")
        txt(self.screen, sub, "big", TEXT, (W // 2, 330), "center")
        txt(self.screen, f"{self.hero.name}  -  Level {self.hero.level}", "b", GOLD, (W // 2, 380), "center")
        if self.button((W // 2 - 140, 440, 280, 54), "Back to main menu"):
            self.state = "menu"

    # loop
    def run(self):
        while True:
            self.click = None
            self.mouse = pygame.mouse.get_pos()
            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                    self.click = e.pos
                elif e.type == pygame.KEYDOWN:
                    self.on_key(e)
            self.update()
            self.draw()
            pygame.display.flip()
            self.clock.tick(FPS)

if __name__ == "__main__":
    Game().run()
