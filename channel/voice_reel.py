"""Voice-over audition reel: the same line in several smooth American voices, polished (warm EQ, gentle
compression, de-ess, small room), one card per voice. -> episodes/voice_options.mp4"""
import os, subprocess
import numpy as np, soundfile as sf
from scipy import signal
from PIL import Image, ImageDraw
import sound as SND
import world as WD

LINE = "Ever had an important deadline, knew exactly what to do, but somehow spent three hours scrolling your phone?"
OPTIONS = [
    ("am_michael", 1.05, "Michael", "Warm, clear, friendly — current voice"),
    ("blend:am_michael:am_fenrir", 1.02, "Michael + Fenrir", "Michael with extra depth and smoothness"),
    ("am_fenrir", 1.02, "Fenrir", "Deeper, calm, storyteller"),
    ("am_onyx", 1.0, "Onyx", "Low, velvety, documentary"),
    ("am_eric", 1.05, "Eric", "Relaxed, conversational"),
    ("am_puck", 1.05, "Puck", "Young, upbeat, energetic"),
    ("af_heart", 1.05, "Heart", "Female — warm, soft, very natural"),
    ("af_bella", 1.05, "Bella", "Female — bright, expressive"),
    ("af_nicole", 1.0, "Nicole", "Female — soft, intimate, calm"),
]
SR = SND.SR
OUT = os.path.join(SND.HERE, "build", "voices")


def polish(a):
    b, c = signal.butter(2, 75 / (SR / 2), "high"); a = signal.lfilter(b, c, a)
    lo = signal.lfilter(*signal.butter(2, 220 / (SR / 2), "low"), a); a = a + 0.28 * lo          # warmth
    hi = signal.lfilter(*signal.butter(2, [5500 / (SR / 2), 9000 / (SR / 2)], "band"), a); a = a - 0.3 * hi  # de-ess
    env = np.sqrt(signal.fftconvolve(a ** 2, np.ones(1440) / 1440, "same").clip(0)) + 1e-6
    g = np.where(env > 0.08, (0.08 / env) ** 0.55, 1.0)
    a = a * signal.fftconvolve(g, np.ones(1900) / 1900, "same")
    rng = np.random.default_rng(1); L = int(0.5 * SR)
    ir = rng.normal(0, 1, L) * np.exp(-np.arange(L) / SR / 0.11); ir /= np.sqrt((ir ** 2).sum())
    a = a + 0.1 * signal.fftconvolve(a, ir)[: len(a)]
    return (a / np.abs(a).max() * 0.85).astype(np.float32)


def say(voice, speed):
    k = SND.kokoro()
    if voice.startswith("blend:"):
        _, v1, v2 = voice.split(":")
        voice = 0.6 * k.get_voice_style(v1) + 0.4 * k.get_voice_style(v2)
    a, sr = k.create(LINE, voice=voice, speed=speed, lang="en-us")
    return polish(SND.resample(np.asarray(a, np.float32), sr))


def card(i, name, desc, path):
    img = Image.new("RGB", (1080, 1920), (250, 242, 228)); d = ImageDraw.Draw(img)
    d.ellipse([390, 560, 690, 860], fill=(244, 126, 36))
    d.text((540, 710), str(i), font=WD.font(WD.FONT_XB, 170), fill="white", anchor="mm")
    d.text((540, 1000), name, font=WD.font(WD.FONT_XB, 96 if len(name) < 12 else 74), fill=(22, 22, 26), anchor="mm")
    d.text((540, 1110), desc, font=WD.font(WD.FONT_B, 40), fill=(110, 100, 90), anchor="mm")
    d.text((540, 1700), "VOICE OPTIONS · reply with the number", font=WD.font(WD.FONT_B, 36), fill=(150, 135, 115), anchor="mm")
    img.save(path)


os.makedirs(OUT, exist_ok=True)
gap = np.zeros(int(0.7 * SR), np.float32)
lst = []
for i, (v, sp, name, desc) in enumerate(OPTIONS, 1):
    a = np.concatenate([gap[: int(0.3 * SR)], say(v, sp), gap])
    sf.write(f"{OUT}/v{i}.wav", a, SR); card(i, name, desc, f"{OUT}/v{i}.png")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-framerate", "30", "-i", f"{OUT}/v{i}.png", "-i", f"{OUT}/v{i}.wav",
                    "-c:v", "libx264", "-tune", "stillimage", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                    "-shortest", f"{OUT}/v{i}.mp4"], check=True)
    lst.append(f"file 'v{i}.mp4'"); print("done", name, flush=True)
open(f"{OUT}/list.txt", "w").write("\n".join(lst) + "\n")
dst = os.path.join(SND.HERE, "episodes", "voice_options.mp4")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{OUT}/list.txt", "-c", "copy", "-movflags", "+faststart", dst], check=True)
print("saved", dst)
