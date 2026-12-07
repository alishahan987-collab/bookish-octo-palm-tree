"""
Thumbnail for Episode 5 (why you can't stop scrolling) — classy.
Charcoal, cream serif, one coral accent. The stickman, small, looks up at a giant phone whose feed runs off the frame.
python3 thumbnail_ep05.py -> episodes/ep05_scrolling/thumbnail_1920x1080.jpg (+ 1280x720)
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import character as C
import world as WD
import thumbnail_ep02 as T2
from thumbnail_ep04 import text, line, SERIF, SERIF_I

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "episodes", "ep05_scrolling")
K, W, H = T2.K, T2.W, T2.H
BG0, BG1 = (14, 14, 18), (34, 34, 42)
CREAM, CORAL, MUTED = (244, 236, 222), (255, 112, 92), (150, 150, 162)


def main():
    t = np.linspace(0, 1, W)[None, :, None]
    img = Image.fromarray((np.array(BG1) * (1 - t) + np.array(BG0) * t).repeat(H, axis=0).astype(np.uint8), "RGB").convert("RGBA")
    T2.soft(img, 1400, 520, 480, 520, (70, 74, 96), 150)
    T2.soft(img, 1400, 300, 260, 420, (120, 150, 230), 60)            # screen glow

    # giant phone running off the top of the frame
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)
    px0, px1 = 1220, 1580
    d.rounded_rectangle([px0 * K, -200 * K, px1 * K, 860 * K], 60 * K, fill=(30, 32, 40), outline=(70, 74, 88), width=6 * K)
    d.rounded_rectangle([(px0 + 22) * K, -180 * K, (px1 - 22) * K, 836 * K], 44 * K, fill=(236, 240, 250))
    y = 800
    k = 0
    while y > -200:
        h = 150 + 40 * (k % 3)
        d.rounded_rectangle([(px0 + 44) * K, (y - h) * K, (px1 - 44) * K, (y - 14) * K], 22 * K, fill=(255, 255, 255))
        d.ellipse([(px0 + 64) * K, (y - h + 20) * K, (px0 + 104) * K, (y - h + 60) * K], fill=[CORAL, (120, 150, 240), (250, 196, 80)][k % 3])
        d.rounded_rectangle([(px0 + 120) * K, (y - h + 30) * K, (px0 + 260) * K, (y - h + 44) * K], 7 * K, fill=(214, 218, 230))
        d.rounded_rectangle([(px0 + 64) * K, (y - h + 76) * K, (px1 - 64) * K, (y - 34) * K], 14 * K, fill=(226, 232, 246))
        y -= h + 6
        k += 1
    fade = Image.new("L", (W, H), 0)
    ImageDraw.Draw(fade).rectangle([0, 0, W, 260 * K], fill=255)
    fade = fade.filter(ImageFilter.GaussianBlur(120 * K))
    img.alpha_composite(L)
    img.paste(Image.new("RGBA", (W, H), BG1 + (255,)), (0, 0), fade.point(lambda v: int(v * 0.85)))
    line(img, [(1660, 140), (1660, 700)], CORAL, 4)                    # endless scroll arrow
    line(img, [(1660, 140), (1640, 176)], CORAL, 4)
    line(img, [(1660, 140), (1680, 176)], CORAL, 4)

    # small stickman looking up at it, phone in hand (soft spotlight so his lines read)
    T2.soft(img, 1040, 780, 230, 330, (150, 150, 172), 190)
    T2.soft(img, 1040, 1000, 260, 40, (190, 190, 210), 120)
    p = C.P(x=1040, y=1000, scale=2.0, facing=0.45, look=(0.8, -1.0), arms=((-22, -12), C.ik((20, -24), 1)), prop="phone",
            brow_raise=0.6, eye_size=1.2)
    body, (ox, oy) = C.render(p, p["scale"] * K)
    WD.paste(img, body, p["x"] * K + ox, p["y"] * K + oy)
    line(img, [(860, 1002), (1700, 1002)], MUTED, 2, 110)

    text(img, (120, 300), "Why you can't", SERIF, 112, CREAM)
    text(img, (120, 440), "stop scrolling.", SERIF_I, 124, CORAL)
    line(img, [(124, 490), (330, 490)], CORAL, 3)
    text(img, (124, 930), "IT'S NOT YOU. IT'S THE DESIGN.", WD.FONT_B, 26, MUTED, tracking=5)

    out = img.convert("RGB").resize((1920, 1080), Image.LANCZOS)
    os.makedirs(OUT, exist_ok=True)
    out.save(os.path.join(OUT, "thumbnail_1920x1080.jpg"), quality=93, optimize=True)
    out.resize((1280, 720), Image.LANCZOS).save(os.path.join(OUT, "thumbnail_1280x720.jpg"), quality=93, optimize=True)
    print("saved")


if __name__ == "__main__":
    main()
