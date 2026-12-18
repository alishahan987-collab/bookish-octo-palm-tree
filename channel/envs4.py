"""Episode 4 look: pastel 'studio' sets (a different color per scene, soft shapes, confetti, round stage)
and a navy 'blueprint' lab for the science. Works in vertical and 16:9 (wide painting)."""
import math
import numpy as np
import world as WD
from world import Painter, FLOOR, LANDSCAPE, SPREAD, X0

W = 2800 if LANDSCAPE else 1080
HH = 1920
INK = (22, 22, 26)


def X(x):
    return 540 + (x - 540) * SPREAD - X0


def _mix(a, b, u):
    return tuple(int(x + (y - x) * u) for x, y in zip(a, b))


def studio(top, bot, accent, seed):
    def build():
        p = Painter(W, HH)
        p.vgrad(0, 0, W, FLOOR, top, bot)
        rng = np.random.default_rng(seed)
        light, deep = _mix(top, (255, 255, 255), 0.45), _mix(bot, accent, 0.35)
        for _ in range(int(5 * W / 1080)):                       # big soft blobs
            x, y, r = rng.uniform(0, W), rng.uniform(80, 1100), rng.uniform(120, 260)
            p.ell(x - r, y - r, x + r, y + r, light)
        p.glow(X(540), 820, 430 * (2.0 if LANDSCAPE else 1), 500, (255, 255, 255), 90)
        for _ in range(int(26 * W / 1080)):                      # confetti: rings, dots, squiggles, triangles
            x, y = rng.uniform(0, W), rng.uniform(40, 1180)
            k = int(rng.integers(0, 4))
            c = [accent, deep, (255, 255, 255)][int(rng.integers(0, 3))]
            s = rng.uniform(10, 22)
            if k == 0:
                p.ell(x - s, y - s, x + s, y + s, None, c, 5)
            elif k == 1:
                p.ell(x - s / 2, y - s / 2, x + s / 2, y + s / 2, c)
            elif k == 2:
                p.line([(x - 2 * s + i * s, y + (6 if i % 2 else -6)) for i in range(5)], c, 5)
            else:
                a = rng.uniform(0, 6.28)
                p.poly([(x + s * math.cos(a + q), y + s * math.sin(a + q)) for q in (0, 2.1, 4.2)], c)
        p.vgrad(0, FLOOR, W, HH, _mix(bot, accent, 0.25), _mix(bot, accent, 0.5))
        p.ell(X(540) - 420, FLOOR - 50, X(540) + 420, FLOOR + 70, _mix(bot, accent, 0.55), INK, 4)   # round stage
        p.ell(X(540) - 400, FLOOR - 44, X(540) + 400, FLOOR + 52, _mix(top, (255, 255, 255), 0.35))
        return p.done()
    return build


def env_blueprint():
    p = Painter(W, HH)
    p.vgrad(0, 0, W, HH, (18, 40, 84), (28, 62, 120))
    for x in range(0, W, 40):
        p.line([(x, 0), (x, HH)], (40, 72, 132) if x % 200 else (60, 98, 166), 2)
    for y in range(0, HH, 40):
        p.line([(0, y), (W, y)], (40, 72, 132) if y % 200 else (60, 98, 166), 2)
    p.glow(X(540), 860, 460 * (2.0 if LANDSCAPE else 1), 600, (90, 150, 230), 70)
    rng = np.random.default_rng(2)
    for _ in range(int(8 * W / 1080)):                           # measurement marks
        x, y = rng.uniform(40, W - 200), rng.uniform(60, 1800)
        p.line([(x, y), (x + 140, y)], (150, 190, 240), 3)
        for k in (0, 140):
            p.line([(x + k, y - 12), (x + k, y + 12)], (150, 190, 240), 3)
    return p.done()


WD.ENV_BUILDERS.update(
    studio_coral=studio((255, 214, 204), (255, 186, 172), (236, 96, 96), 1),
    studio_mint=studio((206, 244, 228), (170, 228, 204), (46, 170, 130), 2),
    studio_sky=studio((210, 232, 255), (178, 210, 250), (64, 128, 232), 3),
    studio_lemon=studio((255, 244, 196), (255, 226, 150), (238, 160, 40), 4),
    studio_peach=studio((255, 226, 206), (255, 200, 176), (236, 120, 80), 5),
    studio_lilac=studio((236, 222, 255), (214, 196, 250), (138, 96, 226), 6),
    studio_teal=studio((204, 240, 244), (164, 222, 230), (30, 150, 170), 7),
    blueprint=env_blueprint)
