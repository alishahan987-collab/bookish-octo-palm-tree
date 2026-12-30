"""TikTok cut of Episode 16: same 9:16 timeline with burned-in 1-3 word captions at y=1360 (clear of TikTok's UI).
Render with: CAP_Y=1360 python3 engine.py ep16_earworm_tiktok"""
import os
os.environ.setdefault("CAP_Y", "1360")
from ep16_earworm import *  # noqa: F401,F403,E402

CAPTIONS = True
TT_CAPTION = ("Why do songs get stuck in your head? 🎵🐛 Your brain is trying to FINISH something (and gum helps, seriously). "
              "Comment SONG + the one stuck in your head 👇 #psychology #earworm #music #brain #songstuckinmyhead #learnontiktok #lowkeyexplained")
