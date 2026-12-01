"""Approval clip: soft-style Mo in four views. Wave, turn, real walk cycle, jump, run back, back view, wave.
    python cartoon/mo4_demo.py   -> cartoon3d/mo4demo   (then: npx hyperframes render)
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from rig2d import Stage  # noqa: E402
import scene2d, mo4  # noqa: E402
from actor4 import Actor  # noqa: E402

OUT = os.path.join(ROOT, "cartoon3d", "mo4demo")
D = 13.0


def main():
    st = Stage(D, unit_px=360, ground_y=945)
    scene2d.add_to(st)
    mo = Actor(st, "mo", mo4, x=520, ground=952, height=400, z=20)
    st.html.append(mo.html())
    scene2d.animate(st, D, 0.55)
    st.camera(0, 1.18, 0, 0, 0.01)

    # 0 - 1.5  hello
    mo.idle(0, 1.5)
    mo.wave(0.2, 1.3, "l")
    mo.talk(0.3, 1.2)
    mo.blink(1.35)
    # turn and walk to the right
    t = mo.turn("side", 1, 1.65)
    t = mo.walk(t, 1060)
    mo.blink(3.2)
    mo.talk(3.4, 4.2, ("open", "smile", "o", "smile"))
    # stop in three-quarter view: "look over there!"
    t = mo.turn("3q", 1, t + 0.02)
    mo.rot("arm-l", -92, t, 0.28, "back.out(1.6)")
    mo.rot("fore-l", -24, t, 0.28)
    mo.rot("head", -5, t, 0.28)
    mo.talk(t + 0.05, t + 0.75)
    mo.blink(t + 0.5)
    mo.rot("arm-l", 0, t + 0.8, 0.22)
    mo.rot("fore-l", 0, t + 0.8, 0.22)
    mo.rot("head", 0, t + 0.8, 0.2)
    # turn to the camera, jump for joy
    t = mo.turn("front", 1, t + 1.05)
    mo.mouth("wide", t + 0.1)
    t = mo.jump(t + 0.05)
    mo.mouth("smile", t)
    # run back to the left
    t = mo.run(t + 0.05, 620)
    # turn his back: look up at the sun and point
    t = mo.turn("back", 1, t)
    mo.rot("arm-r", -104, t, 0.25, "back.out(1.6)")     # seen from behind, his right arm is on screen-right
    mo.rot("fore-r", -34, t, 0.25)
    mo.rot("head", 6, t, 0.25)
    mo.all({"scaleY": 1.04}, t, 0.2)
    mo.all({"scaleY": 1.0}, t + 0.55, 0.2)
    mo.rot("arm-r", 0, t + 0.7, 0.25)
    mo.rot("fore-r", 0, t + 0.7, 0.25)
    mo.rot("head", 0, t + 0.7, 0.2)
    # back to the camera, wave goodbye with both hands
    t = mo.turn("front", 1, t + 1.0)
    for side, sg in (("r", 1), ("l", -1)):
        mo.rot(f"arm-{side}", 100 * sg, t, 0.28, "back.out(1.6)")
        mo.rot(f"fore-{side}", 48 * sg, t, 0.28)
        for i in range(5):
            mo.rot(f"fore-{side}", (22 if i % 2 == 0 else 62) * sg, t + 0.28 + i * 0.2, 0.2)
        mo.rot(f"arm-{side}", 0, t + 1.4, 0.3)
        mo.rot(f"fore-{side}", 0, t + 1.4, 0.3)
    mo.talk(t + 0.1, t + 1.2)
    mo.blink(t + 1.5)
    mo.idle(t + 1.7, D)

    css = ".actor svg{width:100%;height:100%;overflow:visible}.actor .flip{transform-origin:50% 100%}"
    n = st.write(OUT, "Mo four views", extra_css=css)
    print("tweens", n, "end of action", round(t + 1.7, 2))


if __name__ == "__main__":
    main()
