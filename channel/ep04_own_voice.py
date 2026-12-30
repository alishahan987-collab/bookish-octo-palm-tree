"""
Episode 4 - Why Do We Hate the Sound of Our Own Voice?  (2-minute Short, creator's script)
New look: pastel studio sets + navy blueprint lab. Narrator Fenrir. One music cue per scene, none repeated.
"""
import math
import numpy as np
from PIL import Image, ImageDraw
import character as C
import world as WD
import props as PR
import sound as SND
import envs4  # noqa: F401
import kit
from kit import V, VS, pop, ramp, lab, labh, hud, head_xy, shake_cam, hand_screen, hero_track, npc, hud_scale
from kit import INK, RED, YEL, GRN, BLU, ORG, WHITE, LS
from engine import Beat, N

TITLE = "Why Do We Hate the Sound of Our Own Voice?"
HOOKS = [
    "Ever heard your own voice in a recording and thought... WHO IS THAT?!",
    "That voice in your recording? That's exactly how everyone else hears you.",
    "Your voice reaches your ears through two roads. A microphone only catches one.",
]
HOOK_CHOICE = "1 — the creator's hook: a moment everyone has lived, ending on a shocked punchline in under 3 seconds."
SOURCES = [
    "Holzman & Rousey (1966), 'The voice as a percept', Journal of Personality and Social Psychology 4(1), 79–86",
    "Stenfelt & Goode (2005), 'Bone-conducted sound: physiological and clinical aspects', Otology & Neurotology 26(6), 1245–1261",
    "Reinfeldt, Östli, Håkansson & Stenfelt (2010), 'Hearing one's own voice during phoneme vocalization — transmission by air and bone conduction', JASA 128(2), 751–762",
    "Pörschmann (2000), 'Influences of bone conduction and air conduction on the sound of one's own voice', Acta Acustica 86, 1038–1045",
    "Hughes & Harrison (2013), 'I like my voice better: self-enhancement bias in perceptions of voice attractiveness', Perception 42(9), 941–949",
]
YT_TITLE = "Why Do We Hate the Sound of Our Own Voice? #shorts"
YT_DESCRIPTION = """Ever heard your own voice in a recording and thought... WHO IS THAT?!

When you speak, your voice reaches your inner ear two ways: through the air, and as vibrations through your skull (bone conduction). Bone conduction adds extra low-frequency energy, so you hear yourself deeper and fuller. A microphone only captures the airborne sound — so the recording sounds unfamiliar to you, while it's much closer to what everyone else hears.

Then the overthinking starts: pauses, accent, that awkward laugh... things other people barely notice.

Unfamiliar doesn't mean bad.

Sources: Holzman & Rousey (1966); Stenfelt & Goode (2005); Reinfeldt et al. (2010); Pörschmann (2000); Hughes & Harrison (2013)."""
HASHTAGS = ["#shorts", "#psychology", "#science", "#voice", "#brain", "#animation", "#stickman", "#didyouknow"]

LEAD, GAP = 0.08, 0.2
FADE_IN, FADE_OUT = 0.05, 0.35
LUFS = -14.0
SND.VOICES["N"] = ("am_fenrir", 1.1)
SND.MUSIC_GAIN = 0.17
SND.PREROLL = 0.06
MUSIC_DROPS = []

HX, HY, HS = 540, 1300, 2.0
BEATS = []

# the ear diagram is drawn in a fixed 1080x1920 design space; show it unstretched in 16:9 too
PR.world_layer("head_diagram", PR._diagram_static, 1080, 1920)


def _view_layer(frame, cam, layer, alpha=1.0):
    k = cam.z / WD.BGQ
    im = layer.resize((max(1, int(layer.width * k)), max(1, int(layer.height * k))), Image.BILINEAR)
    if alpha < 0.999:
        im.putalpha(im.getchannel("A").point(lambda v: int(v * alpha)))
    X, Y = cam.S(0, 0)
    WD.paste(frame, im, X, Y)


PR.view_layer = _view_layer


def beat(*a, **k):
    k.setdefault("pad", 0.12)
    BEATS.append(Beat(*a, **k))


def K(t, pose, e="io"):
    return (t, pose, e)


def H(fn, x=HX, y=HY, s=HS, **kw):
    return fn(x=x, y=y, scale=s, **kw)


def place(cam, x, y, land=None, miny=0):
    """Screen position for a vertical-frame point; in 16:9 an explicit (fraction-of-width, y) or a minimum y."""
    if kit.LAND and land is not None:
        return land[0] * WD.OUT_W, land[1]
    X, Y = hud(cam, x, y)
    return X, (max(Y, miny) if kit.LAND else Y)


def wave(f, cam, x, y, w, h, t, thick, col, seed=1, label=None, style="dark", at=0.0, progress=None, land=None, miny=0):
    """Waveform card at vertical-frame position (x, y)."""
    if t < at:
        return
    u = pop(t, at, 0.3)
    X, Y = place(cam, x, y, land, miny)
    k = hud_scale(cam) * u
    WD.waveform(f, (X - w / 2 * k, Y - h / 2 * k, X + w / 2 * k, Y + h / 2 * k), t, thick=thick, color=col, seed=seed,
                bg=(255, 255, 255, 235), progress=progress)
    if label and u > 0.5:
        lab(f, label, X, Y - h / 2 * k - 36 * k, t, at + 0.1, style, 40)


def neq(f, X, Y, s):
    """A drawn 'not equal' sign (the fonts have no ≠ glyph)."""
    v = VS(f, X, Y, 80, s)
    v.line([(-40, -14), (40, -14)], INK, 12)
    v.line([(-40, 14), (40, 14)], INK, 12)
    v.line([(18, -40), (-18, 40)], RED, 12)
    v.done()


def big_hand_phone(f, t, X, Y, s, state, rec=0.0, play=0.0, tilt=0.0):
    """Close-up: a stickman hand (thick ink arm + round hand) holding a big phone."""
    v = VS(f, X, Y, 900, s)
    v.line([(300, 900), (220, 420)], INK, 34)
    v.done()
    WD.phone_ui(f, X, Y, t, state, s, rec_time=rec, play=play, contact="Alex")
    v = VS(f, X, Y, 400, s)
    v.ell(222, 400, 46, 46, INK, None)
    v.done()


