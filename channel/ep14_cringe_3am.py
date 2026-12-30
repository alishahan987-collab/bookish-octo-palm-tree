"""
Episode 14 - Why Your Brain Replays Embarrassing Moments at 3 AM  (~2:05, 16:9 YouTube + separate 9:16 TikTok cut)
Look: '3 AM Cinema' (envs14): moonlit indigo bedroom whose ceiling becomes a movie screen, a private velvet memory cinema,
the brain's night-shift control room (empty CALM DOWN desk, 'back at 7 AM'), a night scan lab, an endless cringe archive,
a bright daytime street (the head fake) and the same bedroom at sunrise (the fix).
Script: STORY LOOPS (stakes -> big question -> head fake -> re-hook), 4 progress steps.
First episode with the cinematic layer (cine.py, ACES, AO, DOF) and the retention kit (tracker, reveals, whooshes, comment CTA).
Music: lullaby_3am -> projector -> alarm_pulse -> midnight_lofi -> day_whistle -> sunrise_keys (all new).
"""
import math
import numpy as np
from PIL import Image
import character as C
import world as WD
import sound as SND
import envs14
import kit
from kit import V, pop
import ep06_spotlight as E6
from engine import Beat, N
from motion import Actor, follow_cam, punch

TITLE = "Why Your Brain Replays Embarrassing Moments at 3 AM"
HOOKS = ["It's 3 AM. You're finally falling asleep... and your brain goes: remember when you waved at someone...",
         "That was six years ago. So why does your brain still play it like a movie premiere?",
         "Your brain at 3 AM is lying to you."]
HOOK_CHOICE = "1 - opens on the most relatable cringe there is (waving back at someone who wasn't waving at you)."
SOURCES = [
    "Eisenberger, Lieberman & Williams (2003). Does rejection hurt? An fMRI study of social exclusion. Science 302(5643), 290-292 (Cyberball; dorsal ACC)",
    "Baumeister, Bratslavsky, Finkenauer & Vohs (2001). Bad is stronger than good. Review of General Psychology 5(4), 323-370",
    "Tubbs, Fernandez, Grandner, Perlis & Klerman (2022). The Mind After Midnight: nocturnal wakefulness, behavioral dysregulation, and psychopathology. Frontiers in Network Physiology 1:830338 (hypothesis)",
    "Boothby, Cooney, Sandstrom & Clark (2018). The liking gap in conversations: do people like us more than we think? Psychological Science 29(11), 1742-1756",
    "Kross et al. (2014). Self-talk as a regulatory mechanism: how you do it matters. JPSP 106(2), 304-324; Orvell et al. (2020), Clinical Psychological Science",
    "Bruehlman-Senecal & Ayduk (2015). This too shall pass: temporal distance and the regulation of emotional distress. JPSP 108(2), 356-375",
]
YT_TITLE = "Why Your Brain Replays Embarrassing Moments at 3 AM"
YT_DESCRIPTION = """It's 3 AM, you're finally falling asleep... and your brain replays that time you waved at someone who was waving at the person behind you. Six years ago. Why?

In this video:
1. The alarm: your brain files embarrassment as DANGER. Being left out of a simple ball-tossing game lit up a brain region also linked to the distress of physical pain.
2. The 3 AM brain: the 'Mind After Midnight' idea. At night the emotional alarm gets louder while the calm-down part is basically off shift.
3. Nobody's watching: the liking gap. After a conversation, people consistently underestimate how much the other person liked them.
4. The fix: talk to yourself by name, ask 'will this matter in five years?', and remember: they're not replaying it.

What's YOUR 3 AM cringe? Comment CRINGE and drop yours.

Sources: Eisenberger et al. (2003), Science; Baumeister et al. (2001), Review of General Psychology; Tubbs et al. (2022), Frontiers in Network Physiology; Boothby et al. (2018), Psychological Science; Kross et al. (2014), JPSP; Bruehlman-Senecal & Ayduk (2015), JPSP.

Lowkey Explained."""
HASHTAGS = ["#psychology", "#cringe", "#overthinking", "#3am", "#brain", "#anxiety", "#animation", "#lowkeyexplained"]

LEAD, GAP, TARGET = 0.08, 0.22, None
FADE_IN, FADE_OUT = 0.05, 0.9
LUFS = -14.0
CAPTIONS = False
SND.VOICES["N"] = ("am_fenrir", 1.08)
SND.MUSIC_GAIN = 0.17
SND.PREROLL = 0.06
MUSIC_DROPS = []
AUTO_WHOOSH = True

# ----------------------------------------------------------------------------- cinematic layer (own grade: moonlit teal-indigo + amber)
CINE = dict(grade=dict(contrast=0.14, sat=1.08, shadows=(50, 80, 150), highlights=(255, 205, 150), split=0.18),
            aces=0.6, bloom=0.5, bloom_thresh=196, bloom_radius=26, light=(0.5, 0.2, (200, 210, 255), 0.35), rays=0.3,
            dust=60, dust_col=(220, 226, 255), dust_speed=10.0, vignette=0.6, shadow=0.55, shadow_dx=8, ao=0.7, ao_y=envs14.HZ,
            dof=dict(max=6))
_LW = 0.25 if WD.LANDSCAPE else 0.2
CINE_ENV = dict(
    c_bed=dict(light=(0.18 if WD.LANDSCAPE else 0.25, 0.14, (170, 190, 255), 0.38), rays=0.45),
    c_cinema=dict(light=(0.5, 0.26, (210, 220, 255), 0.4), rays=0.4, dust=90, dust_col=(255, 240, 220)),
    c_control=dict(light=(0.5, 0.12, (120, 200, 255), 0.3), rays=0.15, dust=30),
    c_lab=dict(light=(0.72, 0.42, (120, 230, 255), 0.35), rays=0.25),
    c_archive=dict(light=(0.5, 0.1, (255, 214, 150), 0.45), rays=0.5, dust=80, dust_col=(255, 230, 190)),
    c_day=dict(light=(0.78, 0.1, (255, 236, 190), 0.4), rays=0.3, dust=25, dust_col=(255, 250, 230), vignette=0.35,
               grade=dict(contrast=0.12, sat=1.1, shadows=(90, 110, 150), highlights=(255, 220, 170), split=0.12)),
    c_dawn=dict(light=(0.18 if WD.LANDSCAPE else 0.25, 0.25, (255, 214, 150), 0.45), rays=0.55, dust=80, dust_col=(255, 236, 200),
                grade=dict(contrast=0.12, sat=1.08, shadows=(110, 90, 120), highlights=(255, 210, 150), split=0.14)),
)

