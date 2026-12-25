"""TikTok cut of Episode 15: same 9:16 timeline with burned-in 1-3 word captions at y=1360 (clear of TikTok's UI).
Render with: CAP_Y=1360 python3 engine.py ep15_doorway_tiktok"""
import os
os.environ.setdefault("CAP_Y", "1360")
from ep15_doorway import *  # noqa: F401,F403,E402

CAPTIONS = True
TT_CAPTION = ("Why do you forget what you walked into a room for? 🚪🧠 Blame the door (scientists tested it). "
              "Comment DOOR + what YOU forgot 👇 #psychology #memory #brain #doorwayeffect #forgetful #learnontiktok #lowkeyexplained")
