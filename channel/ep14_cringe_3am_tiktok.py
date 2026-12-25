"""TikTok cut of Episode 14: same 9:16 timeline with burned-in 1-3 word captions, placed at y=1360 (clear of TikTok's UI).
Render with: CAP_Y=1360 python3 engine.py ep14_cringe_3am_tiktok"""
import os
os.environ.setdefault("CAP_Y", "1360")
from ep14_cringe_3am import *  # noqa: F401,F403,E402

CAPTIONS = True
TT_CAPTION = ("Why does your brain replay THAT moment at 3 AM? 😭🧠 Comment CRINGE + yours, I'll go first: I said 'you too' to a waiter. "
              "#psychology #cringe #overthinking #3am #brain #anxiety #learnontiktok #lowkeyexplained")
