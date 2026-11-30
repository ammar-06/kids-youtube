import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from story2d import Story
import scenes_lib as L, moves as M
names = list(M.MOVES)
step = 2.4
D = len(names) * step + 1
sb = Story(D, "h")
back, front = L.playground("pm")
sh = sb.shot(0, D, back, front)
ks = [sb.put(sh, "mo", 500, ground=980), sb.put(sh, "zara", 960, ground=980), sb.put(sh, "dad", 1420, ground=960)]
for i, n in enumerate(names):
    t = 0.5 + i * step
    for k in ks:
        kw = {}
        if n in ("run", "skip", "tiptoe", "cartwheel", "roll", "airplane"):
            kw = {"dx": 250}
            M.do(sb.st, n, k, t, **kw)
            sb.st.tw(f"#c-{k}", {"x": 0, "duration": 0.3}, t + step - 0.35)
        elif n == "zoom_in":
            M.do(sb.st, n, k, t)
        else:
            M.do(sb.st, n, k, t)
    sb.ui_html(f'<div class="abs lab" id="lb{i}" style="opacity:0">{n}</div>')
    sb.st.set(f"#lb{i}", {"opacity": 1}, t)
    sb.st.set(f"#lb{i}", {"opacity": 0}, t + step - 0.01)
out = os.path.join(ROOT, "cartoon3d", "movespreview")
sb.write(out, "moves", None, ".lab{left:20px;top:20px;z-index:99;font:bold 60px sans-serif;color:#fff;background:#000a;padding:6px 20px;border-radius:12px}", os.path.join(ROOT, "assets", "fonts", "Fredoka.ttf"))
at = ",".join(f"{0.5 + i * step + 0.55:.2f}" for i in range(len(names)))
subprocess.run(f"npx --yes hyperframes@0.9.40 snapshot --at {at} --no-end -o snap --timeout 170000", cwd=out, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print(len(names))
