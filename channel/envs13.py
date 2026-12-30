"""Episode 13 look: 'Memory Clockwork'. Deep teal + polished brass + cream instant-photo frames. Time is machinery, memories are
photos. Eight sets, each with a perspective floor so the stickman can move in depth:
clock tower (giant clock face), golden childhood summer field, grey copy-paste commute, free-fall tower + net,
endless photo hallway, brass gear room, new city at dusk (lanterns), dawn hilltop with a giant hourglass."""
import math
import numpy as np
import world as WD
from world import Painter, LANDSCAPE, SPREAD, X0

W = 2800 if LANDSCAPE else 1080
HH = 1920
HZ = 1000
TEAL, DTEAL, BRASS, DBRASS, CREAM = (24, 86, 96), (12, 44, 54), (214, 164, 72), (150, 104, 40), (250, 244, 228)


def X(x):
    return 540 + (x - 540) * SPREAD - X0


VX = X(540)
CLK_Y, CLK_R = (660, 290) if LANDSCAPE else (470, 380)      # tower clock (design y, radius)
DROP_Y = 420                                                 # free-fall platform height


def floor(p, col, line, hz=HZ, rays=10, rows=8, w=2, ray_w=260):
    p.rect(0, hz, W, HH, col)
    if line is None:
        return
    for k in range(-rays * 3, rays * 3 + 1):
        p.line([(VX + k * 40 * SPREAD, hz), (VX + k * ray_w * SPREAD, HH)], line, w)
    for r in range(1, rows + 1):
        y = hz + (HH - hz) * (r / rows) ** 2.2
        p.line([(0, y), (W, y)], line, w)


def vignette(p, a=120, col=(0, 0, 0)):
    def fn(d, k):
        for i in range(12):
            e = i * 20
            d.rectangle([e * k, e * k, (W - e) * k, (HH - e) * k], outline=col + (int(a * (1 - i / 12) ** 2),), width=int(20 * k))
    p.overlay(fn)


def gear(p, cx, cy, r, teeth, col, hole=(0, 0, 0), rot=0.0, edge=None):
    pts = []
    for i in range(teeth * 4):
        a = rot + 2 * math.pi * i / (teeth * 4)
        rr = r if (i % 4) in (0, 1) else r * 0.84
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    p.poly(pts, col, edge, 3 if edge else 0)
    p.ell(cx - r * 0.62, cy - r * 0.62, cx + r * 0.62, cy + r * 0.62, None, edge or hole, max(3, int(r * 0.06)))
    for k in range(5):
        a = rot + 2 * math.pi * k / 5
        p.line([(cx, cy), (cx + r * 0.62 * math.cos(a), cy + r * 0.62 * math.sin(a))], edge or hole, max(3, int(r * 0.07)))
    p.ell(cx - r * 0.16, cy - r * 0.16, cx + r * 0.16, cy + r * 0.16, hole)


def clockface(p, cx, cy, r, face=CREAM, rim=BRASS, ink=(40, 34, 30), numerals=True):
    p.ell(cx - r - 26, cy - r - 26, cx + r + 26, cy + r + 26, rim, DBRASS, 6)
    p.ell(cx - r, cy - r, cx + r, cy + r, face, DBRASS, 4)
    for i in range(60):
        a = 2 * math.pi * i / 60
        l = 0.1 if i % 5 == 0 else 0.04
        p.line([(cx + r * 0.92 * math.sin(a), cy - r * 0.92 * math.cos(a)), (cx + r * (0.92 - l) * math.sin(a), cy - r * (0.92 - l) * math.cos(a))],
               ink, 8 if i % 5 == 0 else 3)
    if numerals:
        for i, s in enumerate(["XII", "III", "VI", "IX"]):
            a = math.pi / 2 * i
            p.text(cx + r * 0.68 * math.sin(a), cy - r * 0.68 * math.cos(a), s, WD.FONT_XB, int(r * 0.16), ink)