def brain_face(f, cam, x, y, s, t, mood="neutral", scratch=0.0):
    """Side-view cartoon brain with a face: mood 'happy' | 'confused' | 'neutral'."""
    v = V(f, cam, x, y, 190, s)
    PINK, DP = (248, 170, 190), (214, 108, 140)
    pts = []
    for k in range(120):
        a = 2 * math.pi * k / 120
        r = 1 + 0.06 * math.sin(9 * a + t * 0.5) + 0.03 * math.sin(5 * a + 1)
        pts.append((118 * r * math.cos(a), 84 * r * math.sin(a) - 6 * math.cos(a)))
    v.poly([(36, 66), (62, 112), (86, 110), (72, 60)], PINK, INK, 6)
    v.poly(pts, PINK, INK, 7)
    for q in ([(-92, -20), (-62, -44), (-28, -30), (6, -52), (40, -36)], [(-70, 14), (-40, -2)], [(40, -6), (70, 8), (96, -8)],
              [(60, -60), (82, -40), (100, -46)]):
        v.line([tuple(map(float, pnt)) for pnt in PR.catmull(q, 8)], DP, 6)
    for ex in (-30, 16):
        v.ell(ex, 4, 17, 20, WHITE, INK, 5)
        v.ell(ex + 4, 8, 7.5, 9, INK, None)
    if mood == "happy":
        v.line([(-40, -24), (-18, -28)], INK, 5)
        v.line([(6, -28), (28, -24)], INK, 5)
        v.line([(-26, 38), (-8, 50), (12, 38)], INK, 6)
    elif mood == "confused":
        v.line([(-42, -30), (-18, -22)], INK, 5)
        v.line([(6, -32), (30, -38)], INK, 5)
        v.line([(-24, 44), (-12, 38), (0, 46), (12, 38)], INK, 5)
    else:
        v.line([(-40, -26), (-18, -26)], INK, 5)
        v.line([(6, -26), (28, -26)], INK, 5)
        v.line([(-18, 44), (6, 44)], INK, 5)
    v.done()
    if mood == "confused":
        X, Y = cam.S(x, y)
        WD.mark(f, "?", X + 150 * s * cam.z, Y - 120 * s * cam.z, t, 0, size=int(46 * s * cam.z))
        if scratch > 0:
            vv = V(f, cam, x - 120 * s, y - 70 * s, 60, s)
            wob = 6 * math.sin(t * 18)
            vv.line([(40, 60), (0 + wob, 0)], INK, 9)
            vv.ell(wob, 0, 11, 11, INK, None)
            vv.done()


def head_xray(f, cam, x, y, R, s=1.0):
    """Giant stickman head outline (x-ray view) for the brain scene."""
    v = V(f, cam, x, y, R + 80, s)
    v.ell(0, 0, R, R, (236, 244, 255, 60), (235, 244, 255), 10)
    v.poly([(-48, R - 6), (48, R - 6), (54, R + 30), (-54, R + 30)], (244, 126, 36), INK, 5)
    v.line([(0, R + 30), (0, R + 120)], (235, 244, 255), 10)
    v.done()


def mirror(f, cam, x, y, s, track, t, alpha=1.0):
    """Standing oval mirror with the hero's reflection."""
    v = V(f, cam, x, y - 300 * s, 360, s)
    v.ell(0, 0, 150, 240, (200, 230, 246), (150, 104, 70), 18)
    v.ell(-50, -120, 30, 60, (236, 248, 255), None)
    v.line([(0, 240), (0, 300)], (150, 104, 70), 14)
    v.line([(-90, 300), (90, 300)], (150, 104, 70), 14)
    v.done()
    p = dict(track.pose(t))
    p["facing"] = -p["facing"]
    p["look"] = (-p["look"][0], p["look"][1])
    sc = p["scale"] * cam.z * 0.78
    im, (ox, oy) = C.render(p, sc)
    X, Y = cam.S(x, y - 300 * s)
    rx, ry = 140 * s * cam.z, 228 * s * cam.z
    layer = Image.new("RGBA", (int(2 * rx), int(2 * ry)), (0, 0, 0, 0))
    WD.paste(layer, im, rx + ox, ry + 210 * s * cam.z + oy)
    m = Image.new("L", layer.size, 0)
    ImageDraw.Draw(m).ellipse([0, 0, layer.width - 1, layer.height - 1], fill=int(200 * alpha))
    layer.putalpha(Image.fromarray(np.minimum(np.array(layer.getchannel("A")), np.array(m))))
    WD.paste(f, layer, X - rx, Y - ry)


def speak_arcs(f, track, t, cam, col=WD.BLUE, direction=0, alpha=1.0):
    (hx, hy), _ = head_xy(track, t, cam)
    WD.sound_arcs(f, kit.IDCAM, hx + (40 if direction == 0 else -40) * cam.z, hy + 20 * cam.z, t, direction, col, 3, 1.1, 0.55 * cam.z, alpha)


# ============================================================================= SCENE 1 — HOOK (coral studio, thriller)
def b01(T):
    keys = [K(0, H(C.phone_record, look=(0.6, 0.3), alpha=0.0))]       # close-up: only his hand is seen
    return dict(cam=[(0, 540, 960, 1.0), (T.dur, 540, 960, 1.0)], hero=hero_track(keys),
                t=(0.05, 1.25, 1.85),
                sfx=[(0.05, "rec_on", 0.8), (1.2, "rec_off", 0.6), (1.25, "send", 0.8), (1.85, "click", 0.7), (1.9, "ding", 0.3)])


def b01o(f, cam, t, T, S):
    t_rec, t_send, t_play = S["t"]
    if t < t_send:
        state, rec, play = "record", t - t_rec, 0.0
    elif t < t_play:
        state, rec, play = "sent", 0.0, 0.0
    else:
        state, rec, play = "play", 0.0, WD.clip01((t - t_play) / 2.5)
    X, Y = hud(cam, 540, 900)
    s = 1.18 * hud_scale(cam) * (0.98 + 0.02 * math.sin(t * 3))
    big_hand_phone(f, t, X, Y, s, state, rec, play)
    if t_send <= t < t_send + 0.35:
        PR.burst(f, X, Y + 200 * s, t, t_send, (255, 140, 40))


beat("b01", "HOOK", "studio_coral", [N("Ever heard your own voice in a *recording* and thought...")], b01, over=b01o, music="thriller", lead=0.15,
     notes=dict(action="Close-up: his hand holds the phone; a voice note records (red button, moving waveform), SEND, then PLAY",
                camera="Tight on the phone", sound="Record beep, sent whoosh, playback click"))


def b02(T):
    MUSIC_DROPS.append((T.b.start - 0.05, T.b.start + 0.55))
    shock = dict(eye_size=1.75, brow_raise=1.0, mouth="O", mouth_k=1.0, look=(0.2, -0.1))
    keys = [K(0, H(C.phone_ear, look=(0.3, 0))),
            K(0.12, H(C.shocked, lean=-10, **shock), "back"),
            K(0.5, H(C.P, arms=((-150, -172), (60, 40)), prop="phone", lean=-8, **shock)),
            K(T.dur, H(C.P, arms=((-150, -172), (50, 30)), prop="phone", lean=-6, **shock))]
    cam = [(0, 540, 960, 1.0), (0.12, 540, 900, 1.15), (T.dur, 540, 860, 1.75)]
    cam = shake_cam(cam, 0.1, 0.6, amp=10, seed=3)
    return dict(cam=cam, hero=hero_track(keys, bob=False), sfx=[(0.0, "scratch", 0.9), (0.08, "impact", 0.6), (0.5, "pop", 0.4)])


