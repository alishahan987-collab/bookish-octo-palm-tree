"""Episode 15 look: 'Memory Hotel'. A retro mid-century world of doors (mint, coral, mustard, cream, brass).
Every set shares ONE consistent depth model so the stickman can walk through doorways in real perspective:
eye level EYE; a character standing at floor y has scale s(y) = 2 * (y - EYE) / (1300 - EYE)  (y=1300 -> 2.0).
Back walls meet the floor at HZ (=1000 -> s 0.77), so a doorway there is sized for him (door h ~ 1.25x his height).
Sets:
  m_kitchen  home kitchen: checker floor, mint cabinets, coral retro fridge, doorway to a coral hallway
  m_living   living room: mustard walls, coral couch, lamp, TV, doorway back to the mint kitchen
  m_hall     hotel corridor in one-point perspective, numbered doors on both walls, carpet runner, sconces
  m_lobby    hotel lobby: front desk with bell, key cubbies, elevator with arrow dial, art-deco sunburst, palms
  m_vr       'video-game building' from the experiment: wireframe rooms, doorway between ROOM A and ROOM B
  m_vr_long  the same game world as ONE long room (same distance, no door)
  m_edit     film-editing bay: giant film strip of life's scenes, cut marks at the doors, splicer desk, reels
"""
import math
import numpy as np
import world as WD
from world import Painter, LANDSCAPE, SPREAD, X0

W = 2800 if LANDSCAPE else 1080
HH = 1920
HZ = 1000
EYE = 811.0
MINT, DMINT, CORAL, DCORAL = (150, 212, 190), (70, 140, 124), (238, 120, 104), (170, 70, 64)
MUSTARD, CREAM, TEAL, BRASS, WALNUT = (234, 184, 70), (250, 240, 222), (28, 70, 76), (196, 152, 72), (120, 78, 50)
INK = (34, 30, 36)


def X(x):
    return 540 + (x - 540) * SPREAD - X0


VX = X(540)


def scale_at(y):
    return 2.0 * (y - EYE) / (1300 - EYE)


def y_at(s):
    return EYE + s * (1300 - EYE) / 2.0


# doorways on the back wall: env -> list of (world x, half width, height, interior colour)
DOOR_HW, DOOR_H = 66, 262
DOORS = dict(m_kitchen=[(470, DOOR_HW, DOOR_H)], m_living=[(540, DOOR_HW, DOOR_H)], m_vr=[(540, DOOR_HW, DOOR_H)])
LEAF = dict(m_kitchen=(250, 236, 214), m_living=(200, 140, 60), m_vr=(40, 110, 104))


def floor_persp(p, c0, c1, hz=HZ, tile=150, rows=9, line=None):
    """Checkerboard floor in true perspective toward (VX, EYE)."""
    p.rect(0, hz, W, HH, c0)
    s0 = scale_at(hz)
    ys = [hz]
    s = s0
    for r in range(rows + 8):
        s = s * 1.22
        ys.append(y_at(s))
    for r in range(len(ys) - 1):
        ya, yb = ys[r], min(HH + 200, ys[r + 1])
        sa, sb = scale_at(ya), scale_at(yb)
        for k in range(-40, 41):
            xa0, xa1 = VX + k * tile * sa / 2, VX + (k + 1) * tile * sa / 2
            xb0, xb1 = VX + k * tile * sb / 2, VX + (k + 1) * tile * sb / 2
            if max(xa1, xb1) < -50 or min(xa0, xb0) > W + 50:
                continue
            if (k + r) % 2 == 0:
                p.poly([(xa0, ya), (xa1, ya), (xb1, yb), (xb0, yb)], c1)
    if line:
        p.rect(0, hz - 4, W, hz + 8, line)


def wood_floor(p, c0, c1, hz=HZ):
    p.rect(0, hz, W, HH, c0)
    for k in range(-30, 31):
        xa = VX + k * 70 * scale_at(hz) / 2
        xb = VX + k * 70 * scale_at(HH) / 2
        p.line([(xa, hz), (xb, HH)], c1, 3)


def vignette(p, a=110, col=(0, 0, 0)):
    def fn(d, k):
        for i in range(12):
            e = i * 20
            d.rectangle([e * k, e * k, (W - e) * k, (HH - e) * k], outline=col + (int(a * (1 - i / 12) ** 2),), width=int(20 * k))
    p.overlay(fn)


