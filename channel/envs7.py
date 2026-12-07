"""Episode 7 look: moody cinematic painted sets — layered fog, colored rim light, soft film grain.
Morning bedroom, dusk city street, glass office, shopping mall, meeting room, moonlit apartment, dim mirror bathroom,
violet fog void. Mid-tone values so the black-line stickman always reads. Vertical and 16:9."""
import math
import numpy as np
from PIL import Image
import world as WD
from world import Painter, FLOOR, LANDSCAPE, SPREAD, X0

W = 2800 if LANDSCAPE else 1080
HH = 1920
INK = (22, 22, 26)


def mix(a, b, u):
    return tuple(int(x + (y - x) * u) for x, y in zip(a, b))


def X(x):
    return 540 + (x - 540) * SPREAD - X0


def fog(p, y, col, alpha=90, n=5, seed=1):
    rng = np.random.default_rng(seed)
    for _ in range(int(n * W / 1080)):
        cx = rng.uniform(0, W)
        p.glow(cx, y + rng.uniform(-60, 60), rng.uniform(220, 420), rng.uniform(50, 90), col, alpha)


def grain(img, amt=6, seed=3):
    rng = np.random.default_rng(seed)
    a = np.asarray(img).astype(np.int16)
    n = rng.normal(0, amt, a.shape[:2])[..., None]
    return Image.fromarray(np.clip(a + n, 0, 255).astype(np.uint8))


def floor(p, c0, c1):
    p.vgrad(0, FLOOR, W, HH, c0, c1)
    p.line([(0, FLOOR), (W, FLOOR)], mix(c0, INK, 0.5), 4)


def env_morning():
    p = Painter(W, HH)
    p.vgrad(0, 0, W, FLOOR, (255, 222, 196), (236, 196, 176))
    wx = X(820)
    p.rect(wx - 170, 300, wx + 170, 760, (255, 240, 210), INK, 6, r=8)
    p.glow(wx, 520, 260, 300, (255, 248, 224), 200)
    p.line([(wx, 300), (wx, 760)], INK, 6)
    p.line([(wx - 170, 530), (wx + 170, 530)], INK, 6)
    for k in range(5):                                                      # sun beams on the wall
        p.poly([(wx - 170 + k * 70, 760), (wx - 120 + k * 70, 760), (wx - 520 + k * 70, FLOOR), (wx - 600 + k * 70, FLOOR)], (255, 232, 206))
    p.rect(X(140) - 110, 980, X(140) + 110, FLOOR, (196, 140, 110), INK, 5, r=8)      # dresser
    p.rect(X(140) - 40, 900, X(140) + 40, 980, (120, 170, 160), INK, 4, r=12)          # plant pot
    p.ell(X(140) - 70, 780, X(140) + 70, 920, (110, 170, 120), INK, 4)
    floor(p, (206, 150, 120), (176, 120, 96))
    return grain(p.done())


def env_street():
    p = Painter(W, HH)
    p.vgrad(0, 0, W, FLOOR, (64, 70, 128), (212, 132, 140))                     # dusk sky
    p.ell(X(820) - 70, 260, X(820) + 70, 400, (255, 226, 200))
    rng = np.random.default_rng(7)
    for layer, (col, hmin, hmax, wincol) in enumerate((((96, 92, 150), 360, 700, (150, 140, 200)), ((58, 56, 96), 240, 520, (255, 214, 140)))):
        x = -60
        while x < W:
            w = int(rng.integers(120, 240)); h = int(rng.integers(hmin, hmax))
            p.rect(x, FLOOR - h, x + w, FLOOR, col)
            if layer == 1:
                for wy in range(FLOOR - h + 30, FLOOR - 60, 56):
                    for wx2 in range(x + 18, x + w - 30, 40):
                        if rng.random() < 0.35:
                            p.rect(wx2, wy, wx2 + 20, wy + 28, wincol)
            x += w + int(rng.integers(6, 40))
    fog(p, FLOOR - 120, (240, 180, 190), 80, seed=2)
    for lx in range(200, W, 520):                                               # streetlights
        p.line([(lx, FLOOR), (lx, FLOOR - 360)], (40, 40, 56), 10)
        p.line([(lx, FLOOR - 360), (lx + 60, FLOOR - 380)], (40, 40, 56), 8)
        p.glow(lx + 60, FLOOR - 360, 90, 90, (255, 220, 150), 120)
    floor(p, (120, 104, 140), (80, 72, 104))
    return grain(p.done())


