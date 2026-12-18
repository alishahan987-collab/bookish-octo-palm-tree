"""Illustrated environments (episode 3 look): night bedroom, sunny street, memory space, living room, lesson stage.
Painted in code at 1.5x; in 16:9 mode (world.LANDSCAPE) they are painted wide and follow the spread world layout."""
import math
import numpy as np
import world as WD
from world import Painter, FLOOR, LANDSCAPE, SPREAD, X0

W = 2800 if LANDSCAPE else 1080
HH = 1920
INK = (22, 22, 26)


def X(x):
    """world x -> painter x (spread + offset in 16:9)."""
    return 540 + (x - 540) * SPREAD - X0


def planks(p, y0, y1, c0, c1, line):
    p.vgrad(0, y0, W, y1, c0, c1)
    for y in range(y0 + 40, y1, 70):
        p.line([(0, y), (W, y)], line, 2)
    rng = np.random.default_rng(4)
    for k, y in enumerate(range(y0, y1, 70)):
        for x in range(int(rng.integers(0, 200)), W, 260):
            p.line([(x, y), (x, y + 70)], line, 2)


def window(p, cx, top, w, h, night=True):
    p.rect(cx - w / 2 - 22, top - 22, cx + w / 2 + 22, top + h + 22, (120, 84, 60), INK, 4, r=6)
    if night:
        p.vgrad(cx - w / 2, top, cx + w / 2, top + h, (18, 26, 66), (52, 62, 128))
        p.ell(cx + w * 0.18 - 42, top + 50, cx + w * 0.18 + 42, top + 134, (250, 240, 200))
        p.ell(cx + w * 0.18 - 18, top + 44, cx + w * 0.18 + 52, top + 120, (40, 48, 104))
        rng = np.random.default_rng(9)
        for _ in range(16):
            sx, sy = rng.uniform(cx - w / 2 + 10, cx + w / 2 - 10), rng.uniform(top + 10, top + h - 10)
            r = rng.uniform(2, 4.5)
            p.ell(sx - r, sy - r, sx + r, sy + r, (255, 250, 220))
    else:
        p.vgrad(cx - w / 2, top, cx + w / 2, top + h, (150, 206, 244), (220, 240, 250))
        p.ell(cx - w / 2 + 30, top + h - 90, cx - w / 2 + 180, top + h + 30, (170, 214, 150))
    p.line([(cx, top), (cx, top + h)], (120, 84, 60), 10)
    p.line([(cx - w / 2, top + h / 2), (cx + w / 2, top + h / 2)], (120, 84, 60), 10)
    p.rect(cx - w / 2 - 26, top + h + 18, cx + w / 2 + 26, top + h + 40, (150, 108, 80), INK, 4, r=4)


def frame_pic(p, cx, cy, w, h, col, kind=0):
    p.rect(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, (236, 196, 120), INK, 4, r=4)
    p.rect(cx - w / 2 + 12, cy - h / 2 + 12, cx + w / 2 - 12, cy + h / 2 - 12, col)
    if kind == 0:
        p.poly([(cx - w / 2 + 12, cy + h / 2 - 12), (cx - 10, cy - 6), (cx + w / 2 - 12, cy + h / 2 - 12)], (120, 170, 120))
        p.ell(cx + w / 4 - 12, cy - h / 4 - 12, cx + w / 4 + 12, cy - h / 4 + 12, (255, 220, 120))
    else:
        for dx in (-0.18, 0.18):
            hx = cx + dx * w
            p.ell(hx - 13, cy - 30, hx + 13, cy - 4, (255, 255, 255), INK, 2)
            p.line([(hx, cy - 4), (hx, cy + 30)], INK, 3)