def doorway(p, wx, hw, h, frame, inside_wall, inside_floor, trim=None, number=None):
    """A doorway in the back wall with a small room visible beyond it (its own floor in perspective)."""
    cx = X(wx)
    x0, x1, y0 = cx - hw, cx + hw, HZ - h
    p.rect(x0 - 18, y0 - 18, x1 + 18, HZ, frame)                         # casing
    p.vgrad(x0, y0, x1, HZ, tuple(int(c * 0.8) for c in inside_wall), inside_wall)
    fy = y_at(scale_at(HZ) * 0.72)                                       # back wall of the next room
    p.poly([(x0, HZ), (x1, HZ), (x1, fy), (x0, fy)], inside_floor)
    p.rect(x0, fy - 3, x1, fy + 2, tuple(int(c * 0.7) for c in inside_wall))
    p.glow(cx, y0 + h * 0.45, hw * 1.2, h * 0.5, (255, 240, 210), 50)
    if trim:
        p.rect(x0 - 18, y0 - 30, x1 + 18, y0 - 18, trim)
    if number:
        p.rect(cx - 30, y0 - 78, cx + 30, y0 - 38, BRASS, INK, 3, r=8)
        p.text(cx, y0 - 58, number, WD.FONT_XB, 24, INK)


# ----------------------------------------------------------------------------- sets
def env_kitchen():
    p = Painter(W, HH)
    p.vgrad(0, 0, W, HZ, (244, 232, 210), CREAM)
    for k in range(int(W / 60) + 1):                                     # mint subway-tile band
        for r in range(4):
            x = k * 60 + (30 if r % 2 else 0)
            p.rect(x, 600 + r * 36, x + 56, 632 + r * 36, (196, 232, 216), (170, 214, 196), 2, r=4)
    for wx in [x for x in range(-1600, 2700, 260) if abs(x - 470) > 200 and abs(x - 880) > 220]:   # upper cabinets
        cx = X(wx)
        p.rect(cx - 110, 250, cx + 110, 520, MINT, DMINT, 4, r=10)
        p.rect(cx - 10, 380, cx + 10, 420, BRASS, None, 0, r=4)
    wx = X(220)                                                          # window over the sink
    p.rect(wx - 140, 280, wx + 140, 560, (255, 255, 255), WALNUT, 6, r=8)
    p.vgrad(wx - 126, 294, wx + 126, 546, (160, 214, 240), (240, 246, 220))
    p.glow(wx, 420, 200, 200, (255, 246, 214), 90)
    p.rect(wx - 4, 294, wx + 4, 546, (255, 255, 255))
    doorway(p, 470, DOOR_HW, DOOR_H, (250, 250, 244), (240, 150, 130), (200, 110, 96), trim=MINT)
    # counter run (left) with oven
    for x0, x1 in ((X(-1600), X(395)), (X(545), X(760))):
        if x1 - x0 < 40:
            continue
        p.rect(x0, HZ - 190, x1, HZ, MINT, DMINT, 4)
        p.rect(x0 - 10, HZ - 206, x1 + 10, HZ - 186, WALNUT, None, 0, r=4)
        for k in range(int((x1 - x0) / 140)):
            xx = x0 + 20 + k * 140
            p.rect(xx, HZ - 170, xx + 110, HZ - 20, (172, 224, 204), DMINT, 3, r=6)
            p.rect(xx + 45, HZ - 150, xx + 65, HZ - 140, BRASS)
    p.rect(X(220) - 70, HZ - 214, X(220) + 70, HZ - 200, (200, 204, 210), INK, 3, r=4)   # sink
    p.ell(X(150) - 40, HZ - 250, X(150) + 40, HZ - 206, CORAL, INK, 3)                  # kettle
    fx = X(880)                                                          # retro fridge
    p.rect(fx - 120, HZ - 520, fx + 120, HZ, CORAL, DCORAL, 5, r=40)
    p.line([(fx - 116, HZ - 330), (fx + 116, HZ - 330)], DCORAL, 5)
    p.rect(fx - 100, HZ - 470, fx - 86, HZ - 360, (250, 250, 250), None, 0, r=6)
    p.rect(fx - 100, HZ - 300, fx - 86, HZ - 180, (250, 250, 250), None, 0, r=6)
    p.ell(fx + 20, HZ - 450, fx + 52, HZ - 418, MUSTARD)                 # magnets
    p.rect(fx + 50, HZ - 400, fx + 90, HZ - 360, MINT)
    p.glow(VX, 120, 300, 120, (255, 240, 200), 70)                       # ceiling lamp
    p.ell(VX - 70, 60, VX + 70, 130, MUSTARD, INK, 4)
    floor_persp(p, (236, 226, 206), (150, 206, 186), line=(214, 200, 176))
    vignette(p, 70, (60, 40, 20))
    return p.done()


