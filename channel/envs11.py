"""Episode 11 look: 'VHS time loop'. Deep perspective sets (the floor runs to a vanishing point so the stickman can
walk INTO the scene, not just across it), dusty tape colours (teal, magenta, amber), a corridor of identical doors,
the same living room in two different dressings, a wireframe VR maze, a synthwave grid, a brain-scan lab, a red
night corridor, a CRT-TV room and a pastel sunrise rooftop. A VHS overlay (scan lines, PLAY/REC HUD) is added per
frame in the episode file."""
import math
import numpy as np
import world as WD
from world import Painter, FLOOR, LANDSCAPE, SPREAD, X0

W = 2800 if LANDSCAPE else 1080
HH = 1920
HZ = 960                                         # horizon / back-wall floor line (world y)
TEAL, MAG, AMBER, CREAM, NAVY = (60, 150, 160), (220, 70, 150), (255, 176, 80), (246, 232, 206), (26, 22, 48)


def X(x):
    return 540 + (x - 540) * SPREAD - X0


VX = X(540)


def floor_grid(p, col, line, hz=HZ, n=14, rows=9, w=2):
    """Perspective floor: rays to the vanishing point + rows that get closer toward the horizon."""
    p.rect(0, hz, W, HH, col)
    for k in range(-n * 3, n * 3 + 1):
        p.line([(VX + k * 40 * SPREAD, hz), (VX + k * 260 * SPREAD, HH)], line, w)
    for r in range(1, rows + 1):
        y = hz + (HH - hz) * (r / rows) ** 2.2
        p.line([(0, y), (W, y)], line, w)


def corridor(p, wall, wall2, back, floor, line, bw=200, top=560):
    """A corridor seen down its length: back wall at the vanishing point, two side walls, a floor and ceiling."""
    bx0, bx1 = VX - bw * SPREAD, VX + bw * SPREAD
    p.rect(0, 0, W, HH, wall)
    p.poly([(0, 0), (bx0, top), (bx0, HZ), (0, HH)], wall)
    p.poly([(W, 0), (bx1, top), (bx1, HZ), (W, HH)], wall2)
    p.poly([(0, 0), (W, 0), (bx1, top), (bx0, top)], tuple(max(0, c - 22) for c in wall))
    p.rect(bx0, top, bx1, HZ, back)
    p.poly([(bx0, HZ), (bx1, HZ), (W, HH), (0, HH)], floor)
    for k in range(-8, 9):
        p.line([(VX + k * bw * SPREAD / 8, HZ), (VX + k * 160 * SPREAD, HH)], line, 2)
    for r in range(1, 9):
        u = (r / 8) ** 2.2
        y = HZ + (HH - HZ) * u
        hw = bw * SPREAD + (W / 2 + 400 - bw * SPREAD) * u
        p.line([(VX - hw, y), (VX + hw, y)], line, 2)
    return bx0, bx1, top


def side_door(p, side, u0, u1, bx, top, col, frame, num=None):
    """A door on a side wall between depth fractions u0..u1 (0 = back wall, 1 = screen edge)."""
    edge = 0 if side < 0 else W

    def at(u, v):                                  # u depth, v height fraction (0 floor .. 1 ceiling) on the side wall
        x = bx + (edge - bx) * u
        yf = HZ + (HH - HZ) * u
        yc = top + (0 - top) * u
        return (x, yf + (yc - yf) * v)
    q = [at(u0, 0), at(u1, 0), at(u1, 0.72), at(u0, 0.72)]
    p.poly(q, frame)
    inset = [at(u0 + 0.12 * (u1 - u0), 0.0), at(u1 - 0.12 * (u1 - u0), 0.0), at(u1 - 0.12 * (u1 - u0), 0.66), at(u0 + 0.12 * (u1 - u0), 0.66)]
    p.poly(inset, col)
    kx, ky = at(u1 - 0.24 * (u1 - u0), 0.33)
    r = 4 + 10 * u1
    p.ell(kx - r, ky - r, kx + r, ky + r, AMBER)
    if num:
        nx, ny = at((u0 + u1) / 2, 0.56)
        p.text(nx, ny, num, WD.FONT_XB, int(14 + 46 * (u0 + u1) / 2), CREAM)


def vignette(p, a=150):
    def fn(d, k):
        for i in range(14):
            e = i * 18
            d.rectangle([e * k, e * k, (W - e) * k, (HH - e) * k], outline=(0, 0, 0, int(a * (1 - i / 14) ** 2)), width=int(18 * k))
    p.overlay(fn)


