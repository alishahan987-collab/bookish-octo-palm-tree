"""Shared motion-graphics kit (vector layer, labels, camera helpers, brain, etc.) used by episodes from ep03 on."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import character as C
import world as WD
import props as PR

INK = (22, 22, 26)
RED, YEL, GRN, BLU, ORG = (226, 64, 56), (255, 210, 63), (44, 170, 100), (64, 156, 255), (244, 126, 36)
PAPER, PINK, DPINK = (255, 253, 247), (248, 170, 190), (214, 110, 142)
WHITE = (255, 255, 255)
LAND = WD.LANDSCAPE
LS = 0.8 if LAND else 1.0

def pop(t, at, d=0.35):
    return 0.0 if t < at else WD.back((t - at) / d)


def ramp(t, at, d=0.3):
    return WD.smooth((t - at) / d) if t > at else 0.0


def lab(frame, text, x, y, t, at, style="dark", size=54, until=None, rot=0):
    WD.draw_label(frame, text, x, y, t, at, until=until, style=style, size=int(size * LS), rot=rot)


def hud(cam, x, y):
    """A position given in vertical-frame screen pixels, mapped to the current frame (identity when vertical)."""
    v = cam.v
    X, Y = cam.S(v.cx + (x - 540) / v.z, v.cy + (y - 960) / v.z)
    return X, (max(Y, 64.0) if LAND else Y)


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


# ----------------------------------------------------------------------------- shared from episode 3 on
class _Id:
    z = 1.0

    def S(self, x, y):
        return x, y


IDCAM = _Id()


class VS(V):
    """Vector layer at a screen position (for things attached to a character)."""

    def __init__(self, frame, X, Y, R, k, rot=0.0, alpha=1.0):
        self.frame, self.alpha = frame, alpha
        self.X, self.Y, self.k = X, Y, k
        self.c, self.sn = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        r = R * k + 14
        self.aa = WD.AA((X - r, Y - r, X + r, Y + r))
        self.d = self.aa.d


def hand_screen(track, t, cam, side=1):
    p = track.pose(t)
    j = C.joints(p)
    X, Y = cam.S(p["x"], p["y"])
    h = j["arms"][side][2] * p["scale"] * cam.z
    return X + h[0], Y + h[1]


def hero_track(keys, walks=(), bob=True, seed=1):
    """Hero performance with in-between 'alive' keys so he is never frozen."""
    keys = sorted(keys, key=lambda k: k[0])
    if bob:
        extra = []
        for i, ((t0, p0, _), (t1, p1, _)) in enumerate(zip(keys[:-1], keys[1:])):
            n = int((t1 - t0) / 0.5)
            for j in range(1, n):
                u = j / n
                m = C.blend(p0, p1, u)
                sg = 1 if (i + j) % 2 else -1
                m["lean"] += 2.0 * sg
                m["tilt"] -= 3.0 * sg
                extra.append((t0 + (t1 - t0) * u, m, "io"))
        keys = sorted(keys + extra, key=lambda k: k[0])
    return C.Track(keys, walks, seed=seed)


def npc(keys, walks=(), seed=7):
    return C.Track(sorted(keys, key=lambda k: k[0]), walks, seed=seed)


def hud_scale(cam):
    """Size factor for things placed with hud() (1 in vertical, smaller in 16:9)."""
    return cam.z / cam.v.z