HX, HY, HS = 540, 1300, 2.0
INK, WHITE = kit.INK, kit.WHITE
AMBER, VELVET, MOON, RED, GRN, BLUE, GREY, PINK = (255, 190, 100), (150, 28, 44), (236, 240, 255), (226, 60, 60), (60, 180, 120), (80, 140, 230), (130, 136, 146), (250, 160, 180)
SCREEN = (214, 222, 240)
BEATS = []
R = E6.R
ST = C.stand
FAR = dict(y=1080, s=1.1)
MID = dict(y=1180, s=1.5)
BED = dict(x=760, y=1060, s=1.3)


def mk(fn, x=HX, s=HS, y=HY, **kw):
    return fn(x=x, y=y, scale=s, **kw)


def H(w, fn, **kw):
    return (w, fn, kw)


# ----------------------------------------------------------------------------- props (vector, local units)
def stick(v, x, y, s, col, arm=0.0, waving=False, t=0.0, scarf=False, facing=1):
    """Tiny projected stick figure for the memory movie."""
    v.ell(x, y - 120 * s, 24 * s, 24 * s, None, col, 6 * s)
    v.line([(x, y - 96 * s), (x, y - 20 * s)], col, 7 * s)
    v.line([(x, y - 20 * s), (x - 22 * s, y + 40 * s)], col, 7 * s)
    v.line([(x, y - 20 * s), (x + 22 * s, y + 40 * s)], col, 7 * s)
    v.line([(x, y - 80 * s), (x - 30 * s * facing, y - 40 * s)], col, 7 * s)
    if waving:
        a = math.radians(-40 + 25 * math.sin(t * 12))
        v.line([(x, y - 80 * s), (x + facing * 50 * s * math.cos(a), y - 80 * s - 50 * s * abs(math.sin(a)) - 30 * s)], col, 7 * s)
    else:
        v.line([(x, y - 80 * s), (x + facing * 34 * s, y - 40 * s - arm * 70 * s)], col, 7 * s)
    if scarf:
        v.line([(x - 12 * s, y - 92 * s), (x + 14 * s, y - 92 * s)], (240, 130, 40), 8 * s)


def movie(v, tl, t, reveal=None, freeze=None, hw=430, hh=270, scratches=True, label="THE WAVE (2020)"):
    """The cringe memory, projected: you wave at a stranger... who was waving at the person behind you."""
    fl = 0.92 + 0.08 * math.sin(t * 37) * math.sin(t * 13)
    base = tuple(int(c * fl) for c in SCREEN)
    v.rr(-hw, -hh, hw, hh, 6, base, None)
    ink = (60, 64, 84)
    v.line([(-hw + 20, hh - 60), (hw - 20, hh - 60)], (170, 176, 196), 4)
    rev = reveal is not None and tl >= reveal
    frz = freeze is not None and tl >= freeze
    stick(v, 230, hh - 70, 1.15, ink, waving=True, t=t, facing=-1)                       # the stranger, waving
    stick(v, -150, hh - 70, 1.25, (30, 30, 40), waving=not frz, arm=0.6, t=t, scarf=True)   # you
    if rev:
        u = WD.smooth(WD.clip01((tl - reveal) / 0.35))
        stick(v, -330 - 60 * (1 - u), hh - 70, 1.2, ink, waving=True, t=t + 0.4, facing=1)   # the person BEHIND you
        v.line([(150, -40), (-240, -40)], RED, 7)
        v.poly([(-240, -60), (-280, -40), (-240, -20)], RED, None)
        v.text(-40, -80, "NOT YOU", 40, RED)
    v.text(-hw + 30, -hh + 34, label, 26, (110, 116, 140), anchor="lm")
    if scratches:
        rng = np.random.default_rng(int(t * 24))
        for _ in range(2):
            x = rng.uniform(-hw + 20, hw - 20)
            v.line([(x, -hh + 10), (x + rng.uniform(-6, 6), hh - 10)], (190, 196, 210), 2)


def marquee(v, t, text):
    v.rr(-330, -92, 330, 92, 18, (40, 10, 18), AMBER, 7)
    for k in range(22):
        a = k / 22
        x = -310 + 620 * a if a < 0.5 else 310 - 620 * (a - 0.5) * 2 + 0
        on = (int(t * 8) + k) % 3 != 0
        for (bx, by) in ((-310 + 620 * (k / 21), -76), (-310 + 620 * (k / 21), 76)):
            v.ell(bx, by, 7, 7, (255, 230, 150) if on else (120, 80, 40), None)
    v.text(0, -30, "NOW SHOWING", 30, AMBER)
    v.text(0, 24, text, 46, WHITE)


def alarm(v, tl, t, on=True):
    v.rr(-120, 40, 120, 170, 16, (60, 66, 84), INK, 6)
    v.rr(-150, 150, 150, 190, 10, (40, 44, 58), INK, 5)
    fl = on and (int(t * 6) % 2 == 0)
    v.ell(0, 30, 110, 70, (255, 70, 70) if fl else (190, 30, 40), INK, 7)
    v.ell(-30, 8, 30, 14, (255, 160, 160), None)
    v.text(0, 110, "ALARM", 36, (255, 220, 220))
    if fl:
        for k in range(8):
            a = 2 * math.pi * k / 8 + t
            v.line([(150 * math.cos(a), 30 + 110 * math.sin(a)), (200 * math.cos(a), 30 + 150 * math.sin(a))], (255, 90, 90), 8)


def mini_brain(v, x, y, hot):
    v.ell(x, y, 120, 86, PINK, INK, 6)
    v.line([(x - 70, y - 20), (x - 30, y - 40), (x + 10, y - 20), (x + 50, y - 40)], (200, 110, 130), 5)
    v.line([(x - 80, y + 20), (x - 40, y + 4), (x, y + 24), (x + 50, y + 6)], (200, 110, 130), 5)
    if hot > 0:
        v.ell(x - 10, y - 30, 34 + 16 * hot, 24 + 12 * hot, (255, 60 + int(80 * (1 - hot)), 40), None)


