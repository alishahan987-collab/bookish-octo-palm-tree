"""
Episode 10 - Why Social Media Life Looks So Perfect  (~2:00)
Look: 'filter vs reality' (envs10): every glossy 'perfect' set has a grey, messy 'real' twin.
The stickman rides a bike, drives a convertible, sits in bed scrolling at 2 AM, walks in the park.
Music: darkpop -> summerpop -> lofi_rain -> trapdark -> indie_hope -> musicbox (all new). Narrator Fenrir, no captions.
"""
import math
import numpy as np
from PIL import Image
import character as C
import world as WD
import sound as SND
import envs10  # noqa: F401
import kit
from kit import V, pop, hero_track, shake_cam
import ep06_spotlight as E6
import ep08_smart as E8
from engine import Beat, N

TITLE = "Why Social Media Life Looks So Perfect"
HOOKS = ["What if I told you that everything you scroll past... is a lie?",
         "Your friend's perfect life? You only saw one second of it.",
         "Social media isn't real life. It's a highlight reel. Here's what you don't see."]
HOOK_CHOICE = "1 - the creator's own 'what if I told you' hook; a bold claim answered within 10 seconds."
SOURCES = [
    "Festinger (1954), 'A theory of social comparison processes', Human Relations 7(2), 117-140",
    "Chou & Edge (2012), ''They are happier and having better lives than I am': the impact of using Facebook on perceptions of others' lives', Cyberpsychology, Behavior, and Social Networking 15(2), 117-121",
    "Verduyn et al. (2015), 'Passive Facebook usage undermines affective well-being: experimental and longitudinal evidence', Journal of Experimental Psychology: General 144(2), 480-488",
    "Wall Street Journal (Sept 2021), 'Facebook knows Instagram is toxic for teen girls, company documents show' - internal slide: 'We make body image issues worse for one in three teen girls'",
    "Sherman, Payton, Hernandez, Greenfield & Dapretto (2016), 'The power of the like in adolescence: effects of peer influence on neural and behavioral responses to social media', Psychological Science 27(7), 1027-1035",
    "Hunt, Marx, Lipson & Young (2018), 'No more FOMO: limiting social media decreases loneliness and depression', Journal of Social and Clinical Psychology 37(10), 751-768",
]
YT_TITLE = "Why Social Media Life Looks So Perfect (The Dark Truth)"
YT_DESCRIPTION = """What if I told you that everything you scroll past... is a lie? Not fake. Just edited.

Social media is a highlight reel: nobody posts the traffic jam, the fight before the photo, or the forty takes it took to look effortless. But your brain compares anyway, and online you're comparing your messy behind-the-scenes to everyone else's best moments.

In one study, the more time people spent on Facebook, the more they believed others were happier and had better lives. Another found that passive scrolling left people feeling worse, mostly because of envy. Instagram's own internal research, leaked in 2021, said it made body image issues worse for one in three teen girls.

The way out: remember every post is a highlight, unfollow accounts that make you feel small, cut down (30 minutes a day for three weeks reduced loneliness and depression in one study), and go live your unfiltered life.

Sources: Festinger (1954); Chou & Edge (2012); Verduyn et al. (2015); Wall Street Journal (2021); Hunt et al. (2018).

Lowkey Explained."""
HASHTAGS = ["#socialmedia", "#psychology", "#mentalhealth", "#comparison", "#instagram", "#reality", "#animation", "#lowkeyexplained"]

LEAD, GAP, TARGET = 0.08, 0.18, None
FADE_IN, FADE_OUT = 0.05, 0.8
LUFS = -14.0
CAPTIONS = False
SND.VOICES["N"] = ("am_fenrir", 1.08)
SND.MUSIC_GAIN = 0.16
SND.PREROLL = 0.06
MUSIC_DROPS = []

HX, HY, HS = 540, 1300, 2.0
INK, WHITE = kit.INK, kit.WHITE
PINK, GOLD, GREY, RED, GRN, PUR = (255, 90, 150), (255, 200, 90), (120, 124, 132), (226, 60, 72), (60, 180, 110), (130, 70, 240)
BEATS = []
R = E6.R
ST = C.stand


def mk(fn, x=HX, s=HS, y=HY, **kw):
    return fn(x=x, y=y, scale=s, **kw)


def H(w, fn, **kw):
    return (w, fn, kw)