def env_office():
    p = Painter(W, HH)
    p.vgrad(0, 0, W, FLOOR, (196, 214, 230), (170, 192, 214))
    for x in range(0, W, 260):                                                   # glass panels + blinds shadows
        p.rect(x + 6, 160, x + 250, FLOOR - 40, (210, 226, 240), (130, 150, 176), 4)
        for y in range(200, FLOOR - 60, 46):
            p.line([(x + 10, y), (x + 246, y + 30)], (186, 204, 224), 8)
    p.rect(X(540) - 300, 1060, X(540) + 300, 1100, (90, 96, 120), INK, 5, r=6)      # desk
    for lx in (-270, 250):
        p.rect(X(540) + lx, 1100, X(540) + lx + 20, FLOOR, (70, 76, 96), INK, 3)
    floor(p, (150, 164, 186), (120, 132, 156))
    return grain(p.done())


def env_mall():
    p = Painter(W, HH)
    p.vgrad(0, 0, W, FLOOR, (250, 236, 214), (236, 214, 190))
    for lvl, y in enumerate((160, 520, 880)):                                     # three storefront levels
        p.rect(0, y + 300, W, y + 330, (200, 176, 150), INK, 4)
        x = 20
        rng = np.random.default_rng(lvl + 3)
        while x < W:
            w = int(rng.integers(180, 300))
            col = [(255, 196, 150), (180, 210, 240), (220, 200, 250), (250, 220, 150)][int(rng.integers(0, 4))]
            p.rect(x, y + 40, x + w, y + 300, col, INK, 4, r=6)
            p.rect(x + 20, y + 60, x + w - 20, y + 110, (255, 255, 255), INK, 3, r=4)
            x += w + 30
    for k in range(6):
        p.glow(rng.uniform(0, W), 120, 120, 60, (255, 250, 230), 150)
    floor(p, (230, 210, 186), (206, 182, 160))
    for x in range(0, W, 180):
        p.line([(x, FLOOR), (x - 160, HH)], (214, 192, 168), 3)
    return grain(p.done())


def env_meeting():
    p = Painter(W, HH)
    p.vgrad(0, 0, W, FLOOR, (214, 210, 204), (196, 190, 184))
    p.rect(X(540) - 320, 280, X(540) + 320, 640, (250, 250, 248), INK, 6, r=6)     # presentation screen
    for k in range(4):
        p.rect(X(540) - 240 + k * 120, 560 - 60 * (k + 1), X(540) - 170 + k * 120, 600, [(120, 150, 200), (200, 140, 120)][k % 2])
    p.rect(X(540) - 520, 1080, X(540) + 520, 1130, (110, 80, 60), INK, 5, r=10)     # long table
    floor(p, (150, 140, 132), (120, 112, 104))
    return grain(p.done())


def env_apartment():
    p = Painter(W, HH)
    p.vgrad(0, 0, W, FLOOR, (58, 68, 104), (84, 96, 136))
    wx = X(820)
    p.rect(wx - 160, 300, wx + 160, 740, (120, 140, 190), INK, 6, r=6)
    p.ell(wx - 40, 360, wx + 60, 460, (236, 240, 255))
    p.line([(wx, 300), (wx, 740)], INK, 6)
    p.glow(X(540), 980, 360 * (1.8 if LANDSCAPE else 1), 420, (150, 170, 220), 150)   # moonlight pool
    p.poly([(wx - 160, 740), (wx + 160, 740), (wx - 200, FLOOR), (wx - 620, FLOOR)], (104, 120, 166))
    p.rect(X(150) - 160, 1060, X(150) + 160, FLOOR, (70, 76, 110), INK, 5, r=20)      # sofa
    floor(p, (70, 78, 112), (44, 50, 78))
    return grain(p.done(), 8)


def env_bathroom():
    p = Painter(W, HH)
    p.vgrad(0, 0, W, FLOOR, (96, 116, 118), (130, 150, 150))
    for x in range(0, W, 90):
        for y in range(0, FLOOR, 90):
            p.rect(x + 3, y + 3, x + 87, y + 87, (110, 132, 134))
    p.rect(X(540) - 300, 1080, X(540) + 300, 1130, (210, 220, 220), INK, 5, r=12)   # sink counter
    p.glow(X(540), 380, 300, 160, (220, 236, 230), 110)
    floor(p, (90, 106, 108), (60, 72, 76))
    return grain(p.done(), 8)


def env_void():
    p = Painter(W, HH)
    p.vgrad(0, 0, W, HH, (90, 72, 140), (40, 30, 70))
    p.glow(X(540), 820, 420 * (1.8 if LANDSCAPE else 1), 560, (190, 160, 240), 120)
    fog(p, FLOOR - 40, (200, 180, 240), 70, seed=9)
    fog(p, 500, (170, 150, 230), 50, n=3, seed=4)
    p.line([(0, FLOOR), (W, FLOOR)], (150, 120, 210), 3)
    return grain(p.done())


WD.ENV_BUILDERS.update(m_morning=env_morning, m_street=env_street, m_office=env_office, m_mall=env_mall,
                       m_meeting=env_meeting, m_apartment=env_apartment, m_bathroom=env_bathroom, m_void=env_void)
