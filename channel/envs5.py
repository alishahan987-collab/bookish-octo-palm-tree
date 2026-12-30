"""Episode 5 look: 'app world' — the stickman lives inside a social feed. Light UI sets (feed, endless feed, dopamine
lab, habit loop, study room, sunrise) plus a red-and-gold casino with a spotlight. Vertical and 16:9."""
import math
import numpy as np
import world as WD
from world import Painter, FLOOR, LANDSCAPE, SPREAD, X0

W = 2800 if LANDSCAPE else 1080
HH = 1920
INK = (22, 22, 26)


def X(x):
    return 540 + (x - 540) * SPREAD - X0


def floor(p, c0, c1, line):
    p.vgrad(0, FLOOR, W, HH, c0, c1)
    p.line([(0, FLOOR), (W, FLOOR)], line, 4)


def feed_cards(p, seed, top, bot, card, fill, accent, faint=1.0):
    rng = np.random.default_rng(seed)
    cw = 300
    for col, x in enumerate(range(-120, W + 200, cw + 40)):
        y = top - int(rng.integers(0, 260))
        while y < bot:
            h = int(rng.integers(220, 380))
            p.rect(x + 8, y + 10, x + cw + 8, y + h + 10, _mix(fill, (0, 0, 0), 0.06), r=26)
            p.rect(x, y, x + cw, y + h, card, r=26)
            p.ell(x + 22, y + 22, x + 66, y + 66, accent if (col + y) % 3 else _mix(accent, (255, 255, 255), 0.4))
            p.rect(x + 80, y + 32, x + 220, y + 44, _mix(card, (0, 0, 0), 0.12), r=6)
            p.rect(x + 22, y + 86, x + cw - 22, y + h - 70, _mix(card, accent, 0.18 * faint), r=16)
            for k, xx in enumerate((x + 26, x + 76, x + 126)):
                p.ell(xx, y + h - 52, xx + 26, y + h - 26, _mix(card, (0, 0, 0), 0.16))
            y += h + 40


