"""
Thumbnail for Episode 15 (Why you forget what you walked into a room for). Retro kitchen doorway, door swung open,
the stickman frozen right on the threshold with a loading spinner over his head.
Topic obvious + hook: 'WHY DID I COME IN HERE?' + sticker 'BLAME THE DOOR'.
python3 thumbnail_ep15.py -> episodes/ep15_doorway/thumbnail_1920x1080.jpg (+ 1280x720)
"""
import math
import os
os.environ["ORIENT"] = "landscape"
from PIL import Image, ImageDraw  # noqa: E402

import character as C  # noqa: E402
import world as WD  # noqa: E402
import envs15 as E  # noqa: E402
import thumbnail_ep02 as T2  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "episodes", "ep15_doorway")
K, W, H = T2.K, T2.W, T2.H
INK = (24, 24, 30)


def main():
    env = WD.environment("m_kitchen")
    s = env.width / 2800
    dcx = E.X(470)
    hw = 430                                          # crop 1040 x 585 of the set, door on the left third
    cx, top = dcx + 250, E.HZ - 400
    box = (int((cx - hw) * s), int(top * s), int((cx + hw) * s), int((top + hw * 2 * 9 / 16) * s))
    img = env.crop(box).resize((W, H), Image.LANCZOS).convert("RGBA")
    sc = 1920 / (2 * hw)
    P = lambda ex, ey: ((ex - (cx - hw)) * sc * K, (ey - top) * sc * K)
    d = ImageDraw.Draw(img)
    x0, y0 = dcx - E.DOOR_HW, E.HZ - E.DOOR_H          # the door leaf, swung open into the hallway
    th = math.radians(70)
    k = 1 - 0.3 * math.sin(th)
    xf = E.VX + (x0 + 2 * E.DOOR_HW * math.cos(th) - E.VX) * k
    pts = [P(x0, y0), P(xf, E.EYE + (y0 - E.EYE) * k), P(xf, E.EYE + (E.HZ - E.EYE) * k), P(x0, E.HZ)]
    d.polygon(pts, fill=(214, 200, 180), outline=INK)
    d.line(pts + [pts[0]], fill=INK, width=4 * K)
    # the stickman frozen on the threshold, finger up, blank
    p = C.stand(x=0, y=0, scale=1.0, arms=((-22, -12), C.ik((40, -58), 1)), legs=((-18, -22), (16, 10)), brow_raise=0.8,
                mouth="O", mouth_k=0.7, eye_size=1.2, look=(0.2, -0.4), facing=0.3)
    gx, gy = P(dcx, E.HZ + 8)
    hs = 0.77 * sc * 1.12
    body, (ox, oy) = C.render(p, hs * K)
    WD.paste(img, body, gx + ox, gy + oy)
    sx, sy = gx - 20 * K, gy - 262 * hs * K - 110 * K                    # loading spinner over his head
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    dl = ImageDraw.Draw(lay)
    for i in range(8):
        a = 2 * math.pi * i / 8
        lv = 1.0 if i == 0 else (0.6 if i == 1 else 0.3)
        r = 15 * K
        px, py = sx + 58 * K * math.cos(a), sy + 58 * K * math.sin(a)
        dl.ellipse([px - r, py - r, px + r, py + r], fill=(int(40 + 200 * lv), int(60 + 150 * lv), int(70 + 120 * lv), 255),
                   outline=INK, width=3 * K)
    img = Image.alpha_composite(img, lay)
    T2.text_layer(img, (1350, 250), "WHY DID I", 126, (255, 255, 255), font=WD.FONT_XB, anchor="mm",
                  shadow=(40, 20, 20, 255), sh=(9, 9), stroke=10, sf=INK)
    T2.text_layer(img, (1350, 400), "COME IN HERE?", 118, (255, 200, 80), font=WD.FONT_XB, anchor="mm",
                  shadow=(40, 20, 20, 255), sh=(9, 9), stroke=10, sf=INK)
    T2.sticker_box(img, 1350, 600, "BLAME THE DOOR", 76, -4)
    out = img.convert("RGB").resize((1920, 1080), Image.LANCZOS)
    os.makedirs(OUT, exist_ok=True)
    out.save(os.path.join(OUT, "thumbnail_1920x1080.jpg"), quality=93, optimize=True)
    out.resize((1280, 720), Image.LANCZOS).save(os.path.join(OUT, "thumbnail_1280x720.jpg"), quality=93, optimize=True)
    print("saved")


if __name__ == "__main__":
    main()