# ----------------------------------------------------------------------------- riding / driving / sitting rig
def two_bone(tx, ty, l1, l2, side):
    """Absolute rig angles (0 = straight down, + = toward +x) for a two-bone limb reaching (tx, ty)."""
    d = max(abs(l1 - l2) + 1e-3, min(l1 + l2 - 1e-3, math.hypot(tx, ty)))
    th = math.degrees(math.atan2(tx, ty))
    al = math.degrees(math.acos((l1 ** 2 + d ** 2 - l2 ** 2) / (2 * l1 * d)))
    best = None
    for a in (th + al, th - al):
        e = C.vec(a, l1)
        b = math.degrees(math.atan2(tx - e[0], ty - e[1]))
        sc = e[0] * side
        if best is None or sc > best[0]:
            best = (sc, (a, b))
    return best[1]


BIKE = dict(R=30.0, rear=(-48, -30), front=(52, -30), crank=(0, -30), seat=(-12, -90), bar=(44, -118), pedal=14.0, lean=22.0)
CAR = dict(seat=(-10, -62), wheel=(36, -116), lean=4.0)
SEAT = dict(seat=(0, -66), lean=2.0)


class Rider(C.Track):
    """Hero track whose body rides a bike / drives a car / sits (legs under a blanket) between t0 and t1."""

    def __init__(self, keys, mode, t0, t1, x0, x1, seed=1):
        super().__init__(keys, (), seed=seed)
        self.mode, self.t0, self.t1, self.x0, self.x1 = mode, t0, t1, x0, x1

    def xpos(self, t):
        u = WD.clip01((t - self.t0) / max(1e-6, self.t1 - self.t0))
        return self.x0 + (self.x1 - self.x0) * u

    def raw(self, t):
        p = super().raw(t)
        p["x"] = self.xpos(t)
        return p

    def pose(self, t):
        p = super().pose(t)
        x = self.xpos(t)
        p["x"] = x
        dist = abs(x - self.x0) / p["scale"]
        moving = self.t0 <= t <= self.t1 and self.x1 != self.x0
        if self.mode == "bike":
            g = BIKE
            hipx, hipy = g["seat"]
            th = dist / g["R"] * 0.55
            legs = []
            for i in range(2):
                a = th + i * math.pi
                fx = g["crank"][0] + g["pedal"] * math.cos(a) - hipx
                fy = g["crank"][1] + g["pedal"] * math.sin(a) - hipy
                legs.append(two_bone(fx, fy, C.THIGH, C.SHIN, 1))
            p["legs"] = tuple(legs)
            low = max(C.vec(ta, C.THIGH)[1] + C.vec(sa, C.SHIN)[1] for ta, sa in legs)
            p["yoff"] = -hipy - low - 3
            lean = g["lean"]
            target = g["bar"]
        elif self.mode == "car":
            g = CAR
            hipx, hipy = g["seat"]
            legs = ((88.0, 62.0), (84.0, 58.0))
            p["legs"] = legs
            low = max(C.vec(ta, C.THIGH)[1] + C.vec(sa, C.SHIN)[1] for ta, sa in legs)
            p["yoff"] = -hipy - low - 3 + 2.0 * math.sin(t * 9) * moving
            lean = g["lean"]
            target = g["wheel"]
        else:                                                    # sit (in bed): legs forward under the blanket
            g = SEAT
            hipx, hipy = g["seat"]
            legs = ((84.0, 70.0), (80.0, 66.0))
            p["legs"] = legs
            low = max(C.vec(ta, C.THIGH)[1] + C.vec(sa, C.SHIN)[1] for ta, sa in legs)
            p["yoff"] = -hipy - low - 3
            p["lean"] = g["lean"] + p["lean"] * 0.3
            p["facing"] = max(0.2, p["facing"])
            return p
        p["lean"] = lean
        p["facing"] = 0.75
        up = (math.sin(math.radians(lean)), -math.cos(math.radians(lean)))
        sx, sy = hipx + up[0] * (C.TORSO - C.SHOULDER_DROP), hipy + up[1] * (C.TORSO - C.SHOULDER_DROP)
        arms = []
        for k, side in ((-4, -1), (4, -1)):
            a, b = two_bone(target[0] + k - sx, target[1] - sy, C.UPPER, C.FORE, side)
            arms.append((a - lean, b - lean))
        p["arms"] = tuple(arms)
        p["walking"] = moving
        return p