# ----------------------------------------------------------------------------- scenes
def env_bedroom_night():
    p = Painter(W, HH)
    p.vgrad(0, 0, W, FLOOR, (34, 44, 88), (60, 68, 122))
    for x in range(0, W, 84):
        p.rect(x, 0, x + 30, FLOOR, (40, 51, 98))
    window(p, X(840), 380, 300, 380)
    for s in (-1, 1):                                   # curtains
        cx = X(840) + s * 200
        p.poly([(cx - 40, 340), (cx + 40, 340), (cx + 30 + 14 * s, 820), (cx - 50 + 14 * s, 820)], (176, 72, 96), INK, 3)
    p.rect(X(840) - 250, 328, X(840) + 250, 344, (90, 60, 44), INK, 3, r=6)
    frame_pic(p, X(250), 560, 150, 190, (250, 230, 200), 1)
    p.glow(X(230), 960, 260, 220, (255, 196, 120), 80)
    p.rect(X(230) - 80, 1110, X(230) + 80, FLOOR, (130, 92, 66), INK, 4, r=6)       # nightstand
    p.line([(X(230) - 80, 1200), (X(230) + 80, 1200)], INK, 3)
    p.rect(X(230) - 10, 1010, X(230) + 10, 1110, (90, 70, 60), INK, 3)                # lamp
    p.poly([(X(230) - 60, 1010), (X(230) + 60, 1010), (X(230) + 40, 930), (X(230) - 40, 930)], (255, 214, 140), INK, 4)
    if LANDSCAPE:
        for k, xx in enumerate((X(-500), X(1600))):
            frame_pic(p, xx, 600, 180, 140, (230, 222, 250), k % 2)
        p.rect(X(1450) - 120, 900, X(1450) + 120, FLOOR, (110, 78, 58), INK, 4, r=6)  # dresser
        for yy in (980, 1060, 1140, 1220):
            p.line([(X(1450) - 120, yy), (X(1450) + 120, yy)], INK, 3)
    planks(p, FLOOR, HH, (92, 64, 52), (66, 46, 38), (78, 54, 44))
    # bed (the hero sits in it; the blanket is drawn over him in the episode)
    a = X(430)                                           # anchored on where the hero sits
    p.rect(a - 200, 860, a - 160, FLOOR, (150, 100, 72), INK, 5, r=8)                  # headboard post
    p.rect(a - 200, 860, a - 20, 1080, (164, 112, 80), INK, 5, r=18)                   # headboard
    p.rect(a - 190, 1080, a + 430, 1220, (176, 122, 88), INK, 5, r=10)                 # frame
    p.rect(a - 180, 1050, a + 420, 1110, (246, 244, 236), INK, 4, r=14)                # mattress
    p.rect(a - 170, 1000, a - 40, 1066, (255, 255, 255), INK, 4, r=26)                 # pillow
    for lx in (a - 170, a + 400):
        p.rect(lx, 1220, lx + 30, FLOOR, (150, 100, 72), INK, 4, r=4)
    return p.done()


def env_street_day():
    p = Painter(W, HH)
    p.vgrad(0, 0, W, 1150, (140, 200, 240), (226, 240, 247))
    p.glow(X(900), 220, 200, 200, (255, 246, 210), 160)
    rng = np.random.default_rng(3)
    x = -40
    while x < W:                                         # far skyline
        w = int(rng.integers(90, 180)); h = int(rng.integers(220, 420))
        p.rect(x, 1150 - h - 220, x + w, 1150, (188, 214, 230))
        x += w + int(rng.integers(0, 20))
    x = -30
    cols = [(246, 214, 186), (236, 186, 158), (198, 222, 208), (250, 232, 196), (214, 200, 232)]
    while x < W:                                         # near houses
        w = int(rng.integers(170, 280)); h = int(rng.integers(300, 520))
        col = cols[int(rng.integers(0, len(cols)))]
        p.rect(x, 1150 - h, x + w, 1150, col, INK, 4)
        p.rect(x - 6, 1150 - h - 18, x + w + 6, 1150 - h, (120, 104, 120), INK, 4)
        for wy in range(1150 - h + 50, 1100, 110):
            for wx in range(x + 30, x + w - 60, 90):
                p.rect(wx, wy, wx + 50, wy + 64, (170, 214, 240), INK, 3, r=4)
        x += w + int(rng.integers(30, 90))
    for tx in range(60, W, 380):                         # trees
        p.rect(tx - 10, 1000, tx + 10, 1160, (120, 84, 60), INK, 3)
        for (dx, dy, r) in ((0, -30, 80), (-50, 10, 60), (50, 10, 60)):
            p.ell(tx + dx - r, 1000 + dy - r, tx + dx + r, 1000 + dy + r, (116, 186, 116), INK, 3)
    p.vgrad(0, 1150, W, FLOOR + 10, (226, 220, 210), (212, 204, 192))
    for xx in range(0, W, 120):
        p.line([(xx, 1150), (xx - 30, FLOOR + 10)], (196, 188, 176), 2)
    p.line([(0, FLOOR + 10), (W, FLOOR + 10)], (150, 144, 136), 6)
    p.vgrad(0, FLOOR + 14, W, HH, (96, 102, 114), (78, 84, 96))
    for xx in range(0, W, 200):
        p.rect(xx, 1810, xx + 110, 1826, (236, 230, 210))
    return p.done()


def env_memory_space():
    p = Painter(W, HH)
    p.vgrad(0, 0, W, HH, (34, 20, 66), (96, 52, 138))
    p.glow(X(540), 760, 520 * (1.8 if LANDSCAPE else 1), 560, (180, 120, 240), 110)
    rng = np.random.default_rng(12)
    for _ in range(int(70 * W / 1080)):
        x, y = rng.uniform(0, W), rng.uniform(0, 1250)
        r = rng.choice([3, 4, 6, 10, 18], p=[0.4, 0.25, 0.2, 0.1, 0.05])
        col = [(255, 236, 170), (200, 180, 255), (255, 255, 255)][int(rng.integers(0, 3))]
        if r > 8:
            p.ell(x - r, y - r, x + r, y + r, None, col, 2)
        else:
            p.ell(x - r, y - r, x + r, y + r, col)
    p.vgrad(0, FLOOR, W, HH, (70, 40, 110), (40, 22, 70))
    p.line([(0, FLOOR), (W, FLOOR)], (190, 150, 255), 3)
    for k in range(1, 8):
        y = FLOOR + k * k * 12
        p.line([(0, y), (W, y)], (88, 56, 132), 2)
    for xx in range(-2000, W + 2000, 160):
        p.line([(X(540) + (xx - X(540)) * 0.25, FLOOR), (xx, HH)], (88, 56, 132), 2)
    return p.done()


