"""Cinematic finishing layer (ep14+, creator request): turns the flat 2D frame into a 'lit' shot without touching the
stickman's design. An episode opts in with CINE = dict(...) and can override per set with CINE_ENV = {env: dict(...)}.

What it adds (in this order):
  1. contact shadows   soft shadow under every character, shrinking/fading when he jumps (no more floating)
  2. light glow        a soft key light from the scene's light source (sun, lamp, window): screen-blended
  3. god rays          faint light shafts fanning out of that light source
  4. dust/particles    tiny glowing motes drifting through the light (or snow/embers by colour)
  5. bloom             bright things (lamps, screens, sun, neon) bleed a soft glow
  6. colour grade      per-episode tone: contrast curve, shadow/highlight split-tone, saturation
  7. vignette          darkened edges to pull the eye to the centre

Light, bloom, grade and vignette touch only the SET (drawn before the characters), so the stickman stays identical;
particles go in front of everything. Captions are drawn last, so they stay crisp. All settings are plain numbers so each episode gets its own look.

Keys (all optional):
  grade:   dict(contrast=0.12, sat=1.08, shadows=(r,g,b), highlights=(r,g,b), split=0.08, lift=0.0, gain=1.0)
  bloom:   strength 0..1 (0 = off), bloom_thresh 0..255, bloom_radius px
  light:   (x_frac, y_frac, (r,g,b), strength)   position in screen fractions; None = off
  rays:    0..1 strength of light shafts
  dust:    number of motes (0 = off), dust_col (r,g,b), dust_speed px/s, dust_size px
  vignette: 0..1
  shadow:  0..1 contact-shadow darkness, shadow_dx (light-dependent offset, in character units)
  aces:    0..1 blend of ACES filmic tone mapping (rolls off highlights, settles colour; applied before the grade)
  ao:      0..1 ambient occlusion: soft darkening where the floor meets the wall (ao_y = world y of that line, set per env; off without it)
"""
import math
from functools import lru_cache
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter
import world as WD

DEFAULT = dict(aces=0.0, ao=0.0, ao_y=None, grade=None, bloom=0.0, bloom_thresh=200, bloom_radius=18, light=None, rays=0.0, dust=0, dust_col=(255, 236, 190),
               dust_speed=14.0, dust_size=3.0, vignette=0.0, shadow=0.0, shadow_dx=0.0)


def settings(ep, env):
    base = getattr(ep, "CINE", None)
    if not base:
        return None
    s = dict(DEFAULT)
    s.update(base)
    s.update(getattr(ep, "CINE_ENV", {}).get(env, {}))
    return s


# ----------------------------------------------------------------------------- 1. contact shadows (called per actor)
def contact_shadow(frame, cam, p, cs):
    k = cs.get("shadow", 0.0)
    if k <= 0 or p.get("alpha", 1.0) <= 0.05:
        return
    lift = max(0.0, p.get("yoff", 0.0))
    fade = max(0.25, 1 - lift / 260)
    sc = p["scale"] * cam.z
    w, h = 62 * sc * fade, 13 * sc * fade
    x, y = cam.S(p["x"] + cs.get("shadow_dx", 0.0) * p["scale"], p["y"])
    if w < 2:
        return
    a = int(255 * k * fade * p.get("alpha", 1.0))
    img = _shadow_blob(int(w * 2.6), int(h * 2.6))
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    lay.putalpha(img.point(lambda v: v * a // 255))
    frame.alpha_composite(lay, (int(x - img.width / 2), int(y - img.height / 2 + h * 0.15)))


@lru_cache(maxsize=256)
def _shadow_blob(w, h):
    w, h = max(4, w), max(4, h)
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).ellipse([w * 0.2, h * 0.2, w * 0.8, h * 0.8], fill=255)
    return m.filter(ImageFilter.GaussianBlur(max(1, h * 0.14)))


@lru_cache(maxsize=8)
def _aces_lut(k):
    v = np.arange(256) / 255.0
    x = v * 0.8                                           # exposure so mid-tones stay put
    a = np.clip((x * (2.51 * x + 0.03)) / (x * (2.43 * x + 0.59) + 0.14), 0, 1)
    out = np.clip((v * (1 - k) + a * k) * 255, 0, 255).astype(np.uint8).tolist()
    return out * 3


def _ao(frame, cam, cs):
    k = cs.get("ao", 0.0)
    if k <= 0 or cam is None:
        return frame
    y_w = cs.get("ao_y")
    if y_w is None:                                       # each set must say where its wall meets the floor
        return frame
    _, Y = cam.S(540, y_w)
    W, H = frame.size
    if not (-40 < Y < H + 40):
        return frame
    h = max(12, int(70 * cam.z))
    yy = np.arange(H, dtype=np.float32)
    d = np.where(yy >= Y, (yy - Y) / h, (Y - yy) / (h * 0.45))       # longer falloff onto the floor
    m = 1 - k * 0.55 * np.exp(-d * d * 2.2)
    m = np.clip(m, 0, 1)
    band = Image.fromarray((np.repeat(m[:, None], W, 1) * 255).astype(np.uint8), "L").convert("RGB")
    rgb = ImageChops.multiply(frame.convert("RGB"), band)
    return rgb.convert("RGBA")


# ----------------------------------------------------------------------------- 2-7. post pass on the whole frame
@lru_cache(maxsize=32)
def _glow(size, fx, fy, col, rays):
    W, H = size
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    cx, cy = fx * W, fy * H
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / max(W, H)
    g = np.exp(-(d / 0.42) ** 2) * 0.85 + np.exp(-(d / 0.12) ** 2) * 0.6
    if rays > 0:
        ang = np.arctan2(yy - cy, xx - cx)
        shafts = (0.5 + 0.5 * np.cos(ang * 9 + 0.7) * np.cos(ang * 5 - 1.1)) ** 3
        g = g + rays * shafts * np.exp(-(d / 0.7) ** 2) * 0.9
    g = np.clip(g, 0, 1.2)
    rgb = np.stack([g * c for c in col], -1)
    return Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8), "RGB")