def rider(keys, mode, t0, t1, x0, x1):
    return lambda T: Rider([(R(T, w), mk(fn, x=x0, **kw), "io") for (w, fn, kw) in keys], mode, R(T, t0), R(T, t1), x0, x1)


# ----------------------------------------------------------------------------- vehicles (drawn over the hero)
def draw_bike(v, dist, col=(40, 40, 46), accent=PINK):
    g = BIKE
    rot = dist / g["R"]
    for cx, cy in (g["rear"], g["front"]):
        v.ell(cx, cy, g["R"], g["R"], None, col, 4)
        for k in range(4):
            a = rot + k * math.pi / 4
            v.line([(cx - g["R"] * math.cos(a), cy - g["R"] * math.sin(a)), (cx + g["R"] * math.cos(a), cy + g["R"] * math.sin(a))], (150, 150, 160), 1.4)
    c, s, b, r, fr = g["crank"], g["seat"], g["bar"], g["rear"], g["front"]
    v.line([r, c, (s[0] + 6, s[1] + 10), r], accent, 5)
    v.line([c, (b[0] - 6, b[1] + 16), fr], accent, 5)
    v.line([(s[0] + 6, s[1] + 10), (b[0] - 6, b[1] + 16)], accent, 5)
    v.line([(s[0] - 10, s[1] + 2), (s[0] + 14, s[1] + 2)], col, 6)
    v.line([(b[0] - 6, b[1] + 16), b, (b[0] + 8, b[1] - 2)], col, 4)
    v.ell(c[0], c[1], 7, 7, col, None)


def draw_car(v, dist, body=(255, 70, 110), trim=(255, 230, 240), grey=False):
    rot = dist / 24
    if grey:
        body, trim = (150, 150, 156), (200, 200, 204)
    v.poly([(-128, -20), (-132, -62), (-104, -84), (60, -84), (120, -70), (146, -52), (146, -20)], body, INK, 4)
    v.line([(-120, -60), (140, -56)], trim, 3)
    v.poly([(46, -84), (30, -132), (36, -134), (58, -84)], (200, 230, 255), INK, 3)       # windshield
    v.ell(140, -48, 8, 6, (255, 240, 170), INK, 2)
    for cx in (-84, 98):
        v.ell(cx, -22, 24, 24, (30, 30, 36), INK, 3)
        v.ell(cx, -22, 11, 11, (190, 190, 200), None)
        for k in range(3):
            a = rot + k * 2 * math.pi / 3
            v.line([(cx, -22), (cx + 10 * math.cos(a), -22 + 10 * math.sin(a))], (90, 90, 100), 2)


def draw_bed(v):
    v.rr(-180, -60, 200, 0, 8, (90, 80, 140), INK, 4)
    v.rr(-170, -104, 180, -44, 30, (120, 140, 220), INK, 4)                                  # blanket over the legs
    for k in range(4):
        v.line([(-130 + 80 * k, -96), (-110 + 80 * k, -52)], (100, 120, 200), 3)


# ----------------------------------------------------------------------------- props
def post_frame(v, tl, user, likes, grey=False):
    """An Instagram-style post border around the scene (not a real app): header, like counter, caption tag."""
    edge = (255, 255, 255) if not grey else (170, 170, 176)
    v.rr(-470, -660, 470, 640, 30, None, edge, 12)
    v.rr(-470, -660, 470, -560, 30, edge, None)
    v.ell(-410, -610, 30, 30, PINK if not grey else GREY, INK, 3)
    v.text(-370, -610, user, 34, INK, WD.FONT_XB, anchor="lm")
    v.rr(-470, 540, 470, 640, 30, edge, None)
    n = int(likes * WD.clip01(tl / 1.2))
    heart(v, -410, 590, 26, RED if not grey else GREY)
    v.text(-370, 590, f"{n:,} likes" if not grey else "unposted", 34, INK, WD.FONT_XB, anchor="lm")
    v.text(300, 590, "#perfect" if not grey else "#reality", 30, PINK if not grey else GREY, WD.FONT_XB)


