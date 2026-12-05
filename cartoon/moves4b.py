"""Move library batch 1 for the four-view actors: exercises, everyday actions, feelings, gestures, instruments, dances.
Registers into moves4.MOVES (import this module once). Every move: fn(actor, t, **kw) -> end time.
"""
import math
import rig4
import moves4 as M
from moves4 import move, arms, rest_arms, body, front, geo, cx, screen, hr, pts, hands_to, hop, slide, eyes_closed, brows, pupils, legs_front, _touch_target

FACE = ("nose", "mouth", "chin", "eyes", "cheeks", "ears", "head")


# ------------------------------------------------------------------ helpers
def land(a):
    return rig4.land(a.mod, a.view)


def spot(a, side, what):
    return _touch_target(a, side, what)[0]


def reach(a, side, t, keys, hold=0.0, face=False, back=0.24):
    """keys = [(dt, (x, y), dur, ease)] for one hand; real arm when every point is reachable and not on the face,
    else a stretchy arm. Returns the time the arm is back at rest."""
    real = not face and all(rig4.can_reach(a.mod, a.view, side, x, y) for _, (x, y), _, _ in keys)
    end = t + keys[-1][0] + keys[-1][2] + hold
    if real:
        for dt, (x, y), dur, ease in keys:
            hands_to(a, t + dt, dur, {side: (x, y)}, ease)
        a.rot(f"arm-{side}", 0, end, back, "power2.in")
        a.rot(f"fore-{side}", 0, end, back, "power2.in")
    else:
        rk = []
        for dt, (x, y), dur, ease in keys:
            e = rig4.elbow_for(a.mod, a.view, side, x, y, face and (y < land(a)["head"][1] + 20))
            rk.append((t + dt, dur, ease, e, (x, y)))
        rig4.rubber(a, side, rk, end + back, back)
    return end + back


def wiggle_keys(p0, p1, n, step, dur=None, ease="sine.inOut", t0=0.0):
    """alternate between two points n times"""
    return [(t0 + i * step, p1 if i % 2 == 0 else p0, dur or step, ease) for i in range(n)]


def shake(a, t, dur, amp=5, step=0.06):
    n = int(dur / step)
    for i in range(n):
        body(a, t + i * step, step, x=amp if i % 2 == 0 else -amp)
    body(a, t + n * step, 0.1, x=0)


def side_view(a, t, d=None):
    d = d or (a.dir if a.view in ("3q", "side") else 1)
    if a.view != "side" or a.dir != d:
        t = a.turn("side", d, t)
    return t


def chest(a, side, dx=0.0, dy=0.0):
    g = geo(a, side)
    return (cx(a) + screen(a, side) * (hr(a) * 1.6 + dx), g["S"][1] + rig4.reach(g) * 0.32 + dy)


# ================================================================== exercises
@move("jumping_jacks")
def jumping_jacks(a, t, n=4, step=0.5):
    t = front(a, t)
    for i in range(n):
        tt = t + i * step
        hop(a, tt, 46, step)
        arms(a, tt, step / 2, r=130, l=-130, fr=10, fl=-10, ease="power2.out")
        arms(a, tt + step / 2, step / 2, r=0, l=0, fr=0, fl=0, ease="power2.in")
        for s in "rl":        # legs open wide in the air, close on landing (outward = away from the middle of the body)
            pv = a.mod.PIV[a.view].get(f"leg-{s}", (200, 0))
            out = 1 if pv[0] < 200 else -1           # a leg on screen-left opens with a clockwise turn
            a.tw(f".vw-{a.view} .p-leg-{s}", {"rotation": out * 9, "svgOrigin": f"{pv[0]} {pv[1]}", "duration": step / 2, "ease": "power2.out"}, tt)
            a.tw(f".vw-{a.view} .p-leg-{s}", {"rotation": 0, "svgOrigin": f"{pv[0]} {pv[1]}", "duration": step / 2, "ease": "power2.in"}, tt + step / 2)
    return t + n * step


@move("star_jump")
def star_jump(a, t):
    t = front(a, t)
    body(a, t, 0.18, "power2.out", scaleY=0.82, scaleX=1.08)
    body(a, t + 0.18, 0.34, "power2.out", y=-180, scaleY=1.06, scaleX=0.96)
    arms(a, t + 0.18, 0.24, r=120, l=-120, fr=-4, fl=4, ease="back.out(2)")
    for s in "rl":
        out = 1 if a.mod.PIV[a.view][f"leg-{s}"][0] < 200 else -1     # legs open outward into a star
        a.tw(f".vw-{a.view} .p-leg-{s}", {"rotation": out * 16, "svgOrigin": f"{a.mod.PIV[a.view][f'leg-{s}'][0]} {a.mod.PIV[a.view][f'leg-{s}'][1]}", "duration": 0.24}, t + 0.18)
        a.tw(f".vw-{a.view} .p-leg-{s}", {"x": 0, "rotation": 0, "svgOrigin": f"{a.mod.PIV[a.view][f'leg-{s}'][0]} {a.mod.PIV[a.view][f'leg-{s}'][1]}", "duration": 0.24}, t + 0.6)
    body(a, t + 0.52, 0.32, "power2.in", y=0, scaleY=1, scaleX=1)
    body(a, t + 0.84, 0.08, scaleY=0.9, scaleX=1.06)
    body(a, t + 0.92, 0.25, "back.out(3)", scaleY=1, scaleX=1)
    rest_arms(a, t + 0.7, 0.3)
    a.mouth("wide", t + 0.2)
    a.mouth("smile", t + 1.0)
    return t + 1.2


@move("arm_circles")
def arm_circles(a, t, n=3, period=0.8):
    t = front(a, t)
    arms(a, t, 0.25, r=90, l=-90)
    for i in range(n):
        for j, ang in enumerate((70, 90, 110, 90)):
            arms(a, t + 0.25 + i * period + j * period / 4, period / 4, r=ang, l=-ang, fr=20 * math.sin(j * math.pi / 2), fl=-20 * math.sin(j * math.pi / 2))
    rest_arms(a, t + 0.25 + n * period, 0.3)
    return t + 0.55 + n * period


@move("side_bend")
def side_bend(a, t, n=2, step=0.8):
    t = front(a, t)
    for i in range(n):
        s = 1 if i % 2 == 0 else -1
        tt = t + i * step
        body(a, tt, step / 2, rotation=-12 * s)
        arms(a, tt, step / 2, r=130 if s > 0 else 10, l=-10 if s > 0 else -130, fr=20 if s > 0 else 0, fl=0 if s > 0 else -20)
        body(a, tt + step / 2, step / 2, rotation=0)
        arms(a, tt + step / 2, step / 2, r=0, l=0, fr=0, fl=0)
    return t + n * step


@move("twist")
def twist(a, t, n=4, step=0.4):
    t = front(a, t)
    hands_to(a, t, 0.2, {s: chest(a, s, 10) for s in "rl"})
    for i in range(n):
        s = 1 if i % 2 == 0 else -1
        body(a, t + i * step, step, skewX=9 * s, x=6 * s)
        a.rot("head", -5 * s, t + i * step, step)
    body(a, t + n * step, 0.2, skewX=0, x=0)
    a.rot("head", 0, t + n * step, 0.2)
    rest_arms(a, t + n * step, 0.25)
    return t + n * step + 0.25


@move("punch")
def punch(a, t, n=4, step=0.32):
    t = front(a, t)
    hands_to(a, t, 0.2, {s: chest(a, s, -4) for s in "rl"})
    for i in range(n):
        s = "r" if i % 2 == 0 else "l"
        g = geo(a, s)
        tt = t + 0.2 + i * step
        hands_to(a, tt, step * 0.35, {s: (g["S"][0] + screen(a, s) * rig4.reach(g) * 0.92, g["S"][1] + rig4.reach(g) * 0.05)}, "power3.out")   # punch out to the side so it reads from the front
        hands_to(a, tt + step * 0.45, step * 0.5, {s: chest(a, s, -4)})
        body(a, tt, step * 0.35, skewX=5 * screen(a, s))
    body(a, t + 0.2 + n * step, 0.2, skewX=0)
    a.mouth("wide", t + 0.2)
    a.mouth("smile", t + 0.2 + n * step)
    rest_arms(a, t + 0.2 + n * step, 0.25)
    return t + 0.45 + n * step


def knee_up(a):
    """how high a front-view knee lift goes: about half the leg (60 units was barely a hop on the grown-ups)"""
    return max(60.0, a._leg_len() * 0.45)


