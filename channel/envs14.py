"""Episode 14 look: '3 AM Cinema'. Your own embarrassing memory, screened at night in a private cinema inside your head.
Palette: moonlit indigo + teal shadows, warm amber projector/lamp light, deep velvet red. Seven sets, each with a perspective
floor so the stickman can move in depth:
  c_bed      moonlit bedroom at 3 AM (window + big moon, bed, glowing phone '3:00', ceiling = projection screen)
  c_cinema   private memory cinema (velvet curtains, big screen, rows of empty red seats, 'NOW SHOWING' marquee)
  c_control  brain control room on night shift (consoles, monitors, empty CALM DOWN desk with 'back at 7 AM' sign)
  c_lab      night brain-scan lab (scanner ring, cool cyan light)
  c_archive  endless cringe archive (filing cabinets in perspective, hanging lamps)
  c_day      bright daytime street (the head fake: busy, sunny, nobody remembers)
  c_dawn     the same bedroom at sunrise (the fix / calm ending)
"""
import math
import numpy as np
import world as WD
from world import Painter, LANDSCAPE, SPREAD, X0

W = 2800 if LANDSCAPE else 1080
HH = 1920
HZ = 1000
INDIGO, DINDIGO, MOON, AMBER, VELVET, DVELVET = (34, 40, 86), (16, 18, 44), (236, 240, 255), (255, 190, 100), (150, 28, 44), (80, 12, 26)


def X(x):
    return 540 + (x - 540) * SPREAD - X0


VX = X(540)
SCR_Y, SCR_HW, SCR_HH = (560, 420, 250) if LANDSCAPE else (470, 430, 270)     # cinema screen centre y, half width, half height
CEIL_Y = 330 if LANDSCAPE else 300                                           # bedroom 'ceiling movie' centre y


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


def stars(p, rng, n, y1, col=(220, 226, 255)):
    for _ in range(n):
        x, y = rng.uniform(0, W), rng.uniform(0, y1)
        r = rng.uniform(1.5, 3.5)
        p.ell(x - r, y - r, x + r, y + r, col)


def bedroom(p, day=False):
    wall0, wall1 = ((250, 214, 170), (255, 236, 206)) if day else (DINDIGO, INDIGO)
    p.vgrad(0, 0, W, HZ, wall0, wall1)
    for k in range(int(W / 120) + 2):                                 # faint wallpaper stripes
        x = k * 120
        p.rect(x, 0, x + 6, HZ, (240, 200, 156) if day else (40, 48, 96))
    wx = X(250)                                                       # window with the moon (or the sun)
    p.rect(wx - 170, 200, wx + 170, 640, (120, 90, 60) if day else (20, 22, 50))
    p.vgrad(wx - 150, 220, wx + 150, 620, (150, 200, 240) if day else (12, 16, 46), (255, 220, 170) if day else (40, 50, 110))
    if day:
        p.glow(wx + 40, 520, 140, 140, (255, 240, 200), 220)
        p.ell(wx - 20, 460, wx + 100, 580, (255, 244, 210))
    else:
        p.glow(wx + 50, 330, 120, 120, MOON, 160)
        p.ell(wx - 10, 270, wx + 110, 390, MOON)
        p.ell(wx + 20, 262, wx + 128, 370, (40, 50, 110))                 # crescent
        stars(p, np.random.default_rng(4), 14, 600)
    p.rect(wx - 4, 220, wx + 4, 620, (120, 90, 60) if day else (20, 22, 50))
    p.rect(wx - 150, 416, wx + 150, 424, (120, 90, 60) if day else (20, 22, 50))
    for s in (-1, 1):                                                 # curtains
        p.poly([(wx + s * 150, 180), (wx + s * 230, 180), (wx + s * 260, 680), (wx + s * 160, 660)],
               (200, 120, 90) if day else (60, 40, 100))
    bx = X(800)                                                       # bed against the wall
    p.rect(bx - 260, HZ - 330, bx + 260, HZ - 60, (150, 100, 70) if day else (60, 44, 70), (30, 20, 30), 4, r=24)   # headboard
    p.rect(bx - 300, HZ - 120, bx + 300, HZ + 40, (240, 240, 250) if day else (110, 120, 180), (30, 20, 30), 4, r=18)  # duvet
    p.rect(bx - 220, HZ - 170, bx - 40, HZ - 90, (255, 255, 255) if day else (170, 180, 220), (30, 20, 30), 4, r=24)   # pillow
    nx = X(470)                                                       # nightstand + phone glowing 3:00
    p.rect(nx - 70, HZ - 150, nx + 70, HZ + 20, (120, 84, 56) if day else (44, 34, 60), (20, 16, 30), 4)
    p.rect(nx - 38, HZ - 172, nx + 38, HZ - 150, (30, 30, 40), None, 0, r=6)
    if not day:
        p.glow(nx, HZ - 200, 90, 60, (120, 180, 255), 120)
        p.text(nx, HZ - 210, "3:00", WD.FONT_XB, 34, (190, 220, 255))
    else:
        p.text(nx, HZ - 210, "7:00", WD.FONT_XB, 34, (120, 84, 56))
    floor(p, (150, 110, 80) if day else (28, 28, 56), (170, 128, 94) if day else (40, 40, 74), rays=9)
    p.rect(0, HZ - 10, W, HZ + 6, (200, 160, 120) if day else (50, 54, 100))