def env_living_room():
    p = Painter(W, HH)
    p.vgrad(0, 0, W, FLOOR, (252, 230, 200), (240, 208, 172))
    for x in range(0, W, 64):
        p.rect(x, 0, x + 26, 1060, (248, 222, 190))
    p.rect(0, 1060, W, FLOOR, (206, 160, 118))
    p.line([(0, 1060), (W, 1060)], (150, 108, 76), 8)
    for x in range(40, W, 180):
        p.rect(x, 1100, x + 130, 1260, None, (176, 130, 92), 3, r=6)
    dx = X(110)                                          # front door
    p.rect(dx - 120, 640, dx + 120, FLOOR, (240, 232, 220), INK, 5)
    p.rect(dx - 96, 664, dx + 96, FLOOR, (170, 110, 72), INK, 5)
    p.rect(dx - 70, 700, dx + 70, 900, None, (140, 88, 56), 4, r=6)
    p.rect(dx - 70, 950, dx + 70, 1220, None, (140, 88, 56), 4, r=6)
    p.ell(dx + 58, 980, dx + 82, 1004, (240, 200, 90), INK, 3)
    frame_pic(p, X(860), 520, 200, 150, (250, 236, 212), 1)                             # family photos
    frame_pic(p, X(700), 600, 120, 150, (220, 236, 250), 0)
    p.rect(X(920) - 110, 1110, X(920) + 110, 1138, (160, 108, 76), INK, 5, r=6)        # side table
    for lx in (-90, 70):
        p.rect(X(920) + lx, 1138, X(920) + lx + 20, FLOOR, (140, 94, 66), INK, 4)
    p.ell(X(540) - 330, FLOOR - 4, X(540) + 330, FLOOR + 60, (196, 92, 84), INK, 3)    # rug
    if LANDSCAPE:
        window(p, X(1500), 420, 300, 360, night=False)
        sx = X(-420)                                                                   # sofa
        p.rect(sx - 230, 1000, sx + 230, 1180, (110, 150, 196), INK, 5, r=30)
        p.rect(sx - 260, 1100, sx + 260, 1250, (96, 136, 184), INK, 5, r=30)
        for lx in (-220, 200):
            p.rect(sx + lx, 1250, sx + lx + 20, FLOOR, (90, 64, 48), INK, 3)
    px = X(1020) if not LANDSCAPE else X(1250)          # plant
    p.poly([(px - 40, 1180), (px + 40, 1180), (px + 30, FLOOR), (px - 30, FLOOR)], (214, 120, 80), INK, 4)
    for a in (-60, -25, 10, 40, 70):
        r = math.radians(a)
        p.ell(px + math.sin(r) * 70 - 26, 1180 - math.cos(r) * 90 - 50, px + math.sin(r) * 70 + 26, 1180 - math.cos(r) * 90 + 30,
              (96, 170, 100), INK, 3)
    planks(p, FLOOR, HH, (186, 130, 92), (158, 108, 76), (166, 116, 82))
    # the broken vase on the floor by the table
    vx = X(880)
    rng = np.random.default_rng(5)
    for k in range(7):
        sx, sy = vx + rng.uniform(-90, 90), FLOOR + rng.uniform(6, 40)
        s = rng.uniform(14, 30)
        a = rng.uniform(0, 6.28)
        pts = [(sx + s * math.cos(a + q), sy + 0.6 * s * math.sin(a + q)) for q in (0, 2.1, 3.9)]
        p.poly(pts, (90, 150, 220) if k % 2 else (240, 246, 255), INK, 3)
    return p.done()


def env_lesson():
    p = Painter(W, HH)
    p.vgrad(0, 0, W, FLOOR, (20, 34, 58), (34, 58, 86))
    p.glow(X(540), 700, 460 * (1.6 if LANDSCAPE else 1), 700, (255, 214, 140), 70)
    p.vgrad(0, FLOOR, W, HH, (40, 62, 88), (22, 34, 54))
    p.ell(X(540) - 300, FLOOR - 30, X(540) + 300, FLOOR + 50, (255, 214, 140))
    p.ell(X(540) - 280, FLOOR - 24, X(540) + 280, FLOOR + 44, (60, 84, 110))
    return p.done()


WD.ENV_BUILDERS.update(bedroom_night=env_bedroom_night, street_day=env_street_day, memory_space=env_memory_space,
                       living_room=env_living_room, lesson=env_lesson)