# ----------------------------------------------------------------------------- sets
def env_hall(dark=False):                         # endless corridor of identical doors (all '11')
    p = Painter(W, HH)
    if dark:
        wall, wall2, back, floor, line = (60, 16, 26), (48, 12, 22), (24, 6, 12), (34, 10, 16), (90, 30, 40)
    else:
        wall, wall2, back, floor, line = (46, 92, 104), (38, 78, 90), (22, 30, 46), (52, 40, 58), (78, 64, 88)
    bx0, bx1, top = corridor(p, wall, wall2, back, floor, line)
    for side, bx in ((-1, bx0), (1, bx1)):
        for (u0, u1) in ((0.05, 0.12), (0.2, 0.32), (0.45, 0.66)):
            side_door(p, side, u0, u1, bx, top, (150, 60, 90) if not dark else (110, 20, 30), (30, 24, 40), "11")
    for k in range(5):                                # ceiling lights shrinking into the distance
        u = (k + 0.5) / 5
        y = top * (1 - u) * 0.0 + top - (top - 40) * u ** 1.6
        hw = 30 + 220 * u ** 1.6
        col = MAG if not dark else (255, 40, 50)
        p.rect(VX - hw * SPREAD * 0.5, y - 6 - 10 * u, VX + hw * SPREAD * 0.5, y + 6 + 10 * u, col)
        p.glow(VX, y + 30, hw * SPREAD * 0.6, 80 * u + 20, col, 70)
    p.glow(VX, HZ - 120, 200 * SPREAD, 160, (255, 220, 190) if not dark else (255, 60, 60), 60)
    vignette(p)
    return p.done()


def env_room(alt=False):                          # living room; alt = SAME layout, different furniture/colours
    p = Painter(W, HH)
    wall = (232, 206, 176) if not alt else (150, 196, 200)
    p.vgrad(0, 0, W, HZ, tuple(c - 10 for c in wall), wall)
    p.rect(0, HZ - 26, W, HZ, (200, 170, 140) if not alt else (110, 150, 160))
    floor_grid(p, (164, 116, 84) if not alt else (196, 186, 170), (140, 96, 68) if not alt else (170, 160, 146), n=10, rows=8)
    # window (left) / painting (alt)
    wx0, wx1 = X(120), X(400)
    if not alt:
        p.rect(wx0, 360, wx1, 720, (120, 90, 70))
        p.vgrad(wx0 + 16, 376, wx1 - 16, 704, (255, 170, 120), (255, 220, 170))
        p.rect((wx0 + wx1) / 2 - 6, 376, (wx0 + wx1) / 2 + 6, 704, (120, 90, 70))
    else:
        p.rect(wx0, 360, wx1, 720, (40, 40, 52))
        p.vgrad(wx0 + 16, 376, wx1 - 16, 704, (40, 60, 120), (120, 80, 160))
        p.ell((wx0 + wx1) / 2 - 60, 440, (wx0 + wx1) / 2 + 60, 560, (255, 220, 120))
    # clock / mirror at the same spot (top right)
    cx = X(800)
    if not alt:
        p.ell(cx - 70, 330, cx + 70, 470, CREAM, (90, 60, 50), 8)
        p.line([(cx, 400), (cx, 350)], (60, 40, 40), 6)
        p.line([(cx, 400), (cx + 36, 420)], (60, 40, 40), 6)
    else:
        p.ell(cx - 70, 330, cx + 70, 470, (200, 230, 240), (40, 40, 52), 8)
        p.line([(cx - 30, 360), (cx + 10, 440)], (255, 255, 255), 6)
    # couch / bed silhouette (same footprint)
    sx0, sx1 = X(560), X(1000)
    if not alt:
        p.rect(sx0, 760, sx1, 900, (200, 80, 100), r=30)
        p.rect(sx0 - 20, 840, sx1 + 20, 960, (180, 64, 86), r=24)
        p.rect(sx0 + 40, 800, sx0 + 140, 880, (255, 200, 120), r=16)
    else:
        p.rect(sx0, 760, sx1, 900, (70, 120, 90), r=6)
        p.rect(sx0 - 20, 840, sx1 + 20, 960, (56, 100, 74), r=6)
        p.rect(sx0 + 40, 800, sx0 + 140, 880, (240, 240, 250), r=6)
    # lamp / plant at the same spot (left floor)
    lx = X(470)
    if not alt:
        p.rect(lx - 5, 700, lx + 5, 960, (60, 50, 50))
        p.poly([(lx - 60, 700), (lx + 60, 700), (lx + 36, 620), (lx - 36, 620)], AMBER)
        p.glow(lx, 690, 160, 120, (255, 210, 140), 90)
    else:
        p.rect(lx - 40, 880, lx + 40, 960, (190, 110, 70))
        for a in (-40, -15, 10, 35):
            p.line([(lx, 880), (lx + a * 2.2, 700 + abs(a) * 2)], (60, 140, 80), 14)
    # rug (in perspective)
    p.poly([(VX - 300 * SPREAD, 1060), (VX + 300 * SPREAD, 1060), (VX + 480 * SPREAD, 1500), (VX - 480 * SPREAD, 1500)],
           (120, 70, 120) if not alt else (220, 150, 80))
    vignette(p, 110)
    return p.done()