def env_bed():
    p = Painter(W, HH)
    bedroom(p)
    vignette(p, 170, (6, 6, 20))
    return p.done()


def env_dawn():
    p = Painter(W, HH)
    bedroom(p, day=True)
    vignette(p, 90, (90, 50, 20))
    return p.done()


def env_cinema():                                   # private memory cinema
    p = Painter(W, HH)
    p.vgrad(0, 0, W, HZ, (24, 8, 16), (50, 14, 26))
    for s in (-1, 1):                                                 # velvet curtains with folds
        for k in range(9):
            x0 = VX + s * (SCR_HW + 40 + k * 64) * SPREAD ** 0.5
            p.rect(min(x0, x0 + s * 70), 0, max(x0, x0 + s * 70), HZ, VELVET if k % 2 == 0 else DVELVET)
        edge = VX + s * (SCR_HW + 40 + 9 * 64) * SPREAD ** 0.5
        p.rect(min(edge, edge + s * W), 0, max(edge, edge + s * W), HZ, DVELVET)
    p.rect(VX - SCR_HW * SPREAD ** 0.5 - 60, 0, VX + SCR_HW * SPREAD ** 0.5 + 60, 90, DVELVET)
    sw = SCR_HW * SPREAD ** 0.5
    p.glow(VX, SCR_Y, sw + 60, SCR_HH + 60, (200, 210, 255), 70)
    p.rect(VX - sw - 14, SCR_Y - SCR_HH - 14, VX + sw + 14, SCR_Y + SCR_HH + 14, (20, 10, 14))
    p.rect(VX - sw, SCR_Y - SCR_HH, VX + sw, SCR_Y + SCR_HH, (214, 222, 240))
    for s in (-1, 1):                                                 # wall sconces
        x = VX + s * (sw + 170)
        p.glow(x, 300, 70, 70, AMBER, 150)
        p.ell(x - 18, 284, x + 18, 316, (255, 214, 150))
    floor(p, (40, 14, 22), (58, 22, 32), rays=9)
    for r, (y, sc) in enumerate(((HZ + 70, 0.55), (HZ + 170, 0.72), (HZ + 310, 0.95))):   # rows of seats in perspective
        n = int(W / (120 * sc)) + 2
        for i in range(n):
            x = i * 120 * sc - (r * 40)
            if abs(x - VX) < 60 * sc and r == 2:
                continue                                              # a gap in the front row (the aisle he walks)
            p.rect(x, y - 110 * sc, x + 100 * sc, y, VELVET, (30, 6, 12), 3, r=int(22 * sc))
            p.rect(x - 6 * sc, y - 30 * sc, x + 106 * sc, y + 10 * sc, DVELVET, (30, 6, 12), 3, r=int(10 * sc))
    vignette(p, 180, (4, 0, 4))
    return p.done()


