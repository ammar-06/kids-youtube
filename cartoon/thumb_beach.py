"""Thumbnail for Beach Day! -> cartoon3d/thumb_beach/thumbnail.jpg (1280x720)."""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from story2d import Story  # noqa: E402
import scenes_beach as sc  # noqa: E402

RAIN = ["#ff3b3b", "#ff8a00", "#ffbf00", "#2fb84a", "#1f8fff", "#a259ff"]
sb = Story(2.0, "h", unit=430)
st = sb.st
sh = sb.shot(0, 2, *sc.beach("tb"))
ks = {}
for n, x, g in (("mo", 380, 1040), ("zara", 640, 1040), ("dad", 1280, 990), ("grandpa", 1560, 990), ("biscuit", 900, 1050)):
    ks[n] = sb.put(sh, n, x, ground=g)
for k in ks.values():
    st.mouth(k, "wide", 0)
st.point(ks["mo"], "r", 0, -150, 5, 0.01)
st.point(ks["zara"], "l", 0, -30, 5, 0.01)
st.point(ks["dad"], "r", 0, -120, 5, 0.01)
st.point(ks["grandpa"], "l", 0, -60, 5, 0.01)
st.set(f"#c-{ks['mo']} svg", {"y": -40}, 0)
sb.prop(sh, sc.bucket_svg(), 1110, 950, 170, 170, z=40, hidden=False)
sb.prop(sh, sc.cone_svg("#ff9ad0"), 1820, 820, 140, 230, z=40, hidden=False)
letters, j = "", 0
for ch in "Beach Day!":
    letters += "&nbsp;" if ch == " " else f'<span style="-webkit-text-stroke-color:{RAIN[j % 6]}">{ch}</span>'
    j += ch != " "
sb.ui_html(f'<div class="abs" style="left:0;top:30px;width:1920px;text-align:center;z-index:80;font-family:Rounded,sans-serif;font-size:230px;font-weight:700;'
           f'color:#fff;-webkit-text-stroke:16px #ff6a00;paint-order:stroke fill;text-shadow:0 16px 0 rgba(0,0,0,.2);transform:rotate(-3deg)">{letters}</div>')
out = os.path.join(ROOT, "cartoon3d", "thumb_beach")
sb.write(out, "beach thumbnail", None, ".prop svg{width:100%;height:100%;overflow:visible}", os.path.join(ROOT, "assets", "fonts", "Fredoka.ttf"))
subprocess.run("npx --yes hyperframes@0.9.40 snapshot --at 1 --no-end -o snap", cwd=out, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(out, "snap", "frame-00-at-1s.png"), "-vf", "scale=1280:720", "-q:v", "2",
                os.path.join(out, "thumbnail.jpg")], check=True)
print(os.path.join(out, "thumbnail.jpg"))
