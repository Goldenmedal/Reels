# Bobby reel pipeline
- tools/edit.py   — full edit from a config JSON (speed K, pitch P, tape slowdowns SL, flashes, vine boom, chin subs, top caption, music, loudnorm)
- tools/render.js — renders captions (TikTok Sans + Apple 🥀; `{obl}` = inline photo assets/obl.jpg)
- assets/         — fonts, rose.png, vineboom.mp3, inst_loop.wav (rebuilt music bed), obl.jpg
- reels/<name>/   — raw Omni clips, talk track, configs, finals
Run: python3 tools/edit.py reels/hoodie/cfg5.json   (needs ffmpeg w/ rubberband, node + playwright)
