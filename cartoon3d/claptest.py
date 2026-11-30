import os, sys, subprocess
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "cartoon"))
from rig2d import Stage
import scene2d
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "claptest")
st = Stage(4.0, unit_px=360, ground_y=945)
scene2d.add_to(st)
xs = {"mo": 300, "zara": 520, "mom": 760, "dad": 1060, "grandpa": 1360, "biscuit": 1640}
for n, x in xs.items():
    st.add(n, x)
for n in xs:
    st.hands_to(n, 0.4, 0.2, st.clap_pts(n, "mid", True))
    st.hands_to(n, 1.4, 0.2, st.clap_pts(n, "high", True))
    st.hands_to(n, 2.4, 0.2, st.clap_pts(n, "low", True))
    st.hands_to(n, 3.4, 0.2, st.clap_pts(n, "mid", False))
st.write(OUT, "clap test")
subprocess.run("npx --yes hyperframes@0.9.40 snapshot --at 1,2,3,3.8 --no-end -o snap", cwd=OUT, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
