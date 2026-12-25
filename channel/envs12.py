"""Episode 12 look: 'New Year, real January'. Warm festive night (gold, midnight blue) collides with cold January
(slate, ice blue, snow) and ends on a bright sunrise track. Nine sets, each with a perspective floor so the stickman
can move in depth: rooftop countdown, giant JANUARY 2027 wall calendar, snowy dawn street, packed gym, frozen park,
5 AM bedroom, research corkboard, kitchen, sunrise running track."""
import math
import numpy as np
import world as WD
from world import Painter, LANDSCAPE, SPREAD, X0

W = 2800 if LANDSCAPE else 1080
HH = 1920
HZ = 980
GOLD, NAVY, SNOW, SLATE, ICE = (255, 200, 80), (18, 22, 54), (240, 244, 250), (92, 104, 122), (170, 210, 236)


def X(x):
    return 540 + (x - 540) * SPREAD - X0


VX = X(540)


def floor(p, col, line, hz=HZ, rays=12, rows=8, w=2, ray_w=260):
    p.rect(0, hz, W, HH, col)
    if line is None:
        return
    for k in range(-rays * 3, rays * 3 + 1):
        p.line([(VX + k * 40 * SPREAD, hz), (VX + k * ray_w * SPREAD, HH)], line, w)
    for r in range(1, rows + 1):
        y = hz + (HH - hz) * (r / rows) ** 2.2
        p.line([(0, y), (W, y)], line, w)


def skyline(p, base, cols, win, seed, hmin=120, hmax=420, lit=0.5):
    rng = np.random.default_rng(seed)
    x = -60
    while x < W + 60:
        w = rng.uniform(70, 150)
        h = rng.uniform(hmin, hmax)
        c = cols[int(rng.integers(0, len(cols)))]
        p.rect(x, base - h, x + w, base, c)
        if win:
            for yy in np.arange(base - h + 18, base - 20, 30):
                for xx in np.arange(x + 12, x + w - 16, 24):
                    if rng.random() < lit:
                        p.rect(xx, yy, xx + 10, yy + 14, win)
        x += w + rng.uniform(2, 12)


def vignette(p, a=120):
    def fn(d, k):
        for i in range(12):
            e = i * 20
            d.rectangle([e * k, e * k, (W - e) * k, (HH - e) * k], outline=(0, 0, 0, int(a * (1 - i / 12) ** 2)), width=int(20 * k))
    p.overlay(fn)


def env_roof():                                    # New Year's Eve rooftop
    p = Painter(W, HH)
    p.vgrad(0, 0, W, HZ, (10, 12, 40), (60, 40, 110))
    rng = np.random.default_rng(2)
    for _ in range(int(80 * W / 1080)):
        x, y, r = rng.uniform(0, W), rng.uniform(20, 600), rng.uniform(1.2, 3.2)
        p.ell(x - r, y - r, x + r, y + r, (255, 250, 230))
    skyline(p, HZ - 40, [(30, 30, 70), (40, 36, 84), (24, 26, 60)], (255, 214, 120), 5, 160, 520, 0.45)
    p.rect(0, HZ - 40, W, HZ, (36, 32, 70))
    floor(p, (54, 46, 84), (70, 62, 104))
    p.rect(0, HZ - 10, W, HZ + 8, (90, 80, 130))                     # railing
    for x in range(0, W, 60):
        p.rect(x, HZ - 110, x + 6, HZ, (90, 80, 130))
    p.rect(0, HZ - 116, W, HZ - 104, (110, 100, 150))
    for row, (y0, sag) in enumerate(((300, 90), (420, 70))):         # string lights
        n = int(W / 60)
        pts = [(i * W / n, y0 + sag * math.sin(math.pi * ((i * W / n) % 540) / 540)) for i in range(n + 1)]
        p.line(pts, (30, 30, 40), 2)
        for i, (x, y) in enumerate(pts):
            c = (GOLD, (255, 120, 140), (140, 220, 255))[(i + row) % 3]
            p.glow(x, y + 10, 20, 20, c, 120)
            p.ell(x - 6, y + 4, x + 6, y + 18, c)
    vignette(p, 140)
    return p.done()


CAL_SC, CAL_Y0 = (0.74, 372) if LANDSCAPE else (1.0, 150)


