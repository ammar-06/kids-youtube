"""YouTube thumbnail for Move With Me! -> videos/2026-11-29 - Move With Me/thumbnail.png (1920x1080, downscale for upload)."""
import os, shutil, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rig2d import Stage, backyard

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "cartoon3d", "thumbmwm")
st = Stage(2.0, unit_px=430, ground_y=1010)
st.scenery(backyard(7))
pos = {"mo": 330, "zara": 610, "mom": 880, "dad": 1160, "grandpa": 1440, "biscuit": 1700}
for n, x in pos.items():
    st.add(n, x, z=20 if n in ("mo", "zara", "biscuit") else 10)
# poses at t=0 (instant): everybody mid-move with open mouths
st.rot("mo", "arm-r", 150, 0, 0.01); st.rot("mo", "arm-l", -150, 0, 0.01)
st.set("#c-mo svg", {"y": -40}, 0)
st.rot("zara", "arm-r", 130, 0, 0.01); st.rot("zara", "arm-l", -130, 0, 0.01)
st.set("#c-zara svg", {"y": -90}, 0)
st.rot("mom", "arm-r", 100, 0, 0.01); st.rot("mom", "fore-r", 40, 0, 0.01); st.rot("mom", "arm-l", -60, 0, 0.01)
st.rot("dad", "arm-r", 60, 0, 0.01); st.rot("dad", "arm-l", -110, 0, 0.01); st.rot("dad", "fore-l", -40, 0, 0.01)
st.rot("grandpa", "leg-r", -20, 0, 0.01); st.rot("grandpa", "arm-l", -100, 0, 0.01); st.rot("grandpa", "fore-l", -50, 0, 0.01)
st.rot("biscuit", "tail", 25, 0, 0.01); st.rot("biscuit", "arm-r", 120, 0, 0.01)
for n in pos:
    st.mouth(n, "wide", 0)
css = """
#t1{left:0;top:40px;width:1920px;text-align:center;z-index:80;font-family:Rounded,sans-serif;font-size:210px;font-weight:900;color:#fff;
 -webkit-text-stroke:16px #ff5a1f;paint-order:stroke fill;text-shadow:0 16px 0 rgba(0,0,0,.2);transform:rotate(-3deg)}
.tag{z-index:80;font-family:Rounded,sans-serif;font-size:70px;font-weight:900;color:#fff;padding:6px 34px;border-radius:50px;box-shadow:0 8px 0 rgba(0,0,0,.15)}
"""
st.overlay('<div class="abs" id="t1">Move With Me!</div>', ui=True)
st.overlay('<div class="abs tag" style="left:80px;top:300px;background:#2fae4a;transform:rotate(-8deg)">CLAP!</div>'
           '<div class="abs tag" style="left:1560px;top:290px;background:#1fa2ff;transform:rotate(7deg)">JUMP!</div>', ui=True)
fonts = os.path.join(ROOT, "videos", "oldmac", "anim", "assets", "fonts", "rounded.ttf")
st.write(OUT, "Move With Me thumbnail", extra_css=css, fonts_from=fonts)
subprocess.run("npx --yes hyperframes@0.9.40 snapshot --at 1 --no-end -o snap", cwd=OUT, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
dst = os.path.join(ROOT, "videos", "2026-11-29 - Move With Me", "thumbnail.png")
shutil.copy(os.path.join(OUT, "snap", "frame-00-at-1s.png"), dst)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", dst, "-vf", "scale=1280:720", "-q:v", "2", dst.replace(".png", "_1280.jpg")])
print(dst)