def b02o(f, cam, t, T, S):
    PR.flash(f, 0.6 * (1 - WD.clip01(t / 0.15)))
    labh(f, cam, "WHO IS THAT?!", 540, 300, t, 0.1, "red", 92, rot=-6)
    (hx, hy), _ = head_xy(S["hero"], t, cam)
    for k, (dx, dy) in enumerate(((-150, -40), (150, -60), (-120, 80))):
        if t > 0.2 + 0.08 * k:
            WD.mark(f, "!", hx + dx * cam.z / 1.6, hy + dy * cam.z / 1.6, t, 0.2 + 0.08 * k, size=int(30 * cam.z))


beat("b02", "HOOK", "studio_coral", [N("WHO IS *THAT*?!", say="Who is that?!")], b02, over=b02o, music="thriller", pad=0.35,
     notes=dict(action="Smash: his eyes go enormous, jaw drops, the phone slips; rapid zoom into his face; 'WHO IS THAT?!'",
                camera="Crash zoom to his face with shake", sound="Record scratch (music cuts out), impact"))


# ============================================================================= SCENE 2 — THE MYSTERY (mint, mystery)
def friends(t0=0.0):
    a = npc([K(0, H(C.stand, x=250, costume="friend", facing=0.4, look=(1, 0), happy_eyes=1.0, mouth="smile", mouth_k=0.6)),
             K(3.0, H(C.stand, x=250, costume="friend", facing=0.4, look=(1, 0.1), tilt=6, happy_eyes=1.0, mouth="smile", mouth_k=0.7))], seed=4)
    b = npc([K(0, H(C.stand, x=830, costume="pal", facing=-0.4, look=(-1, 0), mouth="smile", mouth_k=0.5)),
             K(3.0, H(C.stand, x=830, costume="pal", facing=-0.4, look=(-1, 0.1), tilt=-6, mouth="smile", mouth_k=0.6))], seed=6)
    return [a, b]


def b03(T):
    keys = [K(0, H(C.present, chatter=1.0, look=(-0.6, 0))), K(T.dur, H(C.present, chatter=1.0, look=(0.6, 0), tilt=4))]
    return dict(cam=[(0, 540, 940, 1.08), (T.dur, 540, 940, 1.02)], hero=hero_track(keys), extras=friends(),
                sfx=[(T.w("strange"), "ding", 0.4)])


def b03o(f, cam, t, T, S):
    speak_arcs(f, S["hero"], t, cam, WD.BLUE, 0)
    speak_arcs(f, S["hero"], t, cam, WD.BLUE, 180)


beat("b03", "MYSTERY", "studio_mint", [N("Here's the *strange* part.")], b03, over=b03o, music="mystery",
     notes=dict(action="Three stickmen hang out; he talks, sound rings flow to both friends", camera="Wide", sound="Soft ding"))


def b04(T):
    tf = T.w("hears") + 0.15
    keys = [K(0, H(C.present, chatter=1.0, look=(0.6, 0))), K(tf, H(C.present, chatter=0.0, look=(0.6, 0)))]
    return dict(cam=[(0, 540, 940, 1.02), (tf, 540, 940, 1.02), (T.dur, 540, 900, 1.3)], hero=hero_track(keys, bob=False), extras=friends(),
                t=tf, sfx=[(T.w("everyone"), "pop", 0.5), (tf, "rec_off", 0.8), (tf, "whoosh", 0.4)])


def b04o(f, cam, t, T, S):
    tf = S["t"]
    tt = min(t, tf)
    speak_arcs(f, S["hero"], tt, cam, WD.BLUE, 0)
    speak_arcs(f, S["hero"], tt, cam, WD.BLUE, 180)
    for fr in S["extras"]:
        if t > T.w("everyone"):
            (hx, hy), _ = head_xy(fr, tt, cam)
            WD.mark(f, "check", hx, hy - 90 * cam.z / 1.2, t, T.w("everyone") + 0.1, size=int(28 * cam.z))
    if t > tf:
        f.alpha_composite(Image.new("RGBA", f.size, (30, 60, 90, 70)))
        X, Y = hud(cam, 900, 200)
        v = VS(f, X, Y, 60, hud_scale(cam))
        v.rr(-34, -40, -10, 40, 6, WHITE, INK, 3)
        v.rr(10, -40, 34, 40, 6, WHITE, INK, 3)
        v.done()
    lab(f, "EVERYONE HEARS THIS", *hud(cam, 540, 250), t, T.w("everyone"), "dark", 50, until=tf)


beat("b04", "MYSTERY", "studio_mint", [N("That's exactly how *everyone else* hears you.")], b04, over=b04o, music="mystery",
     notes=dict(action="Friends listen comfortably (checks); then FREEZE — pause icon, blue tint; zoom toward him",
                camera="Hold, then freeze and push in", sound="Tape-stop click, whoosh"))


def b05(T):
    keys = [K(0, H(C.think, look=(0, -1))), K(T.w("wrong"), H(C.confused, look=(0, -1), eye_size=1.3), "back"),
            K(T.w("you"), H(C.point_self, brow_raise=1.0, eye_size=1.4), "back"), K(T.dur, H(C.point_self, tilt=8, eye_size=1.3))]
    return dict(cam=[(0, 540, 880, 1.25), (T.dur, 540, 880, 1.15)], hero=hero_track(keys),
                sfx=[(0.6, "pop", 0.5), (0.85, "pop", 0.5), (T.w("wrong"), "buzz", 0.5)])


def b05o(f, cam, t, T, S):
    X, Y = place(cam, 540, 470, (0.72, 330))
    k = hud_scale(cam)
    WD.bubble(f, X, Y, 860 * k, 420 * k, t, 0.0, think=True)
    wave(f, cam, 330, 470, 330, 160, t, 1.0, ORG, seed=2, label="YOUR VOICE", style="orange", at=0.6, land=(0.615, 350))
    wave(f, cam, 750, 470, 330, 160, t, 0.35, BLU, seed=5, label="YOUR RECORDING", style="blue", at=0.85, land=(0.825, 350))
    lab(f, "VS", *place(cam, 540, 470, (0.72, 350)), t, 0.9, "dark", 50)


beat("b05", "MYSTERY", "studio_mint", [N("So why does it sound so *wrong* to *YOU*?", say="So why does it sound so wrong to you?")], b05, over=b05o,
     music="mystery", notes=dict(action="Thought bubble: YOUR VOICE (deep, full orange wave) VS YOUR RECORDING (thin blue wave)",
                                 camera="Close on him", sound="Pops, buzzer on 'wrong'"))


# ============================================================================= SCENE 3 — HOW YOU HEAR (sky studio → blueprint, curious)
def b06(T):
    w2 = T.w("two")
    keys = [K(0, H(C.present, chatter=1.0, facing=0.4)), K(w2, H(C.point_right, facing=0.4, arms=((-22, -12), (150, 160)), brow_raise=0.7), "back"),
            K(T.dur, H(C.point_right, facing=0.4, arms=((-22, -12), (150, 160))))]
    return dict(cam=[(0, 540, 940, 1.05), (w2, 540, 900, 1.15), (T.dur, 420, 860, 1.6)], hero=hero_track(keys),
                sfx=[(T.w("inner"), "whoosh", 0.4), (w2, "stamp", 0.6)])


