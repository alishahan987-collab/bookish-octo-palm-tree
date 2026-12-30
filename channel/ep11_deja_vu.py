"""
Episode 11 - Why Deja Vu Happens (It's Not a Glitch)  (~2:00)
Look: 'VHS time loop' (envs11): deep perspective sets, tape colours, PLAY/REC/REW HUD, scan lines and tracking glitches.
The stickman is ACTIVE the whole time: walks toward / away from the camera (depth + foreshortening), runs, skids,
jumps, spins, looks around, trembles, glitches into ghost copies of himself. Camera follows him.
Music: tape_eerie -> synth_drive -> synth_vr -> twist_pulse -> synth_drive -> dark_tape -> warm_resolve (all new).
Narrator Fenrir, no burned-in captions.
"""
import math
import numpy as np
from PIL import Image, ImageDraw
import character as C
import world as WD
import sound as SND
import envs11  # noqa: F401
import kit
from kit import V, pop
import ep06_spotlight as E6
import ep08_smart as E8
from engine import Beat, N

TITLE = "Why Deja Vu Happens"
HOOKS = ["You walk into a place you've never been... and you KNOW you've been here before.",
         "Deja vu isn't a glitch in the matrix. It's something stranger.",
         "Two out of three people have felt this. Nobody could explain it... until now."]
HOOK_CHOICE = "1 - instantly relatable moment, then the 'glitch or brain?' question answered by the end."
SOURCES = [
    "Brown, A. S. (2003). A review of the deja vu experience. Psychological Bulletin, 129(3), 394-413 (about two-thirds of people report it)",
    "Brown & Marsh (2010). Digging into deja vu: recent research on possible mechanisms. Psychology of Learning and Motivation 53 (split-perception / double-glance account)",
    "Cleary, Brown, Sawyer, Nomi, Ajoku & Ryals (2012). Familiarity from the configuration of objects in 3-dimensional space and its relation to deja vu: a virtual reality investigation. Consciousness and Cognition 21(2), 969-975",
    "Cleary & Claxton (2018). Deja vu: an illusion of prediction. Psychological Science 29(4), 635-644",
    "Urquhart, Sivakumaran, Macfarlane & O'Connor (2018/2021). fMRI evidence supporting the role of memory conflict in the deja vu experience. Memory 29(7) (frontal conflict-monitoring regions, presented 2016)",
    "Bartolomei et al. (2004). Cortical stimulation study of the role of rhinal cortex in deja vu and reminiscence of memories. Neurology 63(5), 858-864",
    "Moulin, Conway, Thompson, James & Jones (2005). Disordered memory awareness: recollective confabulation in two cases of persistent deja vecu. Neuropsychologia 43(9) (patient who avoided TV news: 'seen it all before')",
]
YT_TITLE = "Why Deja Vu Happens (It's Not a Glitch)"
YT_DESCRIPTION = """You walk into a place you've never been... and you KNOW you've been here before. Is it a glitch in reality, or is your brain hiding something?

Two out of three people have felt déjà vu. Science has some surprising clues:
1. The double glance: your brain can take in a moment twice, a blurry glance and then a real look, so the second one feels like a repeat.
2. Same shape, new place: in a 2012 virtual-reality study, new rooms with the SAME layout as rooms people had already seen (but couldn't recall) triggered déjà vu.
3. The future feeling is fake: in 2018, people having déjà vu felt sure they knew the next turn, but did no better than chance.
4. The fact-checker: when scientists created déjà vu in a lab and scanned brains, frontal 'conflict-checking' areas lit up, as if the brain were catching its own memory mistake.

The dark side: in some people with epilepsy, déjà vu is a warning sign before a seizure, and stimulating one spot deep in the brain can trigger it. One man had it nonstop and avoided the news because he felt he'd seen it all before.

So next time it hits, don't panic. It's your brain running a quality check... and passing.

Sources: Brown (2003); Cleary et al. (2012); Cleary & Claxton (2018); Urquhart et al. (O'Connor lab, 2018); Bartolomei et al. (2004); Moulin et al. (2005).

Lowkey Explained."""
HASHTAGS = ["#dejavu", "#psychology", "#brain", "#memory", "#science", "#glitchinthematrix", "#animation", "#lowkeyexplained"]

LEAD, GAP, TARGET = 0.08, 0.16, None
FADE_IN, FADE_OUT = 0.05, 0.8
LUFS = -14.0
CAPTIONS = False
SND.VOICES["N"] = ("am_fenrir", 1.1)
SND.MUSIC_GAIN = 0.17
SND.PREROLL = 0.06
MUSIC_DROPS = []

HX, HY, HS = 540, 1300, 2.0
INK, WHITE = kit.INK, kit.WHITE
TEAL, MAG, AMBER, CREAM, RED, GRN, GREY = (60, 190, 200), (230, 70, 160), (255, 176, 80), (246, 232, 206), (236, 56, 70), (60, 220, 150), (140, 140, 150)
BEATS = []
R = E6.R
ST = C.stand
DV = "déjà vu"
DV_SAY = "day-zhah voo"


def mk(fn, x=HX, s=HS, y=HY, **kw):
    return fn(x=x, y=y, scale=s, **kw)


def H(w, fn, **kw):
    return (w, fn, kw)


# ----------------------------------------------------------------------------- the ACTIVE rig: walk/run in depth, jump, spin, look, tremble, glitch
RUN_STRIDE = C.STRIDE * 1.5


