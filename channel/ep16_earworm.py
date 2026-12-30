"""
Episode 16 - Why Songs Get Stuck in Your Head  (~2:00, 16:9 YouTube + separate 9:16 TikTok cut)
Look: 'Risograph Pop' (envs16): fluorescent pink + blue two-colour print world with halftone dots and misregistered inks.
The episode has its OWN original earworm (sound.JINGLE, 'do-do-DO-do-do'); every music cue quotes it, he hums it, a tiny worm
DJ in his head keeps pressing REPEAT on it, and at the end it's handed to the viewer.
Movement: he walks toward camera down a supermarket aisle as the ceiling speaker plays, tosses at 2 AM with fingers in his ears,
grooves to the tempo, JUMPS on the melodic leap, hums into his inner-voice mic, chews gum (jaw pumping), walks the park path.
Music: uke_clap -> musicbox_night -> beatbox_studio -> lab_bounce -> kazoo_pop -> loop_tape -> lofi_fix -> uke_clap (all new).
"""
import math
from PIL import Image, ImageDraw
import character as C
import world as WD
import sound as SND
import envs16 as E
import kit
from kit import V, pop
from engine import Beat, N
from motion import Actor, follow_cam, punch

TITLE = "Why Songs Get Stuck in Your Head"
HOOKS = ["You heard it ONE time. In a supermarket. Now it's 2 AM... and it's still playing.",
         "This song is going to get stuck in your head. (Sorry.)",
         "The weirdest earworm fix is... chewing gum."]
HOOK_CHOICE = "1 - the exact moment everyone has had, with stakes (2 AM) and a promise (gum)."
SOURCES = [
    "Liikkanen (2012). Musical activities predispose to involuntary musical imagery. Psychology of Music 40(2), 236-256 (~12,000 people; ~90% weekly)",
    "Hyman et al. (2013). Going Gaga: investigating, creating, and manipulating the song stuck in my head. Applied Cognitive Psychology 27(2), 204-215",
    "Jakubowski, Finkel, Stewart & Muellensiefen (2017). Dissecting an earworm. Psychology of Aesthetics, Creativity, and the Arts 11(2), 122-135",
    "Beaman, Powell & Rapley (2015). Want to block earworms from conscious awareness? B(u)y gum! QJEP 68(6), 1049-1057",
    "Beaman & Williams (2010). Earworms (stuck song syndrome). British Journal of Psychology 101(4), 637-653",
]
YT_TITLE = "Why Songs Get Stuck in Your Head"
YT_DESCRIPTION = """You heard it ONE time in a supermarket... and now it's 2 AM and it's still playing in your head. Why?

In this video:
1. Everyone has one: in a survey of over 11,000 people, about 9 in 10 got a song stuck at least once a week. Scientists call it "involuntary musical imagery", and it's usually songs you know and like.
2. The catchy formula: stuck songs tend to be faster, with a simple up-then-down melody plus a surprise (an unexpected jump or extra repeated notes).
3. The unfinished loop: you usually only hear part of a song, and your brain replays the unfinished bit, in your inner voice.
4. Cut the loop: chew gum (it cut "hearing" the song by about a third in experiments), listen to the WHOLE song, or do a puzzle that's challenging but not too hard. And don't fight it too hard.

What song is stuck in YOUR head right now? Comment SONG and the name.

Sources: Liikkanen (2012), Psychology of Music; Hyman et al. (2013), Applied Cognitive Psychology; Jakubowski et al. (2017), Psychology of Aesthetics, Creativity, and the Arts; Beaman, Powell & Rapley (2015), Quarterly Journal of Experimental Psychology; Beaman & Williams (2010), British Journal of Psychology.

Lowkey Explained."""
HASHTAGS = ["#psychology", "#earworm", "#music", "#brain", "#songstuckinmyhead", "#animation", "#lowkeyexplained"]

LEAD, GAP, TARGET = 0.08, 0.22, None
FADE_IN, FADE_OUT = 0.05, 0.9
LUFS = -14.0
CAPTIONS = False
SND.VOICES["N"] = ("am_fenrir", 1.08)
SND.MUSIC_GAIN = 0.17
SND.PREROLL = 0.06
MUSIC_DROPS = []
AUTO_WHOOSH = True

# ----------------------------------------------------------------------------- cinematic layer (own grade: riso print, purple shadows)
CINE = dict(grade=dict(contrast=0.08, sat=1.08, shadows=(70, 46, 130), highlights=(255, 236, 244), split=0.12),
            aces=0.55, bloom=0.35, bloom_thresh=210, bloom_radius=22, light=(0.5, 0.05, (255, 240, 246), 0.3), rays=0.2,
            dust=30, dust_col=(255, 190, 220), dust_speed=7.0, vignette=0.4, shadow=0.55, shadow_dx=6, ao=0.55, ao_y=E.HZ,
            dof=dict(max=5))
CINE_ENV = dict(
    r_market=dict(light=(0.5, 0.0, (255, 255, 250), 0.3), rays=0.15, ao=0.0, ao_y=None),
    r_bedroom=dict(light=(0.72 if not WD.LANDSCAPE else 0.62, 0.22, (170, 190, 255), 0.4), rays=0.4, dust=20, dust_col=(190, 200, 255),
                   grade=dict(contrast=0.12, sat=1.05, shadows=(20, 24, 70), highlights=(220, 230, 255), split=0.14)),
    r_studio=dict(light=(0.5, 0.1, (255, 230, 120), 0.36), rays=0.3, dust=40),
    r_lab=dict(light=(0.5, 0.08, (255, 255, 255), 0.3), rays=0.15),
    r_chart=dict(light=(0.5, 0.35, (255, 236, 160), 0.42), rays=0.45, dust=45, dust_col=(255, 230, 150)),
    r_park=dict(light=(0.8, 0.02, (255, 246, 210), 0.36), rays=0.35, dust=25, dust_col=(255, 255, 230)),
)

HX, HY, HS = 540, 1300, 2.0
INK, WHITE = kit.INK, kit.WHITE
PAPER, PINK, DPINK, LPINK, BLUE, DBLUE, NAVY = E.PAPER, E.PINK, E.DPINK, E.LPINK, E.BLUE, E.DBLUE, E.NAVY
PURPLE, YEL, ORANGE, GREEN = E.PURPLE, E.YEL, E.ORANGE, E.GREEN
GREY, RED, GRN = (150, 150, 165), (230, 60, 80), (40, 170, 110)
BEATS = []
ST = C.stand
SA = E.scale_at
SPK_X = 540 + (260 / WD.SPREAD if WD.LANDSCAPE else 230)
SPK_Y = 230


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
    return dict(y=y, s=SA(y))


# ----------------------------------------------------------------------------- icon drawings (vector, local units)
def tag(v, text, col, size=46, fg=WHITE):
    w = WD.font(WD.FONT_XB, 100).getlength(text) / 100 * size / 2 + 40
    v.rr(-w + 8, -size * 0.95 + 8, w + 8, size * 0.95 + 8, 14, BLUE if col != BLUE else PINK, None)   # riso offset shadow
    v.rr(-w, -size * 0.95, w, size * 0.95, 14, col, NAVY, 5)
    v.text(0, 2, text, size, fg)


