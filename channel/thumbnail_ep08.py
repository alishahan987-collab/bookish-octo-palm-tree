"""
Thumbnail for Episode 8 (Are you actually smart? — Dunning-Kruger). Notebook paper look.
Topic obvious: 'ARE YOU ACTUALLY SMART?'. Hook: the smug 'genius' holds a red F, the doubtful hero a green A.
python3 thumbnail_ep08.py -> episodes/ep08_smart/thumbnail_1920x1080.jpg (+ 1280x720)
"""
import os
from PIL import Image, ImageDraw

import character as C
import world as WD
import kit
import thumbnail_ep02 as T2
import ep08_smart as E8

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "episodes", "ep08_smart")
K, W, H = T2.K, T2.W, T2.H


def main():
    img = Image.new("RGBA", (W, H), (251, 249, 241, 255))
    d = ImageDraw.Draw(img)
    for y in range(90, 1080, 60):
        d.line([(0, y * K), (W, y * K)], fill=(190, 210, 236), width=3 * K)
    d.line([(70 * K, 0), (70 * K, H)], fill=(236, 140, 150), width=4 * K)
    d.rectangle([0, 990 * K, W, H], fill=(236, 232, 220))
    d.line([(0, 990 * K), (W, 990 * K)], fill=(86, 88, 100), width=5 * K)
    cam = T2.TC()

    T2.soft(img, 1060, 640, 220, 360, (255, 238, 120), 120)
    smug = C.P(x=1540, y=990, scale=2.9, costume="pal", facing=-0.4, mouth="smile", mouth_k=1.0, brow_angle=0.9, eye_size=1.0,
               arms=((-22, -12), C.ik((20, 30), 1)), look=(-0.5, 0))
    me = C.P(x=1060, y=990, scale=2.9, facing=0.3, mouth="O", mouth_k=0.6, eye_size=1.5, brow_raise=1.0,
             arms=((-22, -12), C.ik((26, 30), 1)), look=(0.5, -0.2))
    for p in (smug, me):
        body, (ox, oy) = C.render(p, p["scale"] * K)
        WD.paste(img, body, p["x"] * K + ox, p["y"] * K + oy)
    for (x, grade, score, col) in ((1765, "F", "32%", E8.RED), (1290, "A", "91%", E8.GRN)):
        v = kit.V(img, cam, x, 700, 260, 0.95, rot=-6 if grade == "A" else 7)
        E8.test_paper(v, grade, score, col, 5.0)
        v.done()
    T2.sticker_box(img, 1560, 150, "\"GENIUS\"", 48, 6)

    T2.text_layer(img, (110, 300), "ARE YOU", 150, (26, 26, 30), anchor="ls", shadow=(255, 238, 120, 255), sh=(8, 8))
    T2.sticker_box(img, 420, 470, "ACTUALLY", 104, -3)
    T2.text_layer(img, (110, 760), "SMART?", 200, (26, 26, 30), anchor="ls", shadow=(255, 190, 210, 255), sh=(9, 9))

    out = img.convert("RGB").resize((1920, 1080), Image.LANCZOS)
    os.makedirs(OUT, exist_ok=True)
    out.save(os.path.join(OUT, "thumbnail_1920x1080.jpg"), quality=93, optimize=True)
    out.resize((1280, 720), Image.LANCZOS).save(os.path.join(OUT, "thumbnail_1280x720.jpg"), quality=93, optimize=True)
    print("saved")


if __name__ == "__main__":
    main()
