"""Quick motion test for a four-view character module: python cartoon/four_test.py zara4 [height]"""
import importlib, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from rig2d import Stage
import scene2d
from actor4 import Actor
name = sys.argv[1]
H = float(sys.argv[2]) if len(sys.argv) > 2 else 400
mod = importlib.import_module(name)
D = 9.0
st = Stage(D, unit_px=360, ground_y=945)
scene2d.add_to(st)
a = Actor(st, "a", mod, x=520, ground=960, height=H, z=20)
st.html.append(a.html())
scene2d.animate(st, D, 0.55)
a.wave(0.2, 1.2, "l"); a.talk(0.3, 1.1)
t = a.turn("side", 1, 1.5)
t = a.walk(t, 1100)
t = a.turn("3q", 1, t)
if "tail" in mod.PIV["3q"]:
    a.wag(t, t + 0.6)
t = a.turn("front", 1, t + 0.4)
t = a.jump(t)
t = a.run(t, 640)
t = a.turn("back", 1, t)
t = a.turn("front", 1, t + 0.5)
print("end", round(t, 2))
st.write(os.path.join(ROOT, "cartoon3d", "fourtest"), "four test", extra_css=".actor svg{width:100%;height:100%;overflow:visible}.actor .flip{transform-origin:50% 100%}")