def scan(v, tl):
    v.rr(-420, -230, 420, 230, 22, (16, 30, 40), (120, 200, 210), 6)
    v.text(0, -190, "BRAIN SCAN", 30, (150, 230, 240))
    h1 = WD.smooth(WD.clip01(tl / 0.6))
    h2 = WD.smooth(WD.clip01((tl - 1.0) / 0.6))
    mini_brain(v, -200, -10, h1)
    mini_brain(v, 200, -10, h2)
    v.text(-200, 150, "LEFT OUT", 34, WHITE)
    v.text(200, 150, "PHYSICAL PAIN", 34, WHITE)
    if tl > 1.3:
        v.text(0, -10, "=", 80, (255, 200, 120))


def stamp(v, tl, lines):
    k = 1 + 0.6 * max(0.0, 1 - tl / 0.18)
    v.rr(-360 * k, -150 * k, 360 * k, 150 * k, 16, (255, 240, 236), RED, 10)
    for i, ln in enumerate(lines):
        v.text(0, (-90 + 90 * i) * k, ln, int(66 * k), RED)


def paper(v):
    v.rr(-330, -200, 330, 200, 10, (250, 248, 240), INK, 5)
    v.text(0, -150, "REVIEW OF GENERAL PSYCHOLOGY · 2001", 20, GREY)
    v.text(0, -60, "BAD IS", 70, INK)
    v.text(0, 20, "STRONGER", 70, RED)
    v.text(0, 100, "THAN GOOD", 70, INK)
    v.text(0, 168, "Baumeister et al.", 26, GREY, fnt=WD.FONT_HAND)


def gap(v, tl):
    v.rr(-400, -190, 400, 200, 22, (255, 252, 244), INK, 6)
    v.text(0, -144, "HOW MUCH DID THEY LIKE YOU?", 32, INK)
    for j, (lab_, L, col) in enumerate((("YOU GUESSED", 0.55, GREY), ("THE TRUTH", 1.0, GRN))):
        y = -40 + 120 * j
        w = 420 * L * WD.smooth(WD.clip01((tl - 0.5 * j) / 0.8))
        v.text(-370, y, lab_, 30, INK, anchor="lm")
        v.rr(-110, y - 30, -110 + max(20, w), y + 30, 14, col, INK, 4)
    if tl > 1.4:
        v.text(200, 166, "the LIKING GAP", 36, GRN)


def ball(v, tl, x0, y0, x1, y1, period=0.9):
    """Cyberball: the ball only ever goes between the other two."""
    u = (tl / period) % 1.0
    leg = int(tl / period) % 2
    a, b = ((x0, y0), (x1, y1)) if leg == 0 else ((x1, y1), (x0, y0))
    x = a[0] + (b[0] - a[0]) * u
    y = a[1] + (b[1] - a[1]) * u - 260 * math.sin(math.pi * u)
    v.ell(x, y, 30, 30, (250, 120, 60), INK, 5)
    v.line([(x - 24, y - 6), (x + 24, y + 6)], INK, 3)


def zzz(v, tl):
    for k in range(3):
        u = (tl * 0.6 + k / 3) % 1.0
        v.text(60 * k + 40 * u, -140 * u - 40 * k, "z", int(40 + 26 * k), (200, 210, 255, int(255 * (1 - u))))


def poster(v, title, sub, col):
    v.rr(-130, -190, 130, 190, 10, col, INK, 6)
    v.rr(-110, -170, 110, 60, 6, (30, 30, 40), None)
    stick(v, 0, 40, 0.9, (240, 240, 250), waving=True, t=1.0, facing=-1)
    v.text(0, 100, title, 34, WHITE)
    v.text(0, 146, sub, 24, (255, 230, 150))


def franchise(v, tl):
    items = [("THE WAVE", "2020", (120, 40, 60)), ("THE WAVE 2", "2022", (60, 60, 130)), ("THE WAVE 3", "REVENGE", (140, 70, 30)),
             ("THE WAVE 4", "3 AM CUT", (40, 100, 90))]
    for i, (a, b, c) in enumerate(items):
        u = WD.smooth(WD.clip01((tl - 0.25 * i) / 0.3))
        if u <= 0:
            continue
        x = -420 + 280 * i
        v2 = v
        v2.rr(x - 130, -190 + 300 * (1 - u), x + 130, 190 + 300 * (1 - u), 10, c, INK, 6)
        v2.rr(x - 110, -170 + 300 * (1 - u), x + 110, 60 + 300 * (1 - u), 6, (30, 30, 40), None)
        stick(v2, x, 40 + 300 * (1 - u), 0.9, (240, 240, 250), waving=True, t=tl * 3 + i, facing=-1)
        v2.text(x, 100 + 300 * (1 - u), a, 30, WHITE)
        v2.text(x, 146 + 300 * (1 - u), b, 24, (255, 230, 150))


def fixcard(v, n, l1, l2, col):
    v.rr(-380, -110, 380, 110, 22, (255, 252, 244), INK, 6)
    v.ell(-290, 0, 66, 66, col, INK, 6)
    v.text(-290, 4, str(n), 70, WHITE)
    v.text(-190, -26, l1, 46, INK, anchor="lm")
    v.text(-190, 40, l2, 32, col, anchor="lm")


def bubble(v, text, think=True):
    w = WD.font(WD.FONT_HAND, 100).getlength(text) / 100 * 21 + 60
    v.ell(0, 0, w, 74, WHITE, INK, 5)
    if think:
        v.ell(-w * 0.45, 108, 22, 22, WHITE, INK, 4)
        v.ell(-w * 0.6, 152, 12, 12, WHITE, INK, 4)
    else:
        v.poly([(-w * 0.3, 60), (-w * 0.1, 64), (-w * 0.45, 130)], WHITE, INK, 4)
    v.text(0, 2, text, 40, INK, fnt=WD.FONT_HAND)


def counter(v, tl, a, b):
    u = WD.clip01(tl / 1.0)
    val = int(a + (b - a) * u)
    v.rr(-150, -70, 150, 70, 14, (20, 22, 40), AMBER, 7)
    v.text(0, 4, f"{val}", 80, (255, 220, 140))


def clock3(v, t):
    v.rr(-200, -80, 200, 80, 20, (14, 16, 34), (90, 120, 220), 6)
    v.text(0, 4, "3:00" if int(t * 2) % 2 == 0 else "3 00", 100, (150, 200, 255))
    v.text(0, 62, "AM", 26, (120, 150, 220))


def tag(v, text, col, size=46, fg=WHITE):
    w = WD.font(WD.FONT_XB, 100).getlength(text) / 100 * size / 2 + 40
    v.rr(-w, -size * 0.95, w, size * 0.95, 14, col, INK, 5)
    v.text(0, 2, text, size, fg)


