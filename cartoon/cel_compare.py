import os, re, shutil, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import cel_mo
out = os.path.join(ROOT, "cartoon3d", "celcompare"); os.makedirs(out, exist_ok=True)
for f in ("hyperframes.json", "package.json"):
    shutil.copy(os.path.join(ROOT, "cartoon3d", "compare2d", f), out)
open(os.path.join(out, "meta.json"), "w").write('{"id":"celcompare","name":"celcompare","createdAt":"2026-12-01T03:00:00.000Z"}')
shutil.copy(os.path.join(ROOT, "character", "2d-style", "mo-4views.jpg"), os.path.join(out, "ref.jpg"))
base = cel_mo.svg()
views = []
for v in ("front", "3q", "side", "back"):
    s = base
    for w in ("front", "3q", "side", "back"):
        s = s.replace(f'<g class="mo-v-{w}" opacity="0">', f'<g class="mo-v-{w}">').replace(f'<g class="mo-v-{w}">', f'<g class="mo-v-{w}" opacity="{1 if w == v else 0}">')
    views.append(s)
row = "".join(f'<div style="position:absolute;left:{30 + i * 470}px;top:560px;width:420px;height:500px">{s}</div>' for i, s in enumerate(views))
html = f'''<!doctype html><html><head><meta charset="UTF-8"><meta name="viewport" content="width=1920, height=1080"><title>cel</title>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>*{{margin:0}}html,body{{width:1920px;height:1080px;background:#cfcfcf}}#root{{position:relative;width:1920px;height:1080px;background:#cfcfcf}}svg{{width:100%;height:100%}}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="2" data-width="1920" data-height="1080" data-fps="30">
<img src="ref.jpg" style="position:absolute;left:180px;top:0;width:1560px;height:540px;object-fit:contain">{row}</div>
<script>const tl=gsap.timeline({{paused:true}});tl.set({{}},{{}},2);window.__timelines={{main:tl}};</script></body></html>'''
open(os.path.join(out, "index.html"), "w", encoding="utf-8").write(html)
subprocess.run("npx --yes hyperframes@0.9.40 snapshot --at 1 --no-end -o snap", cwd=out, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print(os.path.join(out, "snap", "frame-00-at-1s.png"))