def photo(p, x, y, w, h, scene_col, rot_side=0):
    p.rect(x + 6, y + 6, x + w + 6, y + h * 1.22 + 6, (60, 40, 34))
    p.rect(x, y, x + w, y + h * 1.22, CREAM)
    p.vgrad(x + w * 0.07, y + w * 0.07, x + w * 0.93, y + h, scene_col[0], scene_col[1])


PHOTO_SCENES = [((255, 200, 120), (240, 140, 90)), ((140, 200, 240), (90, 150, 210)), ((150, 220, 150), (80, 160, 110)),
                ((250, 170, 190), (200, 110, 150)), ((255, 230, 140), (230, 170, 70)), ((180, 170, 240), (120, 110, 200))]


def env_tower():                                   # clock tower interior at midnight
    p = Painter(W, HH)
    p.vgrad(0, 0, W, HZ, DTEAL, TEAL)
    for k in range(int(W / 180) + 2):                                # brick pilasters
        x = k * 180 - 40
        p.rect(x, 0, x + 26, HZ, (16, 60, 70))
    clockface(p, VX, CLK_Y, CLK_R)
    gear(p, VX - 600 * SPREAD, 220, 160, 12, DBRASS, DTEAL, 0.2)
    gear(p, VX + 620 * SPREAD, 300, 210, 14, DBRASS, DTEAL, 0.5)
    floor(p, (60, 46, 32), (80, 62, 42), rays=10)
    p.rect(0, HZ - 14, W, HZ + 6, BRASS)
    vignette(p, 150)
    return p.done()


def env_summer():                                  # golden childhood summer, faded-film warmth
    p = Painter(W, HH)
    p.vgrad(0, 0, W, HZ, (255, 214, 140), (255, 236, 190))
    p.glow(VX + 260 * SPREAD, 300, 300, 300, (255, 250, 220), 200)
    p.ell(VX + 260 * SPREAD - 110, 190, VX + 260 * SPREAD + 110, 410, (255, 248, 214))
    rng = np.random.default_rng(3)
    for k in range(int(W / 220) + 2):                                # rolling hills
        x = k * 220 - 100
        p.ell(x - 200, HZ - 160 - rng.uniform(0, 80), x + 260, HZ + 200, (214, 196, 110))
    for x in (X(170), X(930)):                                       # big round trees
        p.rect(x - 16, HZ - 300, x + 16, HZ + 10, (120, 84, 50))
        p.ell(x - 150, HZ - 560, x + 150, HZ - 240, (160, 170, 80))
        p.ell(x - 110, HZ - 620, x + 90, HZ - 380, (180, 186, 90))
    floor(p, (226, 200, 110), None)
    for _ in range(160):                                             # grass flecks
        x, y = rng.uniform(0, W), HZ + (HH - HZ) * rng.uniform(0, 1) ** 1.6
        h = 8 + 30 * (y - HZ) / (HH - HZ)
        p.line([(x, y), (x + 4, y - h)], (190, 166, 80), 3)
    vignette(p, 110, (120, 70, 20))
    return p.done()


def env_loop():                                    # grey copy-paste commute: identical windows + identical doors
    p = Painter(W, HH)
    p.vgrad(0, 0, W, HZ, (150, 156, 162), (176, 180, 184))
    for k in range(int(W / 200) + 2):                                # identical office blocks
        x = k * 200 - 60
        p.rect(x, 160, x + 180, HZ, (120, 126, 134))
        for r in range(9):
            for c in range(3):
                p.rect(x + 18 + c * 54, 190 + r * 86, x + 52 + c * 54, 240 + r * 86, (150, 160, 170))
    p.rect(0, HZ - 180, W, HZ, (110, 114, 120))
    for k in range(int(W / 200) + 2):                                # identical doors
        x = k * 200 + 40
        p.rect(x, HZ - 150, x + 80, HZ, (80, 84, 92))
        p.ell(x + 62, HZ - 80, x + 70, HZ - 72, (200, 200, 200))
    floor(p, (120, 122, 126), (134, 136, 140))
    vignette(p, 90)
    return p.done()


