"""
Episode 2 - Why Do We Procrastinate Even When We Know the Consequences?  (59-second Short)
Script (timestamps fixed by the brief), storyboard and per-scene animation. Rendered by engine.py.
"""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import character as C
import world as WD
import props as PR
import sound as SND
from character import Track
from engine import Beat, N

TITLE = "Why Do We Procrastinate Even When We Know the Consequences?"
HOOKS = [
    "Ever had an important deadline, knew exactly what to do, but somehow spent three hours scrolling your phone?",
    "You're not lazy. Your brain is running away from something.",
    "Procrastination isn't a time problem. It's a feelings problem.",
]
HOOK_CHOICE = "1 — the script's own opening: a situation every viewer has lived, framed as a question in the first 3 seconds."
SOURCES = [
    "Sirois & Pychyl (2013), 'Procrastination and the priority of short-term mood regulation', Social and Personality Psychology Compass 7(2), 115–127",
    "Tice & Bratslavsky (2000), 'Giving in to feel good: the place of emotion regulation in the context of general self-control', Psychological Inquiry 11(3), 149–159",
    "Steel (2007), 'The nature of procrastination: a meta-analytic and theoretical review', Psychological Bulletin 133(1), 65–94",
    "Tice & Baumeister (1997), 'Longitudinal study of procrastination, performance, stress, and health', Psychological Science 8(6), 454–458",
    "Pychyl — Solving the Procrastination Puzzle (2013): 'just get started' and why action often comes before motivation",
]
YT_TITLE = "Why You Procrastinate (Even When You Know Better) #shorts"
YT_DESCRIPTION = """You knew the deadline. You knew what to do. So why did you scroll for three hours?

Procrastination isn't laziness. It's your brain dodging the stress, boredom or fear of failure a task brings — and trading it for instant relief. The catch: the task never disappears, and the stress comes back bigger.

The fix researchers keep pointing to: don't wait to feel motivated. Start for five minutes. Action often comes before motivation.

Sources: Sirois & Pychyl (2013); Tice & Bratslavsky (2000); Steel (2007); Tice & Baumeister (1997).

What's the one task you're avoiding right now? Comment it and start it for 5 minutes."""
HASHTAGS = ["#shorts", "#psychology", "#procrastination", "#productivity", "#brain", "#motivation", "#stickman", "#animation"]

# pacing for a 59 s Short: tight pauses (0.2-0.4 s), narrator at ~161 wpm, exact total length
LEAD, GAP, TARGET = 0.1, 0.26, 59.0
FADE_IN, FADE_OUT = 0.08, 0.15
LUFS = -14.0
SND.VOICES["N"] = ("am_fenrir", 1.1)        # Fenrir (channel narrator), en-us General American
SND.MUSIC_GAIN = 0.17                       # energetic score, still ducked under the voice
MUSIC_DROPS = [(51.92, 52.5)]  # silence the beat under 'So next time'
FAST = 1.12                     # final segment: no slow-down at the end

HX, HY, HS = 540, 1300, 2.0
INK = (22, 22, 26)
RED, YEL, GRN, BLU, ORG = (226, 64, 56), (255, 210, 63), (44, 170, 100), (64, 156, 255), (244, 126, 36)
PAPER, PINK, DPINK, TEAL, DTEAL = (255, 253, 247), (248, 170, 190), (214, 110, 142), (86, 178, 172), (62, 146, 141)
WHITE = (255, 255, 255)
BEATS = []


def beat(*a, **k):
    k.setdefault("pad", 0.16)
    BEATS.append(Beat(*a, **k))


def K(t, pose, e="io"):
    return (t, pose, e)


def H(fn, x=HX, y=HY, s=HS, **kw):
    return fn(x=x, y=y, scale=s, **kw)


def hero(keys, walks=(), bob=True):
    """Hero track with extra in-between 'alive' keys so he is never standing still."""
    keys = sorted(keys, key=lambda k: k[0])
    if bob:
        extra = []
        for i, ((t0, p0, _), (t1, p1, _)) in enumerate(zip(keys[:-1], keys[1:])):
            n = int((t1 - t0) / 0.55)
            for j in range(1, n):
                u = j / n
                m = C.blend(p0, p1, u)
                sg = 1 if (i + j) % 2 else -1
                m["lean"] = m["lean"] + 2.2 * sg
                m["tilt"] = m["tilt"] - 3.0 * sg
                m["yoff"] = m["yoff"] + 1.5 * (j % 2)
                extra.append((t0 + (t1 - t0) * u, m, "io"))
        keys = sorted(keys + extra, key=lambda k: k[0])
    return Track(keys, walks, seed=1)


def pop(t, at, d=0.35):
    return 0.0 if t < at else WD.back((t - at) / d)


def ramp(t, at, d=0.3):
    return WD.smooth((t - at) / d) if t > at else 0.0


LAND = WD.LANDSCAPE
LS = 0.8 if LAND else 1.0          # label size factor for the 16:9 version


def lab(frame, text, x, y, t, at, style="dark", size=54, until=None, rot=0):
    WD.draw_label(frame, text, x, y, t, at, until=until, style=style, size=int(size * LS), rot=rot)


def hud(cam, x, y):
    """A position given in vertical-frame screen pixels, mapped to the current frame (identity when vertical)."""
    v = cam.v
    return cam.S(v.cx + (x - 540) / v.z, v.cy + (y - 960) / v.z)


def world_of(cam, X, Y):
    """Inverse of cam.S: screen pixels -> world point (unspread)."""
    wx = cam.cx + (X - WD.OUT_W / 2) / cam.z
    return 540 + (wx - 540) / WD.SPREAD, cam.cy + (Y - WD.OUT_H / 2) / cam.z


def labh(frame, cam, text, x, y, t, at, style="dark", size=54, until=None, rot=0):
    X, Y = hud(cam, x, y)
    Y = max(Y, 14 + size * LS * 0.8)           # keep top labels inside the frame
    lab(frame, text, X, Y, t, at, style, size, until, rot)


def shake_cam(keys, t0, t1, amp=7, step=0.05, seed=3):
    """Insert small random camera offsets between t0 and t1 (tension)."""
    rng = np.random.default_rng(seed)
    base = WD.cam_at(keys, t0)
    out = [k for k in keys if k[0] < t0 or k[0] > t1]
    tt = t0
    while tt <= t1:
        c = WD.cam_at(keys, tt)
        out.append((tt, c.cx + rng.uniform(-amp, amp), c.cy + rng.uniform(-amp, amp), c.z))
        tt += step
    _ = base
    return sorted(out, key=lambda k: k[0])


def head_xy(track, t, cam):
    p = track.pose(t)
    j = C.joints(p)
    hx = p["x"] + j["head"][0] * p["scale"]
    hy = p["y"] + j["head"][1] * p["scale"]
    sx, sy = cam.S(p["x"], p["y"])
    return (sx + j["head"][0] * p["scale"] * cam.z, sy + j["head"][1] * p["scale"] * cam.z), (hx, hy)


# ----------------------------------------------------------------------------- vector drawing in world space
def rr_pts(x0, y0, x1, y1, r, n=6):
    r = max(0.0, min(r, (x1 - x0) / 2, (y1 - y0) / 2))
    pts = []
    for (cx, cy, a0) in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


class V:
    """Supersampled vector layer centred on a world point; local units are world px * s (camera-aware)."""

    def __init__(self, frame, cam, cx, cy, R, s=1.0, rot=0.0, alpha=1.0):
        self.frame, self.alpha = frame, alpha
        self.X, self.Y = cam.S(cx, cy)
        self.k = cam.z * s
        self.c, self.sn = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        r = R * self.k + 14
        self.aa = WD.AA((self.X - r, self.Y - r, self.X + r, self.Y + r))
        self.d = self.aa.d

    def T(self, x, y):
        return self.aa.T(self.X + (x * self.c - y * self.sn) * self.k, self.Y + (x * self.sn + y * self.c) * self.k)

    def W(self, w):
        return max(1, int(round(w * self.k * 2)))

    def poly(self, pts, fill=None, outline=INK, w=0):
        P = [self.T(*q) for q in pts]
        if fill is not None:
            self.d.polygon(P, fill=fill)
        if outline is not None and w:
            self.d.line(P + [P[0], P[1]], fill=outline, width=self.W(w), joint="curve")

    def rr(self, x0, y0, x1, y1, r, fill=None, outline=INK, w=0):
        self.poly(rr_pts(x0, y0, x1, y1, r), fill, outline, w)

    def ell(self, cx, cy, rx, ry, fill=None, outline=INK, w=0, a0=0.0, a1=360.0, n=48):
        pts = [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * k / n)))
               for k in range(n + 1)]
        if a1 - a0 >= 359.9:
            self.poly(pts[:-1], fill, outline, w)
        else:
            self.line(pts, outline or fill, w)

    def line(self, pts, col=INK, w=6):
        P = [self.T(*q) for q in pts]
        ww = self.W(w)
        self.d.line(P, fill=col, width=ww, joint="curve")
        for (X, Y) in (P[0], P[-1]):
            self.d.ellipse([X - ww / 2, Y - ww / 2, X + ww / 2, Y + ww / 2], fill=col)

    def text(self, x, y, s, size, fill=INK, fnt=WD.FONT_XB, anchor="mm", stroke=0, sf=INK):
        X, Y = self.T(x, y)
        self.d.text((X, Y), s, font=WD.font(fnt, max(4, int(size * self.k * 2))), fill=fill, anchor=anchor,
                    stroke_width=int(stroke * self.k * 2), stroke_fill=sf)

    def done(self):
        self.aa.done(self.frame, self.alpha)