def chapter(v, n, title, col):
    v.rr(-330, -150, 330, 150, 26, (20, 16, 30), col, 8)
    v.text(0, -78, n, 38, col)
    v.text(0, 0, title[0], 58, WHITE)
    if len(title) > 1:
        v.text(0, 70, title[1], 58, col)


def signoff(v):
    v.rr(-380, -84, 380, 84, 20, (20, 16, 30), AMBER, 7)
    v.text(0, 6, "LOWKEY EXPLAINED.", 56, AMBER)


HALF = dict(movie=280, marquee=100, alarm=60, scan=240, stamp=160, paper=210, gap=200, fix=120, bubble=80, counter=80, clock3=90,
            tag=50, chapter=160, sign=90, franchise=200, poster=200)


def icon(f, cam, it, t, T, S):
    k = it["k"]
    at = R(T, it.get("at", 0.0))
    until = R(T, it.get("until"))
    if t < at or (until is not None and t > until + 0.2):
        return
    tl = t - at
    if k == "flash":
        a = 1 - tl / 0.18
        if a > 0:
            f.alpha_composite(Image.new("RGBA", f.size, (*it.get("col", (255, 255, 255)), int(200 * a))))
        return
    if k == "tint":
        a = it.get("a", 60) * min(1.0, tl / 0.4)
        f.alpha_composite(Image.new("RGBA", f.size, (*it["col"], int(a))))
        return
    if k == "brain":
        kit.brain(f, cam, it["x"], it["y"], it.get("s", 1.0) * pop(t, at, 0.3), t, look=(math.sin(t * 2), 0), wobble=it.get("wobble", 0.0))
        return
    x, y, s = it.get("x", 540), it.get("y", 560), it.get("s", 1.0)
    if WD.LANDSCAPE and k in HALF and not it.get("fixed"):
        top = cam.cy - WD.OUT_H / 2 / cam.z
        y = max(y, top + 70 / cam.z + HALF[k] * s)
    fade = 1 - WD.clip01((t - until) / 0.2) if until is not None else 1.0
    if k in ("movie", "ball", "zzz", "alarm", "franchise", "dark"):              # part of the world: no pop-in
        v = V(f, cam, x, y, 900, s, alpha=fade * it.get("alpha", 1.0))
        if k == "movie":
            movie(v, tl, t, R(T, it.get("reveal")) - at if it.get("reveal") is not None else None,
                  R(T, it.get("freeze")) - at if it.get("freeze") is not None else None, it.get("hw", 430), it.get("hh", 270),
                  label=it.get("label", "THE WAVE (2020)"))
        elif k == "ball":
            ball(v, tl, *it["pts"])
        elif k == "zzz":
            zzz(v, tl)
        elif k == "alarm":
            alarm(v, tl, t, it.get("on", True))
        elif k == "dark":
            hw, hh = it.get("hw", 430), it.get("hh", 270)
            v.rr(-hw, -hh, hw, hh, 6, (14, 10, 18), None)
        else:
            franchise(v, tl)
        v.done()
        return
    u = pop(t, at, 0.3)
    v = V(f, cam, x, y + 4 * math.sin(t * 2 + x), 700, s * u, rot=it.get("rot", 0), alpha=fade)
    if k == "marquee":
        marquee(v, t, it["text"])
    elif k == "scan":
        scan(v, tl)
    elif k == "stamp":
        stamp(v, tl, it["lines"])
    elif k == "paper":
        paper(v)
    elif k == "gap":
        gap(v, tl)
    elif k == "fix":
        fixcard(v, it["n"], it["l1"], it["l2"], it.get("col", RED))
    elif k == "bubble":
        bubble(v, it["text"], it.get("think", True))
    elif k == "counter":
        counter(v, tl, it["a"], it["b"])
    elif k == "clock3":
        clock3(v, t)
    elif k == "tag":
        tag(v, it["text"], it.get("col", VELVET), it.get("size", 46), it.get("fg", WHITE))
    elif k == "chapter":
        chapter(v, it["n"], it["title"], it.get("col", AMBER))
    elif k == "sign":
        signoff(v)
    v.done()


# ----------------------------------------------------------------------------- shot builder
def ex(x, fn=ST, moves=(), y=HY, s=HS, keys=(), **kw):
    return dict(x=x, y=y, s=s, fn=fn, kw=kw, moves=moves, keys=keys)


def shot(env, music, lines, hero=(), moves=(), icons=(), cam=None, sfx=(), extras=(), follow=None, punches=(), notes="", amb=None):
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

    def over(f, cam, t, T, S):
        for it in icons:
            icon(f, cam, it, t, T, S)

    BEATS.append(Beat(f"s{n:02d}", music, env, lns, build, over=over, music=music, until=None, pad=0.1, notes=dict(action=notes), amb=amb))
    return n


def lab(text, y=330, at=0.0, col=VELVET, x=540, size=46, **kw):
    return dict(k="tag", text=text, col=col, x=x, y=y, at=at, size=size, **kw)


def mv(kind, a, b, **kw):
    return (kind, a, b, kw)


SY, CY = envs14.SCR_Y, envs14.CEIL_Y
SCR = dict(k="movie", x=540, y=SY, s=1.0, fixed=True, hw=envs14.SCR_HW * WD.SPREAD ** 0.5, hh=envs14.SCR_HH)
CEIL = dict(k="movie", x=540, y=CY, s=0.55, alpha=0.85, fixed=True, hw=430, hh=270)
NIGHT = ("crickets", 0.35)

# ============================================================================= HOOK (lullaby_3am -> projector)
M = "lullaby_3am"
shot("c_bed", M, ["It's *3 AM*.", "You're *finally* falling asleep..."],
     hero=[H(0, ST, **BED)], moves=[mv("sit", 0.0, "end", f=-1)],
     icons=[dict(k="clock3", x=300 if not WD.LANDSCAPE else 420, y=560, at=0.05, s=0.7, until=("finally", 0.0)), dict(k="zzz", x=820, y=860, at="finally", s=1.0)],
     sfx=[(0.0, "tock", 0.4), ("finally", "rustle", 0.5)], cam=[(0, 600, 860, 1.25), ("end", 680, 900, 1.4)], amb=NIGHT,
     notes="Sits in bed in the moonlight, eyes closing; z's float up")