@lru_cache(maxsize=8)
def _vignette(size, k):
    W, H = size
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 * 0.8 + ((yy - H / 2) / (H / 2)) ** 2 * 0.8)
    m = 1 - k * np.clip(d - 0.45, 0, None) ** 1.6
    m = np.clip(m, 0, 1) * 255
    return Image.fromarray(np.stack([m] * 3, -1).astype(np.uint8), "RGB")


@lru_cache(maxsize=16)
def _luts(contrast, sat, shadows, highlights, split, lift, gain):
    v = np.arange(256) / 255.0
    curve = v + contrast * (v - 0.5) * (1 - np.abs(2 * v - 1)) * 2           # gentle S-curve
    curve = lift + (gain - lift) * curve
    out = []
    for c in range(3):
        sh = (shadows[c] / 255.0 - 0.5) * split * 4 * v * (1 - v) ** 2    # 0 at pure black: ink stays black
        hi = (highlights[c] / 255.0 - 0.5) * split * v ** 2
        out.append(np.clip((curve + sh + hi) * 255, 0, 255).astype(np.uint8).tolist())
    return out[0] + out[1] + out[2]


def _dust(size, t, n, col, speed, sz, fx, fy):
    W, H = size
    k = 2
    lay = Image.new("RGBA", (W // k, H // k), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    rng = np.random.default_rng(42)
    xs, ys = rng.uniform(0, W, n), rng.uniform(0, H, n)
    ph, sp, rr = rng.uniform(0, 6.28, n), rng.uniform(0.5, 1.5, n), rng.uniform(0.6, 1.4, n)
    cx, cy = fx * W, fy * H
    for i in range(n):
        x = (xs[i] + 22 * math.sin(t * 0.4 * sp[i] + ph[i]) + speed * 0.3 * t * sp[i]) % W
        y = (ys[i] - speed * t * sp[i]) % H
        near = math.exp(-(((x - cx) ** 2 + (y - cy) ** 2) / (0.5 * max(W, H)) ** 2))
        tw = 0.55 + 0.45 * math.sin(t * 2.3 * sp[i] + ph[i])
        a = int(200 * tw * (0.35 + 0.65 * near))
        r = sz * rr[i] / k
        d.ellipse([x / k - r, y / k - r, x / k + r, y / k + r], fill=col + (a,))
    lay = lay.filter(ImageFilter.GaussianBlur(0.8))
    return lay.resize((W, H), Image.BILINEAR)


def finish_bg(frame, cs, t, cam=None):
    """Background pass (set + under-layer only, BEFORE characters are drawn, so the brand stickman is never tinted)."""
    if not cs:
        return frame
    size = frame.size
    frame = _ao(frame, cam, cs)
    rgb = frame.convert("RGB")
    light = cs.get("light")
    if light:
        fx, fy, col, strength = light
        g = _glow(size, round(fx, 3), round(fy, 3), tuple(col), round(cs.get("rays", 0.0), 2))
        if strength < 1:
            g = Image.eval(g, lambda v, s=strength: int(v * s))
        rgb = ImageChops.screen(rgb, g)
    if cs.get("bloom", 0) > 0:
        small = rgb.resize((size[0] // 4, size[1] // 4), Image.BILINEAR)
        thr = cs.get("bloom_thresh", 200)
        bright = small.point(lambda v, th=thr: 0 if v < th else int((v - th) * 255 / max(1, 255 - th)))
        bl = bright.filter(ImageFilter.GaussianBlur(cs.get("bloom_radius", 18) / 4)).resize(size, Image.BILINEAR)
        bl = Image.eval(bl, lambda v, s=cs["bloom"]: int(v * s))
        rgb = ImageChops.screen(rgb, bl)
    if cs.get("aces", 0) > 0:
        rgb = rgb.point(_aces_lut(round(cs["aces"], 2)))
    gr = cs.get("grade")
    if gr:
        rgb = rgb.point(_luts(gr.get("contrast", 0.1), gr.get("sat", 1.0), tuple(gr.get("shadows", (128, 128, 128))),
                              tuple(gr.get("highlights", (128, 128, 128))), gr.get("split", 0.0), gr.get("lift", 0.0), gr.get("gain", 1.0)))
        if abs(gr.get("sat", 1.0) - 1) > 1e-3:
            rgb = ImageEnhance.Color(rgb).enhance(gr["sat"])
    if cs.get("vignette", 0) > 0:
        rgb = ImageChops.multiply(rgb, _vignette(size, round(cs["vignette"], 2)))
    return rgb.convert("RGBA")


def finish_fg(frame, cs, t):
    """Foreground pass (after characters and icons): particles drift in front of everything for depth."""
    if not cs or cs.get("dust", 0) <= 0:
        return frame
    light = cs.get("light")
    fx, fy = (light[0], light[1]) if light else (0.5, 0.3)
    frame.alpha_composite(_dust(frame.size, t, int(cs["dust"]), tuple(cs.get("dust_col", (255, 236, 190))),
                                cs.get("dust_speed", 14.0), cs.get("dust_size", 3.0), fx, fy))
    return frame