def heart(v, x, y, r, col):
    v.ell(x - r * 0.5, y - r * 0.3, r * 0.55, r * 0.55, col, None)
    v.ell(x + r * 0.5, y - r * 0.3, r * 0.55, r * 0.55, col, None)
    v.poly([(x - r * 1.02, y - r * 0.15), (x + r * 1.02, y - r * 0.15), (x, y + r)], col, None)


def big_like(v, tl, target):
    bump = 1 + 0.15 * max(0, math.sin(tl * 8)) * math.exp(-tl * 2)
    heart(v, 0, -30, 120 * bump, RED)
    n = int(target * WD.clip01(tl / 1.0) ** 0.6)
    v.text(0, 170, f"{n:,}", 70, WHITE, WD.FONT_XB, stroke=6, sf=INK)


def card(v, title, lines, col):
    v.rr(-340, -170, 340, 170, 26, WHITE, INK, 6)
    v.rr(-340, -170, 340, -90, 26, col, INK, 6)
    v.text(0, -130, title, 34, WHITE, WD.FONT_XB)
    for j, (txt, c) in enumerate(lines):
        v.text(0, -40 + j * 62, txt, 36, c, WD.FONT_XB)


def one_in_three(v, tl):
    for i in range(3):
        x = -200 + 200 * i
        hot = i == 1 and tl > 0.6
        v.ell(x, -60, 58, 58, (255, 220, 220) if hot else WHITE, RED if hot else INK, 7)
        v.line([(x, 0), (x, 120)], RED if hot else INK, 8)
    v.text(0, 210, "1 IN 3 TEEN GIRLS", 44, RED, WD.FONT_XB)


def filter_tag(v, on):
    v.rr(-210, -50, 210, 50, 25, (255, 255, 255) if on else (60, 60, 66), INK, 5)
    v.text(0, 2, "FILTER: ON" if on else "FILTER: OFF", 40, PINK if on else WHITE, WD.FONT_XB)


def tip(v, n, text, on):
    v.rr(-360, -56, 360, 56, 28, (255, 236, 160) if on else WHITE, INK, 5)
    v.ell(-300, 0, 38, 38, GRN if on else (210, 210, 216), INK, 4)
    v.text(-300, 2, str(n), 40, WHITE, WD.FONT_XB)
    v.text(40, 2, text, 34, INK, WD.FONT_XB)


def signoff(v):
    v.rr(-360, -80, 360, 80, 40, (255, 236, 160), INK, 7)
    v.text(0, 2, "LOWKEY EXPLAINED.", 54, INK, WD.FONT_XB)


def flash(f, t, at, col=(255, 255, 255)):
    a = 1 - (t - at) / 0.18
    if 0 <= t - at < 0.18 and f.mode == "RGBA":
        f.alpha_composite(Image.new("RGBA", f.size, (*col, int(200 * a))))


KINDS = ("bike", "car", "bed", "post", "like", "card", "three", "filter", "tip", "sign", "flash", "sticker")


def icon(f, cam, it, t, T, S):
    k = it["k"]
    if k not in KINDS:
        return E8.icon(f, cam, it, t, T, S)
    at = R(T, it.get("at", 0.0))
    until = R(T, it.get("until"))
    if t < at or (until is not None and t > until + 0.25):
        return
    tl = t - at
    if k == "flash":
        flash(f, t, at, it.get("col", (255, 255, 255)))
        return
    if k in ("bike", "car", "bed"):
        tr = S["hero"]
        p = tr.pose(t)
        dist = abs(p["x"] - tr.x0) / HS if hasattr(tr, "x0") else 0
        v = V(f, cam, p["x"], HY, 320, HS)
        if k == "bike":
            draw_bike(v, dist, accent=it.get("accent", PINK))
        elif k == "car":
            draw_car(v, dist, grey=it.get("grey", False))
        else:
            draw_bed(v)
        v.done()
        return
    u = pop(t, at, 0.3)
    x, y, s = it.get("x", 540), it.get("y", 600), it.get("s", 1.0)
    if k == "post":
        v = V(f, cam, x, y, 900, s * 0.86)
        post_frame(v, tl, it.get("user", "@living_my_best_life"), it.get("likes", 12400), it.get("grey", False))
    else:
        v = V(f, cam, x, y + 5 * math.sin(t * 2 + x), 640, s * u * 1.25, rot=it.get("rot", 0))
        if k == "like":
            big_like(v, tl, it.get("n", 98000))
        elif k == "card":
            card(v, it["title"], it["lines"], it.get("col", PUR))
        elif k == "three":
            one_in_three(v, tl)
        elif k == "filter":
            filter_tag(v, it.get("on", False))
        elif k == "tip":
            tip(v, it["n"], it["text"], t >= R(T, it.get("on", 0)))
        elif k == "sign":
            signoff(v)
        elif k == "sticker":
            w = len(it["text"]) * it.get("size", 44) * 0.36 + 50
            v.rr(-w, -50, w, 50, 22, it.get("col", PUR), INK, 5)
            v.text(0, 2, it["text"], it.get("size", 44), WHITE, WD.FONT_XB)
    v.done()