def lifted_knee_y(a, lift):
    """the knee's height on a leg lifted with legs_front(lift)"""
    return a.sole - (a.sole - land(a)["knee"]) * (1 - lift / 260) - lift


@move("knee_lift")
def knee_lift(a, t, n=4, step=0.5):
    """knee up, opposite hand taps it"""
    t = front(a, t)
    up = knee_up(a)
    for i in range(n):
        s, o = ("r", "l") if i % 2 == 0 else ("l", "r")
        tt = t + i * step
        legs_front(a, tt, s, up, step / 2)
        legs_front(a, tt + step / 2, s, 0, step / 2, "sine.in")
        body(a, tt, step / 2, rotation=3 if screen(a, s) < 0 else -3)
        leg = a.mod.PIV[a.view][f"leg-{s}"]
        reach(a, o, tt, [(0, (leg[0], lifted_knee_y(a, up) - 10), step * 0.45, "power2.out")], 0.0, back=step * 0.5)
    body(a, t + n * step, 0.15, rotation=0)
    return t + n * step + 0.15


@move("squat")
def squat(a, t, n=3, step=0.9):
    t = front(a, t)
    for i in range(n):
        tt = t + i * step
        body(a, tt, step / 2, "power2.out", scaleY=0.8, scaleX=1.08)
        arms(a, tt, step / 2, r=-60, l=60, fr=-30, fl=30)
        body(a, tt + step / 2, step / 2, "power2.inOut", scaleY=1, scaleX=1)
        arms(a, tt + step / 2, step / 2, r=0, l=0, fr=0, fl=0)
    return t + n * step


@move("hop_one_foot")
def hop_one_foot(a, t, n=4, step=0.42, side="l"):
    t = front(a, t)
    legs_front(a, t, side, knee_up(a) * 0.9, 0.2)
    arms(a, t, 0.2, r=70, l=-70)
    for i in range(n):
        hop(a, t + 0.2 + i * step, 50, step)
        body(a, t + 0.2 + i * step, step, rotation=4 if i % 2 else -4)
    legs_front(a, t + 0.2 + n * step, side, 0, 0.2, "sine.in")
    body(a, t + 0.2 + n * step, 0.2, rotation=0)
    rest_arms(a, t + 0.2 + n * step, 0.25)
    return t + 0.45 + n * step


@move("frog_jump")
def frog_jump(a, t, n=3, dx=420):
    t = front(a, t)
    step = 0.7
    d = dx / n
    for i in range(n):
        tt = t + i * step
        body(a, tt, 0.2, "power2.out", scaleY=0.7, scaleX=1.15)
        arms(a, tt, 0.2, r=-30, l=30, fr=-70, fl=70)
        body(a, tt + 0.2, 0.25, "power2.out", y=-140, scaleY=1.08, scaleX=0.94)
        arms(a, tt + 0.2, 0.2, r=120, l=-120, fr=0, fl=0)
        body(a, tt + 0.45, 0.22, "power2.in", y=0, scaleY=0.75, scaleX=1.12)
        slide(a, tt + 0.2, a.x + d, 0.47, "sine.inOut")
    body(a, t + n * step, 0.25, "back.out(2)", scaleY=1, scaleX=1)
    rest_arms(a, t + n * step, 0.25)
    a.mouth("wide", t)
    a.mouth("smile", t + n * step)
    return t + n * step + 0.25


@move("bunny_hop")
def bunny_hop(a, t, n=5, dx=360):
    t = front(a, t)
    for s in "rl":                                    # bunny ears: hands up on the head
        hx, hy, hrx, hry = land(a)["head"]
        sg = screen(a, s)
        reach(a, s, t, [(0, (cx(a) + sg * hrx * 0.55, hy - hry * 1.15), 0.25, "back.out(1.6)")], hold=n * 0.4 + 0.1, face=True)
    for i in range(n):
        hop(a, t + 0.25 + i * 0.4, 50, 0.4)
    slide(a, t + 0.25, a.x + dx, n * 0.4, "none")
    return t + 0.6 + n * 0.4


@move("kangaroo_hop")
def kangaroo_hop(a, t, n=4, dx=500):
    d = 1 if dx > 0 else -1
    t = side_view(a, t, d)
    a.rot("arm-r", -60, t, 0.2)
    a.rot("fore-r", -80, t, 0.2)
    a.rot("arm-l", -50, t, 0.2)
    a.rot("fore-l", -80, t, 0.2)
    for i in range(n):
        tt = t + 0.2 + i * 0.5
        hop(a, tt, 110, 0.5)
        for s in "rl":
            a.rot(f"leg-{s}", 30, tt, 0.15)
            a.rot(f"shin-{s}", 40, tt, 0.15)
            a.rot(f"leg-{s}", 0, tt + 0.3, 0.2)
            a.rot(f"shin-{s}", 0, tt + 0.3, 0.2)
    slide(a, t + 0.2, a.x + dx, n * 0.5, "none")
    rest_arms(a, t + 0.2 + n * 0.5, 0.25)
    return t + 0.45 + n * 0.5


@move("penguin_waddle")
def penguin_waddle(a, t, n=6, step=0.34, dx=300):
    t = front(a, t)
    arms(a, t, 0.2, r=22, l=-22, fr=-28, fl=28)
    for i in range(n):
        s = 1 if i % 2 == 0 else -1
        body(a, t + i * step, step, rotation=7 * s)
        legs_front(a, t + i * step, "r" if s > 0 else "l", 16, step / 2)
        legs_front(a, t + i * step + step / 2, "r" if s > 0 else "l", 0, step / 2, "sine.in")
    slide(a, t, a.x + dx, n * step, "none")
    body(a, t + n * step, 0.2, rotation=0)
    rest_arms(a, t + n * step, 0.25)
    return t + n * step + 0.25


@move("elephant")
def elephant(a, t, n=4, step=0.6):
    """one hand holds the nose, the other arm hangs from it as the trunk and swings; a stomp on every swing,
    then the trunk lifts for a toot"""
    t = front(a, t)
    L = land(a)
    hx, hy, hrx, hry = L["head"]
    g = geo(a, "l")
    sg = screen(a, "l")
    nose = (L["nose"][0] + screen(a, "r") * 6, L["nose"][1] + 10)
    reach(a, "r", t, [(0, nose, 0.25, "power2.out")], hold=n * step + 0.55, face=True)
    # the trunk: the other arm goes up to just under the nose hand and hangs down from there, swinging
    el = (L["nose"][0] - screen(a, "r") * hr(a) * 0.3, nose[1] + hr(a) * 0.9)
    low = g["S"][1] + rig4.reach(g) * 0.7          # a long trunk, down to the hips
    drop = low - el[1]
    keys = [(t, 0.25, "power2.out", el, (el[0], low))]
    for i in range(n):
        sw = 1 if i % 2 == 0 else -1
        keys.append((t + 0.25 + i * step, step, "sine.inOut", el, (el[0] + sw * drop * 0.42, low - drop * 0.1)))
    keys.append((t + 0.25 + n * step, 0.3, "back.out(1.6)", el, (cx(a) + sg * hrx * 1.35, nose[1] - hr(a) * 1.2)))
    rig4.rubber(a, "l", keys, t + 0.8 + n * step + 0.24, 0.24)
    for i in range(n):
        tt = t + 0.25 + i * step
        body(a, tt, step, rotation=4 if i % 2 == 0 else -4)
        s = "r" if i % 2 == 0 else "l"
        legs_front(a, tt, s, 24, step * 0.4)
        legs_front(a, tt + step * 0.4, s, 0, step * 0.25, "power2.in")
        body(a, tt + step * 0.62, 0.08, y=6)
        body(a, tt + step * 0.7, 0.15, y=0)
    body(a, t + 0.25 + n * step, 0.2, rotation=0)
    a.mouth("o", t + 0.25 + n * step)
    a.mouth("smile", t + 0.85 + n * step)
    return t + 1.15 + n * step


@move("monkey")
def monkey(a, t, dur=1.8):
    """one hand scratches the head, the other the armpit, bouncing"""
    t = front(a, t)
    hx, hy, hrx, hry = land(a)["head"]
    reach(a, "r", t, [(0, (cx(a) + screen(a, "r") * hrx * 0.5, hy - hry * 0.85), 0.2, "power2.out")]
          + wiggle_keys((cx(a) + screen(a, "r") * hrx * 0.5, hy - hry * 0.85), (cx(a) + screen(a, "r") * hrx * 0.62, hy - hry * 0.75), 8, 0.18, t0=0.2), face=True)
    g = geo(a, "l")
    arm_pit = (g["S"][0] - screen(a, "l") * hr(a) * 0.5, g["S"][1] + hr(a) * 1.2)
    hands_to(a, t, 0.2, {"l": arm_pit})
    for i in range(int(dur / 0.3)):
        hop(a, t + 0.1 + i * 0.3, 30, 0.3)
    a.rot("arm-l", 0, t + dur, 0.25)
    a.rot("fore-l", 0, t + dur, 0.25)
    a.mouth("wide", t)
    a.mouth("smile", t + dur)
    return t + dur + 0.25