def vignette(img, strength=0.55, col=(14, 10, 24)):
    """Thriller mood: darken the edges, keep the stage bright."""
    from PIL import Image as _I, ImageDraw as _D, ImageFilter as _F
    w, h = img.size
    m = _I.new("L", (w // 16, h // 16), int(255 * strength))
    sw, sh = w // 16, h // 16
    _D.Draw(m).ellipse([-sw * 0.12, sh * 0.04, sw * 1.12, sh * 0.86], fill=0)
    m = m.filter(_F.GaussianBlur(max(sw, sh) / 12)).resize((w, h), _I.BILINEAR)
    out = img.convert("RGB")
    out.paste(_I.new("RGB", (w, h), col), (0, 0), m)
    return out


def _mix(a, b, u):
    return tuple(int(x + (y - x) * u) for x, y in zip(a, b))


def env_feed():
    p = Painter(W, HH)
    p.vgrad(0, 0, W, FLOOR, (236, 240, 250), (222, 228, 244))
    feed_cards(p, 3, 60, FLOOR - 60, (250, 251, 255), (222, 228, 244), (120, 150, 240))
    p.glow(X(540), 860, 380 * (2 if LANDSCAPE else 1), 520, (246, 248, 255), 200)
    floor(p, (210, 216, 236), (196, 204, 228), (170, 180, 214))
    return p.done()


def env_endless():
    p = Painter(W, HH)
    p.vgrad(0, 0, W, FLOOR, (214, 222, 240), (232, 236, 248))
    cx = X(540)
    for k in range(14):                                   # a feed column vanishing upward forever
        y1 = FLOOR - 40 - k * 120 * (0.93 ** k)
        h = 110 * (0.93 ** k)
        w = 420 * (0.95 ** k)
        col = _mix((255, 255, 255), (214, 222, 240), min(1.0, k / 13))
        p.rect(cx - w / 2, y1 - h, cx + w / 2, y1 - 8, col, r=18)
        p.ell(cx - w / 2 + 14, y1 - h + 14, cx - w / 2 + 14 + h * 0.3, y1 - h + 14 + h * 0.3, _mix((120, 150, 240), (214, 222, 240), k / 13))
    for x in range(-80, W, 360):                          # side columns
        if abs(x - cx) < 400:
            continue
        for k in range(9):
            y1 = FLOOR - 60 - k * 140
            p.rect(x, y1 - 120, x + 260, y1, _mix((248, 250, 255), (214, 222, 240), k / 9), r=20)
    floor(p, (200, 208, 230), (186, 196, 222), (160, 170, 206))
    return p.done()


def env_lab():
    p = Painter(W, HH)
    p.vgrad(0, 0, W, FLOOR, (244, 238, 255), (230, 220, 252))
    rng = np.random.default_rng(5)
    for _ in range(int(16 * W / 1080)):                   # faint molecule hexagons
        cx, cy, r = rng.uniform(0, W), rng.uniform(80, 1150), rng.uniform(40, 80)
        pts = [(cx + r * math.cos(math.radians(60 * k + 30)), cy + r * math.sin(math.radians(60 * k + 30))) for k in range(7)]
        p.line(pts, (214, 196, 246), 5)
        p.line([pts[0], (pts[0][0] + r * 0.9, pts[0][1] - r * 0.5)], (214, 196, 246), 5)
    p.glow(X(540), 860, 400 * (2 if LANDSCAPE else 1), 520, (252, 250, 255), 200)
    floor(p, (214, 200, 246), (198, 182, 238), (176, 156, 226))
    return p.done()


def env_casino():
    p = Painter(W, HH)
    p.vgrad(0, 0, W, FLOOR, (110, 18, 34), (150, 30, 44))
    for x in range(0, W, 120):                            # curtain folds
        p.rect(x, 0, x + 50, FLOOR, (126, 22, 38))
    p.glow(X(540), 820, 420 * (1.8 if LANDSCAPE else 1), 600, (255, 220, 170), 210)
    p.glow(X(540), 820, 260 * (1.6 if LANDSCAPE else 1), 420, (255, 240, 210), 200)
    for x in range(30, W, 70):                            # marquee bulbs
        for y in (40, 100):
            p.ell(x - 12, y - 12, x + 12, y + 12, (255, 214, 90), (180, 120, 30), 3)
    floor(p, (120, 20, 36), (80, 12, 26), (220, 170, 70))
    for x in range(0, W, 90):
        p.ell(x + 30, FLOOR + 60, x + 60, FLOOR + 90, (150, 30, 50))
    return p.done()


def env_study():
    p = Painter(W, HH)
    p.vgrad(0, 0, W, FLOOR, (252, 240, 220), (244, 224, 196))
    bx = X(120)                                           # bookshelf
    p.rect(bx - 150, 520, bx + 150, FLOOR, (176, 120, 80), INK, 5, r=6)
    rng = np.random.default_rng(2)
    for sy in (560, 760, 960, 1160):
        x = bx - 130
        while x < bx + 120:
            w = int(rng.integers(22, 40))
            p.rect(x, sy, x + w, sy + 150, [(70, 120, 200), (220, 90, 80), (90, 170, 120), (240, 190, 70)][int(rng.integers(0, 4))], INK, 3)
            x += w + 4
        p.line([(bx - 150, sy + 158), (bx + 150, sy + 158)], INK, 5)
    wx = X(900)                                           # window
    p.rect(wx - 150, 360, wx + 150, 760, (190, 222, 250), INK, 5, r=6)
    p.line([(wx, 360), (wx, 760)], INK, 5)
    p.line([(wx - 150, 560), (wx + 150, 560)], INK, 5)
    p.glow(X(540), 880, 360 * (2 if LANDSCAPE else 1), 500, (255, 248, 230), 180)
    floor(p, (206, 160, 118), (184, 138, 100), (150, 108, 76))
    return p.done()


def env_loop():
    p = Painter(W, HH)
    p.vgrad(0, 0, W, FLOOR, (226, 248, 240), (206, 240, 228))
    for k, (cx, cy, r) in enumerate(((X(180), 380, 220), (X(920), 640, 260), (X(-400), 800, 240), (X(1500), 300, 220))):
        pts = [(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in range(20, 330, 6)]
        p.line(pts, (176, 226, 210), 18)
        a = math.radians(330)
        tip = (cx + r * math.cos(a), cy + r * math.sin(a))
        p.poly([(tip[0] - 34, tip[1] - 30), (tip[0] + 40, tip[1] - 4), (tip[0] - 10, tip[1] + 44)], (176, 226, 210))
    p.glow(X(540), 860, 380 * (2 if LANDSCAPE else 1), 520, (246, 255, 252), 200)
    floor(p, (180, 228, 210), (160, 214, 194), (130, 196, 172))
    return p.done()


def env_fresh():
    p = Painter(W, HH)
    p.vgrad(0, 0, W, FLOOR, (214, 236, 255), (236, 246, 255))
    rng = np.random.default_rng(8)
    for _ in range(int(14 * W / 1080)):                   # faint check marks and lightning-free sky
        x, y = rng.uniform(0, W), rng.uniform(80, 1150)
        p.line([(x - 24, y), (x - 6, y + 20), (x + 30, y - 22)], (186, 214, 246), 9)
    p.glow(X(540), 860, 380 * (2 if LANDSCAPE else 1), 520, (250, 253, 255), 200)
    floor(p, (180, 206, 240), (160, 190, 232), (130, 166, 220))
    return p.done()


def env_dawn():
    p = Painter(W, HH)
    p.vgrad(0, 0, W, FLOOR, (255, 214, 170), (255, 244, 214))
    cx = X(540)
    for i in range(18):
        a0, a1 = math.radians(180 + i * 10), math.radians(185 + i * 10)
        p.poly([(cx, FLOOR - 80), (cx + 2200 * math.cos(a0), FLOOR - 80 + 2200 * math.sin(a0)),
                (cx + 2200 * math.cos(a1), FLOOR - 80 + 2200 * math.sin(a1))], (255, 230, 190))
    p.ell(cx - 260, FLOOR - 340, cx + 260, FLOOR + 180, (255, 196, 110))
    p.ell(cx - 200, FLOOR - 280, cx + 200, FLOOR + 120, (255, 214, 140))
    floor(p, (236, 200, 150), (220, 180, 130), (200, 150, 100))
    return p.done()


def _moody(fn, s):
    return lambda: vignette(fn(), s)


WD.ENV_BUILDERS.update(ui_feed=_moody(env_feed, 0.6), ui_endless=_moody(env_endless, 0.6), ui_lab=_moody(env_lab, 0.55),
                       ui_casino=env_casino, ui_study=_moody(env_study, 0.55), ui_loop=_moody(env_loop, 0.55),
                       ui_fresh=_moody(env_fresh, 0.4), ui_dawn=_moody(env_dawn, 0.25))