# ----------------------------------------------------------------------------- shot builder
def shot(env, music, lines, hero=(), ride=None, icons=(), extras=None, cam=None, sfx=(), shake=None, walks=(), notes=""):
    n = len(BEATS) + 1
    if isinstance(lines, str):
        lines = [lines]
    lns = [N(x[0], say=x[1]) if isinstance(x, tuple) else N(x) for x in lines]

    def build(T):
        cams = [(R(T, w), *c) for (w, *c) in (cam or [(0, 540, 900, 1.08), ("end", 540, 900, 1.16)])]
        if shake:
            cams = shake_cam(cams, R(T, shake[0]), R(T, shake[1]), amp=shake[2] if len(shake) > 2 else 7, seed=n)
        d = dict(cam=cams, sfx=[(R(T, w), nm, g) for (w, nm, g) in sfx])
        if ride:
            mode, t0, t1, x0, x1 = ride
            d["hero"] = rider(hero, mode, t0, t1, x0, x1)(T)
        elif hero:
            keys = [(R(T, w), mk(fn, **kw), "io") for (w, fn, kw) in hero]
            d["hero"] = hero_track(keys, walks=[(R(T, a), R(T, b), x0, x1) for (a, b, x0, x1) in walks])
        if extras:
            d["extras"] = E6.crowd(extras)(T)
        return d

    def over(f, cam, t, T, S):
        for it in icons:
            icon(f, cam, it, t, T, S)

    BEATS.append(Beat(f"s{n:02d}", music, env, lns, build, over=over, music=music, until=None, pad=0.1, notes=dict(action=notes)))


def lab(text, x=540, y=330, at=0.0, col=PUR, size=44):
    return dict(k="sticker", text=text, col=col, x=x, y=y, at=at, size=size)


def tag(on, at, x=540, y=330):
    return dict(k="filter", on=on, x=x, y=y, at=at, s=0.8)


PHONE = dict(k="phone_feed", head=True, dx=120, dy=60, s=0.5, speed=700)

# ============================================================================= HOOK (darkpop)
M = "darkpop"
shot("f_bed", M, ["What if I told you that everything you scroll past...", "is a *lie*?"],
     hero=[H(0, C.phone_record, mouth="O", mouth_k=0.3)], ride=("sit", 0, 0, 540, 540),
     icons=[dict(k="bed"), dict(PHONE, at=0.0), dict(k="flash", at="lie", col=(255, 60, 120))],
     sfx=[(0.0, "notif", 0.4), ("lie", "bass_drop", 0.6)], shake=("lie", ("lie", 0.4), 6),
     cam=[(0, 540, 980, 1.35), ("end", 540, 940, 1.2)], notes="2 AM, scrolling in bed. 'lie' hits")
shot("f_bed", M, ["Not fake.", "Just... *edited*."],
     hero=[H(0, C.phone_record, brow_raise=0.6)], ride=("sit", 0, 0, 540, 540),
     icons=[dict(k="bed"), tag(True, 0.0, y=420), tag(False, "edited", y=540)], sfx=[("edited", "glass", 0.4)],
     notes="FILTER ON / FILTER OFF")
shot("f_feed", M, ["Your friend's perfect morning.", "The road trip.", "The gym body.", "The always-happy couple."],
     hero=[H(0, C.confident, mouth="smile", mouth_k=1.0)], extras=[(800, "friend", C.excited, dict(facing=-0.4, mouth="smile", mouth_k=1.0))],
     icons=[dict(k="post", x=540, y=880, at=0.0, likes=24300), dict(k="like", x=540, y=520, s=0.5, at="couple", n=98200)],
     sfx=[(0.0, "shutter", 0.5), ("road", "shutter", 0.5), ("gym", "shutter", 0.5), ("couple", "notif", 0.5)],
     notes="The glossy perfect feed")
