"""
Episode 5 - Why You Can't Stop Scrolling  (3:00 Short, creator's timed script: one line every 3 s)
'App world' look with thriller edges, 8 scenes / 8 different music cues, narrator Fenrir.
Every line is its own shot, anchored to its timestamp.
"""
import math
import numpy as np
from PIL import Image, ImageDraw
import character as C
import world as WD
import props as PR
import sound as SND
import envs5  # noqa: F401
import kit
from kit import V, VS, pop, lab, labh, hud, head_xy, shake_cam, hand_screen, hero_track, npc, hud_scale
from kit import INK, RED, YEL, GRN, BLU, ORG, WHITE, LS
import ep02_procrastination as E2
import ep04_own_voice as E4
from engine import Beat, N

TITLE = "Why You Can't Stop Scrolling"
HOOKS = ["You opened Instagram for five minutes. Two hours later, you're STILL scrolling.",
         "Your phone is competing for your attention. Make sure you're still in control.",
         "Why can you scroll for three hours... but struggle to study for fifteen minutes?"]
HOOK_CHOICE = "1 — the creator's opening: an everyday moment with a time jump that makes the viewer feel caught."
SOURCES = [
    "Schultz, Dayan & Montague (1997), 'A neural substrate of prediction and reward', Science 275, 1593–1599 (dopamine and reward prediction)",
    "Berridge & Robinson (1998), 'What is the role of dopamine in reward: hedonic impact, reward learning, or incentive salience?', Brain Research Reviews 28, 309–369",
    "Ferster & Skinner (1957), Schedules of Reinforcement — variable-ratio reinforcement and persistent responding",
    "Wood & Neal (2007), 'A new look at habits and the habit–goal interface', Psychological Review 114(4), 843–863",
    "Kushlev, Proulx & Dunn (2016), '\"Silence your phones\": smartphone notifications increase inattention and hyperactivity symptoms', CHI 2016",
    "Duckworth, Gendler & Gross (2016), 'Situational strategies for self-control', Perspectives on Psychological Science 11(1), 35–55",
]
YT_TITLE = "Why You Can't Stop Scrolling (Your Brain Explained) #shorts"
YT_DESCRIPTION = """You opened Instagram for five minutes. Two hours later, you're still scrolling. Why?

• Dopamine helps your brain learn from rewards — and anticipate the next one ("what if the next video is better?")
• Variable reinforcement: like a slot machine, unpredictable rewards keep you checking
• Infinite scroll + autoplay remove natural stopping points
• Habit loops: trigger, behavior, reward — until you unlock your phone without knowing why

How to break it: turn off unnecessary notifications, keep your phone away while studying, make scrolling harder to reach, and stop relying only on willpower.

Your time is your life. Don't spend it watching someone else's.

Sources: Schultz et al. (1997); Berridge & Robinson (1998); Ferster & Skinner (1957); Wood & Neal (2007); Kushlev et al. (2016); Duckworth et al. (2016)."""
HASHTAGS = ["#shorts", "#psychology", "#dopamine", "#brain", "#scrolling", "#productivity", "#animation", "#stickman"]

LEAD, GAP, TARGET = 0.1, 0.2, 180.0
FADE_IN, FADE_OUT = 0.05, 0.6
LUFS = -14.0
SND.VOICES["N"] = ("am_fenrir", 1.1)
SND.MUSIC_GAIN = 0.17
SND.PREROLL = 0.06
MUSIC_DROPS = []

HX, HY, HS = 540, 1300, 2.0
BEATS = []
PINK, GOLD, PURP = (248, 120, 170), (255, 196, 60), (150, 100, 230)


# ----------------------------------------------------------------------------- timing helpers
def R(T, w):
    if w is None:
        return None
    if isinstance(w, (int, float)):
        return float(w)
    if isinstance(w, tuple):
        base, off = w
        return (T.dur if base == "end" else T.w(base)) + off
    return T.dur if w == "end" else T.w(w)


def mkpose(fn, x=HX, s=HS, **kw):
    return fn(x=x, y=HY, scale=s, **kw)


# ----------------------------------------------------------------------------- icon library (local units ~ +-100)
def card(v, kind):
    v.rr(-80, -100, 80, 100, 18, WHITE, INK, 5)
    v.ell(-56, -76, 12, 12, (120, 150, 240), None)
    v.line([(-36, -76), (30, -76)], (200, 206, 220), 7)
    if kind == "laugh":
        face(v, 0, 10, 52, "laugh")
    elif kind == "yawn":
        face(v, 0, 10, 52, "yawn")
    elif kind == "fact":
        v.ell(0, -2, 34, 34, YEL, INK, 5)
        v.rr(-16, 30, 16, 52, 4, (190, 196, 206), INK, 4)
        v.line([(0, -12), (0, 12)], INK, 4)
        v.text(0, 76, "FACT", 22, INK)
    elif kind == "reel":
        v.rr(-50, -30, 50, 50, 8, (40, 40, 50), INK, 4)
        v.poly([(-12, -4), (18, 10), (-12, 24)], WHITE, None)
    elif kind == "star":
        star(v, 0, 10, 50, YEL)
    elif kind == "blur":
        v.rr(-60, -40, 60, 70, 10, (214, 220, 236), None)
        v.text(0, 14, "?", 80, (150, 160, 190))


def face(v, x, y, r, mood):
    v.ell(x, y, r, r, YEL, INK, 5)
    if mood == "laugh":
        for s in (-1, 1):
            v.line([(x + s * r * 0.5 - 10, y - r * 0.2), (x + s * r * 0.5, y - r * 0.32), (x + s * r * 0.5 + 10, y - r * 0.2)], INK, 5)
        v.poly([(x - r * 0.55, y + r * 0.05), (x + r * 0.55, y + r * 0.05), (x, y + r * 0.7)], (120, 30, 40), INK, 4)
    else:
        for s in (-1, 1):
            v.line([(x + s * r * 0.5 - 10, y - r * 0.18), (x + s * r * 0.5 + 10, y - r * 0.18)], INK, 5)
        v.ell(x, y + r * 0.4, r * 0.22, r * 0.3, (120, 30, 40), INK, 4)


def star(v, x, y, r, col):
    pts = []
    for k in range(10):
        a = math.radians(-90 + 36 * k)
        rr = r if k % 2 == 0 else r * 0.45
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    v.poly(pts, col, INK, 5)


def molecule(v, tl):
    """Cute dopamine molecule: benzene ring with OH-OH and an amine tail, with a face."""
    r = 70
    pts = [(r * math.cos(math.radians(60 * k + 30)), r * math.sin(math.radians(60 * k + 30))) for k in range(6)]
    v.ell(0, 0, 120, 120, (255, 230, 120, 70), None)
    v.poly(pts, (255, 236, 160), INK, 7)
    inner = [(0.7 * x, 0.7 * y) for x, y in pts]
    v.line(inner[0:3], INK, 4)
    for (a, txt) in ((210, "OH"), (150, "OH")):
        ex, ey = 70 * math.cos(math.radians(a)), 70 * math.sin(math.radians(a))
        tx, ty = 120 * math.cos(math.radians(a)), 120 * math.sin(math.radians(a))
        v.line([(ex, ey), (tx, ty)], INK, 6)
        v.text(tx - 18 * math.cos(math.radians(a)) * 0 + (-22 if a > 180 else -22), ty + (0 if a == 150 else 0), txt, 30, INK)
    wig = 8 * math.sin(tl * 6)
    v.line([(70, 0), (110, -30 + wig), (150, 0), (190, -30 - wig)], INK, 6)
    v.text(205, -50 - wig, "NH2", 30, INK)
    for s in (-1, 1):
        v.ell(s * 20, -4, 9, 11, INK, None)
    v.line([(-14, 22), (0, 30), (14, 22)], INK, 5)