def chapter(v, n, title, col):
    v.rr(-322, -142, 338, 158, 26, col, None)
    v.rr(-330, -150, 330, 150, 26, PAPER, NAVY, 8)
    v.rr(-330, -150, 330, -96, 26, col, None)
    v.rr(-330, -120, 330, -96, 0, col, None)
    v.text(0, -122, n, 34, WHITE)
    v.text(0, -16, title[0], 58, NAVY)
    if len(title) > 1:
        v.text(0, 62, title[1], 58, col)


def note_g(v, x, y, s, col, double=False):
    v.ell(x, y, 20 * s, 14 * s, col, NAVY, 3)
    v.line([(x + 17 * s, y - 2 * s), (x + 17 * s, y - 80 * s)], NAVY, 5 * s)
    if double:
        v.ell(x + 56 * s, y - 10 * s, 20 * s, 14 * s, col, NAVY, 3)
        v.line([(x + 73 * s, y - 12 * s), (x + 73 * s, y - 90 * s)], NAVY, 5 * s)
        v.poly([(x + 17 * s, y - 80 * s), (x + 73 * s, y - 90 * s), (x + 73 * s, y - 72 * s), (x + 17 * s, y - 62 * s)], NAVY, None)
    else:
        v.poly([(x + 17 * s, y - 80 * s), (x + 48 * s, y - 56 * s), (x + 42 * s, y - 46 * s), (x + 17 * s, y - 62 * s)], NAVY, None)


def notes_ring(v, t, n=5, r=130, k=1.0):
    for i in range(n):
        a = 2 * math.pi * i / n + t * 1.6
        x, y = r * k * math.cos(a), 0.45 * r * k * math.sin(a)
        note_g(v, x, y, 0.75 * k * (0.85 + 0.15 * math.sin(a)), PINK if i % 2 else BLUE, double=i % 3 == 0)
    v.ell(0, 0, r * k + 20, 0.45 * r * k + 12, None, (255, 150, 200), 3, a0=200, a1=330)
    v.poly([(r * k + 6, -14), (r * k + 30, 6), (r * k - 10, 10)], PINK, None)


def worm(v, t, s=1.0, phones=True, look=(0.0, 0.0), wave=0.0):
    """The earworm: a little pink segmented worm with big headphones."""
    segs = 6
    for i in range(segs, 0, -1):
        x = -i * 30 * s + 8 * s * math.sin(t * 6 + i)
        y = i * 18 * s - 10 * s * math.sin(t * 6 + i * 0.8) * 0.6
        v.ell(x, y, 26 * s, 24 * s, PINK if i % 2 else LPINK, NAVY, 4)
    v.ell(0, 0, 44 * s, 42 * s, PINK, NAVY, 5)
    for ex in (-14, 14):
        v.ell(ex * s + look[0] * 5 * s, -6 * s + look[1] * 4 * s, 9 * s, 11 * s, WHITE, NAVY, 3)
        v.ell(ex * s + look[0] * 7 * s, -4 * s + look[1] * 6 * s, 4 * s, 5 * s, NAVY, None)
    v.ell(0, 16 * s, 12 * s, 6 * s, DPINK, None, a0=0, a1=180)
    if phones:
        v.ell(0, -8 * s, 54 * s, 52 * s, None, NAVY, 7, a0=180, a1=360)
        for sx in (-1, 1):
            v.rr(sx * 54 * s - 12 * s, -20 * s, sx * 54 * s + 12 * s, 18 * s, 8 * s, BLUE, NAVY, 4)
    if wave:
        v.line([(40 * s, 10 * s), (70 * s, -20 * s - 20 * s * math.sin(t * 10))], NAVY, 6 * s)


def counter(v, text, col=YEL):
    v.rr(-210, -60, 210, 60, 18, col, NAVY, 6)
    v.text(0, 4, text, 40, NAVY)