def env_vr():                                     # wireframe VR maze: corridor that splits LEFT / RIGHT
    p = Painter(W, HH)
    p.rect(0, 0, W, HH, (6, 10, 14))
    g = (60, 255, 170)
    bx0, bx1, top = VX - 220 * SPREAD, VX + 220 * SPREAD, 540
    for k in range(-30, 31):                      # floor rays
        p.line([(VX + k * 22 * SPREAD, HZ), (VX + k * 140 * SPREAD, HH)], (20, 90, 60), 2)
    for r in range(1, 12):
        y = HZ + (HH - HZ) * (r / 11) ** 2.2
        p.line([(0, y), (W, y)], (20, 90, 60), 2)
    for k in range(-30, 31):                      # ceiling rays
        p.line([(VX + k * 22 * SPREAD, top), (VX + k * 140 * SPREAD, 0)], (14, 60, 44), 2)
    p.line([(0, 0), (bx0, top), (bx0, HZ), (0, HH)], g, 4)
    p.line([(W, 0), (bx1, top), (bx1, HZ), (W, HH)], g, 4)
    p.rect(bx0 + 70 * SPREAD, top + 40, bx1 - 70 * SPREAD, HZ, (10, 30, 24), g, 4)        # T-junction back wall
    for s in (-1, 1):                                                                       # side openings
        ox = bx0 if s < 0 else bx1
        p.rect(min(ox, ox - s * 0) - (70 * SPREAD if s > 0 else 0), top + 40, max(ox, ox) + (70 * SPREAD if s < 0 else 0), HZ, (4, 8, 10))
        p.line([(ox - s * 70 * SPREAD, top + 40), (ox - s * 70 * SPREAD, HZ)], g, 4)
    for y in range(top + 80, HZ, 60):
        p.line([(bx0 + 70 * SPREAD, y), (bx1 - 70 * SPREAD, y)], (20, 110, 80), 2)
    p.glow(VX, HZ, 400 * SPREAD, 140, (60, 255, 170), 40)
    vignette(p, 160)
    return p.done()


def env_grid():                                   # synthwave sunset grid (the 'science' set)
    p = Painter(W, HH)
    p.vgrad(0, 0, W, HZ, (24, 10, 52), (230, 80, 140))
    rng = np.random.default_rng(3)
    for _ in range(int(60 * W / 1080)):
        x, y = rng.uniform(0, W), rng.uniform(40, 560)
        r = rng.uniform(1.5, 3.5)
        p.ell(x - r, y - r, x + r, y + r, (255, 240, 255))
    cx, cy, R = VX, 760, 230
    p.glow(cx, cy, R * 1.6, R * 1.4, (255, 150, 120), 120)
    for k in range(40):                           # striped sun
        y = cy - R + k * (2 * R / 40)
        if y > cy + 20 and (k % 4) >= 2:
            continue
        hw = math.sqrt(max(0, R * R - (y - cy) ** 2))
        c = tuple(int(a + (b - a) * k / 40) for a, b in zip((255, 230, 110), (255, 70, 140)))
        p.rect(cx - hw, y, cx + hw, y + 2 * R / 40 + 1, c)
    rng = np.random.default_rng(8)
    pts = [(0, HZ)]
    x = -50
    while x < W + 100:
        pts.append((x, HZ - rng.uniform(60, 200)))
        x += rng.uniform(80, 180)
    pts += [(W + 100, HZ)]
    p.poly(pts, (60, 20, 90))
    p.rect(0, HZ, W, HH, (26, 8, 44))
    for k in range(-40, 41):
        p.line([(VX + k * 36 * SPREAD, HZ), (VX + k * 240 * SPREAD, HH)], (255, 60, 200), 3)
    for r in range(1, 12):
        y = HZ + (HH - HZ) * (r / 11) ** 2.3
        p.line([(0, y), (W, y)], (255, 60, 200), 3)
    p.glow(VX, HZ, 600 * SPREAD, 60, (255, 120, 220), 90)
    return p.done()