def slot(v, tl, stops, syms, lever_at=0.2):
    v.rr(-170, -200, 170, 220, 30, (210, 40, 50), INK, 7)
    v.rr(-150, -250, 150, -190, 20, GOLD, INK, 6)
    v.text(0, -220, "JACKPOT", 34, (150, 20, 30))
    for i in range(3):
        x = -100 + i * 100
        v.rr(x - 44, -120, x + 44, 60, 12, WHITE, INK, 5)
        if tl < stops[i]:
            k = int(tl * 14 + i * 3) % 4
            sym(v, x, -30, ["7", "cherry", "star", "x"][k], blur=True)
        else:
            sym(v, x, -30, syms[i])
    v.rr(-120, 100, 120, 170, 14, (150, 24, 36), INK, 5)
    a = -30 + 60 * math.sin(min(1.0, max(0.0, (tl - lever_at) / 0.4)) * math.pi)
    lx, ly = 200, -40
    ex, ey = lx + 90 * math.sin(math.radians(a)), ly - 140 * math.cos(math.radians(a))
    v.line([(170, 20), (lx, ly)], INK, 10)
    v.line([(lx, ly), (ex, ey)], (190, 190, 200), 9)
    v.ell(ex, ey, 22, 22, RED, INK, 5)


def sym(v, x, y, s, blur=False):
    if blur:
        for dy in (-30, 0, 30):
            v.line([(x - 26, y + dy), (x + 26, y + dy)], (200, 200, 210), 6)
        return
    if s == "7":
        v.text(x, y, "7", 74, RED)
    elif s == "cherry":
        v.line([(x - 14, y + 8), (x + 6, y - 30), (x + 18, y + 10)], (60, 130, 60), 5)
        v.ell(x - 16, y + 18, 15, 15, RED, INK, 4)
        v.ell(x + 18, y + 20, 15, 15, RED, INK, 4)
    elif s == "star":
        star(v, x, y, 34, YEL)
    elif s == "x":
        v.text(x, y, "X", 70, (120, 120, 130))
    elif s in ("laugh", "yawn"):
        face(v, x, y, 34, s)
    elif s == "q":
        v.text(x, y, "?", 70, PURP)


def gift(v, tl):
    sh = 6 * math.sin(tl * 20)
    v.rr(-80 + sh, -40, 80 + sh, 80, 10, PINK, INK, 6)
    v.rr(-92 + sh, -76, 92 + sh, -36, 10, (255, 150, 190), INK, 6)
    v.rr(-12 + sh, -76, 12 + sh, 80, 2, GOLD, INK, 4)
    v.text(0, 20, "?", 60, WHITE)


def meter(v, lvl, label, col=GRN):
    v.rr(-36, -150, 36, 150, 36, WHITE, INK, 6)
    h = 280 * max(0.0, min(1.0, lvl))
    if h > 30:
        v.rr(-26, 140 - h, 26, 140, 26, col, None)
    v.text(0, -184, label, 30, INK)


def hand_swipe(f, cam, x, y, s, t, tl, speed=1.6):
    E2.phone_big(f, cam, x, y, s, t, "feed", scroll=tl * 700)
    ph = (tl * speed) % 1
    v = V(f, cam, x, y, 400, s)
    yy = 140 - 220 * WD.smooth(min(1, ph / 0.6))
    v.line([(260, 460), (150, yy + 60)], INK, 26)
    v.ell(130, yy + 40, 30, 36, INK, None)
    if 0.1 < ph < 0.6:
        v.line([(60, yy + 120), (60, yy + 200)], (120, 150, 240), 6)
        v.line([(0, yy + 140), (0, yy + 230)], (120, 150, 240), 6)
    v.done()


def infinity(v, tl):
    pts = []
    for k in range(121):
        a = 2 * math.pi * k / 120
        d = 1 + math.sin(a) ** 2
        pts.append((160 * math.cos(a) / d, 160 * math.sin(a) * math.cos(a) / d))
    v.line(pts, GOLD, 26)
    q = (tl * 0.5) % 1
    a = 2 * math.pi * q
    d = 1 + math.sin(a) ** 2
    v.ell(160 * math.cos(a) / d, 160 * math.sin(a) * math.cos(a) / d, 18, 18, WHITE, INK, 4)


def book_end(v):
    v.poly([(-150, -90), (0, -70), (0, 110), (-150, 90)], WHITE, INK, 6)
    v.poly([(150, -90), (0, -70), (0, 110), (150, 90)], WHITE, INK, 6)
    v.text(-75, 10, "THE", 30, INK)
    v.text(75, 10, "END", 30, INK)


def browser(v):
    v.rr(-150, -110, 150, 110, 16, WHITE, INK, 6)
    v.rr(-150, -110, 150, -70, 16, (220, 226, 240), INK, 6)
    for k, c in enumerate((RED, YEL, GRN)):
        v.ell(-124 + 22 * k, -90, 7, 7, c, None)
    for y in (-40, -10, 20):
        v.line([(-120, y), (100, y)], (200, 206, 220), 8)
    v.rr(-150, 56, 150, 110, 0, (60, 64, 80), None)
    v.text(0, 82, "END OF PAGE", 24, WHITE)


def countdown(v, tl):
    n = max(1, 3 - int(tl / 0.8))
    v.ell(0, 0, 110, 110, (30, 32, 40), INK, 6)
    frac = (tl / 0.8) % 1
    pts = [(96 * math.cos(math.radians(-90 + 360 * u)), 96 * math.sin(math.radians(-90 + 360 * u))) for u in np.linspace(0, frac, 30)]
    if len(pts) > 1:
        v.line(pts, ORG, 12)
    v.text(0, -24, "UP NEXT", 22, WHITE)
    v.text(0, 26, str(n), 70, WHITE)