def env_living():
    p = Painter(W, HH)
    p.vgrad(0, 0, W, HZ, (220, 164, 60), MUSTARD)
    for k in range(int(W / 90) + 1):                                     # mid-century wallpaper: little diamonds
        for r in range(9):
            x, y = k * 90 + (45 if r % 2 else 0), 90 + r * 100
            p.poly([(x, y - 12), (x + 10, y), (x, y + 12), (x - 10, y)], (246, 204, 110))
    doorway(p, 540, DOOR_HW, DOOR_H, CREAM, (190, 236, 220), (236, 226, 206), trim=CORAL)
    for wx in (300, 790):                                                # framed pictures
        cx = X(wx)
        p.rect(cx - 70, 380, cx + 70, 500, WALNUT, INK, 3)
        p.rect(cx - 56, 394, cx + 56, 486, MINT if wx < 540 else CORAL)
        p.ell(cx - 20, 410, cx + 20, 450, CREAM)
    lx = X(-30) if LANDSCAPE else X(60)                                  # floor lamp
    p.line([(lx, HZ + 60), (lx, 470)], INK, 6)
    p.poly([(lx - 70, 470), (lx + 70, 470), (lx + 44, 380), (lx - 44, 380)], CREAM, INK, 3)
    p.glow(lx, 480, 220, 220, (255, 236, 190), 120)
    cx = X(220)                                                          # coral couch against the wall
    p.rect(cx - 260, HZ - 230, cx + 260, HZ - 90, CORAL, DCORAL, 5, r=30)
    p.rect(cx - 290, HZ - 130, cx + 290, HZ + 10, (226, 106, 92), DCORAL, 5, r=24)
    for s in (-1, 1):
        p.rect(cx + s * 270 - 30, HZ - 160, cx + s * 270 + 30, HZ + 10, DCORAL, INK, 3, r=16)
    for q in (-120, 40):
        p.rect(cx + q, HZ - 200, cx + q + 90, HZ - 120, MUSTARD if q < 0 else MINT, INK, 3, r=16)
    tx = X(860)                                                          # TV on a sideboard
    p.rect(tx - 150, HZ - 150, tx + 150, HZ, WALNUT, INK, 4, r=6)
    p.rect(tx - 120, HZ - 360, tx + 120, HZ - 170, (40, 44, 52), INK, 5, r=18)
    p.rect(tx - 100, HZ - 340, tx + 100, HZ - 190, (90, 150, 170), None, 0, r=12)
    wood_floor(p, (176, 120, 72), (150, 98, 58))
    p.poly([(VX - 420 * SPREAD ** 0.5, HZ + 120), (VX + 420 * SPREAD ** 0.5, HZ + 120), (VX + 620 * SPREAD ** 0.5, HZ + 360),
            (VX - 620 * SPREAD ** 0.5, HZ + 360)], (150, 212, 190))      # rug
    p.rect(0, HZ - 6, W, HZ + 8, (190, 132, 50))
    vignette(p, 80, (60, 30, 10))
    return p.done()


HC_HW, HC_H = 430 * SPREAD ** 0.35, 330          # corridor half-width / ceiling height per unit scale
S_FAR = 0.26


