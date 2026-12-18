"""
Thumbnail for Episode 4 (why we hate our own recorded voice) - v3, classy.
Deep navy, warm cream serif type, one muted-gold accent, lots of space. A calm stickman listens; a thin gold
sound line leaves him and splits into 'what you hear' (rich, gold) and 'what they hear' (quiet, cream).
Headline (curiosity): You've never heard / your real voice.
python3 thumbnail_ep04.py -> episodes/ep04_own_voice/thumbnail_1920x1080.jpg (+ 1280x720)
"""
import math
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import character as C
import world as WD
import thumbnail_ep02 as T2

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "episodes", "ep04_own_voice")
SERIF = os.path.join(HERE, "fonts", "DMSerifDisplay-Regular.ttf")
SERIF_I = os.path.join(HERE, "fonts", "DMSerifDisplay-Italic.ttf")
K, W, H = T2.K, T2.W, T2.H
NAVY0, NAVY1 = (12, 18, 34), (24, 34, 58)
CREAM, GOLD, MUTED = (246, 238, 222), (214, 176, 104), (150, 160, 184)


def background():
    t = np.linspace(0, 1, W)[None, :, None]
    img = Image.fromarray((np.array(NAVY1) * (1 - t) + np.array(NAVY0) * t).repeat(H, axis=0).astype(np.uint8), "RGB").convert("RGBA")
    T2.soft(img, 1420, 560, 520, 460, (60, 74, 110), 150)            # soft spotlight behind him
    vig = Image.new("L", (W // 16, H // 16), 0)                         # gentle vignette
    ImageDraw.Draw(vig).rectangle([0, 0, W // 16 - 1, H // 16 - 1], outline=160, width=5)
    vig = vig.filter(ImageFilter.GaussianBlur(9)).resize((W, H), Image.BILINEAR)
    img.paste(Image.new("RGBA", (W, H), (4, 6, 14, 255)), (0, 0), vig.point(lambda v: v // 2))
    rng = np.random.default_rng(1)                                      # fine film grain
    g = (rng.normal(0, 5, (H // 2, W // 2))).clip(-12, 12)
    grain = Image.fromarray((128 + g).astype(np.uint8), "L").resize((W, H))
    img = Image.blend(img, Image.merge("RGBA", (grain, grain, grain, Image.new("L", (W, H), 255))), 0.035)
    return img


def text(img, xy, s, font, size, fill, anchor="ls", tracking=0):
    f = WD.font(font, size * K)
    d = ImageDraw.Draw(img)
    x, y = xy[0] * K, xy[1] * K
    if not tracking:
        d.text((x, y), s, font=f, fill=fill, anchor=anchor)
        return f.getlength(s) / K
    for ch in s:
        d.text((x, y), ch, font=f, fill=fill, anchor=anchor)
        x += f.getlength(ch) + tracking * K
    return x / K - xy[0]


def line(img, pts, col, w, alpha=255):
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(L).line([(x * K, y * K) for x, y in pts], fill=col + (alpha,), width=int(w * K), joint="curve")
    img.alpha_composite(L)


def main():
    img = background()
    # calm, curious stickman with his phone held to his ear
    p = C.P(x=1460, y=990, scale=2.7, facing=-0.35, arms=((-22, -12), C.ik((-30, -40), -1) if False else C.ik((31, -40), 1)),
            prop="phone", look=(-0.7, -0.1), brow_raise=0.35, tilt=-6)
    body, (ox, oy) = C.render(p, p["scale"] * K)
    WD.paste(img, body, p["x"] * K + ox, p["y"] * K + oy)
    # floor hairline
    line(img, [(1160, 992), (1760, 992)], MUTED, 2, 120)

    # one thin sound line leaves his head and splits in two
    j = C.joints(p)
    hx, hy = j["head"] * p["scale"] + np.array([p["x"], p["y"]])
    sx, sy = hx - 90, hy + 10
    split = (1000, 680)
    base = [(sx - (sx - split[0]) * u, sy + (split[1] - sy) * u) for u in np.linspace(0, 1, 30)]
    line(img, base, CREAM, 2.5, 200)
    rich = [(split[0] - u * 300, split[1] - 40 * u + 34 * math.sin(u * 26) * (0.4 + 0.6 * u)) for u in np.linspace(0, 1, 160)]
    thin = [(split[0] - u * 300, split[1] + 70 * u + 9 * math.sin(u * 40)) for u in np.linspace(0, 1, 160)]
    line(img, rich, GOLD, 4)
    line(img, thin, MUTED, 2.5)
    text(img, (640, 600), "WHAT YOU HEAR", WD.FONT_B, 22, GOLD, tracking=4)
    text(img, (640, 800), "WHAT THEY HEAR", WD.FONT_B, 22, MUTED, tracking=4)

    # headline
    text(img, (120, 250), "You've never heard", SERIF, 104, CREAM)
    text(img, (120, 380), "your real voice.", SERIF_I, 116, GOLD)
    line(img, [(124, 430), (330, 430)], GOLD, 3)
    text(img, (124, 930), "THE SCIENCE OF YOUR RECORDED VOICE", WD.FONT_B, 26, MUTED, tracking=5)

    out = img.convert("RGB").resize((1920, 1080), Image.LANCZOS)
    os.makedirs(OUT, exist_ok=True)
    out.save(os.path.join(OUT, "thumbnail_1920x1080.jpg"), quality=93, optimize=True)
    out.resize((1280, 720), Image.LANCZOS).save(os.path.join(OUT, "thumbnail_1280x720.jpg"), quality=93, optimize=True)
    print("saved", OUT)


if __name__ == "__main__":
    main()