def gears(v, tl):
    for (cx, cy, r, sp) in ((-50, 0, 70, 1), (70, -40, 46, -1.5)):
        pts = []
        for k in range(48):
            a = 2 * math.pi * k / 48 + tl * sp
            rr = r * (1.0 if (k // 3) % 2 == 0 else 0.82)
            pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
        v.poly(pts, (150, 160, 190), INK, 5)
        v.ell(cx, cy, r * 0.3, r * 0.3, WHITE, INK, 4)


def road(v, tl):
    v.poly([(-60, 160), (60, 160), (14, -120), (-14, -120)], (120, 126, 140), None)
    for k in range(5):
        y = 140 - k * 60
        v.line([(0, y), (0, y - 24)], WHITE, 5)
    v.poly([(-20, -170), (20, -170), (14, -136), (-14, -136)], GOLD, INK, 4)
    v.rr(-6, -136, 6, -120, 2, GOLD, INK, 3)
    v.text(0, -210, "REWARD", 26, INK)


def paths(v):
    v.poly([(-200, -40), (-20, -40), (-20, 120), (-200, 160)], (186, 224, 160), INK, 5)
    v.poly([(20, -120), (200, -160), (200, 160), (20, 120)], (240, 190, 170), INK, 5)
    v.text(-110, 40, "EASY", 34, (40, 110, 50))
    v.text(110, 0, "HARD", 34, (170, 60, 50))
    v.rr(-136, -20, -84, 10, 6, (40, 40, 50), INK, 3)
    v.rr(84, -86, 136, -60, 4, BLU, INK, 3)


def habit_loop(v, tl, lit):
    r = 170
    pts = [(r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a in range(-80, 260, 4)]
    v.line(pts, (60, 160, 130), 12)
    labels = ["TRIGGER", "BEHAVIOR", "REWARD"]
    cols = [ORG, BLU, GRN]
    for i in range(3):
        a = math.radians(-90 + 120 * i)
        x, y = r * math.cos(a), r * math.sin(a)
        on = i < lit
        v.ell(x, y, 62, 62, cols[i] if on else (220, 226, 230), INK, 6)
        v.text(x, y, labels[i], 22, WHITE if on else (120, 126, 136))
    a = math.radians(-90 + tl * 160)
    v.ell(r * math.cos(a), r * math.sin(a), 14, 14, INK, None)


def bell_off(v):
    v.poly([(-60, 50), (-50, -30), (0, -80), (50, -30), (60, 50)], GOLD, INK, 6)
    v.ell(0, 70, 16, 16, GOLD, INK, 5)
    v.line([(-90, -100), (90, 100)], RED, 14)


def drawer(v, tl):
    v.rr(-150, -60, 150, 90, 10, (176, 120, 80), INK, 6)
    v.rr(-100, -10, 100, 40, 8, (196, 140, 96), INK, 4)
    u = WD.clip01(tl / 0.8)
    y = -220 + 200 * WD.smooth(u)
    if u < 1:
        v.rr(-34, y - 60, 34, y + 60, 12, (36, 38, 46), INK, 5)
    else:
        v.text(0, -110, "PHONE AWAY", 26, INK)


def shelf_lock(v, tl):
    v.rr(-140, -60, 140, -40, 4, (176, 120, 80), INK, 5)
    v.rr(-30, -170, 30, -60, 10, (36, 38, 46), INK, 5)
    v.rr(-26, 40, 26, 90, 8, GOLD, INK, 5)
    v.ell(0, 30, 22, 26, None, INK, 7)
    for k in range(4):
        y = 230 - k * 50
        v.line([(-120 + k * 50, y), (-80 + k * 50, y)], INK, 6)
        v.line([(-80 + k * 50, y), (-80 + k * 50, y - 50)], INK, 6)
    v.text(120, 210, "+ STEPS", 28, INK)


def battery(v, lvl, label):
    v.rr(-140, -60, 140, 60, 14, WHITE, INK, 7)
    v.rr(140, -24, 162, 24, 4, INK, None)
    w = 260 * max(0.0, min(1.0, lvl))
    col = GRN if lvl > 0.5 else (ORG if lvl > 0.25 else RED)
    if w > 12:
        v.rr(-130, -50, -130 + w, 50, 8, col, None)
    v.text(0, -96, label, 30, INK)


def hourglass(v, tl, flow=1.0):
    v.poly([(-80, -120), (80, -120), (8, 0), (80, 120), (-80, 120), (-8, 0)], (240, 246, 255), INK, 7)
    u = WD.clip01(tl * 0.35 * flow)
    v.poly([(-60 * (1 - u), -100 + 90 * u), (60 * (1 - u), -100 + 90 * u), (0, -8)], GOLD, None)
    v.poly([(-70, 110), (70, 110), (40 * (1 - u * 0.8), 110 - 80 * u), (-40 * (1 - u * 0.8), 110 - 80 * u)], GOLD, None)
    v.line([(0, -8), (0, 110)], GOLD, 3)


def phone_char(f, cam, x, y, s, t, mood="grin"):
    v = V(f, cam, x, y - 160 * s, 260, s)
    v.rr(-70, -130, 70, 130, 20, (36, 38, 46), INK, 6)
    v.rr(-58, -112, 58, 112, 12, (130, 196, 255), None)
    for sx in (-1, 1):
        v.ell(sx * 22, -20, 10, 12, INK, None)
    if mood == "grin":
        v.line([(-26, 24), (0, 40), (26, 24)], INK, 5)
    else:
        v.line([(-26, 34), (0, 24), (26, 34)], INK, 5)
    v.line([(-70, 0), (-130, -20)], INK, 8)
    v.line([(70, 0), (110, 40)], INK, 8)
    v.line([(-30, 130), (-40, 160)], INK, 8)
    v.line([(30, 130), (40, 160)], INK, 8)
    v.done()


def phone_life(f, cam, x, y, s, t):
    v = V(f, cam, x, y, 300, s)
    v.rr(-150, -280, 150, 280, 36, (36, 38, 46), INK, 7)
    v.rr(-132, -250, 132, 250, 22, (255, 230, 240), None)
    v.done()
    for k in range(8):
        cx = x + (-90 + (k * 37) % 180) * s
        cy = y + (-200 + ((t * 120 + k * 61) % 380)) * s
        vv = V(f, cam, cx, cy, 20, s)
        vv.rr(-6, -10, 6, 10, 2, [PINK, GOLD, BLU, GRN][k % 4], None)
        vv.done()
    p = C.excited(costume="pal", happy_eyes=1.0, x=x, y=y + 200 * s, scale=0.8 * s, yoff=20 * abs(math.sin(t * 6)))
    im, (ox, oy) = C.render(p, p["scale"] * cam.z)
    X, Y = cam.S(x, y + 200 * s)
    WD.paste(f, im, X + ox, Y + oy)


def icon(f, cam, it, t, T, S):
    at = R(T, it.get("at", 0.0))
    until = R(T, it.get("until"))
    if t < at or (until is not None and t > until + 0.25):
        return
    tl = t - at
    u = pop(t, at, 0.35)
    alpha = 1.0 if until is None else WD.clip01((until + 0.25 - t) / 0.25)
    k = it["k"]
    x, y, s = it.get("x", 540), it.get("y", 600), it.get("s", 1.0)
    x += it.get("vx", 0) * tl
    y += it.get("vy", 0) * tl + it.get("bob", 8) * math.sin(t * 2.2 + x * 0.01)
    if it.get("head"):
        (hx, hy), _ = head_xy(S["hero"], t, cam)
        X, Y = hx + it.get("dx", 0) * cam.z, hy + it.get("dy", -150) * cam.z
        x, y = kit.world_of(cam, X, Y)
    if k == "phone_feed":
        E2.phone_big(f, cam, x, y, s * u, t, "feed", scroll=tl * it.get("speed", 520))
        return
    if k == "hand_swipe":
        hand_swipe(f, cam, x, y, s * u, t, tl, it.get("speed", 1.6))
        return
    if k == "brain":
        E4.brain_face(f, cam, x, y, s * u, t, it.get("mood", "happy"), scratch=it.get("scratch", 0))
        return
    if k == "clock":
        E2.clock(f, cam, x, y, s * u, t * it.get("speed", 1.0))
        return
    if k == "phone_char":
        phone_char(f, cam, x, y, s, t, it.get("mood", "grin"))
        return
    if k == "phone_life":
        phone_life(f, cam, x, y, s * u, t)
        return
    if k == "magnifier":
        X, Y = cam.S(x + 60 * math.sin(tl * 3), y)
        PR.magnifier(f, X, Y, 70 * s * cam.z)
        return
    if k == "burst":
        PR.burst(f, *cam.S(x, y), t, at, it.get("col", GOLD))
        return
    if k == "mark":
        X, Y = cam.S(x, y)
        WD.mark(f, it.get("kind", "!"), X, Y, t, at, size=int(it.get("size", 50) * cam.z))
        return
    v = V(f, cam, x, y, 320, s * u, rot=it.get("rot", 0) + it.get("spin", 0) * tl, alpha=alpha)
    if k.startswith("card_"):
        card(v, k[5:])
    elif k == "molecule":
        molecule(v, tl)
    elif k == "slot":
        slot(v, tl, it.get("stops", (9, 9, 9)), it.get("syms", ("7", "7", "7")), it.get("lever", 0.2))
    elif k == "gift":
        gift(v, tl)
    elif k == "meter":
        lvl = it.get("l0", 0.1) + (it.get("l1", 0.9) - it.get("l0", 0.1)) * WD.clip01(tl / it.get("dur", 1.2))
        meter(v, lvl, it.get("label", ""), it.get("col", GRN))
    elif k == "infinity":
        infinity(v, tl)
    elif k == "book_end":
        book_end(v)
    elif k == "browser":
        browser(v)
    elif k == "countdown":
        countdown(v, tl)
    elif k == "gears":
        gears(v, tl)
    elif k == "road":
        road(v, tl)
    elif k == "paths":
        paths(v)
    elif k == "loop":
        lit = sum(1 for w in it.get("lit", ()) if t > R(T, w)) if it.get("lit") else 3
        habit_loop(v, tl * it.get("speed", 1.0), lit)
    elif k == "bell_off":
        bell_off(v)
    elif k == "drawer":
        drawer(v, tl)
    elif k == "shelf_lock":
        shelf_lock(v, tl)
    elif k == "battery":
        lvl = it.get("l0", 1.0) + (it.get("l1", 0.2) - it.get("l0", 1.0)) * WD.clip01(tl / it.get("dur", 1.5))
        battery(v, lvl, it.get("label", ""))
    elif k == "hourglass":
        hourglass(v, tl, it.get("flow", 1.0))
    elif k == "star":
        star(v, 0, 0, 60, YEL)
    elif k == "face":
        face(v, 0, 0, 60, it.get("mood", "laugh"))
    elif k == "sym":
        sym(v, 0, 0, it.get("sym", "q"))
    elif k == "stop":
        pts = [(90 * math.cos(math.radians(22.5 + 45 * i)), 90 * math.sin(math.radians(22.5 + 45 * i))) for i in range(8)]
        v.poly(pts, RED, INK, 6)
        v.text(0, 4, "STOP", 44, WHITE)
    elif k == "cloud":
        for (cx, cy, r) in ((-50, 10, 50), (10, -20, 64), (70, 14, 46)):
            v.ell(cx, cy, r, r, (120, 126, 140), INK, 5)
        v.poly([(0, 50), (-20, 100), (6, 96), (-10, 140), (30, 80), (6, 84), (20, 50)], GOLD, INK, 4)
    elif k == "busclock":
        v.ell(0, 0, 70, 70, WHITE, INK, 6)
        v.line([(0, 0), (0, -46)], INK, 7)
        v.line([(0, 0), (34 * math.cos(tl * 4), 34 * math.sin(tl * 4))], RED, 5)
        v.text(0, 110, "WAITING...", 26, INK)
    elif k == "chain":
        brk = WD.clip01((tl - it.get("brk", 0.8)) / 0.4)
        for i in range(5):
            dx = (i - 2) * 70 + (60 * brk * (1 if i > 2 else -1) if i != 2 else 0)
            v.ell(dx, 0, 42, 28, None, (120, 126, 140), 12)
    elif k == "tank":
        for i in range(5):
            on = i < it.get("n", 3)
            v.rr(-130 + i * 54, -40, -86 + i * 54, 40, 8, (90, 170, 240) if on else (220, 226, 236), INK, 4)
        v.text(0, -76, "ATTENTION", 30, INK)
    elif k == "seconds":
        n = int(min(10800, (tl ** 3) * 900))
        hh, mm, ss = n // 3600, (n % 3600) // 60, n % 60
        v.rr(-170, -60, 170, 60, 20, (30, 32, 40), INK, 6)
        v.text(0, 4, f"{hh}:{mm:02d}:{ss:02d}", 64, WHITE)
    elif k == "bars":
        rng = np.random.default_rng(3)
        for i in range(9):
            hgt = 30 + 150 * rng.random() * WD.clip01(tl * 3 - i * 0.25)
            v.rr(-180 + i * 42, 80 - hgt, -150 + i * 42, 80, 6, [GOLD, PINK, BLU][i % 3], INK, 3)
        v.line([(-190, 80), (200, 80)], INK, 5)
    elif k == "dice":
        v.rr(-60, -60, 60, 60, 16, WHITE, INK, 6)
        for (dx, dy) in ((-28, -28), (28, 28), (0, 0), (28, -28), (-28, 28)):
            v.ell(dx, dy, 9, 9, INK, None)
    elif k == "coins":
        for i in range(7):
            a = -2.6 + i * 0.36
            r = 60 + 160 * WD.clip01(tl / 0.6)
            v.ell(r * math.cos(a), r * math.sin(a) + 120 * tl * tl, 22, 22, GOLD, INK, 4)
    elif k == "thought":
        for i, (dx, dy, r) in enumerate(((-120, 140, 14), (-90, 100, 22))):
            v.ell(dx, dy, r, r, WHITE, INK, 4)
        for (cx, cy, r) in ((-60, 0, 90), (40, -30, 110), (140, 10, 80)):
            v.ell(cx, cy, r, r, WHITE, INK, 6)
        for (cx, cy, r) in ((-60, 0, 86), (40, -30, 106), (140, 10, 76)):
            v.ell(cx, cy, r, r, WHITE, None)
    elif k == "app":
        E2.app_tile(v, it.get("kind", 0), 0, 0, 130)
    v.done()


# ----------------------------------------------------------------------------- shot builder
def shot(start, end, env, music, text, hero, icons=(), labels=(), sfx=(), cam=None, extras=None, shake=None, say=None, flash=False,
         drop=False, vig=0.0, notes="", speed=None):
    n = len(BEATS) + 1

    def build(T):
        keys = []
        for item in hero:
            w, fn, kw = item
            kw = dict(kw)
            keys.append((R(T, w), mkpose(fn, **kw), kw.pop("_e", "io") if "_e" in kw else "io"))
        for i, k in enumerate(keys):
            p = dict(k[1])
            p.pop("_e", None)
            keys[i] = (k[0], p, k[2])
        cams = [(R(T, w), *c) for (w, *c) in (cam or [(0, 540, 900, 1.08), ("end", 540, 900, 1.16)])]
        if shake:
            cams = shake_cam(cams, R(T, shake[0]), R(T, shake[1]), amp=shake[2] if len(shake) > 2 else 7, seed=n)
        if drop:
            MUSIC_DROPS.append((T.b.start - 0.05, T.b.start + T.E(0) + 0.05))
        d = dict(cam=cams, hero=hero_track(keys) if keys else None,
                 sfx=[(R(T, w), name, g) for (w, name, g) in sfx])
        if extras:
            d["extras"] = extras(T)
        if d["hero"] is None:
            d.pop("hero")
        return d

    def over(f, cam, t, T, S):
        if flash:
            PR.flash(f, 0.7 * (1 - WD.clip01(t / 0.18)))
        for it in icons:
            icon(f, cam, it, t, T, S)
        for lb in labels:
            txt, x, y, at = lb[:4]
            style = lb[4] if len(lb) > 4 else "dark"
            size = lb[5] if len(lb) > 5 else 56
            rot = lb[6] if len(lb) > 6 else 0
            labh(f, cam, txt, x, y, t, R(T, at), style, size, rot=rot)
        if vig:
            kit.red_vignette(f, vig * (0.7 + 0.3 * math.sin(t * 6)))

    line = N(text, say=say, speed=speed)
    BEATS.append(Beat(f"s{n:02d}", music, env, [line], build, over=over, music=music, until=end, pad=0.1, notes=dict(action=notes)))


ST = C.stand
SP = E2.sit_phone


def bb(T):
    """beanbag under-layer marker (used by scenes with the hero sitting)."""
    return None


# ============================================================================= SCENE 1 — HOOK (feed, thriller)
M1 = "thriller"
shot(0, 3, "ui_feed", M1, "You opened *Instagram* for five minutes.",
     [(0, ST, dict(look=(0.6, 0.3), mouth="smile", mouth_k=0.5)), ("opened", C.phone_record, dict(look=(0.6, 0.3), mouth="smile", mouth_k=0.6))],
     icons=[dict(k="app", kind=0, x=820, y=560, s=1.0, at="instagram"), dict(k="clock", x=260, y=520, s=0.8, at=0.1)],
     labels=[("JUST 5 MINUTES", 540, 260, "five", "dark", 54)], sfx=[(0.05, "click", 0.6), ("instagram", "pop", 0.6)],
     cam=[(0, 540, 880, 1.18), ("end", 540, 900, 1.08)], notes="He opens a (generic) photo app 'for five minutes'")
shot(3, 6, "ui_feed", M1, "Two *hours* later, you're *STILL* scrolling.", [(0, SP, dict(x=440, s=2.1, eyes=0.5)), ("end", SP, dict(x=440, s=2.1, eyes=0.45, tilt=-8))],
     icons=[dict(k="clock", x=250, y=470, s=0.95, speed=7.0), dict(k="phone_feed", x=820, y=640, s=0.8, speed=700)],
     labels=[("2 HOURS LATER", 540, 250, 0.1, "red", 62, -4)], sfx=[(0.05, "ticks", 0.7), ("still", "swipe", 0.6), (("still", 0.4), "swipe", 0.6)],
     cam=[(0, 520, 880, 1.06), ("end", 540, 860, 1.18)], notes="Time jump: slumped on a beanbag, clock spinning")
BEATS[-1].under = lambda f, cam, t, T, S: E2.beanbag(f, cam, 445, HY, 2.1)
shot(6, 9, "ui_feed", M1, "Funny videos, random facts, endless reels.", [(0, SP, dict(x=440, s=2.1, eyes=0.6)), ("end", SP, dict(x=440, s=2.1, eyes=0.6, tilt=6))],
     icons=[dict(k="card_laugh", x=250, y=480, at="funny", rot=-8), dict(k="card_fact", x=540, y=380, at="random", rot=4),
            dict(k="card_reel", x=830, y=480, at="endless", rot=8)],
     sfx=[("funny", "swipe", 0.6), ("random", "swipe", 0.6), ("endless", "swipe", 0.6)], notes="Cards fly in: funny / fact / reel")
BEATS[-1].under = lambda f, cam, t, T, S: E2.beanbag(f, cam, 445, HY, 2.1)
shot(9, 12, "ui_feed", M1, "But why can't you just put your phone *down*?",
     [(0, C.phone_record, dict(look=(0.6, 0.3))), ("down", C.P, dict(arms=((-22, -12), (30, 20)), prop="phone", look=(0.4, 0.6), brow_angle=-0.6)),
      (("down", 0.4), C.phone_record, dict(look=(0.6, 0.3), eye_size=1.3, brow_raise=0.8))],
     icons=[dict(k="stop", x=820, y=520, at="why", s=0.9)], labels=[("PUT IT DOWN?", 540, 260, "down", "red", 60)],
     sfx=[("down", "whoosh", 0.5), (("down", 0.4), "pop", 0.5)], shake=(("down", 0.3), ("down", 0.7), 6), notes="He lowers the phone... it snaps back up")
shot(12, 15, "ui_lab", M1, "The answer lies inside your *brain*.", [(0, ST, dict(look=(0, -1))), ("brain", C.point_right, dict(arms=((-22, -12), (150, 160))))],
     icons=[dict(k="brain", x=540, y=560, s=1.2, at="brain", mood="neutral")], sfx=[("brain", "whoosh_up", 0.5), ("brain", "impact", 0.5)],
     cam=[(0, 540, 820, 1.6), ("brain", 540, 880, 1.1), ("end", 540, 880, 1.06)], notes="Crash zoom out of his head: the brain appears")

# ============================================================================= SCENE 2 — DOPAMINE (lab, thriller_b)
M2 = "thriller_b"
shot(15, 16.6, "ui_lab", M2, "Meet *dopamine*.", [(0, C.wave, dict(k=0.0, x=300)), ("end", C.wave, dict(k=1.0, x=300))],
     icons=[dict(k="molecule", x=700, y=560, s=1.1, at=0.1), dict(k="burst", x=700, y=560, at="dopamine")],
     labels=[("DOPAMINE", 700, 330, "dopamine", "yellow", 64)], sfx=[(0.1, "sparkle", 0.6), ("dopamine", "chime", 0.6)],
     notes="A cute dopamine molecule pops in; he waves")
shot(16.6, 21.0, "ui_lab", M2, "A chemical messenger involved in *motivation*, *reward* and *learning*.",
     [(0, ST, dict(x=300, look=(1, -0.5))), ("end", C.think, dict(x=300, look=(1, -0.5)))],
     icons=[dict(k="molecule", x=700, y=740, s=1.0)],
     labels=[("MOTIVATION", 700, 230, "motivation", "orange", 44), ("REWARD", 700, 360, "reward", "green", 44),
             ("LEARNING", 700, 490, "learning", "blue", 44)],
     sfx=[("motivation", "pop", 0.5), ("reward", "pop", 0.5), ("learning", "pop", 0.5)], notes="Three roles pop above the molecule")
shot(21.0, 25.0, "ui_lab", M2, "Whenever you discover something interesting, your brain *learns* from it.",
     [(0, C.phone_record, dict(x=320, look=(0.6, 0.3))), ("interesting", C.phone_record, dict(x=320, happy_eyes=1.0, mouth="smile", mouth_k=1.0))],
     icons=[dict(k="card_star", x=300, y=520, s=1.0, at="interesting"), dict(k="brain", x=770, y=560, s=1.25, at="brain", mood="happy"),
            dict(k="mark", kind="check", x=860, y=420, at="learns", size=40)],
     sfx=[("interesting", "ding", 0.5), ("learns", "chime", 0.5)], notes="Something cool on his phone; the brain smiles and 'saves' it")
shot(25.0, 27.0, "ui_lab", M2, "But here's the *interesting* part.", [(0, ST, dict(look=(0, -0.2))), ("interesting", C.present, dict(lean=5, brow_raise=1.0, eye_size=1.3))],
     icons=[dict(k="mark", kind="!", head=True, dx=110, dy=-120, at="interesting", size=50)],
     sfx=[("interesting", "bass_drop", 0.5)], cam=[(0, 540, 900, 1.05), ("interesting", 540, 830, 1.5), ("end", 540, 820, 1.55)],
     notes="Snap zoom to his face")
shot(27, 30.5, "ui_lab", M2, "Dopamine also helps your brain *anticipate* rewards.",
     [(0, ST, dict(x=300, look=(1, -0.2))), ("anticipate", C.excited, dict(x=300, look=(1, -0.2)))],
     icons=[dict(k="gift", x=740, y=760, s=1.0, at=0.1), dict(k="meter", x=920, y=560, s=0.9, at=0.2, l0=0.1, l1=0.95, dur=2.2,
                                                           label="WANTING", col=PINK)],
     labels=[("ANTICIPATION", 540, 270, "anticipate", "orange", 54)], sfx=[(0.1, "riser", 0.4), ("anticipate", "heartbeat", 0.6)],
     notes="A shaking mystery gift: the WANTING meter rises before it opens", speed=1.15)
shot(30.5, 33, "ui_lab", M2, "Your brain starts *wondering*...", [(0, C.think, dict(look=(0.6, -1))), ("end", C.think, dict(look=(0.6, -1), tilt=8))],
     icons=[dict(k="brain", x=540, y=520, s=1.4, mood="neutral"), dict(k="mark", kind="?", x=740, y=380, at="wondering", size=46)],
     sfx=[("wondering", "magic", 0.4)], notes="The brain thinks")
shot(33, 36, "ui_feed", M2, "What if the *NEXT* video is even *better*?", [(0, C.phone_record, dict(look=(0.6, 0.3), eye_size=1.2)),
                                                                       ("better", C.phone_record, dict(look=(0.6, 0.3), eye_size=1.5, brow_raise=1.0))],
     icons=[dict(k="thought", x=560, y=430, s=1.2, at=0.0), dict(k="card_blur", x=600, y=420, s=0.9, at="next"),
            dict(k="burst", x=600, y=420, at="better", col=YEL)],
     say="What if the next video is even better?", sfx=[("next", "pop", 0.5), ("better", "sparkle", 0.6)], notes="Thought bubble: the next card, blurred")
shot(36, 39, "ui_feed", M2, "And your thumb keeps *moving*.", [],
     icons=[dict(k="hand_swipe", x=540, y=760, s=1.25, speed=1.8)], sfx=[(0.3, "swipe", 0.6), (0.85, "swipe", 0.6), (1.4, "swipe", 0.6),
                                                                         (1.95, "swipe", 0.6), (2.5, "swipe", 0.6)],
     cam=[(0, 540, 900, 1.0), ("end", 540, 880, 1.1)], notes="Close-up: thumb swiping the feed, again and again")

# ============================================================================= SCENE 3 — SLOT MACHINE (casino, darkdrive)
M3 = "darkdrive"
shot(39, 42, "ui_casino", M3, "But there's an even *cleverer* mechanism.", [(0, ST, dict(look=(0, -0.2))), ("cleverer", C.shocked, dict())],
     icons=[dict(k="gears", x=540, y=500, s=1.1, at=0.1)], sfx=[(0.0, "whoosh", 0.5), ("cleverer", "impact", 0.5)],
     cam=[(0, 540, 880, 1.25), ("end", 540, 900, 1.08)], flash=True, notes="Casino spotlight: turning gears")
shot(42, 45, "ui_casino", M3, "Imagine playing a casino *slot machine*.",
     [(0, ST, dict(x=320, facing=0.5, look=(1, 0))), ("slot", C.point_right, dict(x=320, facing=0.5, arms=((-22, -12), (96, 90))))],
     icons=[dict(k="slot", x=700, y=820, s=1.0, at=0.1, stops=(9, 9, 9), lever=99)], sfx=[("slot", "ding", 0.6), ("slot", "pop", 0.5)],
     notes="A big slot machine rolls in")
shot(45, 48, "ui_casino", M3, "Sometimes you *win*. Sometimes you *lose*.",
     [(0, ST, dict(x=320, facing=0.5)), ("win", C.excited, dict(x=320)), ("lose", C.sad, dict(x=320, look=(1, 0.4)))],
     icons=[dict(k="slot", x=700, y=820, s=1.0, at=0.0, stops=(0.5, 0.7, 0.9), syms=("7", "7", "7"), lever=0.0, until=("lose", -0.15)),
            dict(k="slot", x=700, y=820, s=1.0, at=("lose", -0.1), stops=(0.15, 0.3, 0.45), syms=("7", "cherry", "x"), lever=0.0),
            dict(k="coins", x=700, y=560, at="win"), dict(k="mark", kind="x", x=700, y=560, at=("lose", 0.5), size=50)],
     sfx=[(0.0, "riser", 0.4), ("win", "chime", 0.7), ("win", "sparkle", 0.5), ("lose", "wahwah", 0.35)], notes="Jackpot coins... then a loss")
shot(48, 51, "ui_casino", M3, "You never know when the next reward will *arrive*.",
     [(0, C.think, dict(x=320, facing=0.5, look=(1, -0.3))), ("end", C.think, dict(x=320, facing=0.5, look=(1, -0.3), tilt=8))],
     icons=[dict(k="slot", x=700, y=820, s=1.0, at=0.0, stops=(9, 9, 9), lever=0.0), dict(k="mark", kind="?", x=600, y=430, at=0.4, size=36),
            dict(k="mark", kind="?", x=700, y=410, at=0.6, size=36), dict(k="mark", kind="?", x=800, y=430, at=0.8, size=36)],
     sfx=[(0.0, "ticks", 0.5)], notes="Reels spin forever: ? ? ?")
shot(51, 54, "ui_casino", M3, "Social media creates a somewhat *similar* experience.",
     [(0, ST, dict(x=320, facing=0.5)), ("similar", C.point_right, dict(x=320, facing=0.5, arms=((-22, -12), (96, 90))))],
     icons=[dict(k="slot", x=700, y=820, s=1.0, at=0.0, until=("similar", -0.2), stops=(9, 9, 9), lever=99),
            dict(k="phone_feed", x=700, y=700, s=1.05, at=("similar", -0.1))],
     labels=[("SAME TRICK", 700, 260, "similar", "yellow", 56)], sfx=[("similar", "whoosh", 0.6), ("similar", "pop", 0.5)],
     notes="The slot machine morphs into a phone")
shot(54, 57, "ui_casino", M3, "One video is *boring*.", [(0, ST, dict(x=320, facing=0.5)), ("boring", C.sad, dict(x=320, eyes=0.5, mouth="flat", mouth_k=0.6))],
     icons=[dict(k="card_yawn", x=700, y=560, s=1.3, at="boring")], sfx=[("boring", "deflate", 0.5)], notes="A boring video: yawn")
shot(57, 60, "ui_casino", M3, "The next is absolutely *hilarious*.", [(0, ST, dict(x=320, facing=0.5)), ("hilarious", C.excited, dict(x=320))],
     icons=[dict(k="card_laugh", x=700, y=560, s=1.3, at="hilarious"), dict(k="burst", x=700, y=560, at="hilarious", col=YEL)],
     sfx=[("hilarious", "sparkle", 0.6), ("hilarious", "chime", 0.5)], shake=("hilarious", ("hilarious", 0.4), 6), notes="Then a hilarious one")
shot(60, 63, "ui_casino", M3, "This *unpredictability* reinforces repeated scrolling.", [(0, C.think, dict(x=300, look=(1, -0.4)))],
     icons=[dict(k="bars", x=680, y=560, s=1.2, at=0.1)], labels=[("UNPREDICTABLE", 540, 260, "unpredictability", "orange", 54)],
     sfx=[(0.2, "pop", 0.4), (0.6, "pop", 0.4), (1.0, "pop", 0.4)], notes="Random reward bars")
shot(63, 66, "ui_casino", M3, "It's called *variable reinforcement*.", [(0, ST, dict(look=(0, -1))), ("variable", C.point_right, dict(arms=((-22, -12), (150, 160))))],
     icons=[dict(k="dice", x=320, y=520, s=1.0, at=0.1, spin=90), dict(k="dice", x=760, y=500, s=0.8, at=0.3, spin=-120)],
     labels=[("VARIABLE", 540, 310, "variable", "yellow", 72, -4), ("REINFORCEMENT", 540, 420, "reinforcement", "red", 60, 3)],
     sfx=[("variable", "stamp", 0.7), ("reinforcement", "stamp", 0.7)], notes="Big stamped label + rolling dice")
shot(66, 69, "ui_casino", M3, "Your brain keeps *searching* for the next reward.", [(0, C.think, dict(x=320, look=(1, -0.6)))],
     icons=[dict(k="brain", x=700, y=560, s=1.0, mood="neutral"), dict(k="magnifier", x=640, y=600, s=1.0, at="searching")],
     sfx=[("searching", "whoosh", 0.4)], notes="The brain searches with a magnifying glass")
shot(69, 72, "ui_endless", M3, "And the scrolling never seems to *end*.", [],
     icons=[dict(k="phone_feed", x=540, y=820, s=1.4, speed=1400)], sfx=[(0.2, "swipe", 0.5), (0.7, "swipe", 0.5), (1.2, "swipe", 0.5), (1.7, "swipe", 0.5)],
     cam=[(0, 540, 960, 1.0), ("end", 540, 900, 1.12)], notes="The feed blurs past, faster and faster")

# ============================================================================= SCENE 4 — INFINITE SCROLL (endless, thriller_c)
M4 = "thriller_c"
shot(72, 75, "ui_endless", M4, "Why? Because there's another *trick*.", [(0, ST, dict(look=(0, -0.4))), ("trick", C.shocked, dict())],
     icons=[dict(k="mark", kind="!", head=True, dx=110, dy=-120, at="trick", size=50)], sfx=[("trick", "bass_drop", 0.6)],
     cam=[(0, 540, 900, 1.08), ("trick", 540, 860, 1.3), ("end", 540, 860, 1.32)], notes="Another trick...")
shot(75, 78, "ui_endless", M4, "*INFINITE SCROLLING*.", [(0, ST, dict(look=(0, -1))), ("end", ST, dict(look=(0, -1), tilt=6))],
     icons=[dict(k="infinity", x=540, y=520, s=1.4, at=0.1)], labels=[("INFINITE SCROLLING", 540, 270, 0.15, "yellow", 62)],
     say="Infinite scrolling.", sfx=[(0.1, "riser", 0.4), (0.2, "impact", 0.6)], cam=[(0, 540, 1000, 1.0), ("end", 540, 860, 1.12)],
     notes="Tilt up the endless column; a glowing infinity sign")
shot(78, 81, "ui_endless", M4, "Books have *endings*. Websites have *bottoms*.", [(0, ST, dict(look=(-0.6, -0.6))), ("bottoms", ST, dict(look=(0.6, -0.6)))],
     icons=[dict(k="book_end", x=290, y=560, s=0.95, at="endings"), dict(k="browser", x=790, y=560, s=0.95, at="bottoms"),
            dict(k="mark", kind="check", x=290, y=400, at=("endings", 0.4), size=36), dict(k="mark", kind="check", x=790, y=400, at=("bottoms", 0.4), size=36)],
     sfx=[("endings", "page", 0.7), ("bottoms", "click", 0.7)], notes="A book that ends; a web page that ends")
shot(81, 84, "ui_endless", M4, "But your social media *feed*?", [(0, ST, dict(x=320, facing=0.5)), ("feed", C.point_right, dict(x=320, facing=0.5, arms=((-22, -12), (96, 90))))],
     icons=[dict(k="phone_feed", x=760, y=700, s=1.0, at=0.1, speed=500)], sfx=[("feed", "pop", 0.5)], notes="And the feed?")
shot(84, 87, "ui_endless", M4, "It just keeps *going*.", [(0, SP, dict(x=420, eyes=0.5)), ("end", SP, dict(x=420, eyes=0.45, tilt=-6))],
     icons=[dict(k="phone_feed", x=780, y=700, s=1.0, speed=1200)], labels=[("NO END", 540, 260, "going", "red", 66, -4)],
     sfx=[("going", "whoosh", 0.5)], cam=[(0, 540, 900, 1.08), ("end", 560, 840, 1.25)], notes="NO END")
BEATS[-1].under = lambda f, cam, t, T, S: E2.beanbag(f, cam, 425, HY, 2.0)
shot(87, 90, "ui_endless", M4, "*Autoplay* starts another video.", [(0, C.phone_record, dict(x=320, look=(0.6, 0.3), eyes=0.6))],
     icons=[dict(k="countdown", x=760, y=560, s=1.1, at=0.1)], sfx=[(0.1, "ticks", 0.5), (2.4, "pop", 0.5)], notes="UP NEXT 3, 2, 1")
shot(90, 93, "ui_endless", M4, "Algorithms recommend content based on your *interests*.", [(0, C.think, dict(x=300, look=(1, -0.6)))],
     icons=[dict(k="gears", x=700, y=470, s=0.9, at=0.0), dict(k="star", x=560, y=640, s=0.5, at="interests", vx=60),
            dict(k="face", mood="laugh", x=700, y=680, s=0.5, at=("interests", 0.15), vy=-40), dict(k="app", kind=1, x=860, y=640, s=0.6, at=("interests", 0.3))],
     sfx=[("recommend", "click", 0.5), ("interests", "pop", 0.5)], notes="Algorithm gears serve what he likes")
shot(93, 96, "ui_endless", M4, "And your thumb automatically *swipes* again.", [],
     icons=[dict(k="hand_swipe", x=540, y=760, s=1.25, speed=2.2)], labels=[("AUTOPILOT", 540, 240, "swipes", "dark", 56)],
     sfx=[(0.3, "swipe", 0.6), (0.75, "swipe", 0.6), (1.2, "swipe", 0.6), (1.65, "swipe", 0.6), (2.1, "swipe", 0.6)], notes="Autopilot swiping")

# ============================================================================= SCENE 5 — STUDY (study room, stakes)
M5 = "stakes"
shot(96, 99, "ui_study", M5, "Now here's something you probably experience *daily*.", [(0, ST, dict(look=(0, -0.2))), ("daily", C.point_self, dict(brow_raise=0.6))],
     labels=[("EVERY. SINGLE. DAY.", 540, 280, "daily", "dark", 54)], sfx=[(0.0, "whoosh", 0.5), ("daily", "stamp", 0.5)],
     cam=[(0, 540, 880, 1.2), ("end", 540, 900, 1.08)], notes="New room, same problem")
shot(99, 102, "ui_study", M5, "Why can you scroll for *three hours*...", [(0, SP, dict(x=420, happy_eyes=1.0, mouth="smile", mouth_k=1.0))],
     icons=[dict(k="seconds", x=540, y=420, s=0.9, at=0.1)], sfx=[(0.1, "ticks", 0.5)], notes="Happily scrolling: timer races to 3:00:00")
BEATS[-1].under = lambda f, cam, t, T, S: E2.beanbag(f, cam, 425, HY, 2.0)
shot(102, 105, "ui_study", M5, "But struggle to study for *fifteen minutes*?", [(0, C.stand, dict(look=(0.3, 0.9), lean=8, eyes=0.4, mouth="O", mouth_k=0.5)),
                                                                         ("end", C.sad, dict(eyes=0.3, lean=12))],
     icons=[dict(k="mark", kind="?", head=True, dx=110, dy=-120, at="fifteen", size=40)], labels=[("0:15 ... ZZZ", 540, 300, "fifteen", "light", 54)],
     sfx=[("struggle", "deflate", 0.5)], notes="At the desk: 15 minutes feels endless")
BEATS[-1].over_extra = True
shot(105, 108, "ui_study", M5, "Short videos provide constant *novelty*.", [(0, SP, dict(x=420, eye_size=1.3)), ("end", SP, dict(x=420, eye_size=1.3, tilt=6))],
     icons=[dict(k="card_laugh", x=760, y=380, s=0.6, at=0.1, rot=-8), dict(k="card_star", x=900, y=560, s=0.6, at=0.4, rot=6),
            dict(k="card_reel", x=700, y=720, s=0.6, at=0.7, rot=-4), dict(k="card_fact", x=880, y=860, s=0.6, at=1.0, rot=8),
            dict(k="meter", x=200, y=560, s=0.8, at=0.1, l0=0.3, l1=1.0, dur=1.0, label="NEW!", col=PINK)],
     sfx=[(0.1, "pop", 0.4), (0.4, "pop", 0.4), (0.7, "pop", 0.4), (1.0, "pop", 0.4)], notes="Constant novelty")
BEATS[-1].under = lambda f, cam, t, T, S: E2.beanbag(f, cam, 425, HY, 2.0)
shot(108, 111, "ui_study", M5, "Studying requires sustained *attention*.", [(0, C.stand, dict(look=(0.3, 0.9), lean=6, brow_angle=0.6))],
     icons=[dict(k="meter", x=880, y=560, s=0.8, at=0.1, l0=0.9, l1=0.5, dur=2.4, label="FOCUS", col=BLU)], sfx=[(0.1, "page", 0.6)],
     notes="At the desk: focus drains")
BEATS[-1].over_extra = True
shot(111, 114, "ui_study", M5, "And its rewards usually take *longer*.", [(0, C.stand, dict(x=300, look=(1, -0.5)))],
     icons=[dict(k="road", x=720, y=620, s=1.3, at=0.1)], labels=[("LATER...", 720, 300, "longer", "dark", 54)], sfx=[("longer", "ding", 0.4)],
     notes="The reward is far down the road")
shot(114, 117, "ui_study", M5, "Your brain naturally finds the *easier* option tempting.", [(0, C.think, dict(look=(0, -1))), ("easier", C.point_left, dict())],
     icons=[dict(k="paths", x=540, y=560, s=1.2, at=0.1)], sfx=[("easier", "whoosh", 0.5)], notes="EASY slide vs HARD climb")
shot(117, 120, "ui_study", M5, "And scrolling can become an *automatic* habit.", [(0, C.phone_record, dict(look=(0.6, 0.3), eyes=0.5)),
                                                                           ("end", C.phone_record, dict(look=(0.6, 0.3), eyes=0.4, tilt=-6))],
     labels=[("AUTOMATIC", 540, 280, "automatic", "red", 62, -3)], sfx=[("automatic", "on_air", 0.6)],
     cam=[(0, 540, 880, 1.1), ("end", 540, 860, 1.3)], notes="Autopilot")

# ============================================================================= SCENE 6 — HABIT LOOP (loop, drive)
M6 = "drive"
for i, (st, txt, w, ic) in enumerate(((120, "You're *bored*? You grab your phone.", "bored", dict(k="face", mood="yawn")),
                                      (123, "You're *waiting*? You grab your phone.", "waiting", dict(k="busclock")),
                                      (126, "You're *stressed*? You grab your phone.", "stressed", dict(k="cloud")))):
    shot(st, st + 3, "ui_loop", M6, txt, [(0, [C.sad, ST, C.cringe][i], dict(x=420 + 0 * i, look=(0.4, -0.3))),
                                         ("grab", C.phone_record, dict(x=420, look=(0.6, 0.3), mouth="smile", mouth_k=0.4))],
         icons=[dict(ic, x=780, y=520, s=1.0, at=w), dict(k="app", kind=i, x=780, y=760, s=0.9, at="grab")],
         labels=[(["TRIGGER: BORED", "TRIGGER: WAITING", "TRIGGER: STRESS"][i], 540, 260, w, "orange", 50)],
         sfx=[((w, 0.45), "pop", 0.35), (("grab", 0.3), "swipe", 0.5), (("grab", 0.4), "click", 0.4)], notes=f"Trigger {i + 1} -> grab the phone")
shot(129, 132, "ui_loop", M6, "This is called a *habit loop*.", [(0, C.present, dict(x=300)), ("end", C.present, dict(x=300, tilt=6))],
     icons=[dict(k="loop", x=720, y=560, s=1.0, at=0.1)], sfx=[(0.1, "whoosh_up", 0.5), ("loop", "chime", 0.5)], notes="The habit loop appears")
shot(132, 135, "ui_loop", M6, "*Trigger*. *Behavior*. *Reward*.", [(0, C.think, dict(x=300, look=(1, -0.5)))],
     icons=[dict(k="loop", x=720, y=560, s=1.0, at=0.0, lit=("trigger", "behavior", "reward"))],
     sfx=[("trigger", "stamp", 0.5), ("behavior", "stamp", 0.5), ("reward", "stamp", 0.5)], notes="Nodes light up one by one")
shot(135, 138, "ui_loop", M6, "The more you repeat it, the more *familiar* it becomes.", [(0, C.phone_record, dict(x=300, look=(0.6, 0.3), eyes=0.5))],
     icons=[dict(k="loop", x=720, y=560, s=1.0, at=0.0, speed=6.0)], labels=[("x1  >  x10  >  x500", 720, 280, "familiar", "dark", 46)],
     sfx=[(0.2, "ticks", 0.6)], notes="The loop spins faster and faster")

# ============================================================================= SCENE 7 — BREAK THE CYCLE (fresh, uplift)
M7 = "uplift"
shot(138, 141, "ui_fresh", M7, "So how do you *break* this cycle?", [(0, ST, dict(look=(0, -0.5))), ("break", C.confident, dict())],
     icons=[dict(k="chain", x=540, y=500, s=1.2, at=0.0, brk=1.0)], sfx=[("break", "glass", 0.6), ("break", "impact", 0.5)], flash=True,
     shake=("break", ("break", 0.4), 7), notes="The chain snaps")
shot(141, 144, "ui_fresh", M7, "Turn off unnecessary *notifications*.", [(0, ST, dict(x=300, look=(1, -0.4))), ("notifications", C.point_right, dict(x=300, arms=((-22, -12), (96, 90))))],
     icons=[dict(k="bell_off", x=740, y=520, s=1.0, at=0.1), dict(k="mark", kind="check", x=860, y=380, at="notifications", size=40)],
     labels=[("NOTIFICATIONS: OFF", 540, 260, "notifications", "green", 50)], sfx=[(0.1, "buzz", 0.4), ("notifications", "ding", 0.6)],
     notes="Tip 1: silence notifications")
shot(144, 147, "ui_fresh", M7, "Keep your phone *away* while studying.", [(0, C.stand, dict(x=300, look=(1, 0.3)))],
     icons=[dict(k="drawer", x=760, y=760, s=1.0, at=0.1)], labels=[("PHONE AWAY", 540, 260, "away", "blue", 54)],
     sfx=[(0.9, "click", 0.6), ("away", "ding", 0.5)], notes="Tip 2: phone in a drawer")
shot(147, 150, "ui_fresh", M7, "Make scrolling *harder* to access.", [(0, C.think, dict(x=300, look=(1, -0.6)))],
     icons=[dict(k="shelf_lock", x=760, y=600, s=1.0, at=0.1)], labels=[("MORE STEPS = LESS SCROLLING", 540, 260, "harder", "dark", 44)],
     sfx=[("harder", "stamp", 0.5)], notes="Tip 3: make it harder to reach")
shot(150, 153, "ui_fresh", M7, "And stop depending entirely on *willpower*.", [(0, C.cringe, dict(x=300)), ("willpower", C.sad, dict(x=300))],
     icons=[dict(k="battery", x=760, y=520, s=1.0, at=0.1, l0=1.0, l1=0.12, dur=2.2, label="WILLPOWER")], sfx=[(0.2, "deflate", 0.6)],
     notes="Willpower drains like a battery")
shot(153, 156, "ui_fresh", M7, "Because your attention is *limited*.", [(0, ST, dict(look=(0, -0.6)))],
     icons=[dict(k="tank", x=540, y=500, s=1.2, at=0.1, n=3)], sfx=[("limited", "ding", 0.5)], notes="Limited attention slots")

# ============================================================================= SCENE 8 — FINAL (dawn, emotional)
M8 = "emotional"
shot(156, 159, "ui_dawn", M8, "Every swipe takes just a *second*.", [],
     icons=[dict(k="hand_swipe", x=540, y=760, s=1.1, speed=0.5)], labels=[("1 SECOND", 540, 240, "second", "light", 56)],
     sfx=[(0.3, "swipe", 0.6)], notes="One swipe: one second")
shot(159, 162, "ui_dawn", M8, "But those seconds become *hours*.", [(0, C.shocked, dict(look=(0, -1))), ("hours", C.hands_on_head, dict(look=(0, -1)))],
     icons=[dict(k="seconds", x=540, y=420, s=1.0, at=0.0), dict(k="hourglass", x=850, y=620, s=0.8, at=0.2, flow=2.0)],
     sfx=[(0.0, "ticks", 0.6), ("hours", "bass_drop", 0.6)], notes="Seconds stack into hours")
shot(162, 165, "ui_dawn", M8, "Your phone is competing for your *attention*.",
     [(0, C.P, dict(x=300, lean=-12, arms=(C.ik((40, -4), 1), C.ik((46, 2), 1)), facing=0.5, brow_angle=-0.8, mouth="grimace", mouth_k=0.8))],
     icons=[dict(k="phone_char", x=800, y=1300, s=1.4, at=0.0, bob=0)], labels=[("ATTENTION", 560, 640, "attention", "yellow", 50)],
     sfx=[(0.1, "whoosh", 0.4), ("attention", "impact", 0.5)], shake=(0.2, "end", 4), notes="Tug of war: him vs a phone with arms")
BEATS[-1].over_extra = "rope"
shot(165, 168, "ui_dawn", M8, "Make sure you're still in *control*.", [(0, C.P, dict(x=300, lean=-12, arms=(C.ik((40, -4), 1), C.ik((46, 2), 1)), facing=0.5)),
                                                                   ("control", C.confident, dict(x=420))],
     icons=[dict(k="phone_char", x=800, y=1300, s=1.4, at=0.0, until=("control", -0.1), bob=0, mood="sad")],
     labels=[("YOU'RE IN CONTROL", 540, 260, "control", "green", 56)], sfx=[("control", "chime", 0.6), ("control", "sparkle", 0.5)],
     notes="He wins the tug of war and stands confident")
shot(168, 171, "ui_dawn", M8, "Because your time is your *life*.", [(0, ST, dict(look=(0, -0.6), mouth="smile", mouth_k=0.5)), ("end", ST, dict(look=(0, -0.6), tilt=5))],
     icons=[dict(k="hourglass", x=540, y=520, s=1.1, at=0.1, flow=0.4)], labels=[("YOUR TIME = YOUR LIFE", 540, 260, "life", "light", 50)],
     sfx=[("life", "chime", 0.5)], cam=[(0, 540, 900, 1.1), ("end", 540, 880, 1.2)], notes="Hourglass in the sunrise")
shot(171, 180, "ui_dawn", M8, "Don't spend it watching someone *else's*.", [(0, C.stand, dict(x=320, facing=0.4, look=(1, 0))), ("else's", C.stand, dict(x=320, facing=0.4, look=(1, 0), brow_angle=0.5)),
                                                                        (("end", -4.5), C.confident, dict(x=320, facing=0.3)),
                                                                        (("end", -0.2), C.wave, dict(x=320, k=0.8, facing=0.0))],
     icons=[dict(k="phone_life", x=760, y=640, s=1.0, at=0.1, until=("end", -4.0))],
     labels=[("LIVE YOURS.", 540, 300, ("end", -3.8), "green", 72)], sfx=[(0.1, "pop", 0.4), (("end", -4.0), "whoosh", 0.5), (("end", -3.8), "chime", 0.7)],
     cam=[(0, 540, 900, 1.08), (("end", -4.0), 540, 900, 1.08), ("end", 540, 860, 1.25)],
     notes="A phone shows someone else's party... he puts it away: LIVE YOURS. Fade out on the sunrise")


# ----------------------------------------------------------------------------- extra overlays
def _rope(f, cam, t, T, S):
    hx, hy = hand_screen(S["hero"], t, cam, 1)
    cx, cy = cam.S(800, 1300 - 160 * 1.4)
    X, Y = cx - 130 * 1.4 * cam.z, cy - 20 * 1.4 * cam.z
    sag = 20 + 6 * math.sin(t * 8)
    aa = WD.AA((min(hx, X) - 40, min(hy, Y) - 60, max(hx, X) + 40, max(hy, Y) + 120))
    aa.d.line(aa.pts([(hx, hy), ((hx + X) / 2, (hy + Y) / 2 + sag), (X, Y)]), fill=(160, 110, 60), width=int(14 * cam.z), joint="curve")
    aa.done(f)


for b in BEATS:
    if getattr(b, "over_extra", None) == "rope":
        base = b.over

        def ov(f, cam, t, T, S, base=base):
            _rope(f, cam, t, T, S)
            base(f, cam, t, T, S)
        b.over = ov
    elif getattr(b, "over_extra", None) is True:
        base = b.over

        def ov(f, cam, t, T, S, base=base):
            base(f, cam, t, T, S)
            E2.desk(f, cam, 540, HY, 2.0, t, write=0.0)
        b.over = ov
