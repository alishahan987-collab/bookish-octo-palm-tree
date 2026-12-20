"""Episode 10 look: 'filter vs reality'. Every 'perfect' set is glossy and over-saturated (pink-gold gradients,
sparkles, lens glow); its 'real' twin is the same place, grey and messy (overcast, rain, potholes, clutter).
Also a 2 AM bedroom, a dark 'algorithm' machine room and an unfiltered daylight park."""
import math
import numpy as np
import world as WD
from world import Painter, FLOOR, LANDSCAPE, SPREAD, X0

W = 2800 if LANDSCAPE else 1080
HH = 1920


def X(x):
    return 540 + (x - 540) * SPREAD - X0


def xs(step, start=-400):
    """World-x positions covering the painted width."""
    return [x for x in range(start, int(540 + (W / 2) / SPREAD) + 400, step)]


def sparkle(p, x, y, r, col=(255, 255, 255)):
    p.poly([(x, y - r), (x + r * 0.25, y - r * 0.25), (x + r, y), (x + r * 0.25, y + r * 0.25), (x, y + r),
            (x - r * 0.25, y + r * 0.25), (x - r, y), (x - r * 0.25, y - r * 0.25)], col)


def mountains(p, cols, seed, base=1000):
    rng = np.random.default_rng(seed)
    for k, col in enumerate(cols):
        pts = [(0, base + 40 * k)]
        x = -100
        while x < W + 200:
            pts.append((x, base - rng.uniform(180, 420) / (k + 1) + 60 * k))
            x += rng.uniform(160, 320)
        pts += [(W + 200, base + 40 * k), (W + 200, FLOOR), (0, FLOOR)]
        p.poly(pts, col)


def road(p, top, mid, dash, edge):
    p.rect(0, FLOOR - 40, W, HH, mid)
    p.rect(0, FLOOR - 40, W, FLOOR - 28, edge)
    for x in xs(160):
        p.rect(X(x), FLOOR + 90, X(x) + 90, FLOOR + 106, dash)
    p.rect(0, FLOOR + 260, W, HH, top)


def env_perfect_road():                           # glossy sunset road: bike + car posts
    p = Painter(W, HH)
    p.vgrad(0, 0, W, FLOOR, (255, 120, 170), (255, 200, 120))
    p.glow(X(540), 820, 520 * SPREAD, 300, (255, 240, 180), 200)
    p.ell(X(540) - 150, 620, X(540) + 150, 920, (255, 236, 160))
    mountains(p, [(200, 90, 150), (170, 70, 140), (120, 50, 120)], 3)
    rng = np.random.default_rng(4)
    for _ in range(int(16 * W / 1080)):
        sparkle(p, rng.uniform(0, W), rng.uniform(80, 700), rng.uniform(8, 22), (255, 250, 230))
    for x in xs(420, -300):                       # palm-ish poles with lights
        p.rect(X(x) - 5, 760, X(x) + 5, FLOOR - 40, (90, 40, 90))
        p.glow(X(x), 760, 40, 40, (255, 230, 180), 160)
    road(p, (90, 50, 110), (110, 70, 130), (255, 220, 160), (255, 170, 200))
    return p.done()


def env_real_road():                              # the same road, unfiltered: grey, rain, potholes
    p = Painter(W, HH)
    p.vgrad(0, 0, W, FLOOR, (128, 134, 142), (170, 174, 178))
    for cx, cy in ((X(200), 300), (X(700), 220), (X(1300), 320), (X(-300), 260)):
        p.ell(cx - 260, cy - 80, cx + 260, cy + 80, (110, 114, 122))
    mountains(p, [(120, 124, 130), (104, 108, 114), (88, 92, 98)], 3)
    for x in xs(420, -300):
        p.rect(X(x) - 5, 760, X(x) + 5, FLOOR - 40, (70, 72, 78))
    road(p, (60, 62, 66), (78, 80, 84), (150, 150, 140), (100, 100, 104))
    rng = np.random.default_rng(8)
    for x in xs(380, -200):                       # potholes + puddles
        cx = X(x + rng.uniform(0, 200))
        p.ell(cx - 60, FLOOR + 140, cx + 60, FLOOR + 168, (56, 58, 62))
        p.ell(cx - 34, FLOOR + 146, cx + 30, FLOOR + 160, (110, 120, 130))
    for _ in range(int(220 * W / 1080)):          # rain
        x, y = rng.uniform(0, W), rng.uniform(0, HH)
        p.line([(x, y), (x - 10, y + 46)], (200, 206, 214), 2)
    return p.done()


def env_bedroom_2am():                            # dark room, phone glow
    p = Painter(W, HH)
    p.vgrad(0, 0, W, FLOOR, (14, 16, 34), (26, 28, 54))
    wx = X(820)
    p.rect(wx - 140, 300, wx + 140, 600, (30, 40, 80))
    p.ell(wx + 20, 340, wx + 90, 410, (220, 226, 240))
    for sx, sy in ((wx - 90, 360), (wx - 40, 500), (wx + 100, 540)):
        p.ell(sx - 3, sy - 3, sx + 3, sy + 3, (220, 226, 240))
    p.rect(wx - 6, 300, wx + 6, 600, (20, 22, 40))
    p.rect(wx - 140, 444, wx + 140, 456, (20, 22, 40))
    p.text(X(300), 360, "2:07 AM", WD.FONT_XB, 64, (255, 80, 90))
    p.rect(X(300) - 140, 290, X(300) + 140, 430, None, (60, 60, 90), 4)
    p.rect(0, FLOOR, W, HH, (20, 20, 36))
    return p.done()