def cal_y(v):
    """Map a design-space y on the vertical calendar layout to the current orientation."""
    return CAL_Y0 + (v - 150) * CAL_SC


def env_calendar():                               # a giant JANUARY 2027 wall calendar (1 Jan 2027 = Friday)
    p = Painter(W, HH)
    p.vgrad(0, 0, W, HZ, (236, 228, 214), (220, 210, 194))
    cx, k = VX, CAL_SC
    Y = cal_y
    x0, x1 = cx - 470 * k, cx + 470 * k
    p.rect(x0 + 14, Y(164), x1 + 14, Y(974), (190, 180, 166), r=20)
    p.rect(x0, Y(150), x1, Y(960), (255, 253, 248), (60, 50, 50), 6, r=20)
    p.rect(x0, Y(150), x1, Y(300), (220, 60, 70), r=20)
    p.rect(x0, Y(270), x1, Y(300), (220, 60, 70))
    for j in range(9):                                               # spiral rings
        rx = x0 + 60 * k + j * (x1 - x0 - 120 * k) / 8
        p.ell(rx - 12 * k, Y(120), rx + 12 * k, Y(170), None, (70, 70, 80), 6)
    p.text(cx, Y(226), "JANUARY 2027", WD.FONT_XB, int(72 * k), (255, 255, 255))
    cw, ch = (x1 - x0 - 40 * k) / 7, 96
    for i, d in enumerate("SMTWTFS"):
        p.text(x0 + 20 * k + cw * (i + 0.5), Y(340), d, WD.FONT_XB, int(34 * k), (150, 140, 140))
    day = 1
    for wk in range(6):
        for dd in range(7):
            if wk == 0 and dd < 5:
                continue
            if day > 31:
                break
            gx, gy = x0 + 20 * k + cw * dd, 375 + ch * wk
            p.rect(gx + 4, Y(gy + 4), gx + cw - 4, Y(gy + ch - 4), (246, 242, 234) if dd not in (0, 6) else (240, 232, 226))
            p.text(gx + 24 * k, Y(gy + 30), str(day), WD.FONT_XB, int(32 * k), (60, 50, 50))
            day += 1
    floor(p, (176, 130, 96), (156, 112, 80), rays=10)
    vignette(p, 90)
    return p.done()


def env_street():                                 # snowy grey January dawn
    p = Painter(W, HH)
    p.vgrad(0, 0, W, HZ, (120, 132, 150), (196, 204, 214))
    skyline(p, HZ, [(140, 148, 162), (126, 134, 150), (152, 158, 170)], (210, 214, 200), 8, 200, 640, 0.25)
    p.poly([(VX - 90 * SPREAD, HZ), (VX + 90 * SPREAD, HZ), (W + 200, HH), (-200, HH)], (110, 116, 128))       # road
    p.poly([(0, HZ), (VX - 90 * SPREAD, HZ), (-200, HH), (0, HH)], SNOW)
    p.poly([(W, HZ), (VX + 90 * SPREAD, HZ), (W + 200, HH), (W, HH)], SNOW)
    for r in range(1, 7):                                            # lane dashes
        u0, u1 = (r / 7) ** 2.2, ((r + 0.4) / 7) ** 2.2
        y0, y1 = HZ + (HH - HZ) * u0, HZ + (HH - HZ) * u1
        p.poly([(VX - 3 - 8 * u0, y0), (VX + 3 + 8 * u0, y0), (VX + 3 + 8 * u1, y1), (VX - 3 - 8 * u1, y1)], (236, 230, 200))
    for s in (-1, 1):                                                # lamp posts receding
        for k in range(4):
            u = (k + 1) / 4
            x = VX + s * (100 + 520 * u ** 1.6) * SPREAD
            y = HZ + (HH - HZ) * u ** 2.2 * 0.5
            h = 120 + 520 * u ** 1.6
            p.rect(x - 3 - 3 * u, y - h, x + 3 + 3 * u, y, (60, 66, 78))
            p.glow(x, y - h, 40 + 30 * u, 30 + 20 * u, (255, 236, 190), 110)
    rng = np.random.default_rng(4)
    for _ in range(40):                                              # snow lumps
        x = rng.uniform(0, W)
        p.ell(x - 40, HZ + 6, x + 40, HZ + 30, (250, 252, 255))
    vignette(p, 100)
    return p.done()


