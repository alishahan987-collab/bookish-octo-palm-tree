"""Retention kit (ep14+, creator request). Standard features every new episode can switch on from its own file:

  PROGRESS = dict(steps=[(shot, "label"), ...], until=shot)    numbered tracker that fills in, top of frame
  COMMENT_CTA = dict(word="TIME", shot=N, line="and I'll ...")  animated 'Comment WORD' bubble during that shot
  AUTO_WHOOSH = True                                            soft whoosh on every hard cut (skips fades/busy cuts)
  REVEALS = [shot, ...]                                         riser into the shot + a short music drop on the cut
  CINE["dof"] = dict(max=6)                                     depth of field: set softly blurs as the camera pushes in
                                                                (opt a set out with CINE_ENV[env]["dof"] = None)

Shot numbers are 1-based like the rest of the episode files. Drawn after the cinematic pass and before captions.
"""
import math
from PIL import Image, ImageDraw, ImageFilter
import world as WD

LAND = WD.LANDSCAPE


class _L:
    """Screen-space 2x supersampled overlay layer."""
    def __init__(self, size):
        self.size = size
        self.im = Image.new("RGBA", (size[0] * 2, size[1] * 2), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)

    def rr(self, x0, y0, x1, y1, r, fill, outline=None, width=0):
        self.d.rounded_rectangle([x0 * 2, y0 * 2, x1 * 2, y1 * 2], int(r * 2), fill=fill, outline=outline, width=int(width * 2))

    def ell(self, x0, y0, x1, y1, fill, outline=None, width=0):
        self.d.ellipse([x0 * 2, y0 * 2, x1 * 2, y1 * 2], fill=fill, outline=outline, width=int(width * 2))

    def line(self, pts, col, w):
        self.d.line([(x * 2, y * 2) for x, y in pts], fill=col, width=int(w * 2), joint="curve")

    def poly(self, pts, fill):
        self.d.polygon([(x * 2, y * 2) for x, y in pts], fill=fill)

    def text(self, s, x, y, size, fill, anchor="mm"):
        self.d.text((x * 2, y * 2), s, font=WD.font(WD.FONT_XB, int(size * 2)), fill=fill, anchor=anchor)

    def tw(self, s, size):
        return self.d.textlength(s, font=WD.font(WD.FONT_XB, int(size * 2))) / 2

    def onto(self, frame, alpha=1.0):
        lay = self.im.resize(self.size, Image.LANCZOS)
        if alpha < 1:
            lay.putalpha(lay.getchannel("A").point(lambda p: int(p * alpha)))
        frame.alpha_composite(lay)


def _ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


# ----------------------------------------------------------------------------- depth of field
_BASE_Z = WD.landscape_cam(WD.Cam()).z if LAND else 1.0