def env_control():                                  # brain control room, night shift
    p = Painter(W, HH)
    p.vgrad(0, 0, W, HZ, (14, 22, 40), (28, 40, 66))
    for k in range(int(W / 260) + 2):                                 # wall of monitors
        x = k * 260 - 60
        for r, y in enumerate((150, 380)):
            p.rect(x, y, x + 220, y + 170, (10, 14, 24), (60, 80, 110), 4, r=10)
            c = (60, 200, 160) if (k + r) % 3 else (230, 80, 90)
            pts = [(x + 14 + i * 12, y + 85 + 40 * math.sin(i * 0.9 + k + r) * (0.4 + 0.6 * ((k + r) % 2))) for i in range(17)]
            p.line(pts, c, 3)
    p.rect(0, HZ - 220, W, HZ - 180, (50, 64, 92))                     # console desk
    p.poly([(0, HZ - 180), (W, HZ - 180), (W, HZ), (0, HZ)], (36, 46, 70))
    rng = np.random.default_rng(6)
    for i in range(int(W / 46)):
        x = i * 46 + 12
        c = [(230, 80, 90), (90, 220, 160), (255, 190, 90), (90, 150, 255)][int(rng.integers(0, 4))]
        p.ell(x, HZ - 214, x + 18, HZ - 196, c)
    cx = X(820)                                                        # the empty CALM DOWN desk
    p.rect(cx - 150, HZ - 360, cx + 150, HZ - 250, (220, 226, 236), (20, 24, 40), 4, r=10)
    p.text(cx, HZ - 320, "CALM DOWN", WD.FONT_XB, 34, (40, 120, 90))
    p.text(cx, HZ - 278, "dept.", WD.FONT_XB, 22, (90, 100, 120))
    p.rect(cx - 90, HZ - 175, cx + 90, HZ - 120, (255, 236, 170), (20, 24, 40), 3)
    p.text(cx, HZ - 147, "back at 7 AM", WD.FONT_HAND, 26, (60, 40, 20))
    p.rect(cx + 120, HZ - 160, cx + 210, HZ - 40, (70, 80, 110), (20, 24, 40), 4, r=14)            # empty chair
    floor(p, (24, 30, 48), (38, 48, 72), rays=9)
    vignette(p, 160, (0, 0, 10))
    return p.done()


def env_lab():                                      # night brain-scan lab
    p = Painter(W, HH)
    p.vgrad(0, 0, W, HZ, (16, 46, 60), (40, 90, 104))
    for k in range(int(W / 300) + 2):                                 # wall panels
        x = k * 300
        p.rect(x + 10, 120, x + 290, HZ - 40, (30, 70, 84), (20, 50, 62), 3)
    sx = X(800)                                                        # scanner ring
    p.ell(sx - 260, HZ - 560, sx + 260, HZ - 40, (226, 236, 240), (90, 110, 120), 6)
    p.ell(sx - 130, HZ - 430, sx + 130, HZ - 170, (20, 40, 50), (90, 110, 120), 5)
    p.glow(sx, HZ - 300, 130, 130, (120, 220, 255), 90)
    p.rect(sx - 420, HZ - 200, sx + 80, HZ - 150, (200, 210, 216), (90, 110, 120), 4, r=10)     # scanner bed
    for i, y in enumerate((220, 300, 380)):                           # screen readouts on the left wall
        x = X(170)
        p.rect(x - 120, y, x + 120, y + 60, (10, 24, 30), (80, 160, 170), 3, r=6)
        p.line([(x - 100 + j * 20, y + 30 + 14 * math.sin(j + i)) for j in range(11)], (90, 230, 210), 3)
    floor(p, (40, 70, 80), (54, 90, 100), rays=9)
    vignette(p, 130, (0, 10, 16))
    return p.done()