def b06o(f, cam, t, T, S):
    speak_arcs(f, S["hero"], t, cam, WD.BLUE, 0)
    w2 = T.w("two")
    X, Y = hud(cam, 540, 380)
    lab(f, "2 PATHWAYS", X, Y, t, w2, "orange", 70)
    (hx, hy), _ = head_xy(S["hero"], t, cam)
    if t > T.w("inner"):
        u = WD.smooth((t - T.w("inner")) / 0.5)
        v = VS(f, hx, hy, 140, cam.z)
        v.ell(-34, 0, 22, 22, None, YEL, 5 * (0.5 + u))
        v.done()


beat("b06", "HOW YOU HEAR", "studio_sky", [N("When you speak, your voice reaches your inner ear through *TWO* different pathways.",
                                             say="When you speak, your voice reaches your inner ear through two different pathways.")],
     b06, over=b06o, music="curious",
     notes=dict(action="He talks (sound rings); his ear lights up; '2 PATHWAYS' — camera zooms into his ear", camera="Push into the ear",
                sound="Whoosh, stamp"))

ANAT = [("EAR CANAL", (250, 1060), (452, 870), "ears"), ("EARDRUM", (250, 720), (480, 866), "ears"),
        ("COCHLEA", (720, 800), (505, 880), "ears")]


def diag_cam(a, b, T):
    return [(0, *a), (T.dur, *b)]


def b07(T):
    wa = T.w("air")
    return dict(cam=diag_cam((560, 900, 1.05), (520, 900, 1.12), T), spread=1.0,
                sfx=[(wa, "whoosh", 0.6), (T.w("ears"), "pop", 0.5), (T.w("ears") + 0.35, "pop", 0.5), (T.w("ears") + 0.7, "ding", 0.5)])


def b07o(f, cam, t, T, S):
    wa = T.w("air")
    PR.head_diagram(f, cam, t, dict(show=WD.smooth(t / 0.3), air=wa - 0.3))
    lab(f, "AIR CONDUCTION", *hud(cam, 540, 230), t, wa, "blue", 56)
    if t > T.w("ears") - 0.2:
        ex, ey = cam.S(480, 866)
        r = (10 + 4 * math.sin(t * 40)) * cam.z
        v = VS(f, ex, ey, 30, 1.0)
        v.ell(0, 0, r * 0.5, r * 1.6, (255, 220, 160), INK, 2)
        v.done()
    for i, (txt, (lx, ly), (px, py), _) in enumerate(ANAT):
        at = T.w("ears") + 0.35 * i - 0.1
        if t < at:
            continue
        v = V(f, cam, px, py, 600, 1.0, alpha=WD.clip01((t - at) / 0.2))
        v.line([(lx - px, ly - py), (0, 0)], (255, 236, 170), 4)
        v.ell(0, 0, 8, 8, (255, 236, 170), None)
        kit.pill(v, lx - px, ly - py, txt, 34, (40, 84, 160))
        v.done()


beat("b07", "HOW YOU HEAR", "blueprint", [N("First, sound travels through the *air* into your *ears*.")], b07, over=b07o, music="curious",
     notes=dict(action="X-ray head on a blueprint: blue sound arcs leave the mouth, travel through the air into the ear canal; the eardrum vibrates; labels EAR CANAL, EARDRUM, COCHLEA",
                camera="Slow push", sound="Whoosh, label pops, ding"))


# ============================================================================= SCENE 4 — THE SECOND PATHWAY (blueprint, discovery)
def b08(T):
    return dict(cam=diag_cam((560, 1080, 1.25), (580, 1160, 1.45), T), spread=1.0,
                sfx=[(T.w("second"), "bass_drop", 0.6), (T.w("second") + 0.05, "riser", 0.3)])


def b08o(f, cam, t, T, S):
    PR.head_diagram(f, cam, t, dict(air=-3, cords=T.w("second") - 0.1))
    lab(f, "ROUTE #2", *hud(cam, 540, 260), t, T.w("second"), "orange", 70)


beat("b08", "SECOND PATHWAY", "blueprint", [N("But there's a *second* route.")], b08, over=b08o, music="discovery",
     notes=dict(action="Zoom to the throat: the vocal cords start buzzing", camera="Push down to the throat", sound="Bass drop, riser"))


def b09(T):
    wv, wb, wi = T.w("vibrations"), T.w("skull"), T.w("inner")
    return dict(cam=[(0, 580, 1100, 1.35), (wb, 520, 900, 1.12), (wi + 0.3, 500, 820, 1.08), (T.dur, 500, 800, 1.06)], spread=1.0,
                sfx=[(wv, "buzz", 0.5), (wb, "whoosh_up", 0.5), (wi, "ding", 0.7), (wi + 0.4, "sparkle", 0.5)])


def b09o(f, cam, t, T, S):
    wv, wb, wi = T.w("vibrations"), T.w("skull"), T.w("inner")
    PR.head_diagram(f, cam, t, dict(air=-3, cords=0, bone=wv, merge=wi))
    lab(f, "1. AIR CONDUCTION", *hud(cam, 540, 190), t, 0.05, "blue", 46)
    lab(f, "2. BONE CONDUCTION", *hud(cam, 540, 280), t, wb, "orange", 46)
    if t > wi + 0.2:                                   # both signals go on to the brain
        u = WD.clip01((t - wi - 0.2) / 0.6)
        brain_face(f, cam, 470, 640, 0.42 * pop(t, wi + 0.2), t, "happy")
        for k in range(3):
            q = ((t * 1.2 + k / 3) % 1) * u
            x, y = 505 + (470 - 505) * q, 880 + (680 - 880) * q
            X, Y = cam.S(x, y)
            v = VS(f, X, Y, 20, cam.z)
            v.ell(0, 0, 9, 9, (190, 140, 255), None)
            v.done()


beat("b09", "SECOND PATHWAY", "blueprint",
     [N("Vibrations from your *vocal cords* also travel through your *skull bones* directly to your *inner ear*.")], b09, over=b09o,
     music="discovery", notes=dict(action="Glowing orange vibrations travel from the vocal cords through the transparent skull to the cochlea; both pathways meet there and signals travel up to a little brain",
                                   camera="Follow the path up from the throat", sound="Buzz, rising whoosh, ding, sparkle"))


# ============================================================================= SCENE 5 — WHY IT SOUNDS DEEPER (lemon studio, drive)
def b10(T):
    keys = [K(0, H(C.present, chatter=1.0)), K(T.w("perceive"), H(C.think, look=(0.4, -1), brow_raise=0.6), "back"), K(T.dur, H(C.think, tilt=6))]
    return dict(cam=[(0, 540, 900, 1.12), (T.dur, 540, 900, 1.04)], hero=hero_track(keys), sfx=[(0.1, "whoosh", 0.4), (T.w("perceive"), "pop", 0.5)])