@move("bird_fly")
def bird_fly(a, t, dx=560, dur=2.0):
    d = 1 if dx > 0 else -1
    t = a.turn("3q", d, t) if (a.view != "3q" or a.dir != d) else t
    n = int(dur / 0.3)
    for i in range(n):
        arms(a, t + i * 0.3, 0.15, r=110, l=-110, fr=20, fl=-20, ease="power2.out")
        arms(a, t + i * 0.3 + 0.15, 0.15, r=60, l=-60, fr=-20, fl=20, ease="power2.in")
        legs_front(a, t + i * 0.3, "r" if i % 2 else "l", 22, 0.15)
        legs_front(a, t + i * 0.3 + 0.15, "r" if i % 2 else "l", 0, 0.15, "sine.in")
    body(a, t, dur / 2, "sine.inOut", y=-30)
    body(a, t + dur / 2, dur / 2, "sine.inOut", y=0)
    slide(a, t, a.x + dx, dur, "sine.inOut")
    rest_arms(a, t + dur, 0.25)
    return t + dur + 0.25


@move("butterfly")
def butterfly(a, t, n=4, step=0.6):
    t = front(a, t)
    for i in range(n):
        arms(a, t + i * step, step / 2, r=120, l=-120, fr=30, fl=-30, ease="sine.out")
        arms(a, t + i * step + step / 2, step / 2, r=55, l=-55, fr=-10, fl=10, ease="sine.in")
        body(a, t + i * step, step / 2, "sine.out", y=-14)
        body(a, t + i * step + step / 2, step / 2, "sine.in", y=0)
    rest_arms(a, t + n * step, 0.3)
    eyes_closed(a, t + 0.2)
    eyes_closed(a, t + n * step, False)
    return t + n * step + 0.3


@move("tree_sway")
def tree_sway(a, t, n=4, step=0.8):
    t = front(a, t)
    arms(a, t, 0.4, r=118, l=-118, fr=30, fl=-30)
    for i in range(n):
        s = 1 if i % 2 == 0 else -1
        body(a, t + 0.4 + i * step, step, rotation=8 * s)
        arms(a, t + 0.4 + i * step, step, r=118 + 10 * s, l=-118 + 10 * s)
    body(a, t + 0.4 + n * step, 0.3, rotation=0)
    rest_arms(a, t + 0.4 + n * step, 0.35)
    return t + 0.75 + n * step


@move("rocket")
def rocket(a, t):
    """crouch, count down, blast off straight up"""
    t = front(a, t)
    body(a, t, 0.4, "power2.out", scaleY=0.88, scaleX=1.04)
    arms(a, t, 0.3, r=140, l=-140, fr=22, fl=-22)          # arms up in a pointed V: the rocket's nose cone
    shake(a, t + 0.4, 0.6, 3)
    body(a, t + 1.0, 0.35, "power3.out", y=-260, scaleY=1.05, scaleX=0.97)
    body(a, t + 1.35, 0.4, "power2.in", y=0, scaleY=1, scaleX=1)
    body(a, t + 1.75, 0.08, scaleY=0.9, scaleX=1.06)
    body(a, t + 1.83, 0.25, "back.out(3)", scaleY=1, scaleX=1)
    rest_arms(a, t + 1.5, 0.3)
    a.mouth("o", t + 0.4)
    a.mouth("wide", t + 1.0)
    a.mouth("smile", t + 1.9)
    return t + 2.1


# ================================================================== everyday actions
@move("brush_teeth")
def brush_teeth(a, t, dur=1.6):
    t = front(a, t)
    m = land(a)["mouth"]
    sg = screen(a, "r")
    keys = [(0, (m[0] + sg * 30, m[1]), 0.25, "power2.out")] + wiggle_keys((m[0] + sg * 30, m[1]), (m[0] - sg * 20, m[1] + 4), int(dur / 0.14), 0.14, t0=0.25)
    reach(a, "r", t, keys, face=True)
    a.mouth("wide", t + 0.2)
    a.mouth("smile", t + dur + 0.3)
    return t + dur + 0.55


@move("wash_hands")
def wash_hands(a, t, dur=1.6):
    t = front(a, t)
    for i in range(int(dur / 0.25)):
        q = {s: (cx(a) + screen(a, s) * hr(a) * (0.9 if i % 2 == 0 else 1.6), geo(a, s)["S"][1] + rig4.reach(geo(a, s)) * (0.45 + (0.05 if (i + (s == "l")) % 2 else -0.03))) for s in "rl"}
        hands_to(a, t + i * 0.25, 0.25, q)
    rest_arms(a, t + dur, 0.3)
    pupils(a, t, 0, 7)
    pupils(a, t + dur, 0, 0)
    return t + dur + 0.3


@move("comb_hair")
def comb_hair(a, t, n=3):
    t = front(a, t)
    hx, hy, hrx, hry = land(a)["head"]
    sg = screen(a, "r")
    keys = [(0, (cx(a) + sg * hrx * 0.2, hy - hry * 0.95), 0.25, "power2.out")]
    for i in range(n):
        keys += [(0.25 + i * 0.5, (cx(a) + sg * hrx * 0.95, hy - hry * 0.3), 0.3, "sine.inOut"), (0.55 + i * 0.5, (cx(a) + sg * hrx * 0.2, hy - hry * 0.95), 0.2, "sine.inOut")]
    reach(a, "r", t, keys, face=True)
    a.rot("head", -6 * sg, t, 0.3)
    a.rot("head", 0, t + 0.25 + n * 0.5, 0.3)
    return t + 0.5 + n * 0.5


@move("eat")
def eat(a, t, n=3):
    t = front(a, t)
    m = land(a)["mouth"]
    sg = screen(a, "r")
    low = chest(a, "r", 0, 20)
    keys = []
    for i in range(n):
        keys += [(i * 0.7, (m[0] + sg * 12, m[1] + 6), 0.25, "power2.out"), (i * 0.7 + 0.35, low, 0.3, "sine.inOut")]
        a.mouth("open", t + i * 0.7)
        a.mouth("o", t + i * 0.7 + 0.25)
        a.mouth("smile", t + i * 0.7 + 0.4)
    reach(a, "r", t, keys, face=True)
    body(a, t + n * 0.7, 0.2, scaleY=1.02)
    body(a, t + n * 0.7 + 0.2, 0.2, scaleY=1)
    return t + n * 0.7 + 0.4


@move("drink")
def drink(a, t, dur=1.4):
    t = front(a, t)
    m = land(a)["mouth"]
    reach(a, "r", t, [(0, (m[0] + screen(a, "r") * 16, m[1] + 4), 0.3, "power2.out")], hold=dur - 0.3, face=True)
    a.rot("head", -10, t + 0.3, 0.4)
    a.rot("head", 0, t + dur, 0.3)
    eyes_closed(a, t + 0.4)
    eyes_closed(a, t + dur, False)
    a.mouth("o", t + 0.3)
    a.mouth("wide", t + dur + 0.1)
    a.mouth("smile", t + dur + 0.5)
    return t + dur + 0.5


@move("sneeze")
def sneeze(a, t):
    t = front(a, t)
    body(a, t, 0.5, "sine.in", rotation=-5, scaleY=1.05)
    a.rot("head", -10, t, 0.5)
    eyes_closed(a, t + 0.3)
    a.mouth("o", t + 0.1)
    body(a, t + 0.55, 0.12, "power3.out", rotation=6, scaleY=0.94)
    a.rot("head", 12, t + 0.55, 0.12)
    a.mouth("wide", t + 0.55)
    body(a, t + 0.9, 0.3, rotation=0, scaleY=1)
    a.rot("head", 0, t + 0.9, 0.3)
    eyes_closed(a, t + 1.0, False)
    a.mouth("smile", t + 1.0)
    return t + 1.2