def env_archive():                                  # endless cringe archive
    p = Painter(W, HH)
    p.vgrad(0, 0, W, HZ, (24, 30, 30), (44, 54, 52))
    p.poly([(0, 0), (VX - 220 * SPREAD, 360), (VX - 220 * SPREAD, HZ), (0, HH)], (54, 66, 62))
    p.poly([(W, 0), (VX + 220 * SPREAD, 360), (VX + 220 * SPREAD, HZ), (W, HH)], (54, 66, 62))
    p.rect(VX - 220 * SPREAD, 360, VX + 220 * SPREAD, HZ, (14, 18, 18))
    inner = 220 * SPREAD
    ds = [0.0] + [1 - 0.74 ** (k + 1) for k in range(10)]
    for side in (-1, 1):                                               # filing cabinets on both wall planes, far to near
        for k in reversed(range(len(ds) - 1)):
            d0, d1 = ds[k] + 0.012, ds[k + 1]

            def P(d, h):                                               # point on the wall at depth d, height fraction h (0 floor, 1 top)
                x = VX + side * (W / 2 + 40 - (W / 2 + 40 - inner) * d)
                top, bot = 360 * d, HH + (HZ - HH) * d
                return (x, bot - (bot - top) * h)
            H = 0.72
            shade = int(118 - 40 * d1)
            p.poly([P(d0, 0), P(d1, 0), P(d1, H), P(d0, H)], (shade, shade + 10, shade + 4), (30, 36, 34), 3)
            for j in range(1, 4):                                      # drawer seams
                p.line([P(d0, H * j / 4), P(d1, H * j / 4)], (40, 48, 46), 3)
            for j in range(4):                                         # drawer handles + labels
                hh = H * (j + 0.55) / 4
                a, b2 = P(d0 + (d1 - d0) * 0.35, hh), P(d0 + (d1 - d0) * 0.65, hh)
                p.line([a, b2], (200, 200, 190), max(2, int(8 * (1 - d1) + 2)))
    hot = None
    for i in range(4):                                                 # hanging lamps down the aisle
        d = 1 - 0.6 ** (i + 1)
        y = 360 * d + 40
        r = 40 * (1 - d) + 10
        p.line([(VX, 0), (VX, y)], (20, 20, 20), 3)
        p.glow(VX, y + r, r * 3, r * 3, (255, 220, 150), 110)
        p.poly([(VX - r, y + r), (VX + r, y + r), (VX + r * 0.4, y), (VX - r * 0.4, y)], (60, 70, 66))
    floor(p, (40, 46, 44), (54, 62, 58), rays=8)
    vignette(p, 160)
    return p.done()


def env_day():                                      # bright daytime street: the head fake
    p = Painter(W, HH)
    p.vgrad(0, 0, W, HZ, (110, 190, 250), (200, 232, 255))
    p.glow(X(860), 220, 200, 200, (255, 250, 210), 200)
    p.ell(X(860) - 70, 150, X(860) + 70, 290, (255, 246, 190))
    rng = np.random.default_rng(21)
    pal = [(250, 196, 120), (240, 150, 120), (150, 200, 170), (250, 220, 150), (170, 180, 230)]
    x = -40
    while x < W + 40:
        w, h = rng.uniform(150, 230), rng.uniform(330, 600)
        c = pal[int(rng.integers(0, 5))]
        p.rect(x, HZ - h, x + w, HZ, c)
        p.rect(x - 6, HZ - h - 16, x + w + 6, HZ - h, tuple(int(v * 0.8) for v in c))
        for yy in np.arange(HZ - h + 40, HZ - 140, 90):
            for xx in np.arange(x + 22, x + w - 40, 56):
                p.rect(xx, yy, xx + 30, yy + 46, (220, 240, 255), tuple(int(v * 0.7) for v in c), 3)
        p.rect(x + w * 0.3, HZ - 110, x + w * 0.7, HZ, tuple(int(v * 0.6) for v in c))     # shop door
        p.rect(x + 4, HZ - 150, x + w - 4, HZ - 120, ((230, 80, 80), (80, 160, 220), (90, 190, 120))[int(rng.integers(0, 3))])  # awning
        x += w + 4
    floor(p, (200, 196, 190), (214, 210, 204), rays=9)
    p.rect(0, HZ - 6, W, HZ + 14, (170, 166, 160))
    vignette(p, 50)
    return p.done()


WD.ENV_BUILDERS.update(c_bed=env_bed, c_dawn=env_dawn, c_cinema=env_cinema, c_control=env_control, c_lab=env_lab,
                       c_archive=env_archive, c_day=env_day)
