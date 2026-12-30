"""
Thumbnail for Episode 16 (Why songs get stuck in your head). 2 AM riso bedroom, the stickman wide-eyed with fingers in his
ears while a little pink earworm in headphones loops out of his head on a ribbon of music notes. Face kept clear.
Topic obvious + hook: 'WHY WON'T THIS SONG STOP?' + sticker '(chew gum)'.
python3 thumbnail_ep16.py -> episodes/ep16_earworm/thumbnail_1920x1080.jpg (+ 1280x720)
"""
import math
import os
os.environ["ORIENT"] = "landscape"
from PIL import Image, ImageDraw  # noqa: E402

import character as C  # noqa: E402
import world as WD  # noqa: E402
import envs16 as E  # noqa: E402
import thumbnail_ep02 as T2  # noqa: E402

VAR = os.environ.get("VARIANT", "A")   # A: WHY WON'T THIS SONG STOP? (chew gum) / B: SONG STUCK IN YOUR HEAD? + fix
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "episodes", "ep16_earworm")
K, W, H = T2.K, T2.W, T2.H
NAVY = E.NAVY


def note(d, x, y, s, col, double=False):
    r = 20 * s
    d.ellipse([x - r * 1.2, y - r * 0.85, x + r * 1.2, y + r * 0.85], fill=col, outline=NAVY, width=int(3 * s))
    d.line([(x + r, y), (x + r, y - 85 * s)], fill=NAVY, width=int(7 * s))
    if double:
        x2 = x + 60 * s
        d.ellipse([x2 - r * 1.2, y - 10 * s - r * 0.85, x2 + r * 1.2, y - 10 * s + r * 0.85], fill=col, outline=NAVY, width=int(3 * s))
        d.line([(x2 + r, y - 10 * s), (x2 + r, y - 95 * s)], fill=NAVY, width=int(7 * s))
        d.polygon([(x + r, y - 85 * s), (x2 + r, y - 95 * s), (x2 + r, y - 75 * s), (x + r, y - 65 * s)], fill=NAVY)
    else:
        d.polygon([(x + r, y - 85 * s), (x + 52 * s, y - 58 * s), (x + 46 * s, y - 46 * s), (x + r, y - 66 * s)], fill=NAVY)


def worm(d, x, y, s):
    for i in range(6, 0, -1):
        cx, cy = x + i * 34 * s, y + i * 16 * s + 10 * s * math.sin(i * 1.3)
        r = 28 * s
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=E.PINK if i % 2 else E.LPINK, outline=NAVY, width=int(5 * s))
    r = 50 * s
    d.ellipse([x - r, y - r, x + r, y + r], fill=E.PINK, outline=NAVY, width=int(6 * s))
    for ex in (-16, 16):
        d.ellipse([x + (ex - 10) * s, y - 20 * s, x + (ex + 10) * s, y + 6 * s], fill=(255, 255, 255), outline=NAVY, width=int(3 * s))
        d.ellipse([x + (ex - 6) * s, y - 10 * s, x + (ex + 2) * s, y + 2 * s], fill=NAVY)
    d.pieslice([x - 18 * s, y + 6 * s, x + 18 * s, y + 30 * s], 0, 180, fill=E.DPINK)
    d.arc([x - 62 * s, y - 68 * s, x + 62 * s, y + 52 * s], 180, 360, fill=NAVY, width=int(9 * s))
    for sx in (-1, 1):
        d.rounded_rectangle([x + sx * 62 * s - 15 * s, y - 22 * s, x + sx * 62 * s + 15 * s, y + 22 * s], 8 * s, fill=E.BLUE,
                            outline=NAVY, width=int(4 * s))


def main():
    env = WD.environment("r_bedroom")
    s = env.width / 2800
    hw = 520
    cx, top = E.VX + 120, E.HZ - 520
    box = (int((cx - hw) * s), int(top * s), int((cx + hw) * s), int((top + hw * 2 * 9 / 16) * s))
    img = env.crop(box).resize((W, H), Image.LANCZOS).convert("RGBA")
    sc = 1920 / (2 * hw)
    ov = Image.new("RGBA", img.size, (10, 12, 40, 70))                    # darken for text contrast
    img = Image.alpha_composite(img, ov)
    p = C.fingers_in_ears(x=0, y=0, scale=1.0, eyes=1.0, eye_size=1.35, brow_raise=1.0, mouth="O", mouth_k=0.8)
    hs = 2.7
    hx, hy = 400 * K, 520 * K                                            # head centre
    gx, gy = hx, hy + 262 * hs * K
    body, (ox, oy) = C.render(p, hs * K)
    sx, sy = hx + 110 * K, hy + 60 * K                                    # ribbon of notes looping out of his ear
    ex, ey = 700 * K, 180 * K
    pts = []
    for i in range(60):
        u = i / 59
        lx, ly = sx + (ex - sx) * u, sy + (ey - sy) * u
        a = 2 * math.pi * u
        w = math.sin(math.pi * u) * 120 * K
        pts.append((lx + w * math.sin(a), ly - w * (1 - math.cos(a)) * 0.6))
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    dl = ImageDraw.Draw(lay)
    dl.line(pts, fill=(255, 140, 200, 255), width=10 * K, joint="curve")
    for i, idx in enumerate((14, 34)):
        x, y = pts[idx]
        note(dl, x, y + 10 * K, 1.1 * K, E.YEL if i % 2 else E.LBLUE, double=i % 2 == 0)
    img = Image.alpha_composite(img, lay)
    WD.paste(img, body, gx + ox, gy + oy)
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    worm(ImageDraw.Draw(lay), ex, ey - 20 * K, 1.4 * K)
    img = Image.alpha_composite(img, lay)
    T2.text_layer(img, (1390, 330), "WHY WON'T" if VAR == "A" else "SONG STUCK IN", 140 if VAR == "A" else 118, (255, 255, 255), font=WD.FONT_XB, anchor="mm",
                  shadow=(20, 10, 60, 255), sh=(9, 9), stroke=10, sf=NAVY)
    T2.text_layer(img, (1390, 500), "THIS SONG STOP?" if VAR == "A" else "YOUR HEAD?", 112 if VAR == "A" else 150, E.PINK, font=WD.FONT_XB, anchor="mm",
                  shadow=(20, 10, 60, 255), sh=(9, 9), stroke=10, sf=NAVY)
    T2.sticker_box(img, 1440, 710, "(chew gum)" if VAR == "A" else "the 10-second fix", 80 if VAR == "A" else 70, -4)
    out = img.convert("RGB").resize((1920, 1080), Image.LANCZOS)
    out = E.riso(out, misreg=2, dots=0.06, grain=4)
    os.makedirs(OUT, exist_ok=True)
    out.save(os.path.join(OUT, "thumbnail_1920x1080.jpg" if VAR == "A" else "thumbnail_B_1920x1080.jpg"), quality=93, optimize=True)
    out.resize((1280, 720), Image.LANCZOS).save(os.path.join(OUT, "thumbnail_1280x720.jpg" if VAR == "A" else "thumbnail_B_1280x720.jpg"), quality=93, optimize=True)
    print("saved")


if __name__ == "__main__":
    main()
