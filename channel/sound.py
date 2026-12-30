"""
Audio for the channel: Kokoro voices, word timestamps (Whisper), voice effects,
generated (copyright-free) music cues, synthesized sound effects and the final mix.
"""
import hashlib
import json
import math
import os
import re
import numpy as np
import soundfile as sf
from scipy import signal

SR = 48000
HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, "build", "tts")
os.makedirs(CACHE, exist_ok=True)
KOKORO_DIR = os.environ.get("KOKORO_DIR") or next((d for d in (os.path.expanduser("~/.cache/kokoro"),
                            "/tmp/claude-0/s/724128305494/scratchpad/kokoro") if os.path.exists(d)), os.path.expanduser("~/.cache/kokoro"))
# Narrator chosen by the creator for new videos (from episode 3 on): Fenrir — deeper, calm storyteller.
VOICES = {"N": ("am_fenrir", 1.02), "C": ("am_puck", 1.04), "M": ("af_heart", 1.0), "F": ("am_liam", 1.05)}

_kok = None
_whisper = None


def kokoro():
    global _kok
    if _kok is None:
        from kokoro_onnx import Kokoro
        _kok = Kokoro(os.path.join(KOKORO_DIR, "kokoro-v1.0.onnx"), os.path.join(KOKORO_DIR, "voices-v1.0.bin"))
    return _kok


def resample(a, sr_in, sr_out=SR):
    if sr_in == sr_out:
        return a.astype(np.float32)
    g = math.gcd(sr_in, sr_out)
    return signal.resample_poly(a, sr_out // g, sr_in // g).astype(np.float32)


def tts(voice_key, text, speed=None):
    voice, sp = VOICES[voice_key]
    sp = speed or sp
    key = hashlib.md5(f"{voice}|{sp}|{text}".encode()).hexdigest()[:14]
    path = os.path.join(CACHE, key + ".wav")
    if not os.path.exists(path):
        a, sr = kokoro().create(text, voice=voice, speed=sp, lang="en-us")
        sf.write(path, a, sr)
    a, sr = sf.read(path, dtype="float32")
    idx = np.nonzero(np.abs(a) > 0.008)[0]
    if len(idx):
        a = a[max(0, idx[0] - int(PREROLL * sr)): idx[-1] + int(0.09 * sr)]
    a = resample(a, sr)
    return a / max(0.05, np.abs(a).max()) * 0.9


def _norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower())


NUM_WORDS = {"1966": "nineteen sixty six", "1977": "nineteen seventy seven", "2013": "twenty thirteen"}


def align(audio, display_text):
    """Word timings for display_text, from Whisper word timestamps on the generated audio."""
    global _whisper
    key = hashlib.md5((display_text + str(len(audio))).encode()).hexdigest()[:14]
    path = os.path.join(CACHE, key + ".align.json")
    words = [w for w in display_text.replace("*", "").split()]
    if os.path.exists(path):
        return json.load(open(path))
    if _whisper is None:
        from faster_whisper import WhisperModel
        _whisper = WhisperModel("base.en", device="cpu", compute_type="int8")
    a16 = resample(audio, SR, 16000)
    segs, _ = _whisper.transcribe(a16, beam_size=1, word_timestamps=True, language="en")
    heard = [(w.word, w.start, w.end) for s in segs for w in (s.words or [])]
    # expand display words into the tokens they are spoken as (e.g. 1966 -> nineteen sixty six)
    tokens, owner = [], []
    for i, w in enumerate(words):
        n = _norm(w)
        for tkn in NUM_WORDS.get(n, n).split():
            tokens.append(tkn)
            owner.append(i)
    import difflib
    hn = [_norm(h[0]) for h in heard]
    sm = difflib.SequenceMatcher(a=tokens, b=hn, autojunk=False)
    t_start = [None] * len(words)
    t_end = [None] * len(words)
    for blk in sm.get_matching_blocks():
        for k in range(blk.size):
            i = owner[blk.a + k]
            h = heard[blk.b + k]
            t_start[i] = h[1] if t_start[i] is None else min(t_start[i], h[1])
            t_end[i] = h[2] if t_end[i] is None else max(t_end[i], h[2])
    total = len(audio) / SR
    known = [i for i in range(len(words)) if t_start[i] is not None]
    for i in range(len(words)):
        if t_start[i] is None:
            prev = max([k for k in known if k < i], default=None)
            nxt = min([k for k in known if k > i], default=None)
            a0 = t_end[prev] if prev is not None else 0.0
            a1 = t_start[nxt] if nxt is not None else total
            gap = [k for k in range(len(words)) if (prev is None or k > prev) and (nxt is None or k < nxt)]
            pos = gap.index(i)
            step = (a1 - a0) / max(1, len(gap))
            t_start[i], t_end[i] = a0 + pos * step, a0 + (pos + 1) * step
    res = [[words[i], float(t_start[i]), float(t_end[i])] for i in range(len(words))]
    json.dump(res, open(path, "w"))
    return res


