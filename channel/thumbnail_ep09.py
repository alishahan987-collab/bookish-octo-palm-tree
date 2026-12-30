"""
Thumbnail for Episode 9 (Why you ace mock tests but fail the real exam). 8-bit look, split screen.
Topic obvious: 'MOCK 92%' vs 'REAL 41%'. Hook: 'WHY?!' and the stickman frozen in front of the boss exam paper.
python3 thumbnail_ep09.py -> episodes/ep09_exam_choke/thumbnail_1920x1080.jpg (+ 1280x720)
"""
import os
from PIL import Image, ImageDraw

import character as C
import world as WD
import kit
import thumbnail_ep02 as T2
import ep09_exam_choke as E9

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "episodes", "ep09_exam_choke")
K, W, H = T2.K, T2.W, T2.H
G = 24


def main():
    img = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    d = ImageDraw.Draw(img)
    left = [(110, 200, 130), (90, 180, 112), (70, 160, 96), (56, 140, 84)]       # practice: green
    right = [(60, 16, 50), (90, 22, 60), (124, 28, 62), (160, 34, 58)]           # boss: red
    for i in range(4):
        y0, y1 = i * 250 * K, (i + 1) * 250 * K
        d.rectangle([0, y0, 960 * K, y1], fill=left[i])
        d.rectangle([960 * K, y0, W, y1], fill=right[i])
    for x in range(960, 1920, 96):                                               # castle bricks
        for y in range(620, 1000, 48):
            off = 0 if (y // 48) % 2 else 48
            d.rectangle([(x - off + 4) * K, (y + 4) * K, (x - off + 92) * K, (y + 44) * K], fill=(70, 20, 50))
    d.rectangle([0, 1000 * K, W, H], fill=(40, 30, 50))
    for x in range(0, 1920, 96):
        d.rectangle([x * K, 1000 * K, (x + 4) * K, H], fill=(20, 14, 30))
    d.rectangle([956 * K, 0, 964 * K, 1000 * K], fill=(255, 255, 255))           # split line
    cam = T2.TC()

    v = kit.V(img, cam, 1540, 770, 400, 1.1)                                    # the boss exam
    E9.boss_paper(v, 0.0, 0.9)
    v.done()
    for x, lab, pct, col in ((470, "MOCK", 92, E9.GRN), (1450, "REAL", 41, E9.RED)):
        v = kit.V(img, cam, x, 250, 400, 1.55)
        E9.panel(v, -200, -110, 200, 110, E9.DARK, col, 10)
        v.text(0, -58, lab, 40, (255, 255, 255), E9.PIX)
        v.text(0, 34, f"{pct}%", 86, col, E9.PIX)
        v.done()

    T2.soft(img, 960, 700, 260, 340, (255, 240, 160), 90)
    me = C.P(x=960, y=1000, scale=2.8, facing=0.2, mouth="O", mouth_k=0.9, eye_size=1.6, brow_raise=1.2,
             arms=(C.ik((-26, -44), -1), C.ik((26, -44), 1)), look=(0.6, -0.2))
    body, (ox, oy) = C.render(me, me["scale"] * K)
    WD.paste(img, body, me["x"] * K + ox, me["y"] * K + oy)

    T2.text_layer(img, (60, 900), "WHY?!", 150, (255, 214, 64), font=E9.PIX, anchor="ls", shadow=(30, 24, 50, 255), sh=(12, 12))

    out = img.convert("RGB").resize((1920, 1080), Image.LANCZOS)
    os.makedirs(OUT, exist_ok=True)
    out.save(os.path.join(OUT, "thumbnail_1920x1080.jpg"), quality=93, optimize=True)
    out.resize((1280, 720), Image.LANCZOS).save(os.path.join(OUT, "thumbnail_1280x720.jpg"), quality=93, optimize=True)
    print("saved")


if __name__ == "__main__":
    main()