shot("c_bed", M, ["and your brain goes:", ("*\"Hey. Remember when you waved at someone...\"*", "Hey. Remember when you waved at someone...")],
     hero=[H(0, ST, **BED), H("hey", C.shocked, **BED)], moves=[mv("sit", 0.0, "end", f=-1), mv("tremble", "hey", ("hey", 0.4))],
     icons=[dict(CEIL, at="remember"), dict(k="brain", x=330, y=720, at="brain", s=0.9, wobble=0.6)],
     sfx=[("hey", "projector", 0.6), ("remember", "reel", 0.4)], cam=[(0, 640, 760, 1.05), ("end", 600, 700, 1.0)], amb=NIGHT,
     notes="Eyes snap open; the brain pops up and the ceiling lights up with the memory")
shot("c_cinema", "projector", [("*\"...who was waving at the person BEHIND you?\"*", "...who was waving at the person behind you?")],
     hero=[H(0, C.wave, x=540, **FAR)], moves=[mv("walk", 0.0, ("behind", 0.0), x=540, y=1300, s=2.0, f=1)],
     icons=[dict(SCR, reveal="behind", freeze=("behind", 0.3))],
     sfx=[(0.0, "projector", 0.5), ("behind", "scratch", 0.6)], cam=[(0, 540, 760, 1.0), ("end", 540, 820, 1.05)],
     notes="Inside his head: a private cinema plays it in full. The person behind appears; red arrow: NOT YOU")
shot("c_cinema", "projector", ["That was *six years* ago."],
     hero=[H(0, C.cringe, x=380)], icons=[dict(SCR, freeze=0.0), dict(k="counter", a=2020, b=2026, x=760, y=1000, at=0.1, s=0.7)],
     sfx=[("six", "ticks", 0.4)], cam=[(0, 480, 900, 1.15), ("end", 460, 920, 1.3)], notes="Cringes at the frozen frame; counter 2020 -> 2026")
shot("c_cinema", "projector", ["So why does your brain still play it like a *movie premiere*?"],
     hero=[H(0, C.confused, x=540, **FAR)], moves=[mv("look", 0.0, "end", n=1.5)],
     icons=[dict(SCR), dict(k="marquee", text="THE WAVE (2020)", x=540, y=SY + 300 if not WD.LANDSCAPE else SY + 330, at="premiere", s=0.8)],
     sfx=[("premiere", "chime", 0.5), ("premiere", "cheer", 0.25)], cam=[(0, 540, 820, 1.0), ("end", 540, 800, 1.06)],
     notes="Alone in the empty cinema, looking around; NOW SHOWING marquee pops")
shot("c_bed", "projector", ["Most people think it means they're *weird*.", "Or *broken*."],
     hero=[H(0, C.sad, x=420)], moves=[mv("trudge", 0.0, "end", x=300)],
     icons=[lab("WEIRD?", y=520, at="weird", col=GREY, x=640), lab("BROKEN?", y=640, at="broken", col=GREY, x=760)],
     sfx=[("weird", "deflate", 0.4), ("broken", "deflate", 0.4)], follow=dict(z=1.15, x_bias=0.5), amb=NIGHT,
     notes="Trudges across the dark bedroom, sad")
P_FAKE0 = shot("c_dawn", "projector", ["You're not.", "Your brain is actually trying to *protect* you."],
               hero=[H(0, C.shocked, x=420), H("protect", C.confident, x=420)], moves=[mv("spin", ("not", 0.0), ("not", 0.6), n=1), mv("jump", "protect", ("protect", 0.7), h=110)],
               icons=[dict(k="flash", at="not", col=(255, 236, 200)), lab("PROTECT", y=560, at="protect", col=GRN, size=54)],
               sfx=[("not", "scratch", 0.5), ("protect", "powerup", 0.4)], cam=[(0, 480, 900, 1.15), ("end", 480, 880, 1.1)], punches=["protect"],
               notes="HEAD FAKE: the room flips to warm light; he spins and jumps")
shot("c_bed", "lullaby_3am", ["But the *3 AM* part?", "That's a whole different problem."],
     hero=[H(0, C.think, x=540)], moves=[mv("look", "different", "end", n=1)],
     icons=[dict(k="clock3", x=540, y=600, at="3", s=0.8)], sfx=[("3", "tock", 0.6), ("different", "riser", 0.35)],
     cam=[(0, 540, 880, 1.2), ("end", 540, 860, 1.35)], amb=NIGHT, notes="Back in the dark: the clock glows; slow push in (RE-HOOK)")

# ============================================================================= 1 · THE ALARM (alarm_pulse)
M = "alarm_pulse"
P1 = shot("c_control", M, ["Reason one: your brain files embarrassment as *danger*."],
          hero=[H(0, ST, x=-100)], moves=[mv("run", 0.0, ("files", 0.0), x=420), mv("skid", ("files", 0.0), ("files", 0.4), x=420)],
          icons=[dict(k="chapter", n="REASON 1", title=("THE", "ALARM"), x=540, y=520, at=0.1, s=0.75, col=RED, until=("danger", -0.1)),
                 dict(k="alarm", x=760, y=1000, at="danger", s=0.9)],
          sfx=[(0.0, "whoosh", 0.4), ("danger", "klaxon", 0.5)], follow=dict(z=1.1, x_bias=0.4),
          notes="Sprints into the night-shift control room; the big red ALARM starts flashing")
shot("c_lab", M, ["For early humans, getting rejected by the group was a *real* threat."],
     hero=[H(0, C.sad, x=280)], moves=[mv("trudge", 0.0, "end", x=180)],
     extras=[ex(560, C.excited, s=1.9, costume="friend", moves=[mv("walk", 0.0, "end", x=720)]), ex(700, C.wave, s=1.8, costume="pal", moves=[mv("walk", 0.0, "end", x=880)])],
     icons=[lab("THE GROUP", y=760, at=0.2, col=GRN, x=760), lab("ALONE = DANGER", y=600, at="real", col=RED, x=300)],
     sfx=[("real", "impact", 0.4)], cam=[(0, 480, 900, 1.05), ("end", 460, 900, 1.1)], notes="The group walks away; he's left behind")