def envelope(a, fps=60):
    hop = SR // fps
    n = max(1, len(a) // hop)
    rms = np.sqrt(np.mean(a[: n * hop].reshape(n, hop) ** 2, axis=1))
    return np.clip(rms / max(np.percentile(rms, 92), 1e-4), 0, 1)


# ----------------------------------------------------------------------------- voice effects
def fx_inner(a):
    """Roughly how you hear yourself: extra low end (bone conduction) and a softer top."""
    b, aa = signal.butter(2, 320 / (SR / 2), "low")
    low = signal.lfilter(b, aa, a)
    b2, a2 = signal.butter(2, 7000 / (SR / 2), "low")
    out = signal.lfilter(b2, a2, a + 1.35 * low)
    return (out / max(1e-6, np.abs(out).max()) * 0.9).astype(np.float32)


def fx_recorded(a):
    """Roughly a phone recording: thin, band-limited, slightly compressed."""
    b, aa = signal.butter(4, [330 / (SR / 2), 3900 / (SR / 2)], "band")
    out = signal.lfilter(b, aa, a)
    out = np.tanh(out * 2.2) / np.tanh(2.2)
    out += np.random.default_rng(3).normal(0, 0.004, len(out))
    return (out / max(1e-6, np.abs(out).max()) * 0.85).astype(np.float32)


# ----------------------------------------------------------------------------- music
def mtof(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def _add(buf, at, sig, pan=0.0, g=1.0):
    s = int(at * SR)
    if s >= buf.shape[0] or s + len(sig) <= 0:
        return
    if s < 0:
        sig = sig[-s:]
        s = 0
    e = min(buf.shape[0], s + len(sig))
    l, r = math.cos((pan + 1) * math.pi / 4), math.sin((pan + 1) * math.pi / 4)
    buf[s:e, 0] += sig[: e - s] * g * l * 1.414
    buf[s:e, 1] += sig[: e - s] * g * r * 1.414


def _t(d):
    return np.arange(int(d * SR)) / SR


def piano(f, dur, vel):
    x = _t(dur)
    out = np.zeros_like(x)
    for h, amp in ((1, 1.0), (2, 0.42), (3, 0.2), (4, 0.1), (5, 0.05)):
        out += amp * np.sin(2 * np.pi * f * h * x * (1 + 0.0004 * h)) * np.exp(-x * (1.1 + 0.55 * h))
    return out * np.minimum(1, x / 0.004) * vel


def epiano(f, dur, vel):
    x = _t(dur)
    car = np.sin(2 * np.pi * f * x + 1.3 * np.exp(-x * 5) * np.sin(2 * np.pi * f * x))
    return car * np.minimum(1, x / 0.005) * np.exp(-x * 1.4) * vel


def pluck(f, dur, vel):
    x = _t(dur)
    s = np.sin(2 * np.pi * f * x) + 0.35 * np.sin(2 * np.pi * 4 * f * x) * np.exp(-x * 14)
    return s * np.minimum(1, x / 0.002) * np.exp(-x * 7) * vel


def bell(f, dur, vel):
    x = _t(dur)
    s = np.sin(2 * np.pi * f * x + 2.0 * np.exp(-x * 3) * np.sin(2 * np.pi * f * 3.5 * x))
    return s * np.minimum(1, x / 0.003) * np.exp(-x * 2.2) * vel


def pad(freqs, dur, vel, bright=0.3):
    x = _t(dur)
    out = np.zeros_like(x)
    for f in freqs:
        for det in (-0.35, 0.35):
            out += np.sin(2 * np.pi * (f + det) * x) + bright * np.sin(2 * np.pi * 2 * (f + det) * x + 0.6)
    env = np.clip(np.minimum(x / 0.9, (dur - x) / 0.9), 0, 1)
    return out * env * vel / len(freqs)


def kick(vel):
    x = _t(0.28)
    return np.sin(2 * np.pi * np.cumsum(42 + 80 * np.exp(-x * 32)) / SR) * np.exp(-x * 13) * vel


def hat(vel, rng):
    x = _t(0.05)
    n = rng.normal(0, 1, len(x))
    n = n - np.convolve(n, np.ones(4) / 4, "same")
    return n * np.exp(-x * 90) * vel


def brush(vel, rng):
    x = _t(0.16)
    return np.convolve(rng.normal(0, 1, len(x)), np.ones(10) / 10, "same") * np.exp(-x * 22) * vel


def clap(vel, rng):
    x = _t(0.18)
    n = rng.normal(0, 1, len(x))
    b, a = signal.butter(2, [900 / (SR / 2), 4200 / (SR / 2)], "band")
    n = signal.lfilter(b, a, n)
    env = np.exp(-x * 26) + 0.6 * np.exp(-np.clip(x - 0.012, 0, None) * 40) * (x > 0.012)
    return n * env * vel


def synth_bass(f, dur, vel, bright=0.5):
    """Short saw-like bass note (a few harmonics), punchy decay."""
    x = _t(dur)
    out = np.zeros_like(x)
    for h in range(1, 6):
        out += np.sin(2 * np.pi * f * h * x) / h * (bright ** (h - 1))
    return out * np.minimum(1, x / 0.004) * np.exp(-x * (9.0 / max(0.05, dur))) * vel


def square(f, dur, vel, duty=0.5, vib=0.0, decay=3.0):
    x = _t(dur)
    ph = f * x + (vib * np.sin(2 * np.pi * 5.5 * x) * x if vib else 0)
    w = np.where((ph % 1.0) < duty, 1.0, -1.0) * 0.5
    env = np.minimum(1, x / 0.004) * np.exp(-x * decay) * np.minimum(1, (dur - x) / 0.01 + 0.0)
    return (w * env * vel).astype(np.float32)


def tri(f, dur, vel):
    x = _t(dur)
    w = 2 * np.abs(2 * ((f * x) % 1.0) - 1) - 1
    env = np.minimum(1, x / 0.004) * np.minimum(1, np.maximum(0, (dur - x) / 0.02))
    return (w * env * vel).astype(np.float32)


def nz(vel, rng, dur=0.08, decay=40):
    x = _t(dur)
    n = np.repeat(rng.choice([-1.0, 1.0], len(x) // 8 + 1), 8)[: len(x)]   # gritty 8-bit noise
    return (n * np.exp(-x * decay) * vel).astype(np.float32)


def chip_kick(vel):
    x = _t(0.14)
    f = 160 * np.exp(-x * 30) + 45
    return (np.where(np.sin(2 * np.pi * np.cumsum(f) / SR) > 0, 1.0, -1.0) * 0.5 * np.exp(-x * 22) * vel).astype(np.float32)


def stab(freqs, dur, vel):
    x = _t(dur)
    out = np.zeros_like(x)
    for f in freqs:
        for det in (-1.5, 0, 1.5):
            out += np.sin(2 * np.pi * (f + det) * x) + 0.3 * np.sin(2 * np.pi * 2 * (f + det) * x)
    return out * np.minimum(1, x / 0.003) * np.exp(-x * 9) * vel / len(freqs)


PREROLL = 0.015                # silence kept before speech (raise to keep soft first consonants like 'f')
MUSIC_GAIN = 0.11              # music level under the voice (episodes may raise it)

CUES = {
    # name: (bpm, chords (midi), style)
    "drive":     (122, [[60, 64, 67, 72], [55, 59, 62, 67], [57, 60, 64, 69], [53, 57, 60, 65]], "drive"),
    "quirky":    (128, [[62, 65, 69, 72], [60, 64, 67, 70], [58, 62, 65, 69], [57, 61, 64, 67]], "quirky"),
    "stakes":    (84, [[57, 60, 64, 69], [53, 57, 60, 65], [55, 59, 62, 67], [52, 56, 59, 64]], "stakes"),
    "horror":    (60, [[45, 46, 52, 58], [44, 45, 51, 57], [45, 48, 51, 56], [43, 44, 50, 56]], "horror"),
    "noirjazz":  (112, [[57, 60, 64, 67], [62, 65, 69, 72], [55, 59, 62, 65], [52, 56, 59, 62]], "noirjazz"),
    "funk":      (108, [[62, 65, 69, 72], [67, 71, 74, 77], [60, 64, 67, 70], [62, 66, 69, 72]], "funk"),
    "thriller_b": (128, [[62, 65, 69, 74], [58, 62, 65, 70], [60, 64, 67, 72], [57, 61, 64, 69]], "thriller"),
    "thriller_c": (104, [[64, 67, 71, 76], [60, 64, 67, 72], [62, 66, 69, 74], [59, 63, 66, 71]], "thriller"),
    "darkdrive": (122, [[57, 60, 64, 69], [53, 57, 60, 65], [55, 59, 62, 67], [52, 56, 59, 64]], "drive"),
    "thriller":  (116, [[57, 60, 64, 69], [53, 57, 60, 65], [50, 53, 57, 62], [52, 56, 59, 64]], "thriller"),
    "mystery":   (70, [[57, 60, 64, 71], [53, 57, 60, 64], [50, 53, 57, 64], [52, 56, 59, 62]], "mystery"),
    "curious":   (96, [[60, 64, 67, 71], [62, 66, 69, 72], [64, 67, 71, 74], [57, 60, 64, 67]], "curious"),
    "discovery": (100, [[62, 66, 69, 76], [59, 62, 66, 69], [55, 59, 62, 66], [57, 61, 64, 66]], "discovery"),
    "emotional": (72, [[53, 57, 60, 64], [57, 60, 64, 67], [55, 59, 62, 67], [48, 52, 55, 59]], "emotional"),
    # ep09 8-bit set: chiptune square/pulse leads, triangle bass, noise drums (one style per section)
    "chip_eerie":   (76, [[57, 60, 64, 69], [53, 57, 60, 65], [55, 58, 62, 67], [52, 56, 59, 64]], "chip_eerie"),
    "chip_boss":    (140, [[57, 60, 63, 69], [56, 59, 62, 68], [57, 60, 64, 69], [53, 56, 60, 65]], "chip_boss"),
    "chip_tick":    (96, [[62, 65, 69, 72], [58, 62, 65, 69], [60, 63, 67, 70], [57, 60, 64, 67]], "chip_tick"),
    "chip_water":   (84, [[60, 64, 67, 71], [57, 60, 64, 67], [53, 57, 60, 64], [55, 59, 62, 65]], "chip_water"),
    "chip_power":   (150, [[60, 64, 67, 72], [65, 69, 72, 77], [67, 71, 74, 79], [60, 64, 67, 72]], "chip_power"),
    "chip_victory": (92, [[60, 64, 67, 71], [57, 60, 64, 67], [65, 69, 72, 76], [67, 71, 74, 77]], "chip_victory"),
    # ep10 'filter vs reality' set (one per section, none reused from earlier episodes)
    "darkpop":     (100, [[57, 60, 64, 67], [53, 57, 60, 64], [50, 53, 57, 60], [52, 55, 59, 62]], "darkpop"),
    "summerpop":   (118, [[60, 64, 67, 71], [62, 65, 69, 72], [57, 60, 64, 67], [65, 69, 72, 76]], "summerpop"),
    "lofi_rain":   (78, [[62, 65, 69, 72], [55, 59, 62, 65], [60, 64, 67, 71], [57, 60, 64, 67]], "lofi_rain"),
    "trapdark":    (140, [[56, 59, 63, 66], [54, 58, 61, 65], [52, 56, 59, 63], [51, 54, 58, 61]], "trapdark"),
    # ep11 'VHS time loop' set: tape-wobble synthwave, a different flavour per section
    "tape_eerie":   (84, [[57, 60, 64, 71], [53, 57, 60, 67], [50, 53, 57, 64], [52, 56, 59, 66]], "tape_eerie"),
    "synth_drive":  (112, [[57, 60, 64, 69], [53, 57, 60, 65], [60, 64, 67, 72], [55, 59, 62, 67]], "synth_drive"),
    "synth_vr":     (100, [[62, 65, 69, 74], [58, 62, 65, 70], [60, 64, 67, 72], [57, 61, 64, 69]], "synth_vr"),
    "twist_pulse":  (124, [[56, 59, 63, 68], [56, 59, 63, 68], [54, 58, 61, 66], [55, 58, 62, 67]], "twist_pulse"),
    "dark_tape":    (66, [[45, 48, 52, 55], [44, 47, 51, 54], [41, 45, 48, 52], [43, 46, 50, 53]], "dark_tape"),
    "warm_resolve": (96, [[60, 64, 67, 71], [65, 69, 72, 76], [57, 60, 64, 67], [67, 71, 74, 77]], "warm_resolve"),
    # ep12 'New Year, real January' set
    "nye_party":     (124, [[60, 64, 67, 72], [57, 60, 64, 69], [65, 69, 72, 77], [67, 71, 74, 79]], "nye_party"),
    "newme_pop":     (118, [[62, 66, 69, 74], [59, 62, 66, 71], [55, 59, 62, 67], [57, 61, 64, 69]], "newme_pop"),
    "winter_keys":   (74, [[57, 60, 64, 67], [53, 57, 60, 64], [55, 59, 62, 65], [52, 55, 59, 62]], "winter_keys"),
    "twist_boom":    (92, [[58, 62, 65, 69], [55, 58, 62, 65], [60, 63, 67, 70], [53, 57, 60, 63]], "twist_boom"),
    "training":      (128, [[57, 60, 64, 69], [53, 57, 60, 65], [55, 59, 62, 67], [60, 64, 67, 72]], "training"),
    "anthem":        (120, [[60, 64, 67, 72], [67, 71, 74, 79], [57, 60, 64, 69], [65, 69, 72, 77]], "anthem"),
    # ep13 'Memory Clockwork' set
    "clockwork":     (104, [[57, 60, 64, 69], [53, 57, 60, 65], [55, 59, 62, 67], [52, 56, 59, 64]], "clockwork"),
    "golden_hour":   (84, [[60, 64, 67, 71], [57, 60, 64, 67], [53, 57, 60, 64], [55, 59, 62, 65]], "golden_hour"),
    "grey_loop":     (100, [[57, 60, 64, 67], [57, 60, 64, 67], [57, 60, 64, 67], [55, 58, 62, 65]], "grey_loop"),
    "freefall":      (140, [[50, 53, 57, 60], [50, 53, 57, 61], [48, 52, 55, 58], [49, 52, 56, 59]], "freefall"),
    "kaleido":       (112, [[62, 66, 69, 73], [59, 62, 66, 69], [55, 59, 62, 66], [57, 61, 64, 68]], "kaleido"),
    "time_swell":    (96, [[60, 64, 67, 72], [55, 59, 62, 67], [57, 60, 64, 69], [53, 57, 60, 65]], "time_swell"),
    # ep14 '3 AM Cinema' (all new)
    "lullaby_3am":   (72, [[57, 60, 64, 69], [53, 57, 60, 64], [50, 53, 57, 62], [52, 56, 59, 64]], "lullaby_3am"),
    "projector":     (92, [[50, 53, 57, 60], [46, 50, 53, 57], [48, 51, 55, 58], [45, 49, 52, 57]], "projector"),
    "alarm_pulse":   (124, [[52, 55, 59, 62], [52, 55, 59, 62], [48, 52, 55, 59], [50, 53, 57, 60]], "alarm_pulse"),
    "midnight_lofi": (78, [[62, 65, 69, 72], [55, 59, 62, 65], [60, 64, 67, 71], [57, 60, 64, 67]], "midnight_lofi"),
    "day_whistle":   (116, [[60, 64, 67, 72], [65, 69, 72, 77], [67, 71, 74, 79], [65, 69, 72, 76]], "day_whistle"),
    "sunrise_keys":  (88, [[60, 64, 67, 71], [57, 60, 64, 67], [65, 69, 72, 76], [67, 71, 74, 77]], "sunrise_keys"),
    # ep15 'Memory Hotel' (all new)
    "kitchen_funk":  (108, [[60, 64, 67, 70], [65, 69, 72, 75], [60, 64, 67, 70], [67, 71, 74, 77]], "kitchen_funk"),
    "lobby_bossa":   (96,  [[62, 65, 69, 72], [55, 59, 62, 65], [60, 64, 67, 71], [57, 61, 64, 67]], "lobby_bossa"),
    "sim_glass":     (118, [[57, 60, 64, 69], [57, 60, 64, 69], [53, 57, 60, 65], [55, 59, 62, 67]], "sim_glass"),
    "reel_swing":    (132, [[62, 65, 69, 72], [55, 59, 62, 65], [60, 64, 67, 70], [57, 61, 64, 67]], "reel_swing"),
    "walkback_pizz": (100, [[52, 55, 59, 62], [53, 56, 60, 63], [50, 53, 57, 60], [52, 56, 59, 62]], "walkback_pizz"),
    "bright_keys":   (112, [[60, 64, 67, 72], [57, 60, 64, 69], [65, 69, 72, 77], [67, 71, 74, 79]], "bright_keys"),
    # ep16 'Risograph Pop' (all new; every cue quotes the episode's own 5-note earworm, JINGLE)
    "uke_clap":       (116, [[60, 64, 67, 72], [57, 60, 64, 69], [65, 69, 72, 77], [67, 71, 74, 79]], "uke_clap"),
    "musicbox_night": (70,  [[57, 60, 64, 69], [53, 57, 60, 65], [55, 59, 62, 67], [52, 56, 59, 64]], "musicbox_night"),
    "beatbox_studio": (96,  [[57, 60, 64, 67], [53, 57, 60, 64], [55, 59, 62, 65], [57, 60, 64, 67]], "beatbox_studio"),
    "kazoo_pop":      (124, [[60, 64, 67, 72], [65, 69, 72, 77], [57, 60, 64, 69], [67, 71, 74, 79]], "kazoo_pop"),
    "loop_tape":      (100, [[62, 65, 69, 72], [62, 65, 69, 72], [58, 62, 65, 69], [60, 64, 67, 70]], "loop_tape"),
    "lab_bounce":     (108, [[60, 64, 67, 71], [62, 65, 69, 72], [64, 67, 71, 74], [57, 60, 64, 67]], "lab_bounce"),
    "lofi_fix":       (84,  [[62, 65, 69, 72], [55, 59, 62, 65], [60, 64, 67, 71], [57, 60, 64, 67]], "lofi_fix"),
    "indie_hope":  (112, [[60, 64, 67, 72], [55, 59, 62, 67], [57, 60, 64, 69], [53, 57, 60, 65]], "indie_hope"),
    "musicbox":    (80, [[60, 64, 67, 72], [57, 60, 64, 69], [53, 57, 60, 65], [55, 59, 62, 67]], "musicbox"),
    "uplift":    (92, [[60, 64, 67, 72], [55, 59, 62, 67], [57, 60, 64, 69], [53, 57, 60, 65]], "uplift"),
}


def strum(f, dur, vel, rng):
    """Karplus-Strong plucked string (guitar-ish)."""
    n = int(dur * SR)
    per = max(2, int(SR / f))
    buf = rng.uniform(-1, 1, per)
    out = np.zeros(n, np.float32)
    for i in range(n):
        out[i] = buf[i % per]
        buf[i % per] = 0.5 * (buf[i % per] + buf[(i + 1) % per]) * 0.996
    return out * vel


def sub808(f, dur, vel, glide=0.0):
    x = _t(dur)
    ff = f * (1 + glide * np.exp(-x * 12))
    ph = np.cumsum(ff) / SR
    return (np.tanh(1.6 * np.sin(2 * np.pi * ph)) * np.exp(-x * 1.8) * vel).astype(np.float32)


def _ep10(buf, style, t0, b, ch, beat, rng):
    """Filter-vs-reality cues for ep10."""
    root = ch[0] - 24
    if style == "darkpop":                 # hook: minor, sub pulse, finger snaps, filtered pluck motif
        for k in range(8):
            _add(buf, t0 + k * beat / 2, sub808(mtof(root), beat / 2 * 0.9, 0.16 if k % 2 == 0 else 0.08), 0)
        for k in (1, 3):
            _add(buf, t0 + k * beat, clap(0.11, rng), 0.15)
        for k, at in enumerate((0, 0.75, 1.5, 2.5, 3.25)):
            _add(buf, t0 + at * beat, pluck(mtof(ch[(k * 3) % 4] + 12), 0.4, 0.06), -0.3 + 0.15 * k)
        _add(buf, t0, pad([mtof(m) for m in ch], 4 * beat + 0.5, 0.03, 0.15), 0)
    elif style == "summerpop":             # perfect life: bright house-pop, four on the floor, offbeat stabs, claps
        for k in range(4):
            _add(buf, t0 + k * beat, kick(0.42), 0)
            _add(buf, t0 + k * beat + beat / 2, stab([mtof(m + 12) for m in ch[1:]], 0.16, 0.05), 0.2)
            _add(buf, t0 + k * beat + beat / 2, hat(0.05, rng), 0.4)
        for k in (1, 3):
            _add(buf, t0 + k * beat, clap(0.14, rng), 0)
        for k in range(8):
            _add(buf, t0 + k * beat / 2, synth_bass(mtof(root + (12 if k % 2 else 0)), beat / 2 * 0.8, 0.12, 0.6), 0)
        for k in range(16):
            if k % 3 != 2:
                _add(buf, t0 + k * beat / 4, pluck(mtof(ch[(k + b) % 4] + 24), 0.15, 0.03), 0.5 if k % 2 else -0.5)
    elif style == "lofi_rain":             # reality: dusty detuned keys, lazy boom-bap, vinyl crackle + rain hiss
        for k, m in enumerate(ch):
            _add(buf, t0 + 0.04 * k + rng.uniform(0, 0.02), epiano(mtof(m) * (1 + rng.uniform(-0.004, 0.004)), 3.0, 0.06), -0.2 + 0.13 * k)
        for at, g in ((0, 0.35), (1.6, 0.22), (2.5, 0.3)):
            _add(buf, t0 + at * beat, kick(g), 0)
        for k in (1, 3):
            _add(buf, t0 + k * beat + 0.03, brush(0.12, rng), 0)
        x = _t(4 * beat)
        crack = (rng.random(len(x)) < 0.0009) * rng.uniform(-0.5, 0.5, len(x))
        hiss = np.convolve(rng.normal(0, 1, len(x)), np.ones(6) / 6, "same") * 0.012
        _add(buf, t0, (crack * 0.25 + hiss).astype(np.float32), 0)
        _add(buf, t0, synth_bass(mtof(root), 4 * beat * 0.9, 0.09, 0.2), 0)
    elif style == "trapdark":              # dark part: gliding 808, hi-hat rolls, sparse dark bell
        for at, gl in ((0, 0.0), (1.5, 0.4), (2.75, 0.0)):
            _add(buf, t0 + at * beat, sub808(mtof(root), beat * 1.3, 0.22, gl), 0)
        _add(buf, t0 + 2 * beat, clap(0.16, rng), 0)
        for k in range(16 if b % 2 else 8):
            step = beat / 4 if b % 2 else beat / 2
            _add(buf, t0 + k * step, hat(0.04 if k % 2 else 0.025, rng), 0.35)
        if b % 2:
            for k in range(6):
                _add(buf, t0 + 3.25 * beat + k * beat / 8, hat(0.03, rng), 0.35)
        _add(buf, t0, bell(mtof(ch[3] + 12), 2.5, 0.04), -0.3)
    elif style == "indie_hope":            # way out: strummed 'guitar', light kick + shaker, warm
        for k, at in enumerate((0, 0.5, 1.5, 2, 2.5, 3.5)):
            for j, m in enumerate(ch):
                _add(buf, t0 + at * beat + j * 0.012, strum(mtof(m), 0.7, 0.05 if k % 2 == 0 else 0.035, rng), -0.2 + 0.1 * j)
        for k in (0, 2):
            _add(buf, t0 + k * beat, kick(0.3), 0)
        for k in range(8):
            _add(buf, t0 + k * beat / 2, brush(0.05, rng), 0.4)
        _add(buf, t0, synth_bass(mtof(root), 4 * beat * 0.9, 0.1, 0.25), 0)
    elif style == "musicbox":              # ending: music box over soft pad
        for k in range(8):
            m = ch[[0, 2, 3, 2, 1, 2, 3, 2][k]] + 24
            _add(buf, t0 + k * beat / 2, bell(mtof(m), 1.6, 0.05), -0.3 + 0.08 * k)
        _add(buf, t0, pad([mtof(m) for m in ch], 4 * beat + 0.6, 0.04, 0.2), 0)
        _add(buf, t0, synth_bass(mtof(root), 4 * beat * 0.9, 0.08, 0.15), 0)


def _chip(buf, style, t0, b, ch, beat, rng):
    """8-bit cues for ep09. Each section gets its own groove so the music keeps changing."""
    root = ch[0] - 24
    if style == "chip_eerie":              # slow minor arpeggio with vibrato, triangle drone, sparse noise
        for k in range(8):
            m = ch[[0, 2, 1, 3, 2, 1, 3, 2][k]] + 12
            _add(buf, t0 + k * beat / 2, square(mtof(m), beat / 2 * 0.9, 0.05, 0.25, vib=0.8, decay=2.5), 0.3 if k % 2 else -0.3)
        _add(buf, t0, tri(mtof(root), 4 * beat * 0.98, 0.16), 0)
        _add(buf, t0 + 3.5 * beat, nz(0.05, rng, 0.25, 9), 0.2)
    elif style == "chip_boss":             # fast driving boss fight: 16th tri bass, square stabs, kick/snare
        for k in range(16):
            m = root + (12 if k % 4 == 2 else 0) + (1 if (b % 4 == 3 and k >= 12) else 0)
            _add(buf, t0 + k * beat / 4, tri(mtof(m), beat / 4 * 0.8, 0.2), 0)
        for k in (0, 1.5, 2, 3):
            _add(buf, t0 + k * beat, chip_kick(0.5), 0)
        for k in (1, 3):
            _add(buf, t0 + k * beat, nz(0.18, rng, 0.12, 25), 0)
        for k in range(8):
            _add(buf, t0 + k * beat / 2, nz(0.04, rng, 0.03, 120), 0.4)
        for k, at in enumerate((0, 0.75, 1.5, 2.5, 3.0)):
            m = ch[(k + b) % 3] + 12
            _add(buf, t0 + at * beat, square(mtof(m), 0.18, 0.06, 0.5, decay=8), -0.25)
    elif style == "chip_tick":             # worry: clock-tick noise, thin 12.5% pulse motif, lazy bass
        for k in range(8):
            _add(buf, t0 + k * beat / 2, nz(0.07 if k % 2 == 0 else 0.04, rng, 0.02, 200), 0.5 if k % 2 else -0.5)
        for k, at in enumerate((0, 0.5, 1.5, 2, 3)):
            m = ch[[3, 2, 1, 2, 0][k]] + 12
            _add(buf, t0 + at * beat, square(mtof(m), 0.3, 0.05, 0.125, decay=5), 0.1)
        for k in (0, 2):
            _add(buf, t0 + k * beat, tri(mtof(root), beat * 1.6, 0.17), 0)
            _add(buf, t0 + k * beat, chip_kick(0.3), 0)
        _add(buf, t0 + 3 * beat, nz(0.08, rng, 0.1, 30), 0)
    elif style == "chip_water":            # underwater: soft triangle arps, detuned echoes, rising bubble blips
        for k in range(8):
            m = ch[[0, 1, 2, 3, 2, 3, 1, 2][k]] + 12
            _add(buf, t0 + k * beat / 2, tri(mtof(m), 0.5, 0.06), -0.4)
            _add(buf, t0 + k * beat / 2 + 0.11, tri(mtof(m) * 1.004, 0.5, 0.03), 0.4)
        _add(buf, t0, tri(mtof(root), 4 * beat * 0.98, 0.14), 0)
        for k in range(3):
            x = _t(0.12)
            f = 600 + 2200 * x / 0.12 + rng.uniform(0, 300)
            blip = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 25) * 0.05
            _add(buf, t0 + rng.uniform(0, 4 * beat), blip.astype(np.float32), rng.uniform(-0.7, 0.7))
        _add(buf, t0 + 2 * beat, chip_kick(0.18), 0)
    elif style == "chip_power":            # power-up: bouncy square melody, octave bass, full drums
        mel = [0, 2, 3, 2, 1, 2, 3, 1, 0, 3, 2, 1, 2, 3, 2, 3]
        for k in range(16):
            if k % 4 != 3:
                m = ch[mel[(k + 4 * b) % 16]] + 12
                _add(buf, t0 + k * beat / 4, square(mtof(m), beat / 4 * 0.85, 0.055, 0.25, decay=4), 0.2)
        for k in range(8):
            m = root + (12 if k % 2 else 0)
            _add(buf, t0 + k * beat / 2, tri(mtof(m), beat / 2 * 0.8, 0.2), 0)
        for k in range(4):
            _add(buf, t0 + k * beat, chip_kick(0.45), 0)
            _add(buf, t0 + k * beat + beat / 2, nz(0.05, rng, 0.03, 120), 0.4)
        for k in (1, 3):
            _add(buf, t0 + k * beat, nz(0.15, rng, 0.12, 25), 0)
    elif style == "chip_victory":          # warm ending: broken major-7 arps, held triangle, gentle snare
        for k in range(12):
            m = ch[k % 4] + 12 + (12 if k >= 8 else 0)
            _add(buf, t0 + k * beat / 3, square(mtof(m), 0.6, 0.035, 0.5, vib=0.4, decay=2), -0.3 + 0.05 * (k % 6))
        _add(buf, t0, tri(mtof(root), 4 * beat * 0.98, 0.16), 0)
        _add(buf, t0, tri(mtof(ch[2]), 4 * beat * 0.98, 0.05), 0.2)
        for k in (0, 2):
            _add(buf, t0 + k * beat, chip_kick(0.25), 0)
        _add(buf, t0 + 3 * beat, nz(0.06, rng, 0.1, 30), 0)


EP11 = ("tape_eerie", "synth_drive", "synth_vr", "twist_pulse", "dark_tape", "warm_resolve")


def saw(f, dur, vel, cut=1800.0, wow=0.0, rng=None):
    """Band-limited-ish saw through a low-pass, with optional tape wow (slow pitch wobble)."""
    x = _t(dur)
    ff = f * (1 + wow * np.sin(2 * np.pi * 0.7 * x + (rng.uniform(0, 6) if rng is not None else 0)))
    ph = np.cumsum(ff) / SR
    s = 2 * (ph % 1.0) - 1
    b, a = signal.butter(2, min(0.99, cut / (SR / 2)), "low")
    return (signal.lfilter(b, a, s) * vel).astype(np.float32)


def rev_swell(dur, vel, rng, lo=600, hi=7000):
    """Reverse-cymbal style noise swell that rises into the next downbeat."""
    x = _t(dur)
    n = rng.normal(0, 1, len(x))
    b, a = signal.butter(2, [lo / (SR / 2), min(0.99, hi / (SR / 2))], "band")
    return (signal.lfilter(b, a, n) * (x / dur) ** 3 * vel).astype(np.float32)


def snare(vel, rng):
    x = _t(0.25)
    body = np.sin(2 * np.pi * 190 * x) * np.exp(-x * 30)
    n = rng.normal(0, 1, len(x))
    b, a = signal.butter(2, [1500 / (SR / 2), 9000 / (SR / 2)], "band")
    return ((0.6 * body + signal.lfilter(b, a, n) * np.exp(-x * 16)) * vel).astype(np.float32)


def _ep11(buf, style, t0, b, ch, beat, rng):
    """VHS time-loop cues for ep11 (synthwave + tape)."""
    root = ch[0] - 24
    bar = 4 * beat
    if style == "tape_eerie":              # hook: wobbling detuned pad, reverse swells, sparse glassy bell
        for m in ch:
            _add(buf, t0, saw(mtof(m), bar + 0.6, 0.035, 900, 0.006, rng) * np.clip(np.minimum(_t(bar + 0.6) / 0.6, (bar + 0.6 - _t(bar + 0.6)) / 0.5), 0, 1), rng.uniform(-0.5, 0.5))
        _add(buf, t0, sub808(mtof(root), bar, 0.10), 0)
        _add(buf, t0 + bar - 1.2 * beat, rev_swell(1.2 * beat, 0.05, rng), 0)
        for k in (0, 3, 6):
            _add(buf, t0 + k * beat / 2, bell(mtof(ch[(k + b) % 4] + 12), 1.6, 0.05), 0.4 * (-1) ** k)
    elif style == "synth_drive":           # clues: 16th saw arp, pumping 8th bass, kick + gated snare
        for k in range(16):
            m = ch[k % 4] + (12 if (k // 4) % 2 else 0)
            _add(buf, t0 + k * beat / 4, saw(mtof(m), beat / 4 * 0.8, 0.05, 2600) * np.exp(-_t(beat / 4 * 0.8) * 10), 0.35 * math.sin(k))
        for k in range(8):
            _add(buf, t0 + k * beat / 2, saw(mtof(root), beat / 2 * 0.85, 0.12, 500) * np.exp(-_t(beat / 2 * 0.85) * 4), 0)
        for k in range(4):
            _add(buf, t0 + k * beat, kick(0.5), 0)
            if k % 2:
                _add(buf, t0 + k * beat, snare(0.22, rng), 0)
            _add(buf, t0 + k * beat + beat / 2, hat(0.07, rng), 0.3)
    elif style == "synth_vr":              # virtual rooms: half-time, glassy triangle arps, rimshot clock
        for k in range(8):
            m = ch[[0, 2, 1, 3, 2, 0, 3, 1][k]] + 12
            _add(buf, t0 + k * beat / 2, tri(mtof(m), beat * 0.9, 0.07), 0.5 * math.sin(k * 1.3))
            _add(buf, t0 + k * beat / 2 + beat * 0.75, tri(mtof(m), beat * 0.6, 0.025), -0.5 * math.sin(k * 1.3))
        _add(buf, t0, pad([mtof(m) for m in ch], bar + 0.6, 0.035, 0.4), 0)
        _add(buf, t0, sub808(mtof(root), bar * 0.9, 0.11), 0)
        _add(buf, t0, kick(0.4), 0)
        _add(buf, t0 + 2 * beat, snare(0.16, rng), 0)
        for k in range(4):
            _add(buf, t0 + k * beat + beat / 2, nz(0.05, rng, 0.03, 120), 0.4)
    elif style == "twist_pulse":           # twist: driving minor pulse, rising swell every 2 bars, stabs
        for k in range(16):
            _add(buf, t0 + k * beat / 4, saw(mtof(root + 12), beat / 4 * 0.7, 0.07, 900 + 300 * (k % 4)) * np.exp(-_t(beat / 4 * 0.7) * 12), 0)
        for k in range(4):
            _add(buf, t0 + k * beat, kick(0.5), 0)
            _add(buf, t0 + k * beat + beat / 2, hat(0.09, rng), 0.25)
        _add(buf, t0, stab([mtof(m) for m in ch], beat * 0.5, 0.06), 0)
        _add(buf, t0 + 2.5 * beat, stab([mtof(m) for m in ch], beat * 0.4, 0.05), 0)
        if b % 2 == 1:
            _add(buf, t0 + bar - 2 * beat, rev_swell(2 * beat, 0.07, rng), 0)
    elif style == "dark_tape":             # dark side: low tape drone, slow heartbeat, dissonant detuned bells
        _add(buf, t0, saw(mtof(root), bar + 0.5, 0.10, 300, 0.01, rng), 0)
        _add(buf, t0, saw(mtof(root + 7) * 1.006, bar + 0.5, 0.05, 400, 0.012, rng), 0.3)
        for k in (0, 2):
            _add(buf, t0 + k * beat, kick(0.42), 0)
            _add(buf, t0 + k * beat + 0.22, kick(0.28), 0)
        _add(buf, t0 + 1.5 * beat, bell(mtof(ch[3] + 13), 2.0, 0.04), -0.5)
        _add(buf, t0 + bar - beat, rev_swell(beat, 0.04, rng, 300, 3000), 0)
    elif style == "warm_resolve":          # answer: warm major pads, bright arp, soft kick, clap
        _add(buf, t0, pad([mtof(m) for m in ch], bar + 0.8, 0.05, 0.35), 0)
        _add(buf, t0, sub808(mtof(root), bar * 0.95, 0.09), 0)
        for k in range(8):
            m = ch[[0, 1, 2, 3, 2, 1, 2, 3][k]] + 12
            _add(buf, t0 + k * beat / 2, pluck(mtof(m), beat, 0.06), 0.4 * math.sin(k))
        for k in range(4):
            _add(buf, t0 + k * beat, kick(0.32), 0)
            if k % 2:
                _add(buf, t0 + k * beat, clap(0.12, rng), 0)


EP12 = ("nye_party", "newme_pop", "winter_keys", "twist_boom", "training", "anthem")


def jingle(vel, rng):
    """Sleigh-bell-ish shaker: bright noise bursts with a metallic ring."""
    x = _t(0.18)
    n = rng.normal(0, 1, len(x))
    b, a = signal.butter(2, [5000 / (SR / 2), 0.98], "band")
    ring = np.sin(2 * np.pi * 6200 * x) * 0.3 + np.sin(2 * np.pi * 7900 * x) * 0.2
    return ((signal.lfilter(b, a, n) * 0.7 + ring) * np.exp(-x * 26) * vel).astype(np.float32)


def brass(freqs, dur, vel):
    """Bright brass-like stab (saw stack with a filter swell)."""
    x = _t(dur)
    out = np.zeros_like(x)
    for f in freqs:
        ph = f * x
        out += 2 * (ph % 1.0) - 1
    b, a = signal.butter(2, 2200 / (SR / 2), "low")
    env = np.minimum(1, x / 0.03) * np.exp(-x * 2.5)
    return (signal.lfilter(b, a, out / len(freqs)) * env * vel).astype(np.float32)


def _ep12(buf, style, t0, b, ch, beat, rng):
    root = ch[0] - 24
    bar = 4 * beat
    if style == "nye_party":               # countdown party: four-on-floor, jingles, piano house stabs, claps
        for k in range(4):
            _add(buf, t0 + k * beat, kick(0.5), 0)
            _add(buf, t0 + k * beat + beat / 2, stab([mtof(m) for m in ch], beat * 0.4, 0.06), 0.1)
            if k % 2:
                _add(buf, t0 + k * beat, clap(0.16, rng), 0)
        for k in range(8):
            _add(buf, t0 + k * beat / 2 + beat / 4, jingle(0.07, rng), 0.5 * (-1) ** k)
        for k in range(8):
            _add(buf, t0 + k * beat / 2, synth_bass(mtof(root + (12 if k % 2 else 0)), beat / 2 * 0.9, 0.11), 0)
        _add(buf, t0, bell(mtof(ch[3] + 12), 1.2, 0.04), -0.4)
    elif style == "newme_pop":             # 'new me' optimism: bouncy bass, plucked hook, handclaps, shaker
        for k in range(4):
            _add(buf, t0 + k * beat, kick(0.42), 0)
            if k % 2:
                _add(buf, t0 + k * beat, clap(0.15, rng), 0)
            _add(buf, t0 + k * beat + beat / 2, hat(0.06, rng), 0.3)
        hook = [0, 2, 1, 3, 2, 1, 0, 2]
        for k in range(8):
            _add(buf, t0 + k * beat / 2, pluck(mtof(ch[hook[k]] + 12), beat * 0.6, 0.07), 0.3 * math.sin(k))
        for k in (0, 1.5, 2, 3.5):
            _add(buf, t0 + k * beat, synth_bass(mtof(root), beat * 0.45, 0.12), 0)
    elif style == "winter_keys":           # cold reality: sparse felt piano, airy pad, soft low pulse
        _add(buf, t0, pad([mtof(m) for m in ch], bar + 0.8, 0.035, 0.15), 0)
        for k, j in ((0, 0), (1.5, 2), (2.5, 1), (3, 3)):
            _add(buf, t0 + k * beat, piano(mtof(ch[j] + 12), 2.2, 0.07), 0.3 * (j - 1.5))
        _add(buf, t0, piano(mtof(root + 12), 3.0, 0.06), 0)
        _add(buf, t0 + 2 * beat, nz(0.02, rng, 0.4, 6), 0.6)
    elif style == "twist_boom":            # twist: boom-bap, dusty chord stabs, sub hits
        for k, v in ((0, 0.5), (2.5, 0.4)):
            _add(buf, t0 + k * beat, kick(v), 0)
        for k in (1, 3):
            _add(buf, t0 + k * beat, clap(0.18, rng), 0)
        for k in range(8):
            _add(buf, t0 + k * beat / 2, hat(0.05 + 0.03 * (k % 2), rng), 0.25)
        _add(buf, t0, epiano(mtof(ch[1] + 12), 1.4, 0.06), -0.2)
        _add(buf, t0, epiano(mtof(ch[3] + 12), 1.4, 0.05), 0.2)
        _add(buf, t0, sub808(mtof(root), bar * 0.6, 0.12), 0)
    elif style == "training":              # training montage: driving drums, brass stabs, octave bass, riser every 2 bars
        for k in range(4):
            _add(buf, t0 + k * beat, kick(0.55), 0)
            if k % 2:
                _add(buf, t0 + k * beat, snare(0.24, rng), 0)
        for k in range(8):
            _add(buf, t0 + k * beat / 2 + beat / 4, hat(0.07, rng), 0.3)
            _add(buf, t0 + k * beat / 2, synth_bass(mtof(root + (12 if k % 2 else 0)), beat / 2 * 0.85, 0.12), 0)
        _add(buf, t0, brass([mtof(m) for m in ch[:3]], beat * 1.2, 0.07), 0)
        _add(buf, t0 + 2.5 * beat, brass([mtof(m) for m in ch[:3]], beat * 0.5, 0.05), 0)
        if b % 2 == 1:
            _add(buf, t0 + bar - 2 * beat, rev_swell(2 * beat, 0.05, rng), 0)
    elif style == "anthem":                # finish: big major anthem, bells, brass, stomps
        _add(buf, t0, pad([mtof(m) for m in ch], bar + 0.8, 0.05, 0.4), 0)
        _add(buf, t0, brass([mtof(m) for m in ch[:3]], bar * 0.9, 0.06), 0)
        for k in range(4):
            _add(buf, t0 + k * beat, kick(0.5), 0)
            if k % 2:
                _add(buf, t0 + k * beat, clap(0.2, rng), 0)
        for k in range(4):
            _add(buf, t0 + k * beat, bell(mtof(ch[k % 4] + 24), 1.0, 0.04), 0.4 * (-1) ** k)
        _add(buf, t0, sub808(mtof(root), bar * 0.9, 0.1), 0)


EP13 = ("clockwork", "golden_hour", "grey_loop", "freefall", "kaleido", "time_swell")


def tock(vel, hi=True):
    """Wooden clock tick: short resonant click."""
    x = _t(0.07)
    f = 2400 if hi else 1700
    return (np.sin(2 * np.pi * f * x) * np.exp(-x * 90) + np.sin(2 * np.pi * f * 2.7 * x) * np.exp(-x * 140) * 0.4) * vel


def marimba(f, dur, vel):
    x = _t(dur)
    return ((np.sin(2 * np.pi * f * x) + 0.25 * np.sin(2 * np.pi * f * 3.98 * x) * np.exp(-x * 30)) * np.exp(-x * 7) * vel).astype(np.float32)


def strings(freqs, dur, vel, bright=900.0):
    x = _t(dur)
    out = np.zeros_like(x)
    for i, f in enumerate(freqs):
        for d in (-0.004, 0.0, 0.005):
            vib = 1 + 0.004 * np.sin(2 * np.pi * 5.2 * x + i + d * 900)
            out += 2 * ((f * (1 + d) * np.cumsum(vib) / SR) % 1.0) - 1
    b, a = signal.butter(2, bright / (SR / 2), "low")
    env = np.minimum(1, x / 0.5) * np.minimum(1, np.maximum(0, dur - x) / 0.6)
    return (signal.lfilter(b, a, out / (3 * len(freqs))) * env * vel).astype(np.float32)


def crackle(dur, vel, rng):
    x = _t(dur)
    n = (rng.random(len(x)) < 0.0009) * rng.normal(0, 1, len(x))
    return (np.convolve(n, np.ones(6) / 6, "same") * vel).astype(np.float32)


def _ep13(buf, style, t0, b, ch, beat, rng):
    root = ch[0] - 24
    bar = 4 * beat
    if style == "clockwork":               # tick-tock percussion, pizzicato marimba arps, low pulse
        for k in range(8):
            _add(buf, t0 + k * beat / 2, tock(0.10 if k % 2 == 0 else 0.07, k % 2 == 0), 0.5 * (-1) ** k)
        arp = [0, 2, 1, 3, 2, 3, 1, 2]
        for k in range(8):
            _add(buf, t0 + k * beat / 2, marimba(mtof(ch[arp[k]] + 12), 0.5, 0.07), 0.25 * math.sin(k))
        for k in (0, 2):
            _add(buf, t0 + k * beat, kick(0.32), 0)
        _add(buf, t0, synth_bass(mtof(root), beat * 1.8, 0.1, 0.3), 0)
        _add(buf, t0 + 2 * beat, synth_bass(mtof(root + 7), beat * 1.8, 0.09, 0.3), 0)
    elif style == "golden_hour":           # childhood nostalgia: warm strummed chords, soft brush beat, vinyl crackle
        for k, off in enumerate((0, 1.5, 2, 3)):
            _add(buf, t0 + off * beat, piano(mtof(ch[k % 4] + 12), 1.6, 0.05), 0.2 * (k - 1.5))
        _add(buf, t0, pad([mtof(m) for m in ch], bar + 0.6, 0.04, 0.2), 0)
        for k in range(4):
            _add(buf, t0 + k * beat, brush(0.08, rng), 0.3)
        _add(buf, t0, kick(0.25), 0)
        _add(buf, t0 + 2.5 * beat, kick(0.18), 0)
        _add(buf, t0, crackle(bar, 0.15, rng), 0)
        _add(buf, t0, bell(mtof(ch[3] + 24), 1.6, 0.025), -0.5)
    elif style == "grey_loop":             # copy-paste routine: rigid mechanical loop, same bar repeating, stutter at the end
        for k in range(16):
            _add(buf, t0 + k * beat / 4, hat(0.03, rng), 0.2)
        for k in range(4):
            _add(buf, t0 + k * beat, kick(0.4), 0)
        for k, m in enumerate((0, 0, 2, 0, 1, 0, 3, 0)):
            _add(buf, t0 + k * beat / 2, square(mtof(ch[m]), beat * 0.3, 0.025, 0.25, decay=10), -0.2)
        if b % 4 == 3:
            for k in range(8):
                _add(buf, t0 + 3 * beat + k * beat / 8, square(mtof(ch[0] + 12), beat / 10, 0.03, 0.5, decay=20), 0.3)
        _add(buf, t0, synth_bass(mtof(root), bar * 0.95, 0.09, 0.2), 0)
    elif style == "freefall":              # tense: heartbeat-ish double kick, string ostinato, rising swell
        for k in range(4):
            _add(buf, t0 + k * beat, kick(0.5), 0)
            _add(buf, t0 + k * beat + beat * 0.28, kick(0.3), 0)
        for k in range(8):
            _add(buf, t0 + k * beat / 2, strings([mtof(ch[k % 2] + 12)], beat / 2, 0.06, 1800), 0.3 * (-1) ** k)
        _add(buf, t0, sub808(mtof(root), bar * 0.9, 0.11), 0)
        _add(buf, t0 + bar - 2 * beat, rev_swell(2 * beat, 0.05, rng), 0)
    elif style == "kaleido":               # novelty: bright marimba runs, bongo-ish toms, claps, airy pad
        seq = [0, 1, 2, 3, 2, 3, 1, 2, 3, 2, 1, 0, 1, 2, 3, 2]
        for k in range(16):
            _add(buf, t0 + k * beat / 4, marimba(mtof(ch[seq[k]] + 12 + (12 if k % 8 == 7 else 0)), 0.4, 0.05), 0.4 * math.sin(k * 0.8))
        for k, f in ((0.5, 220), (1.75, 180), (2.5, 240), (3.25, 200)):
            x = _t(0.25)
            _add(buf, t0 + k * beat, np.sin(2 * np.pi * np.cumsum(f * (1 + 0.5 * np.exp(-x * 30))) / SR) * np.exp(-x * 18) * 0.12, 0.3)
        for k in range(4):
            _add(buf, t0 + k * beat, kick(0.4), 0)
            if k % 2:
                _add(buf, t0 + k * beat, clap(0.13, rng), 0)
        _add(buf, t0, pad([mtof(m) for m in ch], bar + 0.6, 0.035, 0.5), 0)
        _add(buf, t0, synth_bass(mtof(root), beat * 0.9, 0.1), 0)
        _add(buf, t0 + 2 * beat, synth_bass(mtof(root), beat * 0.9, 0.1), 0)
    elif style == "time_swell":            # finish: cinematic strings, celesta bells, ticking softly underneath, big drum
        _add(buf, t0, strings([mtof(m) for m in ch], bar + 0.4, 0.09, 1200), 0)
        _add(buf, t0, strings([mtof(root + 12)], bar + 0.4, 0.07, 500), 0)
        for k in range(4):
            _add(buf, t0 + k * beat, bell(mtof(ch[(k + b) % 4] + 24), 1.2, 0.035), 0.4 * (-1) ** k)
            _add(buf, t0 + k * beat, tock(0.05), -0.5)
        _add(buf, t0, kick(0.5), 0)
        _add(buf, t0 + 2.5 * beat, kick(0.35), 0)
        _add(buf, t0 + 2 * beat, snare(0.16, rng), 0)
        _add(buf, t0, sub808(mtof(root), bar * 0.8, 0.09), 0)


EP14 = ("lullaby_3am", "projector", "alarm_pulse", "midnight_lofi", "day_whistle", "sunrise_keys")


def musicbox_w(f, dur, vel, wow=0.006):
    """Worn music-box tine: bright, slightly detuned and wobbly (a lullaby that's a bit off at 3 AM)."""
    x = _t(dur)
    ff = f * (1 + wow * np.sin(2 * np.pi * 0.7 * x))
    ph = 2 * np.pi * np.cumsum(ff) / SR
    return ((np.sin(ph) + 0.35 * np.sin(ph * 4.2) * np.exp(-x * 20) + 0.15 * np.sin(ph * 2.01)) * np.exp(-x * 3.2) * vel).astype(np.float32)


def whistle_n(f, dur, vel):
    x = _t(dur)
    vib = 1 + 0.012 * np.sin(2 * np.pi * 5.5 * x) * np.minimum(1, x / 0.15)
    env = np.minimum(1, x / 0.04) * np.minimum(1, np.maximum(0, dur - x) / 0.08)
    return (np.sin(2 * np.pi * np.cumsum(f * vib) / SR) * env * vel).astype(np.float32)


def proj_click(vel, rng):
    x = _t(0.03)
    b, a = signal.butter(2, [1500 / (SR / 2), 6000 / (SR / 2)], "band")
    return (signal.lfilter(b, a, rng.normal(0, 1, len(x))) * np.exp(-x * 160) * vel).astype(np.float32)


def _ep14(buf, style, t0, b, ch, beat, rng):
    root = ch[0] - 24
    bar = 4 * beat
    if style == "lullaby_3am":             # bedroom at 3 AM: wobbly music box, low drone, soft heartbeat kick
        seq = [3, 2, 1, 2, 3, 1, 0, 1]
        for k in range(8):
            _add(buf, t0 + k * beat / 2, musicbox_w(mtof(ch[seq[k]] + 12), 1.2, 0.05), 0.35 * math.sin(k))
        _add(buf, t0, pad([mtof(root + 12), mtof(root + 19)], bar + 0.6, 0.05, 0.1), 0)
        _add(buf, t0, kick(0.22), 0)
        _add(buf, t0 + 0.3 * beat, kick(0.14), 0)
        _add(buf, t0 + 2 * beat, kick(0.18), 0)
    elif style == "projector":             # memory cinema: projector-click 16ths, pizzicato bass, tremolo strings
        for k in range(16):
            _add(buf, t0 + k * beat / 4, proj_click(0.05 if k % 4 else 0.08, rng), 0.5)
        for k, m in enumerate((0, 0, 2, 1)):
            _add(buf, t0 + k * beat, pluck(mtof(ch[m] - 12), 0.4, 0.12), -0.2)
        trem = strings([mtof(m + 12) for m in ch[1:]], bar + 0.3, 0.07, 1400)
        tt = np.arange(len(trem)) / SR
        _add(buf, t0, trem * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 8 * tt))), 0)
        _add(buf, t0, kick(0.35), 0)
        _add(buf, t0 + 2 * beat, snare(0.1, rng), 0)
    elif style == "alarm_pulse":           # control room: pulsing saw 16ths, two-tone klaxon synth, four-on-the-floor
        for k in range(16):
            _add(buf, t0 + k * beat / 4, saw(mtof(ch[k % 2] + 12), beat / 5, 0.03, cut=2400), 0.3 * (-1) ** k)
        for k in range(4):
            _add(buf, t0 + k * beat, kick(0.5), 0)
            _add(buf, t0 + k * beat + beat / 2, hat(0.05, rng), 0.3)
        if b % 2 == 1:
            for k, m in enumerate((12, 8, 12, 8)):
                _add(buf, t0 + k * beat / 2 + 2 * beat, square(mtof(ch[0] + m), beat / 2.2, 0.03, 0.5, decay=2), 0)
        _add(buf, t0, sub808(mtof(root), bar * 0.9, 0.11), 0)
    elif style == "midnight_lofi":         # 3 AM brain: lazy swung drums, dusty e-piano, soft sub
        for k, off in enumerate((0, 0.66, 2, 2.66)):
            _add(buf, t0 + off * beat, epiano(mtof(ch[k % 4] + 12), beat * 1.4, 0.05), 0.2 * (k - 1.5))
        for k in (0, 2.5):
            _add(buf, t0 + k * beat, kick(0.38), 0)
        for k in (1, 3):
            _add(buf, t0 + k * beat, snare(0.12, rng), 0.1)
        for k in range(8):
            _add(buf, t0 + k * beat / 2 + (0.06 if k % 2 else 0), hat(0.03, rng), 0.35)
        _add(buf, t0, sub808(mtof(root), bar * 0.85, 0.09), 0)
    elif style == "day_whistle":           # the head fake: bright daytime groove, whistled hook, claps, bouncy bass
        mel = [(0, 3, 0.5), (0.5, 2, 0.5), (1, 3, 1.0), (2.5, 1, 0.5), (3, 2, 1.0)]
        for (o, i, d) in mel:
            _add(buf, t0 + o * beat, whistle_n(mtof(ch[i] + 12), d * beat, 0.05), 0.2)
        for k in range(8):
            _add(buf, t0 + k * beat / 2, pluck(mtof(ch[(k * 2) % 4] + 12), 0.3, 0.05), -0.4)
        for k in range(4):
            _add(buf, t0 + k * beat, kick(0.42), 0)
            if k % 2:
                _add(buf, t0 + k * beat, clap(0.14, rng), 0)
        for k, o in enumerate((0, 1.5, 2, 3.5)):
            _add(buf, t0 + o * beat, synth_bass(mtof(root + (12 if k % 2 else 0)), beat * 0.45, 0.1, 0.6), 0)
    elif style == "sunrise_keys":          # the fix / ending: warm piano, swelling strings, steady soft drums
        for k, off in enumerate((0, 1, 1.5, 2, 3)):
            _add(buf, t0 + off * beat, piano(mtof(ch[k % 4] + 12), 1.4, 0.06), 0.25 * (k - 2))
        _add(buf, t0, piano(mtof(root + 12), bar, 0.07), 0)
        _add(buf, t0, strings([mtof(m) for m in ch], bar + 0.4, 0.06, 1100), 0)
        _add(buf, t0, kick(0.4), 0)
        _add(buf, t0 + 2.5 * beat, kick(0.28), 0)
        _add(buf, t0 + 2 * beat, snare(0.12, rng), 0)
        for k in range(8):
            _add(buf, t0 + k * beat / 2, hat(0.025, rng), 0.3)


EP15 = ("kitchen_funk", "lobby_bossa", "sim_glass", "reel_swing", "walkback_pizz", "bright_keys")


def nylon(f, dur, vel, rng):
    """Soft nylon-string pluck (bossa guitar)."""
    x = _t(dur)
    ph = 2 * np.pi * f * x
    tone = np.sin(ph) + 0.4 * np.sin(2 * ph) * np.exp(-x * 6) + 0.15 * np.sin(3 * ph) * np.exp(-x * 9)
    return (tone * np.minimum(1, x / 0.004) * np.exp(-x * 4.5) * vel).astype(np.float32)


def vibes(f, dur, vel):
    """Vibraphone: sine + bright partial with motor tremolo."""
    x = _t(dur)
    ph = 2 * np.pi * f * x
    trem = 0.75 + 0.25 * np.sin(2 * np.pi * 5.5 * x)
    return ((np.sin(ph) + 0.25 * np.sin(4 * ph) * np.exp(-x * 8)) * np.exp(-x * 1.8) * trem * vel).astype(np.float32)


def rim(vel, rng):
    x = _t(0.05)
    return (np.sin(2 * np.pi * 1700 * x) * np.exp(-x * 120) * 0.6 + rng.normal(0, 1, len(x)) * np.exp(-x * 200) * 0.3) * vel


def clav(f, dur, vel):
    """Funky clavinet stab: bright pulse with fast decay."""
    x = _t(dur)
    ph = (f * x) % 1.0
    out = np.where(ph < 0.25, 1.0, -0.33)
    b, a = signal.butter(2, min(0.99, 3500 / (SR / 2)), "low")
    return (signal.lfilter(b, a, out) * np.exp(-x * 9) * vel).astype(np.float32)


def upright(f, dur, vel):
    """Walking upright bass note."""
    x = _t(dur)
    ph = 2 * np.pi * f * x
    return ((np.sin(ph) + 0.3 * np.sin(2 * ph)) * np.minimum(1, x / 0.01) * np.exp(-x * 3.2) * vel).astype(np.float32)


def _ep15(buf, style, t0, b, ch, beat, rng):
    root = ch[0] - 24
    bar = 4 * beat
    if style == "kitchen_funk":            # hook: purposeful strut into the kitchen: clav stabs, slap-ish bass, tight drums
        for o in (0.5, 1.25, 2.5, 3.25):
            _add(buf, t0 + o * beat, clav(mtof(ch[1] + 12), beat * 0.25, 0.05), 0.3)
            _add(buf, t0 + o * beat, clav(mtof(ch[3] + 12), beat * 0.25, 0.04), -0.3)
        for k, (o, m) in enumerate(((0, 0), (0.75, 12), (1.5, 7), (2, 0), (2.75, 10), (3.5, 12))):
            _add(buf, t0 + o * beat, synth_bass(mtof(root + m), beat * 0.35, 0.11, 0.7), 0)
        for k in range(4):
            _add(buf, t0 + k * beat, kick(0.45) if k % 2 == 0 else snare(0.14, rng), 0)
        for k in range(8):
            _add(buf, t0 + k * beat / 2, hat(0.04 if k % 2 else 0.025, rng), 0.35)
    elif style == "lobby_bossa":           # the blank 'loading screen' moment: elevator bossa, nylon guitar, vibes, rim clicks
        for o in (0, 1.5, 3):
            _add(buf, t0 + o * beat, nylon(mtof(root + 12), beat, 0.08, rng), -0.1)
        for o in (0.5, 1, 2, 2.5, 3.5):
            for m in ch[1:]:
                _add(buf, t0 + o * beat, nylon(mtof(m), beat * 0.6, 0.03, rng), 0.25)
        mel = [(0, 3), (1.5, 2), (2, 3), (3, 1)]
        for o, i in mel:
            _add(buf, t0 + o * beat, vibes(mtof(ch[i] + 12), 1.4, 0.04), -0.35)
        for o in (0, 0.75, 1.5, 2.5, 3.25):
            _add(buf, t0 + o * beat, rim(0.12, rng), 0.4)
        for k in range(8):
            _add(buf, t0 + k * beat / 2, hat(0.018, rng), 0.5)
    elif style == "sim_glass":             # the experiment: glassy FM bell arps, ticking 16ths, synthetic pulse
        seq = [0, 2, 3, 1, 2, 3, 1, 2]
        for k in range(8):
            _add(buf, t0 + k * beat / 2, bell(mtof(ch[seq[k]] + 24), 0.6, 0.035), 0.5 * math.sin(k))
        for k in range(16):
            _add(buf, t0 + k * beat / 4, tock(0.035 if k % 4 else 0.06, k % 4 == 0), 0.3 * (-1) ** k)
        for k in range(4):
            _add(buf, t0 + k * beat, kick(0.4), 0)
        _add(buf, t0, pad([mtof(m) for m in ch], bar + 0.4, 0.03, 0.4), 0)
        _add(buf, t0, sub808(mtof(root), bar * 0.8, 0.08), 0)
    elif style == "reel_swing":            # film-editor room: walking upright bass, brushes, swung vibes
        for k in range(4):
            m = (0, 4, 7, 9)[k] if b % 2 == 0 else (12, 9, 7, 4)[k]
            _add(buf, t0 + k * beat, upright(mtof(root + 12 + m), beat * 0.95, 0.13), 0)
            _add(buf, t0 + k * beat, brush(0.07, rng), 0.3)
            _add(buf, t0 + k * beat + beat * 0.66, hat(0.025, rng), 0.4)
        for o, i in ((0.66, 1), (1.66, 3), (3, 2)):
            _add(buf, t0 + o * beat, vibes(mtof(ch[i] + 12), 1.0, 0.04), -0.3)
        _add(buf, t0 + 2 * beat, snare(0.06, rng), 0.1)
        _add(buf, t0, crackle(bar, 0.1, rng), 0)
    elif style == "walkback_pizz":         # the walk back: sneaky pizzicato strings, low drone, clock-like ticks
        for k in range(8):
            m = ch[(0, 1, 2, 1, 3, 2, 1, 0)[k]]
            _add(buf, t0 + k * beat / 2, pluck(mtof(m), 0.25, 0.07), 0.4 * (-1) ** k)
        _add(buf, t0, strings([mtof(root + 12)], bar + 0.3, 0.06, 500), 0)
        for k in range(4):
            _add(buf, t0 + k * beat, tock(0.05), -0.3)
        _add(buf, t0, kick(0.3), 0)
        _add(buf, t0 + 2 * beat, kick(0.22), 0)
        if b % 4 == 3:
            _add(buf, t0 + bar - 2 * beat, rev_swell(2 * beat, 0.04, rng), 0)
    elif style == "bright_keys":           # the fix + ending: bouncy piano pop, claps, warm bass, celesta sparkle
        for k, o in enumerate((0, 0.5, 1.5, 2, 2.5, 3.5)):
            _add(buf, t0 + o * beat, piano(mtof(ch[(k + 1) % 4] + 12), 0.8, 0.055), 0.2 * (k - 2.5))
        _add(buf, t0, piano(mtof(root + 12), bar, 0.06), 0)
        for k in range(4):
            _add(buf, t0 + k * beat, kick(0.42), 0)
            if k % 2:
                _add(buf, t0 + k * beat, clap(0.13, rng), 0)
        for k in range(8):
            _add(buf, t0 + k * beat / 2, hat(0.025, rng), 0.3)
        _add(buf, t0, bell(mtof(ch[3] + 24), 1.4, 0.025), 0.5)
        _add(buf, t0, synth_bass(mtof(root), beat * 1.8, 0.1, 0.4), 0)
        _add(buf, t0 + 2 * beat, synth_bass(mtof(root + 7), beat * 1.8, 0.09, 0.4), 0)


EP16 = ("uke_clap", "musicbox_night", "beatbox_studio", "kazoo_pop", "loop_tape", "lofi_fix", "lab_bounce")
# the episode's own earworm: "do-do-DO-do-do": familiar up-then-down contour with one unexpected leap (offsets from C)
JINGLE = [(0.0, 0, 0.5), (0.5, 4, 0.5), (1.0, 9, 1.0), (2.0, 7, 0.5), (2.5, 4, 1.0)]


def uke(f, dur, vel, rng):
    """Ukulele: bright nylon pluck, short and woody."""
    x = _t(dur)
    ph = 2 * np.pi * f * x
    tone = np.sin(ph) + 0.55 * np.sin(2 * ph) * np.exp(-x * 9) + 0.3 * np.sin(3 * ph) * np.exp(-x * 14)
    return (tone * np.minimum(1, x / 0.002) * np.exp(-x * 7) * vel).astype(np.float32)


def kazoo(f, dur, vel):
    """Kazoo: buzzy, nasal, wobbly."""
    x = _t(dur)
    ff = f * (1 + 0.01 * np.sin(2 * np.pi * 6 * x))
    ph = (np.cumsum(ff) / SR) % 1.0
    raw = 2 * ph - 1 + 0.6 * np.sign(np.sin(2 * np.pi * np.cumsum(ff) / SR))
    b, a = signal.butter(2, [500 / (SR / 2), 2600 / (SR / 2)], "band")
    env = np.minimum(1, x / 0.02) * np.minimum(1, np.maximum(0, dur - x) / 0.05)
    return (signal.lfilter(b, a, raw) * env * vel).astype(np.float32)


def _lp16(x, k):
    return np.convolve(x, np.ones(k) / k, "same")


def bbx(kind, vel, rng):
    """Beatbox mouth drums: 'b' kick, 'k' rimshot-snare, 't' hat."""
    if kind == "b":
        x = _t(0.18)
        return (np.sin(2 * np.pi * np.cumsum(60 + 90 * np.exp(-x * 40)) / SR) * np.exp(-x * 22) + _lp16(rng.normal(0, 1, len(x)), 6) * np.exp(-x * 80) * 0.4) * vel
    if kind == "k":
        x = _t(0.14)
        b, a = signal.butter(2, [900 / (SR / 2), 4500 / (SR / 2)], "band")
        return signal.lfilter(b, a, rng.normal(0, 1, len(x))) * np.exp(-x * 35) * vel * 1.4
    x = _t(0.06)
    b, a = signal.butter(2, 5000 / (SR / 2), "high")
    return signal.lfilter(b, a, rng.normal(0, 1, len(x))) * np.exp(-x * 70) * vel


def _jingle(buf, t0, beat, base, inst, vel, pan=0.0, upto=5, rng=None):
    for k, (o, m, d) in enumerate(JINGLE[:upto]):
        f = mtof(base + m)
        if inst == "glock":
            sig_ = bell(f * 2, 1.2, vel)
        elif inst == "box":
            sig_ = musicbox_w(f * 2, 1.6, vel)
        elif inst == "kazoo":
            sig_ = kazoo(f, d * beat * 0.92, vel)
        elif inst == "square":
            sig_ = square(f, d * beat * 0.9, vel, 0.25, 0.006)
        elif inst == "uke":
            sig_ = uke(f, 0.6, vel, rng)
        else:
            sig_ = epiano(f, d * beat * 1.5, vel)
        _add(buf, t0 + o * beat, sig_, pan)


def _ep16(buf, style, t0, b, ch, beat, rng):
    root = ch[0] - 24
    bar = 4 * beat
    if style == "uke_clap":                # everyday scenes: strummed uke, handclaps, glock quotes the earworm
        for o, d in ((0, 1), (1, -1), (1.5, 1), (2.5, -1), (3, 1), (3.5, -1)):
            for i, m in enumerate(ch[::d]):
                _add(buf, t0 + o * beat + i * 0.012, uke(mtof(m), 0.5, 0.035, rng), 0.25)
        for k in (1, 3):
            _add(buf, t0 + k * beat, clap(0.13, rng), 0.05)
        _add(buf, t0, kick(0.35), 0)
        _add(buf, t0 + 2 * beat, kick(0.3), 0)
        for k in range(8):
            _add(buf, t0 + k * beat / 2, hat(0.02, rng), 0.35)
        _add(buf, t0, synth_bass(mtof(root), beat * 1.6, 0.1, 0.3), 0)
        _add(buf, t0 + 2 * beat, synth_bass(mtof(root + 7), beat * 1.6, 0.09, 0.3), 0)
        if b % 2 == 0:
            _jingle(buf, t0, beat, 72, "glock", 0.035, -0.3)
    elif style == "musicbox_night":        # 2 AM: the earworm on a worn music box, slow and a little off
        _jingle(buf, t0, beat, 72, "box", 0.06, 0.2)
        _add(buf, t0, pad([mtof(m) for m in ch], bar + 0.6, 0.035, 0.2), 0)
        _add(buf, t0, crackle(bar, 0.05, rng), 0)
        _add(buf, t0, kick(0.16), 0)
    elif style == "beatbox_studio":        # inside the head: beatbox groove, tape-wobble chip lead plays the loop
        pat = "b.t.k.t.b.btk.tt"
        for k, c in enumerate(pat):
            if c != ".":
                _add(buf, t0 + k * beat / 4, bbx(c, 0.16 if c != "t" else 0.05, rng), 0.0 if c != "t" else 0.3)
        for o, m in ((0, 0), (1.5, 0), (2, 7), (3, 5)):
            _add(buf, t0 + o * beat, sub808(mtof(root + m), beat * 0.9, 0.1), 0)
        _jingle(buf, t0, beat, 72, "square", 0.02, 0.25)
    elif style == "kazoo_pop":             # the catchy formula: kazoo + glock pop, bouncy and silly
        _jingle(buf, t0, beat, 72 if b % 2 == 0 else 74, "kazoo", 0.05, -0.15)
        for k in range(4):
            _add(buf, t0 + k * beat, kick(0.42), 0)
            if k % 2:
                _add(buf, t0 + k * beat, clap(0.14, rng), 0)
        for k in range(8):
            _add(buf, t0 + k * beat / 2, synth_bass(mtof(root + (12 if k % 2 else 0)), beat * 0.4, 0.1, 0.6), 0)
            _add(buf, t0 + k * beat / 2, hat(0.03, rng), 0.35)
        _add(buf, t0 + 3.5 * beat, bell(mtof(ch[3] + 24), 0.8, 0.03), 0.5)
    elif style == "loop_tape":             # the unfinished loop: the earworm is cut off after 3 notes, over and over
        _jingle(buf, t0, beat, 74, "keys", 0.05, -0.2, upto=3)
        _jingle(buf, t0 + 2 * beat, beat, 74, "keys", 0.04, 0.2, upto=3)
        _add(buf, t0, pad([mtof(m) for m in ch], bar + 0.4, 0.03, 0.3), 0)
        for k in range(4):
            _add(buf, t0 + k * beat, tock(0.04, k == 0), -0.3)
        _add(buf, t0, kick(0.32), 0)
        _add(buf, t0 + 2.5 * beat, kick(0.22), 0)
        _add(buf, t0 + 2 * beat, snare(0.08, rng), 0.1)
        _add(buf, t0, crackle(bar, 0.06, rng), 0)
    elif style == "lab_bounce":            # the lab: clean marimba pulse, finger snaps, glock quotes the earworm up high
        for k in range(8):
            m = ch[(0, 2, 1, 3, 2, 1, 3, 2)[k]] + 12
            _add(buf, t0 + k * beat / 2, marimba(mtof(m), 0.4, 0.06 if k % 2 == 0 else 0.04), 0.35 * (-1) ** k)
        for k in (1, 3):
            _add(buf, t0 + k * beat, clap(0.09, rng), 0.2)
        _add(buf, t0, kick(0.34), 0)
        _add(buf, t0 + 2 * beat, kick(0.28), 0)
        _add(buf, t0, synth_bass(mtof(root), beat * 1.8, 0.09, 0.3), 0)
        _add(buf, t0 + 2 * beat, synth_bass(mtof(root + 5), beat * 1.8, 0.08, 0.3), 0)
        if b % 4 == 1:
            _jingle(buf, t0, beat, 84, "glock", 0.025, 0.4)
    elif style == "lofi_fix":              # the fixes: calm lo-fi, warm keys, vinyl; the jingle finally gets its ending
        for i, m in enumerate(ch):
            _add(buf, t0 + i * 0.02, epiano(mtof(m), bar * 0.9, 0.035), -0.2 + 0.13 * i)
        _add(buf, t0, kick(0.32), 0)
        _add(buf, t0 + 2.5 * beat, kick(0.24), 0)
        for k in (1, 3):
            _add(buf, t0 + k * beat, snare(0.07, rng), 0.1)
        for k in range(8):
            _add(buf, t0 + k * beat / 2 + (0.03 if k % 2 else 0), hat(0.02, rng), 0.3)
        _add(buf, t0, synth_bass(mtof(root), bar * 0.8, 0.08, 0.3), 0)
        _add(buf, t0, crackle(bar, 0.08, rng), 0)
        if b % 4 == 3:
            _jingle(buf, t0, beat, 72, "uke", 0.04, 0.3, rng=rng)


def music_cue(name, dur, seed=0):
    bpm, chords, style = CUES[name]
    rng = np.random.default_rng(seed + len(name))
    beat = 60 / bpm
    bar = 4 * beat
    buf = np.zeros((int(dur * SR) + SR, 2), np.float32)
    nb = int(dur / bar) + 2
    for b in range(nb):
        t0 = b * bar
        ch = chords[b % 4]
        root = ch[0] - 24 if style != "mystery" else ch[0] - 24
        if style.startswith("chip"):
            _chip(buf, style, t0, b, ch, beat, rng)
            continue
        if style in EP16:
            _ep16(buf, style, t0, b, ch, beat, rng)
            continue
        if style in EP15:
            _ep15(buf, style, t0, b, ch, beat, rng)
            continue
        if style in EP14:
            _ep14(buf, style, t0, b, ch, beat, rng)
            continue
        if style in EP13:
            _ep13(buf, style, t0, b, ch, beat, rng)
            continue
        if style in EP12:
            _ep12(buf, style, t0, b, ch, beat, rng)
            continue
        if style in EP11:
            _ep11(buf, style, t0, b, ch, beat, rng)
            continue
        if style in ("darkpop", "summerpop", "lofi_rain", "trapdark", "indie_hope", "musicbox"):
            _ep10(buf, style, t0, b, ch, beat, rng)
            continue
        _add(buf, t0, pad([mtof(m) for m in ch], bar + 0.9, 0.055 if style != "emotional" else 0.04, 0.25), pan=0)
        bx = _t(bar)
        bass = (np.sin(2 * np.pi * mtof(root) * bx) + 0.2 * np.sin(2 * np.pi * 2 * mtof(root) * bx)) * np.minimum(1, bx / 0.03) * np.exp(-bx * 0.5)
        _add(buf, t0, bass, 0, 0.13 if style != "mystery" else 0.09)
        if style == "mystery":
            for k in range(2):
                m = [69, 72, 76, 79, 81][rng.integers(0, 5)]
                _add(buf, t0 + k * 2 * beat + rng.uniform(0, 0.2), bell(mtof(m), 3.0, 0.05), rng.uniform(-0.6, 0.6))
        elif style == "curious":
            pattern = [0, 2, 1, 3, 2, 1, 3, 2]
            for k, idx in enumerate(pattern):
                m = ch[idx] + 12
                _add(buf, t0 + k * beat / 2, pluck(mtof(m), 0.6, 0.075 * (1.0 if k % 2 == 0 else 0.7)), -0.35 + 0.1 * (k % 4))
            for k in range(8):
                _add(buf, t0 + k * beat / 2, hat(0.025 if k % 2 else 0.035, rng), 0.4)
            for k in (0, 2):
                _add(buf, t0 + k * beat, kick(0.2), 0)
        elif style == "discovery":
            seq = [0, 1, 2, 3, 2, 1, 2, 3, 0, 1, 2, 3, 2, 3, 1, 2]
            for k, idx in enumerate(seq):
                m = ch[idx] + 12
                _add(buf, t0 + k * beat / 4, pluck(mtof(m), 0.35, 0.05), 0.3 if k % 2 else -0.3)
            for k in range(4):
                _add(buf, t0 + k * beat, kick(0.16), 0)
                _add(buf, t0 + k * beat + beat / 2, hat(0.03, rng), 0.3)
        elif style == "emotional":
            for k, m in enumerate(ch):
                _add(buf, t0 + k * 0.03, piano(mtof(m), 3.5, 0.06), -0.2 + 0.13 * k)
            if b % 2 == 1:
                for k in range(3):
                    m = ch[rng.integers(1, 4)] + 12
                    _add(buf, t0 + (k + 1) * beat + rng.uniform(0, 0.05), piano(mtof(m), 2.5, 0.05), 0.2)
        elif style == "uplift":
            for k, m in enumerate(ch):
                _add(buf, t0 + k * 0.02, piano(mtof(m), 2.4, 0.05), -0.2 + 0.12 * k)
                _add(buf, t0 + 2 * beat + k * 0.02, piano(mtof(m), 1.8, 0.035), -0.2 + 0.12 * k)
            for k in range(4):
                _add(buf, t0 + k * beat, kick(0.18 if k in (0, 2) else 0.0), 0)
                if k in (1, 3):
                    _add(buf, t0 + k * beat, brush(0.06, rng), 0.1)
                _add(buf, t0 + k * beat + beat / 2, hat(0.025, rng), 0.35)
            if b % 2 == 0:
                for k in range(4):
                    m = [72, 74, 76, 79, 81][rng.integers(0, 5)]
                    _add(buf, t0 + k * beat + beat / 2, bell(mtof(m), 1.4, 0.03), 0.25)
        elif style == "drive":              # energetic: four-on-the-floor, claps, 8th bass, 16th arps
            for k in range(4):
                _add(buf, t0 + k * beat, kick(0.42), 0)
                if k in (1, 3):
                    _add(buf, t0 + k * beat, clap(0.16, rng), 0.05)
            for k in range(16):
                _add(buf, t0 + k * beat / 4, hat(0.05 if k % 4 == 2 else 0.022, rng), 0.35)
            for k in range(8):
                m = ch[0] - 24 + (12 if k % 2 else 0)
                _add(buf, t0 + k * beat / 2, synth_bass(mtof(m), beat / 2 * 0.9, 0.16), 0)
            arp = [0, 1, 2, 3, 2, 1, 2, 3]
            for k in range(16):
                m = ch[arp[k % 8]] + 12
                _add(buf, t0 + k * beat / 4, pluck(mtof(m), 0.25, 0.04 if k % 2 else 0.055), -0.4 + 0.8 * ((k % 4) / 3))
            if b % 4 == 3:                    # build into the next phrase
                for k in range(8):
                    _add(buf, t0 + 2 * beat + k * beat / 4, clap(0.05 + 0.02 * k, rng), 0)
        elif style == "horror":             # low drone, dissonant music-box bells, slow heartbeat, reversed swells
            x = _t(bar + 0.5)
            drone = (np.sin(2 * np.pi * mtof(ch[0] - 12) * x) + 0.5 * np.sin(2 * np.pi * mtof(ch[1] - 12) * x * 1.003)) * 0.07
            _add(buf, t0, drone * np.clip(np.minimum(x / 0.8, (bar + 0.5 - x) / 0.8), 0, 1), 0)
            for k in range(3):
                m = [ch[2] + 24, ch[3] + 24, ch[1] + 24][k]
                _add(buf, t0 + k * beat * 1.3 + rng.uniform(0, 0.15), bell(mtof(m), 2.4, 0.035), rng.uniform(-0.7, 0.7))
            for k in (0, 2):
                _add(buf, t0 + k * beat, kick(0.32), 0)
                _add(buf, t0 + k * beat + 0.22, kick(0.2), 0)
            if b % 2 == 1:
                xs = _t(beat * 2)
                n = rng.normal(0, 1, len(xs))
                bb, aa = signal.butter(2, [600 / (SR / 2), 2400 / (SR / 2)], "band")
                _add(buf, t0 + beat * 2, signal.lfilter(bb, aa, n) * (xs / xs[-1]) ** 3 * 0.05, 0)
        elif style == "noirjazz":           # walking bass, brushes, rhodes stabs, ride cymbal
            walk = [0, 3, 5, 7, 8, 7, 5, 3]
            for k in range(8):
                _add(buf, t0 + k * beat / 2, pluck(mtof(ch[0] - 24 + walk[k]), beat / 2, 0.16), -0.1)
            for k in range(8):
                _add(buf, t0 + k * beat / 2 + (0.06 if k % 2 else 0), hat(0.03 if k % 2 else 0.05, rng), 0.35)
            for k in (1, 3):
                _add(buf, t0 + k * beat, brush(0.09, rng), 0.1)
            for k, off in enumerate((0.5, 2.5)):
                for m in ch:
                    _add(buf, t0 + off * beat, epiano(mtof(m + 12), 0.6, 0.035), -0.2 + 0.1 * k)
            _add(buf, t0, kick(0.3), 0)
        elif style == "funk":               # syncopated slap bass, claps, guitar-ish chops
            pat = [0, 0.75, 1.5, 2.0, 2.75, 3.25]
            for k, at in enumerate(pat):
                m = ch[0] - 24 + (12 if k % 3 == 2 else 0)
                _add(buf, t0 + at * beat, synth_bass(mtof(m), 0.2, 0.2, 0.6), 0)
            for k in (0, 2.5):
                _add(buf, t0 + k * beat, kick(0.45), 0)
            for k in (1, 3):
                _add(buf, t0 + k * beat, clap(0.16, rng), 0.05)
            for k in range(16):
                _add(buf, t0 + k * beat / 4, hat(0.04 if k % 2 else 0.02, rng), 0.4)
            for at in (0.5, 1.5, 2.5, 3.5):
                _add(buf, t0 + at * beat, stab([mtof(m + 12) for m in ch[1:]], 0.15, 0.06), 0.3)
        elif style == "quirky":             # comedic overthinking: pizzicato bass, staccato plucks, clock ticks
            for k in range(8):
                m = ch[0] - 12 if k % 2 == 0 else ch[2] - 12
                _add(buf, t0 + k * beat / 2, pluck(mtof(m), 0.18, 0.12), -0.1)
            for k in range(16):
                if k % 3 != 1:
                    _add(buf, t0 + k * beat / 4, pluck(mtof(ch[(k * 2) % 4] + 12), 0.12, 0.05), 0.4 if k % 2 else -0.4)
            for k in range(8):
                _add(buf, t0 + k * beat / 2, hat(0.05 if k % 2 else 0.02, rng), 0.3)
            for k in (0, 2):
                _add(buf, t0 + k * beat, kick(0.3), 0)
            _add(buf, t0 + 3 * beat, clap(0.1, rng), 0)
        elif style == "stakes":             # emotional tension: piano + heartbeat pulse + rising strings
            for k, m in enumerate(ch):
                _add(buf, t0 + k * 0.03, piano(mtof(m), 3.0, 0.06), -0.2 + 0.13 * k)
            for k in range(4):
                _add(buf, t0 + k * beat, kick(0.35 if k % 2 == 0 else 0.22), 0)
            for k in range(8):
                _add(buf, t0 + k * beat / 2, synth_bass(mtof(ch[0] - 24), beat / 2 * 0.8, 0.08, 0.3), 0)
            _add(buf, t0, pad([mtof(m + 12) for m in ch[1:]], bar + 0.5, 0.03 + 0.01 * (b % 4), 0.5), 0.1)
        elif style == "thriller":           # tense: 16th pulse bass, ticking hats, stabs, swells
            for k in range(16):
                m = ch[0] - 24
                _add(buf, t0 + k * beat / 4, synth_bass(mtof(m), beat / 4 * 0.85, 0.15 if k % 4 == 0 else 0.09, 0.4), 0)
                _add(buf, t0 + k * beat / 4, hat(0.04 if k % 2 else 0.018, rng), 0.45 if k % 2 else -0.45)
            for k in (0, 2):
                _add(buf, t0 + k * beat, kick(0.45), 0)
            _add(buf, t0 + 2.75 * beat, kick(0.3), 0)
            _add(buf, t0 + 3 * beat, clap(0.12, rng), 0)
            if b % 2 == 0:
                _add(buf, t0, stab([mtof(m + 12) for m in ch[:3]], 0.5, 0.09), -0.2)
                _add(buf, t0 + 1.5 * beat, stab([mtof(m + 12) for m in ch[:3]], 0.35, 0.06), 0.2)
            if b % 4 == 3:
                x = _t(bar)
                n = rng.normal(0, 1, len(x))
                sw = np.zeros_like(x)
                for i in range(0, len(x), 2048):
                    fc = 400 + 5000 * (i / len(x)) ** 2
                    bb, aa = signal.butter(2, [fc * 0.7 / (SR / 2), min(0.99, fc * 1.3 / (SR / 2))], "band")
                    sw[i:i + 2048] = signal.lfilter(bb, aa, n[i:i + 2048])
                _add(buf, t0, sw * (x / bar) ** 2 * 0.06, 0)
    # gentle room reverb
    L = int(1.8 * SR)
    ir = rng.normal(0, 1, L) * np.exp(-np.arange(L) / SR / 0.55)
    ir = np.convolve(ir, np.ones(16) / 16, "same")
    ir /= np.sqrt(np.sum(ir ** 2))
    for c in range(2):
        wet = signal.fftconvolve(buf[:, c], ir, mode="full")[: len(buf)]
        buf[:, c] = buf[:, c] + 0.3 * wet
    buf = buf[: int(dur * SR)]
    return buf / max(1e-6, np.abs(buf).max())


# ----------------------------------------------------------------------------- sound effects
def sfx(name, rng=None):
    rng = rng or np.random.default_rng(len(name))

    def lp(x, k):
        return np.convolve(x, np.ones(k) / k, "same")
    if name == "pop":
        x = _t(0.1)
        return np.sin(2 * np.pi * (500 + 1300 * x / 0.1) * x) * np.exp(-x * 45) * 0.45
    if name == "whoosh":
        x = _t(0.55)
        env = np.sin(np.pi * np.clip(x / 0.55, 0, 1)) ** 2
        n = rng.normal(0, 1, len(x))
        b, a = signal.butter(2, [300 / (SR / 2), 3000 / (SR / 2)], "band")
        return signal.lfilter(b, a, n) * env * 0.5
    if name == "whoosh_up":
        x = _t(0.9)
        n = rng.normal(0, 1, len(x))
        out = np.zeros_like(x)
        for i in range(0, len(x), 2048):
            f = 300 + 3000 * (i / len(x))
            b, a = signal.butter(2, [f * 0.7 / (SR / 2), min(0.99, f * 1.4 / (SR / 2))], "band")
            out[i:i + 2048] = signal.lfilter(b, a, n[i:i + 2048])
        return out * (x / 0.9) ** 2 * 0.45
    if name == "impact":
        x = _t(1.6)
        boom = np.sin(2 * np.pi * np.cumsum(38 + 60 * np.exp(-x * 6)) / SR) * np.exp(-x * 3.2)
        return (boom + lp(rng.normal(0, 1, len(x)), 40) * np.exp(-x * 9) * 1.5) * 0.6
    if name == "ding":
        x = _t(1.4)
        return (np.sin(2 * np.pi * 1568 * x) + 0.5 * np.sin(2 * np.pi * 2349 * x)) * np.exp(-x * 4) * 0.16
    if name == "rec_on":
        x = _t(0.22)
        return (np.sin(2 * np.pi * 880 * x) * (x < 0.09) + np.sin(2 * np.pi * 1320 * x) * (x >= 0.11)) * 0.18
    if name == "rec_off":
        x = _t(0.22)
        return (np.sin(2 * np.pi * 1320 * x) * (x < 0.09) + np.sin(2 * np.pi * 880 * x) * (x >= 0.11)) * 0.18
    if name == "send":
        return np.concatenate([sfx("whoosh", rng)[: int(0.35 * SR)] * 0.7, sfx("pop", rng)])
    if name == "click":
        x = _t(0.03)
        return (rng.normal(0, 1, len(x)) * np.exp(-x * 250) * 0.35 + np.sin(2 * np.pi * 2400 * x) * np.exp(-x * 200) * 0.2)
    if name == "shutter":
        x = _t(0.18)
        n = rng.normal(0, 1, len(x))
        return (n * (np.exp(-x * 60) + 0.7 * np.exp(-np.clip(x - 0.07, 0, None) * 70) * (x > 0.07))) * 0.3
    if name == "tape":
        x = _t(2.6)
        hum = (np.sin(2 * np.pi * 110 * x) * 0.2 + lp(rng.normal(0, 1, len(x)), 3) * 0.15) * (0.6 + 0.4 * np.sin(2 * np.pi * 7 * x))
        clk = np.zeros_like(x)
        clk[: int(0.03 * SR)] = rng.normal(0, 1, int(0.03 * SR)) * np.exp(-_t(0.03) * 150)
        return (hum * np.clip(np.minimum(x / 0.2, (2.6 - x) / 0.5), 0, 1) * 0.25 + clk * 0.5) * 0.7
    if name == "buzz":
        x = _t(0.35)
        return np.sign(np.sin(2 * np.pi * 110 * x)) * np.exp(-x * 6) * 0.08
    if name == "deflate":
        x = _t(0.8)
        return np.sin(2 * np.pi * np.cumsum(330 * np.exp(-x * 2.2) + 60) / SR) * np.exp(-x * 2.5) * 0.25
    if name == "bass_drop":
        x = _t(1.2)
        return np.sin(2 * np.pi * 55 * x) * np.exp(-x * 2.2) * 0.55
    if name == "wahwah":
        out = []
        for k, f in enumerate((392, 370, 349, 330)):
            x = _t(0.32 if k < 3 else 0.7)
            vib = 1 + (0.015 * np.sin(2 * np.pi * 6 * x) if k == 3 else 0)
            tone = sum(np.sin(2 * np.pi * f * h * vib * x) / h for h in (1, 2, 3, 4))
            out.append(tone * np.minimum(1, x / 0.03) * np.clip((len(x) / SR - x) / 0.08, 0, 1))
        return np.concatenate(out) * 0.07
    if name == "sparkle":
        x = _t(1.2)
        out = np.zeros_like(x)
        for k in range(7):
            f = rng.uniform(2500, 5000)
            d = int(k * 0.09 * SR)
            xx = x[: len(x) - d]
            out[d:] += np.sin(2 * np.pi * f * xx) * np.exp(-xx * 9)
        return out * 0.06
    if name == "riser":
        x = _t(1.6)
        tone = np.sin(2 * np.pi * np.cumsum(200 + 600 * (x / 1.6) ** 2) / SR)
        wu = sfx("whoosh_up", rng)
        air = np.zeros_like(x)
        air[len(x) - len(wu):] = wu
        return tone * 0.12 * (x / 1.6) ** 2 + air * 0.6
    if name == "page":
        x = _t(0.18)
        return lp(rng.normal(0, 1, len(x)), 6) * np.sin(np.pi * np.clip(x / 0.18, 0, 1)) * 0.15
    if name == "step":
        x = _t(0.09)
        return lp(rng.normal(0, 1, len(x)), 25) * np.exp(-x * 55) * 0.5
    if name == "on_air":
        x = _t(0.6)
        hum = (np.sin(2 * np.pi * 60 * x) * 0.1 + rng.normal(0, 1, len(x)) * 0.01) * np.exp(-x * 4)
        clk = sfx("click", rng)
        hum[: len(clk)] += clk
        return hum
    if name == "birds":
        x = _t(6.0)
        out = np.zeros_like(x)
        for k in range(10):
            s = int(rng.uniform(0, 5.4) * SR)
            f0 = rng.uniform(2800, 4200)
            xx = _t(0.18)
            chirp = np.sin(2 * np.pi * np.cumsum(f0 + 900 * np.sin(2 * np.pi * 14 * xx)) / SR) * np.sin(np.pi * xx / 0.18)
            out[s:s + len(xx)] += chirp
        return out * 0.03
    if name == "city":
        x = _t(8.0)
        n = rng.normal(0, 1, len(x))
        b, a = signal.butter(2, 400 / (SR / 2), "low")
        return signal.lfilter(b, a, n) * 0.06 * (0.8 + 0.2 * np.sin(2 * np.pi * 0.2 * x))
    if name == "crowd":
        x = _t(3.0)
        n = rng.normal(0, 1, len(x))
        b, a = signal.butter(2, [250 / (SR / 2), 1600 / (SR / 2)], "band")
        return signal.lfilter(b, a, n) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 1.7 * x))) * 0.05
    if name == "ticks":                      # fast clock ticking (time flying by)
        x = _t(2.4)
        out = np.zeros_like(x)
        for k in range(16):
            s = int(k * 0.15 * SR)
            c = _t(0.025)
            tk = np.sin(2 * np.pi * (3200 if k % 2 else 2600) * c) * np.exp(-c * 260)
            out[s:s + len(c)] += tk[: max(0, len(out) - s)]
        return out * 0.2
    if name == "alarm":
        x = _t(0.9)
        gate = ((x % 0.22) < 0.12).astype(float)
        return np.sign(np.sin(2 * np.pi * 1046 * x)) * 0.3 * gate * np.sin(2 * np.pi * 523 * x) ** 2 * 0.25 + \
            np.sin(2 * np.pi * 1046 * x) * gate * 0.08
    if name == "swipe":
        x = _t(0.16)
        n = rng.normal(0, 1, len(x))
        b, a = signal.butter(2, [1500 / (SR / 2), 7000 / (SR / 2)], "band")
        return signal.lfilter(b, a, n) * np.sin(np.pi * x / 0.16) ** 2 * 0.22
    if name == "stamp":
        x = _t(0.35)
        thud = np.sin(2 * np.pi * np.cumsum(90 + 140 * np.exp(-x * 30)) / SR) * np.exp(-x * 14)
        return (thud + lp(rng.normal(0, 1, len(x)), 8) * np.exp(-x * 60) * 0.6) * 0.45
    if name == "scratch":
        x = _t(0.45)
        f = 600 + 900 * np.sin(2 * np.pi * 2.2 * x)
        n = rng.normal(0, 1, len(x))
        b, a = signal.butter(2, [400 / (SR / 2), 4000 / (SR / 2)], "band")
        return (signal.lfilter(b, a, n) * 0.5 + np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.3) * np.exp(-x * 5) * 0.35
    if name == "heartbeat":
        x = _t(0.8)
        out = np.zeros_like(x)
        for s0, g in ((0.0, 1.0), (0.22, 0.7)):
            c = _t(0.18)
            beat = np.sin(2 * np.pi * 52 * c) * np.exp(-c * 22)
            s = int(s0 * SR)
            out[s:s + len(c)] += beat * g
        return out * 0.6
    if name == "chime":
        x = _t(1.6)
        out = np.zeros_like(x)
        for k, f in enumerate((1047, 1319, 1568, 2093)):
            s = int(k * 0.07 * SR)
            xx = x[: len(x) - s]
            out[s:] += np.sin(2 * np.pi * f * xx) * np.exp(-xx * 3.5) * 0.06
        return out
    if name == "glass":                      # glass shatter
        x = _t(1.3)
        out = np.zeros_like(x)
        for k in range(26):
            s = int(rng.uniform(0, 0.5) * SR)
            f = rng.uniform(2500, 7500)
            xx = x[: len(x) - s]
            out[s:] += np.sin(2 * np.pi * f * xx) * np.exp(-xx * rng.uniform(18, 40)) * rng.uniform(0.3, 1)
        hit = lp(rng.normal(0, 1, len(x)), 3) * np.exp(-x * 14)
        return (out * 0.05 + hit * 0.35 + sfx("impact", rng)[: len(x)] * 0.4)
    if name == "crack":
        x = _t(0.5)
        out = np.zeros_like(x)
        for k in range(6):
            s = int((k * 0.05 + rng.uniform(0, 0.02)) * SR)
            c = rng.normal(0, 1, int(0.012 * SR)) * np.exp(-_t(0.012) * 300)
            out[s:s + len(c)] += c * (0.6 + 0.1 * k)
        return out * 0.5
    if name == "magic":                      # memory sphere appears
        x = _t(1.5)
        out = np.zeros_like(x)
        for k, m in enumerate((76, 79, 83, 88, 91)):
            s = int(k * 0.06 * SR); xx = x[: len(x) - s]
            out[s:] += np.sin(2 * np.pi * mtof(m) * xx) * np.exp(-xx * 2.5) * 0.05
        wu = sfx("whoosh_up", rng)
        out[: len(wu)] += wu[: len(x)] * 0.4
        return out
    if name == "engine":                     # ep10: sports-car rev
        x = _t(1.4)
        f = 55 + 70 * np.minimum(1, x / 0.5) ** 0.7 - 20 * np.maximum(0, x - 0.8)
        ph = np.cumsum(f) / SR
        saw = 2 * (ph % 1.0) - 1
        return lp(saw, 12) * np.minimum(1, x / 0.05) * np.exp(-np.maximum(0, x - 0.9) * 4) * 0.35
    if name == "bikebell":
        x = _t(0.9)
        return (np.sin(2 * np.pi * 2300 * x) + 0.6 * np.sin(2 * np.pi * 3170 * x)) * np.exp(-x * 6) * 0.18
    if name == "notif":
        x = _t(0.35)
        return np.concatenate([np.sin(2 * np.pi * 1568 * x[:3000]) * np.exp(-x[:3000] * 30), np.sin(2 * np.pi * 2093 * x) * np.exp(-x * 14)]) * 0.25
    if name == "rain":
        x = _t(2.5)
        n = rng.normal(0, 1, len(x))
        return lp(n, 4) * 0.05 * np.minimum(1, x / 0.3) * np.minimum(1, (2.5 - x) / 0.4)
    if name == "skid":
        x = _t(0.6)
        return np.sin(2 * np.pi * (900 + 300 * np.sin(x * 60)) * x) * rng.uniform(0.6, 1, len(x)) * np.exp(-x * 4) * 0.12
    if name == "tock":                       # ep13: single wooden clock tick
        return tock(0.6)
    if name == "bong":                       # big clock-tower bell
        x = _t(3.0)
        out = sum(np.sin(2 * np.pi * f * x) * np.exp(-x * d) * g for f, d, g in ((110, 1.0, 0.6), (220.5, 1.4, 0.35), (264, 2.0, 0.25), (331, 2.4, 0.2), (440.7, 3.0, 0.12)))
        return out * np.minimum(1, x / 0.005) * 0.55
    if name == "wind":                       # free-fall air rush
        x = _t(2.4)
        n = rng.normal(0, 1, len(x))
        b, a = signal.butter(2, [200 / (SR / 2), 1400 / (SR / 2)], "band")
        env = np.minimum(1, x / 0.6) * np.minimum(1, (2.4 - x) / 0.4)
        return signal.lfilter(b, a, n) * env * (0.6 + 0.4 * np.sin(2 * np.pi * 1.3 * x)) * 0.5
    if name == "boing":                      # bounce into the net
        x = _t(0.6)
        return np.sin(2 * np.pi * np.cumsum(180 + 120 * np.sin(2 * np.pi * 9 * x) * np.exp(-x * 4)) / SR) * np.exp(-x * 5) * 0.4
    if name == "copy":                       # copy-paste: two short digital blips + stutter
        x = _t(0.3)
        sq = np.sign(np.sin(2 * np.pi * 1320 * x)) * ((x < 0.05) | ((x > 0.1) & (x < 0.15)))
        return sq * 0.12 * np.exp(-x * 6)
    if name == "ffwd":                       # fast-forward: rising warble
        x = _t(1.0)
        f = 300 * 2 ** (x * 3)
        return np.sin(2 * np.pi * np.cumsum(f * (1 + 0.05 * np.sin(2 * np.pi * 30 * x))) / SR) * np.sin(np.pi * x) * 0.14
    if name == "projector":                  # ep14: film projector rattle starting up
        x = _t(1.2)
        out = np.zeros_like(x)
        rate = 8 + 16 * np.minimum(1, x / 0.6)
        ph = np.cumsum(rate) / SR
        hits = np.where(np.diff(np.floor(ph), prepend=0) > 0)[0]
        for h in hits:
            c = proj_click(0.5, rng)
            out[h:h + len(c)] += c[: len(out) - h]
        hum = np.sin(2 * np.pi * 110 * x) * 0.05 * np.minimum(1, x / 0.4)
        return (out + hum) * np.minimum(1, (1.2 - x) / 0.2)
    if name == "proj_off":                   # projector winding down + clunk
        x = _t(0.9)
        out = np.zeros_like(x)
        ph = np.cumsum(24 * np.maximum(0.05, 1 - x / 0.8)) / SR
        for h in np.where(np.diff(np.floor(ph), prepend=0) > 0)[0]:
            c = proj_click(0.4, rng)
            out[h:h + len(c)] += c[: len(out) - h]
        return out + sfx("thud", rng) * 0.3 if False else out
    if name == "klaxon":                     # two-tone alarm
        x = _t(1.0)
        f = np.where((x * 4).astype(int) % 2 == 0, 660, 520)
        ph = 2 * np.pi * np.cumsum(f) / SR
        sq = np.sign(np.sin(ph)) * 0.5 + np.sin(ph) * 0.5
        b, a = signal.butter(2, 3000 / (SR / 2), "low")
        return signal.lfilter(b, a, sq) * 0.16 * np.minimum(1, (1.0 - x) / 0.1)
    if name == "crickets":                   # night ambience
        x = _t(2.0)
        out = np.zeros_like(x)
        for k in range(6):
            t0 = k * 0.33 + rng.uniform(0, 0.05)
            seg = (x > t0) & (x < t0 + 0.12)
            out += np.sin(2 * np.pi * 4300 * x) * seg * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 60 * x))) * 0.05
        return out
    if name == "rustle":                     # blanket / duvet
        x = _t(0.5)
        b, a = signal.butter(2, [800 / (SR / 2), 5000 / (SR / 2)], "band")
        env = np.sin(np.pi * np.clip(x / 0.5, 0, 1)) * (0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 9 * x)))
        return signal.lfilter(b, a, rng.normal(0, 1, len(x))) * env * 0.25
    if name == "bonk":                       # ball bonk
        x = _t(0.25)
        return (np.sin(2 * np.pi * np.cumsum(420 * (1 + 0.6 * np.exp(-x * 40))) / SR) * np.exp(-x * 22) * 0.4)
    if name == "reel":                       # film reel spinning by
        x = _t(0.8)
        out = np.zeros_like(x)
        ph = np.cumsum(30 + 20 * np.sin(np.pi * x / 0.8)) / SR
        for h in np.where(np.diff(np.floor(ph), prepend=0) > 0)[0]:
            c = proj_click(0.3, rng)
            out[h:h + len(c)] += c[: len(out) - h]
        return out * np.sin(np.pi * np.clip(x / 0.8, 0, 1)) + sfx("whoosh", rng)[: len(x)] * 0.5 if len(sfx("whoosh", rng)) >= len(x) else out
    if name == "door_open":                  # ep15: handle click + slow hinge creak
        x = _t(0.9)
        click = np.zeros_like(x)
        c = proj_click(0.7, rng)
        click[:len(c)] += c
        f = 380 + 160 * np.sin(np.pi * x / 0.9) + 30 * np.sin(2 * np.pi * 23 * x)
        creak = signal.sawtooth(2 * np.pi * np.cumsum(f) / SR) * (0.5 + 0.5 * np.sin(2 * np.pi * 31 * x)) ** 2
        b, a = signal.butter(2, [500 / (SR / 2), 2400 / (SR / 2)], "band")
        creak = signal.lfilter(b, a, creak) * np.sin(np.pi * np.clip(x / 0.9, 0, 1)) * 0.25
        return (click + creak).astype(np.float32)
    if name == "door_shut":                  # door closes: thud + latch
        x = _t(0.35)
        thud = np.sin(2 * np.pi * np.cumsum(90 * (1 + np.exp(-x * 30))) / SR) * np.exp(-x * 18) * 0.6
        latch = np.zeros_like(x)
        c = proj_click(0.8, rng)
        latch[int(0.05 * SR):int(0.05 * SR) + len(c)] += c
        return (thud + latch).astype(np.float32)
    if name == "snip":                       # big scissors cutting film
        x = _t(0.22)
        n = rng.normal(0, 1, len(x))
        b, a = signal.butter(2, [2500 / (SR / 2), 9000 / (SR / 2)], "band")
        s1 = signal.lfilter(b, a, n) * np.exp(-((x - 0.02) / 0.012) ** 2) * 0.6
        s2 = signal.lfilter(b, a, n) * np.exp(-((x - 0.11) / 0.02) ** 2) * 0.8
        return (s1 + s2 + np.sin(2 * np.pi * 3200 * x) * np.exp(-((x - 0.11) / 0.01) ** 2) * 0.3).astype(np.float32)
    if name == "clapper":                    # clapperboard snap
        x = _t(0.18)
        return (rng.normal(0, 1, len(x)) * np.exp(-x * 70) * 0.7 + np.sin(2 * np.pi * 900 * x) * np.exp(-x * 60) * 0.3).astype(np.float32)
    if name == "suitcase":                   # suitcase snapping shut + roll away
        x = _t(0.7)
        out = np.zeros_like(x)
        for at in (0.0, 0.07):
            c = proj_click(0.9, rng)
            i = int(at * SR)
            out[i:i + len(c)] += c
        b, a = signal.butter(2, [80 / (SR / 2), 400 / (SR / 2)], "band")
        roll = signal.lfilter(b, a, rng.normal(0, 1, len(x))) * np.clip((x - 0.15) / 0.1, 0, 1) * np.exp(-np.maximum(0, x - 0.3) * 6) * 0.5
        return (out + roll).astype(np.float32)
    if name == "loading":                    # three soft UI blips
        x = _t(0.6)
        out = np.zeros_like(x)
        for k in range(3):
            y = _t(0.08)
            c = np.sin(2 * np.pi * (880 + 110 * k) * y) * np.exp(-y * 40) * 0.25
            i = int(k * 0.18 * SR)
            out[i:i + len(c)] += c
        return out.astype(np.float32)
    if name == "bellhop":                    # hotel desk bell
        x = _t(1.4)
        return ((np.sin(2 * np.pi * 2093 * x) + 0.5 * np.sin(2 * np.pi * 5230 * x) * np.exp(-x * 4)) * np.exp(-x * 2.6) * 0.35).astype(np.float32)
    if name == "bulb":                       # idea lightbulb ping
        x = _t(0.5)
        return (np.sin(2 * np.pi * np.cumsum(1200 + 600 * np.minimum(1, x / 0.05)) / SR) * np.exp(-x * 7) * 0.3).astype(np.float32)
    if name == "jingle":                     # ep16: the earworm itself, hummed (soft vocal-ish 'mm' tone)
        x = _t(1.9)
        out = np.zeros_like(x)
        beat = 60 / 116
        for o, m, d in JINGLE:
            y = _t(d * beat * 0.95)
            f = mtof(72 + m) * (1 + 0.008 * np.sin(2 * np.pi * 5 * y))
            ph = 2 * np.pi * np.cumsum(f) / SR
            tone = (np.sin(ph) + 0.35 * np.sin(2 * ph) + 0.12 * np.sin(3 * ph)) * np.minimum(1, y / 0.03) * np.minimum(1, (y[-1] - y + 1e-3) / 0.05)
            i = int(o * beat * SR)
            out[i:i + len(tone)] += tone[: len(out) - i] * 0.22
        return out.astype(np.float32)
    if name == "chew":                       # squishy gum chewing (3 chews)
        x = _t(0.9)
        out = np.zeros_like(x)
        for k in range(3):
            y = _t(0.16)
            c = lp(rng.normal(0, 1, len(y)), 8) * np.sin(np.pi * y / 0.16) ** 2 * 0.7
            i = int(k * 0.28 * SR)
            out[i:i + len(c)] += c
        return out.astype(np.float32)
    if name == "gum_pop":                    # bubble-gum bubble pops
        x = _t(0.12)
        return (np.sin(2 * np.pi * np.cumsum(700 - 3000 * x) / SR) * np.exp(-x * 45) * 0.5 + rng.normal(0, 1, len(x)) * np.exp(-x * 120) * 0.3).astype(np.float32)
    if name == "tape_stop":                  # tape slowing to a stop
        x = _t(0.8)
        f = 520 * (1 - x / 0.8) ** 2 + 30
        return (np.sin(2 * np.pi * np.cumsum(f) / SR) * (1 - x / 0.8) * 0.35 + lp(rng.normal(0, 1, len(x)), 5) * (1 - x / 0.8) * 0.15).astype(np.float32)
    if name == "pa_chime":                   # supermarket PA 'ding-dong'
        x = _t(1.4)
        a = np.sin(2 * np.pi * 784 * x) * np.exp(-x * 3) * (x < 0.45)
        y = np.maximum(0, x - 0.45)
        bb = np.sin(2 * np.pi * 622 * y) * np.exp(-y * 2.5) * (x >= 0.45)
        return ((a + bb) * 0.3).astype(np.float32)
    if name == "repeat":                     # big REPEAT button: click + rising blip
        x = _t(0.35)
        c = np.zeros_like(x)
        k = proj_click(0.9, rng)
        c[:len(k)] += k
        return (c + np.sin(2 * np.pi * np.cumsum(660 + 900 * np.minimum(1, x / 0.15)) / SR) * np.exp(-x * 9) * 0.25 * (x > 0.04)).astype(np.float32)
    if name == "firework":                   # ep12: launch whistle + boom + crackle
        x = _t(2.2)
        out = np.zeros_like(x)
        n1 = int(0.7 * SR)
        xx = x[:n1]
        out[:n1] += np.sin(2 * np.pi * np.cumsum(1200 + 1600 * xx / 0.7) / SR) * 0.06 * (xx / 0.7)
        xb = x[n1:] - 0.7
        out[n1:] += np.sin(2 * np.pi * np.cumsum(50 + 60 * np.exp(-xb * 10)) / SR) * np.exp(-xb * 4) * 0.6
        nz_ = rng.normal(0, 1, len(xb)) * (rng.random(len(xb)) < 0.004) * 3
        out[n1:] += lp(nz_, 3) * np.exp(-xb * 1.5) * 0.5
        return out
    if name == "crunch":                     # snow footstep
        x = _t(0.16)
        return lp(rng.normal(0, 1, len(x)), 3) * (rng.random(len(x)) < 0.3) * np.exp(-x * 25) * 0.5
    if name == "thud":                       # body hits the ice
        x = _t(0.5)
        return (np.sin(2 * np.pi * np.cumsum(55 + 50 * np.exp(-x * 25)) / SR) * np.exp(-x * 9) + lp(rng.normal(0, 1, len(x)), 20) * np.exp(-x * 25) * 0.8) * 0.6
    if name == "whistle":                    # coach whistle
        x = _t(0.5)
        trill = 1 + 0.5 * (np.sin(2 * np.pi * 34 * x) > 0)
        return np.sin(2 * np.pi * np.cumsum(2700 + 60 * np.sin(2 * np.pi * 34 * x)) / SR) * trill * 0.09 * np.minimum(1, x / 0.02) * np.minimum(1, (0.5 - x) / 0.05)
    if name == "flip":                       # calendar page flip
        x = _t(0.32)
        n = rng.normal(0, 1, len(x))
        b, a = signal.butter(2, [900 / (SR / 2), 6000 / (SR / 2)], "band")
        return signal.lfilter(b, a, n) * np.sin(np.pi * x / 0.32) ** 2 * 0.35
    if name == "cheer":                      # party crowd 'yeah!'
        x = _t(1.6)
        out = np.zeros_like(x)
        for k in range(14):
            f0 = rng.uniform(260, 620)
            ph = np.cumsum(f0 * (1 + 0.12 * np.sin(x * rng.uniform(3, 7)))) / SR
            out += np.tanh(2 * np.sin(2 * np.pi * ph)) * rng.uniform(0.4, 1)
        n = lp(rng.normal(0, 1, len(x)), 4)
        return (out / 14 * 0.25 + n * 0.08) * np.minimum(1, x / 0.08) * np.exp(-np.maximum(0, x - 0.6) * 2.5)
    if name == "rewind":                     # ep11: VHS rewind - sped-up chirps over motor whine
        x = _t(1.1)
        whine = np.sin(2 * np.pi * np.cumsum(900 + 1400 * x / 1.1 + 200 * np.sin(x * 40)) / SR) * 0.08
        n = rng.normal(0, 1, len(x))
        chirp = np.zeros_like(x)
        for i in range(0, len(x), 1400):
            f = rng.uniform(1500, 5000)
            b, a = signal.butter(2, [f * 0.8 / (SR / 2), min(0.99, f * 1.2 / (SR / 2))], "band")
            chirp[i:i + 1400] = signal.lfilter(b, a, n[i:i + 1400]) * rng.uniform(0.2, 1)
        return (whine + chirp * 0.25) * np.minimum(1, x / 0.05) * np.minimum(1, (1.1 - x) / 0.1)
    if name == "vhs":                        # tape click + motor spin-up
        x = _t(0.6)
        click = rng.normal(0, 1, len(x)) * np.exp(-x * 120) * 0.5
        mot = np.sin(2 * np.pi * np.cumsum(60 + 60 * np.minimum(1, x / 0.4)) / SR) * 0.12 * np.minimum(1, x / 0.1) * np.exp(-np.maximum(0, x - 0.4) * 8)
        return click + mot
    if name == "static":                     # TV static burst
        x = _t(0.45)
        return lp(rng.normal(0, 1, len(x)), 2) * 0.22 * np.minimum(1, x / 0.01) * np.exp(-x * 5)
    if name == "glitch":                     # digital stutter
        x = _t(0.35)
        seg = np.sin(2 * np.pi * 620 * x[:900]) * 0.2
        out = np.concatenate([seg, np.zeros(500), seg * 0.8, rng.normal(0, 0.15, 700), seg[:600] * 0.6])
        return out
    if name == "land":                       # feet landing after a jump
        x = _t(0.3)
        return (np.sin(2 * np.pi * np.cumsum(70 + 60 * np.exp(-x * 30)) / SR) * np.exp(-x * 18) + lp(rng.normal(0, 1, len(x)), 30) * np.exp(-x * 30)) * 0.45
    if name == "zap":                        # electrode zap
        x = _t(0.5)
        return np.sign(np.sin(2 * np.pi * (180 + 40 * np.sin(x * 90)) * x)) * rng.uniform(0.5, 1, len(x)) * np.exp(-x * 7) * 0.12
    if name in ("coin", "powerup", "hurt", "blip", "levelup"):   # ep09 8-bit sfx
        def sq(f0, f1, d, v=0.22, duty=0.5):
            x = _t(d)
            f = f0 + (f1 - f0) * x / d
            ph = np.cumsum(f) / SR
            return np.where((ph % 1.0) < duty, 1.0, -1.0) * np.exp(-x * 3) * v
        if name == "coin":
            return np.concatenate([sq(988, 988, 0.07), sq(1319, 1319, 0.22)])
        if name == "blip":
            return sq(880, 1320, 0.06, 0.16, 0.25)
        if name == "hurt":
            x = _t(0.35)
            n = np.repeat(rng.choice([-1.0, 1.0], len(x) // 12 + 1), 12)[: len(x)]
            return (sq(420, 90, 0.35, 0.2) + n * 0.12 * np.exp(-x * 9))
        if name == "powerup":
            return np.concatenate([sq(mtof(m), mtof(m), 0.06, 0.18, 0.25) for m in (60, 64, 67, 72, 76, 79, 84)])
        if name == "levelup":
            return np.concatenate([sq(mtof(m), mtof(m), d, 0.2) for m, d in ((72, 0.1), (76, 0.1), (79, 0.1), (84, 0.45))])
    raise ValueError(name)


# ----------------------------------------------------------------------------- mix
def mix(n, voice, music, fx, amb):
    """voice: mono; music/fx/amb: stereo. Returns stereo float32 at a YouTube-friendly level."""
    v = voice.astype(np.float64)
    win = int(0.03 * SR)
    env = np.sqrt(signal.fftconvolve(v ** 2, np.ones(win) / win, mode="same").clip(0)) + 1e-6
    thr = 0.09
    gain = np.where(env > thr, (thr / env) ** (1 - 1 / 2.6), 1.0)
    gain = signal.fftconvolve(gain, np.ones(int(0.04 * SR)) / (0.04 * SR), mode="same")
    v = v * gain
    v = v / max(1e-6, np.abs(v).max()) * 0.9
    venv = signal.fftconvolve(np.abs(v), np.ones(int(0.3 * SR)) / (0.3 * SR), mode="same")
    duck = 1 - 0.5 * np.clip(venv / 0.06, 0, 1)
    duck = signal.fftconvolve(duck, np.ones(int(0.25 * SR)) / (0.25 * SR), mode="same")
    out = np.zeros((n, 2))
    out[:, 0] = v
    out[:, 1] = v
    out += music * MUSIC_GAIN * duck[:, None] + fx + amb
    peak = np.abs(out).max()
    out = np.tanh(out / max(peak, 1e-6) * 1.4) / np.tanh(1.4) * 0.93
    return out.astype(np.float32)