def env_hall():
    p = Painter(W, HH)
    sF = S_FAR
    yF = y_at(sF)
    p.rect(0, 0, W, HH, (60, 40, 46))
    # ceiling, walls, floor as perspective quads (corridor runs straight away from camera)
    sN = 4.2
    yN = y_at(sN)
    cxF0, cxF1 = VX - HC_HW * sF, VX + HC_HW * sF
    cyF = EYE - HC_H * sF
    p.poly([(VX - HC_HW * sN, EYE - HC_H * sN), (VX + HC_HW * sN, EYE - HC_H * sN), (cxF1, cyF), (cxF0, cyF)], (230, 214, 186))   # ceiling
    for side in (-1, 1):
        p.poly([(VX + side * HC_HW * sN, EYE - HC_H * sN), (VX + side * HC_HW * sN, yN), (VX + side * HC_HW * sF, yF),
                (VX + side * HC_HW * sF, cyF)], (232, 132, 112) if side < 0 else (226, 124, 106))
    p.poly([(VX - HC_HW * sN, yN), (VX + HC_HW * sN, yN), (cxF1, yF), (cxF0, yF)], (110, 60, 56))                          # floor
    # carpet runner with diamonds
    rw = 0.55
    p.poly([(VX - HC_HW * rw * sN, yN), (VX + HC_HW * rw * sN, yN), (VX + HC_HW * rw * sF, yF), (VX - HC_HW * rw * sF, yF)], (40, 90, 92))
    s = sF
    while s < sN:
        s2 = s * 1.18
        ya, yb = y_at(s), y_at(s2)
        ym = (ya + yb) / 2
        sm = (s + s2) / 2
        p.poly([(VX, ya), (VX + HC_HW * 0.22 * sm, ym), (VX, yb), (VX - HC_HW * 0.22 * sm, ym)], MUSTARD)
        s = s2 * 1.18
    # wainscot line + doors on both walls, numbered, receding
    for side in (-1, 1):
        ws = [sF + 0.02]
        s = sF
        while s < sN:
            s *= 1.12
            ws.append(s)
        for a, b in zip(ws[:-1], ws[1:]):
            pass
        p.line([(VX + side * HC_HW * sF, y_at(sF) - 120 * sF), (VX + side * HC_HW * sN, y_at(sN) - 120 * sN)], (190, 90, 80), 4)
        d_s = [0.42, 0.62, 0.95, 1.5, 2.5]
        for i, s1 in enumerate(d_s):
            s2 = s1 * 1.16
            xa, xb = VX + side * HC_HW * s1, VX + side * HC_HW * s2
            ya, yb = y_at(s1), y_at(s2)
            h1, h2 = 330 * s1, 330 * s2
            p.poly([(xa, ya), (xa, ya - h1), (xb, yb - h2), (xb, yb)], (60, 120, 116), INK, 3)
            p.poly([(xa, ya - h1), (xb, yb - h2), (xb, yb - h2 - 26 * s2), (xa, ya - h1 - 26 * s1)], BRASS)
            hx = xa + (xb - xa) * 0.8
            p.ell(hx - 5 * s2, (ya + yb) / 2 - 150 * s1 - 5 * s2, hx + 5 * s2, (ya + yb) / 2 - 150 * s1 + 5 * s2, MUSTARD)
            num = f"{(2 if side < 0 else 1) + 2 * (4 - i)}0{1 + i}"
            p.text((xa + xb) / 2, (ya + yb) / 2 - h1 - 60 * s1, num, WD.FONT_XB, max(10, int(30 * s1)), CREAM)
        for i, s1 in enumerate((0.5, 0.78, 1.2, 1.95, 3.2)):                # sconces between doors
            x = VX + side * HC_HW * s1
            y = y_at(s1) - 250 * s1
            p.glow(x - side * 20 * s1, y, 90 * s1, 90 * s1, (255, 214, 150), 150)
            p.ell(x - side * 14 * s1 - 12 * s1, y - 12 * s1, x - side * 14 * s1 + 12 * s1, y + 12 * s1, (255, 236, 190))
    # far end wall with the last door
    p.rect(cxF0, cyF, cxF1, yF, (214, 110, 96))
    dh, dw = 330 * sF, 70 * sF * 1.6
    p.rect(VX - dw, yF - dh, VX + dw, yF, (60, 120, 116), INK, 2)
    p.glow(VX, yF - dh * 0.5, 120, 80, (255, 220, 170), 70)
    vignette(p, 150, (30, 10, 10))
    return p.done()


