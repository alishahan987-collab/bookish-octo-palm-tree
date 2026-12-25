"""
Thumbnail for Episode 11 (Why deja vu happens). VHS corridor of identical doors, the stickman frozen in shock with two
see-through copies of himself (the 'same moment twice'), REWIND HUD + scan lines.
Topic obvious: 'DEJA VU?'. Hook: 'IT'S NOT A GLITCH'.
python3 thumbnail_ep11.py -> episodes/ep11_deja_vu/thumbnail_1920x1080.jpg (+ 1280x720)
"""
import os
os.environ["ORIENT"] = "landscape"                    # paint the wide version of the set
from PIL import Image, ImageDraw  # noqa: E402

import character as C  # noqa: E402
import world as WD  # noqa: E402
import envs11  # noqa: E402,F401
import thumbnail_ep02 as T2  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "episodes", "ep11_deja_vu")
K, W, H = T2.K, T2.W, T2.H


def actor(img, pose):
    body, (ox, oy) = C.render(pose, pose["scale"] * K)
    WD.paste(img, body, pose["x"] * K + ox, pose["y"] * K + oy)


def main():
    env = WD.environment("v_hall")
    s = env.width / 2800
    box = (int(1600 * s - 1100 * s), int(560 * s), int(1600 * s + 1100 * s), int((560 + 1237) * s))
    bg = env.crop(box).resize((W, H), Image.LANCZOS).convert("RGBA")
    img = bg
    for dx, a in ((-250, 0.32), (250, 0.32)):                     # the copies
        actor(img, C.shocked(x=1330 + dx, y=1010, scale=3.1, alpha=a))
    actor(img, C.shocked(x=1330, y=1010, scale=3.1))
    T2.text_layer(img, (460, 330), "DÉJÀ VU?", 168, (255, 255, 255), font=WD.FONT_XB, anchor="mm",
                  shadow=(40, 10, 50, 255), sh=(10, 10), stroke=10, sf=(40, 10, 50))
    T2.sticker_box(img, 460, 620, "IT'S NOT A GLITCH", 74, -4)
    # VHS: scan lines + REWIND HUD + a magenta tracking strip
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for y in range(0, H, 4 * K // 2 if K > 1 else 4):
        d.line([(0, y), (W, y)], fill=(0, 0, 0, 30), width=1)
    d.rectangle([0, 930 * K, W, 944 * K], fill=(255, 80, 200, 70))
    f = WD.font(WD.FONT_XB, 46 * K)
    x0, y0 = 50 * K, 40 * K
    for k in range(2):
        xx = x0 + k * 30 * K
        d.polygon([(xx + 30 * K, y0 + 4 * K), (xx + 30 * K, y0 + 50 * K), (xx, y0 + 27 * K)], fill=(255, 255, 255, 235))
    d.text((x0 + 84 * K, y0), "REWIND", font=f, fill=(255, 255, 255, 235), stroke_width=3 * K, stroke_fill=(0, 0, 0, 150))
    img = Image.alpha_composite(img, lay)
    out = img.convert("RGB").resize((1920, 1080), Image.LANCZOS)
    os.makedirs(OUT, exist_ok=True)
    out.save(os.path.join(OUT, "thumbnail_1920x1080.jpg"), quality=93, optimize=True)
    out.resize((1280, 720), Image.LANCZOS).save(os.path.join(OUT, "thumbnail_1280x720.jpg"), quality=93, optimize=True)
    print("saved")


if __name__ == "__main__":
    main()
