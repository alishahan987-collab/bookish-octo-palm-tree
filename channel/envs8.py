"""Episode 8 look: 'notebook doodle' — everything sketched in pencil on ruled school paper with highlighter fills
(yellow / pink / mint / blue). Exam hall, library, research desk, night study desk, debate stage, plain page."""
import math
import numpy as np
import world as WD
from world import Painter, FLOOR, LANDSCAPE, SPREAD, X0

W = 2800 if LANDSCAPE else 1080
HH = 1920
PAPER, RULE, MARGIN, PEN = (251, 249, 241), (190, 210, 236), (236, 140, 150), (86, 88, 100)
YEL, PINK, MINT, BLUE = (255, 238, 120), (255, 190, 210), (180, 236, 206), (190, 220, 255)


def X(x):
    return 540 + (x - 540) * SPREAD - X0


def paper(p, tint=PAPER):
    p.rect(0, 0, W, HH, tint)
    for y in range(120, HH, 64):
        p.line([(0, y), (W, y)], RULE, 3)
    p.line([(X(-200) if LANDSCAPE else 90, 0), (X(-200) if LANDSCAPE else 90, HH)], MARGIN, 4)
    rng = np.random.default_rng(1)                                  # three hole punches
    for y in (300, 960, 1620):
        x = (X(-280) if LANDSCAPE else 40)
        p.ell(x - 22, y - 22, x + 22, y + 22, (228, 224, 214))


def sk(p, pts, w=4, col=PEN, seed=0):
    """Pencil line: a slightly wobbly double stroke."""
    rng = np.random.default_rng(abs(int(seed)))
    for k in range(2):
        q = [(x + rng.uniform(-1.6, 1.6), y + rng.uniform(-1.6, 1.6)) for x, y in pts]
        p.line(q, col, w - k)


def box(p, x0, y0, x1, y1, fill=None, w=4, seed=0):
    if fill:
        p.rect(x0 + 6, y0 + 6, x1 - 4, y1 - 4, fill)
    sk(p, [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)], w, seed=seed)


def ground(p):
    sk(p, [(0, FLOOR), (W, FLOOR)], 6, seed=9)
    for x in range(0, W, 46):                                       # hatched floor
        sk(p, [(x, FLOOR + 8), (x - 40, FLOOR + 60)], 2, (150, 150, 160), seed=x)


def env_exam():
    p = Painter(W, HH)
    paper(p)
    box(p, X(540) - 300, 260, X(540) + 300, 600, (60, 64, 70), seed=1)    # board
    p.text(X(540), 430, "FINAL EXAM", WD.FONT_HAND, 70, (240, 240, 240))
    p.ell(X(900) - 60, 200, X(900) + 60, 320, YEL)
    sk(p, [(X(900), 260), (X(900), 220)], 4)
    sk(p, [(X(900), 260), (X(900) + 30, 270)], 4)
    for x in range(-600 if LANDSCAPE else 40, W, 330):                    # desk rows
        if LANDSCAPE or abs(x - 540) > 120:
            box(p, x, 1080, x + 240, 1120, YEL, seed=x)
            sk(p, [(x + 20, 1120), (x + 20, FLOOR)], 4, seed=x + 1)
            sk(p, [(x + 220, 1120), (x + 220, FLOOR)], 4, seed=x + 2)
    ground(p)
    return p.done()


def env_library():
    p = Painter(W, HH)
    paper(p)
    rng = np.random.default_rng(3)
    for x0 in range(-40, W, 360):
        box(p, x0, 360, x0 + 320, FLOOR, None, seed=x0)
        for sy in (560, 760, 960, 1160):
            sk(p, [(x0, sy), (x0 + 320, sy)], 4, seed=sy + x0)
            x = x0 + 14
            while x < x0 + 300:
                w = int(rng.integers(22, 40)); h = int(rng.integers(110, 180))
                box(p, x, sy - h, x + w, sy - 4, [YEL, PINK, MINT, BLUE][int(rng.integers(0, 4))], 3, seed=x)
                x += w + 6
    ground(p)
    return p.done()