shot("c_lab", M, ["In one brain-scan study, just being left out of a simple *ball-tossing game*..."],
     hero=[H(0, C.confused, x=540, **MID)], moves=[mv("look", 0.3, "end", n=2)],
     extras=[ex(220, C.present, costume="friend"), ex(860, C.present, costume="pal")],
     icons=[dict(k="ball", x=540, y=1000, s=1.0, at="simple", pts=(-270, 60, 270, 60))],
     sfx=[("simple", "bonk", 0.5), (("simple", 0.9), "bonk", 0.5), (("simple", 1.8), "bonk", 0.5)], cam=[(0, 540, 900, 1.0), ("end", 540, 900, 1.06)],
     notes="Cyberball, live: the ball flies between the other two, never to him; he watches it go back and forth")
P_FAKE1 = shot("c_lab", M, ["lit up a region also linked to the distress of *physical pain*."],
               hero=[H(0, C.shocked, x=240)], icons=[dict(k="scan", x=640, y=600, at=0.1, s=0.75)],
               sfx=[(0.0, "zap", 0.4), ("physical", "impact", 0.6)], cam=[(0, 500, 880, 1.1), ("end", 500, 880, 1.15)],
               notes="HEAD FAKE: the scan lights the same spot for 'left out' and 'physical pain'")
shot("c_control", M, ["So your brain doesn't save cringe as *\"awkward\"*..."],
     hero=[H(0, C.point_right, x=300, look=(1, -0.2))], icons=[dict(k="alarm", x=760, y=1000, at=0.0, s=0.9, on=False), lab("AWKWARD", y=560, at="awkward", col=GREY, x=700)],
     sfx=[("awkward", "pop", 0.4)], cam=[(0, 520, 880, 1.12), ("end", 520, 880, 1.16)], notes="Points at the quiet panel")
shot("c_control", M, ["it saves it as:", ("*NEVER. DO THIS. AGAIN.*", "Never. Do this. Again.")],
     hero=[H(0, C.hands_on_head, x=300)], moves=[mv("tremble", "never", "end")],
     icons=[dict(k="alarm", x=760, y=1000, at=0.0, s=0.9), dict(k="stamp", lines=("NEVER.", "DO THIS.", "AGAIN."), x=600, y=560, at="never", s=0.7),
            dict(k="tint", col=(255, 40, 40), a=40, at="never")],
     sfx=[("never", "stamp", 0.6), ("do", "stamp", 0.5), ("again", "stamp", 0.6), ("never", "klaxon", 0.5)],
     cam=[(0, 540, 880, 1.15), ("end", 560, 860, 1.3)], punches=["never", "again"], notes="Red alarm floods the room; stamped in red, three hits")
shot("c_archive", M, ["And bad moments stick harder than good ones.", "One famous paper is literally called *\"Bad is stronger than good.\"*"],
     hero=[H(0, ST, x=540, y=1300, s=2.0)], moves=[mv("walk", 0.0, ("paper", 0.0), x=540, **MID, f=1), mv("look", ("paper", 0.0), "end", n=1)],
     icons=[dict(k="paper", x=540, y=600, at="bad", s=0.72)],
     sfx=[("stick", "page", 0.4), ("bad", "stamp", 0.5)], cam=[(0, 540, 880, 1.1), ("end", 540, 840, 1.18)],
     notes="Walks AWAY from us down the endless cringe archive; the paper's title card pops")
shot("c_bed", "lullaby_3am", ["Okay. But why does it wait until *night*?"],
     hero=[H(0, C.confused, **BED)], moves=[mv("sit", 0.0, "end", f=-1), mv("look", 0.2, "end", n=1)],
     icons=[dict(k="bubble", text="why NIGHT?", x=480, y=660, at="night", s=0.8)], sfx=[("night", "riser", 0.35)],
     cam=[(0, 620, 860, 1.2), ("end", 680, 880, 1.35)], amb=NIGHT, notes="RE-HOOK: back in bed, staring at the window")

# ============================================================================= 2 · THE 3 AM BRAIN (midnight_lofi)
M = "midnight_lofi"
P2 = shot("c_control", M, ["Reason two: after midnight, your brain runs on a *different crew*."],
          hero=[H(0, ST, x=-100)], moves=[mv("walk", 0.0, ("crew", 0.0), x=380), mv("look", ("crew", 0.0), "end", n=1)],
          icons=[dict(k="chapter", n="REASON 2", title=("THE 3 AM", "BRAIN"), x=540, y=520, at=0.1, s=0.72, col=BLUE, until=("crew", -0.1)),
                 dict(k="clock3", x=540, y=560, at="crew", s=0.6)],
          sfx=[(0.0, "tock", 0.5), ("crew", "click", 0.4)], follow=dict(z=1.1, x_bias=0.4), notes="Walks into the control room on night shift")
shot("c_control", M, ["Scientists call it the *\"Mind After Midnight\"* idea."],
     hero=[H(0, C.present, x=300)], icons=[lab("THE MIND AFTER MIDNIGHT", y=520, at="mind", col=(60, 70, 150), size=44, x=600), lab("(a hypothesis)", y=620, at="idea", col=GREY, size=30, x=640)],
     sfx=[("mind", "chime", 0.4)], cam=[(0, 520, 880, 1.12), ("end", 520, 880, 1.16)], notes="Presents the idea - flagged as a hypothesis")
shot("c_control", M, ["Late at night, your emotional *alarm* gets louder..."],
     hero=[H(0, C.shocked, x=320)], moves=[mv("tremble", "alarm", "end")],
     icons=[dict(k="alarm", x=740, y=1000, at=0.0, s=0.8 if not WD.LANDSCAPE else 0.9, until=("alarm", 0.0), on=False),
            dict(k="alarm", x=740, y=1000, at="alarm", s=1.15)],
     sfx=[("alarm", "klaxon", 0.6)], cam=[(0, 600, 900, 1.15), ("end", 640, 920, 1.3)], punches=["louder"],
     notes="The alarm grows bigger and flashes; he trembles")
P_FAKE2 = shot("c_control", M, ["while the part that says *\"relax, it's fine\"*...", "is basically *off shift*."],
               hero=[H(0, ST, x=300), H("off", C.point_right, x=300, look=(1, 0))], moves=[mv("walk", 0.0, ("off", 0.0), x=480)],
               icons=[lab("relax, it's fine", y=560, at="relax", col=GRN, size=40, x=800), lab("OFF SHIFT", y=680, at="off", col=RED, size=48, x=800)],
               sfx=[("relax", "chime", 0.4), ("off", "click", 0.6)], cam=[(0, 600, 900, 1.1), ("end", 700, 920, 1.25)],
               notes="HEAD FAKE: walks over to the CALM DOWN desk... empty chair, 'back at 7 AM'")