class Actor(C.Track):
    """Keyframed poses + a list of locomotion moves. Each move: dict(kind, t0, t1, x, y, s, ...).
    Position (x, ground y, scale) is carried from move to move, so the hero can travel anywhere in the set,
    including INTO the picture (smaller scale, higher ground line) with foreshortened legs."""

    def __init__(self, keys, moves, seed=1):
        super().__init__(keys, (), seed=seed)
        self.moves = sorted(moves, key=lambda m: m["t0"])
        k0 = self.keys[0][1]
        self.start = (k0["x"], k0["y"], k0["scale"])

    def loc(self, t):
        x, y, s = self.start
        for m in self.moves:
            x1, y1, s1 = m.get("x", x), m.get("y", y), m.get("s", s)
            if t >= m["t1"]:
                x, y, s = x1, y1, s1
                continue
            if t < m["t0"]:
                break
            u = (t - m["t0"]) / max(1e-6, m["t1"] - m["t0"])
            ue = u if m["kind"] in ("walk", "run") else C.ease(u, "io")
            if m["kind"] in ("walk", "run"):            # gentle start/stop, constant middle
                a = 0.12
                ue = (u * u / (2 * a * (1 - a)) if u < a else (1 - (1 - u) ** 2 / (2 * a * (1 - a)) if u > 1 - a else (u - a / 2) / (1 - a)))
            return x + (x1 - x) * ue, y + (y1 - y) * ue, s * (s1 / s) ** ue, m, u, (x, y, s)
        return x, y, s, None, 0.0, None

    def raw(self, t):
        p = super().raw(t)
        x, y, s, m, u, st = self.loc(t)
        p["x"], p["y"], p["scale"] = x, y, s
        if m is None:
            return p
        k = m["kind"]
        x0, y0, s0 = st
        dx = m.get("x", x0) - x0
        if k in ("walk", "run"):
            run = k == "run"
            depth = abs(math.log(max(1e-3, s / s0)))
            dist = abs(x - x0) / s + depth * 260
            stride = RUN_STRIDE if run else C.STRIDE
            ph = 2 * math.pi * dist / stride + m.get("ph", 0.0)
            sg = 1 if dx > 0 else -1
            if abs(dx) < 40:
                sg = m.get("f", 1)
            side = min(1.0, abs(dx) / max(1.0, abs(dx) + depth * 900 * s0)) if abs(dx) >= 40 else 0.0
            fs = sg * (0.45 + 0.55 * side)                      # foreshortened swing when walking in depth
            legs, arms = C.walk_cycle(ph, fs)
            if run:
                legs = tuple((a * 1.45, a * 1.45 + (b - a) * 1.5) for a, b in legs)
                arms = tuple((a * 1.6, a * 1.6 + 70 * sg) for a, b in arms)
                p["lean"] = 11 * sg * (0.4 + 0.6 * side)
                p["yoff"] = 10 * abs(math.sin(ph))
            else:
                p["lean"] = 3 * sg
                p["yoff"] = 3 * abs(math.cos(ph))
            p["legs"] = legs
            if not m.get("keep_arms"):
                p["arms"] = arms
            p["facing"] = m.get("face", 0.75 * sg if side > 0.3 else 0.35 * sg)
            p["walking"] = True
            p["_ph"] = ph
        elif k == "jump":
            h = m.get("h", 120)
            sg = 1 if dx >= 0 else -1
            if u < 0.18:                                     # anticipation crouch
                c = math.sin(u / 0.18 * math.pi / 2)
                p["yoff"] = -14 * c
                p["legs"] = ((-14 - 10 * c, 22 * c), (14 + 10 * c, -22 * c))
            elif u < 0.84:
                v = (u - 0.18) / 0.66
                p["yoff"] = h * 4 * v * (1 - v)
                p["legs"] = ((-38, 18), (38, -18))
                p["arms"] = ((-140, -165), (140, 165))
                p["mouth"], p["mouth_k"] = "smile", 1.0
                p["lean"] = 6 * sg * (1 - 2 * v)
            else:                                            # landing squash
                c = math.sin((u - 0.84) / 0.16 * math.pi)
                p["yoff"] = -12 * c
                p["legs"] = ((-14 - 8 * c, 18 * c), (14 + 8 * c, -18 * c))
        elif k == "spin":
            p["facing"] = 0.85 * math.cos(2 * math.pi * m.get("n", 1) * u + (math.pi if m.get("from_left") else 0))
            p["arms"] = ((-70, -100), (70, 100))
            p["yoff"] = 8 * math.sin(math.pi * u)
        elif k == "look":                                    # look around the room, body turning with the head
            a = math.sin(2 * math.pi * m.get("n", 1.5) * u)
            p["look"] = (a, -0.2)
            p["facing"] = 0.5 * a
            p["tilt"] += 7 * a
        elif k == "tremble":
            p["x"] += 3.0 * math.sin(t * 70)
            p["yoff"] += 1.5 * math.sin(t * 53)
        elif k == "hop":
            p["yoff"] = m.get("h", 26) * abs(math.sin(math.pi * m.get("n", 3) * u))
        elif k == "glitch":
            rnd = np.random.default_rng(int(t * 60) + 7)
            if rnd.random() < 0.55:
                p["x"] += rnd.uniform(-38, 38)
                p["alpha"] = rnd.uniform(0.35, 1.0)
        elif k == "skid":                                    # sliding stop after a run, leaning back
            p["lean"] = -14 * (1 if dx > 0 else -1) * math.sin(math.pi * u)
            p["legs"] = ((-30 * (1 if dx > 0 else -1), -20), (10, 4))
        return p

    def steps(self):
        """Footstep / landing sound times derived from the actual leg cycle."""
        out = []
        for m in self.moves:
            if m["kind"] in ("walk", "run"):
                last = None
                for tt in np.arange(m["t0"], m["t1"], 1 / 120):
                    ph = self.raw(tt).get("_ph")
                    if ph is None:
                        continue
                    n = int(ph // math.pi)
                    if last is not None and n != last:
                        out.append((tt, "step", 0.75 if m["kind"] == "run" else 0.6))
                    last = n
            elif m["kind"] == "jump":
                out.append((m["t0"] + 0.84 * (m["t1"] - m["t0"]), "land", 0.6))
        return out


class Ghost:
    """A see-through time-shifted copy of the hero (the deja vu 'double')."""
    extra = False

    def __init__(self, base, delay=0.6, dx=0.0, alpha=0.35, at=0.0, until=1e9):
        self.base, self.delay, self.dx, self.alpha, self.at, self.until = base, delay, dx, alpha, at, until
        self.walks = []

    def pose(self, t):
        p = self.base.pose(max(0.0, t - self.delay))
        p["x"] += self.dx
        on = WD.clip01((t - self.at) / 0.25) * (1 - WD.clip01((t - self.until) / 0.25))
        p["alpha"] = self.alpha * on
        p["mouth"], p["mouth_k"] = None, 0.0
        return p

    def raw(self, t):
        return self.pose(t)


# ----------------------------------------------------------------------------- VHS overlay (screen space)
_SCAN = {}


def scanlines(size):
    if size not in _SCAN:
        img = Image.new("RGBA", size, (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        for y in range(0, size[1], 4):
            d.line([(0, y), (size[0], y)], fill=(0, 0, 0, 26), width=1)
        _SCAN[size] = img
    return _SCAN[size]


def tracking(f, t, seed, amt=1.0):
    """Horizontal tear bands + a tinted noise strip (VHS tracking error)."""
    rng = np.random.default_rng(seed + int(t * 30))
    W_, H_ = f.size
    for _ in range(int(3 + 4 * amt)):
        y = int(rng.uniform(0, H_ - 60))
        h = int(rng.uniform(8, 60))
        sh = int(rng.uniform(-40, 40) * amt)
        band = f.crop((0, y, W_, y + h))
        f.paste(band, (sh, y))
    y = int(rng.uniform(0, H_ - 30))
    f.alpha_composite(Image.new("RGBA", (W_, int(rng.uniform(6, 22))), (255, 80, 200, int(70 * amt))), (0, y))


def hud(f, t, g, mode):
    W_, H_ = f.size
    land = W_ > H_
    sc = 0.8 if land else 1.0
    d = ImageDraw.Draw(f)
    fnt = WD.font(WD.FONT_XB, int(44 * sc))
    x0, y0 = int(48 * sc), int(70 * sc) if not land else 40
    col = (255, 255, 255, 220)
    if mode == "REC":
        if int(t * 2) % 2 == 0:
            d.ellipse([x0, y0 + 6, x0 + 34 * sc, y0 + 6 + 34 * sc], fill=(255, 40, 60, 230))
        d.text((x0 + 50 * sc, y0), "REC", font=fnt, fill=col, stroke_width=3, stroke_fill=(0, 0, 0, 160))
    elif mode == "REW":
        for k in range(2):
            xx = x0 + k * 30 * sc
            d.polygon([(xx + 30 * sc, y0 + 4), (xx + 30 * sc, y0 + 46 * sc), (xx, y0 + 25 * sc)], fill=col)
        d.text((x0 + 80 * sc, y0), "REWIND", font=fnt, fill=col, stroke_width=3, stroke_fill=(0, 0, 0, 160))
    elif mode == "PAUSE":
        d.rectangle([x0, y0 + 4, x0 + 12 * sc, y0 + 46 * sc], fill=col)
        d.rectangle([x0 + 22 * sc, y0 + 4, x0 + 34 * sc, y0 + 46 * sc], fill=col)
        d.text((x0 + 56 * sc, y0), "PAUSE", font=fnt, fill=col, stroke_width=3, stroke_fill=(0, 0, 0, 160))
    else:
        d.polygon([(x0, y0 + 4), (x0, y0 + 46 * sc), (x0 + 36 * sc, y0 + 25 * sc)], fill=col)
        d.text((x0 + 52 * sc, y0), "PLAY", font=fnt, fill=col, stroke_width=3, stroke_fill=(0, 0, 0, 160))
    s = int(g)
    tc = f"SP {s // 3600:01d}:{(s // 60) % 60:02d}:{s % 60:02d}"
    d.text((W_ - x0, y0), tc, font=fnt, fill=col, anchor="ra", stroke_width=3, stroke_fill=(0, 0, 0, 160))
    if not land:
        d.text((x0, H_ - 120), "DEC. 20  1999", font=WD.font(WD.FONT_XB, 38), fill=(255, 255, 255, 170), stroke_width=3, stroke_fill=(0, 0, 0, 120))


# ----------------------------------------------------------------------------- props (vector, local units)
def cassette(v, title, sub, col):
    v.rr(-380, -130, 380, 130, 22, (30, 30, 36), INK, 6)
    v.rr(-340, -110, 340, 30, 12, CREAM, None)
    v.rr(-340, -110, 340, -60, 12, col, None)
    v.text(0, -84, title, 40, WHITE)
    v.text(0, -14, sub, 40, INK)
    for cx in (-150, 150):
        v.ell(cx, 82, 40, 40, (60, 60, 68), INK, 4)
        v.ell(cx, 82, 14, 14, (200, 200, 210), None)


def sticker(v, text, col, size=46, fg=WHITE):
    w = WD.font(WD.FONT_XB, 100).getlength(text) / 100 * size / 2 + 40
    v.rr(-w, -size * 0.95, w, size * 0.95, size * 0.45, col, INK, 5)
    v.text(0, 2, text, size, fg)


def people(v, tl):
    for i in range(3):
        x = -220 + 220 * i
        hot = i < 2 and tl > 0.3 + 0.25 * i
        c = MAG if hot else (200, 200, 210)
        v.ell(x, -90, 52, 52, WHITE if not hot else (255, 220, 240), c, 8)
        v.line([(x, -38), (x, 80)], c, 10)
        v.line([(x - 50, 10), (x, -10), (x + 50, 10)], c, 9)
        v.line([(x - 40, 160), (x, 80), (x + 40, 160)], c, 9)
    v.text(0, 250, "2 OUT OF 3 PEOPLE", 56, WHITE, stroke=6, sf=INK)


def word_card(v, tl):
    v.rr(-420, -170, 420, 170, 30, (20, 18, 36), MAG, 8)
    v.text(0, -60, "DÉJÀ VU", 110, WHITE, stroke=0)
    v.text(0, 80, "= \"ALREADY SEEN\"", 52, AMBER)


def snapshot(v, blurry, tl):
    v.rr(-170, -150, 170, 170, 10, WHITE, INK, 5)
    reps = ((-9, 0.35), (9, 0.35), (0, 0.5)) if blurry else ((0, 1.0),)
    for (o, a) in reps:
        c = (lambda col: tuple(int(255 - (255 - q) * a) for q in col))
        v.rr(-150 + o, -130, 150 + o, 110, 6, c((232, 206, 176)), None)
        v.rr(-130 + o, -110, -50 + o, -20, 4, c((255, 190, 140)), None)
        v.rr(-10 + o, 20, 130 + o, 80, 12, c((200, 80, 100)), None)
        v.ell(100 + o, -80, 22, 22, c(CREAM), c((90, 60, 50)), 3)
    v.text(0, 140, "BLURRY COPY" if blurry else "REAL LOOK", 30, INK)


def layout(v, tl):
    for j, (a, b) in enumerate((((200, 80, 100), (255, 190, 140)), ((70, 120, 90), (40, 60, 120)))):
        ox = -210 + 420 * j
        v.rr(ox - 180, -160, ox + 180, 160, 12, (246, 240, 230) if j == 0 else (220, 236, 238), INK, 5)
        v.rr(ox - 150, -130, ox - 60, -40, 6, b, None)
        v.rr(ox - 10, 40, ox + 150, 110, 10, a, None)
        v.ell(ox + 110, -90, 24, 24, CREAM, INK, 3)
        v.rr(ox - 150, 60, ox - 100, 120, 6, (110, 80, 60) if j == 0 else (190, 110, 70), None)
    if tl > 1.0:                                           # the matching outline jumps from one room onto the other
        u = WD.smooth((tl - 1.0) / 0.6)
        ox = -210 + 420 * u
        for (x0, y0, x1, y1) in ((-150, -130, -60, -40), (-10, 40, 150, 110), (-150, 60, -100, 120)):
            v.rr(ox + x0 - 6, y0 - 6, ox + x1 + 6, y1 + 6, 8, None, AMBER, 6)
        v.ell(ox + 110, -90, 30, 30, None, AMBER, 6)
    v.text(0, 220, "SAME SHAPE", 54, AMBER, stroke=6, sf=INK)


def arrows(v, tl, chance=False):
    for s in (-1, 1):
        hot = (s < 0 and 0.2 < tl % 1.2 < 0.8) or chance
        c = GRN if hot else (40, 90, 70)
        v.poly([(s * 60, -50), (s * 200, -50), (s * 200, -100), (s * 300, 0), (s * 200, 100), (s * 200, 50), (s * 60, 50)], c, INK, 5)
        if chance:
            v.text(s * 160, 160, "50%", 64, WHITE, stroke=6, sf=INK)
    v.text(0, 2, "?", 90, WHITE, stroke=6, sf=INK)


def meters(v, tl):
    for j, (lab, val, col) in enumerate((("FEELING: \"I KNOW!\"", 0.95, MAG), ("ACTUAL ACCURACY", 0.5, GREY))):
        y = -70 + 150 * j
        v.text(-360, y - 50, lab, 36, WHITE, anchor="lm", stroke=5, sf=INK)
        v.rr(-360, y - 22, 360, y + 22, 22, (40, 40, 50), INK, 4)
        w = 720 * val * WD.smooth(WD.clip01((tl - 0.3 * j) / 0.8))
        v.rr(-360, y - 22, -360 + max(44, w), y + 22, 22, col, None)
    v.text(0, 210, "= CHANCE", 60, AMBER, stroke=6, sf=INK)


def brain_scan(v, tl, lit):
    v.rr(-180, -140, 180, 140, 10, (8, 12, 24), None)
    v.ell(0, 0, 140, 100, (120, 120, 150), (190, 190, 220), 4)
    for k in range(5):
        v.ell(-60 + 30 * k, -10 + 18 * math.sin(k), 30, 50, None, (160, 160, 190), 3, 200, 340)
    mem = (60, 60, 90)
    v.ell(30, 40, 34, 22, mem, None)                       # memory (temporal / hippocampal) region: dim
    if lit:
        g = 0.6 + 0.4 * math.sin(tl * 8)
        v.ell(-80, -30, 60 * (0.9 + 0.1 * g), 50 * (0.9 + 0.1 * g), (255, int(170 + 60 * g), 60), None)
        v.ell(-80, -30, 36, 30, (255, 250, 200), None)
    v.text(30, 92, "MEMORY", 22, (170, 170, 200))
    if lit:
        v.text(-80, -108, "FACT-CHECKER", 24, AMBER)


def alarm(v, tl):
    on = int(tl * 4) % 2 == 0
    v.ell(0, -150, 70, 70, RED if on else (120, 30, 40), INK, 6)
    v.rr(-90, -90, 90, -60, 8, (60, 60, 70), INK, 5)
    if on:
        for a in (-50, -20, 20, 50):
            v.line([(math.sin(math.radians(a)) * 100, -150 - math.cos(math.radians(a)) * 100),
                    (math.sin(math.radians(a)) * 140, -150 - math.cos(math.radians(a)) * 140)], RED, 8)
    v.rr(-360, -20, 360, 160, 24, WHITE, INK, 6)
    v.text(0, 30, "FEELS FAMILIAR...", 46, INK)
    v.text(0, 105, "BUT IT CAN'T BE!", 46, RED)


def warning(v, tl):
    v.poly([(0, -170), (190, 150), (-190, 150)], AMBER, INK, 10)
    v.text(0, 40, "!", 190, INK)
    v.text(0, 250, "WARNING SIGN", 52, WHITE, stroke=6, sf=INK)


def bolt(v, tl):
    if int(tl * 20) % 3 == 2:
        return
    v.poly([(-30, -160), (40, -160), (0, -40), (60, -40), (-40, 140), (-10, 10), (-60, 10)], (255, 240, 90), INK, 5)


def tv_screen(v, tl, phase):
    v.rr(-100, -110, 100, 110, 30, (20, 22, 26), None)
    if phase == "static":
        rng = np.random.default_rng(int(tl * 30))
        for _ in range(140):
            x, y = rng.uniform(-90, 90), rng.uniform(-100, 100)
            g = int(rng.uniform(80, 255))
            v.rr(x, y, x + 8, y + 4, 0, (g, g, g), None)
    else:
        v.rr(-90, -100, 90, 100, 26, (40, 80, 160), None)
        v.rr(-90, 50, 90, 100, 0, (220, 40, 50), None)
        v.text(0, 75, "NEWS", 30, WHITE)
        v.ell(0, -20, 34, 34, (240, 220, 200), None)
        v.rr(-50, 14, 50, 50, 14, (60, 60, 80), None)
        if phase == "seen":
            v.rr(-110, -40, 110, 30, 8, None, RED, 7)
            v.text(0, -5, "SEEN IT", 40, RED)


def stamp(v, text, col):
    v.rr(-330, -80, 330, 80, 14, None, col, 12)
    v.text(0, 4, text, 80, col)


def bubble(v, text):
    w = WD.font(WD.FONT_XB, 100).getlength(text) / 100 * 22 + 50
    v.rr(-w, -60, w, 60, 50, WHITE, INK, 5)
    v.poly([(-40, 54), (0, 54), (-60, 110)], WHITE, INK, 0)
    v.line([(-40, 58), (-60, 110), (0, 58)], INK, 5)
    v.text(0, 2, text, 44, INK, fnt=WD.FONT_HAND)


def signoff(v):
    v.rr(-380, -84, 380, 84, 20, (20, 18, 36), MAG, 8)
    v.text(0, 2, "LOWKEY EXPLAINED.", 56, WHITE)


def flash(f, t, at, col=(255, 255, 255)):
    a = 1 - (t - at) / 0.18
    if 0 <= t - at < 0.18:
        f.alpha_composite(Image.new("RGBA", f.size, (*col, int(200 * a))))


HALF = dict(people=160, cassette=135, sticker=50, word=175, alarm=225, warning=175, stamp=85, sign=90, layout=165,
            arrows=105, snap=155, q=115, meters=125, bubble=65, bolt=165)


def icon(f, cam, it, t, T, S):
    k = it["k"]
    at = R(T, it.get("at", 0.0))
    until = R(T, it.get("until"))
    if t < at or (until is not None and t > until + 0.2):
        return
    tl = t - at
    if k == "flash":
        flash(f, t, at, it.get("col", (255, 255, 255)))
        return
    if k == "track":
        if tl < it.get("d", 0.25):
            tracking(f, t, 3, it.get("amt", 1.0))
        return
    if k in ("brain", "mark"):
        return E8.icon(f, cam, it, t, T, S)
    x, y, s = it.get("x", 540), it.get("y", 560), it.get("s", 1.0)
    if WD.LANDSCAPE and k in HALF:                           # keep top icons inside the 16:9 frame
        top = cam.cy - WD.OUT_H / 2 / cam.z
        y = max(y, top + 70 / cam.z + HALF[k] * s)
    u = pop(t, at, 0.3)
    fade = 1 - WD.clip01((t - until) / 0.2) if until is not None else 1.0
    if k in ("tv",):                                         # fixed to the set, no pop
        v = V(f, cam, x, y, 200, s)
        tv_screen(v, tl, it.get("phase", "news") if t < R(T, it.get("seen_at", 1e9)) else "seen")
        v.done()
        return
    if k == "scan":
        v = V(f, cam, x, y, 260, s)
        brain_scan(v, tl, t >= R(T, it.get("lit", 1e9)))
        v.done()
        return
    v = V(f, cam, x, y + 5 * math.sin(t * 2 + x), 640, s * u, rot=it.get("rot", 0), alpha=fade)
    if k == "cassette":
        cassette(v, it["title"], it["sub"], it.get("col", MAG))
    elif k == "sticker":
        sticker(v, it["text"], it.get("col", MAG), it.get("size", 46), it.get("fg", WHITE))
        if it.get("strike") is not None and t >= R(T, it["strike"]):
            w = WD.smooth((t - R(T, it["strike"])) / 0.25)
            v.line([(-260, 0), (-260 + 520 * w, 0)], RED, 12)
    elif k == "people":
        people(v, tl)
    elif k == "word":
        word_card(v, tl)
    elif k == "snap":
        snapshot(v, it.get("blurry", False), tl)
    elif k == "layout":
        layout(v, tl)
    elif k == "arrows":
        arrows(v, tl, t >= R(T, it.get("chance", 1e9)))
    elif k == "meters":
        meters(v, tl)
    elif k == "alarm":
        alarm(v, tl)
    elif k == "warning":
        warning(v, tl)
    elif k == "bolt":
        bolt(v, tl)
    elif k == "stamp":
        stamp(v, it["text"], it.get("col", RED))
    elif k == "bubble":
        bubble(v, it["text"])
    elif k == "q":
        v.text(0, 0, "?", 220, AMBER, stroke=10, sf=INK)
    elif k == "sign":
        signoff(v)
    v.done()


# ----------------------------------------------------------------------------- shot builder
def follow_cam(actor, dur, z=1.12, lag=0.35, dy=0.0, zin=0.35, x_bias=0.6):
    """Camera that follows the hero (smoothed), zooming in a little as he walks into the distance."""
    keys, cx = [], None
    for tt in np.arange(0, dur + 0.1, 0.1):
        x, y, s, *_ = actor.loc(tt)
        tx = 540 + (x - 540) * x_bias
        cx = tx if cx is None else cx + (tx - cx) * min(1.0, 0.1 / lag)
        zz = z * (HS / s) ** zin
        keys.append((float(tt), cx, y - 200 * s + dy, zz))
    return keys


def shot(env, music, lines, hero=(), moves=(), icons=(), cam=None, sfx=(), mode="PLAY", ghosts=(), glitch_at=(), notes="", follow=None):
    n = len(BEATS) + 1
    if isinstance(lines, str):
        lines = [lines]
    lns = []
    for x in lines:
        if isinstance(x, tuple):
            lns.append(N(x[0], say=x[1]))
        else:
            lns.append(N(x, say=x.replace("*", "").replace("déjà vu", DV_SAY)) if "déjà vu" in x else N(x))

    def build(T):
        keys = [(R(T, w), mk(fn, **kw), "io") for (w, fn, kw) in (hero or [H(0, ST)])]
        mv = []
        for (kind, a, b, kw) in moves:
            d = dict(kw)
            d.update(kind=kind, t0=R(T, a), t1=R(T, b))
            mv.append(d)
        actor = Actor(keys, mv, seed=n)
        if follow:
            cams = follow_cam(actor, T.dur, **follow)
        else:
            cams = [(R(T, w), *c) for (w, *c) in (cam or [(0, 540, 900, 1.08), ("end", 540, 900, 1.16)])]
        sf = [(R(T, w), nm, g) for (w, nm, g) in sfx] + actor.steps()
        actors = [("extra", Ghost(actor, **{**g, "at": R(T, g.get("at", 0.0)), "until": R(T, g.get("until", 1e9)) if g.get("until") is not None else 1e9}))
                  for g in ghosts] + [("hero", actor)]
        return dict(cam=cams, sfx=sf, hero=actor, actors=actors)

    gl = list(glitch_at)

    def over(f, cam, t, T, S):
        for it in icons:
            icon(f, cam, it, t, T, S)
        if t < 0.12 or any(0 <= t - R(T, g) < 0.22 for g in gl):
            tracking(f, t, n, 0.9)
        f.alpha_composite(scanlines(f.size))
        hud(f, t, T.b.start + t, mode(t, T) if callable(mode) else mode)

    BEATS.append(Beat(f"s{n:02d}", music, env, lns, build, over=over, music=music, until=None, pad=0.1, notes=dict(action=notes)))


def lab(text, y=330, at=0.0, col=MAG, x=540, size=46, **kw):
    return dict(k="sticker", text=text, col=col, x=x, y=y, at=at, size=size, **kw)


def walk(a, b, **kw):
    return ("walk", a, b, kw)


def run(a, b, **kw):
    return ("run", a, b, kw)


def mv(kind, a, b, **kw):
    return (kind, a, b, kw)


FAR = dict(y=1050, s=0.95)                                   # a spot deep in the set
MID = dict(y=1170, s=1.45)

# ============================================================================= HOOK (tape_eerie)
M = "tape_eerie"
shot("v_hall", M, ["You walk into a place you've never been..."],
     hero=[H(0, ST, y=1040, s=0.9, look=(0, -0.3))], moves=[walk(0.0, "end", x=540, y=1300, s=2.0, f=1)],
     sfx=[(0.0, "vhs", 0.7)], cam=[(0, 540, 860, 1.05), ("end", 540, 900, 1.15)], mode="PLAY",
     notes="He walks toward us down the endless corridor of identical doors")
shot("v_hall", M, ["and you *know* you've been here before."],
     hero=[H(0, ST), H("know", C.shocked)], moves=[mv("look", 0.0, "know", n=1.0), mv("hop", ("know", 0.0), ("know", 0.35), h=30, n=1)],
     ghosts=[dict(delay=0.0, dx=-160, alpha=0.3, at="before"), dict(delay=0.0, dx=160, alpha=0.3, at="before")],
     glitch_at=["know", "before"], sfx=[("know", "glitch", 0.6), ("before", "static", 0.4)],
     cam=[(0, 540, 900, 1.15), ("end", 540, 860, 1.4)], notes="Looks around, freezes; two ghost copies flicker beside him")
shot("v_room", M, ["Same light.", "Same words.", "Same *moment*."],
     hero=[H(0, ST, x=-60)], moves=[walk(0.0, ("same", 0.9), x=400), mv("spin", ("same", 1.0), ("moment", 0.0), x=400, n=1), walk(("moment", 0.0), "end", x=700)],
     ghosts=[dict(delay=0.5, alpha=0.25, at=("same", 1.0)), dict(delay=1.0, alpha=0.15, at=("same", 1.0))],
     glitch_at=["same", ("same", 1.2), "moment"], sfx=[("same", "glitch", 0.4), ("words", "glitch", 0.4), ("moment", "static", 0.5)],
     follow=dict(z=1.1), mode="REC", notes="He crosses the room with a trail of time-delayed copies; spins on 'same words'")
shot("v_room", M, ["Is it a glitch in reality...", "or is your brain *hiding* something?"],
     hero=[H(0, ST, x=700), H("glitch", C.confused, x=700), H("brain", C.point_self, x=640)],
     moves=[mv("glitch", "glitch", ("glitch", 1.0)), run(("reality", 0.2), ("brain", -0.1), x=540, y=1240, s=1.8), mv("skid", ("brain", -0.1), ("brain", 0.25))],
     icons=[dict(k="q", x=760, y=520, at="hiding", s=0.9)], glitch_at=["glitch"],
     sfx=[("glitch", "glitch", 0.6), ("hiding", "riser", 0.4)], follow=dict(z=1.15), notes="He glitches, then runs to the centre and points at his head")

# ============================================================================= MYSTERY (tape_eerie)
shot("v_grid", M, ["Two out of three people have felt this."],
     hero=[H(0, ST, x=120), H("people", C.excited, x=330)], moves=[mv("jump", 0.0, 0.9, x=330, h=150)],
     icons=[dict(k="people", x=700, y=420, at="two", s=0.7)], sfx=[],
     cam=[(0, 540, 900, 1.1), ("end", 540, 900, 1.16)], notes="He leaps into the synthwave grid; 2 of 3 people light up")
shot("v_grid", M, [f"It's called *{DV}*,", "French for \"already seen\"."],
     hero=[H(0, C.present, x=330), H("french", C.point_right, x=300, y=1150, s=1.4)],
     moves=[walk(("called", 0.2), ("french", 0.0), x=300, y=1150, s=1.4)],
     icons=[dict(k="word", x=600, y=560, at="called", s=0.75)], sfx=[("called", "sparkle", 0.5)],
     cam=[(0, 540, 900, 1.1), ("end", 520, 860, 1.2)], notes="Title card; he walks back into the grid and points at it")
shot("v_hall", M, ["For centuries, people blamed past lives...", "or seeing the *future*."],
     hero=[H(0, C.think, x=-60)], moves=[walk(0.0, "end", x=1100)],
     icons=[lab("PAST LIVES?", y=420, at="past", col=(130, 70, 200)), lab("SEEING THE FUTURE?", y=560, at="future", col=(70, 120, 220))],
     sfx=[("past", "pop", 0.5), ("future", "pop", 0.5)], follow=dict(z=1.1, x_bias=0.45), notes="He strolls past the doors while the old theories pop up")
shot("v_hall", M, ["Science found something *stranger*."],
     hero=[H(0, C.confident, x=540, y=1150, s=1.4), H("stranger", C.shocked, x=540, y=1300, s=2.0)],
     moves=[run(0.0, ("stranger", -0.05), x=540, y=1300, s=2.0, f=1)],
     icons=[dict(k="flash", at="stranger", col=(255, 120, 220))], sfx=[("stranger", "vhs", 0.6), ("stranger", "impact", 0.4)],
     glitch_at=["stranger"], cam=[(0, 540, 860, 1.1), ("end", 540, 860, 1.35)], notes="He runs straight at the camera")

# ============================================================================= CLUE ONE (synth_drive)
M = "synth_drive"
shot("v_room", M, ["Clue one:", "your brain can see the same moment *twice*."],
     hero=[H(0, ST, x=1180), H("twice", C.excited, x=540)], moves=[run(0.0, ("brain", 0.0), x=560), mv("skid", ("brain", 0.0), ("brain", 0.35), x=540)],
     icons=[dict(k="cassette", title="CLUE 1", sub="THE DOUBLE GLANCE", x=540, y=430, at=0.0, s=0.8)],
     ghosts=[dict(delay=0.0, dx=150, alpha=0.4, at="twice")], glitch_at=["twice"],
     sfx=[(("your", -0.05), "rewind", 0.25), ("twice", "glitch", 0.5)], follow=dict(z=1.1, x_bias=0.5), mode="REC",
     notes="He sprints in from the right and skids; on 'twice' a second copy of him appears")
shot("v_room", M, ["Glance at a room while you're distracted,", "and your brain saves a *blurry* copy."],
     hero=[H(0, C.phone_record, x=-40, look=(0.6, 0.4))], moves=[walk(0.0, ("blurry", 0.2), x=460, keep_arms=True)],
     icons=[dict(k="snap", blurry=True, x=740, y=500, at="blurry", s=1.0)],
     sfx=[("blurry", "shutter", 0.5)], follow=dict(z=1.1, x_bias=0.5), notes="He walks in staring at his phone; the room is only half-seen")
shot("v_room", M, ["A second later you *really* look,", "and that copy whispers:", "\"Seen this before.\""],
     hero=[H(0, C.phone_record, x=460), H("really", ST, x=460, look=(0, -0.2)), H("seen", C.shocked, x=460)],
     moves=[mv("look", ("really", 0.1), ("copy", 0.0), n=1.0), mv("hop", "seen", ("seen", 0.4), h=24, n=1)],
     icons=[dict(k="snap", blurry=True, x=780, y=400, at=-1, s=0.75), dict(k="snap", x=780, y=720, at="really", s=0.75),
            dict(k="bubble", text="seen this before...", x=420, y=470, at="seen", s=0.85)],
     ghosts=[dict(delay=0.0, dx=-140, alpha=0.3, at="whispers")], glitch_at=["seen"],
     sfx=[("really", "click", 0.5), ("seen", "glitch", 0.5)], follow=dict(z=1.15, x_bias=0.4),
     notes="He looks up for real; the blurry copy 'whispers'")

# ============================================================================= CLUE TWO (synth_vr)
M = "synth_vr"
shot("v_vr", M, ["Clue two:", "in 2012, psychologist Anne Cleary showed people *virtual* rooms."],
     hero=[H(0, ST)], moves=[walk(("two", 0.3), "end", x=540, **FAR, f=1)],
     icons=[dict(k="cassette", title="CLUE 2", sub="SAME SHAPE, NEW PLACE", x=540, y=430, at=0.0, s=0.8, until=("in", 0.6)),
            lab("VR STUDY  2012", y=430, at="psychologist", col=(30, 150, 110))],
     sfx=[(("in", -0.05), "rewind", 0.25), ("virtual", "blip", 0.5)], cam=[(0, 540, 900, 1.1), ("end", 540, 860, 1.25)],
     notes="He walks away from us, deep into the wireframe VR corridor")
shot("v_room", M, ["Later, she showed *new* rooms", "with the *same* layout."],
     hero=[H(0, ST, x=-40)], moves=[walk(0.0, ("same", 0.0), x=420, y=1200, s=1.6), mv("look", ("same", 0.0), "end", n=1.0)],
     sfx=[(0.0, "vhs", 0.4)], follow=dict(z=1.1, x_bias=0.5), notes="Room A")
shot("v_room2", M, ["Different furniture,", "same *shape*."],
     hero=[H(0, ST, x=-40)], moves=[walk(0.0, ("shape", 0.0), x=420, y=1200, s=1.6)],
     icons=[dict(k="layout", x=540, y=480, at="different", s=0.7)], glitch_at=[0.0],
     sfx=[("shape", "ding", 0.5)], follow=dict(z=1.1, x_bias=0.5), notes="Room B: same layout, new furniture; he walks the SAME path")
shot("v_room2", M, [f"Those rooms triggered *{DV}*."],
     hero=[H(0, ST, x=420, y=1200, s=1.6), H("triggered", C.shocked, x=420, y=1200, s=1.6)],
     moves=[mv("tremble", "triggered", "end")], ghosts=[dict(delay=0.0, dx=-130, alpha=0.3, at="triggered"), dict(delay=0.0, dx=130, alpha=0.3, at="triggered")],
     icons=[dict(k="flash", at="triggered", col=(255, 120, 220))], glitch_at=["triggered"], sfx=[("triggered", "static", 0.5)],
     cam=[(0, 500, 920, 1.2), ("end", 480, 880, 1.45)], notes="Deja vu hits: ghosts + tremble")
shot("v_room2", M, ["Your brain remembered the *shape*...", "but forgot *where* it saw it."],
     hero=[H(0, C.think, x=420, y=1200, s=1.6), H("forgot", C.confused, x=420, y=1200, s=1.6)],
     moves=[mv("look", ("forgot", 0.0), "end", n=1.5)],
     icons=[lab("SHAPE: REMEMBERED", y=330, at="shape", col=(30, 150, 110)), lab("PLACE: FORGOTTEN", y=450, at="forgot", col=RED)],
     sfx=[("shape", "ding", 0.4), ("forgot", "deflate", 0.4)], cam=[(0, 480, 880, 1.3), ("end", 480, 900, 1.2)],
     notes="He scratches his head and looks around")

# ============================================================================= TWIST (twist_pulse)
M = "twist_pulse"
shot("v_vr", M, ["And that feeling that you know what happens *next*?"],
     hero=[H(0, ST, x=540)], moves=[walk(0.0, ("next", 0.0), x=540, **MID, f=1)],
     sfx=[("next", "riser", 0.5)], cam=[(0, 540, 900, 1.1), ("end", 540, 870, 1.4)], notes="He walks toward the T-junction")
shot("v_vr", M, ["She tested that too.", "People felt *sure* they could predict the next turn."],
     hero=[H(0, ST, **MID), H("sure", C.point_left, **MID, mouth="smile", mouth_k=1.0)],
     moves=[mv("hop", ("sure", 0.0), ("sure", 0.7), h=30, n=2)],
     icons=[dict(k="arrows", x=540, y=540, at="tested", s=0.8)], sfx=[("tested", "blip", 0.5), ("sure", "ding", 0.5)],
     cam=[(0, 540, 880, 1.4), ("end", 540, 860, 1.5)], notes="Left or right? He's SURE it's left")
shot("v_vr", M, ["Their guesses?", "No better than *chance*."],
     hero=[H(0, C.point_left, **MID), H("chance", C.confused, **MID)],
     icons=[dict(k="arrows", x=540, y=540, at=-1, s=0.8, chance="chance"), dict(k="meters", x=540, y=1330, at="their", s=0.8)],
     sfx=[("chance", "deflate", 0.5)], cam=[(0, 540, 900, 1.35), ("end", 540, 920, 1.3)], notes="50/50")
shot("v_vr", M, ["The \"I saw the future\" feeling...", "is *fake*."],
     hero=[H(0, ST, **MID), H("fake", C.sad, **MID)], moves=[run(("feeling", 0.0), ("fake", -0.1), x=540, y=1300, s=2.0, f=1)],
     icons=[dict(k="stamp", text="FAKE", x=540, y=520, at="fake", s=0.9, rot=-8), dict(k="flash", at="fake")],
     glitch_at=["fake"], sfx=[("fake", "stamp", 0.7)], cam=[(0, 540, 880, 1.2), ("end", 540, 880, 1.3)],
     notes="He runs back toward us; FAKE stamp")

# ============================================================================= CLUE THREE (synth_drive)
M = "synth_drive"
shot("v_lab", M, ["Clue three:", f"scientists created *{DV}* in a lab,", "then scanned people's brains."],
     hero=[H(0, ST, x=-60), H("scanned", C.point_left, x=600)], moves=[walk(("scientists", 0.0), ("scanned", 0.0), x=600)],
     icons=[dict(k="cassette", title="CLUE 3", sub="THE FACT-CHECKER", x=540, y=330, at=0.0, s=0.75, until=("scientists", 0.6)),
            dict(k="scan", x=260, y=530, at="scanned", s=0.9)],
     sfx=[(("created", 0.2), "rewind", 0.2), ("scanned", "blip", 0.5)], follow=dict(z=1.1, x_bias=0.5), mode="REC",
     notes="He walks into the brain-scan lab")
shot("v_lab", M, ["The memory areas weren't the stars."],
     hero=[H(0, C.point_left, x=600), H("stars", C.confused, x=600)],
     icons=[dict(k="scan", x=260, y=530, at=-1, s=0.9)], sfx=[("stars", "deflate", 0.4)],
     cam=[(0, 420, 880, 1.2), ("end", 380, 860, 1.35)], notes="Memory region stays dim")
shot("v_lab", M, ["The *decision* areas lit up:", "the part that *fact-checks* your memories."],
     hero=[H(0, C.confused, x=600), H("decision", C.excited, x=600)], moves=[mv("jump", "decision", ("decision", 0.9), h=140)],
     icons=[dict(k="scan", x=260, y=530, at=-1, s=0.9, lit="decision"), lab("FACT-CHECKER", y=300, at=("decision", 1.3), col=(220, 140, 30))],
     sfx=[("decision", "sparkle", 0.6), (("decision", 1.3), "ding", 0.5)], cam=[(0, 400, 880, 1.25), ("end", 460, 900, 1.15)],
     notes="Frontal area glows; he jumps")
shot("v_grid", M, [f"So {DV} may be your brain", "catching its own *mistake*."],
     hero=[H(0, ST, x=-60), H("mistake", C.hands_on_head, x=620)], moves=[run(0.0, ("catching", 0.0), x=560), mv("jump", "catching", ("mistake", 0.1), x=620, h=150)],
     icons=[lab("CAUGHT IT!", y=420, at="mistake", col=(220, 140, 30))], sfx=[("mistake", "pop", 0.6)],
     follow=dict(z=1.12, x_bias=0.5), notes="He runs across the grid and leaps to 'catch' the mistake")
shot("v_grid", M, ["An alarm saying:", "\"This feels familiar...", "but it *can't* be.\""],
     hero=[H(0, C.hands_on_head, x=620)], moves=[mv("tremble", "alarm", "end")],
     icons=[dict(k="alarm", x=480, y=520, at="alarm", s=0.8)], sfx=[("alarm", "alarm", 0.35), ("can't", "buzz", 0.4)],
     cam=[(0, 560, 900, 1.15), ("end", 560, 880, 1.25)], notes="Alarm lamp flashing")

# ============================================================================= DARK SIDE (dark_tape)
M = "dark_tape"
shot("v_hall_red", M, ["Usually it's *harmless*."],
     hero=[H(0, ST, y=1100, s=1.3, look=(0, 0.2))], moves=[walk(0.0, "end", x=540, y=1260, s=1.85, f=1)],
     sfx=[(0.0, "heartbeat", 0.5)], cam=[(0, 540, 880, 1.1), ("end", 540, 900, 1.2)], mode="PLAY", notes="Red corridor; slow walk toward us")
shot("v_hall_red", M, ["But for some people with epilepsy,", f"{DV} is a *warning* sign before a seizure."],
     hero=[H(0, ST, y=1260, s=1.85), H("warning", C.shocked, y=1260, s=1.85)], moves=[mv("tremble", "warning", "end")],
     icons=[dict(k="warning", x=540, y=500, at="warning", s=0.75)], glitch_at=["warning", "seizure"],
     sfx=[("warning", "heartbeat", 0.6), ("seizure", "static", 0.4)], cam=[(0, 540, 900, 1.2), ("end", 540, 860, 1.4)],
     notes="Warning triangle")
shot("v_lab", M, ["Doctors can even *trigger* it", "by zapping one spot deep in the brain."],
     hero=[H(0, ST, x=840, y=1080, s=1.0), H("trigger", C.shocked, x=840, y=1080, s=1.0)],
     moves=[mv("glitch", "zapping", ("zapping", 0.6)), mv("tremble", ("zapping", 0.6), "end")],
     icons=[dict(k="bolt", x=890, y=820, at="zapping", s=0.45), dict(k="flash", at="zapping", col=(255, 240, 120))],
     glitch_at=["zapping"], sfx=[("trigger", "riser", 0.4), ("zapping", "zap", 0.7)], cam=[(0, 800, 860, 1.6), ("end", 830, 850, 1.95)],
     notes="He's inside the scanner ring, far away; a zap")
shot("v_tv", M, ["And one man felt it *nonstop*."],
     hero=[H(0, ST, x=-60, s=1.7, y=1240)], moves=[walk(0.0, ("nonstop", 0.0), x=420, y=1200, s=1.6)],
     icons=[dict(k="tv", x=780 - 30 / WD.SPREAD, y=660, at=0, phase="static")], ghosts=[dict(delay=0.4, alpha=0.2), dict(delay=0.8, alpha=0.12)],
     sfx=[(0.0, "static", 0.4)], follow=dict(z=1.1, x_bias=0.5), notes="He walks to the old TV, trailing copies of himself")
shot("v_tv", M, ["He stopped watching the news...", "because he was sure he'd already *seen* all of it."],
     hero=[H(0, ST, x=420, y=1200, s=1.6, look=(1, -0.2)), H("seen", C.cross_arms, x=420, y=1200, s=1.6),
           H(("seen", 0.6), C.sad, x=420, y=1200, s=1.6)],
     moves=[walk(("seen", 0.7), "end", x=-80, y=1240, s=1.7)],
     icons=[dict(k="tv", x=780 - 30 / WD.SPREAD, y=660, at=0, phase="news", seen_at="seen")],
     sfx=[(0.0, "click", 0.5), ("seen", "stamp", 0.5)], cam=[(0, 600, 880, 1.15), ("end", 520, 880, 1.15)],
     notes="TV news gets a SEEN IT stamp; he walks away")

# ============================================================================= ANSWER (warm_resolve)
M = "warm_resolve"
shot("v_dawn", M, ["So next time it hits, don't *panic*.", "It's not the matrix."],
     hero=[H(0, ST, x=540, **FAR, mouth="smile", mouth_k=0.6)], moves=[walk(0.0, ("matrix", 0.0), x=540, y=1300, s=2.0, f=1)],
     sfx=[(0.0, "chime", 0.4)], cam=[(0, 540, 860, 1.05), ("end", 540, 900, 1.15)], mode="PLAY", notes="Sunrise rooftop; he strolls toward us, calm")
shot("v_dawn", M, ["It's your brain running a quality check...", "and *passing*."],
     hero=[H(0, C.confident), H("passing", C.excited)], moves=[mv("jump", "passing", ("passing", 0.9), h=170)],
     icons=[dict(k="stamp", text="PASSED", x=540, y=480, at="passing", s=0.85, col=(40, 170, 110), rot=-6)],
     sfx=[("quality", "blip", 0.4), ("passing", "chime", 0.6)], cam=[(0, 540, 900, 1.15), ("end", 540, 900, 1.1)], notes="Celebration jump")
shot("v_room", M, ["...Wait."],
     hero=[H(0, ST, x=540), H("wait", C.shocked, x=540)], moves=[mv("look", 0.0, "end", n=0.5)],
     icons=[dict(k="track", at=0.0, d=0.5)], sfx=[(0.0, "rewind", 0.5)], mode="PAUSE",
     cam=[(0, 540, 880, 1.2), ("end", 540, 840, 1.45)], notes="Back in the first room: PAUSE")
shot("v_room", M, ["Haven't you watched this video *before*?"],
     hero=[H(0, C.shocked, x=540), H("watched", C.point_right, x=540, look=(0.3, -0.1))],
     ghosts=[dict(delay=0.0, dx=-170, alpha=0.3, at="before"), dict(delay=0.0, dx=170, alpha=0.3, at="before")],
     glitch_at=["before"], sfx=[("before", "glitch", 0.5)], mode=lambda t, T: "REW" if t > R(T, "before") else "PLAY",
     cam=[(0, 540, 840, 1.4), ("end", 540, 860, 1.25)], notes="He points at YOU; REWIND")
shot("v_room", M, [("LOWKEY EXPLAINED.", "Lowkey explained.")],
     hero=[H(0, C.wave, k=0.6)], moves=[mv("hop", 0.0, 0.6, h=20, n=1)],
     icons=[dict(k="sign", x=540, y=500, at=0.0, s=0.85)], sfx=[(0.0, "chime", 0.6)],
     cam=[(0, 540, 900, 1.08), ("end", 540, 900, 1.08)], notes="Sign-off")