@move("read_book")
def read_book(a, t, dur=2.0):
    t = front(a, t)
    hands_to(a, t, 0.3, {s: chest(a, s, 6, 20) for s in "rl"})
    pupils(a, t, 0, 8)
    a.rot("head", 6, t, 0.3)
    for i in range(int(dur / 0.6)):
        pupils(a, t + 0.3 + i * 0.6, 6 if i % 2 == 0 else -6, 8, 0.5)
    pupils(a, t + dur, 0, 0)
    a.rot("head", 0, t + dur, 0.3)
    rest_arms(a, t + dur, 0.3)
    return t + dur + 0.3


@move("stir_pot")
def stir_pot(a, t, n=4):
    t = front(a, t)
    c = chest(a, "r", -hr(a) * 0.6, 30)
    keys = [(0, c, 0.2, "power2.out")]
    for i in range(n * 4):
        ang = i * math.pi / 2
        keys.append((0.2 + i * 0.15, (c[0] + 22 * math.cos(ang), c[1] + 10 * math.sin(ang)), 0.15, "none"))
    reach(a, "r", t, keys)
    pupils(a, t, 0, 7)
    pupils(a, t + 0.2 + n * 0.6, 0, 0)
    return t + 0.45 + n * 0.6


@move("sweep")
def sweep(a, t, n=4, step=0.5):
    t = front(a, t)
    for i in range(n):
        s = 1 if i % 2 == 0 else -1
        y = geo(a, "r")["S"][1] + rig4.reach(geo(a, "r")) * 0.8
        q = {"r": (cx(a) + s * hr(a) * 4 - hr(a) * 0.8, y), "l": (cx(a) + s * hr(a) * 4 + hr(a) * 0.8, y - hr(a) * 2)}
        hands_to(a, t + i * step, step, q)
        body(a, t + i * step, step, rotation=3 * s)
    body(a, t + n * step, 0.2, rotation=0)
    rest_arms(a, t + n * step, 0.25)
    return t + n * step + 0.25


@move("dig")
def dig(a, t, n=3, step=0.7):
    t = front(a, t)
    g = geo(a, "r")
    hi = (cx(a) - hr(a) * 1.5, g["S"][1] + rig4.reach(g) * 0.3)
    lo = (cx(a) - hr(a) * 2.8, g["S"][1] + rig4.reach(g) * 0.85)
    for i in range(n):
        tt = t + i * step
        hands_to(a, tt, step * 0.4, {"r": lo, "l": (lo[0] + hr(a) * 2.4, lo[1] - hr(a) * 1.6)}, "power2.in")
        body(a, tt, step * 0.4, scaleY=0.92)
        hands_to(a, tt + step * 0.4, step * 0.6, {"r": hi, "l": (hi[0] + hr(a) * 2.4, hi[1] - hr(a) * 1.4)}, "power2.out")
        body(a, tt + step * 0.4, step * 0.6, scaleY=1)
    rest_arms(a, t + n * step, 0.25)
    return t + n * step + 0.25


@move("water_plant")
def water_plant(a, t, dur=1.6):
    t = front(a, t)
    g = geo(a, "l")
    q = (g["S"][0] + screen(a, "l") * rig4.reach(g) * 0.75, g["S"][1] + rig4.reach(g) * 0.35)
    hands_to(a, t, 0.3, {"l": q, "r": (cx(a) + screen(a, "l") * hr(a), q[1] + 10)})
    for i in range(int(dur / 0.4)):
        body(a, t + 0.3 + i * 0.4, 0.4, rotation=-3 * screen(a, "l") if i % 2 == 0 else 0)
    pupils(a, t, 8 * screen(a, "l"), 6)
    pupils(a, t + dur, 0, 0)
    body(a, t + dur, 0.2, rotation=0)
    rest_arms(a, t + dur, 0.3)
    return t + dur + 0.3


@move("knock")
def knock(a, t, n=3):
    t = front(a, t)
    g = geo(a, "l")
    door = (g["S"][0] + screen(a, "l") * rig4.reach(g) * 0.6, g["S"][1] + rig4.reach(g) * 0.05)
    keys = [(0, door, 0.25, "power2.out")]
    for i in range(n):
        keys += [(0.3 + i * 0.25, (door[0] + screen(a, "l") * 16, door[1]), 0.08, "power3.in"), (0.38 + i * 0.25, door, 0.15, "power2.out")]
    reach(a, "l", t, keys, hold=0.2)
    pupils(a, t, 8 * screen(a, "l"), 0)
    pupils(a, t + 1.2, 0, 0)
    return t + 0.6 + n * 0.25 + 0.3


@move("push")
def push(a, t, dur=1.4, d=None):
    """side-on, both arms straight out in front, leaning into it"""
    t = side_view(a, t, d)
    arms(a, t, 0.3, r=88, l=-88, fr=0, fl=0, ease="power2.out")
    body(a, t + 0.3, 0.4, rotation=0, scaleY=0.96, skewX=-8 * a.dir)
    shake(a, t + 0.4, dur - 0.5, 3)
    body(a, t + dur, 0.3, scaleY=1, skewX=0)
    a.mouth("wide", t + 0.3)
    brows(a, t + 0.3, 6)
    brows(a, t + dur, 0)
    a.mouth("smile", t + dur)
    rest_arms(a, t + dur, 0.3)
    return front(a, t + dur + 0.3)


@move("pull_rope")
def pull_rope(a, t, n=3, step=0.7):
    t = front(a, t)
    for i in range(n):
        tt = t + i * step
        far = {s: (cx(a) + screen(a, s) * hr(a) * 0.8 + 50, geo(a, s)["S"][1] + rig4.reach(geo(a, s)) * 0.4) for s in "rl"}
        near = {s: (cx(a) + screen(a, s) * hr(a) * 0.8 - 30, geo(a, s)["S"][1] + rig4.reach(geo(a, s)) * 0.45) for s in "rl"}
        hands_to(a, tt, step * 0.3, far)
        hands_to(a, tt + step * 0.3, step * 0.7, near, "power2.out")
        body(a, tt + step * 0.3, step * 0.7, rotation=-8)
        body(a, tt, step * 0.3, rotation=2)
    body(a, t + n * step, 0.25, rotation=0)
    rest_arms(a, t + n * step, 0.25)
    brows(a, t, 6)
    brows(a, t + n * step, 0)
    return t + n * step + 0.25


@move("lift_heavy")
def lift_heavy(a, t):
    t = front(a, t)
    low = {s: (cx(a) + screen(a, s) * hr(a) * 2.5, geo(a, s)["S"][1] + rig4.reach(geo(a, s)) * 0.85) for s in "rl"}
    mid = {s: (cx(a) + screen(a, s) * hr(a) * 2.5, geo(a, s)["S"][1] + rig4.reach(geo(a, s)) * 0.35) for s in "rl"}
    body(a, t, 0.35, "power2.out", scaleY=0.84, scaleX=1.06)
    hands_to(a, t, 0.35, low)
    shake(a, t + 0.4, 0.6, 3)
    body(a, t + 1.0, 0.5, "power2.out", scaleY=1, scaleX=1)
    hands_to(a, t + 1.0, 0.5, mid)
    a.mouth("wide", t + 0.4)
    brows(a, t + 0.4, 8)
    a.mouth("smile", t + 1.6)
    brows(a, t + 1.6, 0)
    rest_arms(a, t + 1.8, 0.3)
    return t + 2.1


@move("throw_ball")
def throw_ball(a, t, side="r"):
    t = front(a, t)
    g = geo(a, side)
    sg = screen(a, side)
    reach(a, side, t, [(0, (g["S"][0] + sg * rig4.reach(g) * 0.4, g["S"][1] - rig4.reach(g) * 0.55), 0.35, "power2.out"),
                       (0.5, (cx(a) - sg * hr(a) * 2, g["S"][1] + rig4.reach(g) * 0.5), 0.18, "power3.in")])
    body(a, t, 0.35, rotation=-6 * sg)
    body(a, t + 0.5, 0.18, "power3.in", rotation=8 * sg)
    body(a, t + 0.75, 0.3, rotation=0)
    a.mouth("wide", t + 0.55)
    a.mouth("smile", t + 1.0)
    return t + 1.1


@move("catch_ball")
def catch_ball(a, t):
    t = front(a, t)
    up = {s: (cx(a) + screen(a, s) * hr(a) * 2.2, geo(a, s)["S"][1] - rig4.reach(geo(a, s)) * 0.1) for s in "rl"}
    hug = {s: chest(a, s, -4, 10) for s in "rl"}
    pupils(a, t, 0, -8)
    hands_to(a, t, 0.3, up, "back.out(1.5)")
    hands_to(a, t + 0.7, 0.12, hug, "power2.in")
    body(a, t + 0.7, 0.1, scaleY=0.92)
    body(a, t + 0.8, 0.3, "back.out(2)", scaleY=1)
    pupils(a, t + 0.7, 0, 0)
    a.mouth("o", t + 0.3)
    a.mouth("wide", t + 0.85)
    hop(a, t + 0.9, 40, 0.4)
    rest_arms(a, t + 1.5, 0.3)
    a.mouth("smile", t + 1.6)
    return t + 1.8


