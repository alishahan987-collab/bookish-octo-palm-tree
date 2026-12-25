"""
Thumbnail for Episode 2 (procrastination). Code-drawn, same art style as the video.
Idea (curiosity gap): he's blissfully scrolling while a DEADLINE: TODAY calendar looms behind him,
the headline says YOU'RE NOT LAZY -- so the viewer asks "then what is it?"; a sweating brain hints at the answer.

python3 thumbnail_ep02.py  ->  episodes/ep02_procrastination/thumbnail_1920x1080.jpg (+ 1280x720)
"""
import math
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import character as C
import world as WD
import ep02_procrastination as E

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "episodes", "ep02_procrastination")
FONT_BLACK = os.path.join(HERE, "fonts", "Poppins-Black.ttf")
K = 2                                   # supersampling factor
W, H = 1920 * K, 1080 * K
FLOOR = 965
INK, RED, YEL, ORG = (22, 22, 26), (226, 64, 56), (255, 210, 63), (244, 126, 36)


class TC:
    """Minimal camera: thumbnail pixels -> supersampled canvas."""
    def __init__(self):
        self.z, self.cx, self.cy = K, 0, 0
        self.v = self

    def S(self, x, y):
        return x * K, y * K


def soft(img, cx, cy, rx, ry, color, alpha):
    small = Image.new("L", (W // 16, H // 16), 0)
    ImageDraw.Draw(small).ellipse([(cx - rx) * K / 16, (cy - ry) * K / 16, (cx + rx) * K / 16, (cy + ry) * K / 16], fill=alpha)
    mask = small.filter(ImageFilter.GaussianBlur(9)).resize((W, H), Image.BILINEAR)
    img.paste(Image.new("RGBA", (W, H), color + (255,)), (0, 0), mask)


def background():
    t = np.linspace(0, 1, H)[:, None, None]
    top, bot = np.array([253, 247, 236]), np.array([243, 229, 206])
    arr = (top * (1 - t) + bot * t).repeat(W, axis=1).astype(np.uint8)
    img = Image.fromarray(arr, "RGB").convert("RGBA")
    soft(img, 1400, 430, 620, 420, (255, 252, 245), 200)          # light behind the headline
    soft(img, 330, 360, 360, 330, (255, 196, 176), 170)           # warning glow behind the deadline
    d = ImageDraw.Draw(img)
    d.rectangle([0, FLOOR * K, W, H], fill=(236, 219, 192))
    d.line([(0, FLOOR * K), (W, FLOOR * K)], fill=(214, 192, 160), width=3 * K)
    for y in (FLOOR + 48, FLOOR + 96):
        d.line([(0, y * K), (W, y * K)], fill=(229, 210, 182), width=2 * K)
    return img


def text_layer(img, xy, s, size, fill, font=FONT_BLACK, anchor="ls", shadow=(0, 0, 0, 40), sh=(5, 7), rot=0.0, stroke=0, sf=INK):
    f = WD.font(font, size * K)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    x, y = xy[0] * K, xy[1] * K
    if shadow:
        d.text((x + sh[0] * K, y + sh[1] * K), s, font=f, fill=shadow, anchor=anchor, stroke_width=stroke * K, stroke_fill=shadow)
    d.text((x, y), s, font=f, fill=fill, anchor=anchor, stroke_width=stroke * K, stroke_fill=sf)
    if rot:
        layer = layer.rotate(rot, center=(x, y), resample=Image.BICUBIC)
    img.alpha_composite(layer)


def fit(s, font, max_w, start):
    size = start
    while WD.font(font, size).getlength(s) > max_w and size > 20:
        size -= 2
    return size


def sticker_box(img, cx, cy, s, size, rot):
    """'LAZY' in a red sticker with a hard ink shadow."""
    f = WD.font(FONT_BLACK, size * K)
    bb = f.getbbox(s, anchor="mm")
    pw, ph = (bb[2] - bb[0]) / K + 70, (bb[3] - bb[1]) / K + 56
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    X, Y = cx * K, cy * K
    r = 30 * K
    d.rounded_rectangle([X - pw / 2 * K + 14 * K, Y - ph / 2 * K + 16 * K, X + pw / 2 * K + 14 * K, Y + ph / 2 * K + 16 * K], r, fill=INK)
    d.rounded_rectangle([X - pw / 2 * K, Y - ph / 2 * K, X + pw / 2 * K, Y + ph / 2 * K], r, fill=RED, outline=INK, width=8 * K)
    d.text((X, Y + 4 * K), s, font=f, fill=(255, 255, 255), anchor="mm")
    layer = layer.rotate(rot, center=(X, Y), resample=Image.BICUBIC)
    img.alpha_composite(layer)
    return pw, ph


def brain(img, cam, x, y, s):
    """Side-view cartoon brain (wavy outline + folds), sweating, eyes on the stickman."""
    v = E.V(img, cam, x, y, 170, s)
    PINK, DP = (248, 170, 190), (214, 108, 140)
    pts = []
    for k in range(120):
        a = 2 * math.pi * k / 120
        r = 1 + 0.06 * math.sin(9 * a) + 0.03 * math.sin(5 * a + 1)
        pts.append((118 * r * math.cos(a), 84 * r * math.sin(a) - 6 * math.cos(a)))
    v.poly(pts, PINK, INK, 7)
    v.poly([(36, 66), (62, 112), (86, 110), (72, 60)], PINK, INK, 6)                 # brain stem
    v.poly(pts, PINK, None)
    for q in ([(-92, -20), (-62, -44), (-28, -30), (6, -52), (40, -36)], [(-70, 14), (-40, -2), (-10, 14)],
              [(30, -6), (60, 8), (92, -8)], [(-40, 46), (-6, 34), (26, 50), (56, 40)], [(-100, 30), (-82, 44)],
              [(60, -60), (82, -40), (100, -46)]):
        v.line([tuple(map(float, pnt)) for pnt in E.PR.catmull(q, 8)], DP, 6)
    for ex in (-34, 4):
        v.ell(ex, 0, 19, 23, (255, 255, 255), INK, 5)
        v.ell(ex - 8, 3, 8.5, 10, INK, None)
    v.line([(-52, -34), (-20, -28)], INK, 6)
    v.line([(-10, -28), (20, -36)], INK, 6)
    v.ell(-14, 40, 14, 7, (90, 40, 50), INK, 4)
    for (sx, sy, sz) in ((104, -60, 15), (124, -20, 11)):
        v.poly([(sx, sy - 2.2 * sz), (sx + sz, sy), (sx, sy + sz), (sx - sz, sy)], (120, 196, 255), INK, 4)
    v.done()


def arrow(img, pts, w=9, col=INK):
    aa = WD.AA((0, 0, W, H))
    P = E.PR.catmull(pts)
    aa.d.line(aa.pts([(x * K, y * K) for x, y in P]), fill=col, width=w * K * 2, joint="curve")
    (x1, y1), (x0, y0) = P[-1], P[-3]
    a = math.atan2(y1 - y0, x1 - x0)
    head = [(x1 + 6 * math.cos(a), y1 + 6 * math.sin(a)),
            (x1 - 38 * math.cos(a - 0.5), y1 - 38 * math.sin(a - 0.5)),
            (x1 - 38 * math.cos(a + 0.5), y1 - 38 * math.sin(a + 0.5))]
    aa.d.polygon(aa.pts([(x * K, y * K) for x, y in head]), fill=col)
    aa.done(img)


def main():
    img = background()
    cam = TC()

    # left: the deadline looms while he scrolls, oblivious
    E.clock(img, cam, 880, 165, 0.7, 0.0, 0.0)
    E.calendar(img, cam, 225, 345, 1.18, top="DEADLINE", big="TODAY", rot=-8)
    E.beanbag(img, cam, 725, FLOOR, 3.1)
    p = E.sit_phone(x=720, y=FLOOR, scale=3.1, eyes=0.62, mouth="smile", mouth_k=0.55, brow_raise=0.15, tilt=-6)
    j = C.joints(p)
    hand = j["arms"][1][2] * p["scale"] + np.array([p["x"], p["y"]])
    soft(img, hand[0], hand[1] - 30, 120, 120, (214, 238, 255), 150)      # screen glow on his face
    body, (ox, oy) = C.render(p, p["scale"] * K)
    WD.paste(img, body, p["x"] * K + ox, p["y"] * K + oy)

    # right: the headline
    x0, maxw = 1060, 800
    f = WD.font(WD.FONT_XB, 38)
    bw = f.getlength("EXPLAINED IN UNDER 1 MIN") + 70
    bl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bl)
    bx, by = x0, 70
    bd.rounded_rectangle([bx * K, by * K, (bx + bw + 52) * K, (by + 66) * K], 33 * K, fill=YEL, outline=INK, width=5 * K)
    bd.ellipse([(bx + 18) * K, (by + 15) * K, (bx + 54) * K, (by + 51) * K], outline=INK, width=5 * K)
    bd.line([((bx + 36) * K, (by + 22) * K), ((bx + 36) * K, (by + 34) * K), ((bx + 45) * K, (by + 38) * K)], fill=INK, width=5 * K)
    bd.text(((bx + 72) * K, (by + 35) * K), "EXPLAINED IN UNDER 1 MIN", font=WD.font(WD.FONT_XB, 38 * K), fill=INK, anchor="lm")
    img.alpha_composite(bl)

    s1 = fit("YOU'RE NOT", FONT_BLACK, maxw, 170)
    text_layer(img, (x0 - 6, 330), "YOU'RE NOT", s1, INK)
    sticker_box(img, x0 + 300, 470, "LAZY", 200, 4)
    text_layer(img, (x0 + 40, 700), "so why can't you start?", 70, ORG, font=WD.FONT_HAND, shadow=(0, 0, 0, 30), sh=(3, 4), rot=3)

    # the real culprit: a sweating brain, hiding at the floor line
    brain(img, cam, 1650, 860, 1.2)
    arrow(img, [(1420, 735), (1500, 760), (1555, 800), (1575, 818)])

    # gentle vignette for focus
    vig = Image.new("L", (W // 16, H // 16), 0)
    ImageDraw.Draw(vig).rectangle([0, 0, W // 16, H // 16], outline=90, width=6)
    vig = vig.filter(ImageFilter.GaussianBlur(10)).resize((W, H), Image.BILINEAR)
    img.paste(Image.new("RGBA", (W, H), (60, 40, 20, 255)), (0, 0), vig.point(lambda v: v // 3))

    out = img.convert("RGB").resize((1920, 1080), Image.LANCZOS)
    os.makedirs(OUT, exist_ok=True)
    out.save(os.path.join(OUT, "thumbnail_1920x1080.jpg"), quality=92, optimize=True)
    out.resize((1280, 720), Image.LANCZOS).save(os.path.join(OUT, "thumbnail_1280x720.jpg"), quality=92, optimize=True)
    print("saved", OUT)


if __name__ == "__main__":
    main()
