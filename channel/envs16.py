"""Episode 16 look: 'Risograph Pop'. A two-colour risograph print world: fluorescent pink + medium blue inks that overprint
into purple, a little sunflower yellow, halftone dots, slightly misregistered ink layers and paper grain (riso() pass).
Same depth model as ep15 (eye level EYE; a character at floor y has scale s(y)), so he can walk in depth on every set.
Sets:
  r_market   supermarket aisle in one-point perspective, shelves both sides, ceiling speaker (where the song gets in)
  r_bedroom  2 AM bedroom: navy-blue night, moon window, bed, glowing alarm clock (where it won't leave)
  r_studio   inside his head: a tiny recording studio, pink foam walls with brain folds, tape machine, console, REPEAT
  r_lab      record-sleeve lab: a wall of record sleeves, big board for the stats, turntable bench
  r_chart    pop-art stage: a giant music staff across the back wall (the catchy-formula chart), speaker stacks
  r_park     park: halftone sky, lollipop trees, a bench (gum) and a little puzzle table
"""
import math
import numpy as np
from PIL import Image
import world as WD
from world import Painter, LANDSCAPE, SPREAD, X0

W = 2800 if LANDSCAPE else 1080
HH = 1920
HZ = 1000
EYE = 811.0
PAPER = (246, 239, 226)
PINK, DPINK, LPINK = (255, 92, 168), (214, 50, 130), (255, 176, 210)
BLUE, DBLUE, LBLUE = (48, 112, 204), (26, 52, 120), (150, 190, 240)
PURPLE, YEL, ORANGE, GREEN = (110, 70, 170), (255, 214, 40), (255, 130, 90), (70, 160, 130)
NAVY = (22, 30, 70)
INK = NAVY


def X(x):
    return 540 + (x - 540) * SPREAD - X0


VX = X(540)


def scale_at(y):
    return 2.0 * (y - EYE) / (1300 - EYE)


def y_at(s):
    return EYE + s * (1300 - EYE) / 2.0


