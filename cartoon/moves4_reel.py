"""Check reel: every move in moves4 played in a row by one character, name on screen.
    python cartoon/moves4_reel.py mo4 [height] [first_move_index] [count]   -> cartoon3d/movesreel (+ moves.json with times)
"""
import importlib, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from rig2d import Stage  # noqa: E402
import scene2d, moves4, moves4b, moves4_steps, moves4c, moves4d, moves4e, moves4f, moves4g, moves4h  # noqa: E402
from actor4 import Actor  # noqa: E402

TRAVEL = {**{k: "dx" for k in ("silly_walk", "toddler_wobble", "first_steps", "dog_fetch", "umbrella_walk", "soccer_dribble", "superhero_fly", "robot_walk", "conga_step", "carry_tray", "wave_exit", "run_exit", "tiptoe_in", "crab_walk", "duck_walk", "horse_gallop", "penguin_slide", "stroll", "hurry", "sneak", "jog", "sprint", "proud_march", "sad_walk", "happy_bounce_walk", "walk_backward", "gallop_skip", "tip_tap_walk", "baby_crawl", "slide_down", "hopscotch", "carry_box", "cane_walk")}, "skate": "dx", "choo_choo": "dx", "tiptoe_quiet": "dx", "frog_jump": "dx", "bunny_hop": "dx", "kangaroo_hop": "dx", "penguin_waddle": "dx", "bird_fly": "dx", "moonwalk": "dx", "walk": "dx", "run": "dx", "skip": "dx", "tiptoe": "dx", "cartwheel": "dx", "roll": "dx", "airplane": "dx"}
DIST = {**{k: 300 for k in ("silly_walk", "toddler_wobble", "first_steps", "dog_fetch", "umbrella_walk", "soccer_dribble", "superhero_fly", "robot_walk", "conga_step", "carry_tray", "wave_exit", "run_exit", "tiptoe_in", "crab_walk", "duck_walk", "horse_gallop", "penguin_slide", "stroll", "hurry", "sneak", "jog", "sprint", "proud_march", "sad_walk", "happy_bounce_walk", "walk_backward", "gallop_skip", "tip_tap_walk", "baby_crawl", "slide_down", "hopscotch", "carry_box", "cane_walk")}, "skate": 420, "choo_choo": 420, "tiptoe_quiet": 280, "frog_jump": 360, "bunny_hop": 300, "kangaroo_hop": 420, "penguin_waddle": 260, "bird_fly": 480, "moonwalk": 320, "walk": 420, "run": 700, "skip": 560, "tiptoe": 300, "cartwheel": 520, "roll": 420, "airplane": 560}


def main():
    mod = importlib.import_module(sys.argv[1])
    H = float(sys.argv[2]) if len(sys.argv) > 2 else 420
    first = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    count = int(sys.argv[4]) if len(sys.argv) > 4 else 999
    names = list(moves4.MOVES)[first:first + count]
    if os.environ.get("REEL_MOVES"):
        names = os.environ["REEL_MOVES"].split(",")
    # dry run for the length
    D = 3 + 3.2 * len(names)
    st = Stage(D, unit_px=360, ground_y=945)
    scene2d.add_to(st)
    a = Actor(st, "a", mod, x=960, ground=952, height=H, z=20)
    st.html.append(a.html())
    t = 0.4
    log = []
    for n in names:
        kw = {}
        if n in TRAVEL:
            kw["dx"] = DIST[n] if a.x < 960 else -DIST[n]
        if n == "zoom_in":
            kw["frm"] = -1300
        t0, x0 = t, a.x
        t = moves4.do(a, n, t, **kw)
        log.append({"move": n, "t0": round(t0, 2), "t1": round(t, 2), "x0": x0, "x1": a.x, "h": H})
        lid = "".join(c if c.isalnum() else "_" for c in n)
        st.overlay(f'<div class="abs lbl" id="lb-{lid}" style="left:40px;top:30px;font:700 54px sans-serif;color:#fff;'
                   f'text-shadow:0 3px 8px #0008;opacity:0">{n}</div>', ui=True)
        st.set(f"#lb-{lid}", {"opacity": 1}, t0)
        st.set(f"#lb-{lid}", {"opacity": 0}, t)
        if n not in ("sleep",):
            a.blink(t + 0.05)
        t += 0.35
    st.D = t + 0.5
    scene2d.animate(st, st.D, 0.55)
    out = os.path.join(ROOT, "cartoon3d", "movesreel")
    css = ".actor svg{width:100%;height:100%;overflow:visible}.actor .flip{transform-origin:50% 100%}"
    st.write(out, "moves reel", extra_css=css)
    json.dump(log, open(os.path.join(out, "moves.json"), "w"), indent=0)
    print(len(names), "moves, length", round(st.D, 1))


if __name__ == "__main__":
    main()