def b10o(f, cam, t, T, S):
    (hx, hy), _ = head_xy(S["hero"], t, cam)
    WD.sound_arcs(f, kit.IDCAM, hx + 60 * cam.z, hy, t, 160, WD.BLUE, 3, 1.0, 0.5 * cam.z)
    v = VS(f, hx, hy, 160, cam.z)
    for k in range(4):
        a = (t * 1.6 + k / 4) % 1
        v.ell(0, 90 - 120 * a, 6, 6, ORG, None)
    v.done()
    lab(f, "AIR + BONE", *hud(cam, 540, 330), t, T.w("change"), "dark", 60)


beat("b10", "DEEPER", "studio_lemon", [N("These two pathways change how you *perceive* your voice.")], b10, over=b10o, music="drive",
     notes=dict(action="Blue air rings loop to his ear while orange bone vibrations rise inside him: AIR + BONE", camera="Ease out", sound="Whoosh, pop"))


def b11(T):
    keys = [K(0, H(C.present, chatter=1.0, look=(0, -1))), K(T.E(0), H(C.confident, look=(0, -1)), "back"),
            K(T.w("deeper"), H(C.confident, lean=-6, brow_angle=0.6, mouth="smile", mouth_k=0.8), "back"), K(T.dur, H(C.confident, lean=-4))]
    return dict(cam=[(0, 540, 880, 1.1), (T.L(1), 540, 900, 1.16), (T.dur, 540, 900, 1.08)], hero=hero_track(keys),
                sfx=[(T.w("adds"), "bass_drop", 0.6), (T.w("deeper"), "impact", 0.4)])


def b11o(f, cam, t, T, S):
    u = WD.smooth((t - T.w("adds")) / 0.6) if t > T.w("adds") else 0.0
    vals = [0.25 + 0.6 * u, 0.3 + 0.55 * u, 0.42 + 0.3 * u, 0.5, 0.45, 0.4, 0.34, 0.28]
    vals = [v * (0.92 + 0.08 * math.sin(t * 7 + i)) for i, v in enumerate(vals)]
    X, Y = place(cam, 540, 430, (0.77, 440))
    k = hud_scale(cam)
    box = (X - 300 * k, Y - 150 * k, X + 300 * k, Y + 150 * k)
    WD.freq_bars(f, box, vals, ("LOW", "HIGH"), color=ORG)
    lab(f, "VOICE YOU HEAR", *place(cam, 540, 220, (0.77, 190)), t, 0.1, "orange", 52)
    lab(f, "DEEPER TO YOU", *place(cam, 540, 700, (0.23, 420)), t, T.w("deeper"), "dark", 60, rot=-4)


beat("b11", "DEEPER", "studio_lemon", [N("Bone conduction particularly adds *lower-frequency* vibrations,"),
                                       N("making your own voice sound *deeper* and *fuller*.")], b11, over=b11o, music="drive", gap=0.12,
     notes=dict(action="Frequency bars: the LOW end swells as bone conduction adds bass — VOICE YOU HEAR, DEEPER TO YOU", camera="Push in",
                sound="Bass drop, impact"))


def b12(T):
    keys = [K(0, H(C.talk_mic, x=380, facing=0.5)), K(T.dur, H(C.talk_mic, x=380, facing=0.5, tilt=4))]
    return dict(cam=[(0, 560, 940, 1.08), (T.dur, 580, 920, 1.14)], hero=hero_track(keys), sfx=[(0.0, "rec_on", 0.7), (0.9, "buzz", 0.5)])


def b12o(f, cam, t, T, S):
    PR.mic_stand(f, cam, 520, 1300, 1.0, glow=0.6)
    speak_arcs(f, S["hero"], t, cam, WD.BLUE, 0)
    wave(f, cam, 330, 380, 330, 150, t, 1.0, ORG, seed=2, label="VOICE YOU HEAR", style="orange", at=0.0, land=(0.8, 250))
    wave(f, cam, 760, 380, 330, 150, t, 0.35, BLU, seed=2, label="RECORDED VOICE", style="blue", at=0.3, land=(0.8, 500))
    X, Y = place(cam, 760, 560, (0.8, 640))
    v = VS(f, X, Y, 120, hud_scale(cam))
    v.ell(-60, 0, 14, 14, ORG, None)
    v.text(20, 0, "bone", 34, ORG, WD.FONT_XB)
    v.done()
    WD.mark(f, "x", X - 20 * hud_scale(cam), Y, t, 0.9, size=int(40 * hud_scale(cam)))
    lab(f, "DIFFERENT IN RECORDINGS", *place(cam, 540, 200, (0.25, 160)), t, 1.0, "blue", 48)


beat("b12", "DEEPER", "studio_lemon", [], b12, over=b12o, music="drive", pad=2.0,
     notes=dict(action="Dramatic pause: he speaks into a microphone — it only catches the airborne sound (bone pathway crossed out). VOICE YOU HEAR vs RECORDED VOICE side by side",
                camera="Slow push", sound="Record beep, buzzer on the crossed-out bone route"))


# ============================================================================= SCENE 6 — THE BRAIN EXPECTS SOMETHING ELSE (blueprint, stakes)
def b13(T):
    keys = [K(0, H(C.stand, look=(0, -0.2))), K(T.w("another"), H(C.point_right, arms=((-22, -12), (150, 160)), brow_raise=0.8), "back"),
            K(T.dur, H(C.point_right, arms=((-22, -12), (150, 160))))]
    return dict(cam=[(0, 540, 900, 1.05), (T.dur, 540, 840, 1.7)], hero=hero_track(keys), sfx=[(0.0, "whoosh_up", 0.5), (T.w("reason"), "stamp", 0.6)])


def b13o(f, cam, t, T, S):
    lab(f, "REASON #2", *hud(cam, 540, 300), t, T.w("reason"), "orange", 70)


beat("b13", "BRAIN", "studio_lilac", [N("But there's another *reason*.")], b13, over=b13o, music="stakes",
     notes=dict(action="He holds up a finger: REASON #2 — fast zoom into his head", camera="Fast push into his head", sound="Rising whoosh, stamp"))


def b14(T):
    return dict(cam=[(0, 540, 760, 1.18), (T.dur, 540, 780, 1.08)], sfx=[(T.w("used"), "chime", 0.5), (T.w("both"), "pop", 0.5)])


def b14o(f, cam, t, T, S):
    head_xray(f, cam, 540, 760, 330)
    brain_face(f, cam, 540, 740, 1.6 * pop(t, 0.0, 0.4), t, "happy" if t > T.w("used") else "neutral")
    wave(f, cam, 540, 1260, 560, 150, t, 0.9, (170, 120, 240), seed=4, label="FAMILIAR", style="green", at=T.w("both"))
    if t > T.w("both") + 0.3:
        X, Y = hud(cam, 840, 1180)
        WD.mark(f, "check", X, Y, t, T.w("both") + 0.3, size=int(46 * hud_scale(cam)))