shot("f_bed", M, ["And then there's you.", "In bed. At *2 AM*.", "Wondering why your life looks so... *boring*."],
     hero=[H(0, C.phone_record), H("boring", C.sad)], ride=("sit", 0, 0, 540, 540),
     icons=[dict(k="bed"), dict(PHONE, at=0.0)], sfx=[("boring", "deflate", 0.5)],
     cam=[(0, 540, 900, 1.08), ("end", 540, 980, 1.4)], notes="Lonely glow")

# ============================================================================= PART 1 THE HIGHLIGHT REEL (summerpop -> lofi_rain)
M = "summerpop"
shot("f_feed", M, ["Here's the truth.", "Social media isn't real life.", "It's a *highlight reel*."],
     hero=[H(0, C.present)], icons=[lab("HIGHLIGHT REEL", y=360, at="highlight", col=PINK)],
     sfx=[("highlight", "sparkle", 0.6)], notes="Highlight reel")
shot("r_room", M, ["Nobody posts the traffic jam.", "The fight before the photo.", "The *forty takes* it took to look effortless."],
     hero=[H(0, C.phone_record, x=400), H("forty", C.cringe, x=400)],
     icons=[lab("TAKE 40/40", x=640, y=420, at="forty", col=GREY)],
     sfx=[("forty", "shutter", 0.5), (("forty", 0.15), "shutter", 0.4), (("forty", 0.3), "shutter", 0.4)], notes="Forty takes")
shot("f_road", M, ["Watch.", "This is the perfect *sunset* bike ride."],
     hero=[H(0, ST, mouth="smile", mouth_k=1.0, happy_eyes=1.0)], ride=("bike", 0.0, "end", 120, 960),
     icons=[dict(k="bike"), dict(k="post", x=540, y=880, at="sunset", likes=48900)],
     sfx=[(0.0, "bikebell", 0.5), ("sunset", "shutter", 0.5)], notes="He cycles across a glossy sunset road")
M = "lofi_rain"
shot("r_road", M, ["Here's what you *didn't* see."],
     hero=[H(0, ST, brow_angle=0.8)], ride=("bike", 0.0, "end", 260, 560),
     icons=[dict(k="flash", at=0.0), dict(k="bike", accent=GREY), tag(False, 0.0, y=330)],
     sfx=[(0.0, "glass", 0.5), (0.2, "rain", 0.6)], notes="Filter off: same road, grey and raining")
shot("r_road", M, ["Flat tire.", "Soaking wet.", "*Three* hours of walking back."],
     hero=[H(0, C.sad), H("three", C.hands_on_head)], walks=[(0, "end", 300, 760)],
     icons=[dict(k="mark", kind="x", x=320, y=760, at="flat", size=40)], sfx=[("flat", "deflate", 0.6), ("soaking", "rain", 0.5)],
     notes="He walks the bike home in the rain")
M = "summerpop"
shot("f_road", M, ["And that sports *car*?"],
     hero=[H(0, C.confident, mouth="smile", mouth_k=1.0)], ride=("car", 0.0, "end", 100, 820),
     icons=[dict(k="car"), dict(k="post", x=540, y=880, at=0.0, likes=91300)], sfx=[(0.0, "engine", 0.6), ("car", "shutter", 0.5)],
     notes="Convertible along the sunset road")
M = "lofi_rain"
shot("r_room", M, ["*Rented*. For one hour.", "Just for the photos."],
     hero=[H(0, C.cringe, x=420)], icons=[dict(k="flash", at=0.0), lab("RENTAL: 1 HOUR", x=600, y=420, at="rented", col=GREY), tag(False, "photos", y=560)],
     sfx=[(0.0, "glass", 0.4), ("rented", "stamp", 0.6)], notes="Behind the scenes")

# ============================================================================= PART 2 WHY IT HURTS (lofi_rain)
shot("f_bed", M, ["So why does it still *hurt*?"],
     hero=[H(0, C.phone_record), H("hurt", C.sad)], ride=("sit", 0, 0, 540, 540), icons=[dict(k="bed"), dict(PHONE, at=0.0)],
     sfx=[("hurt", "deflate", 0.4)], notes="Back in bed")
