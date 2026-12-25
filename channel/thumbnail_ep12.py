"""
Thumbnail for Episode 12 (Why your New Year's resolution fails). Snowy grey January street, a torn wall-calendar page
'JAN 12' with a red X, the stickman shocked beside it, snow falling.
Topic obvious: 'YOUR RESOLUTION'. Hook: 'DIES ON JAN 12'.
python3 thumbnail_ep12.py -> episodes/ep12_resolutions/thumbnail_1920x1080.jpg (+ 1280x720)
"""
import os
os.environ["ORIENT"] = "landscape"
import numpy as np  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

import character as C  # noqa: E402
import world as WD  # noqa: E402
import envs12  # noqa: E402,F401
import thumbnail_ep02 as T2  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "episodes", "ep12_resolutions")
K, W, H = T2.K, T2.W, T2.H
INK = (24, 24, 30)


def actor(img, pose):
    body, (ox, oy) = C.render(pose, pose["scale"] * K)
    WD.paste(img, body, pose["x"] * K + ox, pose["y"] * K + oy)


def main():
    env = WD.environment("n_street")
    s = env.width / 2800
    box = (int(1400 * s - 1100 * s), int(420 * s), int(1400 * s + 1100 * s), int((420 + 1237) * s))
    img = env.crop(box).resize((W, H), Image.LANCZOS).convert("RGBA")
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    # calendar page, tilted, with a red X
    page = Image.new("RGBA", (420 * K, 470 * K), (0, 0, 0, 0))
    pd = ImageDraw.Draw(page)
    pd.rounded_rectangle([0, 0, 420 * K, 470 * K], 26 * K, fill=(255, 252, 244), outline=INK, width=8 * K)
    pd.rounded_rectangle([0, 0, 420 * K, 130 * K], 26 * K, fill=(222, 56, 64), outline=INK, width=8 * K)
    pd.rectangle([8 * K, 100 * K, 412 * K, 130 * K], fill=(222, 56, 64))
    pd.text((210 * K, 68 * K), "JANUARY", font=WD.font(WD.FONT_XB, 64 * K), fill="white", anchor="mm")
    pd.text((210 * K, 300 * K), "12", font=WD.font(WD.FONT_XB, 250 * K), fill=INK, anchor="mm")
    pd.line([(60 * K, 170 * K), (360 * K, 440 * K)], fill=(222, 40, 50), width=26 * K)
    pd.line([(360 * K, 170 * K), (60 * K, 440 * K)], fill=(222, 40, 50), width=26 * K)
    page = page.rotate(8, resample=Image.BICUBIC, expand=True)
    img.alpha_composite(page, (1080 * K, 150 * K))
    actor(img, C.shocked(x=1660, y=1000, scale=3.0))
    rng = np.random.default_rng(3)
    for _ in range(170):
        x, y, r = rng.uniform(0, W), rng.uniform(0, H), rng.uniform(3, 9) * K
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, 210))
    img = Image.alpha_composite(img, lay)
    T2.text_layer(img, (500, 300), "YOUR", 150, (255, 255, 255), font=WD.FONT_XB, anchor="mm",
                  shadow=(20, 30, 60, 255), sh=(9, 9), stroke=10, sf=INK)
    T2.text_layer(img, (500, 470), "RESOLUTION", 150, (255, 214, 70), font=WD.FONT_XB, anchor="mm",
                  shadow=(20, 30, 60, 255), sh=(9, 9), stroke=10, sf=INK)
    T2.sticker_box(img, 500, 690, "DIES ON JAN 12", 84, -4)
    out = img.convert("RGB").resize((1920, 1080), Image.LANCZOS)
    os.makedirs(OUT, exist_ok=True)
    out.save(os.path.join(OUT, "thumbnail_1920x1080.jpg"), quality=93, optimize=True)
    out.resize((1280, 720), Image.LANCZOS).save(os.path.join(OUT, "thumbnail_1280x720.jpg"), quality=93, optimize=True)
    print("saved")


if __name__ == "__main__":
    main()