# ----------------------------------------------------------------------------- print finish
def riso(img, misreg=3, dots=0.16, grain=7, seed=3):
    """Halftone dots in the mid/dark tones, two ink layers slightly out of register, paper grain."""
    a = np.asarray(img).astype(np.float32)
    h, w, _ = a.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    per = 11.0
    u, v = (xx + yy) / per, (xx - yy) / per
    dot = (np.cos(2 * np.pi * u) + np.cos(2 * np.pi * v)) * 0.5            # -1..1 screen
    lum = a.mean(axis=2) / 255.0
    dark = np.clip(1 - lum, 0, 1)
    mask = (dot > 1 - 2.2 * dark).astype(np.float32) * np.clip(dark * 2.2, 0, 1)
    a = a * (1 - dots * mask[..., None])
    a[..., 0] = np.roll(a[..., 0], misreg, axis=1)                          # pink layer drifts right
    a[..., 2] = np.roll(a[..., 2], -misreg // 2, axis=0)                    # blue layer drifts up
    rng = np.random.default_rng(seed)
    n = rng.normal(0, 1, (h // 2 + 1, w // 2 + 1)).astype(np.float32)
    n = np.repeat(np.repeat(n, 2, 0), 2, 1)[:h, :w]
    a = a + grain * n[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGB")


def finish(p, **kw):
    return riso(p.done(), **kw)


def halftone_bg(p, x0, y0, x1, y1, col, step=26, rmax=7, fade=None):
    """Explicit big halftone dot field (pop-art)."""
    for yy in range(int(y0), int(y1), step):
        for k, xx in enumerate(range(int(x0), int(x1), step)):
            r = rmax
            if fade == "down":
                r = rmax * (yy - y0) / max(1, y1 - y0)
            elif fade == "up":
                r = rmax * (1 - (yy - y0) / max(1, y1 - y0))
            if r < 1:
                continue
            ox = step / 2 if (yy // step) % 2 else 0
            p.ell(xx + ox - r, yy - r, xx + ox + r, yy + r, col)


def floor_tiles(p, c0, c1, hz=HZ, tile=150):
    p.rect(0, hz, W, HH, c0)
    s = scale_at(hz)
    ys = [hz]
    for r in range(16):
        s *= 1.22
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


def planks(p, c0, c1, hz=HZ):
    p.rect(0, hz, W, HH, c0)
    for k in range(-30, 31):
        p.line([(VX + k * 70 * scale_at(hz) / 2, hz), (VX + k * 70 * scale_at(HH) / 2, HH)], c1, 3)


def vignette(p, a=90, col=NAVY):
    def fn(d, k):
        for i in range(12):
            e = i * 20
            d.rectangle([e * k, e * k, (W - e) * k, (HH - e) * k], outline=col + (int(a * (1 - i / 12) ** 2),), width=int(20 * k))
    p.overlay(fn)


def note(p, x, y, s, col, double=False):
    """A music note glyph."""
    p.ell(x - 18 * s, y - 13 * s, x + 18 * s, y + 13 * s, col)
    p.line([(x + 15 * s, y), (x + 15 * s, y - 80 * s)], col, max(2, 6 * s))
    if double:
        p.ell(x + 52 - 18 * s, y - 13 * s - 10, x + 52 + 18 * s, y + 13 * s - 10, col)
        p.line([(x + 52 + 15 * s, y - 10), (x + 52 + 15 * s, y - 90 * s)], col, max(2, 6 * s))
        p.poly([(x + 15 * s - 3, y - 80 * s), (x + 52 + 15 * s + 3, y - 90 * s), (x + 52 + 15 * s + 3, y - 70 * s), (x + 15 * s - 3, y - 60 * s)], col)
    else:
        p.poly([(x + 15 * s - 3, y - 80 * s), (x + 45 * s, y - 55 * s), (x + 40 * s, y - 45 * s), (x + 15 * s, y - 62 * s)], col)


def speaker(p, x, y, s, body=PURPLE, cone=PINK):
    p.rect(x - 70 * s, y - 100 * s, x + 70 * s, y + 100 * s, body, INK, 5, r=16 * s)
    for cy, r in ((-45, 34), (40, 48)):
        p.ell(x - r * s, y + cy * s - r * s, x + r * s, y + cy * s + r * s, cone, INK, 4)
        p.ell(x - r * 0.35 * s, y + cy * s - r * 0.35 * s, x + r * 0.35 * s, y + cy * s + r * 0.35 * s, INK)


# ----------------------------------------------------------------------------- sets
A_HW, A_H = 520 * SPREAD ** 0.35, 360       # aisle half-width / ceiling per unit scale
S_FAR = 0.3


def env_market():
    p = Painter(W, HH, PAPER)
    sF, sN = S_FAR, 4.2
    yF, yN = y_at(sF), y_at(sN)
    cyF = EYE - A_H * sF
    p.rect(0, 0, W, HH, (236, 228, 214))
    p.poly([(VX - A_HW * sN, EYE - A_H * sN), (VX + A_HW * sN, EYE - A_H * sN), (VX + A_HW * sF, cyF), (VX - A_HW * sF, cyF)], (232, 236, 246))  # ceiling
    p.poly([(VX - A_HW * sN, yN), (VX + A_HW * sN, yN), (VX + A_HW * sF, yF), (VX - A_HW * sF, yF)], (224, 214, 200))                          # floor
    s = sF                                                                   # floor tiles: alternating pale bands
    i = 0
    while s < sN:
        s2 = s * 1.15
        if i % 2 == 0:
            p.poly([(VX - A_HW * s, y_at(s)), (VX + A_HW * s, y_at(s)), (VX + A_HW * s2, y_at(s2)), (VX - A_HW * s2, y_at(s2))], (240, 224, 214))
        s, i = s2, i + 1
    p.poly([(VX - 40 * sN, yN), (VX + 40 * sN, yN), (VX + 40 * sF, yF), (VX - 40 * sF, yF)], (250, 246, 240))   # shine strip
    rng = np.random.default_rng(16)
    prods = [PINK, BLUE, YEL, PURPLE, ORANGE, GREEN, LPINK, LBLUE]
    for side in (-1, 1):                                                     # shelving units on both walls
        p.poly([(VX + side * A_HW * sN, EYE - A_H * sN), (VX + side * A_HW * sN, yN), (VX + side * A_HW * sF, yF),
                (VX + side * A_HW * sF, cyF)], (210, 220, 240) if side < 0 else (250, 214, 226))
        boards = (40, 120, 200, 280)
        for hb in boards:                                                    # shelf boards
            p.poly([(VX + side * A_HW * sF, yF - hb * sF), (VX + side * A_HW * sN, yN - hb * sN),
                    (VX + side * A_HW * sN, yN - (hb - 10) * sN), (VX + side * A_HW * sF, yF - (hb - 10) * sF)], BLUE if side < 0 else DPINK)
        s = sF
        while s < sN:                                                         # products between the boards
            s2 = s * 1.07
            for lo, hi in zip(boards[:-1], boards[1:]):
                col = prods[rng.integers(0, len(prods))]
                hgt = rng.uniform(0.55, 0.9) * (hi - lo - 10)
                xa, xb = VX + side * A_HW * s, VX + side * A_HW * s2
                ya, yb = y_at(s) - lo * s, y_at(s2) - lo * s2
                p.poly([(xa, ya), (xb, yb), (xb, yb - hgt * s2), (xa, ya - hgt * s)], col, INK, 1.5)
            s = s2 * 1.01
        for s1 in (0.5, 0.9, 1.6, 2.8):                                       # hanging aisle signs
            xs = VX + side * A_HW * s1 * 0.55
            ys = EYE - A_H * s1 * 0.82
            p.line([(xs, ys - 40 * s1), (xs, EYE - A_H * s1)], INK, 2)
            p.rect(xs - 60 * s1, ys - 40 * s1, xs + 60 * s1, ys + 10 * s1, YEL, INK, max(1, 2 * s1), r=6 * s1)
            p.text(xs, ys - 15 * s1, ("SNACKS", "CEREAL", "PASTA", "TEA")[int(s1 * 2) % 4], WD.FONT_XB, max(8, int(22 * s1)), INK)
    s = sF                                                                    # fluorescent strips
    while s < sN:
        s2 = s * 1.06
        p.poly([(VX - 60 * s, EYE - A_H * s * 0.995), (VX + 60 * s, EYE - A_H * s * 0.995), (VX + 60 * s2, EYE - A_H * s2 * 0.995),
                (VX - 60 * s2, EYE - A_H * s2 * 0.995)], (255, 255, 250))
        s = s2 * 1.35
    p.rect(VX - A_HW * sF, cyF, VX + A_HW * sF, yF, (255, 190, 214))         # far wall: FRESH sign
    p.text(VX, (cyF + yF) / 2, "FRESH", WD.FONT_XB, 34, DPINK)
    sx, sy = VX + (260 if LANDSCAPE else 230), 210                            # ceiling speaker (the culprit)
    p.line([(sx, 0), (sx, sy - 60)], INK, 5)
    p.rect(sx - 90, sy - 60, sx + 90, sy + 60, PURPLE, INK, 5, r=20)
    for k in range(5):
        for j in range(3):
            p.ell(sx - 66 + k * 33 - 7, sy - 30 + j * 30 - 7, sx - 66 + k * 33 + 7, sy - 30 + j * 30 + 7, NAVY)
    p.glow(VX, 200, 500, 200, (255, 255, 240), 60)
    vignette(p, 70)
    return finish(p)


def env_bedroom():
    p = Painter(W, HH, PAPER)
    p.vgrad(0, 0, W, HZ, (30, 40, 96), (44, 60, 130))
    halftone_bg(p, 0, 60, W, HZ, (60, 80, 160), step=30, rmax=6, fade="up")
    wx = X(760)                                                              # window with moon + stars
    p.rect(wx - 170, 230, wx + 170, 600, (20, 26, 64), LBLUE, 8, r=10)
    p.ell(wx + 20, 290, wx + 120, 390, YEL)
    p.ell(wx + 50, 280, wx + 140, 370, (20, 26, 64))
    for (a, b) in ((-120, 300), (-60, 470), (70, 520), (-130, 540), (130, 450)):
        p.ell(wx + a - 4, b - 4, wx + a + 4, b + 4, YEL)
    p.line([(wx, 230), (wx, 600)], LBLUE, 6)
    p.line([(wx - 170, 415), (wx + 170, 415)], LBLUE, 6)
    p.glow(wx, 420, 260, 260, (150, 170, 255), 60)
    px = X(300)                                                              # band poster
    p.rect(px - 90, 300, px + 90, 540, PINK, INK, 4)
    note(p, px - 20, 470, 1.4, NAVY, double=True)
    p.text(px, 330, "DO DO DO", WD.FONT_XB, 22, NAVY)
    bx = X(150)                                                              # bed against the wall
    p.rect(bx - 260, HZ - 260, bx - 220, HZ + 10, BLUE, INK, 4, r=8)          # headboard post
    p.rect(bx - 250, HZ - 300, bx + 30, HZ - 120, LBLUE, INK, 5, r=20)        # headboard
    p.rect(bx - 250, HZ - 150, bx + 300, HZ + 20, PINK, INK, 5, r=18)         # duvet
    p.rect(bx - 230, HZ - 190, bx - 60, HZ - 120, (250, 246, 240), INK, 4, r=24)   # pillow
    for k in range(5):
        p.line([(bx - 40 + k * 60, HZ - 140), (bx - 20 + k * 60, HZ + 10)], DPINK, 4)
    nx = X(470)                                                              # nightstand + glowing clock
    p.rect(nx - 70, HZ - 140, nx + 70, HZ + 10, BLUE, INK, 4, r=6)
    p.rect(nx - 56, HZ - 200, nx + 56, HZ - 140, NAVY, INK, 4, r=10)
    p.text(nx, HZ - 170, "2:00", WD.FONT_XB, 34, PINK)
    p.glow(nx, HZ - 170, 120, 60, (255, 90, 170), 90)
    planks(p, (40, 54, 110), (30, 40, 86))
    p.rect(0, HZ - 6, W, HZ + 8, NAVY)
    vignette(p, 120, (10, 10, 30))
    return finish(p, dots=0.1)


def env_studio():
    p = Painter(W, HH, PAPER)
    p.vgrad(0, 0, W, HZ, (240, 140, 184), (255, 176, 210))
    for k in range(int(W / 60) + 1):                                         # acoustic foam: pyramid wedges
        for r in range(9):
            x, y = k * 60, 130 + r * 60
            p.poly([(x, y), (x + 60, y), (x + 30, y + 30)], (255, 196, 222))
            p.poly([(x, y + 60), (x + 60, y + 60), (x + 30, y + 30)], (236, 120, 170))
    for k in range(-6, 7):                                                   # brain-fold ceiling: it's inside his head
        cx = VX + k * 300
        p.ell(cx - 190, -120, cx + 190, 130, LPINK, DPINK, 6)
        p.ell(cx - 110, -60, cx + 110, 80, None, DPINK, 4)
    p.rect(0, 120, W, 132, DPINK)
    ox = X(540)                                                              # ON AIR light
    p.rect(ox - 110, 170, ox + 110, 240, NAVY, INK, 4, r=12)
    p.text(ox, 205, "ON REPEAT", WD.FONT_XB, 28, YEL)
    p.glow(ox, 205, 160, 70, (255, 220, 60), 80)
    tx = X(200)                                                              # reel-to-reel tape machine
    p.rect(tx - 170, HZ - 520, tx + 170, HZ - 150, BLUE, INK, 6, r=16)
    p.rect(tx - 140, HZ - 260, tx + 140, HZ - 190, NAVY, INK, 3, r=8)
    for k, c in enumerate((YEL, PINK, LBLUE, YEL)):
        p.rect(tx - 120 + k * 64, HZ - 245, tx - 80 + k * 64, HZ - 205, c, INK, 2, r=6)
    p.rect(tx - 40, HZ - 150, tx + 40, HZ, NAVY)
    dx = X(800)                                                              # mixing console
    p.poly([(dx - 300, HZ - 140), (dx + 300, HZ - 140), (dx + 260, HZ - 250), (dx - 260, HZ - 250)], PURPLE, INK, 5)
    p.rect(dx - 300, HZ - 140, dx + 300, HZ + 20, NAVY, INK, 5)
    for k in range(12):
        x = dx - 240 + k * 44
        p.line([(x, HZ - 240), (x - 4, HZ - 150)], (60, 40, 110), 6)
        p.rect(x - 14, HZ - 210 + (k * 37) % 60, x + 10, HZ - 196 + (k * 37) % 60, YEL if k % 3 else PINK, INK, 2, r=3)
    p.rect(dx - 90, HZ - 330, dx + 90, HZ - 262, YEL, INK, 5, r=14)          # the big REPEAT button
    p.text(dx, HZ - 296, "REPEAT", WD.FONT_XB, 30, NAVY)
    mx = X(470)                                                              # the inner-voice microphone
    p.line([(mx, HZ + 20), (mx, HZ - 300)], NAVY, 8)
    p.line([(mx - 60, HZ + 20), (mx + 60, HZ + 20)], NAVY, 8)
    p.rect(mx - 28, HZ - 380, mx + 28, HZ - 290, (220, 220, 230), INK, 5, r=26)
    p.text(mx, HZ - 420, "INNER VOICE", WD.FONT_XB, 22, NAVY)
    for (nx, ny, nc) in ((-500, 520, BLUE), (1450, 470, PURPLE), (60, 330, NAVY), (1050, 360, BLUE)):
        if -100 < X(nx) < W + 100:
            note(p, X(nx), ny, 1.3, nc, double=nx % 2 == 0)
    planks(p, (180, 70, 130), (150, 50, 110))
    p.rect(0, HZ - 6, W, HZ + 8, DPINK)
    vignette(p, 90, (80, 10, 50))
    return finish(p)


def env_lab():
    p = Painter(W, HH, PAPER)
    p.vgrad(0, 0, W, HZ, (226, 234, 248), (206, 220, 244))
    rng = np.random.default_rng(5)
    cols = [PINK, BLUE, YEL, PURPLE, ORANGE, GREEN, LPINK, LBLUE, NAVY]
    for k in range(int(W / 130) + 1):                                         # wall of record sleeves
        for r in range(3):
            x, y = 20 + k * 130, 150 + r * 130
            if abs(x + 55 - VX) < 330 * (1.4 if LANDSCAPE else 1.0):
                continue
            c = cols[rng.integers(0, len(cols))]
            p.rect(x, y, x + 110, y + 110, c, INK, 3)
            p.ell(x + 22, y + 22, x + 88, y + 88, NAVY if c != NAVY else PINK)
            p.ell(x + 46, y + 46, x + 64, y + 64, YEL)
    p.rect(VX - 300, 140, VX + 300, 540, (252, 250, 244), INK, 6, r=12)       # big board for the stats
    p.rect(VX - 300, 140, VX + 300, 186, BLUE, INK, 6, r=12)
    p.text(VX, 164, "EARWORM LAB", WD.FONT_XB, 26, PAPER)
    bx = X(840)                                                              # bench with a turntable
    p.rect(bx - 240, HZ - 180, bx + 240, HZ - 150, YEL, INK, 5, r=6)
    for q in (-210, 210):
        p.rect(bx + q - 14, HZ - 150, bx + q + 14, HZ + 10, NAVY)
    p.rect(bx - 150, HZ - 240, bx + 60, HZ - 180, PURPLE, INK, 4, r=8)
    p.ell(bx - 130, HZ - 236, bx + 10, HZ - 190, NAVY)
    p.line([(bx + 40, HZ - 230), (bx - 20, HZ - 205)], (220, 220, 230), 5)
    lx = X(230)                                                              # clipboard stand
    p.line([(lx, HZ + 10), (lx, HZ - 300)], NAVY, 8)
    p.rect(lx - 70, HZ - 420, lx + 70, HZ - 260, (252, 250, 244), INK, 4, r=6)
    for k in range(5):
        p.line([(lx - 50, HZ - 380 + k * 24), (lx + 50, HZ - 380 + k * 24)], LBLUE, 4)
    floor_tiles(p, (214, 222, 240), (240, 200, 220))
    p.rect(0, HZ - 6, W, HZ + 8, BLUE)
    vignette(p, 70)
    return finish(p)


STAFF_Y = 300 if LANDSCAPE else 340
STAFF_GAP = 44


def env_chart():
    p = Painter(W, HH, PAPER)
    p.vgrad(0, 0, W, HZ, (255, 214, 60), (255, 190, 60))
    for k in range(18):                                                      # pop-art sunburst
        a0, a1 = 2 * math.pi * k / 18, 2 * math.pi * (k + 0.5) / 18
        p.poly([(VX, 620), (VX + 2600 * math.cos(a0), 620 + 2600 * math.sin(a0)), (VX + 2600 * math.cos(a1), 620 + 2600 * math.sin(a1))],
               (255, 200, 40))
    halftone_bg(p, 0, 0, W, HZ, (255, 150, 120), step=34, rmax=8, fade="down")
    p.rect(0, STAFF_Y - 70, W, STAFF_Y + 4 * STAFF_GAP + 70, PAPER, None)     # the giant staff
    for k in range(5):
        y = STAFF_Y + k * STAFF_GAP
        p.line([(0, y), (W, y)], NAVY, 5)
    cx0 = VX - (430 if not LANDSCAPE else 760)
    p.ell(cx0 - 64, STAFF_Y - 40, cx0 + 16, STAFF_Y + 4 * STAFF_GAP + 40, None, NAVY, 7)   # simple clef-ish loop
    p.line([(cx0 - 10, STAFF_Y - 80), (cx0 - 10, STAFF_Y + 4 * STAFF_GAP + 90)], NAVY, 7)
    for sx in (X(-200) if LANDSCAPE else X(60), X(1280) if LANDSCAPE else X(1020)):   # speaker stacks
        for k in range(2):
            speaker(p, sx, HZ - 120 - k * 210, 1.0 - 0.1 * k)
    p.ell(VX - 420, HZ + 60, VX + 420, HZ + 260, (255, 240, 180))           # spotlight pool on the floor
    planks(p, (110, 70, 170), (90, 56, 146))
    p.ell(VX - 420, HZ + 40, VX + 420, HZ + 240, (160, 110, 210))
    p.rect(0, HZ - 6, W, HZ + 8, NAVY)
    vignette(p, 80)
    return finish(p)


def env_park():
    p = Painter(W, HH, PAPER)
    p.vgrad(0, 0, W, HZ, (120, 180, 240), (200, 226, 250))
    halftone_bg(p, 0, 0, W, 520, (255, 255, 255), step=30, rmax=5, fade="down")
    for k in range(-4, 6):                                                   # far hills
        cx = VX + k * 520
        p.ell(cx - 420, HZ - 200, cx + 420, HZ + 200, (130, 200, 170) if k % 2 else (110, 186, 156))
    for (wx, sc, c) in ((-500, 1.0, PINK), (40, 1.2, DPINK), (700, 0.9, PINK), (1120, 1.15, DPINK), (1600, 1.0, PINK)):
        cx = X(wx)                                                           # lollipop trees
        if -200 < cx < W + 200:
            p.rect(cx - 14 * sc, HZ - 260 * sc, cx + 14 * sc, HZ, NAVY)
            p.ell(cx - 130 * sc, HZ - 470 * sc, cx + 130 * sc, HZ - 230 * sc, c, INK, 4)
            p.ell(cx - 70 * sc, HZ - 430 * sc, cx + 10 * sc, HZ - 360 * sc, LPINK)
    bx = X(300)                                                              # bench
    p.rect(bx - 200, HZ - 150, bx + 200, HZ - 120, BLUE, INK, 4, r=6)
    p.rect(bx - 200, HZ - 230, bx + 200, HZ - 200, BLUE, INK, 4, r=6)
    p.rect(bx - 200, HZ - 190, bx + 200, HZ - 162, BLUE, INK, 4, r=6)
    for q in (-170, 170):
        p.rect(bx + q - 10, HZ - 120, bx + q + 10, HZ + 10, NAVY)
    tx = X(820)                                                              # little puzzle table
    p.ell(tx - 110, HZ - 140, tx + 110, HZ - 100, YEL, INK, 4)
    p.rect(tx - 10, HZ - 120, tx + 10, HZ + 10, NAVY)
    p.rect(tx - 50, HZ - 156, tx + 30, HZ - 126, PAPER, INK, 2)
    lx = X(560) if not LANDSCAPE else X(-80)                                 # lamp post
    p.rect(lx - 8, HZ - 520, lx + 8, HZ + 10, NAVY)
    p.ell(lx - 34, HZ - 580, lx + 34, HZ - 512, YEL, INK, 4)
    p.rect(0, HZ, W, HH, (120, 190, 150))                                    # grass + path in perspective
    p.poly([(VX - 120, HZ), (VX + 120, HZ), (VX + 700 * SPREAD ** 0.5, HH), (VX - 700 * SPREAD ** 0.5, HH)], (240, 214, 190))
    for k in range(60):
        rng = np.random.default_rng(k)
        x, y = rng.uniform(0, W), rng.uniform(HZ + 40, HH)
        if abs(x - VX) > 160 + (y - HZ) * 0.7 * SPREAD ** 0.5:
            p.line([(x, y), (x - 6, y - 18)], (80, 150, 110), 4)
            p.line([(x + 8, y), (x + 12, y - 16)], (80, 150, 110), 4)
    vignette(p, 60)
    return finish(p)


WD.ENV_BUILDERS.update(r_market=env_market, r_bedroom=env_bedroom, r_studio=env_studio, r_lab=env_lab, r_chart=env_chart,
                       r_park=env_park)