shot("f_feed", M, ["Because your brain is built to *compare*.", "Psychologists call it social comparison."],
     hero=[H(0, C.think, x=360, look=(1, -0.3))], extras=[(780, "friend", C.confident, dict(facing=-0.4, mouth="smile", mouth_k=1.0))],
     icons=[lab("SOCIAL COMPARISON", y=380, at="psychologists", col=PUR)], sfx=[("compare", "ding", 0.5)], notes="Compare")
shot("r_room", M, ["But online, you're comparing your messy *behind-the-scenes*...", "to everyone else's *best* moments."],
     hero=[H(0, C.sad, x=360)], icons=[dict(k="post", x=540, y=880, at="best", likes=67800, s=0.6)],
     sfx=[("messy", "rain", 0.4), ("best", "shutter", 0.5)], notes="Messy room vs a tiny perfect post")
shot("f_bed", M, ["In one study, the more time people spent on Facebook,", "the more they believed others were *happier* and had better lives."],
     hero=[H(0, C.phone_record)], ride=("sit", 0, 0, 540, 540),
     icons=[dict(k="bed"), dict(k="card", title="STUDY  2012", lines=[("MORE TIME ON FACEBOOK", INK), ("= 'THEY'RE HAPPIER'", RED)], col=PUR, x=540, y=520, at=0.2, s=0.85)],
     sfx=[(0.2, "page", 0.5), ("happier", "deflate", 0.4)], notes="Chou & Edge 2012")
shot("f_bed", M, ["Another found that just scrolling, not posting, left people feeling *worse*,", "mostly because of envy."],
     hero=[H(0, C.phone_record), H("worse", C.sad)], ride=("sit", 0, 0, 540, 540),
     icons=[dict(k="bed"), dict(k="card", title="STUDY  2015", lines=[("PASSIVE SCROLLING", INK), ("= ENVY = WORSE MOOD", RED)], col=PUR, x=540, y=520, at=0.2, s=0.85)],
     sfx=[(0.2, "page", 0.5), ("envy", "deflate", 0.4)], notes="Verduyn et al. 2015")

# ============================================================================= PART 3 THE DARK PART (trapdark)
M = "trapdark"
shot("f_algo", M, ["It gets *darker*."], hero=[H(0, ST, brow_angle=0.9)], icons=[dict(k="flash", at="darker", col=(120, 0, 60))],
     sfx=[("darker", "bass_drop", 0.6)], cam=[(0, 540, 800, 1.4), ("end", 540, 900, 1.08)], notes="The machine room")
shot("f_algo", M, ["Apps are designed to keep you *scrolling*."],
     hero=[H(0, C.phone_record)], icons=[dict(PHONE, at=0.0, speed=1400)], sfx=[("scrolling", "swipe", 0.6)], notes="Hooked")
shot("f_algo", M, ["The more perfect the post, the more *likes*.", "The more likes, the more people *chase* perfect."],
     hero=[H(0, C.excited, x=360), H("chase", C.hands_on_head, x=360)], icons=[dict(k="like", x=720, y=560, s=0.75, at="likes", n=250000)],
     sfx=[("likes", "notif", 0.5), ("chase", "riser", 0.4)], notes="The like counter explodes")
shot("f_algo", M, ["In a 2016 brain-scan study, when teens saw photos with lots of likes,", "the brain's *reward* center lit up."],
     hero=[H(0, C.think, x=340, look=(1, -0.3)), H("reward", C.excited, x=340)],
     icons=[dict(k="brain", x=720, y=560, s=1.0, at=0.1, mood="happy"), dict(k="like", x=720, y=860, s=0.4, at="likes", n=1200)],
     sfx=[(0.1, "page", 0.4), ("reward", "sparkle", 0.6)], notes="Sherman et al. 2016: likes light up the reward circuit")
shot("f_algo", M, ["Instagram's own internal research, leaked in 2021,", "said it made body image issues worse for *one in three* teen girls."],
     hero=[H(0, C.shocked, x=320)], icons=[dict(k="three", x=700, y=700, s=0.8, at="one")],
     sfx=[(0.0, "page", 0.4), ("one", "stamp", 0.6)], notes="WSJ 2021 leak: 1 in 3")