beat("b14", "BRAIN", "blueprint", [N("Your brain is *used to* hearing your voice through *both* pathways.")], b14, over=b14o, music="stakes",
     notes=dict(action="X-ray of his giant head: a smiling brain inside with its familiar (air + bone) sound pattern — check",
                camera="Gentle drift", sound="Chime, pop"))


def b15(T):
    wr, wu = T.w("removes"), T.w("unfamiliar")
    return dict(cam=[(0, 540, 780, 1.08), (wr, 540, 800, 1.12), (wu, 540, 820, 1.2), (T.dur, 540, 820, 1.24)],
                sfx=[(T.w("recording"), "rec_on", 0.6), (wr, "glass", 0.3), (wu, "alarm", 0.5), (wu + 0.2, "wahwah", 0.25)])


def b15o(f, cam, t, T, S):
    wr, wu = T.w("removes"), T.w("unfamiliar")
    head_xray(f, cam, 540, 760, 330)
    mood = "confused" if t > wr else "happy"
    brain_face(f, cam, 540, 740, 1.6, t, mood, scratch=1.0 if t > wu else 0.0)
    wave(f, cam, 300, 1260, 400, 140, t, 0.9, (170, 120, 240), seed=4, label="EXPECTED", style="green", at=0.0)
    wave(f, cam, 780, 1260, 400, 140, t, 0.3, BLU, seed=11, label="ACTUAL", style="blue", at=T.w("recording"))
    if t > wr:
        X, Y = hud(cam, 540, 1260)
        v = VS(f, X, Y, 70, hud_scale(cam) * pop(t, wr))
        v.poly([(0, -50), (46, 32), (-46, 32)], YEL, INK, 6)
        v.text(0, 8, "!", 54, INK)
        v.done()
    lab(f, "EXPECTED vs ACTUAL", *hud(cam, 540, 180), t, wr, "red", 52)


beat("b15", "BRAIN", "blueprint", [N("When a recording removes that familiar combination, the result feels *unfamiliar*.")], b15, over=b15o,
     music="stakes", notes=dict(action="A recording plays: the patterns don't match (EXPECTED vs ACTUAL, warning sign); the brain gets confused and scratches its head",
                                camera="Creeping push-in", sound="Record beep, glassy hit, alarm, sad trombone"))


# ============================================================================= SCENE 7 — THE PSYCHOLOGICAL TRAP (peach, quirky)
def b16(T):
    keys = [K(0, H(C.phone_ear, look=(0.3, 0.2))), K(T.w("worse"), H(C.phone_record, eye_size=1.3, brow_angle=-0.8, look=(0.6, 0.3)), "back"),
            K(T.dur, H(C.phone_record, eye_size=1.3, brow_angle=-0.8, look=(0.6, 0.3), tilt=-6))]
    return dict(cam=[(0, 540, 900, 1.05), (T.dur, 540, 880, 1.2)], hero=hero_track(keys),
                sfx=[(0.0, "click", 0.6), (T.w("worse"), "bass_drop", 0.6)])


def b16o(f, cam, t, T, S):
    wave(f, cam, 540, 330, 620, 130, t, 0.6, BLU, seed=6, progress=WD.clip01(t / T.dur), at=0.0, miny=190)
    lab(f, "REPLAY #47", *hud(cam, 540, 220), t, 0.2, "dark", 44)


beat("b16", "TRAP", "studio_peach", [N("And then something even *worse* happens.")], b16, over=b16o, music="quirky",
     notes=dict(action="He replays the voice note (REPLAY #47) with a suspicious squint", camera="Push in", sound="Click, bass drop"))


def b17(T):
    keys = [K(0, H(C.phone_record, look=(0.6, 0.3))), K(T.w("analyzing"), H(C.think, look=(0.4, -0.6), eye_size=1.4, brow_angle=-0.6), "back"),
            K(T.dur, H(C.think, look=(0.4, -0.6), eye_size=1.4))]
    return dict(cam=[(0, 540, 860, 1.25), (T.dur, 540, 840, 1.45)], hero=hero_track(keys),
                sfx=[(T.w("analyzing"), "on_air", 0.8), (T.w("analyzing") + 0.1, "ticks", 0.6)])


def b17o(f, cam, t, T, S):
    (hx, hy), _ = head_xy(S["hero"], t, cam)
    if t > T.w("analyzing") - 0.2:
        u = WD.smooth((t - T.w("analyzing") + 0.2) / 0.35)
        PR.magnifier(f, hx + 40 * cam.z, hy - 10 * cam.z + 200 * (1 - u), 60 * cam.z)
    labh(f, cam, "OVERTHINKING MODE: ON", 540, 260, t, T.w("analyzing"), "red", 52, rot=-3)


beat("b17", "TRAP", "studio_peach", [N("You start *analyzing* yourself.")], b17, over=b17o, music="quirky",
     notes=dict(action="A magnifying glass swings up in front of his face: OVERTHINKING MODE: ON", camera="Push in", sound="Switch-on click, fast ticking"))

FLAWS = [("pronunciation", "\"ex-PRESS-o\"", 0.12), ("accent", "ACCENT?!", 0.37), ("pauses", "...uhh...", 0.62), ("laugh", "HEH-HEH", 0.87)]


def b18(T):
    keys = [K(0, H(C.think, look=(0, -1)))]
    for i, (w, _, _) in enumerate(FLAWS):
        keys.append(K(T.w(w) + 0.05, H(C.cringe if i >= 2 else C.confused, lean=-3 * i, eye_size=1.2), "back"))
    keys.append(K(T.dur, H(C.cringe, lean=-10, yoff=-6)))
    return dict(cam=[(0, 540, 880, 1.08), (T.dur, 540, 900, 1.16)], hero=hero_track(keys),
                sfx=[(T.w(w), "buzz", 0.4) for w, _, _ in FLAWS] + [(T.w("laugh") + 0.1, "heartbeat", 0.7)])


def b18o(f, cam, t, T, S):
    X, Y = place(cam, 540, 380, miny=250)
    k = hud_scale(cam)
    WD.waveform(f, (X - 440 * k, Y - 90 * k, X + 440 * k, Y + 90 * k), t, thick=0.6, color=BLU, seed=8, bg=(255, 255, 255, 240))
    for i, (w, txt, pos) in enumerate(FLAWS):
        tw = T.w(w)
        if t < tw:
            continue
        cx = X - 440 * k + 880 * k * pos
        u = pop(t, tw, 0.3)
        v = VS(f, cx, Y, 120, k)
        v.ell(0, 0, 70 * u, 100 * u, None, RED, 7)
        v.done()
        lab(f, txt, cx, Y + (150 if i % 2 else -150) * k, t, tw + 0.05, "light", 34)


