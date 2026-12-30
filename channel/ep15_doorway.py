"""
Episode 15 - Why You Forget What You Walked Into a Room For  (~2:05, 16:9 YouTube + separate 9:16 TikTok cut)
Look: 'Memory Hotel' (envs15): retro mint/coral/mustard home + hotel world built around DOORS, all in one consistent depth model.
Movement (creator ask: 'better and logical, 3D'): he walks IN through real doorways toward camera, away from camera through them
(the wall hides him as he passes the frame: true occlusion), doors swing open in perspective, he carries the box from table to
table, freezes mid-stride when he forgets, turns, pushes doors, juggles thoughts, and the camera flies through a doorway at the
'scene cut' moments. Story loops (stakes -> big question -> head fake -> re-hook), 4 progress steps.
Music: kitchen_funk -> lobby_bossa -> sim_glass -> reel_swing -> walkback_pizz -> bright_keys (all new).
"""
import math
import numpy as np
from PIL import Image, ImageDraw
import character as C
import world as WD
import sound as SND
import envs15 as E
import kit
import cine as CINEMOD
import retain as RET
from kit import V, pop
from engine import Beat, N
from motion import Actor, follow_cam, punch

TITLE = "Why You Forget What You Walked Into a Room For"
HOOKS = ["You walk into the kitchen. With a mission. You stop. And... nothing.",
         "Doors are deleting your memory. (Scientists tested it.)",
         "Why did I come in here?"]
HOOK_CHOICE = "1 - starts on the exact moment everyone has had, in motion: walk in, stop, blank."
SOURCES = [
    "Radvansky & Copeland (2006). Walking through doorways causes forgetting: situation models and experienced space. Memory & Cognition 34(5), 1150-1156",
    "Radvansky, Krawietz & Tamplin (2011). Walking through doorways causes forgetting: further explorations. Quarterly Journal of Experimental Psychology 64(8), 1632-1645 (returning to the original room did not restore memory)",
    "Zacks, Speer, Swallow, Braver & Reynolds (2007). Event perception: a mind-brain perspective. Psychological Bulletin 133(2), 273-293 (event boundaries)",
    "McFadyen, Nolan, Pinocy, Buteri & Baumann (2021). Doorways do not always cause forgetting: a multimodal investigation. BMC Psychology 9, 41 (effect only under extra working-memory load)",
    "Maintenance rehearsal; picture-superiority / dual-coding (Paivio) - textbook memory findings behind fixes 1 and 2",
]
YT_TITLE = "Why You Forget What You Walked Into a Room For"
YT_DESCRIPTION = """You walk into the kitchen with a mission... and your brain goes blank. Why does this happen every single time? Blame the door.

In this video:
1. The door test: people who walked through a doorway forgot more than people who walked the same distance inside one room.
2. The scene cut: your brain splits life into scenes ('event boundaries'), and a doorway is the perfect cut.
3. The walk back: in one study, going back to the first room didn't bring the memory back. But when other scientists repeated the test, doors only mattered when people's minds were already busy.
4. Beat the door: say it out loud, turn it into a picture, and put the phone down while you walk.

What did YOU walk in for and forget? Comment DOOR and tell me.

Sources: Radvansky & Copeland (2006), Memory & Cognition; Radvansky, Krawietz & Tamplin (2011), Quarterly Journal of Experimental Psychology; Zacks et al. (2007), Psychological Bulletin; McFadyen et al. (2021), BMC Psychology.

Lowkey Explained."""
HASHTAGS = ["#psychology", "#memory", "#brain", "#doorwayeffect", "#forgetful", "#animation", "#lowkeyexplained"]

LEAD, GAP, TARGET = 0.08, 0.22, None
FADE_IN, FADE_OUT = 0.05, 0.9
LUFS = -14.0
CAPTIONS = False
SND.VOICES["N"] = ("am_fenrir", 1.08)
SND.MUSIC_GAIN = 0.17
SND.PREROLL = 0.06
MUSIC_DROPS = []
AUTO_WHOOSH = True

# ----------------------------------------------------------------------------- cinematic layer (own grade: warm retro film, mint shadows)
CINE = dict(grade=dict(contrast=0.12, sat=1.06, shadows=(60, 110, 104), highlights=(255, 222, 170), split=0.16),
            aces=0.6, bloom=0.4, bloom_thresh=205, bloom_radius=24, light=(0.5, 0.06, (255, 236, 196), 0.32), rays=0.25,
            dust=35, dust_col=(255, 244, 220), dust_speed=8.0, vignette=0.45, shadow=0.55, shadow_dx=6, ao=0.6, ao_y=E.HZ,
            dof=dict(max=5))
CINE_ENV = dict(
    m_kitchen=dict(light=(0.5 if not WD.LANDSCAPE else 0.37, 0.18, (255, 246, 214), 0.34), rays=0.3, dof=None),
    m_living=dict(light=(0.12 if not WD.LANDSCAPE else 0.3, 0.24, (255, 226, 170), 0.4), rays=0.3, dof=None),
    m_hall=dict(light=(0.5, 0.4, (255, 214, 150), 0.32), rays=0.2, ao=0.0, ao_y=None, dust=50),
    m_lobby=dict(light=(0.5, 0.05, (255, 230, 180), 0.4), rays=0.35),
    m_vr=dict(light=(0.5, 0.25, (120, 240, 210), 0.3), rays=0.15, dust=20, dust_col=(150, 255, 220), dof=None,
              grade=dict(contrast=0.14, sat=1.05, shadows=(30, 80, 90), highlights=(200, 255, 230), split=0.12)),
    m_vr_long=dict(light=(0.5, 0.25, (120, 240, 210), 0.3), rays=0.15, dust=20, dust_col=(150, 255, 220),
                   grade=dict(contrast=0.14, sat=1.05, shadows=(30, 80, 90), highlights=(200, 255, 230), split=0.12)),
    m_edit=dict(light=(0.13 if not WD.LANDSCAPE else 0.3, 0.15, (255, 210, 140), 0.45), rays=0.45, dust=70),
)

HX, HY, HS = 540, 1300, 2.0
INK, WHITE = kit.INK, kit.WHITE
MINT, DMINT, CORAL, MUSTARD, CREAM, BRASS = E.MINT, E.DMINT, E.CORAL, E.MUSTARD, E.CREAM, E.BRASS
RED, GRN, BLUE, GREY, TEAL = (226, 64, 60), (50, 170, 110), (70, 130, 220), (130, 136, 146), (40, 110, 104)
BEATS = []
ST = C.stand
SA = E.scale_at


def R(T, w):
    """Time anchor: number, 'end', 'word', 'word#2' (2nd occurrence), or (anchor, offset)."""
    if w is None:
        return None
    if isinstance(w, (int, float)):
        return float(w)
    if isinstance(w, tuple):
        return R(T, w[0]) + w[1]
    if w == "end":
        return T.dur
    if "#" in w:
        a, n = w.split("#")
        return T.w(a, n=int(n) - 1)
    return T.w(w)


def mk(fn, x=HX, s=HS, y=HY, **kw):
    return fn(x=x, y=y, scale=s, **kw)


def H(w, fn, **kw):
    return (w, fn, kw)


def at(y):
    """Floor position helper: dict(y=..., s=scale for that depth)."""
    return dict(y=y, s=SA(y))


# ----------------------------------------------------------------------------- screen helpers
def e2s(cam, ex, ey):
    return ((ex + WD.X0 - cam.cx) * cam.z + WD.OUT_W / 2, (ey - cam.cy) * cam.z + WD.OUT_H / 2)


