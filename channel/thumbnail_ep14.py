"""
Thumbnail for Episode 14 (Why your brain replays embarrassing moments at 3 AM). Moonlit bedroom: the stickman wide awake,
his cringe memory projected on the wall above him (you waving at someone who was waving at the person BEHIND you).
Topic obvious: '3 AM' + 'CRINGE?'. Hook sticker: 'IT'S NOT YOUR FAULT'.
python3 thumbnail_ep14.py -> episodes/ep14_cringe_3am/thumbnail_1920x1080.jpg (+ 1280x720)
"""
import math
import os
os.environ["ORIENT"] = "landscape"
from PIL import Image, ImageDraw, ImageFilter  # noqa: E402

import character as C  # noqa: E402
import world as WD  # noqa: E402
import envs14  # noqa: E402
import thumbnail_ep02 as T2  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "episodes", "ep14_cringe_3am")
K, W, H = T2.K, T2.W, T2.H
INK = (24, 24, 30)


def actor(img, pose):
    body, (ox, oy) = C.render(pose, pose["scale"] * K)
    WD.paste(img, body, pose["x"] * K + ox, pose["y"] * K + oy)


def stick(d, x, y, s, col, wave_side, behind=False):
    w = int(7 * s * K)
    d.ellipse([x - 24 * s * K, y - 144 * s * K, x + 24 * s * K, y - 96 * s * K], outline=col, width=w)
    d.line([(x, y - 96 * s * K), (x, y - 20 * s * K)], fill=col, width=w)
    d.line([(x, y - 20 * s * K), (x - 22 * s * K, y + 40 * s * K)], fill=col, width=w)
    d.line([(x, y - 20 * s * K), (x + 22 * s * K, y + 40 * s * K)], fill=col, width=w)
    d.line([(x, y - 80 * s * K), (x - wave_side * 30 * s * K, y - 40 * s * K)], fill=col, width=w)
    d.line([(x, y - 80 * s * K), (x + wave_side * 40 * s * K, y - 150 * s * K)], fill=col, width=w)


def main():
    env = WD.environment("c_bed")
    s = env.width / 2800
    hw = 900
    cx = envs14.VX + 250
    top = 160
    box = (int((cx - hw) * s), int(top * s), int((cx + hw) * s), int((top + hw * 2 * 9 / 16) * s))
    img = env.crop(box).resize((W, H), Image.LANCZOS).convert("RGBA")
    # projector beam + the memory on the wall (right half)
    beam = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(beam)
    sx0, sy0, sx1, sy1 = 1030 * K, 70 * K, 1870 * K, 560 * K
    d.polygon([(1450 * K, 1080 * K), (sx0, sy1), (sx1, sy1)], fill=(220, 230, 255, 40))
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(glow).rectangle([sx0 - 40 * K, sy0 - 40 * K, sx1 + 40 * K, sy1 + 40 * K], fill=(170, 190, 255, 120))
    glow = glow.filter(ImageFilter.GaussianBlur(40 * K))
    img = Image.alpha_composite(Image.alpha_composite(img, glow), beam)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([sx0, sy0, sx1, sy1], 10 * K, fill=(214, 222, 240, 255))
    ink = (60, 64, 84)
    stick(d, 1700 * K, 470 * K, 1.3, ink, -1)                         # the stranger, waving
    stick(d, 1330 * K, 470 * K, 1.4, (30, 30, 40), 1)                  # you, waving back
    d.line([(1312 * K, 368 * K), (1350 * K, 368 * K)], fill=(240, 130, 40), width=9 * K)
    stick(d, 1130 * K, 470 * K, 1.3, ink, 1)                           # the person behind you
    d.line([(1610 * K, 200 * K), (1210 * K, 200 * K)], fill=(226, 60, 60), width=10 * K)
    d.polygon([(1210 * K, 176 * K), (1160 * K, 200 * K), (1210 * K, 224 * K)], fill=(226, 60, 60))
    f = WD.font(WD.FONT_XB, 44 * K)
    d.text((1410 * K, 150 * K), "NOT YOU", font=f, fill=(226, 60, 60), anchor="mm")
    # the stickman, wide awake
    actor(img, C.shocked(x=1460, y=1120, scale=2.6))
    T2.text_layer(img, (470, 270), "3 AM", 230, (255, 200, 110), font=WD.FONT_XB, anchor="mm",
                  shadow=(10, 10, 30, 255), sh=(10, 10), stroke=12, sf=INK)
    T2.text_layer(img, (470, 470), "CRINGE?", 150, (255, 255, 255), font=WD.FONT_XB, anchor="mm",
                  shadow=(10, 10, 30, 255), sh=(9, 9), stroke=10, sf=INK)
    T2.sticker_box(img, 470, 680, "IT'S NOT YOUR FAULT", 66, -4)
    out = img.convert("RGB").resize((1920, 1080), Image.LANCZOS)
    os.makedirs(OUT, exist_ok=True)
    out.save(os.path.join(OUT, "thumbnail_1920x1080.jpg"), quality=93, optimize=True)
    out.resize((1280, 720), Image.LANCZOS).save(os.path.join(OUT, "thumbnail_1280x720.jpg"), quality=93, optimize=True)
    print("saved")


if __name__ == "__main__":
    main()