def env_drop():                                    # free-fall tower over a safety net, bright sky
    p = Painter(W, HH)
    p.vgrad(0, 0, W, HH, (120, 190, 240), (200, 230, 250))
    rng = np.random.default_rng(5)
    for _ in range(int(7 * W / 1080)):
        x, y = rng.uniform(0, W), rng.uniform(80, 900)
        for j in range(3):
            p.ell(x - 90 + j * 60, y - 30 - 18 * (j == 1), x + 10 + j * 60, y + 40, (250, 252, 255))
    tx = VX - 330 * SPREAD                                           # scaffold tower
    for x in (tx - 90, tx + 90):
        p.rect(x - 9, 60, x + 9, HH, (200, 80, 60))
    for y in range(100, HH, 120):
        p.line([(tx - 90, y), (tx + 90, y + 120)], (200, 80, 60), 7)
        p.line([(tx + 90, y), (tx - 90, y + 120)], (200, 80, 60), 7)
    p.rect(tx - 120, DROP_Y, tx + 210, DROP_Y + 32, (170, 60, 50))                # platform
    p.rect(0, 1440, W, HH, (110, 170, 100))                           # ground
    nx0, nx1, ny = VX - 260 * SPREAD, VX + 300 * SPREAD, 1350          # net
    p.rect(nx0 - 20, ny - 20, nx0, 1480, (60, 60, 70))
    p.rect(nx1, ny - 20, nx1 + 20, 1480, (60, 60, 70))
    pts = [(nx0 + (nx1 - nx0) * i / 30, ny + 40 * math.sin(math.pi * i / 30)) for i in range(31)]
    p.line(pts, (40, 40, 50), 6)
    for i in range(0, 31, 2):
        x, y = pts[i]
        p.line([(x, ny - 6), (x, y)], (40, 40, 50), 2)
    return p.done()


def env_hall():                                    # endless hallway of photos (memories)
    p = Painter(W, HH)
    p.vgrad(0, 0, W, HZ, (60, 40, 40), (96, 64, 52))
    p.poly([(0, 0), (VX - 220 * SPREAD, 380), (VX - 220 * SPREAD, HZ), (0, HH)], (120, 80, 60))
    p.poly([(W, 0), (VX + 220 * SPREAD, 380), (VX + 220 * SPREAD, HZ), (W, HH)], (120, 80, 60))
    p.rect(VX - 220 * SPREAD, 380, VX + 220 * SPREAD, HZ, (40, 26, 26))
    p.glow(VX, 690, 200 * SPREAD, 260, (255, 220, 160), 120)
    rng = np.random.default_rng(8)
    inner = 220 * SPREAD
    for side in (-1, 1):                                             # photos on both walls, receding in perspective
        for k in reversed(range(7)):
            d = 1 - 0.7 ** (k + 1)                                  # 0 = near the viewer, 1 = the far end
            x = VX + side * (W / 2 - (W / 2 - inner) * d)
            top, bot = 380 * d, HH + (HZ - HH) * d
            sz = 0.15 * (bot - top)
            wd = sz * (0.35 + 0.4 * d)                               # foreshortened: walls run away from us
            for j, fy in enumerate((0.2, 0.44)):
                y = top + (bot - top) * fy
                photo(p, x - wd / 2 - side * sz * 0.25, y, wd, sz * 0.82, PHOTO_SCENES[int(rng.integers(0, 6))])
    floor(p, (90, 50, 40), (110, 64, 50), rays=8)
    vignette(p, 150)
    return p.done()


def env_gears():                                   # brass gear room (the machinery of time)
    p = Painter(W, HH)
    p.vgrad(0, 0, W, HZ, (30, 60, 66), (40, 80, 86))
    rng = np.random.default_rng(11)
    for _ in range(int(14 * W / 1080)):
        r = rng.uniform(80, 240)
        gear(p, rng.uniform(0, W), rng.uniform(80, HZ - 100), r, int(r / 16) + 6,
             (int(rng.uniform(150, 214)), int(rng.uniform(104, 164)), int(rng.uniform(40, 72))), (30, 60, 66), rng.uniform(0, 3))
    floor(p, (70, 56, 40), (92, 74, 52))
    p.rect(0, HZ - 14, W, HZ + 6, BRASS)
    vignette(p, 140)
    return p.done()