shot("c_bed", M, ["No noise.", "No people.", "No distractions.", "Just you... and the *replay* button."],
     hero=[H(0, ST, x=540, **FAR)], moves=[mv("walk", 0.0, ("just", 0.0), x=540, y=1300, s=2.0, f=1), mv("crouch", "replay", "end")],
     icons=[dict(CEIL, at="replay"), lab("REPLAY", y=900, at="replay", col=RED, x=760)],
     sfx=[("noise", "tock", 0.3), ("people", "tock", 0.3), ("distractions", "tock", 0.3), ("replay", "projector", 0.6)],
     cam=[(0, 540, 820, 1.0), ("end", 540, 860, 1.15)], amb=NIGHT,
     notes="Walks toward us through the silent room; the ceiling movie starts again")
shot("c_bed", "lullaby_3am", ["And here's the part nobody tells you..."],
     hero=[H(0, C.think, x=540)], moves=[mv("look", 0.0, "end", n=1)],
     sfx=[(0.0, "riser", 0.4)], cam=[(0, 540, 860, 1.25), ("end", 540, 840, 1.45)], amb=NIGHT, notes="RE-HOOK: slow push in, whisper-close")

# ============================================================================= 3 · NOBODY'S WATCHING (day_whistle)
M = "day_whistle"
P3 = shot("c_cinema", "projector", ["Reason three: you're the *only one* still watching."],
          hero=[H(0, ST, x=540, **FAR)], moves=[mv("look", 0.0, "end", n=2)],
          icons=[dict(SCR, freeze=0.0), dict(k="chapter", n="REASON 3", title=("NOBODY'S", "WATCHING"), x=540, y=SY, at=0.1, s=0.7, col=GRN, fixed=True)],
          sfx=[(0.0, "projector", 0.4), ("only", "impact", 0.4)], cam=[(0, 540, 820, 1.0), ("end", 540, 840, 1.06)],
          notes="Wide: the whole cinema is empty except him")
shot("c_day", M, ["In one set of studies, people chatted with a stranger,", "then guessed how much that stranger *liked* them."],
     hero=[H(0, C.present, x=360)], extras=[ex(700, C.wave, costume="friend")],
     icons=[dict(k="bubble", text="did they like me?", x=360, y=640, at="guessed", s=0.8)],
     sfx=[(0.0, "birds", 0.4), ("guessed", "pop", 0.4)], cam=[(0, 540, 900, 1.08), ("end", 520, 900, 1.12)],
     notes="Daylight: he chats with a stranger, then wonders")
P_FAKE3 = shot("c_day", M, ["They *underestimated* it.", "Again and again."],
               hero=[H(0, C.shocked, x=320)], icons=[dict(k="gap", x=600, y=600, at="underestimated", s=0.72)],
               sfx=[("underestimated", "scratch", 0.5), ("again", "ding", 0.5)], cam=[(0, 520, 900, 1.12), ("end", 540, 880, 1.18)], punches=["underestimated"],
               notes="HEAD FAKE: the bars - you guessed low, the truth is high")
shot("c_day", M, ["Even after *months* of living together as roommates."],
     hero=[H(0, C.excited, x=380)], extras=[ex(700, C.excited, costume="pal")],
     icons=[dict(k="counter", a=1, b=9, x=540, y=560, at="months", s=0.6), lab("MONTHS", y=680, at="months", col=AMBER, size=36)],
     sfx=[("months", "ticks", 0.4)], cam=[(0, 540, 900, 1.08), ("end", 540, 900, 1.1)], notes="Roommates, still underestimating")
shot("c_day", M, ["Researchers called it *the liking gap*:", "people like you *more* than you think."],
     hero=[H(0, C.wave, x=-100)], moves=[mv("walk", 0.0, ("more", 0.0), x=420), mv("hop", "more", ("more", 0.6), h=30, n=2)],
     extras=[ex(820, C.wave, costume="friend"), ex(1040, C.excited, costume="pal", s=1.7, y=1220)],
     icons=[lab("THE LIKING GAP", y=520, at="liking", col=GRN, size=52)],
     sfx=[("liking", "stamp", 0.5), ("more", "sparkle", 0.5)], follow=dict(z=1.06, x_bias=0.45), notes="Walks into the sunny street; people wave at HIM")
shot("c_day", M, ["That person you waved at?", "They forgot it *that day*."],
     hero=[H(0, ST, x=300)], extras=[ex(-80, ST, moves=[mv("walk", 0.0, "end", x=1200)], s=1.6, y=1200, costume="friend")],
     icons=[dict(k="bubble", text="lunch... laundry... cat", x=700, y=640, at="forgot", s=0.7)],
     sfx=[("forgot", "pop", 0.4)], cam=[(0, 540, 900, 1.08), ("end", 600, 900, 1.12)],
     notes="The stranger strolls by thinking about lunch, not him")
shot("c_day", M, ["You turned it into a *six-year franchise*."],
     hero=[H(0, C.cringe, x=540, **MID)], icons=[dict(k="franchise", x=540, y=600, at="turned", s=0.62)],
     sfx=[("turned", "reel", 0.5), ("franchise", "cheer", 0.2)], cam=[(0, 540, 880, 1.05), ("end", 540, 880, 1.1)],
     notes="Four posters slide up: THE WAVE 1-4 (3 AM CUT)")
shot("c_cinema", "projector", ["So... how do you turn the projector *off*?"],
     hero=[H(0, C.think, x=540, **FAR)], moves=[mv("look", 0.0, "end", n=1)],
     icons=[dict(SCR)], sfx=[("projector", "projector", 0.4), ("off", "riser", 0.35)], cam=[(0, 540, 820, 1.0), ("end", 540, 860, 1.12)],
     notes="RE-HOOK: back in the cinema, looking up at the beam")

# ============================================================================= 4 · THE FIX (sunrise_keys)
M = "sunrise_keys"
P4 = shot("c_dawn", M, ["Fix one: talk to yourself like a *friend*.", "Use your *own name*, not \"I\"."],
          hero=[H(0, C.present, x=380), H("name", C.point_self, x=380)],
          icons=[dict(k="fix", n=1, l1="USE YOUR NAME", l2="not \"I\"", x=540, y=460, at=0.0, s=0.75, col=BLUE),
                 dict(k="bubble", text="you're okay, buddy", x=700, y=720, at="name", s=0.7, think=False)],
          sfx=[(0.0, "pop", 0.5), ("name", "chime", 0.4)], cam=[(0, 520, 900, 1.1), ("end", 500, 900, 1.15)],
          notes="Sunrise bedroom; he talks to himself kindly")