shot("f_feed", M, ["Filters smooth your skin.", "Angles hide reality."],
     hero=[H(0, C.confident, mouth="smile", mouth_k=1.0)], icons=[tag(True, 0.0, y=380), dict(k="post", x=540, y=880, at=0.0, likes=31200)],
     sfx=[(0.0, "sparkle", 0.5), ("angles", "shutter", 0.5)], notes="Filter ON")
shot("r_room", M, ["And we start believing that version is *normal*."],
     hero=[H(0, C.sad)], icons=[dict(k="flash", at=0.0), tag(False, 0.0, y=380)], sfx=[(0.0, "glass", 0.4), ("normal", "deflate", 0.4)],
     notes="Filter OFF: he looks at the real room")

# ============================================================================= PART 4 THE WAY OUT (indie_hope)
M = "indie_hope"
TIPS = ("IT'S A HIGHLIGHT", "UNFOLLOW", "CUT DOWN", "LIVE UNFILTERED")
shot("f_park", M, ["So what do you *do*?"], hero=[H(0, C.think, look=(0, -1))], sfx=[(0.0, "whoosh", 0.4)],
     icons=[dict(k="tip", n=i + 1, text=t, x=540, y=340 + i * 130, s=0.8, at=0.2 + 0.15 * i, on=99) for i, t in enumerate(TIPS)],
     notes="Real daylight park; four tips")
shot("f_park", M, ["First: remember every post is a *highlight*, not a whole life."],
     hero=[H(0, C.present)], icons=[dict(k="tip", n=1, text=TIPS[0], x=540, y=340, s=0.9, at=-1, on="first")], sfx=[("first", "ding", 0.5)])
shot("f_park", M, ["Second: *unfollow* accounts that make you feel small."],
     hero=[H(0, C.phone_record), H("unfollow", C.confident)], icons=[dict(k="tip", n=2, text=TIPS[1], x=540, y=340, s=0.9, at=-1, on="second"),
                                                                     dict(k="mark", kind="x", x=700, y=620, at="unfollow", size=44)],
     sfx=[("second", "ding", 0.5), ("unfollow", "click", 0.6)])
shot("f_park", M, ["Third: cut down.", "Students who limited social media to *thirty minutes* a day for three weeks felt less lonely and less depressed."],
     hero=[H(0, C.present, x=340)],
     icons=[dict(k="tip", n=3, text=TIPS[2], x=540, y=330, s=0.9, at=-1, on="third"),
            dict(k="card", title="STUDY  2018", lines=[("30 MIN A DAY, 3 WEEKS", INK), ("= LESS LONELY", GRN)], col=GRN, x=600, y=560, at="students", s=0.75)],
     sfx=[("third", "ding", 0.5), ("students", "page", 0.5), ("lonely", "chime", 0.5)], notes="Hunt et al. 2018")
shot("f_park", M, ["And fourth: go live your *unfiltered* life.", "Ride the bike.", "Even if nobody's *watching*."],
     hero=[H(0, ST, mouth="smile", mouth_k=1.0, happy_eyes=1.0)], ride=("bike", "ride", "end", 160, 900),
     icons=[dict(k="tip", n=4, text=TIPS[3], x=540, y=330, s=0.9, at=-1, on="fourth"), dict(k="bike", accent=GRN)],
     sfx=[("fourth", "ding", 0.5), ("ride", "bikebell", 0.6)], notes="He rides through the real park, happy")

# ============================================================================= ENDING (musicbox)
M = "musicbox"
shot("f_dusk", M, ["Because the most real moments...", "usually don't make it *online*."],
     hero=[H(0, ST, look=(0.6, -0.4), mouth="smile", mouth_k=0.6)], extras=[(800, "friend", C.present, dict(facing=-0.4, mouth="smile", mouth_k=0.8))],
     sfx=[(0.0, "chime", 0.4)], cam=[(0, 540, 900, 1.2), ("end", 540, 900, 1.08)], notes="Dusk with a friend, no phones")
shot("f_dusk", M, [("LOWKEY EXPLAINED.", "Lowkey explained.")],
     hero=[H(0, C.wave, k=0.6)], icons=[dict(k="sign", x=540, y=500, at=0.0, s=0.8)], sfx=[(0.0, "chime", 0.6)],
     cam=[(0, 540, 900, 1.05), ("end", 540, 900, 1.05)], notes="Sign-off")
