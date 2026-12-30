"""TikTok cut of Episode 13: same 9:16 timeline, but with burned-in 1-3 word captions (most TikTok viewers start muted),
placed at y=1360 so TikTok's caption/description overlay and the right-hand buttons never cover them.
Render with: CAP_Y=1360 python3 engine.py ep13_time_flies_tiktok"""
import os
os.environ.setdefault("CAP_Y", "1360")
from ep13_time_flies import *  # noqa: F401,F403,E402

CAPTIONS = True
TT_CAPTION = ("2026 went by in a blink? It's not you, it's your brain 🧠⏳ What's ONE memory you'll keep from 2026? "
              "#psychology #timeflies #2026 #brain #memory #newyear #learnontiktok #lowkeyexplained")