def env_newcity():                                 # new city at dusk: lanterns, colour, novelty
    p = Painter(W, HH)
    p.vgrad(0, 0, W, HZ, (60, 40, 110), (250, 140, 130))
    rng = np.random.default_rng(13)
    x = -40
    pal = [(250, 120, 90), (80, 170, 190), (250, 190, 80), (150, 100, 190), (90, 190, 140)]
    while x < W + 40:                                                # colourful facades
        w, h = rng.uniform(110, 190), rng.uniform(260, 560)
        c = pal[int(rng.integers(0, 5))]
        p.rect(x, HZ - h, x + w, HZ, c)
        p.poly([(x - 8, HZ - h), (x + w / 2, HZ - h - 60), (x + w + 8, HZ - h)], tuple(int(v * 0.7) for v in c))
        for yy in np.arange(HZ - h + 40, HZ - 60, 80):
            for xx in np.arange(x + 20, x + w - 30, 46):
                p.rect(xx, yy, xx + 24, yy + 36, (255, 230, 160) if rng.random() < 0.6 else (60, 50, 80))
        x += w + 6
    for row, y0 in enumerate((260, 380)):                            # paper lanterns
        n = int(W / 110)
        for i in range(n):
            xx = i * W / n + 40 + row * 50
            yy = y0 + 30 * math.sin(i * 0.7)
            c = ((255, 90, 80), (255, 190, 70), (120, 220, 220))[(i + row) % 3]
            p.glow(xx, yy, 40, 40, c, 120)
            p.ell(xx - 22, yy - 28, xx + 22, yy + 28, c)
    floor(p, (90, 70, 100), (110, 88, 120))
    return p.done()


def env_hill():                                    # dawn hilltop with a giant hourglass (the finish)
    p = Painter(W, HH)
    p.vgrad(0, 0, W, HZ, (60, 120, 150), (255, 200, 150))
    p.glow(VX - 300 * SPREAD, HZ - 80, 400, 200, (255, 240, 200), 180)
    for k, (c, h) in enumerate((((120, 150, 170), 260), ((90, 120, 140), 170))):
        pts = [(0, HZ)] + [(x, HZ - h * (0.6 + 0.4 * math.sin(x / 260 + k * 2))) for x in range(0, W + 40, 40)] + [(W, HZ)]
        p.poly(pts, c)
    hx = VX + 320 * SPREAD                                           # giant hourglass
    p.rect(hx - 170, 260, hx + 170, 290, BRASS, DBRASS, 4)
    p.rect(hx - 170, HZ - 30, hx + 170, HZ, BRASS, DBRASS, 4)
    for sx in (-150, 150):
        p.rect(hx + sx - 8, 290, hx + sx + 8, HZ - 30, DBRASS)
    p.poly([(hx - 130, 300), (hx + 130, 300), (hx + 12, 620), (hx + 130, HZ - 40), (hx - 130, HZ - 40), (hx - 12, 620)], (220, 236, 240), (150, 170, 180), 4)
    p.poly([(hx - 60, 480), (hx + 60, 480), (hx + 10, 610), (hx - 10, 610)], (240, 200, 120))
    p.poly([(hx - 130, HZ - 40), (hx + 130, HZ - 40), (hx + 40, HZ - 180), (hx - 40, HZ - 180)], (240, 200, 120))
    p.line([(hx, 612), (hx, HZ - 180)], (240, 200, 120), 4)
    floor(p, (110, 150, 100), None)
    rng = np.random.default_rng(2)
    for _ in range(120):
        x, y = rng.uniform(0, W), HZ + (HH - HZ) * rng.uniform(0, 1) ** 1.6
        p.line([(x, y), (x + 3, y - 6 - 24 * (y - HZ) / (HH - HZ))], (90, 130, 84), 3)
    return p.done()


WD.ENV_BUILDERS.update(m_tower=env_tower, m_summer=env_summer, m_loop=env_loop, m_drop=env_drop, m_hall=env_hall,
                       m_gears=env_gears, m_city=env_newcity, m_hill=env_hill)
