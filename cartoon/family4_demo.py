"""Approval clip: the whole family in the four-view soft style. Adults walk in from the left, the kids and Biscuit run in
from the right, everyone turns to the camera, says hi, looks round at the farm, jumps together and waves goodbye.
    python cartoon/family4_demo.py   -> cartoon3d/family4demo   (then: npx hyperframes render)
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from rig2d import Stage  # noqa: E402
import scene2d, mo4, zara4, mom4, dad4, grandpa4, biscuit4  # noqa: E402
from actor4 import Actor  # noqa: E402

OUT = os.path.join(ROOT, "cartoon3d", "family4demo")
D = 12.5
G = 952


def main():
    st = Stage(D, unit_px=360, ground_y=945)
    scene2d.add_to(st)
    # (id, module, start x, target x, height, z, enters with)
    cast = [
        ("gp", grandpa4, -170, 290, 560, 21, "walk", 1.0),
        ("dad", dad4, -170, 560, 570, 22, "walk", 0.5),
        ("mom", mom4, -170, 830, 550, 23, "walk", 0.0),
        ("zara", zara4, 2090, 1095, 410, 24, "run", 0.1),
        ("mo", mo4, 2090, 1345, 380, 25, "run", 0.7),
        ("bis", biscuit4, 2090, 1600, 300, 26, "run", 1.2),
    ]
    A = {}
    for aid, mod, x0, x1, h, z, how, t0 in cast:
        A[aid] = Actor(st, aid, mod, x=x0, ground=G, height=h, z=z)
        st.html.append(A[aid].html())
    scene2d.animate(st, D, 0.55)

    # ---- entrances: side view, already facing the way they walk
    arrive = {}
    for aid, mod, x0, x1, h, z, how, t0 in cast:
        a = A[aid]
        d = 1 if x1 > x0 else -1
        a.face(d, 0)
        a.show("side", 0, squash=False)
        a.dir = d
        arrive[aid] = (a.walk if how == "walk" else a.run)(t0, x1)
        a.blink(t0 + 1.3)
    # each turns to the camera as they arrive
    for aid in A:
        arrive[aid] = A[aid].turn("front", 1, arrive[aid] + 0.1)
        A[aid].idle(arrive[aid], arrive[aid] + 2.0)
    T1 = max(arrive.values()) + 0.25

    # ---- "hi!"  everyone greets the camera
    gp, dad, mom, zara, mo, bis = (A[k] for k in ("gp", "dad", "mom", "zara", "mo", "bis"))
    gp.wave(T1, 1.4, "r"); gp.talk(T1 + 0.1, T1 + 1.0)
    dad.wave(T1 + 0.15, 1.3, "r"); dad.talk(T1 + 0.2, T1 + 0.9)
    mom.wave(T1 + 0.05, 1.4, "l"); mom.talk(T1 + 0.15, T1 + 1.0)
    zara.wave(T1 + 0.1, 1.4, "l"); zara.talk(T1 + 0.2, T1 + 1.0)
    mo.mouth("wide", T1); mo.jump(T1 + 0.05); mo.mouth("smile", T1 + 1.0)
    bis.wag(T1, T1 + 0.8); bis.mouth("open", T1); bis.jump(T1 + 0.75, 120, arms=True); bis.mouth("smile", T1 + 1.7)
    for i, a in enumerate(A.values()):
        a.blink(T1 + 1.55 + 0.07 * i)

    # ---- everyone turns round to look at the farm (back view), Grandpa points at the windmill
    T2 = T1 + 1.95
    for i, a in enumerate(A.values()):
        a.turn("back", 1, T2 + 0.06 * i)
    tb = T2 + 0.6
    gp.rot("arm-l", 96, tb, 0.28, "back.out(1.6)")     # seen from behind his left arm is on screen-left: point out and up
    gp.rot("fore-l", 22, tb, 0.28)
    mo.rot("head", 6, tb, 0.3); zara.rot("head", -5, tb, 0.3)
    bis.wag(tb, tb + 0.9)
    gp.rot("arm-l", 0, tb + 1.0, 0.3); gp.rot("fore-l", 0, tb + 1.0, 0.3)
    mo.rot("head", 0, tb + 1.0, 0.3); zara.rot("head", 0, tb + 1.0, 0.3)

    # ---- back to the camera, everybody jumps together
    T3 = tb + 1.35
    for i, a in enumerate(A.values()):
        a.turn("front", 1, T3 + 0.05 * i)
    tj = T3 + 0.55
    for i, (aid, a) in enumerate(A.items()):
        a.mouth("wide", tj + 0.04 * i)
        a.jump(tj + 0.04 * i, 95 if aid in ("gp", "dad", "mom") else 150)
        a.mouth("smile", tj + 1.0 + 0.04 * i)

    # ---- goodbye: both hands for the kids, one hand for the grown-ups, Biscuit wags
    T4 = tj + 1.4
    for a, sides in ((gp, "r"), (dad, "r"), (mom, "l"), (zara, "rl"), (mo, "rl")):
        for s in sides:
            a.wave(T4, 1.6, s)
        a.talk(T4 + 0.1, T4 + 1.1)
    bis.wag(T4, T4 + 1.6); bis.mouth("open", T4); bis.mouth("smile", T4 + 1.6)
    for i, a in enumerate(A.values()):
        a.blink(T4 + 1.8 + 0.05 * i)
        a.idle(T4 + 1.7, D)
    st.camera(T4 - 0.2, 1.08, -20, 0, 1.6)

    css = ".actor svg{width:100%;height:100%;overflow:visible}.actor .flip{transform-origin:50% 100%}"
    n = st.write(OUT, "Family four views", extra_css=css)
    print("tweens", n, "arrive", {k: round(v, 2) for k, v in arrive.items()}, "T1", round(T1, 2), "end", round(T4 + 1.8, 2))


if __name__ == "__main__":
    main()