@move("kick_ball")
def kick_ball(a, t, d=None):
    t = side_view(a, t, d)
    a.rot("leg-r", 30, t, 0.25, "power2.out")
    a.rot("shin-r", 60, t, 0.25)
    a.rot("arm-l", -40, t, 0.25)
    a.rot("arm-r", 30, t, 0.25)
    a.rot("leg-r", -55, t + 0.3, 0.14, "power3.out")
    a.rot("shin-r", 0, t + 0.3, 0.14, "power3.out")
    a.rot("arm-l", 30, t + 0.3, 0.14)
    a.rot("arm-r", -40, t + 0.3, 0.14)
    body(a, t + 0.3, 0.14, rotation=-6)
    a.rot("leg-r", 0, t + 0.7, 0.3)
    body(a, t + 0.7, 0.3, rotation=0)
    rest_arms(a, t + 0.7, 0.3)
    a.mouth("wide", t + 0.3)
    a.mouth("smile", t + 1.0)
    return front(a, t + 1.0)          # back to facing the camera


@move("jump_rope")
def jump_rope(a, t, n=5, step=0.45):
    t = front(a, t)
    for i in range(n):
        tt = t + i * step
        hop(a, tt, 40, step)
        arms(a, tt, step / 2, r=40, l=-40, fr=-40, fl=40)
        arms(a, tt + step / 2, step / 2, r=20, l=-20, fr=-60, fl=60)
    rest_arms(a, t + n * step, 0.25)
    return t + n * step + 0.25


@move("paint")
def paint(a, t, n=4):
    t = front(a, t)
    g = geo(a, "l")
    sg = screen(a, "l")
    base = (g["S"][0] + sg * rig4.reach(g) * 0.55, g["S"][1] + rig4.reach(g) * 0.1)
    keys = [(0, base, 0.25, "power2.out")]
    for i in range(n):
        keys.append((0.25 + i * 0.35, (base[0], base[1] + (50 if i % 2 == 0 else -40)), 0.35, "sine.inOut"))
    reach(a, "l", t, keys)
    pupils(a, t, 8 * sg, 0)
    a.rot("head", -5 * sg, t, 0.3)
    a.rot("head", 0, t + 0.25 + n * 0.35, 0.3)
    pupils(a, t + 0.25 + n * 0.35, 0, 0)
    return t + 0.5 + n * 0.35


# ================================================================== feelings
@move("cry")
def cry(a, t, dur=1.6):
    t = front(a, t)
    for s in "rl":
        e = spot(a, s, "eyes")
        reach(a, s, t, [(0, (e[0], e[1] + 14), 0.25, "power2.out")], hold=dur - 0.25, face=True)
    eyes_closed(a, t)
    a.mouth("o", t)
    brows(a, t, 6)
    shake(a, t + 0.25, dur - 0.3, 3, 0.09)
    eyes_closed(a, t + dur, False)
    brows(a, t + dur, 0)
    a.mouth("smile", t + dur + 0.2)
    return t + dur + 0.3


@move("angry")
def angry(a, t, dur=1.4):
    t = front(a, t)
    hands_to(a, t, 0.2, {s: _touch_target(a, s, "hips")[0] for s in "rl"})
    brows(a, t, 10)
    a.mouth("o", t)
    for i in range(2):
        legs_front(a, t + 0.2 + i * 0.5, "r" if i == 0 else "l", 30, 0.15, "power2.out")
        legs_front(a, t + 0.35 + i * 0.5, "r" if i == 0 else "l", 0, 0.08, "power3.in")
        body(a, t + 0.43 + i * 0.5, 0.06, scaleY=0.95)
        body(a, t + 0.49 + i * 0.5, 0.15, scaleY=1)
    a.rot("head", 5, t, 0.2)
    a.rot("head", 0, t + dur, 0.3)
    brows(a, t + dur, 0)
    a.mouth("smile", t + dur)
    rest_arms(a, t + dur, 0.3)
    return front(a, t + dur + 0.3)


@move("shy")
def shy(a, t, dur=1.6):
    t = front(a, t)
    hands_to(a, t, 0.35, {s: (cx(a) + screen(a, s) * hr(a) * 0.9, geo(a, s)["S"][1] + rig4.reach(geo(a, s)) * 0.6) for s in "rl"})
    a.rot("head", 10, t, 0.4)
    pupils(a, t, 6, 7, 0.3)
    for i in range(int(dur / 0.5)):
        body(a, t + 0.3 + i * 0.5, 0.5, rotation=3 if i % 2 == 0 else -3)
    body(a, t + dur, 0.3, rotation=0)
    a.rot("head", 0, t + dur, 0.3)
    pupils(a, t + dur, 0, 0)
    rest_arms(a, t + dur, 0.3)
    return t + dur + 0.3


@move("proud")
def proud(a, t, dur=1.4):
    t = front(a, t)
    hands_to(a, t, 0.25, {s: _touch_target(a, s, "hips")[0] for s in "rl"})
    body(a, t, 0.3, "back.out(2)", scaleY=1.05, scaleX=1.02)
    a.rot("head", -8, t, 0.3)
    eyes_closed(a, t + 0.3)
    a.mouth("wide", t + 0.2)
    body(a, t + dur, 0.3, scaleY=1, scaleX=1)
    a.rot("head", 0, t + dur, 0.3)
    eyes_closed(a, t + dur, False)
    a.mouth("smile", t + dur)
    rest_arms(a, t + dur, 0.3)
    return front(a, t + dur + 0.3)


@move("scared")
def scared(a, t, dur=1.4):
    t = front(a, t)
    for s in "rl":
        c = spot(a, s, "cheeks")
        reach(a, s, t, [(0, (c[0], c[1] + 20), 0.15, "power3.out")], hold=dur - 0.15, face=True)
    body(a, t, 0.15, scaleY=0.92)
    brows(a, t, -12, 0.1)
    a.mouth("o", t)
    shake(a, t + 0.15, dur - 0.2, 4, 0.05)
    body(a, t + dur, 0.3, scaleY=1)
    brows(a, t + dur, 0)
    a.mouth("smile", t + dur)
    return t + dur + 0.3


@move("cold")
def cold(a, t, dur=1.6):
    t = front(a, t)
    hands_to(a, t, 0.3, {s: (geo(a, "l" if s == "r" else "r")["S"][0] - screen(a, s) * hr(a) * 0.4, geo(a, s)["S"][1] + hr(a) * 1.4) for s in "rl"})
    body(a, t, 0.3, scaleY=0.95, scaleX=0.97)
    eyes_closed(a, t + 0.2)
    a.mouth("o", t)
    shake(a, t + 0.3, dur - 0.3, 3, 0.05)
    body(a, t + dur, 0.3, scaleY=1, scaleX=1)
    eyes_closed(a, t + dur, False)
    a.mouth("smile", t + dur)
    rest_arms(a, t + dur, 0.3)
    return front(a, t + dur + 0.3)


@move("hot")
def hot(a, t, n=5):
    """fanning the face with one hand"""
    t = front(a, t)
    c = spot(a, "r", "cheeks")
    sg = screen(a, "r")
    p0 = (c[0] + sg * 40, c[1])
    keys = [(0, p0, 0.2, "power2.out")] + wiggle_keys(p0, (c[0] + sg * 40, c[1] - 50), n * 2, 0.14, t0=0.2)
    reach(a, "r", t, keys, face=True)
    a.mouth("open", t)
    eyes_closed(a, t + 0.2)
    eyes_closed(a, t + 0.2 + n * 0.28, False)
    a.mouth("smile", t + 0.3 + n * 0.28)
    return t + 0.5 + n * 0.28


@move("excited")
def excited(a, t, n=6, step=0.22):
    t = front(a, t)
    hands_to(a, t, 0.15, {s: chest(a, s, -6, -10) for s in "rl"})
    for i in range(n):
        hop(a, t + i * step, 30, step)
    a.mouth("wide", t)
    a.mouth("smile", t + n * step)
    rest_arms(a, t + n * step, 0.25)
    return t + n * step + 0.25