def dof(frame, cam, cs):
    """Blur the set (call before characters are drawn) by how far the camera has pushed in."""
    d = cs.get("dof") if cs else None
    if not d:
        return frame
    z = cam.z / _BASE_Z               # real on-screen push-in, same scale in 9:16 and 16:9
    z0, full = (d.get("z0_land", 1.04), d.get("full_land", 0.12)) if LAND else (d.get("z0", 1.2), d.get("full", 0.35))
    r = d.get("max", 6.0) * _ease((z - z0) / max(0.02, full))
    if r < 0.4:
        return frame
    w, h = frame.size
    k = 3
    small = frame.resize((w // k, h // k), Image.BILINEAR).filter(ImageFilter.GaussianBlur(r / k))
    return small.resize((w, h), Image.BILINEAR)


# ----------------------------------------------------------------------------- progress tracker
def _step_at(prog, shot):
    cur = -1
    for i, (s, _) in enumerate(prog["steps"]):
        if shot >= s:
            cur = i
    return cur


def progress(frame, ep, bi, t):
    prog = getattr(ep, "PROGRESS", None)
    if not prog:
        return
    shot = bi + 1
    first, last = prog["steps"][0][0], prog.get("until", 10 ** 6)
    if shot < first or shot > last:
        return
    b = ep.BEATS[bi]
    cur = _step_at(prog, shot)
    fresh = shot == prog["steps"][cur][0]                 # this shot starts a new step: animate the fill
    a_in = _ease(t / 0.35) if (shot == first) else 1.0
    a_out = _ease((b.dur - t) / 0.35) if shot == last else 1.0
    alpha = min(a_in, a_out)
    n = len(prog["steps"])
    sc = 0.8 if LAND else 1.0
    gap, R = 74 * sc, 22 * sc
    W = WD.OUT_W
    x0 = W / 2 - gap * (n - 1) / 2
    y = (44 if LAND else 70) * sc + R
    v = _L(frame.size)
    v.rr(x0 - R - 18 * sc, y - R - 10 * sc, x0 + gap * (n - 1) + R + 18 * sc, y + R + 10 * sc, R + 10 * sc, (20, 20, 24, 150))
    for i in range(n):
        x = x0 + gap * i
        if i < n - 1:
            fill = 1.0 if i < cur else 0.0
            v.line([(x + R, y), (x + gap - R, y)], (255, 255, 255, 70), 5 * sc)
            if fill > 0:
                v.line([(x + R, y), (x + R + (gap - 2 * R) * fill, y)], (255, 206, 84, 255), 5 * sc)
        k = 1.0
        if i == cur and fresh:
            k = 1 + 0.35 * math.sin(math.pi * min(1.0, t / 0.45)) if t < 0.45 else 1.0
        rr = R * k
        if i < cur:
            v.ell(x - rr, y - rr, x + rr, y + rr, (255, 206, 84, 255))
            v.text(str(i + 1), x, y, 26 * sc, (40, 30, 10, 255))
        elif i == cur:
            v.ell(x - rr - 4, y - rr - 4, x + rr + 4, y + rr + 4, (255, 255, 255, 255))
            v.ell(x - rr, y - rr, x + rr, y + rr, (255, 206, 84, 255))
            v.text(str(i + 1), x, y, 28 * sc, (40, 30, 10, 255))
        else:
            v.ell(x - rr, y - rr, x + rr, y + rr, (255, 255, 255, 40), outline=(255, 255, 255, 170), width=3)
            v.text(str(i + 1), x, y, 26 * sc, (255, 255, 255, 200))
    lab = prog["steps"][cur][1]
    if lab:
        la = _ease(t / 0.3) if fresh else 1.0
        tw = v.tw(lab.upper(), 24 * sc) + 34 * sc
        yy = y + R + 34 * sc
        v.rr(W / 2 - tw / 2, yy - 20 * sc, W / 2 + tw / 2, yy + 20 * sc, 20 * sc, (255, 206, 84, int(235 * la)))
        v.text(lab.upper(), W / 2, yy, 24 * sc, (40, 30, 10, int(255 * la)))
    v.onto(frame, alpha)


# ----------------------------------------------------------------------------- comment call-to-action
def comment_cta(frame, ep, bi, t):
    c = getattr(ep, "COMMENT_CTA", None)
    if not c or bi + 1 != c["shot"]:
        return
    b = ep.BEATS[bi]
    t0 = c.get("at", 0.2)
    if t < t0:
        return
    u = t - t0
    pop = 1 + 0.18 * math.sin(math.pi * min(1.0, u / 0.35)) if u < 0.35 else 1 + 0.03 * math.sin(u * 6)
    a = _ease(u / 0.25) * _ease((b.dur - t) / 0.3)
    sc = (0.85 if LAND else 1.0) * pop
    W, H = WD.OUT_W, WD.OUT_H
    cx, cy = W / 2, (H * 0.30 if LAND else 560)
    word = c["word"].upper()
    line = c.get("line", "")
    v = _L(frame.size)
    fs = 54 * sc
    w1, w2 = v.tw("COMMENT", fs), v.tw(word, fs)
    pad = 18 * sc
    bw = w1 + w2 + 3 * pad + 2 * pad + 40 * sc
    if line:
        bw = max(bw, v.tw(line, 30 * sc) + 80 * sc)
    bh = (190 if line else 140) * sc
    v.rr(cx - bw / 2 + 8, cy - bh / 2 + 10, cx + bw / 2 + 8, cy + bh / 2 + 10, 34 * sc, (0, 0, 0, 90))
    v.poly([(cx - 70 * sc, cy + bh / 2 - 6), (cx - 18 * sc, cy + bh / 2 - 6), (cx - 90 * sc, cy + bh / 2 + 54 * sc)], (20, 20, 24, 255))
    v.rr(cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2, 34 * sc, (255, 255, 255, 255), outline=(20, 20, 24, 255), width=6)
    v.poly([(cx - 62 * sc, cy + bh / 2 - 8), (cx - 26 * sc, cy + bh / 2 - 8), (cx - 78 * sc, cy + bh / 2 + 38 * sc)], (255, 255, 255, 255))
    ty = cy - (26 if line else 0) * sc
    xl = cx - (w1 + w2 + 3 * pad) / 2
    v.text("COMMENT", xl, ty, fs, (20, 20, 24, 255), anchor="lm")
    xw = xl + w1 + pad
    v.rr(xw, ty - 40 * sc, xw + w2 + 2 * pad, ty + 40 * sc, 16 * sc, (255, 206, 84, 255))
    v.text(word, xw + pad, ty, fs, (20, 20, 24, 255), anchor="lm")
    if line:
        v.text(line, cx, cy + 52 * sc, 30 * sc, (90, 90, 100, 255))
    v.onto(frame, a)


def overlays(frame, ep, bi, t):
    progress(frame, ep, bi, t)
    comment_cta(frame, ep, bi, t)


# ----------------------------------------------------------------------------- audio
def audio_events(ep):
    """Extra (time, sfx, gain) events and music drops from AUTO_WHOOSH / REVEALS."""
    ev, drops = [], []
    B = ep.BEATS
    if getattr(ep, "AUTO_WHOOSH", False):
        for i, b in enumerate(B[1:], 1):
            if b.trans == "fade" or i + 1 in getattr(ep, "REVEALS", []):
                continue
            if any(it[0] < 0.18 for it in b.S.get("sfx", [])):
                continue
            ev.append((b.start - 0.22, "whoosh", 0.32))
    for s in getattr(ep, "REVEALS", []):
        b = B[s - 1]
        ev.append((b.start - 1.55, "riser", 0.55))
        drops.append((b.start - 0.32, b.start + 0.02))
    return ev, drops