def env_lobby():
    p = Painter(W, HH)
    p.vgrad(0, 0, W, HZ, (210, 96, 84), CORAL)
    cx = VX                                                              # art-deco sunburst
    for k in range(13):
        a = math.pi * (k / 12)
        p.line([(cx, 470), (cx - 520 * math.cos(a), 470 - 380 * math.sin(a))], (246, 160, 140), 10)
    p.ell(cx - 90, 380, cx + 90, 560, BRASS, INK, 4)
    p.text(cx, 470, "M H", WD.FONT_XB, 50, INK)
    p.text(cx + (0 if LANDSCAPE else 60), 640, "MEMORY HOTEL", WD.FONT_XB, 40, CREAM)
    kx = X(760)                                                          # key cubbies
    for r in range(3):
        for c in range(4):
            x, y = kx - 160 + c * 80, 260 + r * 80
            p.rect(x, y, x + 70, y + 70, WALNUT, INK, 3)
            p.line([(x + 35, y + 14), (x + 35, y + 44)], BRASS, 4)
            p.ell(x + 27, y + 40, x + 43, y + 56, BRASS)
    ex = X(165)                                                          # elevator
    p.rect(ex - 150, HZ - 420, ex + 150, HZ, BRASS, INK, 5)
    p.rect(ex - 130, HZ - 400, ex - 2, HZ, (220, 200, 160), INK, 3)
    p.rect(ex + 2, HZ - 400, ex + 130, HZ, (220, 200, 160), INK, 3)
    p.ell(ex - 60, HZ - 520, ex + 60, HZ - 440, BRASS, INK, 4)
    p.line([(ex, HZ - 480), (ex + 34, HZ - 500)], INK, 5)
    for px in (X(60), X(1020)):                                          # potted palms
        p.rect(px - 50, HZ - 120, px + 50, HZ, MUSTARD, INK, 4, r=10)
        for k in range(7):
            a = math.pi * (0.1 + 0.8 * k / 6)
            p.line([(px, HZ - 120), (px - 140 * math.cos(a), HZ - 120 - 220 * math.sin(a))], (60, 140, 100), 14)
    dx = X(760)                                                          # front desk
    p.rect(dx - 260, HZ - 210, dx + 260, HZ + 40, WALNUT, INK, 5, r=10)
    p.rect(dx - 280, HZ - 230, dx + 280, HZ - 200, MUSTARD, INK, 4, r=8)
    for k in range(5):
        p.rect(dx - 230 + k * 96, HZ - 180, dx - 160 + k * 96, HZ + 10, (140, 92, 58), None, 0, r=6)
    p.ell(dx + 150, HZ - 262, dx + 200, HZ - 228, BRASS, INK, 3)        # desk bell
    p.rect(dx + 170, HZ - 274, dx + 180, HZ - 262, INK)
    p.glow(VX, 110, 360, 140, (255, 230, 180), 110)                      # chandelier
    for k in range(5):
        p.ell(VX - 120 + k * 60 - 10, 120, VX - 120 + k * 60 + 10, 150, (255, 240, 200))
    floor_persp(p, CREAM, (232, 140, 122), line=(170, 80, 70))
    vignette(p, 100, (50, 10, 10))
    return p.done()


def _wire_room(p, door, label, long=False):
    p.rect(0, 0, W, HH, (18, 44, 50))
    g = (90, 210, 180)
    for k in range(0, int(W / 80) + 1):                                  # back-wall grid
        p.line([(k * 80, 120), (k * 80, HZ)], (40, 100, 96), 2)
    for y in range(120, HZ, 80):
        p.line([(0, y), (W, y)], (40, 100, 96), 2)
    p.rect(0, 116, W, 124, g)
    for k in range(-40, 41):                                             # floor grid in perspective
        p.line([(VX + k * 60 * scale_at(HZ) / 2, HZ), (VX + k * 60 * scale_at(HH) / 2, HH)], (40, 110, 100), 2)
    s = scale_at(HZ)
    while y_at(s) < HH:
        p.line([(0, y_at(s)), (W, y_at(s))], (40, 110, 100), 2)
        s *= 1.15
    p.rect(0, HZ - 3, W, HZ + 3, g)
    if door:
        doorway(p, 540, DOOR_HW, DOOR_H, (90, 210, 180), (120, 60, 70), (80, 40, 50))
        p.text(X(540), HZ - DOOR_H - 50, "ROOM B", WD.FONT_XB, 30, (240, 150, 130))
    p.text(X(150) if not long else X(540), 200, label, WD.FONT_XB, 40, g)
    tabs = (250, 830) if not long else (-500 if LANDSCAPE else 120, 1580 if LANDSCAPE else 960)
    for tx in tabs:                                                       # wireframe tables against the wall
        cx = X(tx)
        y0 = HZ + 30
        s = scale_at(y0)
        w, h = 120 * s, 110 * s
        p.poly([(cx - w, y0 - h), (cx + w, y0 - h), (cx + w * 0.86, y0 - h - 26 * s), (cx - w * 0.86, y0 - h - 26 * s)], (30, 80, 80), g, 3)
        for q in (-w + 6, w - 6):
            p.line([(cx + q, y0 - h), (cx + q, y0)], g, 4)
    p.glow(VX, 400, 700, 400, (90, 230, 200), 40)