@move("giggle")
def giggle(a, t, dur=1.2):
    t = front(a, t)
    m = land(a)["mouth"]
    reach(a, "r", t, [(0, (m[0] + screen(a, "r") * 6, m[1] + 6), 0.2, "power2.out")], hold=dur - 0.2, face=True)
    eyes_closed(a, t + 0.1)
    for i in range(int(dur / 0.12)):
        body(a, t + i * 0.12, 0.06, y=-5 if i % 2 else 0)
    a.rot("head", 6, t, 0.2)
    a.rot("head", 0, t + dur, 0.2)
    eyes_closed(a, t + dur, False)
    return t + dur + 0.3


@move("wow")
def wow(a, t, dur=1.2):
    t = front(a, t)
    for s in "rl":
        c = spot(a, s, "cheeks")
        reach(a, s, t, [(0, c, 0.2, "back.out(2)")], hold=dur - 0.2, face=True)
    a.mouth("o", t)
    brows(a, t, -12, 0.1)
    body(a, t, 0.2, "back.out(2)", scaleY=1.05)
    body(a, t + dur, 0.3, scaleY=1)
    brows(a, t + dur, 0)
    a.mouth("smile", t + dur)
    return t + dur + 0.3


@move("oops")
def oops(a, t):
    t = front(a, t)
    hx, hy, hrx, hry = land(a)["head"]
    reach(a, "r", t, [(0, (cx(a) + screen(a, "r") * hrx * 0.6, hy - hry * 0.8), 0.2, "power2.out")], hold=0.7, face=True)
    a.rot("head", 8, t, 0.2)
    eyes_closed(a, t + 0.1)
    a.mouth("wide", t + 0.1)
    body(a, t, 0.2, scaleY=0.95)
    body(a, t + 0.9, 0.3, scaleY=1)
    a.rot("head", 0, t + 0.9, 0.3)
    eyes_closed(a, t + 0.9, False)
    a.mouth("smile", t + 1.0)
    return t + 1.2


@move("sleepy")
def sleepy(a, t, dur=2.0):
    t = front(a, t)
    a.tw(".p-lid", {"scaleY": 0.55, "transformOrigin": "50% 0%", "duration": 0.5}, t)
    for i in range(int(dur / 0.7)):
        a.rot("head", 12, t + i * 0.7, 0.45, "power1.in")
        a.rot("head", 0, t + i * 0.7 + 0.45, 0.25, "power2.out")
    eyes_closed(a, t + dur, False, 0.2)
    return t + dur + 0.2


@move("hungry")
def hungry(a, t, n=3):
    """rubbing the tummy in circles"""
    t = front(a, t)
    tm = spot(a, "r", "tummy")
    keys = [(0, tm, 0.2, "power2.out")]
    for i in range(n * 4):
        ang = i * math.pi / 2
        keys.append((0.2 + i * 0.15, (tm[0] + 18 * math.cos(ang), tm[1] + 18 * math.sin(ang)), 0.15, "none"))
    reach(a, "r", t, keys)
    a.mouth("o", t)
    pupils(a, t, 0, -6)
    a.mouth("smile", t + 0.2 + n * 0.6)
    pupils(a, t + 0.2 + n * 0.6, 0, 0)
    return t + 0.45 + n * 0.6


@move("love")
def love(a, t, dur=1.6):
    """both hands on the heart, eyes closed, gentle sway"""
    t = front(a, t)
    heart = chest(a, "l", -hr(a) * 1.2, -10)
    hands_to(a, t, 0.3, {"l": heart, "r": (heart[0] + screen(a, "r") * hr(a) * 0.4 * -1 - 10, heart[1] + 8)})
    eyes_closed(a, t + 0.3)
    for i in range(int(dur / 0.6)):
        body(a, t + 0.3 + i * 0.6, 0.6, rotation=4 if i % 2 == 0 else -4)
    body(a, t + dur, 0.3, rotation=0)
    eyes_closed(a, t + dur, False)
    rest_arms(a, t + dur, 0.3)
    return t + dur + 0.3


@move("confused")
def confused(a, t, dur=1.4):
    t = front(a, t)
    hx, hy, hrx, hry = land(a)["head"]
    p0 = (cx(a) + screen(a, "r") * hrx * 0.7, hy - hry * 0.55)
    reach(a, "r", t, [(0, p0, 0.25, "power2.out")] + wiggle_keys(p0, (p0[0], p0[1] - 16), 6, 0.14, t0=0.25), face=True)
    a.rot("head", 10, t, 0.3)
    pupils(a, t, 6, -6)
    brows(a, t, -6)
    a.mouth("o", t)
    a.rot("head", 0, t + dur, 0.3)
    pupils(a, t + dur, 0, 0)
    brows(a, t + dur, 0)
    a.mouth("smile", t + dur)
    return t + dur + 0.3


# ================================================================== gestures
@move("come_here")
def come_here(a, t, n=3):
    t = front(a, t)
    g = geo(a, "l")
    sg = screen(a, "l")
    p0 = (g["S"][0] + sg * rig4.reach(g) * 0.55, g["S"][1] + rig4.reach(g) * 0.2)
    p1 = (g["S"][0] + sg * rig4.reach(g) * 0.25, g["S"][1] - rig4.reach(g) * 0.05)
    reach(a, "l", t, [(0, p0, 0.25, "power2.out")] + wiggle_keys(p0, p1, n * 2, 0.22, t0=0.25))
    a.talk(t + 0.2, t + 0.2 + n * 0.44)
    return t + 0.5 + n * 0.44


@move("stop")
def stop_hand(a, t, hold=1.0):
    t = front(a, t)
    g = geo(a, "l")
    sg = screen(a, "l")
    reach(a, "l", t, [(0, (g["S"][0] + sg * rig4.reach(g) * 0.62, g["S"][1] - rig4.reach(g) * 0.55), 0.2, "back.out(2)")], hold=hold)
    brows(a, t, 8)
    a.mouth("o", t)
    a.mouth("smile", t + hold + 0.2)
    brows(a, t + hold + 0.2, 0)
    return t + hold + 0.45


@move("shh")
def shh(a, t, hold=1.0):
    t = front(a, t)
    m = land(a)["mouth"]
    reach(a, "r", t, [(0, (m[0], m[1] - 2), 0.25, "power2.out")], hold=hold, face=True)
    a.mouth("o", t)
    eyes_closed(a, t + 0.2)
    a.rot("head", 4, t, 0.25)
    eyes_closed(a, t + 0.25 + hold, False)
    a.rot("head", 0, t + 0.25 + hold, 0.25)
    a.mouth("smile", t + 0.3 + hold)
    return t + 0.5 + hold


@move("listen")
def listen(a, t, hold=1.2):
    t = front(a, t)
    e = spot(a, "l", "ears")
    reach(a, "l", t, [(0, (e[0] + screen(a, "l") * 18, e[1]), 0.25, "power2.out")], hold=hold, face=True)
    a.rot("head", -8 * screen(a, "l"), t, 0.3)
    pupils(a, t, 8 * screen(a, "l"), -4)
    a.rot("head", 0, t + 0.25 + hold, 0.3)
    pupils(a, t + 0.25 + hold, 0, 0)
    return t + 0.5 + hold


@move("look_far")
def look_far(a, t, dur=1.6):
    """hand over the eyes like a visor, looking left then right"""
    t = front(a, t)
    hx, hy, hrx, hry = land(a)["head"]
    reach(a, "r", t, [(0, (cx(a) + screen(a, "r") * hrx * 0.3, land(a)["eyes"] - hry * 0.5), 0.25, "power2.out")], hold=dur, face=True)   # visor above the brows
    pupils(a, t + 0.25, -9, -3, 0.3)
    a.rot("head", 6, t + 0.25, 0.4)
    pupils(a, t + 0.25 + dur / 2, 9, -3, 0.4)
    a.rot("head", -6, t + 0.25 + dur / 2, 0.5)
    pupils(a, t + 0.25 + dur, 0, 0)
    a.rot("head", 0, t + 0.25 + dur, 0.3)
    return t + 0.5 + dur


@move("salute")
def salute(a, t, hold=1.0):
    t = front(a, t)
    hx, hy, hrx, hry = land(a)["head"]
    reach(a, "r", t, [(0, (cx(a) + screen(a, "r") * hrx * 0.55, hy - hry * 0.45), 0.2, "back.out(2)")], hold=hold, face=True)
    body(a, t, 0.2, scaleY=1.04)
    body(a, t + 0.2 + hold, 0.25, scaleY=1)
    a.mouth("wide", t)
    a.mouth("smile", t + 0.5)
    return t + 0.45 + hold


