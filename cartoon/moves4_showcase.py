"""Approval clip for step 2: the whole family doing the ported moves together, move name in the corner.
    python cartoon/moves4_showcase.py   -> cartoon3d/moves4showcase   (then: npx hyperframes render)
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from rig2d import Stage  # noqa: E402
import scene2d, moves4, mo4, zara4, mom4, dad4, grandpa4, biscuit4  # noqa: E402
from actor4 import Actor  # noqa: E402

OUT = os.path.join(ROOT, "cartoon3d", "moves4showcase")
G = 952
CAST = [("gp", grandpa4, 235, 560, 21), ("dad", dad4, 560, 570, 22), ("mom", mom4, 885, 550, 23),
        ("zara", zara4, 1175, 410, 24), ("mo", mo4, 1410, 380, 25), ("bis", biscuit4, 1640, 300, 26)]
ADULTS = ("gp", "dad", "mom")


def main():
    st = Stage(60, unit_px=360, ground_y=945)
    scene2d.add_to(st)
    A = {}
    for aid, mod, x, h, z in CAST:
        A[aid] = Actor(st, aid, mod, x=x, ground=G, height=h, z=z)
        st.html.append(A[aid].html())

    # (label, {actor: (move, kwargs)} or a single move for everyone)
    rounds = [
        ("hello!", {"gp": ("tip_hat", {}), "dad": ("wave", {"side": "r"}), "mom": ("wave", {"side": "l"}),
                    "zara": ("wave_both", {}), "mo": ("wave_both", {}), "bis": ("wag", {"dur": 1.4})}),
        ("clap", "clap"),
        ("head, shoulders, knees and toes", "head_shoulders_knees_toes"),
        ("peekaboo", "peekaboo"),
        ("cheer", "cheer"),
        ("twirl", "twirl"),
        ("clap up high", "clap_high"),
        ("shimmy", "shimmy"),
        ("dance", "dance"),
        ("touch your nose", "touch_nose"),
        ("laugh", "laugh"),
        ("march", {k: ("march", {"n": 6}) for k in A}),
        ("think", {"gp": ("think", {}), "dad": ("shrug", {}), "mom": ("think", {}), "zara": ("shrug", {}),
                   "mo": ("think", {}), "bis": ("look_around", {})}),
        ("surprise!", "surprised"),
        ("stretch and yawn", {k: ("yawn" if i % 2 else "stretch", {}) for i, k in enumerate(A)}),
        ("hula", "hula"),
        ("big jump", {k: ("squat_jump", {}) for k in A}),
        ("bye bye!", {k: ("blow_kiss" if k in ("mom", "zara") else ("wag" if k == "bis" else "wave_both"), {}) for k in A}),
    ]
    t = 0.5
    for i, (label, spec) in enumerate(rounds):
        if isinstance(spec, str):
            spec = {k: (spec, {}) for k in A}
        ends = []
        for j, (aid, (mv, kw)) in enumerate(spec.items()):
            ends.append(moves4.do(A[aid], mv, t + 0.03 * j, **kw))
        end = max(ends)
        st.overlay(f'<div class="abs" id="lb{i}" style="left:48px;top:36px;font:600 52px Rounded, sans-serif;color:#fff;'
                   f'text-shadow:0 3px 10px #0007;opacity:0">{label}</div>', ui=True)
        st.set(f"#lb{i}", {"opacity": 1}, t)
        st.set(f"#lb{i}", {"opacity": 0}, end)
        for j, a in enumerate(A.values()):
            a.blink(end + 0.05 + 0.04 * j)
        t = end + 0.35
    st.D = t + 0.6
    for a in A.values():
        a.idle(t, st.D)
    scene2d.animate(st, st.D, 0.55)
    css = ".actor svg{width:100%;height:100%;overflow:visible}.actor .flip{transform-origin:50% 100%}"
    st.write(OUT, "Family moves", extra_css=css, fonts_from=os.path.join(ROOT, "assets", "fonts", "Fredoka.ttf"))
    print("length", round(st.D, 1))


if __name__ == "__main__":
    main()