def pill(v, x, y, text, size, bg, fg=WHITE):
    f = WD.font(WD.FONT_XB, 100)
    w = f.getlength(text) / 100 * size + size * 1.1
    h = size * 1.55
    v.rr(x - w / 2, y - h / 2, x + w / 2, y + h / 2, h / 2, bg, INK, 4)
    v.text(x, y + size * 0.05, text, size, fg)


# ----------------------------------------------------------------------------- props (all code-drawn)
def calendar(frame, cam, x, y, s, top="DEADLINE", big="FRI", sub=None, circle=0.0, rot=0.0):
    if s <= 0.02:
        return
    v = V(frame, cam, x, y, 230, s, rot)
    v.rr(-150, -170, 150, 175, 26, PAPER, INK, 7)
    v.rr(-150, -170, 150, -78, 26, RED, None)
    v.poly([(-150, -100), (150, -100), (150, -78), (-150, -78)], RED, None)
    v.line([(-150, -78), (150, -78)], INK, 6)
    v.rr(-150, -170, 150, 175, 26, None, INK, 7)
    for rx in (-80, 80):
        v.rr(rx - 11, -196, rx + 11, -146, 10, (60, 64, 74), INK, 4)
    v.text(0, -124, top, 46 if len(top) > 6 else 54, WHITE)
    v.text(0, 30 if sub else 45, big, 118 if len(big) <= 3 else (96 if len(big) <= 4 else 72), INK)
    if sub:
        v.text(0, 118, sub, 34, (120, 126, 136))
    if circle > 0:
        n = 40
        pts = []
        for k in range(int(n * min(1.15, circle)) + 1):
            a = math.radians(-200 + 400 * k / n)
            pts.append((math.cos(a) * (118 + 6 * math.sin(a * 3)), 40 + math.sin(a) * (78 + 4 * math.cos(a * 2))))
        if len(pts) > 1:
            v.line(pts, RED, 8)
    v.done()


def checklist(frame, cam, x, y, s, t, checks):
    if s <= 0.02:
        return
    v = V(frame, cam, x, y, 200, s)
    v.rr(-120, -150, 120, 150, 18, PAPER, INK, 6)
    v.rr(-46, -168, 46, -134, 10, (120, 126, 136), INK, 4)
    for i, tc in enumerate(checks):
        yy = -70 + i * 80
        v.rr(-92, yy - 22, -48, yy + 22, 8, WHITE, INK, 5)
        v.line([(-30, yy), (80 - 20 * (i % 2), yy)], (190, 194, 202), 10)
        u = pop(t, tc, 0.3)
        if u > 0:
            v.line([(-84, yy + 2 * u), (-72, yy + 14 * u), (-42 * u - 52 * (1 - u), yy - 22 * u)], GRN, 9)
    v.done()


def clock(frame, cam, x, y, s, t, speed=1.0):
    if s <= 0.02:
        return
    v = V(frame, cam, x, y, 130, s)
    v.ell(0, 0, 100, 100, WHITE, INK, 8)
    for k in range(12):
        a = math.radians(k * 30)
        r0 = 80 if k % 3 else 70
        v.line([(math.sin(a) * r0, -math.cos(a) * r0), (math.sin(a) * 88, -math.cos(a) * 88)], INK, 5 if k % 3 else 7)
    am = math.radians(t * speed * 360)
    ah = am / 12 + 1.2
    v.line([(0, 0), (math.sin(ah) * 46, -math.cos(ah) * 46)], INK, 10)
    v.line([(0, 0), (math.sin(am) * 70, -math.cos(am) * 70)], RED, 7)
    v.ell(0, 0, 9, 9, INK)
    v.done()


APP_COL = [(255, 128, 70), (232, 48, 48), (112, 86, 226)]


def app_tile(v, kind, cx, cy, size):
    if size < 4:
        return
    h = size / 2
    v.rr(cx - h, cy - h, cx + h, cy + h, size * 0.24, APP_COL[kind], INK, 4)
    k = size / 100
    if kind == 0:      # photo app: generic picture glyph (sun + hills)
        v.rr(cx - 32 * k, cy - 26 * k, cx + 32 * k, cy + 26 * k, 8 * k, WHITE, None)
        v.poly([(cx - 26 * k, cy + 20 * k), (cx - 8 * k, cy - 4 * k), (cx + 4 * k, cy + 8 * k), (cx + 14 * k, cy - 2 * k),
                (cx + 26 * k, cy + 20 * k)], APP_COL[0], None)
        v.ell(cx + 14 * k, cy - 13 * k, 6 * k, 6 * k, (255, 196, 60), None)
    elif kind == 1:    # video app: play triangle
        v.rr(cx - 32 * k, cy - 22 * k, cx + 32 * k, cy + 22 * k, 12 * k, WHITE, None)
        v.poly([(cx - 9 * k, cy - 12 * k), (cx + 14 * k, cy), (cx - 9 * k, cy + 12 * k)], APP_COL[1], None)
    else:              # game: controller
        v.rr(cx - 34 * k, cy - 16 * k, cx + 34 * k, cy + 18 * k, 16 * k, WHITE, None)
        v.line([(cx - 22 * k, cy + 1 * k), (cx - 8 * k, cy + 1 * k)], APP_COL[2], 5 * k)
        v.line([(cx - 15 * k, cy - 6 * k), (cx - 15 * k, cy + 8 * k)], APP_COL[2], 5 * k)
        v.ell(cx + 13 * k, cy - 2 * k, 4 * k, 4 * k, APP_COL[2], None)
        v.ell(cx + 22 * k, cy + 6 * k, 4 * k, 4 * k, APP_COL[2], None)


