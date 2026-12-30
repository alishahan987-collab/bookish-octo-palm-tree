"""Episode 9 look: '8-bit game world'. Chunky pixel blocks, banded skies (no smooth gradients), a pixel font.
Mock test = cozy PRACTICE MODE bedroom; real exam = BOSS LEVEL arena. Also a memory vault, an underwater level,
a power-up hills level and a victory sunset. The stickman is drawn on top unchanged."""
import os
import numpy as np
import world as WD
from world import Painter, FLOOR, LANDSCAPE, SPREAD, X0

W = 2800 if LANDSCAPE else 1080
HH = 1920
G = 24                                            # pixel grid size
PIX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts", "PressStart2P.woff")


def X(x):
    return 540 + (x - 540) * SPREAD - X0


def bands(p, cols, y0=0, y1=FLOOR):
    """Stepped 'pixel' sky: flat colour bands instead of a smooth gradient."""
    n = len(cols)
    h = (y1 - y0) / n
    for i, c in enumerate(cols):
        p.rect(0, int(y0 + i * h), W, int(y0 + (i + 1) * h) + 1, c)


def blk(p, x, y, w, h, col, hi=None, lo=None):
    """A pixel block with a 1-cell highlight (top/left) and shadow (bottom/right)."""
    p.rect(x, y, x + w, y + h, col)
    if hi:
        p.rect(x, y, x + w, y + G // 3, hi)
        p.rect(x, y, x + G // 3, y + h, hi)
    if lo:
        p.rect(x, y + h - G // 3, x + w, y + h, lo)
        p.rect(x + w - G // 3, y, x + w, y + h, lo)


def tiles(p, top, mid, line):
    """Blocky ground tiles from FLOOR down."""
    p.rect(0, FLOOR, W, HH, mid)
    p.rect(0, FLOOR, W, FLOOR + G, top)
    for y in range(FLOOR + G, HH, 2 * G):
        off = 0 if (y // (2 * G)) % 2 else G * 2
        for x in range(-off, W, 4 * G):
            p.rect(x, y, x + 4 * G, y + 4, line)
            p.rect(x, y, x + 4, y + 2 * G, line)


def stars(p, n, col, seed, y1=900):
    rng = np.random.default_rng(seed)
    for _ in range(n):
        x, y = int(rng.uniform(0, W)) // G * G, int(rng.uniform(60, y1)) // G * G
        s = G // 3 if rng.random() < 0.7 else G // 2
        p.rect(x, y, x + s, y + s, col)


def cloud(p, x, y, s=1.0, col=(255, 255, 255)):
    for dx, dy, w, h in ((0, 2, 8, 2), (1, 1, 3, 1), (4, 0, 3, 2), (-1, 3, 10, 1)):
        p.rect(x + dx * G * s, y + dy * G * s, x + (dx + w) * G * s, y + (dy + h) * G * s, col)


def banner(p, x, y, text, bg, fg, size=46):
    w = len(text) * size + 70
    blk(p, x - w / 2, y - size, w, size * 2, bg, tuple(min(255, c + 40) for c in bg), tuple(max(0, c - 50) for c in bg))
    p.text(x, y + 4, text, PIX, size, fg)


def env_home():                                   # PRACTICE MODE: cozy pixel bedroom
    p = Painter(W, HH)
    bands(p, [(120, 96, 160), (132, 106, 172), (144, 116, 184), (156, 126, 196)])
    for x in range(0, W, 4 * G):                  # wallpaper dots
        for y in range(4 * G, FLOOR - 200, 4 * G):
            p.rect(x + G, y, x + G + 8, y + 8, (170, 140, 206))
    wx = X(820)
    blk(p, wx - 150, 300, 300, 260, (110, 190, 255), (180, 225, 255), (60, 120, 200))    # window, day sky
    p.rect(wx - 6, 300, wx + 6, 560, (90, 70, 120))
    p.rect(wx - 150, 424, wx + 150, 436, (90, 70, 120))
    cloud(p, wx - 120, 340, 0.6)
    blk(p, X(160) - 140, 1060, 300, 240, (220, 120, 120), (250, 160, 160), (170, 80, 90))  # bed
    blk(p, X(160) - 140, 1010, 110, 70, (250, 250, 250), None, (200, 200, 210))
    blk(p, X(900) - 150, 1080, 300, 36, (190, 130, 80), (220, 160, 110), (140, 90, 50))     # desk
    for lx in (-130, 120):
        p.rect(X(900) + lx, 1116, X(900) + lx + G, FLOOR, (140, 90, 50))
    blk(p, X(900) - 20, 1020, 90, 60, (250, 220, 120), None, (200, 170, 80))               # snack box
    banner(p, X(540), 160, "PRACTICE MODE", (60, 170, 110), (255, 255, 255))
    tiles(p, (200, 150, 100), (170, 120, 80), (140, 95, 60))
    return p.done()


def env_arena():                                  # BOSS LEVEL: red/purple castle arena
    p = Painter(W, HH)
    bands(p, [(40, 14, 40), (60, 18, 52), (84, 22, 60), (110, 28, 62), (140, 34, 58)])
    stars(p, int(30 * W / 1080), (255, 120, 140), 4, 700)
    for x in range(0, W, 3 * G * 2):              # castle battlements
        p.rect(x, 640, x + 3 * G, 700, (30, 10, 30))
    p.rect(0, 700, W, FLOOR, (30, 10, 30))
    for y in range(720, FLOOR, 2 * G):            # bricks
        off = 0 if (y // (2 * G)) % 2 else 2 * G
        for x in range(-off, W, 4 * G):
            p.rect(x + 3, y + 3, x + 4 * G - 3, y + 2 * G - 3, (52, 18, 46))
    for tx in (X(120), X(960)):                   # torches
        p.rect(tx - 8, 800, tx + 8, 900, (120, 80, 60))
        p.rect(tx - 20, 760, tx + 20, 800, (255, 150, 40))
        p.rect(tx - 10, 730, tx + 10, 760, (255, 230, 90))
        p.glow(tx, 780, 120, 120, (255, 120, 40), 70)
    banner(p, X(540), 160, "BOSS LEVEL", (190, 30, 50), (255, 240, 120))
    tiles(p, (120, 40, 60), (70, 20, 40), (40, 10, 26))
    return p.done()


def env_vault():                                  # MEMORY VAULT: inside the brain, rows of memory blocks
    p = Painter(W, HH)
    bands(p, [(18, 20, 46), (24, 26, 60), (30, 32, 74), (36, 38, 88)])
    rng = np.random.default_rng(7)
    for x in range(-G, W, 5 * G):
        for y in range(5 * G, FLOOR - 4 * G, 5 * G):
            on = rng.random() < 0.3
            c = [(120, 220, 255), (255, 140, 220), (140, 255, 170), (255, 220, 110)][int(rng.integers(0, 4))]
            blk(p, x, y, 4 * G, 4 * G, c if on else (44, 48, 92), None, (30, 32, 70))
            if on:
                p.rect(x + G, y + G, x + 3 * G, y + 3 * G, tuple(min(255, v + 40) for v in c))
    p.glow(X(540), 900, 420 * (1.8 if LANDSCAPE else 1), 400, (20, 20, 40), 160)
    banner(p, X(540), 160, "MEMORY VAULT", (60, 70, 160), (140, 230, 255))
    tiles(p, (70, 76, 140), (40, 44, 90), (26, 28, 60))
    return p.done()


def env_sea():                                    # UNDERWATER LEVEL
    p = Painter(W, HH)
    bands(p, [(40, 170, 200), (34, 150, 186), (28, 128, 170), (22, 106, 150), (18, 86, 130)])
    rng = np.random.default_rng(11)
    for x in range(0, W, 3 * G):                  # light rays (pixel stripes)
        if rng.random() < 0.25:
            p.rect(x, 0, x + G, 700, (70, 196, 220))
    for _ in range(int(24 * W / 1080)):           # bubbles
        x, y = int(rng.uniform(0, W)) // G * G, int(rng.uniform(200, 1150)) // G * G
        s = G if rng.random() < 0.6 else G // 2
        p.rect(x, y, x + s, y + s, (190, 240, 250))
        p.rect(x + 4, y + 4, x + 10, y + 10, (255, 255, 255))
    for x in range(G, W, 7 * G):                  # seaweed
        h = int(rng.integers(6, 14))
        for k in range(h):
            dx = G if (k // 2) % 2 else 0
            p.rect(x + dx, FLOOR - (k + 1) * G, x + dx + G, FLOOR - k * G, (40, 170, 90))
    banner(p, X(540), 160, "UNDERWATER", (20, 90, 140), (200, 250, 255))
    tiles(p, (236, 210, 140), (214, 184, 116), (190, 160, 96))
    return p.done()


def env_hills():                                  # POWER-UP LEVEL: bright sky, hills, floating gem blocks
    p = Painter(W, HH)
    bands(p, [(96, 170, 255), (110, 182, 255), (128, 194, 255), (146, 206, 255)])
    for cx, cy, s in ((X(140), 260, 1.0), (X(760), 380, 0.8), (X(1300), 240, 1.0), (X(-300), 360, 0.9)):
        cloud(p, cx, cy, s)
    rng = np.random.default_rng(3)
    for x0 in range(-4 * G, W, 16 * G):           # stepped pixel hills
        h = int(rng.integers(8, 14))
        for k in range(h):
            p.rect(x0 + k * G, FLOOR - (k + 1) * G * 1.5, x0 + (2 * h - k) * G, FLOOR - k * G * 1.5, (90, 200, 110))
    for gx, gy in ((X(200), 760), (X(880), 700), (X(1400), 780), (X(-400), 740)):   # gem blocks
        blk(p, gx - 2 * G, gy - 2 * G, 4 * G, 4 * G, (170, 110, 255), (210, 170, 255), (110, 60, 190))
        p.poly([(gx, gy - G), (gx + G, gy), (gx, gy + G), (gx - G, gy)], (255, 240, 140))
    banner(p, X(540), 160, "POWER-UP", (240, 150, 40), (255, 255, 255))
    tiles(p, (100, 200, 90), (170, 110, 60), (140, 86, 44))
    return p.done()


def env_sunset():                                 # VICTORY: banded sunset
    p = Painter(W, HH)
    bands(p, [(60, 40, 110), (120, 60, 140), (200, 90, 130), (250, 140, 100), (255, 190, 110)])
    stars(p, int(16 * W / 1080), (255, 230, 200), 2, 360)
    sx = X(540)
    for k, r in enumerate((9, 8, 7, 5, 3)):       # stepped pixel sun
        y = 760 - k * G
        p.rect(sx - r * G, y, sx + r * G, y + G, (255, 220, 120))
    for x0 in range(-6 * G, W, 18 * G):           # silhouette hills
        for k in range(9):
            p.rect(x0 + k * G, FLOOR - (k + 1) * G, x0 + (18 - k) * G, FLOOR - k * G, (70, 40, 90))
    banner(p, X(540), 160, "LEVEL CLEAR", (250, 190, 60), (90, 40, 110))
    tiles(p, (110, 70, 120), (70, 44, 90), (50, 30, 70))
    return p.done()


WD.ENV_BUILDERS.update(px_home=env_home, px_arena=env_arena, px_vault=env_vault, px_sea=env_sea, px_hills=env_hills,
                       px_sunset=env_sunset)