def env_gym():                                    # packed January gym
    p = Painter(W, HH)
    p.vgrad(0, 0, W, HZ, (60, 66, 80), (84, 90, 104))
    for x in range(0, W, 220):                                       # mirror panels
        p.rect(x + 10, 200, x + 210, HZ - 160, (130, 150, 170))
        p.line([(x + 40, 230), (x + 120, 380)], (190, 210, 230), 5)
    p.rect(0, 120, W, 190, (240, 90, 60))
    p.text(VX, 156, "NEW YEAR, NEW ME", WD.FONT_XB, 52, (255, 255, 255))
    for k in range(int(W / 260) + 1):                                # treadmills
        x = 40 + k * 260
        p.rect(x, HZ - 160, x + 200, HZ - 120, (40, 42, 50), r=10)
        p.line([(x + 180, HZ - 150), (x + 170, HZ - 300)], (40, 42, 50), 10)
        p.rect(x + 130, HZ - 320, x + 200, HZ - 280, (30, 34, 40), r=8)
    floor(p, (44, 46, 54), (58, 60, 70), rays=10)
    for s in (-1, 1):                                                # weight racks at the sides
        bx = VX + s * 440 * SPREAD
        p.rect(bx - 80, HZ - 240, bx + 80, HZ + 40, (70, 74, 86), (30, 30, 36), 4)
        for j in range(4):
            p.ell(bx - 60, HZ - 220 + j * 64, bx - 10, HZ - 170 + j * 64, (30, 30, 36))
            p.ell(bx + 10, HZ - 220 + j * 64, bx + 60, HZ - 170 + j * 64, (30, 30, 36))
    vignette(p, 110)
    return p.done()


def env_ice():                                    # frozen park path
    p = Painter(W, HH)
    p.vgrad(0, 0, W, HZ, (176, 204, 230), (226, 236, 246))
    rng = np.random.default_rng(9)
    for k in range(int(W / 150) + 1):                                # bare trees
        x = 40 + k * 150 + rng.uniform(-30, 30)
        h = rng.uniform(260, 460)
        p.line([(x, HZ), (x, HZ - h)], (90, 90, 104), 10)
        for j in range(4):
            yy = HZ - h * (0.45 + 0.13 * j)
            sgn = 1 if j % 2 else -1
            p.line([(x, yy), (x + sgn * rng.uniform(40, 90), yy - rng.uniform(40, 90))], (90, 90, 104), 5)
    floor(p, SNOW, None)
    p.poly([(VX - 60 * SPREAD, HZ), (VX + 60 * SPREAD, HZ), (VX + 560 * SPREAD, HH), (VX - 560 * SPREAD, HH)], ICE)      # icy path
    for k in range(10):
        u = rng.uniform(0.1, 0.9)
        y = HZ + (HH - HZ) * u ** 1.5
        hw = (60 + 500 * u ** 1.5) * SPREAD * 0.8
        xx = VX + rng.uniform(-hw, hw) * 0.6
        p.line([(xx - 60 * u, y), (xx + 90 * u, y + 6)], (236, 248, 255), 4)
    return p.done()


def env_bedroom():                                # 5 AM, still dark
    p = Painter(W, HH)
    p.vgrad(0, 0, W, HZ, (34, 40, 74), (48, 54, 92))
    wx = X(260)
    p.rect(wx - 150, 260, wx + 150, 620, (20, 22, 40), (90, 80, 70), 10)
    p.vgrad(wx - 140, 270, wx + 140, 610, (14, 18, 46), (40, 50, 100))
    p.ell(wx + 40, 320, wx + 90, 370, (230, 232, 250))
    floor(p, (70, 60, 74), (82, 72, 86), rays=10)
    bx = X(760)
    p.rect(bx - 220, HZ - 140, bx + 220, HZ + 60, (120, 90, 150), (40, 30, 50), 5, r=20)      # bed
    p.rect(bx - 200, HZ - 170, bx - 60, HZ - 110, (230, 230, 245), r=20)
    p.rect(bx - 60, HZ - 150, bx + 220, HZ + 20, (90, 130, 200), r=18)
    p.rect(X(980) - 50, HZ - 160, X(980) + 50, HZ + 40, (110, 80, 60))                        # nightstand
    p.glow(X(540), 300, 400 * SPREAD, 260, (90, 110, 200), 40)
    vignette(p, 130)
    return p.done()


