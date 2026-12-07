"""
Thumbnail for Episode 7 (hear everyone's thoughts): terrified stickman, his mirror reflection SMILING.
Text: 'DON'T TURN AROUND' + handwritten '"he's listening..."'. Dark teal bathroom, red accent.
python3 thumbnail_ep07.py -> episodes/ep07_read_minds/thumbnail_1920x1080.jpg (+ 1280x720)
"""
import os
import numpy as np
from PIL import Image, ImageDraw

import character as C
import world as WD
import thumbnail_ep02 as T2
import ep07_read_minds as E7

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "episodes", "ep07_read_minds")
K, W, H = T2.K, T2.W, T2.H


def main():
    t = np.linspace(0, 1, H)[:, None, None]
    img = Image.fromarray((np.array([40, 58, 62]) * (1 - t) + np.array([18, 26, 30]) * t).repeat(W, axis=1).astype(np.uint8), "RGB").convert("RGBA")
    d = ImageDraw.Draw(img)
    for x in range(0, 1920, 120):
        for y in range(0, 1000, 120):
            d.rectangle([(x + 4) * K, (y + 4) * K, (x + 116) * K, (y + 116) * K], outline=(52, 72, 76), width=3 * K)
    T2.soft(img, 900, 560, 340, 440, (120, 150, 150), 170)                 # light on him
    T2.soft(img, 1560, 500, 300, 420, (150, 60, 70), 120)                  # red glow from the mirror
    d.rectangle([0, 1000 * K, W, H], fill=(20, 28, 32))

    cam = T2.TC()
    me = C.P(x=900, y=1150, scale=3.6, eye_size=1.8, brow_raise=1.0, mouth="O", mouth_k=1.0, look=(1, 0), facing=0.4,
             arms=(C.ik((-12, 24), -1), C.ik((12, 24), 1)))
    body, (ox, oy) = C.render(me, me["scale"] * K)
    WD.paste(img, body, me["x"] * K + ox, me["y"] * K + oy)

    # the mirror with the smiling reflection
    mx, my = 1560, 520
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([(mx - 230) * K, (my - 400) * K, (mx + 230) * K, (my + 400) * K], 40 * K, fill=(150, 176, 180), outline=(60, 70, 76), width=20 * K)
    refl = C.P(x=0, y=0, scale=3.1, facing=-0.4, look=(-1, 0), mouth="smile", mouth_k=1.0, brow_angle=1.0, eye_size=1.0,
               arms=((-22, -12), (22, 12)))
    im, (rox, roy) = C.render(refl, refl["scale"] * K)
    layer = Image.new("RGBA", (440 * K, 780 * K), (0, 0, 0, 0))
    WD.paste(layer, im, 220 * K + rox, 860 * K + roy)
    tint = Image.new("RGBA", layer.size, (150, 30, 40, 0))
    tint.putalpha(layer.getchannel("A").point(lambda v: v // 5))
    layer.alpha_composite(tint)
    img.alpha_composite(layer, ((mx - 220) * K, (my - 390) * K))
    T2.soft(img, mx, my, 240, 380, (200, 230, 230), 25)

    T2.text_layer(img, (70, 200), "WHAT IF YOU COULD", 78, (240, 236, 230), anchor="ls", shadow=(0, 0, 0, 220), sh=(6, 8))
    T2.sticker_box(img, 360, 330, "READ MINDS?", 92, -3)
    T2.text_layer(img, (110, 900), "(you wouldn't want to...)", 72, (230, 120, 120), font=WD.FONT_HAND, anchor="ls", shadow=(0, 0, 0, 220), sh=(3, 4), rot=-3)

    out = img.convert("RGB").resize((1920, 1080), Image.LANCZOS)
    os.makedirs(OUT, exist_ok=True)
    out.save(os.path.join(OUT, "thumbnail_1920x1080.jpg"), quality=93, optimize=True)
    out.resize((1280, 720), Image.LANCZOS).save(os.path.join(OUT, "thumbnail_1280x720.jpg"), quality=93, optimize=True)
    print("saved")


if __name__ == "__main__":
    main()