@move("fist_pump")
def fist_pump(a, t, n=3):
    t = front(a, t)
    for i in range(n):
        arms(a, t + i * 0.35, 0.15, l=-125, fl=20, ease="power3.out")
        arms(a, t + i * 0.35 + 0.15, 0.2, l=-85, fl=-75)
        hop(a, t + i * 0.35, 20, 0.35)
    arms(a, t + n * 0.35, 0.25, l=0, fl=0)
    a.mouth("wide", t)
    a.mouth("smile", t + n * 0.35)
    return t + n * 0.35 + 0.25


@move("point_self")
def point_self(a, t, hold=1.0):
    t = front(a, t)
    hands_to(a, t, 0.25, {"r": chest(a, "l", -hr(a) * 1.4, -16)})
    a.rot("head", -4, t, 0.25)
    a.talk(t + 0.2, t + 0.25 + hold)
    a.rot("arm-r", 0, t + 0.25 + hold, 0.25)
    a.rot("fore-r", 0, t + 0.25 + hold, 0.25)
    a.rot("head", 0, t + 0.25 + hold, 0.25)
    return t + 0.5 + hold


@move("call_out")
def call_out(a, t, hold=1.2):
    """hands round the mouth, calling someone far away"""
    t = front(a, t)
    m = land(a)["mouth"]
    for s in "rl":
        reach(a, s, t, [(0, (m[0] + screen(a, s) * hr(a) * 1.3, m[1] - 4), 0.25, "power2.out")], hold=hold, face=True)
    body(a, t + 0.2, 0.3, scaleY=1.04, rotation=-3)
    a.mouth("wide", t + 0.25)
    a.mouth("o", t + 0.25 + hold * 0.5)
    a.mouth("wide", t + 0.25 + hold * 0.75)
    body(a, t + 0.25 + hold, 0.3, scaleY=1, rotation=0)
    a.mouth("smile", t + 0.5 + hold)
    return t + 0.55 + hold


@move("curtsy")
def curtsy(a, t):
    t = front(a, t)
    q = {s: (geo(a, s)["S"][0] + screen(a, s) * rig4.reach(geo(a, s)) * 0.35, geo(a, s)["S"][1] + rig4.reach(geo(a, s)) * 0.85) for s in "rl"}
    hands_to(a, t, 0.3, q)
    body(a, t, 0.35, "power2.out", scaleY=0.88)
    a.rot("head", 10, t, 0.35)
    eyes_closed(a, t + 0.2)
    body(a, t + 0.9, 0.35, scaleY=1)
    a.rot("head", 0, t + 0.9, 0.35)
    eyes_closed(a, t + 0.9, False)
    rest_arms(a, t + 1.0, 0.3)
    return t + 1.3


# ================================================================== instruments
@move("guitar")
def guitar(a, t, n=8, step=0.25):
    t = front(a, t)
    g = geo(a, "l")
    neck = (g["S"][0] + screen(a, "l") * rig4.reach(g) * 0.5, g["S"][1] + rig4.reach(g) * 0.2)
    hands_to(a, t, 0.25, {"l": neck})
    strum = chest(a, "r", -hr(a) * 0.4, 30)
    reach(a, "r", t, [(0, strum, 0.25, "power2.out")] + wiggle_keys(strum, (strum[0], strum[1] + 30), n, step, t0=0.25))
    for i in range(n):
        body(a, t + 0.25 + i * step, step, y=-6 if i % 2 == 0 else 0)
        a.rot("head", 5 if i % 2 == 0 else -5, t + 0.25 + i * step, step)
    a.rot("head", 0, t + 0.25 + n * step, 0.2)
    a.rot("arm-l", 0, t + 0.25 + n * step, 0.25)
    a.rot("fore-l", 0, t + 0.25 + n * step, 0.25)
    eyes_closed(a, t + 0.4)
    eyes_closed(a, t + 0.25 + n * step, False)
    return t + 0.5 + n * step


@move("piano")
def piano(a, t, n=10, step=0.18):
    t = front(a, t)
    for i in range(n):
        s = "r" if i % 2 == 0 else "l"
        g = geo(a, s)
        x = cx(a) + screen(a, s) * hr(a) * (1.5 + (i % 3) * 0.8)
        y = g["S"][1] + rig4.reach(g) * 0.55
        hands_to(a, t + i * step, step / 2, {s: (x, y - 14)})
        hands_to(a, t + i * step + step / 2, step / 2, {s: (x, y)}, "power2.in")
    pupils(a, t, 0, 7)
    a.rot("head", 5, t, 0.3)
    for i in range(int(n * step / 0.5)):
        body(a, t + i * 0.5, 0.5, rotation=3 if i % 2 == 0 else -3)
    body(a, t + n * step, 0.2, rotation=0)
    a.rot("head", 0, t + n * step, 0.2)
    pupils(a, t + n * step, 0, 0)
    rest_arms(a, t + n * step, 0.25)
    return t + n * step + 0.25


@move("trumpet")
def trumpet(a, t, dur=1.6):
    t = front(a, t)
    m = land(a)["mouth"]
    for s in "rl":
        reach(a, s, t, [(0, (m[0] + screen(a, s) * hr(a) * (0.5 if s == "r" else 1.4), m[1] + 10), 0.25, "power2.out")], hold=dur, face=True)
    a.mouth("o", t + 0.2)
    body(a, t + 0.25, 0.3, rotation=-4, scaleY=1.04)
    for i in range(int(dur / 0.4)):
        body(a, t + 0.25 + i * 0.4, 0.4, scaleX=1.04 if i % 2 == 0 else 1.0)
    body(a, t + 0.25 + dur, 0.3, rotation=0, scaleY=1, scaleX=1)
    a.mouth("smile", t + 0.5 + dur)
    return t + 0.55 + dur


@move("maracas")
def maracas(a, t, n=8, step=0.2):
    t = front(a, t)
    for i in range(n):
        k = 1 if i % 2 == 0 else -1
        arms(a, t + i * step, step, r=110 + 12 * k, l=-110 + 12 * k, fr=30, fl=-30)
    hop(a, t, 20, n * step / 2)
    hop(a, t + n * step / 2, 20, n * step / 2)
    a.mouth("wide", t)
    a.mouth("smile", t + n * step)
    rest_arms(a, t + n * step, 0.3)
    return t + n * step + 0.3


# ================================================================== dances
@move("disco_point")
def disco_point(a, t, n=4, step=0.5):
    t = front(a, t)
    hands_to(a, t, 0.2, {"r": _touch_target(a, "r", "hips")[0]})
    for i in range(n):
        g = geo(a, "l")
        sg = screen(a, "l")
        up = (g["S"][0] + sg * rig4.reach(g) * 0.6, g["S"][1] - rig4.reach(g) * 0.75)
        down = (cx(a) - sg * hr(a) * 2, g["S"][1] + rig4.reach(g) * 0.75)
        hands_to(a, t + i * step, step * 0.4, {"l": up if i % 2 == 0 else down}, "power3.out")
        body(a, t + i * step, step * 0.4, rotation=-5 * sg if i % 2 == 0 else 5 * sg, x=10 * sg if i % 2 == 0 else -10 * sg)
    body(a, t + n * step, 0.25, rotation=0, x=0)
    rest_arms(a, t + n * step, 0.25)
    return t + n * step + 0.25


@move("floss")
def floss(a, t, n=6, step=0.3):
    t = front(a, t)
    for i in range(n):
        s = 1 if i % 2 == 0 else -1
        y = geo(a, "r")["S"][1] + rig4.reach(geo(a, "r")) * 0.75
        q = {"r": (cx(a) + s * hr(a) * 4.2, y), "l": (cx(a) + s * hr(a) * 4.2 + hr(a) * 2.2, y)}
        hands_to(a, t + i * step, step, q)
        body(a, t + i * step, step, x=-10 * s, rotation=-3 * s)
    body(a, t + n * step, 0.2, x=0, rotation=0)
    rest_arms(a, t + n * step, 0.25)
    a.mouth("wide", t)
    a.mouth("smile", t + n * step)
    return t + n * step + 0.25


