"""Render every background (library + beach) as one shot each, snapshot them all."""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from story2d import Story
import scenes_lib as L, scenes_beach as B
items = []
for name, (fn, vs) in L.LIB.items():
    for v in vs:
        items.append((f"{name}{'-' + v if v else ''}", fn, v, getattr(L, "animate_" + name)))
D = len(items) * 2.0
sb = Story(D, "h")
for i, (lab, fn, v, an) in enumerate(items):
    p = f"q{i}_"
    res = fn(p, v)
    back, front = res[0], res[1]
    sh = sb.shot(i * 2.0, i * 2.0 + 2.0, back, front, trans="wipe")
    t0, t1 = i * 2.0 - 0.6, i * 2.0 + 2.0
    try:
        if lab.startswith("city"):
            an(sb.st, p, t0, t1, res[2], v == "night")
        elif lab.startswith(("forest",)):
            an(sb.st, p, t0, t1, v)
        elif lab.startswith("bedroom"):
            an(sb.st, p, t0, t1, v == "night")
        else:
            an(sb.st, p, t0, t1)
    except Exception as e:
        print("anim fail", lab, e)
    sb.ui_html(f'<div class="abs lab" id="lb{i}" style="opacity:0">{lab}</div>')
    sb.st.set(f"#lb{i}", {"opacity": 1}, i * 2.0)
    sb.st.set(f"#lb{i}", {"opacity": 0}, i * 2.0 + 1.99)
out = os.path.join(ROOT, "cartoon3d", "libpreview")
sb.write(out, "library", None, ".lab{left:20px;top:20px;z-index:99;font:bold 50px sans-serif;color:#fff;background:#000a;padding:6px 20px;border-radius:12px}", os.path.join(ROOT, "assets", "fonts", "Fredoka.ttf"))
at = ",".join(f"{i * 2.0 + 1.2:.1f}" for i in range(len(items)))
subprocess.run(f"npx --yes hyperframes@0.9.40 snapshot --at {at} --no-end -o snap --timeout 170000", cwd=out, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print(len(items), "scenes")
