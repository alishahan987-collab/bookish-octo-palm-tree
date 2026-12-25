"""Episode 6 look: bold comic-poster sets in a strict palette — cream #F4F1EA, black #1A1A1A, orange #F37021,
gold #E9B44C, red #E63946 — with thick black horizon lines and halftone dots. Classroom, desert town street,
supermarket, theatre stage, research lab, mirror room. Vertical and 16:9."""
import math
import numpy as np
import world as WD
from world import Painter, FLOOR, LANDSCAPE, SPREAD, X0

W = 2800 if LANDSCAPE else 1080
HH = 1920
CREAM, BLACK, ORANGE, GOLD, RED = (244, 241, 234), (26, 26, 26), (243, 112, 33), (233, 180, 76), (230, 57, 70)


def mix(a, b, u):
    return tuple(int(x + (y - x) * u) for x, y in zip(a, b))


def X(x):
    return 540 + (x - 540) * SPREAD - X0


def halftone(p, x0, y0, x1, y1, col, step=26, rmax=7, fade="x"):
    for yy in range(int(y0), int(y1), step):
        for xx in range(int(x0), int(x1), step):
            u = (xx - x0) / max(1, x1 - x0) if fade == "x" else (yy - y0) / max(1, y1 - y0)
            r = rmax * (1 - u)
            if r > 1.2:
                p.ell(xx - r, yy - r, xx + r, yy + r, col)


def ground(p, c0, c1):
    p.vgrad(0, FLOOR, W, HH, c0, c1)
    p.line([(0, FLOOR), (W, FLOOR)], BLACK, 8)


def env_classroom():
    p = Painter(W, HH)
    p.vgrad(0, 0, W, FLOOR, CREAM, mix(CREAM, GOLD, 0.25))
    p.rect(0, 0, W, 90, BLACK)
    cx = X(540)
    p.rect(cx - 380, 300, cx + 380, 700, BLACK, GOLD, 12, r=10)                       # chalkboard
    for k, y in enumerate((380, 450, 520)):
        p.line([(cx - 320, y), (cx - 60 + 60 * k, y)], mix(BLACK, CREAM, 0.5), 6)
    p.ell(cx + 220, 400, cx + 300, 480, None, mix(BLACK, CREAM, 0.5), 6)
    for wx in (X(-420), X(1500), X(-900), X(1980)):                                   # red-framed windows
        p.rect(wx - 150, 300, wx + 150, 720, mix(CREAM, GOLD, 0.45), RED, 12, r=6)
        p.line([(wx, 300), (wx, 720)], RED, 10)
    p.ell(X(900) - 50, 150, X(900) + 50, 250, CREAM, BLACK, 8)                         # clock
    p.line([(X(900), 200), (X(900), 160)], BLACK, 6)
    p.line([(X(900), 200), (X(900) + 30, 210)], BLACK, 6)
    halftone(p, 0, 120, 360, 520, mix(GOLD, CREAM, 0.2))
    ground(p, mix(GOLD, ORANGE, 0.3), mix(ORANGE, BLACK, 0.25))
    for x in range(0, W, 140):
        p.line([(x, FLOOR), (x - 120, HH)], mix(ORANGE, BLACK, 0.35), 3)
    return p.done()


def env_desert():
    p = Painter(W, HH)
    p.vgrad(0, 0, W, FLOOR, CREAM, mix(CREAM, GOLD, 0.55))
    p.ell(X(760) - 160, 260, X(760) + 160, 580, GOLD)                                   # sun
    for i in range(6):
        p.line([(X(760) - 230, 330 + i * 46), (X(760) + 230, 330 + i * 46)], mix(CREAM, GOLD, 0.55), 10)
    x = -100
    rng = np.random.default_rng(6)
    while x < W:                                                                        # red mesas
        w = int(rng.integers(260, 520)); h = int(rng.integers(160, 320))
        p.poly([(x, FLOOR - 160), (x + 60, FLOOR - 160 - h), (x + w - 60, FLOOR - 160 - h), (x + w, FLOOR - 160)], mix(RED, ORANGE, 0.3))
        x += w + int(rng.integers(80, 240))
    x = -60
    while x < W:                                                                        # adobe town
        w = int(rng.integers(200, 320)); h = int(rng.integers(200, 330))
        col = [ORANGE, GOLD, mix(ORANGE, CREAM, 0.4)][int(rng.integers(0, 3))]
        p.rect(x, FLOOR - h, x + w, FLOOR, col, BLACK, 6)
        p.rect(x + w / 2 - 34, FLOOR - 120, x + w / 2 + 34, FLOOR, BLACK)
        for k in range(3):
            p.ell(x + 24 + k * 50, FLOOR - h - 10, x + 40 + k * 50, FLOOR - h + 6, BLACK)
        x += w + int(rng.integers(140, 260))
    for cxx in range(160, W, 620):                                                      # cacti
        p.rect(cxx - 18, FLOOR - 230, cxx + 18, FLOOR, BLACK, r=18)
        p.rect(cxx - 70, FLOOR - 170, cxx - 40, FLOOR - 90, BLACK, r=14)
        p.rect(cxx - 70, FLOOR - 110, cxx, FLOOR - 86, BLACK)
        p.rect(cxx + 40, FLOOR - 200, cxx + 70, FLOOR - 120, BLACK, r=14)
    ground(p, mix(GOLD, CREAM, 0.3), mix(GOLD, ORANGE, 0.5))
    for x in range(0, W, 220):
        p.rect(x, 1760, x + 120, 1776, CREAM)
    return p.done()