def env_research():
    p = Painter(W, HH)
    paper(p)
    for k, (x, y, r) in enumerate(((X(160), 420, -6), (X(900), 380, 5))):   # pinned papers
        box(p, x - 150, y - 190, x + 150, y + 190, (255, 255, 255), seed=k)
        for j in range(6):
            sk(p, [(x - 110, y - 130 + j * 44), (x + 90 - 30 * (j % 2), y - 130 + j * 44)], 3, (150, 150, 160), seed=j)
        p.ell(x - 10, y - 200, x + 10, y - 180, PINK)
    box(p, X(540) - 360, 1060, X(540) + 360, 1100, YEL, seed=4)             # lab table
    for lx in (-330, 310):
        sk(p, [(X(540) + lx, 1100), (X(540) + lx, FLOOR)], 5, seed=lx)
    ground(p)
    return p.done()


def env_night():
    p = Painter(W, HH)
    paper(p, (236, 238, 246))
    p.glow(X(300), 900, 360, 320, (255, 244, 190), 140)
    box(p, X(760) - 160, 280, X(760) + 160, 620, (90, 100, 150), seed=2)    # night window
    p.ell(X(760) + 30, 330, X(760) + 110, 410, (250, 248, 220))
    for (sx, sy) in ((X(700), 360), (X(660), 520), (X(820), 560)):
        p.ell(sx - 4, sy - 4, sx + 4, sy + 4, (250, 248, 220))
    sk(p, [(X(300), 1040), (X(300), 760), (X(380), 700)], 6, seed=3)       # desk lamp
    p.poly([(X(350), 680), (X(450), 680), (X(420), 740), (X(380), 740)], YEL)
    box(p, X(540) - 340, 1040, X(540) + 340, 1080, PINK, seed=5)
    for k in range(4):                                                     # book piles
        box(p, X(80) - 90, 1040 - 46 * (k + 1), X(80) + 90 - 10 * k, 1040 - 46 * k, [BLUE, MINT, YEL, PINK][k], seed=k)
    ground(p)
    return p.done()


def env_debate():
    p = Painter(W, HH)
    paper(p)
    for k in range(9):                                                     # stage curtain scribbles
        x = X(540) + (k - 4) * 220
        sk(p, [(x, 140), (x + 40, 600), (x - 20, 1000)], 3, (200, 150, 170), seed=k)
    box(p, X(540) - 380, 180, X(540) + 380, 300, PINK, seed=7)
    p.text(X(540), 240, "THE BIG DEBATE", WD.FONT_HAND, 64, PEN)
    for s in (-1, 1):
        x = X(540) + s * 330
        box(p, x - 90, 1000, x + 90, FLOOR, BLUE if s < 0 else MINT, seed=s + 5)
    ground(p)
    return p.done()


def env_page():
    p = Painter(W, HH)
    paper(p)
    rng = np.random.default_rng(5)
    for _ in range(int(10 * W / 1080)):                                    # margin doodles
        x, y = rng.uniform(0, W), rng.uniform(150, 1150)
        k = int(rng.integers(0, 3))
        if k == 0:
            pts = [(x + 26 * math.cos(math.radians(-90 + 72 * i * 2)), y + 26 * math.sin(math.radians(-90 + 72 * i * 2))) for i in range(6)]
            sk(p, pts, 3, (200, 170, 90), seed=int(x))
        elif k == 1:
            sk(p, [(x - 30, y), (x, y - 22), (x + 30, y), (x, y + 22), (x - 30, y)], 3, (150, 170, 220), seed=int(y))
        else:
            sk(p, [(x - 34, y + 10), (x - 10, y - 14), (x + 10, y + 10), (x + 34, y - 14)], 3, (220, 150, 170), seed=int(x + y))
    p.glow(X(540), 860, 360 * (1.8 if LANDSCAPE else 1), 480, (255, 252, 236), 120)
    ground(p)
    return p.done()


WD.ENV_BUILDERS.update(nb_exam=env_exam, nb_library=env_library, nb_research=env_research, nb_night=env_night,
                       nb_debate=env_debate, nb_page=env_page)