def env_lab():                                    # brain-scan lab: dark navy, big monitor, scanner ring
    p = Painter(W, HH)
    p.vgrad(0, 0, W, HZ, (18, 24, 46), (30, 40, 70))
    for x in range(0, W, 90):
        p.line([(x, 0), (x, HZ)], (26, 34, 62), 2)
    floor_grid(p, (22, 28, 48), (40, 50, 84), n=12, rows=8)
    rx = X(840)                                   # scanner ring (right)
    p.ell(rx - 200, 520, rx + 200, 920, (200, 210, 230), (90, 100, 130), 10)
    p.ell(rx - 110, 610, rx + 110, 830, (14, 18, 34))
    p.rect(rx - 260, 900, rx + 260, 960, (160, 170, 196))
    mx = X(260)                                   # monitor frame (left, content drawn live)
    p.rect(mx - 190, 380, mx + 190, 680, (40, 46, 70), (120, 130, 170), 6)
    p.rect(mx - 12, 680, mx + 12, 820, (80, 86, 110))
    p.rect(mx - 90, 820, mx + 90, 840, (80, 86, 110))
    p.glow(mx, 530, 260, 220, (90, 200, 255), 40)
    vignette(p, 140)
    return p.done()


def env_tv():                                     # dim room, CRT TV on a stand, armchair
    p = Painter(W, HH)
    p.vgrad(0, 0, W, HZ, (40, 34, 52), (62, 52, 70))
    for x in range(0, W, 70):                    # wallpaper stripes
        p.rect(x, 0, x + 30, HZ, (48, 40, 60))
    floor_grid(p, (60, 44, 44), (76, 58, 56), n=10, rows=8)
    tx = X(780)
    p.rect(tx - 170, 800, tx + 170, 960, (90, 60, 44))
    p.rect(tx - 160, 520, tx + 160, 800, (70, 66, 64), (30, 28, 30), 6, r=24)
    p.rect(tx - 130, 550, tx + 70, 770, (20, 22, 26), r=30)
    for k in range(3):
        p.ell(tx + 100 - 12, 580 + 60 * k - 12, tx + 100 + 12, 580 + 60 * k + 12, (160, 150, 140))
    p.line([(tx - 40, 520), (tx - 110, 420)], (40, 40, 44), 4)
    p.line([(tx + 10, 520), (tx + 80, 430)], (40, 40, 44), 4)
    p.glow(tx - 30, 660, 280, 220, (140, 180, 255), 70)
    vignette(p, 170)
    return p.done()


def env_dawn():                                   # pastel sunrise rooftop (the answer / ending)
    p = Painter(W, HH)
    p.vgrad(0, 0, W, HZ, (120, 150, 220), (255, 200, 170))
    p.glow(VX, HZ - 80, 500 * SPREAD, 260, (255, 236, 190), 170)
    p.ell(VX - 120, HZ - 200, VX + 120, HZ + 40, (255, 240, 200))
    rng = np.random.default_rng(21)
    x = -40
    while x < W + 60:                             # far city
        w = rng.uniform(60, 140)
        h = rng.uniform(80, 300)
        p.rect(x, HZ - h, x + w, HZ, (150, 130, 180))
        x += w + rng.uniform(4, 16)
    floor_grid(p, (210, 170, 160), (190, 150, 146), n=10, rows=7)
    p.rect(0, HZ - 6, W, HZ + 14, (170, 130, 140))
    for k in range(int(6 * W / 1080) + 1):        # rooftop vents
        cx = 120 + k * 360
        p.rect(cx, HZ - 70, cx + 70, HZ, (150, 120, 130), r=8)
    return p.done()


WD.ENV_BUILDERS.update(v_hall=env_hall, v_hall_red=lambda: env_hall(True), v_room=env_room, v_room2=lambda: env_room(True),
                       v_vr=env_vr, v_grid=env_grid, v_lab=env_lab, v_tv=env_tv, v_dawn=env_dawn)