shot("c_dawn", M, ["Studies on this kind of self-talk found it helps people stay *calmer* when they look back on bad moments."],
     hero=[H(0, C.confident, x=420)], moves=[mv("walk", 0.0, ("calmer", 0.0), x=560)],
     icons=[dict(k="alarm", x=820, y=1000, at=0.0, s=0.7, on=False), lab("CALMER", y=560, at="calmer", col=GRN, size=52)],
     sfx=[("calmer", "sparkle", 0.4)], cam=[(0, 540, 900, 1.08), ("end", 560, 900, 1.12)], notes="The alarm sits quiet")
shot("c_archive", M, ["Fix two: ask, *\"Will this matter in five years?\"*"],
     hero=[H(0, C.think, x=540, **MID)], moves=[mv("look", 0.0, "end", n=1)],
     icons=[dict(k="fix", n=2, l1="5 YEARS FROM NOW?", l2="zoom out", x=540, y=480, at=0.0, s=0.72, col=AMBER)],
     sfx=[(0.0, "pop", 0.5)], cam=[(0, 540, 860, 1.3), ("end", 540, 860, 1.0)], notes="The camera pulls way back down the archive (zoom out)")
shot("c_archive", M, ["Picturing the future makes today's pain feel *smaller*."],
     hero=[H(0, C.confident, x=540, y=1300, s=2.0)], moves=[mv("walk", 0.0, "end", x=540, **FAR, f=1)],
     icons=[dict(k="stamp", lines=("tiny.",), x=540, y=600, at="smaller", s=0.4)],
     sfx=[("smaller", "deflate", 0.5)], cam=[(0, 540, 880, 1.1), ("end", 540, 860, 1.05)], notes="He walks away down the aisle, smaller and calmer")
P_FAKE4 = shot("c_day", M, ["And fix three: remember the *liking gap*.", "They're *not* replaying it."],
               hero=[H(0, C.wave, x=300)], extras=[ex(780, C.wave, costume="friend")],
               icons=[dict(k="fix", n=3, l1="THE LIKING GAP", l2="they're not replaying it", x=540, y=460, at=0.0, s=0.75, col=GRN)],
               sfx=[(0.0, "pop", 0.5), ("not", "ding", 0.5)], cam=[(0, 540, 900, 1.08), ("end", 540, 900, 1.12)], notes="Same wave... the stranger waves back at HIM this time")
shot("c_cinema", M, ["So you don't have to either."],
     hero=[H(0, C.confident, x=540, **FAR)], moves=[mv("jump", 0.1, 0.8, h=130)],
     icons=[dict(SCR, until=0.7), dict(k="dark", x=540, y=SY, at=0.75, fixed=True, hw=envs14.SCR_HW * WD.SPREAD ** 0.5, hh=envs14.SCR_HH), dict(k="flash", at=0.7, col=(10, 10, 20))],
     sfx=[(0.15, "proj_off", 0.7), (0.7, "thud", 0.3)], cam=[(0, 540, 820, 1.0), ("end", 540, 860, 1.08)],
     notes="Jumps up and hits the switch: the screen goes dark")

# ============================================================================= ENDING
shot("c_bed", M, ["Your brain isn't against you.", "It's just a *night-shift guard*...", "who's way too good at his job."],
     hero=[H(0, ST, **BED), H("guard", C.excited, **BED)], moves=[mv("sit", 0.0, "end", f=-1)],
     icons=[dict(k="brain", x=320, y=700, at="guard", s=0.9, wobble=0.3), lab("NIGHT-SHIFT GUARD", y=480, at="guard", col=(60, 70, 150), size=40),
            dict(k="zzz", x=820, y=860, at="job", s=1.0)],
     sfx=[("guard", "chime", 0.4), ("job", "rustle", 0.4)], cam=[(0, 600, 860, 1.2), ("end", 660, 880, 1.3)], amb=NIGHT,
     notes="Back in bed, peaceful; the brain gives a salute; z's")
P_CTA = shot("c_dawn", M, ["So be honest:", "what's *your* 3 AM cringe?", "*Comment CRINGE* and drop yours. I'll go first:"],
             hero=[H(0, C.point_right, x=540, look=(-0.5, -0.2), **FAR), H("cringe", C.present, x=540, **FAR)],
             moves=[mv("walk", 0.0, "end", x=540, y=1300, s=2.0, f=1)],
             sfx=[("comment", "pop", 0.5)], cam=[(0, 540, 820, 1.0), ("end", 540, 880, 1.12)],
             notes="Walks up to camera in the sunrise, asks the viewer")
shot("c_day", "day_whistle", ["a waiter said *\"enjoy your meal\"*...", "and I said *\"you too.\"*"],
     hero=[H(0, C.wave, x=320), H("you", C.cringe, x=320)], extras=[ex(760, C.present, costume="pal")],
     icons=[dict(k="bubble", text="enjoy your meal!", x=780, y=700, at="enjoy", s=0.7, think=False, until=("you", -0.1)),
            dict(k="bubble", text="you too.", x=320, y=700, at="you", s=0.8, think=False)],
     sfx=[("you", "wahwah", 0.5)], cam=[(0, 540, 900, 1.1), ("end", 480, 900, 1.25)], punches=["too"],
     notes="The waiter, the reply, the cringe face")
shot("c_bed", "lullaby_3am", [("LOWKEY EXPLAINED.", "Lowkey explained.")],
     hero=[H(0, C.wave, k=0.6)], icons=[dict(k="sign", x=540, y=880, at=0.0, s=0.85)],
     sfx=[(0.0, "chime", 0.6)], cam=[(0, 540, 900, 1.08), ("end", 540, 900, 1.08)], amb=NIGHT, notes="Sign-off in the moonlight")

# ----------------------------------------------------------------------------- retention kit
PROGRESS = dict(steps=[(P1, "the alarm"), (P2, "3 AM brain"), (P3, "nobody's watching"), (P4, "the fix")], until=P_FAKE4 + 1)
REVEALS = [P_FAKE0, P_FAKE1, P_FAKE2, P_FAKE3]
COMMENT_CTA = dict(word="CRINGE", shot=P_CTA, line="+ your 3 AM moment", at=1.2)