def aa(f, box, draw_fn):
    """Draw anti-aliased into a 2x crop of the frame (box in screen px)."""
    x0, y0, x1, y1 = [int(v) for v in (max(0, box[0] - 4), max(0, box[1] - 4), min(f.width, box[2] + 4), min(f.height, box[3] + 4))]
    if x1 <= x0 or y1 <= y0:
        return
    lay = Image.new("RGBA", ((x1 - x0) * 2, (y1 - y0) * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    draw_fn(d, lambda x, y: ((x - x0) * 2, (y - y0) * 2), 2)
    f.alpha_composite(lay.resize((x1 - x0, y1 - y0), Image.LANCZOS), (x0, y0))


def keyed(T, keys, t):
    """Piecewise-smooth value from [(anchor, value), ...]."""
    ks = [(R(T, a), v) for a, v in keys]
    if t <= ks[0][0]:
        return ks[0][1]
    for (t0, v0), (t1, v1) in zip(ks[:-1], ks[1:]):
        if t0 <= t <= t1:
            return v0 + (v1 - v0) * WD.smooth((t - t0) / max(1e-6, t1 - t0))
    return ks[-1][1]


def draw_leaf(f, cam, env, ang):
    """The door itself, hinged on the left jamb, swinging INTO the next room in perspective."""
    for (wx, hw, h) in E.DOORS.get(env, []):
        cx = E.X(wx)
        x0, y0 = cx - hw, E.HZ - h
        th = math.radians(ang)
        k = 1 - 0.3 * math.sin(th)
        xf = E.VX + (x0 + 2 * hw * math.cos(th) - E.VX) * k
        yt, yb = E.EYE + (y0 - E.EYE) * k, E.EYE + (E.HZ - E.EYE) * k
        pts = [e2s(cam, *q) for q in ((x0, y0), (xf, yt), (xf, yb), (x0, E.HZ))]
        col = E.LEAF[env]
        shade = tuple(int(c * (1 - 0.35 * math.sin(th))) for c in col)
        knob = e2s(cam, x0 + (xf - x0) * 0.85, (yt + yb) / 2 + 10 * k)
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]

        def fn(d, P, z):
            d.polygon([P(*p) for p in pts], fill=shade + (255,), outline=INK + (255,))
            d.line([P(*p) for p in pts + [pts[0]]], fill=INK + (255,), width=int(3 * z))
            inset = [(pts[0][0] + (pts[1][0] - pts[0][0]) * 0.15, pts[0][1] + (pts[3][1] - pts[0][1]) * 0.1),
                     (pts[0][0] + (pts[1][0] - pts[0][0]) * 0.85, pts[1][1] + (pts[2][1] - pts[1][1]) * 0.1),
                     (pts[0][0] + (pts[1][0] - pts[0][0]) * 0.85, pts[1][1] + (pts[2][1] - pts[1][1]) * 0.45),
                     (pts[0][0] + (pts[1][0] - pts[0][0]) * 0.15, pts[0][1] + (pts[3][1] - pts[0][1]) * 0.45)]
            if abs(pts[1][0] - pts[0][0]) > 12:
                d.polygon([P(*p) for p in inset], outline=tuple(int(c * 0.75) for c in shade) + (255,))
                r = 5 * cam.z
                d.ellipse([*P(knob[0] - r, knob[1] - r), *P(knob[0] + r, knob[1] + r)], fill=BRASS + (255,), outline=INK + (255,))
        aa(f, (min(xs), min(ys), max(xs), max(ys)), fn)


_bgcache = {}


def occlude(f, cam, env, b, t, hero_y):
    """The wall around a doorway is in FRONT of him once he's past it: re-composite the (graded) set over him,
    except through the opening."""
    doors = E.DOORS.get(env, [])
    if not doors or hero_y >= E.HZ - 0.5:
        return
    key = (b.id, round(t * 600))
    bg = _bgcache.get(key)
    if bg is None:
        _bgcache.clear()
        envimg = WD.environment(env)
        bg = cam.view(envimg).convert("RGBA")
        cs = CINEMOD.settings(_EP, env)
        if cs and cs.get("dof"):
            bg = RET.dof(bg, cam, cs)
        if b.under:
            b.under(bg, cam, t, b.T, b.S)
        if cs:
            bg = CINEMOD.finish_bg(bg, cs, b.start + t, cam)
        _bgcache[key] = bg
    m = Image.new("L", f.size, 0)
    d = ImageDraw.Draw(m)
    for (wx, hw, h) in doors:
        cx = E.X(wx)
        a = e2s(cam, cx - hw - 420, -200)
        bb = e2s(cam, cx + hw + 420, E.HZ + 2)
        d.rectangle([a[0], a[1], bb[0], bb[1]], fill=255)
        o0 = e2s(cam, cx - hw, E.HZ - h)
        o1 = e2s(cam, cx + hw, E.HZ + 2)
        d.rectangle([o0[0], o0[1], o1[0], o1[1]], fill=0)
    f.paste(bg, (0, 0), m)


def doorpass(f, t, col=CREAM, d=0.5, trim=INK):
    """Camera flies through a doorway: a door frame that grows past the screen edges (the 'scene cut')."""
    if t > d:
        return
    u = (t / d) ** 2
    W_, H_ = f.size
    hw = (0.16 + 1.4 * u) * W_ * (0.55 if WD.LANDSCAPE else 1.0)
    hh = (0.3 + 1.4 * u) * H_
    cx, cy = W_ / 2, H_ * 0.55
    x0, x1, y0, y1 = cx - hw, cx + hw, cy - hh, cy + hh * 0.7
    dr = ImageDraw.Draw(f)
    a = int(255 * (1 - max(0, (t / d - 0.85) / 0.15)))
    for box in ((0, 0, W_, y0), (0, y1, W_, H_), (0, y0, x0, y1), (x1, y0, W_, y1)):
        if box[2] > box[0] and box[3] > box[1]:
            dr.rectangle(box, fill=col + (a,))
    w = int(26 * (1 + 3 * u))
    dr.rectangle([x0 - w, y0 - w, x1 + w, y1], outline=trim + (a,), width=max(2, int(w * 0.25)))


# ----------------------------------------------------------------------------- icons (vector, local units)
def tag(v, text, col, size=46, fg=WHITE):
    w = WD.font(WD.FONT_XB, 100).getlength(text) / 100 * size / 2 + 40
    v.rr(-w, -size * 0.95, w, size * 0.95, 14, col, INK, 5)
    v.text(0, 2, text, size, fg)


def chapter(v, n, title, col):
    v.rr(-330, -150, 330, 150, 26, CREAM, INK, 8)
    v.rr(-330, -150, 330, -96, 26, col, None)
    v.rr(-330, -120, 330, -96, 0, col, None)
    v.text(0, -122, n, 34, WHITE)
    v.text(0, -16, title[0], 58, INK)
    if len(title) > 1:
        v.text(0, 62, title[1], 58, col)


def spinner(v, t):
    for k in range(8):
        a = 2 * math.pi * k / 8
        on = (int(t * 10) - k) % 8
        lv = 1.0 if on == 0 else (0.6 if on == 1 else 0.25)
        v.ell(56 * math.cos(a), 56 * math.sin(a), 15, 15, (int(40 + 200 * lv), int(60 + 150 * lv), int(70 + 120 * lv)), INK, 3)


def loadbar(v, tl):
    p = min(0.99, tl / 1.6) if tl < 1.6 else 0.99
    v.rr(-300, -70, 300, 70, 20, (250, 250, 250), INK, 6)
    v.text(0, -30, "LOADING MEMORY...", 30, INK)
    v.rr(-260, 6, 260, 46, 12, (220, 224, 230), INK, 4)
    v.rr(-256, 10, -256 + 512 * p, 42, 10, MINT, None)
    v.text(0, 26, f"{int(p * 100)}%", 26, INK)


def counter(v, text):
    v.rr(-210, -60, 210, 60, 18, MUSTARD, INK, 6)
    v.text(0, 4, text, 40, INK)


def membar(v, val):
    col = GRN if val > 0.8 else (MUSTARD if val > 0.5 else RED)
    v.rr(-250, -60, 250, 60, 18, (20, 40, 44), MINT, 5)
    v.text(-230, -26, "MEMORY", 24, MINT, anchor="lm")
    v.text(230, -26, f"{int(round(val * 100))}%", 24, WHITE, anchor="rm")
    v.rr(-230, 4, 230, 40, 10, (50, 70, 74), None)
    v.rr(-228, 6, -228 + 456 * max(0.02, val), 38, 9, col, None)


def dialog(v, tl):
    v.rr(-380, -150, 380, 150, 16, (16, 34, 38), MINT, 6)
    v.text(0, -96, "SYSTEM CHECK", 26, MINT)
    v.text(0, -36, "WHAT ARE YOU CARRYING?", 40, WHITE)
    for i, o in enumerate(("A  ?", "B  ?", "C  ?")):
        x = -250 + 250 * i
        hi = int(tl * 3) % 3 == i
        v.rr(x - 100, 30, x + 100, 110, 12, MINT if hi else (40, 70, 74), MINT, 4)
        v.text(x, 70, o, 34, INK if hi else WHITE)


def ruler(v, w_):
    v.line([(-w_, 0), (w_, 0)], MINT, 8)
    for s in (-1, 1):
        v.poly([(s * w_, 0), (s * (w_ - 34), -20), (s * (w_ - 34), 20)], MINT, None)
    v.rr(-170, -76, 170, -24, 14, (16, 34, 38), MINT, 4)
    v.text(0, -50, "SAME DISTANCE", 30, MINT)


def scissors(v, tl):
    c = math.sin(min(1.0, tl / 0.18) * math.pi / 2)
    a = math.radians(26 * (1 - c) + 3)
    for s in (-1, 1):
        rot = s * a
        ca, sa = math.cos(rot), math.sin(rot)
        P = lambda x, y: (x * ca - y * sa, x * sa + y * ca)
        v.poly([P(-20, -10), P(170, -6), P(180, 0), P(170, 6), P(-20, 10)], (220, 224, 232), INK, 4)
        hx, hy = P(-70, s * 30)
        v.ell(hx, hy, 40, 30, CORAL, INK, 6)
        v.ell(hx, hy, 18, 12, (60, 46, 40), None)
    v.ell(0, 0, 9, 9, BRASS, INK, 3)


def clapper(v, tl, text):
    c = 1 - min(1.0, tl / 0.15)
    v.rr(-200, -40, 200, 130, 10, (30, 30, 34), INK, 5)
    v.text(0, 50, text, 48, WHITE)
    a = math.radians(-24 * c)
    ca, sa = math.cos(a), math.sin(a)
    P = lambda x, y: (-200 + (x + 200) * ca - (y + 40) * sa, -40 + (x + 200) * sa + (y + 40) * ca)
    v.poly([P(-200, -40), P(200, -40), P(200, -90), P(-200, -90)], (240, 240, 240), INK, 5)
    for k in range(5):
        x = -170 + k * 80
        v.poly([P(x, -40), P(x + 40, -40), P(x + 70, -90), P(x + 30, -90)], (30, 30, 34), None)


def suitcase(v, tl, shut):
    c = WD.smooth(WD.clip01((tl - shut) / 0.25)) if shut is not None else 0.0
    v.rr(-150, -20, 150, 120, 16, CORAL, INK, 6)
    ang = math.radians(-100 * (1 - c))
    ca, sa = math.cos(ang), math.sin(ang)
    P = lambda x, y: (-150 + (x + 150) * ca - (y + 20) * sa, -20 + (x + 150) * sa + (y + 20) * ca)
    v.poly([P(-150, -20), P(150, -20), P(150, -70), P(-150, -70)], (226, 100, 88), INK, 5)
    v.rr(-40, -110 + 40 * c, 40, -86 + 40 * c, 8, None, INK, 6) if c > 0.9 else None
    for x in (-110, 110):
        v.rr(x - 12, 40, x + 12, 120, 4, MUSTARD, None)


def luggage(v, text, col=MUSTARD):
    w = WD.font(WD.FONT_XB, 100).getlength(text) / 100 * 15 + 30
    v.poly([(-w, -26), (w - 12, -26), (w + 12, 0), (w - 12, 26), (-w, 26)], col, INK, 4)
    v.ell(w - 10, 0, 6, 6, CREAM, INK, 2)
    v.text(-6, 2, text, 30, INK)


def equation(v):
    v.rr(-440, -110, 440, 110, 24, CREAM, INK, 6)
    v.rr(-410, -70, -300, 80, 6, TEAL, INK, 5)                      # door
    v.ell(-322, 10, 6, 6, BRASS, None)
    v.text(-250, 2, "+", 80, INK)
    v.ell(-110, 0, 86, 64, (250, 170, 180), INK, 6)                 # full brain
    for k in range(5):
        v.rr(-170 + k * 26, -110 + (k % 2) * 10, -146 + k * 26, -80 + (k % 2) * 10, 4, (MUSTARD, MINT, CORAL)[k % 3], INK, 2)
    v.text(60, 2, "=", 80, INK)
    v.text(250, 2, "FORGOT", 64, RED)


def charger_big(v, tl):
    v.rr(-70, -120, 70, 60, 26, (250, 250, 250), INK, 7)
    for x in (-30, 30):
        v.rr(x - 12, -200, x + 12, -120, 6, (200, 204, 210), INK, 5)
    v.line([(0, 60), (40, 160), (-60, 260), (20, 340)], (250, 250, 250), 26)
    v.line([(0, 60), (40, 160), (-60, 260), (20, 340)], INK, 4)
    if tl > 0.2:
        for k in range(6):
            a = 2 * math.pi * k / 6 + tl
            v.line([(150 * math.cos(a), -40 + 150 * math.sin(a)), (190 * math.cos(a), -40 + 190 * math.sin(a))], MUSTARD, 8)


def word_vs_pic(v):
    v.rr(-420, -150, 420, 150, 24, CREAM, INK, 6)
    v.text(-210, -100, "WORD", 30, GREY)
    v.text(-210, 10, "charger", 46, GREY, fnt=WD.FONT_HAND)
    v.text(210, -100, "PICTURE", 30, GRN)
    v.rr(160, -60, 260, 40, 18, (250, 250, 250), INK, 5)
    for x in (190, 230):
        v.rr(x - 8, -100, x + 8, -60, 4, (200, 204, 210), INK, 3)
    v.line([(210, 40), (230, 90)], INK, 6)
    v.text(-210, 100, "hard to hold", 28, GREY)
    v.text(210, 100, "easy to hold", 28, GRN)
    v.line([(0, -120), (0, 120)], (220, 210, 190), 4)


def floorplan(v, tl):
    v.rr(-380, -150, 380, 150, 18, (16, 34, 38), MINT, 5)
    v.rr(-340, -110, -40, 110, 8, (30, 70, 76), MINT, 4)
    v.rr(40, -110, 340, 110, 8, (90, 50, 60), (240, 150, 130), 4)
    v.rr(-50, -30, 50, 30, 4, (16, 34, 38), None)
    v.text(-190, -80, "A", 36, MINT)
    v.text(190, -80, "B", 36, (240, 150, 130))
    pts = [(-200, 50), (190, 50), (190, 0), (-200, 0)]
    u = min(1.0, tl / 2.0) * 3
    path = [pts[0]]
    for i in range(3):
        if u <= i:
            break
        a, b = pts[i], pts[i + 1]
        w = min(1.0, u - i)
        path.append((a[0] + (b[0] - a[0]) * w, a[1] + (b[1] - a[1]) * w))
    if len(path) > 1:
        v.line(path, MUSTARD, 8)
    v.ell(*path[-1], 16, 16, MUSTARD, INK, 3)


def bubble(v, text, think=False, size=40):
    w = WD.font(WD.FONT_HAND, 100).getlength(text) / 100 * size * 0.53 + 50
    v.ell(0, 0, w, 70, WHITE, INK, 5)
    if think:
        v.ell(-w * 0.4, 100, 20, 20, WHITE, INK, 4)
        v.ell(-w * 0.55, 140, 11, 11, WHITE, INK, 4)
    else:
        v.poly([(-w * 0.25, 58), (-w * 0.05, 62), (-w * 0.42, 128)], WHITE, INK, 4)
    v.text(0, 2, text, size, INK, fnt=WD.FONT_HAND)


def fixcard(v, n, l1, l2, col):
    v.rr(-380, -100, 380, 100, 22, CREAM, INK, 6)
    v.ell(-290, 0, 62, 62, col, INK, 6)
    v.text(-290, 4, str(n), 66, WHITE)
    v.text(-195, -24, l1, 44, INK, anchor="lm")
    v.text(-195, 36, l2, 30, col, anchor="lm")


def bulb(v, tl):
    v.ell(0, -20, 48, 52, (255, 236, 120), INK, 5)
    v.rr(-22, 26, 22, 56, 6, (200, 204, 210), INK, 4)
    for k in range(7):
        a = -math.pi + math.pi * k / 6
        r0 = 66 + 8 * math.sin(tl * 12)
        v.line([(r0 * math.cos(a), -20 + r0 * math.sin(a)), ((r0 + 30) * math.cos(a), -20 + (r0 + 30) * math.sin(a))], MUSTARD, 7)


def qmark(v):
    v.text(0, 0, "?", 110, CORAL, stroke=6, sf=INK)


def signoff(v):
    v.rr(-390, -90, 390, 90, 22, TEAL, BRASS, 8)
    v.text(0, 6, "LOWKEY EXPLAINED.", 56, CREAM)


def tablebox(v):
    v.rr(-60, -48, 60, 48, 6, (214, 168, 110), INK, 5)
    v.line([(-60, -32), (60, -32)], INK, 3)


HALF = dict(chapter=160, tag=50, loadbar=80, counter=70, membar=70, dialog=160, fix=110, sign=100, equation=120, wordpic=160,
            floorplan=160, clapper=140)
FOLLOW = ("spinner", "bulb", "qmark", "fbubble")
WORLD = ("scissors", "suitcase", "luggage", "tablebox", "charger", "ruler", "spot")


def icon(f, cam, it, t, T, S):
    k = it["k"]
    a0 = R(T, it.get("at", 0.0))
    until = R(T, it.get("until"))
    if t < a0 or (until is not None and t > until + 0.2):
        return
    tl = t - a0
    if k == "flash":
        a = 1 - tl / 0.18
        if a > 0:
            f.alpha_composite(Image.new("RGBA", f.size, (*it.get("col", (255, 255, 255)), int(200 * a))))
        return
    if k == "tint":
        a = it.get("a", 60) * min(1.0, tl / 0.4)
        f.alpha_composite(Image.new("RGBA", f.size, (*it["col"], int(a))))
        return
    if k == "doorpass":
        doorpass(f, tl, it.get("col", CREAM), it.get("d", 0.5))
        return
    if k == "brain":
        kit.brain(f, cam, it["x"], it["y"], it.get("s", 1.0) * pop(t, a0, 0.3), t, look=(math.sin(t * 2), 0), wobble=it.get("wobble", 0.0))
        return
    fade = 1 - WD.clip01((t - until) / 0.2) if until is not None else 1.0
    x, y, s = it.get("x", 540), it.get("y", 560), it.get("s", 1.0)
    if k in FOLLOW:
        hx, hy, hs, *_ = S["hero"].loc(t)
        x, y, s = hx + it.get("dx", 0) * hs, hy - (300 + it.get("dy", 0)) * hs, it.get("s", 1.0) * hs / 2.0
    elif k == "spot":                                   # spotlight on a doorway
        cx = E.X(it["wx"])
        a = min(1.0, tl / 0.3)
        lay = Image.new("RGBA", f.size, (0, 0, 0, int(120 * a)))
        d = ImageDraw.Draw(lay)
        p0, p1 = e2s(cam, cx - 170, E.HZ - E.DOOR_H - 120), e2s(cam, cx + 170, E.HZ + 70)
        d.ellipse([p0[0], p0[1], p1[0], p1[1]], fill=(0, 0, 0, 0))
        f.alpha_composite(lay)
        return
    if k == "membar":
        val = keyed(T, it["vals"], t)
    if WD.LANDSCAPE and k in HALF and not it.get("fixed"):
        top = cam.cy - WD.OUT_H / 2 / cam.z
        y = max(y, top + 70 / cam.z + HALF[k] * s)
    if k in WORLD:
        v = V(f, cam, x, y, 900, s, alpha=fade)
    else:
        u = pop(t, a0, 0.3)
        v = V(f, cam, x, y + 4 * math.sin(t * 2 + x), 700, s * u, rot=it.get("rot", 0), alpha=fade)
    if k == "tag":
        tag(v, it["text"], it.get("col", CORAL), it.get("size", 46), it.get("fg", WHITE))
    elif k == "chapter":
        chapter(v, it["n"], it["title"], it.get("col", CORAL))
    elif k == "spinner":
        spinner(v, t)
    elif k == "loadbar":
        loadbar(v, tl)
    elif k == "counter":
        counter(v, it["text"])
    elif k == "membar":
        membar(v, val)
    elif k == "dialog":
        dialog(v, tl)
    elif k == "ruler":
        ruler(v, it.get("w", 300))
    elif k == "scissors":
        scissors(v, tl)
    elif k == "clapper":
        clapper(v, tl, it.get("text", "SCENE 2"))
    elif k == "suitcase":
        suitcase(v, tl, R(T, it["shut"]) - a0 if it.get("shut") is not None else None)
    elif k == "luggage":
        luggage(v, it["text"], it.get("col", MUSTARD))
    elif k == "equation":
        equation(v)
    elif k == "charger":
        charger_big(v, tl)
    elif k == "wordpic":
        word_vs_pic(v)
    elif k == "floorplan":
        floorplan(v, tl)
    elif k in ("bubble", "fbubble"):
        bubble(v, it["text"], it.get("think", False), it.get("size", 40))
    elif k == "fix":
        fixcard(v, it["n"], it["l1"], it["l2"], it.get("col", CORAL))
    elif k == "bulb":
        bulb(v, tl)
    elif k == "qmark":
        qmark(v)
    elif k == "sign":
        signoff(v)
    elif k == "tablebox":
        tablebox(v)
    v.done()


def fly(it, T, t):
    """Moving luggage tags: from (x0, y0) to (x1, y1) between anchors a -> b."""
    return it


# ----------------------------------------------------------------------------- shot builder
_EP = None


def ex(x, fn=ST, moves=(), y=HY, s=HS, keys=(), **kw):
    return dict(x=x, y=y, s=s, fn=fn, kw=kw, moves=moves, keys=keys)


def shot(env, music, lines, hero=(), moves=(), icons=(), cam=None, sfx=(), extras=(), follow=None, punches=(), notes="", amb=None,
         door=None, trans="cut"):
    n = len(BEATS) + 1
    if isinstance(lines, str):
        lines = [lines]
    lns = [N(x[0], say=x[1]) if isinstance(x, tuple) else N(x) for x in lines]

    def mvs(T, spec):
        out = []
        for (kind, a, b, kw) in spec:
            d = dict(kw)
            d.update(kind=kind, t0=R(T, a), t1=R(T, b))
            out.append(d)
        return out

    def build(T):
        keys = [(R(T, w), mk(fn, **kw), "io") for (w, fn, kw) in (hero or [H(0, ST)])]
        actor = Actor(keys, mvs(T, moves), seed=n)
        if follow:
            cams = follow_cam(actor, T.dur, **follow)
        else:
            cams = [(R(T, w), *c) for (w, *c) in (cam or [(0, 540, 900, 1.08), ("end", 540, 900, 1.16)])]
        for p in punches:
            cams = punch(cams, R(T, p))
        actors = []
        for i, e in enumerate(extras):
            ek = [(0.0, e["fn"](x=e["x"], y=e["y"], scale=e["s"], **e["kw"]), "io")]
            ek += [(R(T, w), fn(x=e["x"], y=e["y"], scale=e["s"], **{**e["kw"], **kw}), "io") for (w, fn, kw) in e["keys"]]
            actors.append(("extra", Actor(ek, mvs(T, e["moves"]), seed=n * 10 + i, extra=True)))
        actors.append(("hero", actor))
        sf = [(R(T, w), nm, g) for (w, nm, g) in sfx] + actor.steps()
        return dict(cam=cams, sfx=sf, hero=actor, actors=actors)

    holder = {}

    def under(f, cam, t, T, S):
        if env in E.DOORS:
            draw_leaf(f, cam, env, keyed(T, door, t) if door else 0.0)

    def over(f, cam, t, T, S):
        hy = S["hero"].loc(t)[1]
        occlude(f, cam, env, holder["b"], t, hy)
        for it in icons:
            icon(f, cam, it, t, T, S)

    b = Beat(f"s{n:02d}", music, env, lns, build, under=under, over=over, music=music, until=None, pad=0.1, notes=dict(action=notes),
             amb=amb, trans=trans)
    holder["b"] = b
    BEATS.append(b)
    return n


def lab(text, y=330, at=0.0, col=CORAL, x=540, size=46, **kw):
    return dict(k="tag", text=text, col=col, x=x, y=y, at=at, size=size, **kw)


def mv(kind, a, b, **kw):
    return (kind, a, b, kw)


import sys as _sys  # noqa: E402
_EP = _sys.modules[__name__]

DOOR_K = E.HZ - E.DOOR_H - 60          # world y just above a doorway
BEYOND = at(962)                        # standing just inside the next room, past the doorway
FAR = at(1080)
MID = at(1180)
OPEN = 80
KX, LX, VXW = 470, 540, 540             # door world x in kitchen / living room / sim
MEM = dict(k="membar", x=760, y=360, s=0.75)

# ============================================================================= HOOK
M = "kitchen_funk"
shot("m_kitchen", M, ["You walk into the kitchen.", "With a *mission*."],
     hero=[H(0, ST, x=KX, **BEYOND), H("mission", C.confident, x=560)],
     moves=[mv("walk", 0.35, ("mission", 0.1), x=560, y=1300, s=2.0)],
     door=[(0, 0), (0.4, OPEN)], sfx=[(0.0, "door_open", 0.6)],
     cam=[(0, 500, 860, 1.08), ("end", 560, 940, 1.18)],
     notes="He pushes the kitchen door open and strides IN toward camera, out of the doorway (wall hides him until he's through)")
shot("m_kitchen", M, ["You stop.", "And... *nothing*."],
     hero=[H(0, ST, x=560)], moves=[mv("freeze", 0.0, "end", f=-1)], door=[(0, OPEN)],
     icons=[dict(k="spinner", at="nothing", s=1.2, dy=60)],
     sfx=[(0.0, "scratch", 0.45), ("nothing", "loading", 0.5)], cam=[(0, 560, 940, 1.18), ("end", 560, 900, 1.42)],
     notes="Stops dead mid-stride, finger up... and it slowly drops. Spinner over his head")
M = "lobby_bossa"
shot("m_kitchen", M, ["You just stand there.", "Like a *loading screen*."],
     hero=[H(0, ST, x=560, look=(0, 0.3))], moves=[mv("look", 0.3, "end", n=1.0)], door=[(0, OPEN)],
     icons=[dict(k="spinner", at=0.0, s=1.2, dy=60), dict(k="loadbar", x=540, y=520, at="loading", s=0.8)],
     sfx=[("loading", "loading", 0.5)], cam=[(0, 560, 900, 1.32), ("end", 560, 900, 1.25)],
     notes="Elevator music. He looks around blankly; loading bar crawls to 99% and sticks")
shot("m_kitchen", M, ["Why does this happen *every single time*?"],
     hero=[H(0, C.shrug, x=560)], moves=[mv("hop", 0.0, 0.4, h=14, n=1)], door=[(0, OPEN)],
     icons=[dict(k="counter", text="THIS WEEK: 7", x=540, y=520, at="every", s=0.8)],
     sfx=[("every", "pop", 0.5)], cam=[(0, 560, 920, 1.15), ("end", 560, 920, 1.2)], notes="Shrugs at camera")
shot("m_kitchen", M, ["Most people blame their memory.", "Getting *old*.", "Being *tired*."],
     hero=[H(0, C.scratch_head, x=600), H("old", C.sad, x=600)], moves=[mv("scratch", 0.0, ("old", -0.1))], door=[(0, OPEN)],
     icons=[lab("OLD?", y=560, at="old", col=GREY, x=330), lab("TIRED?", y=700, at="tired", col=GREY, x=300)],
     sfx=[("old", "deflate", 0.4), ("tired", "deflate", 0.4)], cam=[(0, 580, 920, 1.12), ("end", 560, 920, 1.16)],
     notes="Scratches head, then sags")
P_FAKE0 = shot("m_kitchen", "kitchen_funk", ["But the real suspect?", "The *door* you just walked through."],
               hero=[H(0, C.sad, x=600), H("door", C.point_left, x=600, look=(-1, -0.3))],
               moves=[mv("turn", 0.2, ("suspect", 0.2), fa=0.2, fb=-0.8)],
               door=[(0, OPEN), (("door", 0.3), OPEN), (("door", 1.0), 0)],
               icons=[dict(k="spot", wx=KX, at="door"), lab("SUSPECT", y=DOOR_K - 40, at="door", col=RED, x=KX, size=40)],
               sfx=[("door", "impact", 0.6), (("door", 0.95), "door_shut", 0.7)],
               cam=[(0, 580, 920, 1.12), ("door", 520, 860, 1.25), ("end", 500, 850, 1.32)], punches=["door"],
               notes="HEAD FAKE: he turns round, spotlight on the doorway... the door slowly swings shut by itself")
shot("m_vr", "sim_glass", ["Sounds fake.", "Scientists actually *tested* it..."],
     hero=[H(0, C.confused, x=380, **MID)], moves=[mv("look", 0.2, "end", n=1.5)],
     icons=[dict(k="flash", at=0.0, col=(150, 255, 220)), lab("SIMULATION", y=520, at="tested", col=TEAL, size=40)],
     sfx=[(0.0, "glitch", 0.5), ("tested", "riser", 0.35)], cam=[(0, 500, 900, 1.05), ("end", 520, 900, 1.12)],
     notes="RE-HOOK: he blinks into a wireframe video-game building and looks around")

# ============================================================================= 1 · THE DOOR TEST
M = "sim_glass"
P1 = shot("m_vr", M, ["Step one: the *experiment*."],
          hero=[H(0, ST, x=-120, **MID)], moves=[mv("walk", 0.0, ("experiment", 0.3), x=330, **MID)],
          icons=[dict(k="chapter", n="STEP 1", title=("THE DOOR", "TEST"), x=540, y=520, at=0.1, s=0.72, col=TEAL),
                 dict(k="tablebox", x=250, y=E.HZ + 30 - 158 * SA(E.HZ + 30), s=SA(E.HZ + 30) * 0.9)],
          sfx=[(0.0, "whoosh", 0.3)], follow=dict(z=1.06, x_bias=0.5), notes="Walks into Room A toward the first table")
shot("m_vr", M, ["Researchers had people *carry* objects through a video-game building,", "table to *table*."],
     hero=[H(0, ST, x=330, **MID), H("carry", C.carry, x=330, **MID)],
     moves=[mv("crouch", ("carry", -0.5), ("carry", 0.05), f=-1), mv("walk", ("carry", 0.3), "end", x=700, **MID, keep_arms=True)],
     icons=[dict(k="tablebox", x=250, y=E.HZ + 30 - 158 * SA(E.HZ + 30), s=SA(E.HZ + 30) * 0.9, until=("carry", -0.05))],
     sfx=[("carry", "pop", 0.5)], follow=dict(z=1.06, x_bias=0.5),
     notes="Picks the box up off the table and carries it across the room")
shot("m_vr", M, ["Then they'd suddenly ask:", ("*\"What are you carrying right now?\"*", "What are you carrying right now?")],
     hero=[H(0, C.carry, x=700, **MID), H("what", C.carry, x=700, look=(0, 1), brow_tilt=1.0, mouth="flat", mouth_k=0.6, **MID)],
     icons=[dict(k="dialog", x=540, y=520, at="what", s=0.75)],
     sfx=[("what", "ding", 0.5)], cam=[(0, 620, 900, 1.1), ("end", 640, 900, 1.16)],
     notes="A game pop-up asks; he looks down at the closed box")
shot("m_vr", M, ["People who had just walked through a *doorway* forgot more..."],
     hero=[H(0, C.carry, x=640, **MID)],
     moves=[mv("walk", 0.0, ("forgot", 0.0), x=VXW, keep_arms=True, **BEYOND)],
     door=[(0, OPEN)],
     icons=[dict(MEM, vals=[(0, 1.0), (("doorway", 0.35), 1.0), (("forgot", 0.2), 0.55)], at=0.0, fixed=False)],
     sfx=[("forgot", "deflate", 0.5)], cam=[(0, 600, 900, 1.08), ("end", 540, 840, 1.28)],
     notes="He carries the box away from us THROUGH the doorway into Room B; the memory bar drops as he crosses")
shot("m_vr_long", M, ["than people who walked the exact same distance inside *one room*."],
     hero=[H(0, C.carry, x=60, **MID)], moves=[mv("walk", 0.0, "end", x=1020, keep_arms=True, **MID)],
     icons=[dict(MEM, vals=[(0, 1.0)], at=0.0), dict(k="ruler", x=540, y=1270, at="same", s=1.0, w=440)],
     sfx=[("same", "pop", 0.4)], follow=dict(z=1.02, x_bias=0.5), notes="Same walk across ONE long room: memory stays full")
P_FAKE1 = shot("m_vr", M, ["Same steps.", "Same time.", "*One door.*"],
               hero=[H(0, ST, x=760, **MID), H("one", C.point_left, x=760, look=(-1, -0.4), **MID)], door=[(0, OPEN)],
               icons=[lab("SAME STEPS", y=480, at="steps", col=GRN, x=330, size=38),
                      lab("SAME TIME", y=600, at="time", col=GRN, x=330, size=38),
                      dict(k="spot", wx=VXW, at="one"), lab("ONE DOOR", y=DOOR_K - 40, at="one", col=RED, x=VXW, size=40)],
               sfx=[("steps", "ding", 0.4), ("time", "ding", 0.4), ("one", "impact", 0.6)],
               cam=[(0, 600, 900, 1.08), ("one", 580, 880, 1.15), ("end", 560, 870, 1.22)], punches=["one"],
               notes="HEAD FAKE: everything was equal except the doorway; he points at it")
shot("m_vr", M, ["So what is a door *doing* to your brain?"],
     hero=[H(0, C.think, x=760, **MID)], moves=[mv("walk", 0.4, "end", x=600, **FAR)], door=[(0, OPEN)],
     sfx=[("doing", "riser", 0.4)], cam=[(0, 600, 880, 1.12), ("end", VXW, 840, 1.7)],
     notes="RE-HOOK: he edges toward the doorway; the camera dollies right into it")

# ============================================================================= 2 · THE SCENE CUT
M = "reel_swing"
P2 = shot("m_edit", M, ["Step two: your brain doesn't record life like *one long video*."],
          hero=[H(0, ST, x=180, look=(0.4, -1))], moves=[mv("walk", 0.4, "end", x=640, keep_arms=False)],
          icons=[dict(k="doorpass", col=(90, 210, 180), d=0.5),
                 dict(k="chapter", n="STEP 2", title=("THE SCENE", "CUT"), x=540, y=E.STRIP_Y, at=0.35, s=0.6, fixed=True, col=MUSTARD, until=("video", -0.2))],
          sfx=[(0.0, "whoosh_up", 0.4), ("video", "reel", 0.4)], follow=dict(z=1.0, x_bias=0.55, dy=-120),
          notes="Camera flies through the doorway into the editing bay; he strolls under the giant film strip of his day")
shot("m_edit", M, ["It *cuts* it into scenes.", "Scientists call those cuts *\"event boundaries.\"*"],
     hero=[H(0, ST, x=640, look=(-0.3, -1)), H("cuts", C.shocked, x=640)], moves=[mv("jump", "cuts", ("cuts", 0.5), h=50)],
     icons=[dict(k="scissors", x=540 if not WD.LANDSCAPE else 560, y=E.STRIP_Y, s=0.9, at=("cuts", -0.25)),
            dict(k="scissors", x=540 if not WD.LANDSCAPE else 560, y=E.STRIP_Y, s=0.9, at=("event", -0.2)),
            lab("EVENT BOUNDARIES", y=E.STRIP_Y + 260, at="event", col=MUSTARD, fg=INK, size=44)],
     sfx=[("cuts", "snip", 0.5), ("event", "snip", 0.5)], cam=[(0, 600, 820, 1.05), ("end", 580, 800, 1.1)],
     notes="Giant scissors snip the strip right at a door frame; he jumps")
shot("m_hall", M, ["And a doorway is the *perfect cut*.", "New room.", "New *scene*."],
     hero=[H(0, ST, x=540, y=1300, s=2.0)], moves=[mv("walk", 0.3, "end", x=540, **at(1020))],
     icons=[dict(k="doorpass", col=(214, 110, 96), d=0.45), dict(k="clapper", x=540, y=420, at="scene", s=0.7)],
     sfx=[(0.0, "whoosh", 0.4), ("scene", "clapper", 0.4)], cam=[(0, 540, 900, 1.05), ("end", 540, 860, 1.2)],
     notes="He walks AWAY from us down the endless hotel corridor of doors; clapper: SCENE 2")
shot("m_lobby", M, ["So your brain *packs up* the last scene..."],
     hero=[H(0, C.confused, x=260)],
     extras=[ex(820, ST, s=1.5, y=1180, costume="friend", keys=[H("packs", C.present)])],
     icons=[dict(k="suitcase", x=600, y=1160, s=0.8, at=0.0),
            dict(k="luggage", text="KITCHEN", x=600, y=1010, s=0.8, at=0.1, until="packs"),
            dict(k="luggage", text="FRIDGE", x=640, y=930, s=0.8, at=0.3, until=("packs", 0.3)),
            dict(k="luggage", text="WHY I GOT UP", x=560, y=850, s=0.8, at=0.5, col=CORAL)],
     sfx=[(0.0, "bellhop", 0.4), ("packs", "pop", 0.4)], cam=[(0, 560, 900, 1.08), ("end", 560, 900, 1.14)],
     notes="The bellhop (working memory) packs the old scene's tags into a suitcase")
shot("m_lobby", M, ["including the *reason* you got up."],
     hero=[H(0, C.confused, x=260), H("reason", C.point_right, x=260, mouth="O", mouth_k=1.0)],
     moves=[mv("run", ("reason", 0.15), "end", x=430)],
     extras=[ex(820, C.present, s=1.5, y=1180, costume="friend", moves=[mv("walk", ("reason", 0.3), "end", x=1250)])],
     icons=[dict(k="suitcase", x=600, y=1160, s=0.8, at=0.0, shut="reason", until=("reason", 0.25)),
            dict(k="luggage", text="WHY I GOT UP", x=600, y=1060, s=0.8, at=0.0, col=CORAL, until=("reason", -0.1))],
     sfx=[("reason", "suitcase", 0.6)], cam=[(0, 560, 900, 1.12), ("end", 620, 900, 1.12)],
     notes="The 'WHY I GOT UP' tag goes in, the case snaps shut, the bellhop wheels it off; he chases a few steps")
shot("m_living", M, ["Okay, easy fix:", "just walk back to the first room, *right*?"],
     hero=[H(0, C.confident, x=760), H("walk", C.point_left, x=760, look=(-1, -0.2))], door=[(0, 0)],
     icons=[dict(k="fbubble", text="easy.", at="okay", dx=-70, dy=40)],
     sfx=[("right", "riser", 0.35)], cam=[(0, 680, 920, 1.12), ("end", 640, 900, 1.2)],
     notes="RE-HOOK: confident in the living room, pointing back at the doorway")

# ============================================================================= 3 · THE WALK BACK
M = "walkback_pizz"
P3 = shot("m_kitchen", M, ["Step three: the walk of shame back to the *couch*."],
          hero=[H(0, C.sad, x=560)], moves=[mv("trudge", 0.3, "end", x=KX, **BEYOND)], door=[(0, 0), (0.3, OPEN)],
          icons=[dict(k="chapter", n="STEP 3", title=("THE WALK", "BACK"), x=540, y=500, at=0.1, s=0.68, col=CORAL)],
          sfx=[(0.1, "door_open", 0.5)], cam=[(0, 540, 920, 1.12), ("end", 480, 860, 1.25)],
          notes="He trudges AWAY from us back out through the kitchen door")
shot("m_vr", M, ["In a follow-up study, some people walked through doors *back* into the room they started in."],
     hero=[H(0, C.carry, x=VXW, **BEYOND)], moves=[mv("walk", 0.6, "end", x=640, keep_arms=True, **MID)], door=[(0, OPEN)],
     icons=[dict(k="floorplan", x=540, y=500, at=0.2, s=0.72), dict(MEM, vals=[(0, 0.55)], y=780, at=0.4)],
     sfx=[(0.2, "pop", 0.4)], cam=[(0, VXW, 860, 1.2), ("end", 600, 900, 1.08)],
     notes="Map: Room A -> B -> back to A. He comes back OUT of the doorway toward us, carrying the box")
P_FAKE2 = shot("m_vr", M, ["Going back *didn't help*.", "Their memory still *dropped*."],
               hero=[H(0, C.carry, x=640, **MID), H("dropped", C.carry, x=640, look=(0, 1), mouth="frown", mouth_k=0.7, **MID)],
               icons=[dict(MEM, vals=[(0, 0.55), (("dropped", 0.0), 0.55), (("dropped", 0.4), 0.32)], at=0.0),
                      dict(k="qmark", at="help", dy=40, s=0.8)],
               sfx=[("help", "scratch", 0.5), ("dropped", "deflate", 0.6)], cam=[(0, 620, 900, 1.1), ("end", 640, 900, 1.25)],
               punches=["help"], notes="HEAD FAKE: back in the right room... and the bar drops even more")
shot("m_edit", M, ["A second door is just a *second cut*."],
     hero=[H(0, C.cringe, x=420)],
     icons=[dict(k="scissors", x=700 if not WD.LANDSCAPE else 860, y=E.STRIP_Y, s=0.9, at=("second#2", -0.25)),
            lab("CUT #2", y=E.STRIP_Y + 250, at="second#2", col=CORAL, size=44, x=700)],
     sfx=[("second#2", "snip", 0.5)], cam=[(0, 560, 820, 1.05), ("end", 560, 800, 1.1)], notes="Snip number two")
P_FAKE3 = shot("m_vr", M, ["But here's the *twist*:", "when other scientists repeated the test,", "the doors barely *mattered*..."],
               hero=[H(0, C.carry, x=VXW, **BEYOND)], moves=[mv("walk", ("when", 0.0), ("mattered", 0.0), x=620, keep_arms=True, **MID)],
               door=[(0, OPEN)],
               icons=[lab("2021: THE REPEAT", y=480, at="twist", col=MUSTARD, fg=INK, size=42),
                      dict(MEM, vals=[(0, 1.0)], y=620, at="repeated")],
               sfx=[("twist", "scratch", 0.6), ("mattered", "ding", 0.5)], cam=[(0, VXW, 860, 1.15), ("end", 600, 900, 1.1)],
               punches=["twist"], notes="HEAD FAKE 2: same walk through the door... and the memory bar stays at 100%")
shot("m_lobby", M, ["unless people's minds were already *busy*,", "juggling other stuff."],
     hero=[H(0, ST, x=420, eye_size=1.15)], moves=[mv("juggle", 0.0, "end", hz=2.6)],
     extras=[ex(860, ST, s=1.5, y=1180, costume="friend", moves=[mv("tremble", "busy", "end")])],
     icons=[dict(k="luggage", text="EMAIL", x=300, y=780, s=0.7, at="busy", rot=-8),
            dict(k="luggage", text="MOM CALLED", x=540, y=700, s=0.7, at=("busy", 0.2), rot=6),
            dict(k="luggage", text="PASTA: 8 MIN", x=420, y=620, s=0.7, at=("busy", 0.4), rot=-4),
            dict(k="luggage", text="WIFI PASSWORD", x=800, y=760, s=0.6, at="juggling", rot=10),
            dict(k="luggage", text="DENTIST", x=860, y=880, s=0.6, at=("juggling", 0.3), rot=-12)],
     sfx=[("busy", "pop", 0.4), (("busy", 0.2), "pop", 0.4), (("busy", 0.4), "pop", 0.4), ("juggling", "pop", 0.4)],
     cam=[(0, 560, 900, 1.08), ("end", 560, 880, 1.14)], notes="He juggles; the bellhop trembles under a tower of tags")
shot("m_living", M, ["So the door isn't the whole villain.", "It's a door *plus* a full brain."],
     hero=[H(0, ST, x=780), H("plus", C.point_left, x=780, look=(-1, -0.3))], door=[(0, 0)],
     icons=[dict(k="equation", x=540, y=500, at="plus", s=0.68)],
     sfx=[("plus", "stamp", 0.5), (("plus", 0.6), "riser", 0.3)], cam=[(0, 640, 900, 1.1), ("end", 620, 880, 1.18)],
     notes="RE-HOOK: door + full brain = forgot")

# ============================================================================= 4 · BEAT THE DOOR
M = "bright_keys"
P4 = shot("m_hall", M, ["Step four: how to *beat* the door."],
          hero=[H(0, C.confident, x=540, **at(1000))], moves=[mv("walk", 0.1, "end", x=540, y=1300, s=2.0)],
          icons=[dict(k="doorpass", col=(214, 110, 96), d=0.45),
                 dict(k="chapter", n="STEP 4", title=("BEAT THE", "DOOR"), x=540, y=520, at=0.2, s=0.68, col=GRN)],
          sfx=[(0.0, "whoosh", 0.4), ("beat", "impact", 0.4)], cam=[(0, 540, 860, 1.2), ("end", 540, 920, 1.08)],
          notes="He marches TOWARD camera down the corridor, ready")
shot("m_living", M, ["Fix one: say it out loud before you *move*.",
                     ("*\"Charger. Charger. Charger.\"*", "Charger. Charger. Charger.")],
     hero=[H(0, C.present, x=300), H("charger", ST, x=300)],
     moves=[mv("walk", ("charger", 0.0), "end", x=LX, **FAR)], door=[(0, 0), (("charger", 0.4), OPEN)],
     icons=[dict(k="fix", n=1, l1="SAY IT OUT LOUD", l2="before you move", x=540, y=460, at=0.0, s=0.72, col=BLUE),
            dict(k="fbubble", text="charger!", at="charger", dx=60, dy=40, until=("charger#2", -0.05)),
            dict(k="fbubble", text="charger!!", at="charger#2", dx=60, dy=40, until=("charger#3", -0.05)),
            dict(k="fbubble", text="CHARGER!", at="charger#3", dx=60, dy=40)],
     sfx=[(("charger", 0.4), "door_open", 0.4)], cam=[(0, 420, 920, 1.08), ("end", 520, 880, 1.15)],
     notes="He repeats it out loud, walking to the door")
shot("m_living", M, ["Repeating it keeps it *active* while you walk."],
     hero=[H(0, ST, x=LX, **FAR)], moves=[mv("walk", 0.0, ("walk", 0.0), x=LX, **BEYOND)], door=[(0, OPEN)],
     icons=[dict(k="fbubble", text="charger charger", at=0.0, dx=40, dy=40, size=34), dict(MEM, vals=[(0, 1.0)], at=0.2)],
     sfx=[("active", "ding", 0.4)], cam=[(0, 540, 880, 1.15), ("end", 540, 840, 1.3)],
     notes="Still saying it, he walks THROUGH the door; memory stays full")
shot("m_kitchen", M, ["Fix two: turn it into a *picture*.", "A *giant charger* stuck in the fridge."],
     hero=[H(0, ST, x=KX, **BEYOND), H("giant", C.excited, x=640)],
     moves=[mv("walk", 0.2, ("giant", -0.1), x=640, y=1300, s=2.0)], door=[(0, OPEN)],
     icons=[dict(k="fix", n=2, l1="MAKE IT A PICTURE", l2="the weirder the better", x=540, y=430, at=0.0, s=0.7, col=MUSTARD),
            dict(k="charger", x=880, y=650, s=0.75, at="giant", rot=-12)],
     sfx=[("giant", "magic", 0.5)], cam=[(0, 540, 880, 1.06), ("end", 680, 900, 1.08)],
     notes="He comes IN through the kitchen door; a giant charger appears stuck in the fridge")
shot("m_kitchen", M, ["Pictures are easier to hold than *words*."],
     hero=[H(0, C.hold_up, x=640)], door=[(0, OPEN)],
     icons=[dict(k="wordpic", x=540, y=480, at=0.1, s=0.68)],
     sfx=[(0.0, "pop", 0.4), ("words", "ding", 0.4)], cam=[(0, 600, 900, 1.12), ("end", 620, 900, 1.16)],
     notes="He holds up the real charger: remembered")
shot("m_hall", M, ["And fix three: put the *phone* down while you walk.", "A busy brain is where the door *wins*."],
     hero=[H(0, C.phone_record, x=540, **at(1060)), H(("phone", 0.5), C.confident, x=540)],
     moves=[mv("walk", 0.0, ("phone", 0.3), x=540, keep_arms=True, **at(1160)), mv("walk", ("phone", 0.6), "end", x=540, y=1300, s=2.0)],
     icons=[dict(k="fix", n=3, l1="PHONE DOWN", l2="free up your brain", x=540, y=460, at=0.0, s=0.7, col=GRN),
            lab("BUSY BRAIN = DOOR WINS", y=640, at="wins", col=RED, size=36)],
     sfx=[(("phone", 0.5), "click", 0.5), ("wins", "impact", 0.4)], cam=[(0, 540, 880, 1.15), ("end", 540, 920, 1.1)],
     notes="Walking toward us staring at his phone... he pockets it and walks on, head up")

# ============================================================================= ENDING
shot("m_edit", M, ["Your memory isn't *broken*.", "Your brain is just a *film editor*...", "who cuts at every door."],
     hero=[H(0, C.confident, x=300), H("editor", C.excited, x=300)],
     icons=[dict(k="brain", x=620, y=E.STRIP_Y + 300, at="editor", s=0.8, wobble=0.3),
            dict(k="scissors", x=780 if not WD.LANDSCAPE else 900, y=E.STRIP_Y, s=0.8, at="cuts")],
     sfx=[("broken", "ding", 0.4), ("cuts", "snip", 0.5)], cam=[(0, 540, 840, 1.05), ("end", 540, 820, 1.1)],
     notes="The brain as editor, snipping at the doors; he laughs")
P_CTA = shot("m_hall", M, ["So be honest:", "what did *YOU* walk in for and forget?", "*Comment DOOR* and tell me. I'll go first:"],
             hero=[H(0, ST, x=540, **at(1120)), H("you", C.point_right, x=540, look=(-0.4, -0.2)), H("comment", C.present, x=540)],
             moves=[mv("walk", 0.0, ("you", 0.0), x=540, y=1300, s=2.0)],
             sfx=[("comment", "pop", 0.5)], cam=[(0, 540, 880, 1.1), ("end", 540, 920, 1.16)],
             notes="Walks up the corridor to camera and asks the viewer")
shot("m_living", M, ["I walked into my room, forgot why,", "walked back *out*...", "and *remembered*.", "In the *hallway*."],
     hero=[H(0, ST, x=600), H("out", ST, x=LX, **BEYOND), H("remembered", C.excited, x=600), H("hallway", C.facepalm, x=600)],
     moves=[mv("walk", 0.0, ("forgot", 0.0), x=LX, **BEYOND), mv("turn", ("forgot", 0.0), ("why", 0.2), fa=0.4, fb=-0.4),
            mv("walk", ("walked#2", 0.0), ("remembered", -0.1), x=600, y=1300, s=2.0)],
     door=[(0, OPEN)],
     icons=[dict(k="qmark", at="forgot", until=("walked#2", 0.3), dy=40, s=0.7), dict(k="bulb", at="remembered", dy=40, s=0.9)],
     sfx=[("remembered", "bulb", 0.6), ("hallway", "wahwah", 0.4)], cam=[(0, 560, 880, 1.15), ("end", 580, 900, 1.25)],
     punches=["hallway"], notes="Walks in, blanks, walks back out toward us... lightbulb... facepalm")
shot("m_lobby", "bright_keys", [("LOWKEY EXPLAINED.", "Lowkey explained.")],
     hero=[H(0, C.wave, x=380, k=0.6)], extras=[ex(820, C.present, s=1.5, y=1180, costume="friend")],
     icons=[dict(k="sign", x=540, y=560, at=0.0, s=0.85)],
     sfx=[(0.0, "bellhop", 0.5)], cam=[(0, 560, 900, 1.08), ("end", 560, 900, 1.08)], notes="Sign-off in the Memory Hotel lobby")

# ----------------------------------------------------------------------------- retention kit
PROGRESS = dict(steps=[(P1, "the door test"), (P2, "the scene cut"), (P3, "the walk back"), (P4, "beat the door")], until=P_CTA)
REVEALS = [P_FAKE0, P_FAKE1, P_FAKE2, P_FAKE3]
COMMENT_CTA = dict(word="DOOR", shot=P_CTA, line="+ what you forgot", at=1.6)