def env_vr():
    p = Painter(W, HH)
    _wire_room(p, True, "ROOM A")
    return p.done()


def env_vr_long():
    p = Painter(W, HH)
    _wire_room(p, False, "ONE BIG ROOM", long=True)
    return p.done()


STRIP_Y = 470 if LANDSCAPE else 430
FRAME_W = 230


def env_edit():
    p = Painter(W, HH)
    p.vgrad(0, 0, W, HZ, (60, 46, 40), (96, 70, 52))
    p.rect(0, STRIP_Y - 150, W, STRIP_Y + 150, (30, 26, 28))              # the film strip of your day
    for k in range(int(W / 40) + 1):
        for y in (STRIP_Y - 132, STRIP_Y + 112):
            p.rect(k * 40 + 8, y, k * 40 + 28, y + 20, (240, 230, 210), None, 0, r=3)
    scenes = [((150, 212, 190), "KITCHEN"), ((238, 120, 104), "HALLWAY"), ((234, 184, 70), "LIVING ROOM"), ((120, 160, 220), "BEDROOM")]
    n = int(W / (FRAME_W + 30)) + 1
    x0 = VX - (FRAME_W + 30) * (n // 2) - FRAME_W / 2
    for i in range(n):
        x = x0 + i * (FRAME_W + 30)
        col, name = scenes[i % 4]
        p.rect(x, STRIP_Y - 96, x + FRAME_W, STRIP_Y + 96, col)
        p.rect(x + FRAME_W * 0.38, STRIP_Y - 50, x + FRAME_W * 0.62, STRIP_Y + 96, tuple(int(c * 0.7) for c in col))   # a door in each frame
        p.text(x + FRAME_W / 2, STRIP_Y - 70, name, WD.FONT_XB, 18, (40, 30, 30))
    for wx in (-1400, -600, 140, 940, 1700):                              # film reels on the wall
        cx = X(wx)
        if -200 < cx < W + 200:
            p.ell(cx - 80, 700, cx + 80, 860, (180, 184, 190), INK, 5)
            for k in range(5):
                a = 2 * math.pi * k / 5
                p.ell(cx + 46 * math.cos(a) - 18, 780 + 46 * math.sin(a) - 18, cx + 46 * math.cos(a) + 18, 780 + 46 * math.sin(a) + 18, (60, 46, 40))
    dx = X(820)                                                          # splicer desk
    p.rect(dx - 220, HZ - 170, dx + 220, HZ + 30, WALNUT, INK, 5, r=8)
    p.rect(dx - 240, HZ - 190, dx + 240, HZ - 166, MUSTARD, INK, 4, r=6)
    p.rect(dx - 90, HZ - 250, dx + 90, HZ - 190, (180, 184, 190), INK, 4, r=8)
    lx = X(140)                                                          # lamp
    p.glow(lx, 300, 260, 260, (255, 210, 140), 120)
    p.poly([(lx - 80, 330), (lx + 80, 330), (lx + 40, 250), (lx - 40, 250)], MUSTARD, INK, 3)
    p.line([(lx, 250), (lx, 120)], INK, 5)
    wood_floor(p, (70, 50, 40), (56, 40, 32))
    p.rect(0, HZ - 6, W, HZ + 8, (40, 30, 26))
    vignette(p, 160, (10, 6, 4))
    return p.done()


WD.ENV_BUILDERS.update(m_kitchen=env_kitchen, m_living=env_living, m_hall=env_hall, m_lobby=env_lobby, m_vr=env_vr,
                       m_vr_long=env_vr_long, m_edit=env_edit)