def env_board():                                  # research corkboard (studies + numbers)
    p = Painter(W, HH)
    p.vgrad(0, 0, W, HZ, (60, 70, 66), (74, 86, 80))
    BY = 120 if LANDSCAPE else 0
    p.rect(VX - 500, 140 + BY, VX + 500, 880 + BY, (196, 150, 104), (110, 76, 50), 14)
    rng = np.random.default_rng(6)
    for _ in range(140):
        x, y = rng.uniform(VX - 480, VX + 480), rng.uniform(160, 860) + BY
        p.ell(x - 2, y - 2, x + 2, y + 2, (176, 132, 90))
    for (dx, dy, rot) in ((-380, 220, 0), (300, 200, 0), (-360, 640, 0), (330, 660, 0)):
        x, y = VX + dx, dy + BY
        p.rect(x - 90, y - 60, x + 90, y + 80, (252, 248, 236))
        for j in range(4):
            p.line([(x - 70, y - 30 + 24 * j), (x + 60 - 30 * (j % 2), y - 30 + 24 * j)], (180, 176, 166), 4)
        p.ell(x - 9, y - 72, x + 9, y - 54, (220, 50, 60))
    p.line([(VX - 380, 160 + BY), (VX + 300, 150 + BY), (VX + 330, 600 + BY), (VX - 360, 590 + BY), (VX - 380, 160 + BY)], (220, 50, 60), 3)
    floor(p, (90, 74, 60), (104, 86, 70), rays=10)
    vignette(p, 110)
    return p.done()


def env_kitchen():                                # 'don't eat junk'
    p = Painter(W, HH)
    p.vgrad(0, 0, W, HZ, (226, 236, 232), (210, 224, 220))
    for y in range(500, HZ - 100, 50):                               # tiles
        p.line([(0, y), (W, y)], (196, 212, 206), 2)
    fx = X(170)
    p.rect(fx - 130, 300, fx + 130, HZ + 20, (236, 240, 244), (120, 130, 140), 6, r=16)       # fridge
    p.line([(fx - 130, 560), (fx + 130, 560)], (120, 130, 140), 5)
    p.rect(fx + 90, 400, fx + 104, 520, (150, 160, 170), r=6)
    p.rect(fx + 90, 600, fx + 104, 720, (150, 160, 170), r=6)
    p.rect(X(330), HZ - 200, W, HZ - 170, (90, 80, 76))                                         # counter
    p.rect(X(330), HZ - 170, W, HZ + 20, (180, 140, 110))
    for k, c in enumerate(((240, 80, 60), (250, 200, 60), (120, 80, 50))):                     # snacks
        x = X(640) + k * 110
        p.rect(x, HZ - 300, x + 80, HZ - 200, c, (60, 40, 30), 4, r=8)
    p.rect(X(320), 260, X(900), 300, (150, 120, 100))                                          # shelf
    floor(p, (200, 196, 186), (184, 180, 170), rays=10)
    return p.done()


def env_track():                                  # sunrise running track (the finish)
    p = Painter(W, HH)
    p.vgrad(0, 0, W, HZ, (255, 170, 120), (255, 226, 170))
    p.glow(VX, HZ - 360, 520 * SPREAD, 260, (255, 250, 210), 180)
    p.ell(VX - 130, HZ - 500, VX + 130, HZ - 240, (255, 246, 200))
    for k in range(3):                                               # stadium stands
        y = HZ - 220 + k * 60
        p.rect(0, y, W, y + 50, (210 - 20 * k, 120 - 10 * k, 110 - 10 * k))
    p.rect(0, HZ - 40, W, HZ, (120, 170, 90))
    p.rect(0, HZ, W, HH, (220, 100, 70))
    for k in range(-6, 7):                                           # lanes to the vanishing point
        p.line([(VX + k * 30 * SPREAD, HZ), (VX + k * 320 * SPREAD, HH)], (255, 245, 235), 4)
    for r in range(1, 8):
        y = HZ + (HH - HZ) * (r / 7) ** 2.2
        p.line([(0, y), (W, y)], (230, 120, 90), 2)
    return p.done()


WD.ENV_BUILDERS.update(n_roof=env_roof, n_cal=env_calendar, n_street=env_street, n_gym=env_gym, n_ice=env_ice,
                       n_bed=env_bedroom, n_board=env_board, n_kitchen=env_kitchen, n_track=env_track)