def env_perfect_feed():                           # glossy pastel studio with a wall of 'perfect' posts
    p = Painter(W, HH)
    p.vgrad(0, 0, W, FLOOR, (255, 214, 232), (214, 226, 255))
    rng = np.random.default_rng(6)
    grads = [((255, 150, 180), (255, 210, 140)), ((140, 200, 255), (200, 160, 255)), ((150, 230, 200), (255, 240, 160)),
             ((255, 180, 120), (255, 120, 160))]
    for x in xs(250, -350):
        for y in (230, 520, 810):
            c0, c1 = grads[int(rng.integers(0, 4))]
            p.vgrad(X(x), y, X(x) + 210, y + 250, c0, c1)
            p.rect(X(x), y, X(x) + 210, y + 250, None, (255, 255, 255), 8)
            p.text(X(x) + 40, y + 226, "♥", WD.FONT_XB, 26, (255, 255, 255))
    for _ in range(int(14 * W / 1080)):
        sparkle(p, rng.uniform(0, W), rng.uniform(150, 1100), rng.uniform(10, 24))
    p.glow(X(540), 900, 400 * SPREAD, 420, (255, 250, 250), 150)
    p.rect(0, FLOOR, W, HH, (250, 236, 244))
    p.rect(0, FLOOR, W, FLOOR + 8, (230, 200, 220))
    return p.done()


def env_real_room():                              # the real behind-the-scenes room: clutter, laundry, grey light
    p = Painter(W, HH)
    p.vgrad(0, 0, W, FLOOR, (150, 148, 140), (120, 118, 112))
    for x in xs(300, -300):                       # stained wallpaper stripes
        p.rect(X(x), 0, X(x) + 18, FLOOR, (140, 138, 130))
    rng = np.random.default_rng(9)
    p.rect(X(820) - 130, 300, X(820) + 130, 560, (110, 116, 124))
    p.rect(0, FLOOR, W, HH, (96, 92, 86))
    for x in xs(240, -200):                       # laundry piles, boxes, cups
        cx = X(x + rng.uniform(0, 120))
        k = int(rng.integers(0, 3))
        if k == 0:
            p.ell(cx - 90, FLOOR - 50, cx + 90, FLOOR + 20, (120, 110, 130))
        elif k == 1:
            p.rect(cx - 60, FLOOR - 90, cx + 60, FLOOR, (150, 120, 90), (110, 90, 70), 4)
        else:
            p.rect(cx - 20, FLOOR - 50, cx + 20, FLOOR, (200, 200, 196), (140, 140, 140), 3)
    return p.done()


def env_algo():                                   # the dark machine: giant like-hearts and an eye
    p = Painter(W, HH)
    p.vgrad(0, 0, W, FLOOR, (8, 6, 20), (34, 10, 46))
    for x in xs(120, -400):                       # grid
        p.line([(X(x), 0), (X(x), FLOOR)], (40, 20, 70), 2)
    for y in range(0, FLOOR, 120):
        p.line([(0, y), (W, y)], (40, 20, 70), 2)
    rng = np.random.default_rng(12)
    for _ in range(int(10 * W / 1080)):
        x, y, r = rng.uniform(0, W), rng.uniform(150, 1000), rng.uniform(30, 70)
        p.glow(x, y, r * 2, r * 2, (255, 40, 120), 60)
        p.ell(x - r, y - r, x, y, (255, 50, 120))
        p.ell(x, y - r, x + r, y, (255, 50, 120))
        p.poly([(x - r, y - r / 2), (x + r, y - r / 2), (x, y + r)], (255, 50, 120))
    ex = X(540)
    p.glow(ex, 420, 300, 140, (120, 60, 255), 120)
    p.ell(ex - 230, 340, ex + 230, 500, (230, 230, 255))
    p.ell(ex - 70, 350, ex + 70, 490, (120, 60, 255))
    p.ell(ex - 30, 390, ex + 30, 450, (10, 6, 20))
    p.rect(0, FLOOR, W, HH, (18, 8, 26))
    p.rect(0, FLOOR, W, FLOOR + 6, (255, 50, 120))
    return p.done()


def env_park(dusk=False):                         # unfiltered real life: honest daylight park
    p = Painter(W, HH)
    if dusk:
        p.vgrad(0, 0, W, FLOOR, (70, 90, 150), (240, 170, 120))
    else:
        p.vgrad(0, 0, W, FLOOR, (150, 200, 235), (214, 232, 240))
    rng = np.random.default_rng(15)
    for x in xs(300, -300):                       # trees
        cx = X(x + rng.uniform(-60, 60))
        h = rng.uniform(380, 560)
        p.rect(cx - 14, FLOOR - h, cx + 14, FLOOR, (110, 84, 60) if not dusk else (70, 56, 60))
        g = (96, 160, 96) if not dusk else (60, 80, 80)
        for dx, dy, r in ((0, -h, 110), (-70, -h + 60, 80), (70, -h + 50, 85)):
            p.ell(cx + dx - r, FLOOR + dy - r, cx + dx + r, FLOOR + dy + r, g)
    p.rect(0, FLOOR - 20, W, HH, (120, 170, 100) if not dusk else (70, 90, 70))
    p.rect(0, FLOOR + 30, W, FLOOR + 110, (200, 190, 160) if not dusk else (130, 120, 110))     # path
    if dusk:
        p.glow(X(540), 980, 500 * SPREAD, 200, (255, 200, 140), 120)
    return p.done()


WD.ENV_BUILDERS.update(f_road=env_perfect_road, r_road=env_real_road, f_bed=env_bedroom_2am, f_feed=env_perfect_feed,
                       r_room=env_real_room, f_algo=env_algo, f_park=env_park, f_dusk=lambda: env_park(True))