def env_market():
    p = Painter(W, HH)
    p.vgrad(0, 0, W, FLOOR, CREAM, mix(CREAM, ORANGE, 0.12))
    p.rect(0, 0, W, 140, RED)
    for x in range(0, W, 120):
        p.rect(x, 140, x + 60, 190, CREAM)
    rng = np.random.default_rng(4)
    for x0 in range(-40, W, 480):                                                        # shelves
        p.rect(x0, 380, x0 + 420, FLOOR, mix(CREAM, GOLD, 0.25), BLACK, 6)
        for sy in (520, 720, 920, 1120):
            p.line([(x0, sy), (x0 + 420, sy)], BLACK, 8)
            x = x0 + 16
            while x < x0 + 400:
                w = int(rng.integers(40, 70)); h = int(rng.integers(80, 150))
                p.rect(x, sy - h, x + w, sy - 4, [ORANGE, GOLD, RED, CREAM][int(rng.integers(0, 4))], BLACK, 4, r=4)
                x += w + 6
    ground(p, mix(CREAM, GOLD, 0.3), mix(GOLD, ORANGE, 0.3))
    for x in range(0, W, 160):
        p.rect(x, FLOOR, x + 80, HH, mix(CREAM, GOLD, 0.15))
    return p.done()


def env_stage():
    p = Painter(W, HH)
    p.vgrad(0, 0, W, FLOOR, BLACK, mix(BLACK, RED, 0.25))
    for s in (-1, 1):                                                                    # red curtains
        for k in range(7):
            x = (X(540) + s * (560 + k * 90))
            p.rect(x - 45, 0, x + 45, FLOOR, RED if k % 2 else mix(RED, BLACK, 0.25))
    p.rect(0, 0, W, 120, mix(RED, BLACK, 0.2))
    for x in range(0, W, 80):
        p.ell(x + 20, 128, x + 60, 168, GOLD)
    p.glow(X(540), 1000, 380 * (1.6 if LANDSCAPE else 1), 520, mix(GOLD, CREAM, 0.5), 120)
    ground(p, mix(GOLD, BLACK, 0.2), mix(GOLD, BLACK, 0.55))
    halftone(p, 0, FLOOR + 20, W, HH, mix(GOLD, BLACK, 0.35), step=30, rmax=6, fade="y")
    return p.done()


def env_lab():
    p = Painter(W, HH)
    p.vgrad(0, 0, W, FLOOR, CREAM, mix(CREAM, GOLD, 0.2))
    for x in range(0, W, 60):
        p.line([(x, 0), (x, FLOOR)], mix(CREAM, BLACK, 0.08), 2)
    for y in range(0, FLOOR, 60):
        p.line([(0, y), (W, y)], mix(CREAM, BLACK, 0.08), 2)
    p.rect(0, 980, W, 1060, ORANGE, BLACK, 6)                                            # bench
    for bx in range(80, W, 260):                                                         # beakers
        p.poly([(bx, 980), (bx + 20, 860), (bx + 20, 800), (bx + 60, 800), (bx + 60, 860), (bx + 80, 980)], CREAM, BLACK, 6)
        p.poly([(bx + 8, 980), (bx + 16, 920), (bx + 64, 920), (bx + 72, 980)], [GOLD, RED][bx // 260 % 2])
    p.rect(X(540) - 280, 260, X(540) + 280, 640, BLACK, GOLD, 10, r=8)                    # research screen
    for k in range(5):
        h = 60 + 50 * ((k * 3) % 5)
        p.rect(X(540) - 220 + k * 92, 600 - h, X(540) - 160 + k * 92, 600, [ORANGE, GOLD, RED][k % 3])
    ground(p, mix(CREAM, BLACK, 0.15), mix(CREAM, BLACK, 0.3))
    return p.done()


def env_room():
    p = Painter(W, HH)
    p.vgrad(0, 0, W, FLOOR, mix(CREAM, ORANGE, 0.15), mix(CREAM, ORANGE, 0.3))
    for x in range(0, W, 110):
        p.rect(x, 0, x + 40, FLOOR, mix(CREAM, ORANGE, 0.22))
    p.rect(X(-200) - 60, 760, X(-200) + 60, FLOOR, BLACK, r=6)                            # lamp
    p.poly([(X(-200) - 110, 760), (X(-200) + 110, 760), (X(-200) + 70, 640), (X(-200) - 70, 640)], GOLD, BLACK, 6)
    p.glow(X(540), 860, 380 * (1.8 if LANDSCAPE else 1), 520, CREAM, 150)
    halftone(p, W - 420, 100, W, 600, mix(ORANGE, CREAM, 0.3), fade="x")
    ground(p, mix(RED, BLACK, 0.1), mix(RED, BLACK, 0.4))
    p.ell(X(540) - 380, FLOOR - 10, X(540) + 380, FLOOR + 90, GOLD, BLACK, 5)              # rug
    return p.done()


def env_cream():
    p = Painter(W, HH)
    p.vgrad(0, 0, W, FLOOR, CREAM, mix(CREAM, GOLD, 0.15))
    halftone(p, 0, 80, 520, 760, mix(GOLD, CREAM, 0.25))
    p.ell(X(540) - 420, FLOOR - 40, X(540) + 420, FLOOR + 60, ORANGE, BLACK, 6)
    ground(p, mix(CREAM, GOLD, 0.35), mix(GOLD, ORANGE, 0.35))
    return p.done()


WD.ENV_BUILDERS.update(sp_classroom=env_classroom, sp_desert=env_desert, sp_market=env_market, sp_stage=env_stage,
                       sp_lab=env_lab, sp_room=env_room, sp_cream=env_cream)