beat("b18", "TRAP", "studio_peach", [N("Your *pronunciation*, your *accent*, your *pauses*, even that awkward *laugh*.")], b18, over=b18o,
     music="quirky", gap=0.12,
     notes=dict(action="The voice-note waveform as 'evidence': red circles slam around each flaw — pronunciation, accent, pauses, nervous laugh; he cringes more each time",
                camera="Slow push", sound="Buzzers per flaw, comedic heartbeat"))


def b19(T):
    wo = T.w("other")
    keys = [K(0, H(C.cringe, x=540)), K(T.dur, H(C.cringe, x=540, tilt=8))]
    fr = [npc([K(0, H(C.stand, x=250, costume="friend", facing=0.3, happy_eyes=1.0, mouth="smile", mouth_k=0.8, chatter=0.0)),
               K(T.dur, H(C.stand, x=250, costume="friend", facing=0.3, happy_eyes=1.0, mouth="smile", mouth_k=0.8, tilt=8))], seed=4),
          npc([K(0, H(C.cross_arms, x=830, costume="pal", facing=-0.3, happy_eyes=1.0, mouth="smile", mouth_k=0.6)),
               K(T.dur, H(C.cross_arms, x=830, costume="pal", facing=-0.3, happy_eyes=1.0, mouth="smile", mouth_k=0.6, tilt=-6))], seed=6)]
    return dict(cam=[(0, 540, 900, 1.3), (wo, 540, 940, 1.0), (T.dur, 540, 940, 0.98)], hero=hero_track(keys), extras=fr,
                sfx=[(wo, "whoosh", 0.4), (T.w("never"), "ding", 0.4)])


def b19o(f, cam, t, T, S):
    wo = T.w("other")
    (hx, hy), _ = head_xy(S["hero"], t, cam)
    for k in range(3):                                   # overthinking swirl
        a = t * 4 + k * 2.1
        WD.mark(f, "?", hx + math.cos(a) * 90 * cam.z, hy - 120 * cam.z + math.sin(a) * 30 * cam.z, t, 0, size=int(22 * cam.z))
    if t > wo:
        for fr in S["extras"]:
            (fx, fy), _ = head_xy(fr, t, cam)
            WD.mark(f, "check", fx, fy - 110 * cam.z / 1.0, t, wo + 0.2, size=int(26 * cam.z))
        lab(f, "THEY DIDN'T NOTICE", *hud(cam, 540, 260), t, T.w("never"), "green", 54)


beat("b19", "TRAP", "studio_peach", [N("You notice things other people might *never* notice.")], b19, over=b19o, music="quirky",
     notes=dict(action="Close on him spiraling with question marks — pull back: his friends are relaxed and smiling, they didn't notice anything",
                camera="Pull back to reveal the friends", sound="Whoosh, ding"))


# ============================================================================= SCENE 8 — THE REVELATION (teal studio, emotional)
def b20(T):
    keys = [K(0, H(C.stand, x=360, facing=0.5, look=(1, 0))), K(T.dur, H(C.think, x=360, facing=0.5, look=(1, 0)))]
    return dict(cam=[(0, 560, 900, 1.15), (T.dur, 580, 900, 1.08)], hero=hero_track(keys), sfx=[(0.0, "chime", 0.5)])


def b20o(f, cam, t, T, S):
    mirror(f, cam, 760, 1300, 1.0, S["hero"], t)


beat("b20", "REVELATION", "studio_teal", [N("But here's what you need to *understand*.")], b20, over=b20o, music="emotional",
     notes=dict(action="Calm: he stands in front of a mirror, looking at himself", camera="Slow ease", sound="Soft chime"))


def b21(T):
    keys = [K(0, H(C.think, x=360, facing=0.5, look=(1, 0))), K(T.w("bad"), H(C.stand, x=360, facing=0.5, look=(1, -0.3), brow_raise=0.6), "back"),
            K(T.dur, H(C.stand, x=360, facing=0.5, look=(1, -0.3)))]
    return dict(cam=[(0, 560, 880, 1.08), (T.dur, 560, 880, 1.14)], hero=hero_track(keys), sfx=[(T.w("isn't"), "deflate", 0.4)])


def b21o(f, cam, t, T, S):
    mirror(f, cam, 760, 1300, 1.0, S["hero"], t)
    calm = WD.clip01((t - T.w("isn't")) / 0.8)
    col = tuple(int(a + (b - a) * calm) for a, b in zip(RED, BLU))
    X, Y = place(cam, 540, 330, miny=250)
    k = hud_scale(cam)
    jit = 8 * (1 - calm) * math.sin(t * 40)
    WD.waveform(f, (X - 380 * k + jit, Y - 90 * k, X + 380 * k + jit, Y + 90 * k), t, thick=0.5 + 0.2 * calm, color=col, seed=6,
                bg=(255, 255, 255, 235))
    if calm < 0.5:
        kit.red_vignette(f, 0.4 * (1 - 2 * calm))
    lab(f, "NOT BAD", *place(cam, 540, 190, (0.5, 110)), t, T.w("bad"), "green", 60)


beat("b21", "REVELATION", "studio_teal", [N("Your recorded voice isn't necessarily *bad*.")], b21, over=b21o, music="emotional",
     notes=dict(action="His recorded waveform beside him: the scary red shaking fades to a calm blue — NOT BAD", camera="Slow push", sound="Soft deflate"))


def b22(T):
    keys = [K(0, H(C.stand, look=(0, -0.6))), K(T.w("familiar"), H(C.present, brow_raise=0.5, mouth="smile", mouth_k=0.5), "back"),
            K(T.dur, H(C.present, tilt=5, mouth="smile", mouth_k=0.5))]
    return dict(cam=[(0, 540, 900, 1.12), (T.dur, 540, 900, 1.04)], hero=hero_track(keys), sfx=[(T.w("familiar"), "ding", 0.6)])


def b22o(f, cam, t, T, S):
    wf = T.w("familiar")
    X, Y = place(cam, 540, 420, (0.25, 430))
    k = hud_scale(cam)
    lab(f, "UNFAMILIAR", X, Y - 120 * k, t, T.w("version"), "blue", 64)
    if t > wf:
        neq(f, X, Y, k * pop(t, wf, 0.3))
    lab(f, "BAD", X, Y + 120 * k, t, wf + 0.15, "red", 64)


beat("b22", "REVELATION", "studio_teal", [N("It's simply a version of your voice that you're less *familiar* with.")], b22, over=b22o, music="emotional",
     notes=dict(action="Big statement card: UNFAMILIAR ≠ BAD (the ≠ is drawn)", camera="Ease out", sound="Ding"))