def heads(v, tl, n_on=9, rate=0.18):
    v.rr(-340, -150, 340, 150, 22, PAPER, NAVY, 6)
    for i in range(10):
        x, y = -240 + (i % 5) * 120, -50 + (i // 5) * 120
        on = i < n_on and tl > 0.2 + i * rate
        v.ell(x, y - 20, 30, 30, PINK if on else (220, 220, 228), NAVY, 4)
        v.rr(x - 30, y + 12, x + 30, y + 52, 14, PINK if on else (220, 220, 228), NAVY, 4)
        if on:
            note_g(v, x + 26, y - 46, 0.4, YEL)


def namecard(v, l1, l2):
    v.rr(-420, -110, 420, 110, 20, PAPER, NAVY, 6)
    v.text(0, -38, l1, 42, BLUE)
    v.text(0, 34, l2, 42, PINK)


def bars(v, tl, items, title=None, unit=""):
    n = len(items)
    v.rr(-360, -190, 360, 190, 22, PAPER, NAVY, 6)
    if title:
        v.text(0, -150, title, 30, NAVY)
    top = max(x[1] for x in items)
    for i, (lab_, val, col) in enumerate(items):
        x = -360 + 720 * (i + 0.5) / n
        g = WD.smooth(WD.clip01((tl - 0.15 * i) / 0.6))
        h = 230 * val / top * g
        v.rr(x - 70, 120 - h, x + 70, 120, 10, col, NAVY, 4)
        v.text(x, 156, lab_, 26, NAVY)
        if unit and g > 0.95:
            v.text(x, 120 - h - 26, f"{val:g}{unit}", 30, NAVY)


def staff_notes(v, tl, seq, hi=(), rep=(), rate=0.28, line=True):
    """Melody on the set's giant staff: local origin = staff bottom line, x from -sp*len/2."""
    sp = 92 if not WD.LANDSCAPE else 110
    gap = E.STAFF_GAP
    pts = []
    for i, pos in enumerate(seq):
        if tl < i * rate:
            break
        x = -sp * (len(seq) - 1) / 2 + i * sp
        y = -pos * gap / 2
        pts.append((x, y))
        u = WD.clip01((tl - i * rate) / 0.2)
        col = PINK if i in hi else (ORANGE if i in rep else BLUE)
        s = 1.15 if i in hi else 1.0
        note_g(v, x, y, s * (0.6 + 0.4 * u) * 1.1, col)
        if i in hi and u > 0.5:
            for k in range(8):
                a = 2 * math.pi * k / 8 + tl
                v.line([(x + 40 * math.cos(a), y + 40 * math.sin(a)), (x + 62 * math.cos(a), y + 62 * math.sin(a))], YEL, 6)
    if line and len(pts) > 1:
        v.line(pts, (255, 120, 180), 5)


def metronome(v, t, bpm=140):
    v.poly([(-90, 140), (90, 140), (40, -150), (-40, -150)], PURPLE, NAVY, 6)
    v.rr(-60, 70, 60, 120, 8, YEL, NAVY, 4)
    v.text(0, 96, f"{bpm} BPM", 22, NAVY)
    a = math.radians(32 * math.sin(2 * math.pi * bpm / 120 * t))
    v.line([(0, 60), (230 * math.sin(a) * 0.75, 60 - 230 * math.cos(a) * 0.75)], NAVY, 8)
    v.rr(170 * math.sin(a) * 0.75 - 18, 60 - 170 * math.cos(a) * 0.75 - 14, 170 * math.sin(a) * 0.75 + 18,
         60 - 170 * math.cos(a) * 0.75 + 14, 6, PINK, NAVY, 3)


def formula(v):
    v.rr(-460, -100, 460, 100, 22, PAPER, NAVY, 6)
    v.text(-300, 4, "SIMPLE", 50, BLUE)
    v.text(-148, 4, "+", 60, NAVY)
    v.text(0, 4, "WEIRD", 50, PINK)
    v.text(130, 4, "=", 60, NAVY)
    v.text(300, 4, "STUCK", 54, PURPLE)


def songbar(v, tl, mode, p=0.3, period=1.6, label="SONG STUCK IN YOUR HEAD"):
    v.rr(-400, -90, 400, 90, 20, NAVY, PINK, 6)
    v.text(-370, -46, label, 24, PAPER, anchor="lm")
    if mode == "cut":
        val = min(p, tl / 1.0 * p)
    elif mode == "loop":
        val = p * ((tl % period) / period)
    else:
        val = min(1.0, tl / 2.2)
    v.rr(-370, 0, 370, 34, 12, (60, 70, 120), None)
    v.rr(-368, 2, -368 + 736 * max(0.01, val), 32, 11, PINK if val < 0.99 else GRN, None)
    v.ell(-368 + 736 * val, 17, 20, 20, WHITE, PINK, 4)
    if mode in ("cut", "loop"):
        v.line([(-368 + 736 * p, -8), (-368 + 736 * p, 46)], YEL, 6)
        v.text(-368 + 736 * p + 14, -34, "...?" if mode == "cut" else "REPEAT", 24, YEL, anchor="lm")
    if mode == "full" and val >= 0.99:
        v.line([(300, -50), (322, -28), (360, -70)], GRN, 9)
        v.text(260, -46, "THE END", 26, GRN, anchor="rm")


def checklist(v, tl):
    v.rr(-330, -190, 330, 190, 22, PAPER, NAVY, 6)
    v.text(0, -144, "YOUR BRAIN'S LIST", 30, NAVY)
    rows = [("dishes", True), ("reply to mom", True), ("that song...", False)]
    for i, (txt, done) in enumerate(rows):
        y = -70 + i * 90
        v.rr(-280, y - 28, -224, y + 28, 8, WHITE, NAVY, 4)
        if done:
            v.line([(-270, y), (-254, y + 16), (-228, y - 20)], GRN, 7)
            v.text(-200, y + 2, txt, 34, GREY, anchor="lm", fnt=WD.FONT_HAND)
            v.line([(-200, y + 2), (-200 + 18 * len(txt), y + 2)], GREY, 4)
        else:
            g = 0.5 + 0.5 * math.sin(tl * 6)
            v.rr(-290, y - 40, 300, y + 40, 16, None, (255, int(120 + 80 * g), 190), 5)
            v.text(-200, y + 2, txt, 38, PINK, anchor="lm", fnt=WD.FONT_HAND)


def gumpack(v):
    v.rr(-110, -60, 110, 60, 14, PINK, NAVY, 6)
    v.rr(-110, -60, -40, 60, 14, YEL, NAVY, 6)
    v.text(30, 2, "GUM", 44, WHITE)


def gum_bubble(v, tl, pop_at=None):
    if pop_at is not None and tl > pop_at:
        u = (tl - pop_at) / 0.25
        if u < 1:
            for k in range(8):
                a = 2 * math.pi * k / 8
                v.line([(60 * math.cos(a), 60 * math.sin(a)), ((60 + 60 * u) * math.cos(a), (60 + 60 * u) * math.sin(a))], PINK, 8)
        return
    r = 20 + 70 * WD.smooth(WD.clip01(tl / (pop_at if pop_at else 1.6)))
    v.ell(0, 0, r, r * 0.92, (255, 150, 200), NAVY, 4)
    v.ell(-r * 0.35, -r * 0.35, r * 0.18, r * 0.12, WHITE, None)


def puzzle(v, tl):
    v.rr(-380, -170, 380, 170, 22, PAPER, NAVY, 6)
    v.text(0, -128, "ANAGRAM", 30, NAVY)
    letters = "GNOS" if tl < 1.2 else "SONG"
    for i, ch in enumerate(letters):
        x = -165 + i * 110
        v.rr(x - 44, -80, x + 44, 8, 12, YEL if tl < 1.2 else GRN, NAVY, 5)
        v.text(x, -36, ch, 52, NAVY)
    for i, (lab_, col) in enumerate((("EASY", LPINK), ("JUST RIGHT", GRN), ("TOO HARD", RED))):
        x = -240 + i * 240
        v.rr(x - 110, 50, x + 110, 120, 12, col if i == 1 else (230, 230, 236), NAVY, 4)
        v.text(x, 86, lab_, 26, NAVY if i != 1 else WHITE)


def dontthink(v, tl):
    v.rr(-360, -90, 360, 90, 20, RED, NAVY, 6)
    v.text(0, 4, "DON'T THINK OF IT", 50, WHITE)


def bubble(v, text, think=False, size=40):
    w = WD.font(WD.FONT_HAND, 100).getlength(text) / 100 * size * 0.53 + 50
    v.ell(0, 0, w, 70, WHITE, NAVY, 5)
    if think:
        v.ell(-w * 0.4, 100, 20, 20, WHITE, NAVY, 4)
        v.ell(-w * 0.55, 140, 11, 11, WHITE, NAVY, 4)
    else:
        v.poly([(-w * 0.25, 58), (-w * 0.05, 62), (-w * 0.42, 128)], WHITE, NAVY, 4)
    v.text(0, 2, text, size, NAVY, fnt=WD.FONT_HAND)


def fixcard(v, n, l1, l2, col):
    v.rr(-372, -92, 388, 108, 22, col, None)
    v.rr(-380, -100, 380, 100, 22, PAPER, NAVY, 6)
    v.ell(-290, 0, 62, 62, col, NAVY, 6)
    v.text(-290, 4, str(n), 66, WHITE)
    v.text(-195, -24, l1, 44, NAVY, anchor="lm")
    v.text(-195, 36, l2, 30, col, anchor="lm")


def reels(v, t, spin=1.0):
    for sx in (-75, 75):
        v.ell(sx, 0, 62, 62, (200, 200, 214), NAVY, 5)
        for k in range(3):
            a = 2 * math.pi * k / 3 + t * 5 * spin
            v.ell(sx + 32 * math.cos(a), 32 * math.sin(a), 13, 13, NAVY, None)
        v.ell(sx, 0, 10, 10, YEL, None)
    v.line([(-75, 62), (75, 62)], (90, 60, 40), 4)


def loop_arrow(v, t):
    for k in range(3):
        a0 = (t * 200 + k * 120) % 360
        v.ell(0, 0, 90, 90, None, PINK, 12, a0=a0, a1=a0 + 80)
    v.text(0, 4, "x99", 40, PINK)


def qmark(v):
    v.text(0, 0, "?", 110, PINK, stroke=6, sf=NAVY)


def signoff(v):
    v.rr(-382, -82, 398, 98, 22, PINK, None)
    v.rr(-390, -90, 390, 90, 22, NAVY, YEL, 8)
    v.text(0, 6, "LOWKEY EXPLAINED.", 56, PAPER)


def mouthmic(v, tl):
    v.rr(-300, -120, 300, 120, 22, PAPER, NAVY, 6)
    v.ell(-170, 0, 70, 40, (240, 120, 150), NAVY, 5)
    v.line([(-230, 0), (-110, 0)], NAVY, 5)
    v.text(-170, 80, "MOUTH", 26, NAVY)
    v.text(0, 4, "=", 60, NAVY)
    v.rr(140, -70, 200, 30, 28, (220, 220, 230), NAVY, 5)
    v.line([(170, 30), (170, 70)], NAVY, 6)
    v.text(170, 96, "INNER VOICE", 24, NAVY)


HALF = dict(chapter=160, tag=50, counter=70, heads=160, name=120, bars=200, metronome=160, formula=110, songbar=100, checklist=200,
            gumpack=70, puzzle=180, dont=100, fix=110, sign=100, mouthmic=130)
FOLLOW = ("notes", "qmark", "fbubble", "bubblegum")
WORLD = ("staff", "reels", "djworm", "gumblob", "worm")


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
    if k == "inkwipe":                                   # riso-style transition: pink and blue ink bands sweep off
        d = it.get("d", 0.5)
        if tl > d:
            return
        u = WD.smooth(tl / d)
        W_, H_ = f.size
        dr = ImageDraw.Draw(f)
        for i, col in enumerate((PINK, BLUE, YEL)):
            x0 = W_ * (u * 1.3 - 0.15 * i)
            dr.polygon([(x0, 0), (W_ + 400, 0), (W_ + 400, H_), (x0 - 300, H_)], fill=col + (255,))
        return
    if k == "flyworm":                                   # the worm slides from the ceiling speaker into his ear
        a1 = R(T, it["to"])
        hx, hy, hs, *_ = S["hero"].loc(min(t, a1))
        ex, ey = hx + 34 * hs, hy - 262 * hs
        u = WD.smooth(WD.clip01((t - a0) / max(0.01, a1 - a0)))
        if u >= 1:
            return
        x = SPK_X + (ex - SPK_X) * u
        y = SPK_Y + 70 + (ey - SPK_Y - 70) * u - 160 * math.sin(math.pi * u)
        v = V(f, cam, x, y, 700, it.get("s", 0.55) * (1 - 0.6 * u))
        worm(v, t, 1.0, look=(math.copysign(1, ex - SPK_X), 0.6))
        v.done()
        return
    if k == "notesout":                                  # notes burst out of his head toward the viewer
        hx, hy, hs, *_ = S["hero"].loc(t)
        cx, cy = hx, hy - 280 * hs
        for i in range(7):
            a = 2 * math.pi * i / 7 + 0.4
            u = WD.clip01((tl - 0.08 * i) / 1.4)
            if u <= 0:
                continue
            r = 80 + 900 * u * u
            v = V(f, cam, cx + r * math.cos(a), cy + 0.7 * r * math.sin(a), 700, 0.7 + 2.2 * u, alpha=1 - max(0, u - 0.75) / 0.25)
            note_g(v, 0, 0, 1.0, PINK if i % 2 else BLUE, double=i % 3 == 0)
            v.done()
        return
    fade = 1 - WD.clip01((t - until) / 0.2) if until is not None else 1.0
    x, y, s = it.get("x", 540), it.get("y", 560), it.get("s", 1.0)
    if k in FOLLOW:
        hx, hy, hs, *_ = S["hero"].loc(t)
        x, y, s = hx + it.get("dx", 0) * hs, hy - (300 + it.get("dy", 0)) * hs, it.get("s", 1.0) * hs / 2.0
    if WD.LANDSCAPE and k in HALF:
        top = cam.cy - WD.OUT_H / 2 / cam.z
        y = max(y, top + 135 / cam.z + HALF[k] * s)
    if k in WORLD:
        v = V(f, cam, x, y, 900, s, alpha=fade)
    else:
        u = pop(t, a0, 0.3)
        v = V(f, cam, x, y + 4 * math.sin(t * 2 + x), 700, s * u, rot=it.get("rot", 0), alpha=fade)
    if k == "tag":
        tag(v, it["text"], it.get("col", PINK), it.get("size", 46), it.get("fg", WHITE))
    elif k == "chapter":
        chapter(v, it["n"], it["title"], it.get("col", PINK))
    elif k == "notes":
        notes_ring(v, t, r=it.get("r", 130), k=keyed(T, it["grow"], t) if it.get("grow") else 1.0)
    elif k == "worm":
        worm(v, t, 1.0, look=it.get("look", (0, 0)), wave=it.get("wave", 0))
    elif k == "djworm":                                  # DJ worm behind the console; slaps REPEAT on given beats
        hits = [R(T, h) for h in it.get("hits", [])]
        press = any(0 <= t - h < 0.25 for h in hits)
        worm(v, t, 1.0, look=(0.6, 0.4) if press else (math.sin(t * 2) * 0.6, 0), wave=0)
        bob = 10 * abs(math.sin(t * math.pi * 96 / 60))
        v.line([(40, 10 + bob), (120, 80 if press else 20 + bob)], NAVY, 9)
        v.ell(124, 84 if press else 22 + bob, 14, 14, PINK, NAVY, 3)
    elif k == "counter":
        counter(v, it["text"], it.get("col", YEL))
    elif k == "heads":
        heads(v, tl)
    elif k == "name":
        namecard(v, it["l1"], it["l2"])
    elif k == "bars":
        bars(v, tl, it["items"], it.get("title"), it.get("unit", ""))
    elif k == "staff":
        staff_notes(v, tl, it["seq"], it.get("hi", ()), it.get("rep", ()), it.get("rate", 0.28), it.get("line", True))
    elif k == "metronome":
        metronome(v, t, it.get("bpm", 140))
    elif k == "formula":
        formula(v)
    elif k == "songbar":
        songbar(v, tl, it.get("mode", "cut"), it.get("p", 0.3), it.get("period", 1.6))
    elif k == "checklist":
        checklist(v, tl)
    elif k == "gumpack":
        gumpack(v)
    elif k in ("bubblegum", "gumblob"):
        gum_bubble(v, tl, it.get("pop"))
    elif k == "puzzle":
        puzzle(v, tl)
    elif k == "dont":
        dontthink(v, tl)
    elif k in ("bubble", "fbubble"):
        bubble(v, it["text"], it.get("think", False), it.get("size", 40))
    elif k == "fix":
        fixcard(v, it["n"], it["l1"], it["l2"], it.get("col", PINK))
    elif k == "reels":
        reels(v, t, it.get("spin", 1.0))
    elif k == "loop":
        loop_arrow(v, t)
    elif k == "qmark":
        qmark(v)
    elif k == "sign":
        signoff(v)
    elif k == "mouthmic":
        mouthmic(v, tl)
    v.done()


def keyed(T, keys, t):
    ks = [(R(T, a), v) for a, v in keys]
    if t <= ks[0][0]:
        return ks[0][1]
    for (t0, v0), (t1, v1) in zip(ks[:-1], ks[1:]):
        if t0 <= t <= t1:
            return v0 + (v1 - v0) * WD.smooth((t - t0) / max(1e-6, t1 - t0))
    return ks[-1][1]


# ----------------------------------------------------------------------------- shot builder
def shot(env, music, lines, hero=(), moves=(), icons=(), cam=None, sfx=(), follow=None, punches=(), notes="", amb=None, trans="cut"):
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
        sf = [(R(T, w), nm, g) for (w, nm, g) in sfx] + actor.steps()
        return dict(cam=cams, sfx=sf, hero=actor, actors=[("hero", actor)])

    def over(f, cam, t, T, S):
        for it in icons:
            icon(f, cam, it, t, T, S)

    b = Beat(f"s{n:02d}", music, env, lns, build, over=over, music=music, until=None, pad=0.1, notes=dict(action=notes),
             amb=amb, trans=trans)
    BEATS.append(b)
    return n


def lab(text, y=330, at=0.0, col=PINK, x=540, size=46, **kw):
    return dict(k="tag", text=text, col=col, x=x, y=y, at=at, size=size, **kw)


def mv(kind, a, b, **kw):
    return (kind, a, b, kw)


MID = at(1180)
STAFF0 = E.STAFF_Y + 4 * E.STAFF_GAP          # staff bottom line (world y)
NOTES = dict(k="notes", at=0.0, dy=10, s=0.9)
JING = 0.55                                    # hummed jingle gain

# ============================================================================= HOOK
M = "uke_clap"
shot("r_market", M, ["You heard it *ONE* time.", "In a *supermarket*."],
     hero=[H(0, ST, x=540, **at(1060)), H("one", ST, x=540, look=(0.5, -1), brow_raise=0.8)],
     moves=[mv("walk", 0.0, ("one", -0.05), x=540, **at(1240))],
     icons=[dict(k="flyworm", at=("supermarket", -0.1), to=("end", -0.1), s=0.6)],
     sfx=[(0.0, "pa_chime", 0.45), ("supermarket", "jingle", 0.45)], cam=[(0, 540, 820, 1.04), ("end", 560, 860, 1.14)],
     notes="He walks toward us down the aisle, glances up at the ceiling speaker... a tiny worm in headphones slides down into his ear")
M = "musicbox_night"
shot("r_bedroom", M, ["Now it's *2 AM*...", "and it's still playing.", "In your head. On *repeat*."],
     hero=[H(0, ST, x=640, eyes=1.0, eye_size=1.2), H("repeat", C.fingers_in_ears, x=640)],
     moves=[mv("look", 0.2, ("repeat", -0.1), n=1.0), mv("tremble", "repeat", "end")],
     icons=[dict(NOTES, at="playing"), dict(k="counter", text="2:00 AM", x=540, y=430, at=0.0, s=0.7, col=PINK)],
     sfx=[(0.0, "jingle", 0.3), ("repeat", "repeat", 0.5)], cam=[(0, 600, 900, 1.1), ("end", 620, 880, 1.25)],
     notes="Wide awake at 2 AM; notes orbit his head; fingers in his ears")
shot("r_bedroom", M, [("*Do-do-DO-do-do.*", "Doo doo, DOO doo doo.")],
     hero=[H(0, ST, x=640)], moves=[mv("hum", 0.0, "end", bpm=116)],
     icons=[dict(NOTES), dict(k="fbubble", text="do-do-DO-do-do", at=0.05, dx=40, dy=60, size=38)],
     sfx=[(0.0, "jingle", JING)], cam=[(0, 620, 880, 1.25), ("end", 640, 860, 1.4)],
     notes="He can't help it: hums the earworm, eyes half shut, swaying")
shot("r_bedroom", M, ["Why does your brain *do* this?"],
     hero=[H(0, C.shrug, x=640)], moves=[mv("hop", 0.0, 0.35, h=12, n=1)],
     icons=[dict(NOTES), lab("WHY?!", y=470, at="do", col=BLUE, size=56)],
     sfx=[("do", "pop", 0.5)], cam=[(0, 640, 880, 1.3), ("end", 620, 900, 1.18)], notes="Shrugs at camera")
M = "uke_clap"
shot("r_market", M, ["Most people think it's because the song is *annoying*."],
     hero=[H(0, C.fingers_in_ears, x=540, mouth="frown", mouth_k=0.8, **at(1240))], moves=[mv("shake", 0.3, "end", n=2)],
     icons=[lab("ANNOYING SONG?", y=500, at="annoying", col=GREY, size=44)],
     sfx=[("annoying", "deflate", 0.4)], cam=[(0, 540, 860, 1.12), ("end", 540, 880, 1.2)],
     notes="Back in the aisle with fingers in ears, grumpy")
P_FAKE0 = shot("r_studio", "beatbox_studio", ["*Nope.*", "Your brain is trying to *finish* something."],
               hero=[H(0, ST, x=560, **MID), H("finish", C.point_right, x=560, look=(1, -0.3), **MID)],
               moves=[mv("shake", 0.0, ("nope", 0.6), n=2)],
               icons=[dict(k="inkwipe", d=0.45), dict(k="djworm", x=760, y=E.HZ - 300, s=0.75, at=0.0, hits=["finish"]),
                      dict(k="songbar", x=540, y=480, at="finish", s=0.72, mode="cut", p=0.35)],
               sfx=[(0.0, "scratch", 0.5), ("finish", "repeat", 0.5)], cam=[(0, 560, 860, 1.05), ("end", 580, 860, 1.14)],
               punches=["finish"], notes="HEAD FAKE: ink wipe INTO his head: a tiny studio where the worm DJ hits REPEAT on a song cut at 35%")
shot("r_park", "uke_clap", ["And the weirdest fix is...", "*chewing gum*.", "Stay with me."],
     hero=[H(0, ST, x=540, **at(1240))], moves=[mv("chew", "chewing", "end", hz=2.6)],
     icons=[dict(k="gumpack", x=540, y=520, at="chewing", s=0.7, rot=-6),
            dict(k="bubblegum", at=("chewing", 0.4), dx=40, dy=-60, s=0.7, pop=1.5)],
     sfx=[("chewing", "chew", 0.35), (("chewing", 1.9), "gum_pop", 0.5), ("stay", "riser", 0.35)],
     cam=[(0, 540, 880, 1.1), ("end", 540, 900, 1.18)], notes="RE-HOOK: park, he pops gum in and chews; bubble... pop")

# ============================================================================= 1 · EVERYONE HAS ONE
M = "lab_bounce"
P1 = shot("r_lab", M, ["Step one: you're not *weird*."],
          hero=[H(0, ST, x=-80, **MID)], moves=[mv("walk", 0.0, ("weird", 0.2), x=330, **MID)],
          icons=[dict(k="chapter", n="STEP 1", title=("EVERYONE", "HAS ONE"), x=540, y=340, at=0.1, s=0.66, col=BLUE)],
          sfx=[(0.0, "whoosh", 0.3)], follow=dict(z=1.04, x_bias=0.45), notes="Walks into the record-sleeve lab")
shot("r_lab", M, ["In a survey of over *eleven* thousand people,",
                  "about *nine* out of ten said they get a song stuck at least once a *week*."],
     hero=[H(0, ST, x=330, **MID), H("nine", C.point_right, x=330, look=(1, -0.6), **MID)],
     icons=[dict(k="counter", text="11,000+ PEOPLE", x=540, y=340, at="eleven", s=0.62, until=("nine", -0.1), col=LPINK),
            dict(k="heads", x=540, y=340, at="nine", s=0.6)],
     sfx=[("eleven", "pop", 0.4), ("nine", "ding", 0.4), ("week", "ding", 0.4)], cam=[(0, 480, 760, 1.05), ("end", 500, 760, 1.08)],
     notes="The board fills with 10 people; 9 light up pink with notes over their heads")
shot("r_lab", M, ["Scientists even have a name for it:", ("*\"involuntary musical imagery.\"*", "involuntary musical imagery.")],
     hero=[H(0, C.think, x=330, **MID), H("involuntary", C.excited, x=330, **MID)],
     icons=[dict(k="name", l1="INVOLUNTARY MUSICAL", l2="IMAGERY  (= earworm)", x=540, y=340, at="involuntary", s=0.62)],
     sfx=[("involuntary", "stamp", 0.5)], cam=[(0, 500, 780, 1.05), ("end", 500, 760, 1.1)], notes="The fancy name stamps onto the board")
shot("r_lab", M, ["And it's usually *not* the songs you hate."],
     hero=[H(0, ST, x=330, **MID)], moves=[mv("shake", ("not", -0.1), "end", n=2)],
     icons=[lab("SONGS YOU HATE?", y=360, at="hate", col=GREY, size=40)],
     sfx=[("not", "buzz", 0.4)], cam=[(0, 480, 820, 1.08), ("end", 460, 840, 1.15)], notes="He shakes his head")
P_FAKE1 = shot("r_lab", M, ["In one study, the songs that got stuck the most were songs people already *knew*...", "and *liked*."],
               hero=[H(0, ST, x=330, **MID), H("liked", C.excited, x=330, **MID)],
               icons=[dict(k="bars", x=540, y=360, at="songs", s=0.6,
                           items=[("HATED", 2, GREY), ("KNOWN", 6, BLUE), ("KNOWN + LIKED", 9, PINK)], title="GOT STUCK THE MOST")],
               sfx=[("knew", "pop", 0.4), ("liked", "impact", 0.5)], cam=[(0, 480, 780, 1.05), ("liked", 500, 760, 1.12), ("end", 500, 760, 1.16)],
               punches=["liked"], notes="HEAD FAKE: the 'known + liked' bar shoots up")
shot("r_lab", M, ["So why do some songs *stick*,", "and others don't?"],
     hero=[H(0, C.think, x=330, **MID)], moves=[mv("walk", 0.2, "end", x=760, **MID)],
     icons=[dict(k="qmark", at="stick", dy=40, s=0.8)],
     sfx=[("stick", "riser", 0.4)], follow=dict(z=1.05, x_bias=0.5), notes="RE-HOOK: he wanders along the wall of record sleeves")

# ============================================================================= 2 · THE CATCHY FORMULA
M = "kazoo_pop"
P2 = shot("r_chart", M, ["Step two: researchers compared songs that got stuck with songs that *didn't*."],
          hero=[H(0, ST, x=180, **at(1240))], moves=[mv("walk", 0.2, ("compared", 0.4), x=540, **at(1240))],
          icons=[dict(k="inkwipe", d=0.45), dict(k="chapter", n="STEP 2", title=("THE CATCHY", "FORMULA"), x=540, y=E.STAFF_Y + 90, at=0.3,
                                                  s=0.6, fixed=True, col=PINK, until=("compared", 0.1)),
                 dict(k="bars", x=540, y=E.STAFF_Y + 90, at=("compared", 0.2), s=0.55, fixed=True,
                      items=[("STUCK", 1, PINK), ("NOT STUCK", 1, BLUE)], title="SAME CHARTS, SAME POPULARITY")],
          sfx=[(0.0, "whoosh_up", 0.4)], cam=[(0, 540, 860, 1.06), ("end", 540, 860, 1.1)], notes="Ink wipe onto the pop-art stage")
shot("r_chart", M, ["The stuck songs tended to be *faster*."],
     hero=[H(0, ST, x=600, **at(1240))], moves=[mv("groove", 0.0, "end", bpm=140, amp=1.3)],
     icons=[dict(k="metronome", x=300 if not WD.LANDSCAPE else 260, y=760, at=0.0, s=0.6, bpm=140), lab("FASTER", y=E.STAFF_Y + 90, at="faster", col=PINK, size=50, fixed=True)],
     sfx=[("faster", "ding", 0.4)], cam=[(0, 540, 860, 1.08), ("end", 540, 860, 1.14)], notes="Metronome ticking fast; he bops")
shot("r_chart", M, ["Their melody had a simple, familiar *shape*.", "*Up*... then *down*.", ("Like *\"Twinkle, Twinkle.\"*", "Like Twinkle, Twinkle.")],
     hero=[H(0, C.present, x=540, **at(1240)), H("up", C.point_right, x=540, look=(0.3, -1), **at(1240)),
           H("down", C.point_right, x=540, look=(0.3, 1), **at(1240)), H("twinkle", C.excited, x=540, **at(1240))],
     icons=[dict(k="staff", x=540, y=STAFF0, at="shape", s=1.0, seq=[0, 2, 4, 6, 5, 3, 1], rate=0.22)],
     sfx=[("up", "ding", 0.3), ("down", "pop", 0.3)], cam=[(0, 540, 760, 1.02), ("end", 540, 760, 1.06)],
     notes="Notes climb the giant staff then fall: a rainbow-shaped contour line")
shot("r_chart", M, ["But with a *surprise*:", "an unexpected *jump*,", "or a note that *repeats* more than it should."],
     hero=[H(0, C.confused, x=540, **at(1240))], moves=[mv("jump", "jump", ("jump", 0.6), h=110)],
     icons=[dict(k="staff", x=540, y=STAFF0, at="surprise", s=1.0, seq=[1, 2, 8, 6, 4, 4, 4, 4], hi=(2,), rep=(4, 5, 6, 7), rate=0.3)],
     sfx=[("jump", "boing", 0.5), ("repeats", "pop", 0.3), (("repeats", 0.25), "pop", 0.3), (("repeats", 0.5), "pop", 0.3)],
     cam=[(0, 540, 760, 1.02), ("end", 540, 760, 1.06)], notes="A note LEAPS (he jumps with it); then one note repeats and repeats")
P_FAKE2 = shot("r_chart", M, ["*Simple* enough to sing.", "*Weird* enough to notice."],
               hero=[H(0, ST, x=540, **at(1240))], moves=[mv("groove", 0.0, "end", bpm=124)],
               icons=[dict(k="formula", x=540, y=E.STAFF_Y + 90, at="weird", s=0.6, fixed=True),
                      lab("SIMPLE", y=E.STAFF_Y + 90, at="simple", col=BLUE, size=50, until=("weird", -0.05), fixed=True)],
               sfx=[("simple", "ding", 0.4), ("weird", "impact", 0.5)], cam=[(0, 540, 860, 1.08), ("weird", 540, 860, 1.14), ("end", 540, 860, 1.18)],
               punches=["weird"], notes="HEAD FAKE: it's not just simple: SIMPLE + WEIRD = STUCK")
shot("r_studio", "beatbox_studio", ["That's the hook.", "But *WHY* does your brain keep pressing *repeat*?"],
     hero=[H(0, C.confused, x=420, **MID), H("why", C.point_right, x=420, look=(1, -0.2), **MID)],
     icons=[dict(k="inkwipe", d=0.4), dict(k="djworm", x=760, y=E.HZ - 300, s=0.75, at=0.0, hits=["repeat", ("repeat", 0.5)])],
     sfx=[("repeat", "repeat", 0.6), (("repeat", 0.5), "repeat", 0.5), (("repeat", 0.6), "riser", 0.35)],
     cam=[(0, 560, 860, 1.05), ("end", 640, 840, 1.2)], notes="RE-HOOK: back in his head: the worm DJ slams REPEAT, twice")

# ============================================================================= 3 · THE UNFINISHED LOOP
M = "loop_tape"
P3 = shot("r_studio", M, ["Step three: your brain hates *unfinished* business."],
          hero=[H(0, ST, x=620, **MID)], moves=[mv("walk", 0.2, "end", x=440, **MID)],
          icons=[dict(k="chapter", n="STEP 3", title=("THE UNFINISHED", "LOOP"), x=540, y=470, at=0.1, s=0.6, col=PURPLE),
                 dict(k="reels", x=200, y=E.HZ - 420, s=1.0, at=0.0)],
          sfx=[(0.0, "tape", 0.4)], cam=[(0, 560, 860, 1.05), ("end", 520, 860, 1.1)], notes="Tape reels spinning; he walks past the console")
shot("r_studio", M, ["Usually you only hear *part* of a song.", "A *chorus*.", "A *clip*.", "A *video*."],
     hero=[H(0, ST, x=440, **MID), H("chorus", C.point_right, x=440, look=(1, -0.6), **MID)],
     icons=[dict(k="reels", x=200, y=E.HZ - 420, s=1.0, at=0.0, spin=0.6),
            dict(k="songbar", x=540, y=470, at="part", s=0.72, mode="cut", p=0.3),
            lab("CHORUS", y=640, x=300, at="chorus", col=PINK, size=38), lab("CLIP", y=640, x=540, at="clip", col=BLUE, size=38),
            lab("VIDEO", y=640, x=780, at="video", col=PURPLE, size=38)],
     sfx=[("chorus", "pop", 0.4), ("clip", "pop", 0.4), ("video", "pop", 0.4), (("video", 0.5), "tape_stop", 0.5)],
     cam=[(0, 520, 820, 1.04), ("end", 520, 820, 1.08)], notes="The song bar only ever reaches 30%... then the tape stops")
shot("r_studio", M, ["So your brain keeps replaying that piece,", "like a task it never got to *finish*."],
     hero=[H(0, C.confused, x=440, **MID)], moves=[mv("hum", 0.2, "end", bpm=100)],
     icons=[dict(k="reels", x=200, y=E.HZ - 420, s=1.0, at=0.0, spin=1.6),
            dict(k="songbar", x=540, y=470, at=0.0, s=0.72, mode="loop", p=0.3, period=1.3),
            dict(k="djworm", x=760, y=E.HZ - 300, s=0.75, at=0.0, hits=[1.3, 2.6, 3.9, 5.2]),
            dict(k="loop", x=880 if not WD.LANDSCAPE else 920, y=650, at="replaying", s=0.6)],
     sfx=[(1.3, "repeat", 0.35), (2.6, "repeat", 0.35), (3.9, "repeat", 0.35)], cam=[(0, 540, 840, 1.06), ("end", 560, 840, 1.12)],
     notes="The bar loops 0-30% over and over; the DJ worm smacks REPEAT every time")
shot("r_studio", M, ["Scientists think this is the *Zeigarnik* effect:", "we remember *unfinished* things better than finished ones."],
     hero=[H(0, C.think, x=360, **MID), H("unfinished", C.point_right, x=360, look=(1, -0.5), **MID)],
     icons=[lab("THE ZEIGARNIK EFFECT", y=380, at="zeigarnik", col=PURPLE, size=40),
            dict(k="checklist", x=600, y=600, at="unfinished", s=0.6)],
     sfx=[("zeigarnik", "stamp", 0.5), ("unfinished", "ding", 0.4)], cam=[(0, 520, 800, 1.04), ("end", 520, 800, 1.08)],
     notes="His brain's to-do list: done things fade; the unfinished song glows")
P_FAKE3 = shot("r_studio", M, ["And it plays in a very specific place:", "your *inner voice*.", "The same \"voice\" you use to read this *sentence*."],
               hero=[H(0, ST, x=620, **MID), H("inner", C.talk_mic, x=540, look=(-0.6, -0.2), **MID)],
               moves=[mv("walk", 0.1, ("inner", -0.1), x=540, **MID), mv("hum", ("sentence", -0.6), "end", bpm=100)],
               icons=[dict(k="fbubble", text="...reading this?", at="read", dx=60, dy=50, size=34)],
               sfx=[("inner", "on_air", 0.5)], cam=[(0, 540, 820, 1.08), ("inner", 500, 800, 1.2), ("end", 480, 790, 1.28)],
               punches=["inner"], notes="REVEAL: he steps up to the INNER VOICE mic in his head-studio and hums into it")
shot("r_studio", M, ["Which is exactly why *gum* works."],
     hero=[H(0, C.point_right, x=540, look=(1, 0.3), **MID)],
     icons=[dict(k="gumpack", x=760, y=E.HZ - 420, at="gum", s=0.7, rot=10)],
     sfx=[("gum", "gum_pop", 0.6), (("gum", 0.3), "riser", 0.35)], cam=[(0, 520, 820, 1.12), ("end", 600, 820, 1.2)],
     notes="RE-HOOK: a gum pack thunks onto the console")

# ============================================================================= 4 · CUT THE LOOP
M = "lofi_fix"
P4 = shot("r_park", M, ["Step four: three ways to get it *out*."],
          hero=[H(0, ST, x=540, **at(1040))], moves=[mv("walk", 0.1, "end", x=540, **at(1240))],
          icons=[dict(k="inkwipe", d=0.45), dict(NOTES, at=0.0),
                 dict(k="chapter", n="STEP 4", title=("CUT THE", "LOOP"), x=540, y=430, at=0.2, s=0.62, col=GRN)],
          sfx=[(0.0, "whoosh", 0.4)], cam=[(0, 540, 820, 1.12), ("end", 540, 880, 1.08)], notes="He walks toward us up the park path, notes still orbiting")
shot("r_park", M, ["Fix one: *chew gum*."],
     hero=[H(0, ST, x=540, **at(1240))], moves=[mv("chew", ("chew", 0.0), "end", hz=2.6)],
     icons=[dict(k="fix", n=1, l1="CHEW GUM", l2="busy mouth", x=540, y=420, at=0.0, s=0.68, col=PINK), dict(NOTES, at=0.0)],
     sfx=[("chew", "chew", 0.35)], cam=[(0, 540, 880, 1.1), ("end", 540, 880, 1.16)], notes="He chews")
P_FAKE4 = shot("r_park", M, ["In experiments, people who chewed gum *\"heard\"* the song in their head about *a third less* often."],
               hero=[H(0, ST, x=540, **at(1240))], moves=[mv("chew", 0.0, "end", hz=2.6)],
               icons=[dict(k="bars", x=540, y=430, at="heard", s=0.6, items=[("NO GUM", 9.5, GREY), ("GUM", 6.3, PINK)], title="TIMES THE SONG CAME BACK"),
                      dict(k="notes", at=0.0, dy=10, s=0.9, grow=[(0, 1.0), ("third", 1.0), (("third", 0.8), 0.6)])],
               sfx=[("third", "impact", 0.5), (("third", 0.6), "gum_pop", 0.4)], cam=[(0, 540, 860, 1.08), ("third", 540, 860, 1.14), ("end", 540, 860, 1.18)],
               punches=["third"], notes="HEAD FAKE: sounds silly... worked: the bar drops by a third and the note ring shrinks")
shot("r_studio", M, ["Chewing keeps your mouth *busy*...", "and that's the same system your inner voice uses to *sing* along."],
     hero=[H(0, ST, x=620, **MID)], moves=[mv("chew", 0.0, "end", hz=2.6)],
     icons=[dict(k="mouthmic", x=540, y=430, at="system", s=0.62),
            dict(k="gumblob", x=470, y=E.HZ - 380, s=0.7, at="busy")],
     sfx=[("busy", "chew", 0.3), ("sing", "tape_stop", 0.5)], cam=[(0, 560, 820, 1.06), ("end", 540, 820, 1.12)],
     notes="In his head-studio a gum bubble swells over the inner-voice mic: mouth busy = voice busy; the music grinds to a halt")
shot("r_park", M, ["Fix two: listen to the *WHOLE* song.", "All the way to the *end*.", "Give your brain the *ending* it wanted."],
     hero=[H(0, C.headphones_listen, x=380, **at(1240))], moves=[mv("groove", "whole", "end", bpm=84, keep_arms=True, amp=0.7)],
     icons=[dict(k="fix", n=2, l1="PLAY IT TO THE END", l2="close the loop", x=540, y=400, at=0.0, s=0.66, col=BLUE),
            dict(k="songbar", x=540, y=610, at="whole", s=0.66, mode="full")],
     sfx=[(("whole", 2.2), "ding", 0.5)], cam=[(0, 460, 860, 1.08), ("end", 440, 860, 1.12)],
     notes="Headphones on, he grooves; the song bar finally reaches THE END")
shot("r_park", M, ["Fix three: do a puzzle that's *challenging* but not too hard.", "A busy brain has no room for the *band*."],
     hero=[H(0, ST, x=540, **at(1200)), H("challenging", C.think, x=760, **at(1200))],
     moves=[mv("walk", 0.0, ("challenging", -0.1), x=760, **at(1200))],
     icons=[dict(k="fix", n=3, l1="A JUST-RIGHT PUZZLE", l2="busy brain, quiet band", x=540, y=400, at=0.0, s=0.66, col=GRN),
            dict(k="puzzle", x=540, y=640, at="challenging", s=0.6), dict(k="notes", at=0.0, dy=10, s=0.9, grow=[(0, 1.0), ("band", 1.0), (("band", 0.6), 0.0)])],
     sfx=[("challenging", "pop", 0.4), ("band", "sparkle", 0.4)], cam=[(0, 560, 860, 1.06), ("end", 640, 860, 1.1)],
     notes="He walks to the puzzle table; the anagram GNOS -> SONG; the note ring shrinks away")
shot("r_park", M, ["But don't *fight* it too hard.", "Trying *NOT* to think of a song...", "can keep it *around*."],
     hero=[H(0, C.fingers_in_ears, x=540, **at(1240)), H("around", C.shrug, x=540, **at(1240))],
     moves=[mv("tremble", "not", ("around", -0.1))],
     icons=[dict(k="dont", x=540, y=430, at="not", s=0.6),
            dict(k="notes", at="trying", dy=10, s=0.9, grow=[("trying", 0.8), ("around", 1.7)])],
     sfx=[("fight", "buzz", 0.35), ("around", "wahwah", 0.4)], cam=[(0, 540, 880, 1.1), ("end", 540, 880, 1.18)],
     notes="Fingers jammed in ears, DON'T THINK OF IT... the note ring gets BIGGER; he gives up with a shrug")

# ============================================================================= ENDING
M = "uke_clap"
shot("r_studio", M, ["Your brain isn't *broken*.", "It's just a *DJ* who never got to finish the *track*."],
     hero=[H(0, C.confident, x=380, **MID)], moves=[mv("groove", "dj", "end", bpm=116, amp=0.8)],
     icons=[dict(k="djworm", x=760, y=E.HZ - 300, s=0.8, at=0.0, hits=["track"])],
     sfx=[("broken", "ding", 0.4), ("track", "repeat", 0.5)], cam=[(0, 560, 840, 1.05), ("end", 600, 840, 1.12)],
     notes="He and the worm DJ groove together")
P_CTA = shot("r_market", M, ["So be honest:", "what song is stuck in *YOUR* head right now?", "*Comment SONG* and the name."],
             hero=[H(0, ST, x=540, **at(1080)), H("your", C.point_right, x=540, look=(-0.4, -0.2)), H("comment", C.present, x=540)],
             moves=[mv("walk", 0.0, ("your", 0.0), x=540, y=1300, s=2.0)],
             sfx=[("comment", "pop", 0.5)], cam=[(0, 540, 840, 1.08), ("end", 540, 900, 1.16)],
             notes="Walks up the aisle to camera and asks the viewer")
shot("r_bedroom", "musicbox_night", ["*Mine*?", ("*Do-do-DO-do-do.*", "Doo doo, DOO doo doo.")],
     hero=[H(0, ST, x=640)], moves=[mv("hum", ("mine", 0.7), "end", bpm=116)],
     icons=[dict(NOTES, at=("mine", 0.7)), dict(k="fbubble", text="do-do-DO-do-do", at=("mine", 0.7), dx=40, dy=60, size=38)],
     sfx=[(("mine", 0.75), "jingle", JING)], cam=[(0, 620, 880, 1.2), ("end", 640, 860, 1.36)], notes="He hums it again, blissfully")
shot("r_bedroom", "musicbox_night", ["...*Sorry*.", "Now it's *yours* too."],
     hero=[H(0, C.cringe, x=640), H("yours", C.point_right, x=640, look=(-0.3, 0))],
     icons=[dict(k="notesout", at="yours")],
     sfx=[("sorry", "pop", 0.3), ("yours", "jingle", 0.4)], cam=[(0, 640, 880, 1.3), ("end", 640, 880, 1.2)],
     punches=["yours"], notes="Cringe-sorry... then points at YOU: the notes burst out of the screen toward the viewer")
shot("r_chart", "kazoo_pop", [("LOWKEY EXPLAINED.", "Lowkey explained.")],
     hero=[H(0, C.wave, x=380, k=0.6, **at(1240))], moves=[mv("groove", 0.3, "end", bpm=124, keep_arms=True)],
     icons=[dict(k="sign", x=540, y=E.STAFF_Y + 90, at=0.0, s=0.8, fixed=True), dict(k="worm", x=760, y=900, s=0.7, at=0.2, wave=1)],
     sfx=[(0.0, "jingle", 0.35)], cam=[(0, 540, 880, 1.08), ("end", 540, 880, 1.08)], notes="Sign-off on the pop stage, worm waves")

# ----------------------------------------------------------------------------- retention kit
PROGRESS = dict(steps=[(P1, "everyone has one"), (P2, "the catchy formula"), (P3, "the unfinished loop"), (P4, "cut the loop")], until=P_CTA)
REVEALS = [P_FAKE0, P_FAKE1, P_FAKE2, P_FAKE4]
COMMENT_CTA = dict(word="SONG", shot=P_CTA, line="+ the song's name", at=1.6)
