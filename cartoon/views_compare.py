"""Still: a reference turnaround on top, the character module's four views underneath.

    python cartoon/views_compare.py mo4 character/mo-turnaround.jpg
"""
import importlib, os, shutil, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

mod = importlib.import_module(sys.argv[1])
ref = os.path.join(ROOT, sys.argv[2])
out = os.path.join(ROOT, "cartoon3d", "viewscompare")
os.makedirs(out, exist_ok=True)
for f in ("hyperframes.json", "package.json"):
    shutil.copy(os.path.join(ROOT, "cartoon3d", "compare2d", f), out)
open(os.path.join(out, "meta.json"), "w").write('{"id":"viewscompare","name":"viewscompare","createdAt":"2026-12-01T05:00:00.000Z"}')
shutil.copy(ref, os.path.join(out, "ref.jpg"))
base = mod.svg()
cells = []
for i, v in enumerate(mod.VIEWS):
    s = base
    for w in mod.VIEWS:
        s = s.replace(f'<g class="vw vw-{w}" opacity="0">', f'<g class="vw vw-{w}">')
        s = s.replace(f'<g class="vw vw-{w}">', f'<g class="vw vw-{w}" opacity="{1 if w == v else 0}">')
    # ids must be unique per copy on the page
    s = s.replace('id="', f'id="c{i}-').replace("url(#", f"url(#c{i}-")
    vbh = getattr(mod, "VB_H", 640)
    cw = 544 * 400 / vbh
    cells.append(f'<div style="position:absolute;left:{60 + i * 465 + (340 - cw) / 2:.0f}px;top:520px;width:{cw:.0f}px;height:544px">{s}</div>')
html = f'''<!doctype html><html><head><meta charset="UTF-8"><meta name="viewport" content="width=1920, height=1080"><title>views</title>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>*{{margin:0}}html,body{{width:1920px;height:1080px;background:#e9e9e9}}#root{{position:relative;width:1920px;height:1080px;background:#e9e9e9}}svg{{width:100%;height:100%}}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="2" data-width="1920" data-height="1080" data-fps="30">
<img src="ref.jpg" style="position:absolute;left:0;top:0;width:1920px;height:510px;object-fit:contain">{"".join(cells)}</div>
<script>const tl=gsap.timeline({{paused:true}});tl.set({{}},{{}},2);window.__timelines={{main:tl}};</script></body></html>'''
open(os.path.join(out, "index.html"), "w", encoding="utf-8").write(html)
subprocess.run("npx --yes hyperframes@0.9.40 snapshot --at 1 --no-end -o snap", cwd=out, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print(os.path.join(out, "snap", "frame-00-at-1s.png"))