@move("dab")
def dab(a, t, hold=0.8):
    t = front(a, t)
    g = geo(a, "l")
    sg = screen(a, "l")
    hands_to(a, t, 0.2, {"l": (g["S"][0] + sg * rig4.reach(g) * 0.7, g["S"][1] - rig4.reach(g) * 0.6)}, "power3.out")
    reach(a, "r", t, [(0, (cx(a) + sg * hr(a) * 0.6, land(a)["eyes"] + 6), 0.2, "power3.out")], hold=hold, face=True)
    a.rot("head", 14 * sg, t, 0.2)
    body(a, t, 0.2, rotation=4 * sg)
    a.rot("head", 0, t + 0.2 + hold, 0.25)
    body(a, t + 0.2 + hold, 0.25, rotation=0)
    a.rot("arm-l", 0, t + 0.2 + hold, 0.25)
    a.rot("fore-l", 0, t + 0.2 + hold, 0.25)
    return t + 0.45 + hold


@move("sprinkler")
def sprinkler(a, t, n=6, step=0.2):
    t = front(a, t)
    hx, hy, hrx, hry = land(a)["head"]
    reach(a, "r", t, [(0, (cx(a) + screen(a, "r") * hrx * 0.7, hy - hry * 0.1), 0.2, "power2.out")], hold=n * step + 0.3, face=True)
    arms(a, t, 0.2, l=-90, fl=0)
    for i in range(n):
        body(a, t + 0.2 + i * step, step, "steps(1)", rotation=-4 * screen(a, "l") * (i + 1) / n)
    body(a, t + 0.2 + n * step, 0.2, rotation=0)
    arms(a, t + 0.4 + n * step, 0.25, l=0)
    return t + 0.7 + n * step


@move("jazz_hands")
def jazz_hands(a, t, dur=1.2):
    t = front(a, t)
    arms(a, t, 0.2, r=70, l=-70, fr=80, fl=-80, ease="back.out(2)")       # forearms up, hands spread beside the face
    for i in range(int(dur / 0.1)):
        k = 6 if i % 2 == 0 else -6
        arms(a, t + 0.2 + i * 0.1, 0.1, fr=80 + k, fl=-80 - k)
    a.mouth("wide", t)
    hop(a, t, 30, 0.4)
    rest_arms(a, t + 0.2 + dur, 0.25)
    a.mouth("smile", t + 0.2 + dur)
    return t + 0.45 + dur


@move("chicken_dance")
def chicken_dance(a, t):
    t = front(a, t)
    end = M.MOVES["flap"](a, t, 1.0)
    for i in range(4):
        body(a, end + i * 0.25, 0.25, skewX=8 if i % 2 == 0 else -8, scaleY=0.92)
    body(a, end + 1.0, 0.2, skewX=0, scaleY=1)
    return M.clap_seq(a, [(end + 1.4 + i * 0.3, "mid") for i in range(4)], end + 1.1)


@move("hokey_arm")
def hokey_arm(a, t, side="l"):
    """put your arm in, put your arm out, shake it all about"""
    t = front(a, t)
    g = geo(a, side)
    sg = screen(a, side)
    inn = (cx(a) + sg * hr(a) * 0.5, g["S"][1] + rig4.reach(g) * 0.3)
    out = (g["S"][0] + sg * rig4.reach(g) * 0.95, g["S"][1] + rig4.reach(g) * 0.1)
    keys = [(0, inn, 0.3, "power2.out"), (0.6, out, 0.3, "power2.out"), (1.2, inn, 0.3, "power2.out"), (1.6, out, 0.25, "power2.out")]
    keys += wiggle_keys(out, (out[0], out[1] - 26), 6, 0.1, t0=1.9)
    reach(a, side, t, keys)
    shake(a, t + 1.9, 0.6, 4)
    return t + 2.85


@move("side_step")
def side_step(a, t, n=4, step=0.5, dist=60):
    t = front(a, t)
    x0 = a.x
    for i in range(n):
        s = 1 if (i // 2) % 2 == 0 else -1
        tt = t + i * step
        slide(a, tt, a.x + s * dist, step, "sine.inOut")
        legs_front(a, tt, "l" if s > 0 else "r", 20, step / 2)
        legs_front(a, tt + step / 2, "l" if s > 0 else "r", 0, step / 2, "sine.in")
        M.clap_seq(a, [(tt + step * 0.9, "mid")], tt + step * 0.4) if i == n - 1 else None
        arms(a, tt, step, r=30 if s > 0 else 10, l=-10 if s > 0 else -30)
    slide(a, t + n * step, x0, 0.01)
    rest_arms(a, t + n * step, 0.25)
    return t + n * step + 0.4


@move("heel_toe")
def heel_toe(a, t, n=4, step=0.45):
    t = front(a, t)
    hands_to(a, t, 0.2, {s: _touch_target(a, s, "hips")[0] for s in "rl"})
    for i in range(n):
        s = "r" if (i // 2) % 2 == 0 else "l"
        sg = 1 if s == "l" else -1
        piv = a.mod.PIV[a.view][f"leg-{s}"]
        a.tw(f".vw-{a.view} .p-leg-{s}", {"rotation": (16 if i % 2 == 0 else -6) * -sg * (-1 if s == "r" else 1), "svgOrigin": f"{piv[0]} {piv[1]}", "duration": step * 0.5}, t + 0.2 + i * step)
        hop(a, t + 0.2 + i * step, 14, step)
    for s in "rl":
        piv = a.mod.PIV[a.view][f"leg-{s}"]
        a.tw(f".vw-{a.view} .p-leg-{s}", {"rotation": 0, "svgOrigin": f"{piv[0]} {piv[1]}", "duration": 0.2}, t + 0.2 + n * step)
    rest_arms(a, t + 0.2 + n * step, 0.25)
    return t + 0.45 + n * step


@move("robot")
def robot(a, t, n=6, step=0.35):
    t = front(a, t)
    poses = [(90, -90, -90, 90), (90, 0, 0, 0), (0, -90, 0, 90), (45, -45, -90, 90), (90, -90, 0, 0), (0, 0, -90, 90)]
    for i in range(n):
        r, l, fr, fl = poses[i % len(poses)]
        arms(a, t + i * step, 0.08, r=r, l=l, fr=fr, fl=fl, ease="power4.out")
        a.rot("head", 6 if i % 2 == 0 else -6, t + i * step, 0.08, "power4.out")
        body(a, t + i * step, 0.08, "power4.out", y=-6 if i % 2 == 0 else 0)
    rest_arms(a, t + n * step, 0.1)
    a.rot("head", 0, t + n * step, 0.1)
    body(a, t + n * step, 0.1, y=0)
    a.mouth("o", t)
    a.mouth("smile", t + n * step)
    return t + n * step + 0.2


@move("shake_it")
def shake_it(a, t, dur=1.2):
    t = front(a, t)
    arms(a, t, 0.2, r=60, l=-60, fr=-30, fl=30)
    shake(a, t + 0.2, dur, 8, 0.07)
    for i in range(int(dur / 0.07)):
        a.rot("head", 4 if i % 2 == 0 else -4, t + 0.2 + i * 0.07, 0.07)
    a.rot("head", 0, t + 0.2 + dur, 0.15)
    rest_arms(a, t + 0.2 + dur, 0.25)
    a.mouth("wide", t)
    a.mouth("smile", t + dur)
    return t + 0.45 + dur


@move("head_bob")
def head_bob(a, t, n=8, step=0.3):
    for i in range(n):
        a.rot("head", 8, t + i * step, step / 2, "power2.out")
        a.rot("head", 0, t + i * step + step / 2, step / 2, "power2.in")
        body(a, t + i * step, step / 2, y=-6)
        body(a, t + i * step + step / 2, step / 2, y=0)
    eyes_closed(a, t + 0.2)
    eyes_closed(a, t + n * step, False)
    return t + n * step


@move("moonwalk")
def moonwalk(a, t, dx=-360):
    """faces one way, glides the other"""
    d = 1 if dx < 0 else -1
    t = side_view(a, t, d)
    a._x0()
    n = 6
    step = 0.4
    for i in range(n):
        s, o = ("r", "l") if i % 2 == 0 else ("l", "r")
        tt = t + i * step
        a.rot(f"leg-{s}", -8, tt, step / 2)
        a.rot(f"shin-{s}", 30, tt, step / 2)
        a.rot(f"foot-{s}", -30, tt, step / 2)
        a.rot(f"leg-{s}", 0, tt + step / 2, step / 2)
        a.rot(f"shin-{s}", 0, tt + step / 2, step / 2)
        a.rot(f"foot-{s}", 0, tt + step / 2, step / 2)
    a.rot("arm-r", 20, t, 0.3)
    a.rot("fore-r", -40, t, 0.3)
    slide(a, t, a.x + dx, n * step, "none")
    rest_arms(a, t + n * step, 0.25)
    return t + n * step + 0.25