def phone_big(frame, cam, x, y, s, t, mode="feed", scroll=0.0, tiles=(), glow=0.0, rot=0.0):
    if s <= 0.02:
        return
    v = V(frame, cam, x, y, 270, s, rot)
    v.rr(-122, -236, 122, 236, 34, (36, 38, 46), INK, 7)
    scr = (232, 240, 250) if mode == "feed" else (250, 246, 238)
    v.rr(-104, -206, 104, 206, 20, scr, None)
    v.rr(-36, -224, 36, -214, 5, (70, 74, 84), None)
    if mode == "feed":
        top, bot = -200, 200
        for i in range(-1, 6):
            y0 = top + 8 + i * 120 - (scroll % 120)
            y1 = y0 + 108
            c0, c1 = max(top + 4, y0), min(bot - 4, y1)
            if c1 - c0 < 8:
                continue
            col = [(255, 255, 255), (255, 236, 214), (222, 236, 255)][(i + int(scroll // 120)) % 3]
            v.rr(-94, c0, 94, c1, 12, col, None)
            if c0 <= y0 + 8 and c1 >= y0 + 40:
                v.ell(-66, y0 + 26, 15, 15, [ORG, BLU, PINK][(i + int(scroll // 120)) % 3], None)
            for ly, lw in ((y0 + 62, 150), (y0 + 84, 110)):
                if c0 < ly < c1:
                    v.line([(-80, ly), (-80 + lw, ly)], (196, 202, 212), 9)
    else:
        for i, (at, kind) in enumerate(tiles):
            u = pop(t, at, 0.32)
            app_tile(v, kind, 0, -130 + i * 130, 96 * u)
    v.done()
    if glow > 0:
        PR.burst(frame, *cam.S(x, y), t, glow)


def brain(frame, cam, x, y, s, t, look=(0.0, 0.0), sweat=0.0, wobble=0.0):
    if s <= 0.02:
        return
    v = V(frame, cam, x, y, 140, s, rot=wobble * 8 * math.sin(t * 22))
    lobes = [(-42, 0, 66, 56), (42, 0, 66, 56), (0, -22, 62, 48)]
    for (cx, cy, rx, ry) in lobes:
        v.ell(cx, cy, rx, ry, PINK, INK, 7)
    for (cx, cy, rx, ry) in lobes:
        v.ell(cx, cy, rx - 3.2, ry - 3.2, PINK, None)
    v.line([(0, -60), (6, -30), (-4, 0), (4, 30), (0, 52)], DPINK, 5)
    for pts in ([(-80, -10), (-62, -24), (-40, -12)], [(-70, 26), (-48, 18), (-30, 30)], [(42, -14), (60, -28), (80, -12)],
                [(30, 28), (52, 20), (72, 32)], [(-30, -50), (-14, -60), (2, -52)]):
        v.line(pts, DPINK, 5)
    for ex in (-26, 26):
        v.ell(ex, 4, 15, 18, WHITE, INK, 4)
        v.ell(ex + look[0] * 6, 6 + look[1] * 7, 6.5, 7.5, INK, None)
    if sweat > 0:
        for k, (sx, sy) in enumerate(((78, -40), (-84, -30))):
            ph = (t * 1.6 + k * 0.5) % 1
            yy = sy + ph * 40
            sz = 11 * sweat
            v.poly([(sx, yy - 2.2 * sz), (sx + sz, yy), (sx, yy + sz), (sx - sz, yy)], (120, 196, 255), INK, 3)
    v.done()


def task_paper(frame, cam, x, y, s, rot=0.0, alpha=1.0):
    if s <= 0.02:
        return
    v = V(frame, cam, x, y, 170, s, rot, alpha)
    v.poly([(-90, -115), (60, -115), (90, -85), (90, 115), (-90, 115)], PAPER, INK, 6)
    v.poly([(60, -115), (60, -85), (90, -85)], (226, 222, 212), INK, 4)
    v.text(-10, -78, "TO-DO", 34, RED)
    for i in range(3):
        yy = -20 + i * 46
        v.rr(-66, yy - 13, -40, yy + 13, 5, WHITE, INK, 4)
        v.line([(-26, yy), (56 - 16 * i, yy)], (190, 194, 202), 8)
    v.done()


def icon(frame, cam, kind, x, y, s, t=0.0):
    if s <= 0.02:
        return
    v = V(frame, cam, x, y, 150, s)
    if kind == "books":
        for i, (col, w, dx) in enumerate(((BLU, 170, -6), (ORG, 150, 8), (GRN, 160, -2))):
            yy = 60 - i * 44
            v.rr(-w / 2 + dx, yy - 20, w / 2 + dx, yy + 20, 8, col, INK, 5)
            v.line([(-w / 2 + dx + 16, yy - 4), (w / 2 + dx - 22, yy - 4)], WHITE, 4)
        v.poly([(-56, -48), (56, -64), (60, -30), (-52, -14)], (255, 248, 230), INK, 5)
    elif kind == "laptop":
        v.rr(-96, -86, 96, 40, 12, (60, 64, 74), INK, 6)
        v.rr(-82, -72, 82, 28, 6, (178, 220, 255), None)
        for i, w in enumerate((120, 90, 130)):
            v.line([(-66, -46 + i * 24), (-66 + w, -46 + i * 24)], WHITE, 7)
        v.poly([(-118, 44), (118, 44), (132, 70), (-132, 70)], (190, 194, 202), INK, 6)
    elif kind == "mountain":
        v.poly([(-130, 80), (-10, -90), (40, -20), (70, -56), (140, 80)], (150, 160, 176), INK, 6)
        v.poly([(-44, -42), (-10, -90), (24, -42), (6, -30), (-10, -46), (-28, -30)], WHITE, None)
        v.line([(-10, -90), (-10, -150)], INK, 6)
        v.poly([(-10, -150), (40, -136), (-10, -120)], RED, INK, 4)
    v.done()


def warn_sign(frame, cam, x, y, s, label, col, t=0.0):
    if s <= 0.02:
        return
    v = V(frame, cam, x, y, 190, s)
    v.line([(0, 60), (0, 150)], (110, 114, 124), 12)
    pts = [(0, -120), (118, 80), (-118, 80)]
    v.poly(pts, YEL, None)
    v.poly(pts, None, INK, 12)
    v.text(0, 10, "!", 120, INK)
    pill(v, 0, 140, label, 40, col)
    v.done()


def beanbag(frame, cam, x, y, s):
    v = V(frame, cam, x, y - 40 * s, 130, s)
    v.ell(0, 12, 102, 44, TEAL, INK, 5)
    v.ell(-8, -6, 66, 18, DTEAL, None)
    v.line([(-60, 30), (-10, 40), (50, 32)], DTEAL, 4)
    v.done()


def mood_meter(frame, cam, x, y, s, level, label="MOOD"):
    if s <= 0.02:
        return
    v = V(frame, cam, x, y, 260, s)
    v.text(0, -232, label, 40, INK)
    v.rr(-42, -200, 42, 200, 42, WHITE, INK, 7)
    h = 372 * WD.clip01(level)
    col = tuple(int(a + (b - a) * WD.clip01(level * 1.3 - 0.2)) for a, b in zip(RED, GRN))
    if h > 30:
        v.rr(-30, 186 - h, 30, 186, 30, col, None)
    fy = 186 - h
    v.ell(76, fy, 34, 34, YEL, INK, 5)
    for ex in (-12, 12):
        v.ell(76 + ex, fy - 6, 4, 5, INK, None)
    m = level * 2 - 1
    v.line([(62, fy + 12 - 5 * m), (76, fy + 12 + 6 * m), (90, fy + 12 - 5 * m)], INK, 4)
    v.done()


def balloon(frame, cam, x, y, s, size, t, anchor):
    if size <= 0.03:
        return
    v = V(frame, cam, x, y, 220, s)
    ax, ay = (anchor[0] - v.X) / v.k, (anchor[1] - v.Y) / v.k       # anchor is in screen pixels
    r = 92 * size
    v.line([(0, r * 1.18), (ax * 0.4 + 12 * math.sin(t * 5), (r * 1.18 + ay) * 0.55), (ax, ay)], (90, 94, 104), 3)
    v.ell(0, 0, r, r * 1.15, RED, INK, 6)
    v.ell(-r * 0.4, -r * 0.5, r * 0.16, r * 0.26, (255, 150, 140), None)
    v.poly([(0, r * 1.12), (-10, r * 1.3), (10, r * 1.3)], RED, INK, 4)
    if size > 0.45:
        v.text(0, 0, "STRESS", 40 * size, WHITE)
    v.done()


def scale_balance(frame, cam, x, y, s, ang, t):
    v = V(frame, cam, x, y, 330, s)
    v.poly([(-16, -20), (16, -20), (40, 230), (-40, 230)], (120, 126, 136), INK, 6)
    v.rr(-110, 222, 110, 250, 12, (90, 94, 104), INK, 6)
    a = math.radians(ang)
    ends = []
    for sd in (-1, 1):
        ends.append((sd * 230 * math.cos(a), sd * 230 * math.sin(a)))
    v.line([ends[0], ends[1]], INK, 14)
    v.ell(0, 0, 18, 18, ORG, INK, 5)
    for sd, (ex, ey), name, col in ((-1, ends[0], "NOW", GRN), (1, ends[1], "LATER", BLU)):
        py = ey + 120
        v.line([(ex, ey), (ex - 64, py)], (90, 94, 104), 4)
        v.line([(ex, ey), (ex + 64, py)], (90, 94, 104), 4)
        v.poly([(ex - 92, py), (ex + 92, py), (ex + 64, py + 26), (ex - 64, py + 26)], (210, 214, 222), INK, 6)
        if name == "NOW":
            pts = []
            for k in range(40):
                q = 2 * math.pi * k / 40
                pts.append((ex + 16 * math.sin(q) ** 3 * 3.2,
                            py - 52 - (13 * math.cos(q) - 5 * math.cos(2 * q) - 2 * math.cos(3 * q) - math.cos(4 * q)) * 3.2))
            v.poly(pts, (244, 80, 96), INK, 5)
        else:
            v.poly([(ex - 34, py - 96), (ex + 34, py - 96), (ex + 26, py - 54), (ex - 26, py - 54)], YEL, INK, 5)
            v.ell(ex - 40, py - 82, 12, 14, None, INK, 5)
            v.ell(ex + 40, py - 82, 12, 14, None, INK, 5)
            v.rr(ex - 8, py - 56, ex + 8, py - 24, 3, YEL, INK, 4)
            v.rr(ex - 28, py - 24, ex + 28, py - 8, 4, (196, 150, 40), INK, 4)
        pill(v, ex, py + 64, name, 36, col)
    v.done()


def gauge(frame, cam, x, y, s, level):
    v = V(frame, cam, x, y, 190, s)
    v.rr(-170, -150, 170, 60, 30, WHITE, INK, 6)
    for i, col in enumerate((GRN, YEL, (255, 150, 50), RED)):
        v.ell(0, 30, 120, 120, None, col, 22, a0=180 + i * 45 + 2, a1=180 + (i + 1) * 45 - 2, n=12)
    a = math.radians(180 + 180 * WD.clip01(level))
    v.line([(0, 30), (math.cos(a) * 100, 30 + math.sin(a) * 100)], INK, 9)
    v.ell(0, 30, 14, 14, INK, None)
    v.text(0, -120, "STRESS", 34, INK)
    v.done()


def timer(frame, cam, x, y, s, secs_left, frac):
    if s <= 0.02:
        return
    v = V(frame, cam, x, y, 190, s)
    v.ell(0, 0, 150, 150, WHITE, INK, 7)
    v.ell(0, 0, 124, 124, None, (226, 230, 236), 22)
    if frac > 0.003:
        v.ell(0, 0, 124, 124, None, ORG, 22, a0=-90, a1=-90 + 360 * frac, n=60)
    m, sec = divmod(max(0, int(math.ceil(secs_left))), 60)
    v.text(0, 6, f"{m}:{sec:02d}", 84, INK)
    v.rr(-18, -178, 18, -152, 6, (60, 64, 74), INK, 4)
    v.done()


def desk(frame, cam, x, y, s, t, write=0.0):
    v = V(frame, cam, x, y - 90 * s, 260, s)
    v.rr(-210, -12, 210, 14, 6, (198, 150, 104), INK, 6)
    for lx in (-180, 180):
        v.rr(lx - 10, 14, lx + 10, 92, 3, (168, 122, 82), INK, 5)
    v.poly([(-120, -14), (-8, -24), (-8, -6), (-120, -2)], WHITE, INK, 5)
    v.poly([(8, -24), (120, -14), (120, -2), (8, -6)], WHITE, INK, 5)
    for i in range(3):
        v.line([(-104, -16 + i * 4 - 1), (-24, -22 + i * 4 + 2)], (196, 202, 212), 2)
        if write > 0:
            v.line([(24, -21 + i * 4 + 1), (24 + 80 * WD.clip01(write * 3 - i), -17 + i * 4 + 1)], BLU, 2)
    v.done()


def loading_bar(frame, cam, x, y, s, t, frac, label="MOTIVATION"):
    if s <= 0.02:
        return
    v = V(frame, cam, x, y, 260, s)
    v.text(0, -64, label, 42, INK)
    v.rr(-220, -26, 220, 26, 26, WHITE, INK, 6)
    w = 432 * frac
    if w > 30:
        v.rr(-216, -22, -216 + w, 22, 22, YEL, None)
    for k in range(8):
        a = math.radians(k * 45 + t * 400)
        c = int(110 + 120 * ((k + int(t * 8)) % 8) / 8)
        v.ell(250 + math.cos(a) * 0, 0, 0.1, 0.1, None, None)
        v.line([(150 + math.cos(a) * 0, 64 + 0), (150, 64)], (c, c, c), 0.1)
    v.text(0, 62, f"{int(frac * 100)}%  loading...", 30, (120, 126, 136), WD.FONT_B)
    v.done()


_vig = {}


def red_vignette(frame, k):
    k = round(WD.clip01(k) * 20) / 20
    if k <= 0:
        return
    if "m" not in _vig:
        small = Image.new("L", (WD.OUT_W // 8, WD.OUT_H // 8), 255)
        ImageDraw.Draw(small).ellipse([-10, 10, WD.OUT_W // 8 + 10, WD.OUT_H // 8 - 10], fill=0)
        _vig["m"] = small.filter(ImageFilter.GaussianBlur(18)).resize((WD.OUT_W, WD.OUT_H), Image.BILINEAR)
    if k not in _vig:
        layer = Image.new("RGBA", (WD.OUT_W, WD.OUT_H), (200, 30, 30, 255))
        layer.putalpha(_vig["m"].point(lambda a: int(a * 0.75 * k)))
        _vig[k] = layer
    frame.alpha_composite(_vig[k])


def hearts(frame, cam, x, y, t, t0, every=0.45, n=8):
    for i in range(n):
        st = t0 + i * every
        if not (st <= t <= st + 1.6):
            continue
        u = (t - st) / 1.6
        hx = x + (i % 3 - 1) * 46 + 18 * math.sin(u * 6 + i)
        hy = y - 40 - u * 220
        aa_x, aa_y = cam.S(hx, hy)
        WD.mark(frame, "heart", aa_x, aa_y, t, st, size=int(34 * cam.z * (1 - 0.4 * u)))


def sit(**kw):
    """Slouched on the beanbag (3/4 view, knees to the right)."""
    return C.P(**{**dict(facing=0.4, legs=((76, 8), (84, 14)), lean=-14, arms=((-34, -26), (30, 18))), **kw})


def sit_phone(**kw):
    return sit(**{**dict(arms=((-34, -26), C.ik((26, -20), 1)), prop="phone", look=(0.8, 0.35), eyes=0.62), **kw})


def HS_(fn, x, s=HS, **kw):
    return fn(x=x, y=HY, scale=s, **kw)


# ============================================================================= [0-6] HOOK
def b01(T):
    wd, wk, we = T.w("deadline"), T.w("knew"), T.w("exactly")
    keys = [K(0, H(C.stand, x=720, look=(-0.9, -0.5), brow_raise=0.5, facing=-0.3)),
            K(wd - 0.05, H(C.point_left, x=715, facing=-0.4, brow_raise=0.9, eye_size=1.2), "back"),
            K(wk, H(C.point_left, x=715, facing=-0.4, brow_raise=0.6)),
            K(wk + 0.3, H(C.confident, x=715, look=(0.6, -0.6)), "back"),
            K(we + 0.1, H(C.confident, x=715, tilt=9, look=(0.6, -0.6))),
            K(we + 0.4, H(C.confident, x=715, tilt=-5, look=(0.6, -0.6))),
            K(T.dur, H(C.confident, x=715, tilt=4, look=(0.5, -0.5)))]
    return dict(cam=[(0, 470, 900, 1.3), (wk - 0.1, 480, 880, 1.2), (wk + 0.3, 600, 880, 1.18), (T.dur, 600, 880, 1.14)],
                hero=hero(keys),
                sfx=[(0.0, "whoosh", 0.55), (wd, "stamp", 0.7), (wd + 0.05, "riser", 0.25), (wk, "pop", 0.6),
                     (wk + 0.25, "click", 0.6), (wk + 0.45, "click", 0.6), (wk + 0.65, "ding", 0.5)])


def b01o(f, cam, t, T, S):
    wd, wk = T.w("deadline"), T.w("knew")
    calendar(f, cam, 300, 600, 0.95 * pop(t, 0.0, 0.3), circle=WD.clip01((t - wd) / 0.55) * 1.15, rot=-4)
    checklist(f, cam, 830, 520, 0.9 * pop(t, wk - 0.05), t, [wk + 0.25, wk + 0.45, wk + 0.65])


beat("b01", "HOOK", "void", [N("Ever had an important *deadline*, knew exactly what to do,")], b01, over=b01o, music="drive",
     lead=0.03, notes=dict(action="Big DEADLINE calendar slams in; stickman points at it, red marker circles the date; a checklist pops and ticks itself — he nods, confident",
                           camera="Fast push-out from a tight shot on the calendar, pan right to the checklist", sound="Whoosh, stamp + riser on 'deadline', pops and clicks for each tick"))


def b02(T):
    w3, wp = T.w("three"), T.w("phone")
    keys = []
    tt = 0.0
    k = 0
    while tt < T.dur:
        keys.append(K(tt, H(sit_phone, x=420, s=2.1, arms=((-34, -26), C.ik((26, -20 + (5 if k % 2 else 0)), 1)),
                            tilt=-6 + 2 * (k % 2), eyes=0.55)))
        tt += 0.34
        k += 1
    keys.append(K(T.dur, H(sit_phone, x=420, s=2.1, eyes=0.55, tilt=-6)))
    sw = [(0.2 + 0.4 * i, "swipe", 0.5, 0.3) for i in range(int(T.dur / 0.4))]
    return dict(cam=[(0, 520, 880, 1.06), (T.dur, 540, 860, 1.16)], hero=hero(keys, bob=False),
                sfx=sw + [(w3 - 0.1, "ticks", 0.7), (w3, "whoosh", 0.4), (wp, "pop", 0.5)])


def b02u(f, cam, t, T, S):
    beanbag(f, cam, 425, HY, 2.1)


def b02o(f, cam, t, T, S):
    w3 = T.w("three")
    spin = 0.6 + (5.0 if t > w3 - 0.1 else 0.0)
    clock(f, cam, 240, 470, 0.95 * pop(t, 0.05), t * spin)
    phone_big(f, cam, 820, 640, 0.82 * pop(t, 0.12), t, "feed", scroll=t * 520)
    sx, sy = cam.S(240, 640)
    lab(f, "3 HOURS", sx, sy, t, w3, "red", 56, rot=-8)


beat("b02", "HOOK", "void", [N("but somehow spent *three hours* scrolling your *phone*?")], b02, under=b02u, over=b02o, music="drive",
     until=6.0, notes=dict(action="He's melted into a beanbag, half-asleep eyes, thumb flicking; a giant phone feed scrolls nonstop; the wall clock spins wildly; '3 HOURS' stamp",
                           camera="Slow push-in", sound="Swipe flicks on every scroll, fast clock ticking on 'three hours'"))


# ============================================================================= [6-14] NOT LAZY
def b03(T):
    wi, wl, wa = T.w("interesting"), T.w("lazy"), T.w("aren't")
    keys = [K(0, H(C.stand, brow_raise=0.2, look=(0, -0.2))),
            K(wi - 0.1, H(C.present, lean=4, brow_raise=1.0, eye_size=1.25), "back"),
            K(wa, H(C.present, lean=2, brow_raise=0.8)),
            K(wa + 0.3, H(C.confused, brow_raise=0.4), "back"),
            K(wl + 0.45, H(C.confused, tilt=-14)),
            K(wl + 0.6, H(C.cross_arms, tilt=10, look=(-0.4, 0)), "back"),
            K(wl + 0.8, H(C.cross_arms, tilt=-10, look=(0.4, 0))),
            K(wl + 1.0, H(C.cross_arms, tilt=6, look=(-0.2, 0))),
            K(T.dur, H(C.point_self, brow_raise=0.6))]
    return dict(cam=[(0, 540, 960, 1.04), (wi, 540, 900, 1.4), (T.L(1) - 0.05, 540, 900, 1.4), (T.L(1) + 0.25, 540, 880, 1.14),
                     (T.dur, 540, 900, 1.1)],
                hero=hero(keys),
                sfx=[(0.0, "whoosh", 0.5), (wi, "sparkle", 0.5), (wl, "stamp", 0.75), (wl + 0.45, "buzz", 0.8), (wl + 0.5, "pop", 0.5)])


def b03o(f, cam, t, T, S):
    wi, wl = T.w("interesting"), T.w("lazy")
    (hx, hy), _ = head_xy(S["hero"], t, cam)
    if t < T.L(1):
        WD.mark(f, "!", hx + 110, hy - 120, t, wi, size=int(60 * cam.z / 1.2))
    labh(f, cam, "LAZY?", 540, 470, t, wl, "red", 96, rot=-10)
    WD.mark(f, "x", *hud(cam, 700, 430), t, wl + 0.45, size=int(70 * LS))


beat("b03", "NOT LAZY", "void", [N("Here's the *interesting* part:"), N("You aren't necessarily *lazy*.")], b03, over=b03o, music="drive",
     notes=dict(action="Snap zoom to his face, a '!' pops; a red 'LAZY?' stamp slams in and gets an X — he shakes his head, arms crossed",
                camera="Snap zoom in, then ease out", sound="Sparkle, stamp, buzzer"))


def b04(T):
    wb, wv, wt = T.w("brain"), T.w("avoid"), T.w("trying")
    keys = [K(0, H(C.point_self, s=1.8, look=(0, -1), brow_raise=0.5)),
            K(wb, H(C.present, s=1.8, look=(0, -1), brow_raise=0.8), "back"),
            K(wt + 0.2, H(C.think, s=1.8, look=(0.4, -1))),
            K(wv, H(C.hands_on_head, s=1.8, look=(-0.6, -1)), "back"),
            K(T.dur - 0.6, H(C.hands_on_head, s=1.8, look=(-0.9, -0.8))),
            K(T.dur, H(C.shocked, s=1.8, look=(-1, -0.6)), "back")]
    cam = [(0, 540, 880, 1.1), (T.dur, 540, 860, 1.16)]
    return dict(cam=cam, hero=hero(keys),
                sfx=[(wb, "pop", 0.7), (wt, "whoosh", 0.45, 0.6), (wv, "deflate", 0.4), (wv + 0.05, "buzz", 0.4),
                     (T.dur - 0.7, "whoosh", 0.6, -0.5)])


def b04o(f, cam, t, T, S):
    wb, wv, wt = T.w("brain"), T.w("avoid"), T.w("trying")
    run = WD.smooth((t - (T.dur - 0.75)) / 0.6) if t > T.dur - 0.75 else 0.0
    dodge = WD.back((t - wv) / 0.4) if t > wv else 0.0
    bx = 540 - 170 * dodge - 700 * run
    by = 520 + 10 * math.sin(t * 3)
    px = 1250 - 430 * WD.smooth((t - wt) / 0.7) if t > wt else 1400
    px -= 170 * dodge * 0.6 + 700 * run
    task_paper(f, cam, px, 560 + 14 * math.sin(t * 4), 0.75, rot=-10 + 6 * math.sin(t * 3))
    look = (1.0, 0.0) if t < wv else (1.0, 0.2)
    brain(f, cam, bx, by, 1.05 * pop(t, wb - 0.05), t, look=look, sweat=1.0 if t > wv else 0.0, wobble=1.0 if wv < t < wv + 0.6 else 0.0)
    if t > wv:
        sx, sy = cam.S(540, 330)
        lab(f, "AVOID", sx, sy, t, wv, "orange", 70)


beat("b04", "NOT LAZY", "void", [N("Your *brain* is actually trying to *avoid* something.")], b04, over=b04o, music="drive",
     until=14.0, notes=dict(action="A cartoon brain pops above him; a TO-DO sheet floats in; the brain sweats and dodges away, then flees off-screen with the task chasing",
                            camera="Gentle push-in", sound="Pop, whoosh, deflate on 'avoid', whoosh as it flees"))


# ============================================================================= [14-24] WHAT THE BRAIN SEES
ICONS = [("books", 250, 560, "studying"), ("laptop", 540, 470, "working"), ("mountain", 830, 560, "difficult")]


def b05(T):
    ws = [T.w(w) for _, _, _, w in ICONS]
    looks = [(-0.9, -0.7), (0, -1), (0.9, -0.7)]
    keys = [K(0, H(C.think, look=(0, -0.8)))]
    for i, (tw, lk) in enumerate(zip(ws, looks)):
        keys.append(K(tw + 0.05, H(C.think, look=lk, facing=0.3 * lk[0], tilt=-6 * lk[0], brow_raise=0.3 + 0.2 * i), "back"))
    keys.append(K(T.dur, H(C.think, look=(0.2, -0.8), brow_raise=0.7, brow_angle=-0.4)))
    return dict(cam=[(0, 540, 900, 1.12), (ws[0], 470, 880, 1.12), (ws[1], 540, 860, 1.12), (ws[2], 610, 880, 1.12),
                     (T.dur, 540, 900, 1.06)],
                hero=hero(keys),
                sfx=[(ws[0], "page", 0.8), (ws[0], "pop", 0.6, -0.5), (ws[1], "click", 0.8), (ws[1], "pop", 0.6),
                     (ws[2], "whoosh_up", 0.4), (ws[2], "pop", 0.6, 0.5)])


def b05o(f, cam, t, T, S):
    for kind, x, y, w in ICONS:
        tw = T.w(w)
        icon(f, cam, kind, x, y + 6 * math.sin(t * 3 + x), 0.85 * pop(t, tw - 0.05))
    sx, sy = cam.S(540, 300)
    lab(f, "HARD TASK", sx, sy, t, T.w("difficult") + 0.1, "dark", 54)


beat("b05", "BRAIN", "void", [N("When you think about *studying*,"), N("*working*,"), N("or starting something *difficult*,")], b05,
     over=b05o, music="thriller", gap=0.22,
     notes=dict(action="Thinking pose; books, laptop and a mountain-with-flag pop above him one by one as he looks at each",
                camera="Pans to follow each icon", sound="Page flip, click, rising whoosh, pops"))

SIGNS = [("STRESS", 250, 560, "stress", RED), ("BOREDOM", 540, 470, "boredom", (110, 116, 130)), ("FAILURE", 830, 560, "failure", RED)]


def b06(T):
    ws = [T.w(w) for _, _, _, w, _ in SIGNS]
    keys = [K(0, H(C.think, look=(0.2, -0.8))),
            K(ws[0] + 0.05, H(C.shocked, lean=-8, look=(-0.8, -0.8)), "back"),
            K(ws[1] + 0.05, H(C.shocked, lean=-10, look=(0, -1), yoff=4), "back"),
            K(ws[2] + 0.05, H(C.hands_on_head, lean=-6, look=(0.8, -0.8)), "back"),
            K(ws[2] + 0.8, H(C.cringe, x=500)),
            K(T.dur, H(C.cringe, x=480, lean=-6))]
    cam = [(0, 540, 900, 1.06), (ws[2], 540, 880, 1.14), (T.dur, 540, 900, 1.2)]
    cam = shake_cam(cam, ws[2] + 0.1, T.dur, amp=6)
    return dict(cam=cam, hero=hero(keys),
                sfx=[(ws[0], "impact", 0.55, -0.5), (ws[1], "impact", 0.5), (ws[2], "impact", 0.6, 0.5),
                     (ws[2] + 0.35, "alarm", 0.55), (ws[2] + 0.4, "heartbeat", 0.7)])


def b06o(f, cam, t, T, S):
    ws = [T.w(w) for _, _, _, w, _ in SIGNS]
    for (label, x, y, w, col), tw in zip(SIGNS, ws):
        if t < tw - 0.25:
            kind = ICONS[SIGNS.index((label, x, y, w, col))][0]
            icon(f, cam, kind, x, y, 0.85)
            continue
        u = WD.back((t - tw + 0.25) / 0.35)
        yy = y - 700 * (1 - u)
        warn_sign(f, cam, x, yy + 4 * math.sin(t * 20) * (t > ws[2]), 0.8, label, col)
    if t > ws[2]:
        red_vignette(f, 0.35 + 0.25 * math.sin((t - ws[2]) * 9))


beat("b06", "BRAIN", "void", [N("your brain anticipates *stress*,"), N("*boredom*,"), N("or *failure*.")], b06, over=b06o, music="thriller",
     gap=0.22, until=24.0,
     notes=dict(action="Each task icon is crushed by a falling warning sign: STRESS, BOREDOM, FAILURE; he recoils, grabs his head, cringes; red pulse",
                camera="Push-in with a slight shake", sound="Three impacts, alarm, heartbeat"))


# ============================================================================= [24-34] THE ESCAPE
def b07(T):
    wi, wy, wg = T.w("instagram"), T.w("youtube"), T.w("game")
    keys = [K(0, H(C.stand, x=820, look=(-0.8, -0.3))),
            K(T.w("instead"), H(C.point_left, x=820, facing=-0.4, brow_raise=0.6), "back")]
    for k, tw in enumerate((wi, wy, wg)):
        keys.append(K(tw - 0.08, H(C.point_left, x=820, facing=-0.4, lean=-6, arms=((-104, -84), (22, 12)))))
        keys.append(K(tw + 0.12, H(C.excited if k == 2 else C.point_left, x=820, facing=-0.4, lean=4, mouth="smile", mouth_k=0.8), "back"))
    keys.append(K(T.dur, H(C.excited, x=820, facing=-0.3, yoff=6)))
    return dict(cam=[(0, 540, 900, 1.08), (T.dur, 560, 880, 1.16)], hero=hero(keys),
                sfx=[(0.0, "whoosh_up", 0.45), (wi, "click", 0.7), (wi + 0.02, "pop", 0.6), (wy, "click", 0.7), (wy + 0.02, "pop", 0.6),
                     (wg, "click", 0.7), (wg + 0.02, "pop", 0.6), (wg + 0.2, "sparkle", 0.45)])


def b07o(f, cam, t, T, S):
    wi, wy, wg = T.w("instagram"), T.w("youtube"), T.w("game")
    s = 1.12 * pop(t, 0.0, 0.4)
    phone_big(f, cam, 400, 760, s, t, "apps", tiles=[(wi, 0), (wy, 1), (wg, 2)], rot=-4 + 2 * math.sin(t * 2))
    for tw in (wi, wy, wg):
        if tw <= t <= tw + 0.5:
            PR.burst(f, *cam.S(400, 760 - 140 * 1.12 + (wi, wy, wg).index(tw) * 145 * 1.12), t, tw, (255, 210, 63))


beat("b07", "ESCAPE", "void", [N("So *instead*,"), N("you open *Instagram*,"), N("watch *YouTube*,"), N("or play a *game*.")], b07,
     over=b07o, music="drive", gap=0.24,
     notes=dict(action="A giant phone flies in; three generic app tiles (photos, video, game) pop onto its screen, one per word, as he eagerly taps toward it",
                camera="Slow push-in", sound="Rising whoosh, tap-click + pop per app, sparkle"))


def b08(T):
    wsd, wbt = T.w("suddenly"), T.w("better")
    se = T.E(0)
    relax = dict(arms=(C.ik((-26, -48), -1), C.ik((28, -48), 1)), happy_eyes=1.0, mouth="smile", mouth_k=1.0)
    keys = [K(0, H(sit_phone, x=420, s=2.1, eyes=0.8)),
            K(wsd + 0.1, H(sit_phone, x=420, s=2.1, eyes=1.0, brow_raise=0.8, mouth="smile", mouth_k=0.5)),
            K(wbt + 0.05, H(sit, x=420, s=2.1, lean=-20, **relax), "back"),
            K(se + 0.6, H(sit, x=420, s=2.1, lean=-24, yoff=-4, **relax)),
            K(se + 1.4, H(sit, x=420, s=2.1, lean=-18, tilt=-8, **relax)),
            K(T.dur, H(sit, x=420, s=2.1, lean=-24, tilt=6, **relax))]
    cam = [(0, 560, 880, 1.06), (se + 0.2, 560, 880, 1.1), (se + 0.9, 470, 950, 1.45), (T.dur, 470, 955, 1.52)]
    return dict(cam=cam, hero=hero(keys),
                sfx=[(wsd, "whoosh", 0.45), (wbt, "chime", 0.9), (wbt + 0.1, "sparkle", 0.5), (se + 0.9, "deflate", 0.25)])


def b08u(f, cam, t, T, S):
    beanbag(f, cam, 425, HY, 2.1)


def b08o(f, cam, t, T, S):
    wsd, wbt = T.w("suddenly"), T.w("better")
    lvl = 0.15 + 0.8 * WD.smooth((t - wsd) / 1.3) if t > wsd else 0.15
    mood_meter(f, cam, 850, 640, 0.9 * pop(t, 0.0), lvl)
    (hx, hy), (wx, wy) = head_xy(S["hero"], t, cam)
    hearts(f, cam, wx, wy - 40, t, wbt, every=0.4, n=12)
    WD.bubble(f, hx + 150, hy - 170, 230, 120, t, T.E(0) + 0.9, think=True, text="ahh...", size=50)


beat("b08", "ESCAPE", "void", [N("*Suddenly*, you feel *better*.")], b08, under=b08u, over=b08o, music="drive", until=34.0,
     notes=dict(action="He sinks happily into the beanbag, hands behind head; the MOOD meter shoots from red to green; hearts float up; 'ahh...' thought bubble",
                camera="Holds, then pushes in to a close-up of his blissful face", sound="Chime, sparkle, a soft relieved sigh-like deflate"))


# ============================================================================= [34-43] INSTANT RELIEF
def b09(T):
    wp, wr = T.w("procrastination"), T.w("relief")
    tense = dict(arms=(C.ik((-12, 26), -1), C.ik((12, 26), 1)), yoff=-3, brow_angle=-0.8, mouth="grimace", mouth_k=0.6)
    loose = dict(arms=((-30, -16), (30, 16)), happy_eyes=1.0, mouth="smile", mouth_k=0.9, lean=-4)
    keys = [K(0, H(C.stand, look=(0, -1), **tense)),
            K(wp, H(C.stand, look=(0.3, -1), tilt=6, **tense)),
            K(wr - 0.1, H(C.stand, look=(0, -1), tilt=-6, **tense)),
            K(wr + 0.35, H(C.stand, yoff=-12, **loose), "back"),
            K(T.dur, H(C.stand, yoff=-4, tilt=5, **loose))]
    return dict(cam=[(0, 540, 860, 1.14), (wr, 540, 880, 1.14), (T.dur, 540, 900, 1.06)], hero=hero(keys),
                sfx=[(0.0, "whoosh", 0.45), (wp, "pop", 0.6), (wr, "deflate", 0.9), (wr + 0.6, "chime", 0.5)])


def b09o(f, cam, t, T, S):
    wp, wr = T.w("procrastination"), T.w("relief")
    _, (wx, wy) = head_xy(S["hero"], t, cam)
    hand = C.joints(S["hero"].pose(t))
    p = S["hero"].pose(t)
    rh = hand["arms"][1][2] * p["scale"] * cam.z + np.array(cam.S(p["x"], p["y"]))
    if t < wr:
        size = 1.0 + 0.03 * math.sin(t * 7)
        bx, by = 690, 560 + 12 * math.sin(t * 2.5)
    else:
        u = WD.clip01((t - wr) / 0.9)
        size = 1.0 - 0.95 * u
        bx = 690 + 220 * math.sin(u * 9) * u
        by = 560 - 520 * u + 80 * math.cos(u * 11) * u
    balloon(f, cam, bx, by, 1.0, size, t, (rh[0], rh[1]))
    sx, sy = cam.S(540, 300)
    labh(f, cam, "PROCRASTINATION", 540, 270, t, wp, "orange", 60)
    labh(f, cam, "INSTANT RELIEF", 540, 400, t, wr + 0.05, "green", 66)


beat("b09", "RELIEF", "void", [N("That's because *procrastination* gives you *instant emotional relief*.")], b09, over=b09o, music="drive",
     notes=dict(action="He's tense, holding a big red STRESS balloon; on 'relief' it deflates and zips away — his shoulders drop and he smiles",
                camera="Eases out", sound="Deflate on 'relief', soft chime"))


def b10(T):
    wn, wl = T.w("now"), T.w("later")
    keys = [K(0, H(C.think, x=850, s=1.6, look=(-0.8, -1))),
            K(wn - 0.05, H(C.point_left, x=850, s=1.6, facing=-0.4, look=(-1, -0.8), brow_raise=0.8), "back"),
            K(wl, H(C.point_left, x=850, s=1.6, facing=-0.4, look=(-0.6, -1))),
            K(wl + 0.25, H(C.confused, x=850, s=1.6, look=(-0.4, -0.6)), "back"),
            K(T.dur, H(C.confused, x=850, s=1.6, tilt=-10, look=(-0.6, -0.6)))]
    return dict(cam=[(0, 540, 820, 1.12), (T.dur, 560, 840, 1.06)], hero=hero(keys),
                sfx=[(0.0, "whoosh", 0.4), (wn, "impact", 0.5, -0.4), (wn + 0.05, "pop", 0.6, -0.4), (wl, "buzz", 0.4, 0.4)])


def b10o(f, cam, t, T, S):
    wn, wl = T.w("now"), T.w("later")
    if t < wn:
        ang = 4 * math.sin(t * 5)
    else:
        ang = 20 * WD.back((t - wn) / 0.45) + 2.5 * math.sin((t - wn) * 9) * math.exp(-(t - wn) * 2)
    s = pop(t, 0.0, 0.4)
    if s > 0.02:
        scale_balance(f, cam, 470, 640, 0.95 * s, -ang, t)
        brain(f, cam, 470, 470, 0.5 * s, t, look=(-1.0 if t > wn - 0.3 else 0.0, 0.4))
    sx, sy = cam.S(470, 320)
    lab(f, "FEEL GOOD NOW", sx, sy - 10, t, wn + 0.1, "green", 50)


beat("b10", "RELIEF", "void", [N("Your brain chooses feeling good *now* over benefiting *later*.")], b10, over=b10o, music="drive",
     until=43.0, notes=dict(action="A balance scale with a tiny brain on top: NOW (heart) vs LATER (trophy). On 'now' it crashes down to NOW; he points, then shrugs",
                            camera="Slow drift", sound="Impact + pop as the scale tips, buzzer on 'later'"))


# ============================================================================= [43-52] THE TRAP
def b11(T):
    wt, wd, wdi = T.w("trap"), T.w("doesn't"), T.w("disappear")
    happy = dict(arms=(C.ik((-26, -48), -1), C.ik((28, -48), 1)), happy_eyes=1.0, mouth="smile", mouth_k=1.0)
    keys = [K(0, H(sit, x=420, s=2.1, lean=-22, **happy)),
            K(wt - 0.05, H(sit, x=420, s=2.1, lean=-10, eye_size=1.3, brow_raise=1.0, mouth="O", mouth_k=0.8,
                           arms=(C.ik((-26, -48), -1), C.ik((28, -48), 1))), "back"),
            K(T.L(1), H(sit, x=420, s=2.1, lean=-8, look=(1, -0.2), eye_size=1.2, brow_raise=0.6)),
            K(wd - 0.05, H(sit, x=420, s=2.1, lean=-4, look=(1, -0.2), arms=((-34, -26), (60, 60)))),
            K(wd + 0.15, H(sit, x=420, s=2.1, lean=2, look=(1, 0), arms=((-34, -26), (150, 120))), "out"),
            K(wdi + 0.1, H(sit, x=420, s=2.1, lean=-6, look=(1, -0.1), arms=((-34, -26), (40, 30)), eye_size=1.3, mouth="O", mouth_k=0.6)),
            K(T.dur, H(sit, x=420, s=2.1, lean=-8, look=(0.8, 0.3), brow_angle=-1, mouth="frown", mouth_k=0.7))]
    return dict(cam=[(0, 540, 900, 1.12), (wt, 480, 900, 1.3), (T.L(1), 560, 880, 1.15), (T.dur, 560, 880, 1.18)], hero=hero(keys),
                sfx=[(0.0, "scratch", 0.8), (wt, "bass_drop", 0.6), (wd + 0.1, "whoosh", 0.7, 0.6), (wdi, "whoosh", 0.5, 0.6),
                     (wdi + 0.25, "stamp", 0.6, 0.3)])


def b11u(f, cam, t, T, S):
    beanbag(f, cam, 425, HY, 2.1)


def b11o(f, cam, t, T, S):
    wt, wd, wdi = T.w("trap"), T.w("doesn't"), T.w("disappear")
    (hx, hy), _ = head_xy(S["hero"], t, cam)
    PR.spotlight(f, hx, hy + 160, 330, 0.62 * ramp(t, 0.0, 0.3))
    if t > T.L(1) - 0.3:
        x0 = 720
        if t < wd + 0.1:
            x = 1200 - 480 * WD.smooth((t - T.L(1) + 0.3) / 0.5)
            r = -8
        elif t < wdi + 0.05:
            u = WD.smooth((t - wd - 0.1) / 0.35)
            x, r = x0 + 600 * u, -8 + 200 * u
        else:
            u = WD.back((t - wdi - 0.05) / 0.4)
            x, r = x0 + 600 * (1 - u), 192 * (1 - u) - 8 + 4 * math.sin(t * 4)
        task_paper(f, cam, x, 720 + 10 * math.sin(t * 3), 0.85, rot=r)
    labh(f, cam, "THE TRAP", 540, 330, t, wt, "red", 84, rot=-6)


beat("b11", "TRAP", "void", [N("But here's the *trap*:"), N("The task doesn't *disappear*.")], b11, under=b11u, over=b11o, music="thriller",
     gap=0.24, notes=dict(action="Record scratch — spotlight closes in, his smile freezes; 'THE TRAP'. The TO-DO sheet floats back; he swats it away… and it boomerangs right back",
                          camera="Punch-in, then settle", sound="Record scratch, bass drop, swat whoosh, boomerang whoosh + thud"))

COUNT = ["3 DAYS", "2 DAYS", "1 DAY", "TODAY"]


def b12(T):
    wd, wc, ws, ww = T.w("deadline"), T.w("closer"), T.w("stress"), T.w("worse")
    keys = [K(0, H(C.sad, look=(0, -1), brow_raise=0.4)),
            K(wc, H(C.shocked, lean=-8, look=(0, -1)), "back"),
            K(ws + 0.1, H(C.hands_on_head, look=(0, -0.8))),
            K(ww - 0.05, H(C.cringe), "back")]
    for i in range(8):
        tt = ww + 0.2 + i * 0.16
        if tt < T.dur:
            keys.append(K(tt, H(C.cringe, x=540 + (6 if i % 2 else -6), lean=-4 + (3 if i % 2 else -3))))
    keys.append(K(T.dur, H(C.sad, x=540)))
    cam = [(0, 540, 900, 1.06), (ww, 540, 880, 1.22), (T.dur, 540, 870, 1.3)]
    cam = shake_cam(cam, ww, T.dur, amp=7, seed=8)
    step = (wc + 0.6 - wd) / 3
    return dict(cam=cam, hero=hero(keys),
                sfx=[(wd + i * step, "stamp", 0.5) for i in range(4)] + [(ws, "heartbeat", 0.8), (ws + 0.8, "heartbeat", 0.8),
                                                                        (ww, "alarm", 0.7), (ww + 0.9, "heartbeat", 0.9)])


def b12o(f, cam, t, T, S):
    wd, wc, ws, ww = T.w("deadline"), T.w("closer"), T.w("stress"), T.w("worse")
    step = (wc + 0.6 - wd) / 3
    k = 0 if t < wd else min(3, int((t - wd) / step) + 1)
    grow = 0.55 + 0.55 * WD.smooth((t - wd) / (ws - wd + 0.4)) if t > wd else 0.55
    jit = 3 * math.sin(t * 40) * (t > ww)
    calendar(f, cam, 540 + jit, 560, grow * pop(t, 0.0, 0.3), big=COUNT[min(k, 3)] if k else "3 DAYS",
             top="DEADLINE", rot=-3 + 3 * math.sin(t * 2))
    if t > ws - 0.2:
        lvl = 0.25 + 0.75 * WD.smooth((t - ws) / max(0.3, ww - ws + 0.2)) + 0.03 * math.sin(t * 30)
        sx, sy = 540, 185
        if LAND:
            gx, gy = world_of(cam, WD.OUT_W / 2 - 520, 330)
            gauge(f, cam, gx, gy, 0.85 / cam.z * pop(t, ws - 0.2), lvl)
        else:
            vc = cam.v
            gauge(f, cam, vc.cx + (sx - 540) / vc.z, vc.cy + (sy - 960) / vc.z, 0.6 / vc.z * pop(t, ws - 0.2), lvl)
    if t > ws:
        red_vignette(f, 0.25 + 0.5 * WD.smooth((t - ws) / 1.2) + 0.15 * math.sin(t * 10) * (t > ww))


beat("b12", "TRAP", "void", [N("The *deadline* gets closer, *stress* increases, and you feel even *worse*.")], b12, over=b12o,
     music="thriller", until=52.0,
     notes=dict(action="The DEADLINE calendar looms bigger with every word: 3 DAYS → 2 → 1 → TODAY; a STRESS gauge needle climbs into the red; he panics, then trembles",
                camera="Creeping push-in with shake", sound="Stamp per day, heartbeat, alarm on 'worse'"))


# ============================================================================= [52-59] THE FIX
def b13(T):
    ww, wm = T.w("wait"), T.w("motivation")
    keys = [K(0, H(C.sad, look=(0.2, -1))),
            K(T.w("don't") - 0.05, H(C.cross_arms, look=(0, -0.2), brow_angle=0.8, mouth="flat", mouth_k=0.5), "back"),
            K(wm, H(C.confident, look=(0, -0.3)), "back"),
            K(T.dur, H(C.confident, tilt=5, look=(0, -0.3)))]
    return dict(cam=[(0, 540, 880, 1.16), (T.dur, 540, 900, 1.08)], hero=hero(keys),
                sfx=[(ww - 0.5, "whoosh_up", 0.3), (ww, "stamp", 0.7), (ww + 0.05, "buzz", 0.4)])


def b13o(f, cam, t, T, S):
    ww = T.w("wait")
    PR.flash(f, 0.8 * (1 - WD.clip01(t / 0.25)))
    frac = 0.12 + 0.02 * math.sin(t * 3)
    loading_bar(f, cam, 540, 560, 0.95 * pop(t, 0.0, 0.3), t, frac)
    labh(f, cam, "DON'T WAIT", 540, 380, t, ww, "orange", 80, rot=-8)
    WD.mark(f, "x", *cam.S(780, 560), t, ww + 0.05, size=int(56 * LS))


beat("b13", "FIX", "void", [N("So next time, don't *wait* for *motivation*.", speed=FAST)], b13, over=b13o, music="drive", lead=0.08,
     gap=0.22, notes=dict(action="Flash — a MOTIVATION loading bar stuck at 12%; 'DON'T WAIT' slams over it with an X; he stands up straight, hands on hips",
                          camera="Ease out", sound="Rising whoosh, stamp"))


def b14(T):
    wst, wf = T.w("start"), T.w("five")
    keys = []
    for i in range(int(T.dur / 0.18) + 1):
        tt = i * 0.18
        keys.append(K(tt, H(C.stand, y=HY, look=(0.3, 0.9), lean=6, brow_raise=0.3,
                            arms=(C.ik((10, 44), -1), C.ik((22 + (10 if i % 2 else 0), 46), 1)), mouth="smile", mouth_k=0.4)))
    return dict(cam=[(0, 540, 880, 1.1), (T.dur, 540, 860, 1.18)], hero=hero(keys, bob=False),
                sfx=[(0.0, "whoosh", 0.4), (wst, "rec_on", 0.7), (wf, "ticks", 0.5), (wst + 0.2, "page", 0.6)])


def b14o(f, cam, t, T, S):
    wst = T.w("start")
    el = max(0.0, t - wst)
    timer(f, cam, 540, 520, 0.9 * pop(t, wst - 0.1), 300 - el, el / 300 * 20)
    desk(f, cam, 540, HY, 2.0, t, write=el)


beat("b14", "FIX", "void", [N("Just *start* for *five minutes*.", speed=FAST)], b14, over=b14o, music="drive", lead=0.1,
     notes=dict(action="He's at a desk, writing in an open book; a 5:00 timer pops above and starts counting down",
                camera="Slow push-in", sound="Start beep, page, ticking"))


def b15(T):
    wa, wm = T.w("action"), T.w("motivation")
    keys = [K(0, H(C.present, look=(0, -1))),
            K(wa, H(C.point_right, look=(0, -1), arms=((-22, -12), (150, 160))), "back"),
            K(wm - 0.1, H(C.excited, yoff=0), "back"),
            K(wm + 0.2, H(C.excited, yoff=40), "out"),
            K(wm + 0.5, H(C.excited, yoff=0), "in"),
            K(T.dur, H(C.excited, yoff=6))]
    return dict(cam=[(0, 540, 860, 1.1), (T.dur, 540, 880, 1.02)], hero=hero(keys),
                sfx=[(wa, "pop", 0.7), (wa + 0.05, "whoosh_up", 0.4), (wm, "sparkle", 0.6), (wm, "chime", 0.7)])


def b15o(f, cam, t, T, S):
    wa, wm = T.w("action"), T.w("motivation")
    labh(f, cam, "ACTION", 540, 330, t, wa, "orange", 80)
    if t > wa + 0.2:
        u = WD.smooth((t - wa - 0.2) / 0.4)
        X, Y = hud(cam, 540, 395)
        k = cam.z / cam.v.z
        aa = WD.AA((X - 80 * k, Y - 20 * k, X + 80 * k, Y + 170 * k))
        aa.d.line(aa.pts([(X, Y), (X, Y + 120 * u * k)]), fill=INK, width=int(22 * k))
        if u > 0.8:
            aa.d.polygon(aa.pts([(X - 36 * k, Y + 105 * k), (X + 36 * k, Y + 105 * k), (X, Y + 150 * k)]), fill=INK)
        aa.done(f)
    labh(f, cam, "MOTIVATION", 540, 610, t, wm, "green", 80)
    PR.burst(f, *hud(cam, 540, 610), t, wm + 0.05, YEL)


beat("b15", "FIX", "void", [N("Sometimes, *action* comes before *motivation*.", speed=FAST)], b15, over=b15o, music="drive", lead=0.1,
     until=59.0, notes=dict(action="ACTION appears, an arrow draws down to MOTIVATION; he points up, then jumps for joy",
                            camera="Ease out to finish", sound="Pop, rising whoosh, sparkle + chime"))