def b23(T):
    keys = [K(0, H(C.present, x=540, chatter=1.0, look=(-0.6, 0))), K(T.w("closer"), H(C.confused, x=540, look=(0.6, 0)), "back"),
            K(T.w("along"), H(C.stand, x=540, happy_eyes=1.0, mouth="smile", mouth_k=1.0), "back"),
            K(T.dur, H(C.stand, x=540, happy_eyes=1.0, mouth="smile", mouth_k=1.0, tilt=6))]
    fr = [npc([K(0, H(C.stand, x=250, costume="friend", facing=0.4, look=(1, 0), alpha=0.0)),
               K(0.3, H(C.stand, x=250, costume="friend", facing=0.4, look=(1, 0), happy_eyes=1.0, mouth="smile", mouth_k=0.8)),
               K(T.dur, H(C.wave, x=250, costume="friend", facing=0.4, k=0.5))], seed=4),
          npc([K(0, H(C.stand, x=830, costume="pal", facing=-0.4, look=(-1, 0), alpha=0.0)),
               K(0.45, H(C.stand, x=830, costume="pal", facing=-0.4, look=(-1, 0), happy_eyes=1.0, mouth="smile", mouth_k=0.8)),
               K(T.dur, H(C.stand, x=830, costume="pal", facing=-0.4, happy_eyes=1.0, mouth="smile", mouth_k=1.0, tilt=-6))], seed=6)]
    return dict(cam=[(0, 540, 940, 1.04), (T.dur, 540, 920, 1.12)], hero=hero_track(keys), extras=fr,
                sfx=[(0.3, "pop", 0.5), (0.45, "pop", 0.5), (T.w("along"), "sparkle", 0.6)])


def b23o(f, cam, t, T, S):
    for fr in S["extras"]:
        (fx, fy), (wx, wy) = head_xy(fr, t, cam)
        if t > 0.5:
            WD.sound_arcs(f, kit.IDCAM, fx + (60 if fx < f.width / 2 else -60) * cam.z, fy, t, 0 if fx < f.width / 2 else 180,
                          WD.BLUE, 2, 1.0, 0.4 * cam.z, 0.7)
    if t > T.w("along"):
        _, (wx, wy) = head_xy(S["hero"], t, cam)
        kit.hearts(f, cam, wx, wy - 40, t, T.w("along"), every=0.3, n=4)
    lab(f, "THIS IS YOUR REAL VOICE", *hud(cam, 540, 260), t, T.w("closer"), "dark", 46)


beat("b23", "REVELATION", "studio_teal", [N("Other people have been hearing something much closer to that version *all along*.")], b23, over=b23o,
     music="emotional", notes=dict(action="His friends appear and listen naturally; he's confused, then relieved and smiling; hearts",
                                   camera="Slow push", sound="Pops, sparkle"))


# ============================================================================= SCENE 9 — THE ENDING (coral studio, uplift)
def b24(T):
    keys = [K(0, H(C.phone_record, look=(0.6, 0.3), brow_angle=-0.3)), K(T.dur, H(C.phone_record, look=(0.6, 0.3), tilt=-4))]
    return dict(cam=[(0, 540, 880, 1.1), (T.dur, 540, 880, 1.2)], hero=hero_track(keys),
                sfx=[(0.1, "rec_on", 0.6), (T.w("remember"), "rec_off", 0.5)])


def b24o(f, cam, t, T, S):
    X, Y = hud(cam, 800, 560)
    WD.phone_ui(f, X, Y, t, "record", 0.55 * hud_scale(cam), rec_time=t, contact="Alex")


beat("b24", "ENDING", "studio_coral", [N("So next time you *cringe* at your voice note, remember:")], b24, over=b24o, music="uplift",
     notes=dict(action="He records another voice note", camera="Push in", sound="Record beep"))


def b25(T):
    wh = T.w("hate")
    keys = [K(0, H(C.phone_ear, eye_size=1.3, brow_raise=0.8, mouth="flat", mouth_k=0.6)),
            K(wh, H(C.phone_ear, eye_size=1.2, brow_raise=0.4, mouth="flat", mouth_k=0.5)),
            K(wh + 0.3, H(C.confused, happy_eyes=1.0, mouth="smile", mouth_k=0.6, prop="phone"), "back"),
            K(T.dur, H(C.confused, happy_eyes=1.0, mouth="smile", mouth_k=0.8, prop="phone", tilt=10))]
    return dict(cam=[(0, 540, 880, 1.2), (T.dur, 540, 900, 1.1)], hero=hero_track(keys), sfx=[(0.0, "click", 0.6), (wh + 0.3, "pop", 0.5)])


def b25o(f, cam, t, T, S):
    (hx, hy), _ = head_xy(S["hero"], t, cam)
    if t < T.w("hate") + 0.2:
        v = VS(f, hx + 60 * cam.z, hy - 40 * cam.z, 30, cam.z)
        v.poly([(0, -14), (8, 2), (0, 9), (-8, 2)], (120, 196, 255), INK, 2.5)
        v.done()
    lab(f, "*shrug*", *hud(cam, 540, 300), t, T.w("hate") + 0.3, "light", 50)


beat("b25", "ENDING", "studio_coral", [N("maybe you don't *hate* your voice.")], b25, over=b25o, music="uplift",
     notes=dict(action="He plays it back — a nervous sweat drop... then he shrugs and smiles", camera="Ease out", sound="Click, pop"))


def b26(T):
    wu = T.w("used")
    keys = [K(0, H(C.confused, happy_eyes=1.0, mouth="smile", mouth_k=0.8, prop="phone")),
            K(wu, H(C.phone_record, happy_eyes=1.0, mouth="smile", mouth_k=1.0, look=(0.6, 0.3)), "back"),
            K(T.dur, H(C.excited, prop="phone", happy_eyes=1.0), "back")]
    return dict(cam=[(0, 540, 900, 1.08), (T.dur, 540, 880, 1.16)], hero=hero_track(keys),
                sfx=[(T.w("hearing"), "send", 0.8), (T.dur - 0.2, "chime", 0.6)])


def b26o(f, cam, t, T, S):
    if t > T.w("hearing"):
        (hx, hy), _ = head_xy(S["hero"], t, cam)
        PR.burst(f, hx + 120 * cam.z, hy, t, T.w("hearing"), (255, 140, 40))
    lab(f, "SENT!", *hud(cam, 540, 300), t, T.w("hearing") + 0.05, "orange", 64)


beat("b26", "ENDING", "studio_coral", [N("Maybe you're just not *used* to hearing it.")], b26, over=b26o, music="uplift",
     notes=dict(action="Smiling, he taps SEND with confidence and jumps", camera="Slight push", sound="Send whoosh, chime"))


def b27(T):
    return dict(cam=[(0, 540, 960, 1.0), (T.dur, 540, 960, 1.0)], sfx=[(0.1, "ding", 0.6)])


def b27o(f, cam, t, T, S):
    X, Y = hud(cam, 540, 860)
    s = 1.12 * hud_scale(cam)
    WD.phone_ui(f, X, Y, t, "sent", s, contact="Alex")
    lab(f, "VOICE MESSAGE SENT", X, Y + 520 * s, t, 0.1, "green", 50)


beat("b27", "ENDING", "studio_coral", [], b27, over=b27o, music="uplift", pad=1.6,
     notes=dict(action="Close-up of the phone: VOICE MESSAGE SENT", camera="Hold", sound="Ding"))
