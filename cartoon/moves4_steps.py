"""Dance-step composer + dog moves + moves for two or more characters (registers into moves4.MOVES).

A dance step = an ARM pattern + a FOOTWORK pattern played together for n beats ("step:<arms>+<feet>").
Arm patterns only touch the arms (and the face); footwork patterns own the legs and the whole-body transform,
so any arm pattern combines cleanly with any footwork pattern. MOVES["step:clap+march"](a, t, beat=0.45, n=8)
"""
import math
import rig4
import moves4 as M
from moves4 import move, arms, rest_arms, body, front, geo, cx, screen, hr, hands_to, hop, slide, eyes_closed, pupils, legs_front, spin_views, _touch_target

ARMS, FEET = {}, {}


def arm_pat(name):
    def d(fn):
        ARMS[name] = fn
        return fn
    return d


def feet_pat(name):
    def d(fn):
        FEET[name] = fn
        return fn
    return d


def S(a, s):
    return geo(a, s)["S"]


def R(a, s):
    return rig4.reach(geo(a, s))


def out_pt(a, s, fx, fy):
    """point relative to the shoulder: fx along the outward direction, fy down (fractions of arm reach)"""
    sx, sy = S(a, s)
    return (sx + screen(a, s) * R(a, s) * fx, sy + R(a, s) * fy)


def mid_pt(a, s, gap, fy):
    sx, sy = S(a, s)
    return (cx(a) + screen(a, s) * hr(a) * gap, sy + R(a, s) * fy)


# ================================================================== arm patterns: fn(a, t, beat, n)
@arm_pat("clap")
def a_clap(a, t, b, n):
    for i in range(n):
        hands_to(a, t + i * b, b * 0.6, {s: mid_pt(a, s, 3.2, 0.42) for s in "rl"})
        hands_to(a, t + i * b + b * 0.6, b * 0.4, {s: mid_pt(a, s, 1.0, 0.42) for s in "rl"}, "power2.in")


@arm_pat("vee")
def a_vee(a, t, b, n):
    for i in range(n):
        if i % 2 == 0:
            arms(a, t + i * b, b * 0.5, r=125, l=-125, fr=-8, fl=8, ease="back.out(2)")
        else:
            arms(a, t + i * b, b * 0.5, r=20, l=-20, fr=-30, fl=30)


@arm_pat("point_up")
def a_point_up(a, t, b, n):
    for i in range(n):
        up, dn = ("r", "l") if i % 2 == 0 else ("l", "r")
        su, sd = (1 if up == "r" else -1), (1 if dn == "r" else -1)
        arms(a, t + i * b, b * 0.4, **{up: 128 * su, f"f{up}": -6 * su, dn: -15 * sd, f"f{dn}": -70 * sd}, ease="power3.out")

@arm_pat("point_side")
def a_point_side(a, t, b, n):
    for i in range(n):
        s, o = ("r", "l") if i % 2 == 0 else ("l", "r")
        hands_to(a, t + i * b, b * 0.4, {s: out_pt(a, s, 0.97, 0.05), o: mid_pt(a, o, 1.4, 0.32)}, "power3.out")


@arm_pat("punch_up")
def a_punch_up(a, t, b, n):
    for i in range(n):
        up, dn = ("r", "l") if i % 2 == 0 else ("l", "r")
        su, sd = (1 if up == "r" else -1), (1 if dn == "r" else -1)
        arms(a, t + i * b, b * 0.3, **{up: 122 * su, f"f{up}": 0, dn: 20 * sd, f"f{dn}": -100 * sd}, ease="power4.out")
        arms(a, t + i * b + b * 0.55, b * 0.4, **{up: 60 * su, f"f{up}": -60 * su})

@arm_pat("roll")
def a_roll(a, t, b, n):
    steps = n * 4
    for i in range(steps):
        ang = i * math.pi / 2
        q = {}
        for s in "rl":
            ph = ang + (0 if s == "r" else math.pi)
            c = mid_pt(a, s, 0.9, 0.4)
            q[s] = (c[0] + 16 * math.cos(ph), c[1] + 16 * math.sin(ph))
        hands_to(a, t + i * b / 4, b / 4, q, "none")


@arm_pat("swim")
def a_swim(a, t, b, n):
    for i in range(0, n, 2):
        hands_to(a, t + i * b, b * 0.4, {s: mid_pt(a, s, 1.0, 0.3) for s in "rl"})           # reach forward from the chest
        hands_to(a, t + i * b + b * 0.4, b * 0.8, {s: out_pt(a, s, 0.95, -0.02) for s in "rl"})  # big stroke out to the sides
        hands_to(a, t + i * b + b * 1.2, b * 0.8, {s: out_pt(a, s, 0.55, 0.5) for s in "rl"})   # and round back down


@arm_pat("airplane")
def a_airplane(a, t, b, n):
    for i in range(n):
        k = 14 if i % 2 == 0 else -14
        arms(a, t + i * b, b, r=90 + k, l=-90 + k, fr=0, fl=0)


@arm_pat("hips")
def a_hips(a, t, b, n):
    hands_to(a, t, b * 0.5, {s: _touch_target(a, s, "hips")[0] for s in "rl"})
    for i in range(1, n):
        a.rot("head", 6 if i % 2 else -6, t + i * b, b * 0.5)
    a.rot("head", 0, t + n * b - 0.2, 0.2)


@arm_pat("shrug")
def a_shrug(a, t, b, n):
    for i in range(n):
        f = 0.38 if i % 2 == 0 else 0.5
        hands_to(a, t + i * b, b * 0.5, {s: out_pt(a, s, 0.5, f) for s in "rl"}, "back.out(2)", out=-1)


@arm_pat("wings")
def a_wings(a, t, b, n):
    for i in range(n * 2):
        k = 1 if i % 2 == 0 else 0
        arms(a, t + i * b / 2, b / 2, r=20 + 50 * k, l=-20 - 50 * k, fr=-120 + 20 * k, fl=120 - 20 * k, ease="sine.inOut")

@arm_pat("raise_roof")
def a_raise_roof(a, t, b, n):
    for i in range(n * 2):
        hi = i % 2 == 0
        arms(a, t + i * b / 2, b / 2, r=118 if hi else 92, l=-118 if hi else -92, fr=55 if hi else 85, fl=-55 if hi else -85)


@arm_pat("wipe")
def a_wipe(a, t, b, n):
    for i in range(n * 4):
        s = "r" if (i // 4) % 2 == 0 else "l"
        o = "l" if s == "r" else "r"
        ang = i * math.pi / 2
        c = out_pt(a, s, 0.72, -0.12)          # wiping a window out to the side: arm well extended, so the elbow never droops
        hands_to(a, t + i * b / 4, b / 4, {s: (c[0] + 22 * math.cos(ang), c[1] + 22 * math.sin(ang)), o: mid_pt(a, o, 1.6, 0.6)}, "none")


@arm_pat("clap_side")
def a_clap_side(a, t, b, n):
    for i in range(n):
        side = -1 if i % 2 == 0 else 1
        dx = side * hr(a) * 3.2
        hands_to(a, t + i * b, b * 0.55, {s: (mid_pt(a, s, 3.0, 0.35)[0] + dx, mid_pt(a, s, 3.0, 0.35)[1]) for s in "rl"})
        hands_to(a, t + i * b + b * 0.55, b * 0.45, {s: (mid_pt(a, s, 0.95, 0.35)[0] + dx, mid_pt(a, s, 0.95, 0.35)[1]) for s in "rl"}, "power2.in")


@arm_pat("egg_beater")
def a_egg_beater(a, t, b, n):
    steps = n * 4
    for i in range(steps):
        ang = i * math.pi / 2
        q = {}
        for s in "rl":
            ph = ang + (0 if s == "r" else math.pi)
            c = mid_pt(a, s, 0.4, 0.5)
            q[s] = (c[0] + 22 * math.sin(ph), c[1] + 12 * math.cos(ph))
        hands_to(a, t + i * b / 4, b / 4, q, "none")


@arm_pat("hitchhike")
def a_hitchhike(a, t, b, n):
    for i in range(n):
        s, o = ("r", "l") if (i // 2) % 2 == 0 else ("l", "r")
        hands_to(a, t + i * b, b * 0.4, {s: out_pt(a, s, 0.6, -0.15), o: mid_pt(a, o, 1.4, 0.45)}, "power2.out")
        hands_to(a, t + i * b + b * 0.5, b * 0.4, {s: out_pt(a, s, 0.45, -0.3)})


@arm_pat("cross_open")
def a_cross_open(a, t, b, n):
    for i in range(n):
        if i % 2 == 0:
            hands_to(a, t + i * b, b * 0.5, {s: (S(a, "l" if s == "r" else "r")[0] - screen(a, s) * hr(a) * 0.6, S(a, s)[1] + hr(a) * 1.6) for s in "rl"})
        else:
            hands_to(a, t + i * b, b * 0.5, {s: out_pt(a, s, 0.9, -0.2) for s in "rl"}, "back.out(1.6)")


@arm_pat("one_up")
def a_one_up(a, t, b, n):
    for i in range(n):
        up, o = ("r", "l") if (i // 2) % 2 == 0 else ("l", "r")
        su = 1 if up == "r" else -1
        arms(a, t + i * b, b * 0.5, **{up: (128 if i % 2 == 0 else 108) * su, f"f{up}": (-6 if i % 2 == 0 else 24) * su, o: 0, f"f{o}": 0})

@arm_pat("swing")
def a_swing(a, t, b, n):
    for i in range(n):
        k = 1 if i % 2 == 0 else -1
        arms(a, t + i * b, b, r=50 * k + (20 if k > 0 else 0), l=50 * k - (20 if k < 0 else 0), fr=-20, fl=20)


@arm_pat("conduct")
def a_conduct(a, t, b, n):
    for i in range(n):
        ang = (110, 60, 90, 40)[i % 4]
        arms(a, t + i * b, b * 0.8, r=ang, fr=30, ease="back.out(2)")
    eyes_closed(a, t + b)
    eyes_closed(a, t + n * b - 0.1, False)


@arm_pat("snap")
def a_snap(a, t, b, n):
    for i in range(n):
        s = "r" if i % 2 == 0 else "l"
        o = "l" if s == "r" else "r"
        hands_to(a, t + i * b, b * 0.3, {s: out_pt(a, s, 0.55, 0.1), o: out_pt(a, o, 0.25, 0.6)}, "power3.out")


# ================================================================== footwork: fn(a, t, beat, n)  (owns legs + whole-body transform)
@feet_pat("bounce")
def f_bounce(a, t, b, n):
    for i in range(n):
        body(a, t + i * b, b / 2, "power2.out", y=-14, scaleY=1.01)
        body(a, t + i * b + b / 2, b / 2, "power2.in", y=0, scaleY=0.97)
    body(a, t + n * b, 0.15, scaleY=1)


@feet_pat("step_touch")
def f_step_touch(a, t, b, n):
    for i in range(n):
        s = "r" if i % 2 == 0 else "l"
        legs_front(a, t + i * b, s, 26, b / 2)
        legs_front(a, t + i * b + b / 2, s, 0, b / 2, "sine.in")
        body(a, t + i * b, b, rotation=4 if s == "l" else -4, x=10 if s == "l" else -10)
    body(a, t + n * b, 0.2, rotation=0, x=0)


@feet_pat("march")
def f_march(a, t, b, n):
    for i in range(n):
        s = "r" if i % 2 == 0 else "l"
        legs_front(a, t + i * b, s, 46, b / 2)
        legs_front(a, t + i * b + b / 2, s, 0, b / 2, "sine.in")
        body(a, t + i * b, b / 2, y=-10)
        body(a, t + i * b + b / 2, b / 2, y=0)


@feet_pat("twist")
def f_twist(a, t, b, n):
    for i in range(n):
        k = 1 if i % 2 == 0 else -1
        body(a, t + i * b, b, skewX=9 * k, x=6 * k, scaleY=0.97)
    body(a, t + n * b, 0.2, skewX=0, x=0, scaleY=1)


@feet_pat("hop")
def f_hop(a, t, b, n):
    for i in range(n):
        hop(a, t + i * b, 40, b)


@feet_pat("sway")
def f_sway(a, t, b, n):
    for i in range(n):
        body(a, t + i * b, b, rotation=6 if i % 2 == 0 else -6)
    body(a, t + n * b, 0.2, rotation=0)


@feet_pat("kick")
def f_kick(a, t, b, n):
    for i in range(n):
        s = "r" if i % 2 == 0 else "l"
        sg = 1 if a.mod.PIV[a.view][f"leg-{s}"][0] < 200 else -1
        legs_front(a, t + i * b, s, 52, b * 0.4, "power2.out")          # a kick towards the camera: the leg comes up and forward
        legs_front(a, t + i * b + b * 0.45, s, 0, b * 0.5)
        body(a, t + i * b, b * 0.4, rotation=-3 * sg, y=-6)
    body(a, t + n * b, 0.2, rotation=0)


@feet_pat("jack")
def f_jack(a, t, b, n):
    for i in range(n):
        hop(a, t + i * b, 36, b)
        for s in "rl":         # feet apart on one beat, together on the next
            piv = a.mod.PIV[a.view][f"leg-{s}"]
            sg = 1 if piv[0] < 200 else -1
            a.tw(f".vw-{a.view} .p-leg-{s}", {"rotation": sg * (12 if i % 2 == 0 else 0), "svgOrigin": f"{piv[0]} {piv[1]}", "duration": b * 0.5}, t + i * b)
    for s in "rl":
        piv = a.mod.PIV[a.view][f"leg-{s}"]
        a.tw(f".vw-{a.view} .p-leg-{s}", {"rotation": 0, "svgOrigin": f"{piv[0]} {piv[1]}", "duration": 0.2}, t + n * b)


@feet_pat("squat")
def f_squat(a, t, b, n):
    for i in range(n):
        body(a, t + i * b, b / 2, "power2.out", scaleY=0.88, scaleX=1.04)
        body(a, t + i * b + b / 2, b / 2, scaleY=1, scaleX=1)


@feet_pat("heel")
def f_heel(a, t, b, n):
    for i in range(n):
        s = "r" if (i // 2) % 2 == 0 else "l"
        piv = a.mod.PIV[a.view][f"leg-{s}"]
        sg = 1 if piv[0] < 200 else -1          # screen-left leg turns clockwise to step outward
        a.tw(f".vw-{a.view} .p-leg-{s}", {"rotation": (14 if i % 2 == 0 else -6) * sg, "svgOrigin": f"{piv[0]} {piv[1]}", "duration": b * 0.5}, t + i * b)
        hop(a, t + i * b, 12, b)
    for s in "rl":
        piv = a.mod.PIV[a.view][f"leg-{s}"]
        a.tw(f".vw-{a.view} .p-leg-{s}", {"rotation": 0, "svgOrigin": f"{piv[0]} {piv[1]}", "duration": 0.2}, t + n * b)


@feet_pat("shuffle")
def f_shuffle(a, t, b, n):
    x0 = a.x
    for i in range(n):
        k = 1 if (i // 2) % 2 == 0 else -1
        slide(a, t + i * b, a.x + k * 40, b, "sine.inOut")
        legs_front(a, t + i * b, "l" if k > 0 else "r", 18, b / 2)
        legs_front(a, t + i * b + b / 2, "l" if k > 0 else "r", 0, b / 2, "sine.in")
    slide(a, t + n * b, x0, 0.2)


@feet_pat("rock")
def f_rock(a, t, b, n):
    for i in range(n):
        k = 1 if i % 2 == 0 else -1
        body(a, t + i * b, b, rotation=10 * k, y=-8)
        legs_front(a, t + i * b, "r" if k > 0 else "l", 20, b / 2)
        legs_front(a, t + i * b + b / 2, "r" if k > 0 else "l", 0, b / 2, "sine.in")
    body(a, t + n * b, 0.2, rotation=0, y=0)


@feet_pat("tiptoe")
def f_tiptoe(a, t, b, n):
    for i in range(n):
        body(a, t + i * b, b / 2, scaleY=1.05, y=-12)
        body(a, t + i * b + b / 2, b / 2, scaleY=1, y=0)


@arm_pat("pump")
def a_pump(a, t, b, n):
    for i in range(n):
        up = i % 2 == 0
        arms(a, t + i * b, b * 0.4, r=125 if up else 60, l=-125 if up else -60, fr=-10 if up else -80, fl=10 if up else 80, ease="power3.out")


@arm_pat("chop")
def a_chop(a, t, b, n):
    for i in range(n):
        s, o = ("r", "l") if i % 2 == 0 else ("l", "r")
        hands_to(a, t + i * b, b * 0.3, {s: out_pt(a, s, 0.5, -0.3)}, "power2.out")
        hands_to(a, t + i * b + b * 0.3, b * 0.3, {s: mid_pt(a, s, 1.2, 0.55)}, "power3.in")
        hands_to(a, t + i * b, b * 0.5, {o: mid_pt(a, o, 1.8, 0.4)})


@arm_pat("bird")
def a_bird(a, t, b, n):
    for i in range(n * 2):
        k = i % 2 == 0
        arms(a, t + i * b / 2, b / 2, r=110 if k else 70, l=-110 if k else -70, fr=20 if k else -25, fl=-20 if k else 25)


@arm_pat("clap_high_low")
def a_clap_high_low(a, t, b, n):
    hx, hy, hrx, hry = rig4.land(a.mod, a.view)["head"]
    top = hy - hry - 24
    high_ok = all(rig4.can_reach(a.mod, a.view, s, cx(a) + screen(a, s) * hr(a) * 0.3, top) for s in "rl")
    for i in range(n):
        if i % 2 == 0 and high_ok:          # grown-ups clap over the head; the kids' arms can't get past their heads
            far = {s: (cx(a) + screen(a, s) * hr(a) * 1.6, top + 30) for s in "rl"}
            meet = {s: (cx(a) + screen(a, s) * hr(a) * 0.3, top) for s in "rl"}
        else:
            fy = 0.12 if i % 2 == 0 else 0.62
            far = {s: mid_pt(a, s, 3.0, fy) for s in "rl"}
            meet = {s: mid_pt(a, s, 1.0, fy) for s in "rl"}
        hands_to(a, t + i * b, b * 0.55, far)
        hands_to(a, t + i * b + b * 0.55, b * 0.45, meet, "power2.in")


@arm_pat("wave_both")
def a_wave_both(a, t, b, n):
    arms(a, t, b * 0.5, r=105, l=-105, fr=45, fl=-45, ease="back.out(1.6)")
    for i in range(1, n * 2):
        k = i % 2 == 0
        arms(a, t + i * b / 2, b / 2, fr=45 if k else 15, fl=-45 if k else -15)


@arm_pat("scoop")
def a_scoop(a, t, b, n):
    for i in range(n):
        s = "r" if i % 2 == 0 else "l"
        o = "l" if s == "r" else "r"
        hands_to(a, t + i * b, b * 0.5, {s: out_pt(a, s, 0.4, 0.85), o: mid_pt(a, o, 1.6, 0.4)})
        hands_to(a, t + i * b + b * 0.5, b * 0.5, {s: mid_pt(a, s, 1.2, 0.05)}, "power2.out")


@arm_pat("cheer_alt")
def a_cheer_alt(a, t, b, n):
    for i in range(n):
        up, dn = ("r", "l") if i % 2 == 0 else ("l", "r")
        su, sd = (1 if up == "r" else -1), (1 if dn == "r" else -1)
        arms(a, t + i * b, b * 0.4, **{up: 125 * su, f"f{up}": -8 * su, dn: 70 * sd, f"f{dn}": -20 * sd}, ease="back.out(2)")


@arm_pat("hug_self")
def a_hug_self(a, t, b, n):
    hands_to(a, t, b * 0.5, {s: (S(a, "l" if s == "r" else "r")[0], S(a, s)[1] + R(a, s) * 0.32) for s in "rl"})      # hands on the other upper arm, under the chin
    eyes_closed(a, t + b * 0.5)
    eyes_closed(a, t + n * b - 0.1, False)


@arm_pat("lasso")
def a_lasso(a, t, b, n):
    arms(a, t, b * 0.4, r=125, fr=10)
    for i in range(n * 4 - 2):          # the circles stop in time for the arms to come down with the beat
        arms(a, t + b * 0.4 + i * b / 4, b / 4, fr=10 + 40 * math.sin(i * math.pi / 2), r=125 + 8 * math.cos(i * math.pi / 2), ease="none")
    hands_to(a, t, b * 0.4, {"l": _touch_target(a, "l", "hips")[0]})


@feet_pat("stomp")
def f_stomp(a, t, b, n):
    for i in range(n):
        s = "r" if i % 2 == 0 else "l"
        legs_front(a, t + i * b, s, 40, b * 0.4, "power2.out")
        legs_front(a, t + i * b + b * 0.4, s, 0, b * 0.15, "power3.in")
        body(a, t + i * b + b * 0.55, 0.05, scaleY=0.95, scaleX=1.03)
        body(a, t + i * b + b * 0.6, b * 0.35, "back.out(3)", scaleY=1, scaleX=1)


@feet_pat("wiggle")
def f_wiggle(a, t, b, n):
    for i in range(n * 2):
        body(a, t + i * b / 2, b / 2, rotation=6 if i % 2 == 0 else -6, skewX=5 if i % 2 == 0 else -5)
    body(a, t + n * b, 0.2, rotation=0, skewX=0)


@feet_pat("knee_up")
def f_knee_up(a, t, b, n):
    for i in range(n):
        s = "r" if i % 2 == 0 else "l"
        legs_front(a, t + i * b, s, 64, b / 2, "power2.out")
        legs_front(a, t + i * b + b / 2, s, 0, b / 2, "sine.in")
        hop(a, t + i * b, 16, b)


@feet_pat("side_hop")
def f_side_hop(a, t, b, n):
    x0 = a.x
    for i in range(n):
        k = 1 if i % 2 == 0 else -1
        hop(a, t + i * b, 40, b)
        slide(a, t + i * b, x0 + 30 * k, b, "sine.inOut")
    slide(a, t + n * b, x0, 0.2)


@feet_pat("spin")
def f_spin(a, t, b, n):
    for i in range(0, n, 2):
        spin_views(a, t + i * b, b * 2)


@feet_pat("bob_low")
def f_bob_low(a, t, b, n):
    for i in range(n):
        body(a, t + i * b, b / 2, "power2.out", scaleY=0.9, scaleX=1.04, y=0)
        body(a, t + i * b + b / 2, b / 2, scaleY=0.96, scaleX=1.02)
    body(a, t + n * b, 0.2, scaleY=1, scaleX=1)


@feet_pat("lean")
def f_lean(a, t, b, n):
    for i in range(n):
        k = 1 if (i // 2) % 2 == 0 else -1
        body(a, t + i * b, b, rotation=10 * k, x=14 * k)
        legs_front(a, t + i * b, "l" if k > 0 else "r", 24, b / 2)
        legs_front(a, t + i * b + b / 2, "l" if k > 0 else "r", 0, b / 2, "sine.in")
    body(a, t + n * b, 0.2, rotation=0, x=0)


@arm_pat("clap_twice")
def a_clap_twice(a, t, b, n):
    for i in range(n):
        for j in range(2):
            tt = t + i * b + j * b / 2
            hands_to(a, tt, b * 0.3, {s: mid_pt(a, s, 2.8, 0.42) for s in "rl"})
            hands_to(a, tt + b * 0.3, b * 0.2, {s: mid_pt(a, s, 1.0, 0.42) for s in "rl"}, "power2.in")


@arm_pat("point_down_up")
def a_point_down_up(a, t, b, n):
    for i in range(n):
        s = "r" if (i // 2) % 2 == 0 else "l"
        o = "l" if s == "r" else "r"
        fy = -0.8 if i % 2 == 0 else 0.85
        hands_to(a, t + i * b, b * 0.4, {s: out_pt(a, s, 0.4, fy), o: mid_pt(a, o, 1.5, 0.45)}, "power3.out")


@arm_pat("sprinkle")
def a_sprinkle(a, t, b, n):
    for i in range(n):
        s = "r" if i % 2 == 0 else "l"
        hands_to(a, t + i * b, b * 0.4, {s: mid_pt(a, s, 1.2, 0.2)})
        hands_to(a, t + i * b + b * 0.4, b * 0.6, {s: out_pt(a, s, 0.7, 0.25)}, "power2.out")


@arm_pat("tick_tock")
def a_tick_tock(a, t, b, n):
    for i in range(n):
        k = 1 if i % 2 == 0 else -1
        hands_to(a, t + i * b, b * 0.3, {s: (mid_pt(a, s, 0.8, 0.6)[0] + 50 * k, mid_pt(a, s, 0.8, 0.6)[1] - 10) for s in "rl"}, "power3.out")


@arm_pat("shake_hands")
def a_shake_hands(a, t, b, n):
    for i in range(n * 3):
        k = 1 if i % 2 == 0 else -1
        arms(a, t + i * b / 3, b / 3, r=60 + 10 * k, l=-60 + 10 * k, fr=-40 + 20 * k, fl=40 + 20 * k)


@arm_pat("reach_sky")
def a_reach_sky(a, t, b, n):
    for i in range(n):
        s = "r" if i % 2 == 0 else "l"
        o = "l" if s == "r" else "r"
        sg, so = (1 if s == "r" else -1), (1 if o == "r" else -1)
        arms(a, t + i * b, b * 0.6, **{s: 140 * sg, f"f{s}": 0, o: 100 * so, f"f{o}": 30 * so})


@arm_pat("fishing_reel")
def a_fishing_reel(a, t, b, n):
    steps = n * 4
    for i in range(steps):
        ang = i * math.pi / 2
        c = out_pt(a, "r", 0.45, 0.45)          # winding the reel at the hip, the other hand holds the rod out in front
        hands_to(a, t + i * b / 4, b / 4, {"r": (c[0] + 16 * math.cos(ang), c[1] + 16 * math.sin(ang)), "l": out_pt(a, "l", 0.55, 0.25)}, "none")


@arm_pat("bow_arms")
def a_bow_arms(a, t, b, n):
    for i in range(n):
        k = i % 2 == 0
        arms(a, t + i * b, b * 0.5, r=95 if k else 20, l=-20 if k else -95, fr=70 if k else 0, fl=0 if k else -70)


@feet_pat("toe_tap")
def f_toe_tap(a, t, b, n):
    for i in range(n):
        s = "r" if (i // 2) % 2 == 0 else "l"
        legs_front(a, t + i * b, s, 14, b * 0.3, "power2.out")
        legs_front(a, t + i * b + b * 0.3, s, 0, b * 0.3, "power2.in")


@feet_pat("bounce_turn")
def f_bounce_turn(a, t, b, n):
    for i in range(n):
        body(a, t + i * b, b / 2, "power2.out", y=-14)
        body(a, t + i * b + b / 2, b / 2, "power2.in", y=0)
    spin_views(a, t + (n // 2) * b, b * 2)


@feet_pat("cross_step")
def f_cross_step(a, t, b, n):
    for i in range(n):
        s = "r" if i % 2 == 0 else "l"
        sg = -1 if a.mod.PIV[a.view][f"leg-{s}"][0] < 200 else 1
        a.tw(f".vw-{a.view} .p-leg-{s}", {"x": -sg * 38, "duration": b / 2}, t + i * b)          # far enough to cross in front
        a.tw(f".vw-{a.view} .p-leg-{s}", {"x": 0, "duration": b / 2}, t + i * b + b / 2)
        body(a, t + i * b, b, rotation=4 if i % 2 == 0 else -4)
    body(a, t + n * b, 0.2, rotation=0)


@feet_pat("jump_turn")
def f_jump_turn(a, t, b, n):
    for i in range(n):
        hop(a, t + i * b, 50 if i % 4 == 3 else 25, b)
    spin_views(a, t + (n - 2) * b, b * 2)


@feet_pat("sway_dip")
def f_sway_dip(a, t, b, n):
    for i in range(n):
        k = 1 if i % 2 == 0 else -1
        body(a, t + i * b, b / 2, rotation=8 * k, scaleY=0.9)
        body(a, t + i * b + b / 2, b / 2, scaleY=1)
    body(a, t + n * b, 0.2, rotation=0)


def _make(an, fn):
    def step(a, t, beat=0.45, n=8):
        t = front(a, t)
        if a.view != "front":
            t = a.turn("front", 1, t)
        ARMS[an](a, t, beat, n)
        FEET[fn](a, t, beat, n)
        rest_arms(a, t + n * beat, 0.25)
        body(a, t + n * beat, 0.25, y=0, rotation=0, skewX=0, x=0, scaleY=1, scaleX=1)
        a.mouth("wide", t)
        a.mouth("smile", t + 0.6)
        return t + n * beat + 0.25
    return step


for _an in list(ARMS):
    for _fn in list(FEET):
        M.MOVES[f"step:{_an}+{_fn}"] = _make(_an, _fn)


# ================================================================== dog moves (made for Biscuit; work on anyone)
@move("dog_sit")
def dog_sit(a, t, hold=1.2):
    t = front(a, t)
    body(a, t, 0.3, "power2.out", scaleY=0.8, scaleX=1.06)
    a.rot("head", -6, t, 0.3)
    if "tail" in a.mod.PIV.get(a.view, {}):
        a.wag(t + 0.3, t + 0.3 + hold)
    body(a, t + 0.3 + hold, 0.3, "back.out(2)", scaleY=1, scaleX=1)
    a.rot("head", 0, t + 0.3 + hold, 0.3)
    return t + 0.6 + hold


@move("dog_beg")
def dog_beg(a, t, hold=1.2):
    t = front(a, t)
    body(a, t, 0.3, "power2.out", scaleY=0.86)
    hands_to(a, t, 0.3, {s: mid_pt(a, s, 1.4, -0.05) for s in "rl"}, "back.out(1.6)")
    for i in range(int(hold / 0.3)):
        a.rot("head", 10 if i % 2 == 0 else 4, t + 0.3 + i * 0.3, 0.3)
    pupils(a, t, 0, -6)
    a.mouth("open", t + 0.2)
    rest_arms(a, t + 0.3 + hold, 0.3)
    body(a, t + 0.3 + hold, 0.3, scaleY=1)
    a.rot("head", 0, t + 0.3 + hold, 0.3)
    pupils(a, t + 0.3 + hold, 0, 0)
    a.mouth("smile", t + 0.5 + hold)
    return t + 0.6 + hold


@move("dog_play_bow")
def dog_play_bow(a, t, hold=0.9):
    t = front(a, t)
    body(a, t, 0.3, "power2.out", scaleY=0.78, scaleX=1.1, rotation=8)
    hands_to(a, t, 0.3, {s: out_pt(a, s, 0.4, 0.95) for s in "rl"})
    a.rot("head", 12, t, 0.3)
    a.mouth("open", t + 0.2)
    if "tail" in a.mod.PIV.get(a.view, {}):
        a.wag(t + 0.3, t + 0.3 + hold, 0.1, 30)
    body(a, t + 0.3 + hold, 0.3, "back.out(2)", scaleY=1, scaleX=1, rotation=0)
    rest_arms(a, t + 0.3 + hold, 0.3)
    a.rot("head", 0, t + 0.3 + hold, 0.3)
    a.mouth("smile", t + 0.6 + hold)
    return t + 0.6 + hold


@move("dog_chase_tail")
def dog_chase_tail(a, t, turns=3, dur=0.7):
    t = front(a, t)
    if a.view != "front":
        t = a.turn("front", 1, t)
    for i in range(turns):
        spin_views(a, t + i * dur, dur)
        hop(a, t + i * dur, 24, dur)
    a.mouth("wide", t)
    a.mouth("smile", t + turns * dur)
    return t + turns * dur + 0.2


@move("dog_roll_over")
def dog_roll_over(a, t, dur=1.0):
    """lie down on the floor on one side, wriggle with paws in the air, get back up"""
    t = front(a, t)
    body(a, t, 0.2, "power2.out", scaleY=0.9)
    lift = -round(a.w * 0.28)          # lying on its side, the body is this thick: keep it on top of the floor
    a.tw(".flip", {"rotation": 90, "y": lift, "transformOrigin": "50% 99%", "duration": 0.3, "ease": "power2.inOut"}, t + 0.15)
    for i in range(int(dur / 0.2)):
        a.tw(".flip", {"rotation": 82 if i % 2 == 0 else 96, "y": lift, "transformOrigin": "50% 99%", "duration": 0.2, "ease": "sine.inOut"}, t + 0.45 + i * 0.2)
        arms(a, t + 0.45 + i * 0.2, 0.2, r=120 if i % 2 == 0 else 60, l=-60 if i % 2 == 0 else -120)
    a.tw(".flip", {"rotation": 0, "y": 0, "transformOrigin": "50% 99%", "duration": 0.3, "ease": "back.out(1.6)"}, t + 0.45 + dur)
    rest_arms(a, t + 0.45 + dur, 0.3)
    body(a, t + 0.2 + dur, 0.35, "back.out(2)", scaleY=1, scaleX=1)
    a.mouth("wide", t + 0.2)
    a.mouth("smile", t + 0.6 + dur)
    return t + 0.6 + dur


@move("dog_shake_off")
def dog_shake_off(a, t, dur=1.0):
    t = front(a, t)
    eyes_closed(a, t)
    for i in range(int(dur / 0.06)):
        k = 1 if i % 2 == 0 else -1
        body(a, t + i * 0.06, 0.06, rotation=7 * k, x=6 * k)
        a.rot("head", -10 * k, t + i * 0.06, 0.06)
        for ear, sg in (("ear-r", 1), ("ear-l", -1)):
            a.rot(ear, 26 * k * sg, t + i * 0.06, 0.06)
    body(a, t + dur, 0.2, rotation=0, x=0)
    a.rot("head", 0, t + dur, 0.2)
    for ear in ("ear-r", "ear-l"):
        a.rot(ear, 0, t + dur, 0.4, "elastic.out(1, 0.4)")
    eyes_closed(a, t + dur, False)
    return t + dur + 0.3


@move("dog_sniff")
def dog_sniff(a, t, n=6):
    t = front(a, t)
    body(a, t, 0.3, scaleY=0.9, rotation=6)
    pupils(a, t, 0, 8)
    for i in range(n):
        a.rot("head", 14 if i % 2 == 0 else 8, t + 0.3 + i * 0.15, 0.15)
        body(a, t + 0.3 + i * 0.15, 0.15, x=-8 if (i // 2) % 2 else 8)
    a.rot("head", 0, t + 0.3 + n * 0.15, 0.25)
    body(a, t + 0.3 + n * 0.15, 0.25, scaleY=1, rotation=0, x=0)
    pupils(a, t + 0.3 + n * 0.15, 0, 0)
    return t + 0.55 + n * 0.15


@move("dog_howl")
def dog_howl(a, t, dur=1.4):
    t = front(a, t)
    body(a, t, 0.3, scaleY=1.05)
    a.rot("head", -18, t, 0.3)
    eyes_closed(a, t + 0.2)
    a.mouth("o", t + 0.3)
    for i in range(int(dur / 0.4)):
        body(a, t + 0.3 + i * 0.4, 0.4, scaleY=1.07 if i % 2 == 0 else 1.04)
    a.rot("head", 0, t + 0.3 + dur, 0.3)
    body(a, t + 0.3 + dur, 0.3, scaleY=1)
    eyes_closed(a, t + 0.3 + dur, False)
    a.mouth("smile", t + 0.4 + dur)
    return t + 0.6 + dur


@move("dog_pant")
def dog_pant(a, t, dur=1.4):
    t = front(a, t)
    for i in range(int(dur / 0.16)):
        a.mouth("open" if i % 2 == 0 else "wide", t + i * 0.16)
        body(a, t + i * 0.16, 0.08, scaleY=1.02 if i % 2 == 0 else 1)
    if "tail" in a.mod.PIV.get(a.view, {}):
        a.wag(t, t + dur)
    a.mouth("smile", t + dur)
    return t + dur + 0.1


@move("dog_dig")
def dog_dig(a, t, n=8):
    t = front(a, t)
    body(a, t, 0.25, scaleY=0.82, scaleX=1.06, rotation=6)
    for i in range(n):
        s = "r" if i % 2 == 0 else "l"
        hands_to(a, t + 0.25 + i * 0.14, 0.07, {s: out_pt(a, s, 0.2, 0.95)}, "power2.in")
        hands_to(a, t + 0.25 + i * 0.14 + 0.07, 0.07, {s: out_pt(a, s, 0.1, 0.55)})
    rest_arms(a, t + 0.25 + n * 0.14, 0.25)
    body(a, t + 0.25 + n * 0.14, 0.3, scaleY=1, scaleX=1, rotation=0)
    pupils(a, t, 0, 8)
    pupils(a, t + 0.25 + n * 0.14, 0, 0)
    return t + 0.55 + n * 0.14


@move("dog_scratch_ear")
def dog_scratch_ear(a, t, dur=1.2):
    t = front(a, t)
    e = _touch_target(a, "l", "ears")[0]
    keys = [(0, e, 0.2, "power2.out")] + [(0.2 + i * 0.08, (e[0] + (8 if i % 2 == 0 else -8), e[1] + (6 if i % 2 == 0 else 0)), 0.08, "none") for i in range(int(dur / 0.08))]
    from moves4b import reach as _reach
    _reach(a, "l", t, keys, face=True)
    a.rot("head", 10 * screen(a, "l") * -1, t, 0.2)
    eyes_closed(a, t + 0.2)
    a.rot("head", 0, t + 0.2 + dur, 0.25)
    eyes_closed(a, t + 0.2 + dur, False)
    return t + 0.5 + dur


@move("dog_happy_wiggle")
def dog_happy_wiggle(a, t, dur=1.4):
    t = front(a, t)
    for i in range(int(dur / 0.14)):
        body(a, t + i * 0.14, 0.14, rotation=5 if i % 2 == 0 else -5, skewX=6 if i % 2 == 0 else -6)
    if "tail" in a.mod.PIV.get(a.view, {}):
        a.wag(t, t + dur, 0.1, 30)
    a.mouth("open", t)
    body(a, t + dur, 0.2, rotation=0, skewX=0)
    a.mouth("smile", t + dur)
    return t + dur + 0.2


# ================================================================== two or more characters
def _face_each_other(a, b, t):
    if a.x < b.x:
        ta, tb = a.turn("3q", 1, t), b.turn("3q", -1, t)
    else:
        ta, tb = a.turn("3q", -1, t), b.turn("3q", 1, t)
    return max(ta, tb)


@move("pair_high_five")
def pair_high_five(a, t, partner=None):
    b = partner
    t = _face_each_other(a, b, t)
    for p in (a, b):
        side = "l" if p.dir > 0 else "r"
        side = "l"
        g = geo(p, side)
        hands_to(p, t, 0.25, {side: (g["S"][0] + screen(p, side) * rig4.reach(g) * 0.45, g["S"][1] - rig4.reach(g) * 0.75)}, "back.out(1.6)")
        hop(p, t + 0.2, 40, 0.4)
        p.mouth("wide", t + 0.25)
        p.rot(f"arm-{side}", 0, t + 0.8, 0.3)
        p.rot(f"fore-{side}", 0, t + 0.8, 0.3)
        p.mouth("smile", t + 1.0)
    return t + 1.1


@move("pair_hug")
def pair_hug(a, t, partner=None, dur=1.4):
    b = partner
    mid = (a.x + b.x) / 2
    gap = (a.w + b.w) * 0.26
    t = _face_each_other(a, b, t)
    xa, xb = (mid - gap, mid + gap) if a.x < b.x else (mid + gap, mid - gap)
    slide(a, t, xa, 0.4, "power2.out")
    slide(b, t, xb, 0.4, "power2.out")
    for p in (a, b):
        hands_to(p, t + 0.3, 0.3, {s: mid_pt(p, s, 1.0, 0.35) for s in "rl"})
        eyes_closed(p, t + 0.5)
        body(p, t + 0.5, 0.3, rotation=4 * p.dir)
        body(p, t + 0.5 + dur, 0.3, rotation=0)
        eyes_closed(p, t + 0.5 + dur, False)
        rest_arms(p, t + 0.5 + dur, 0.3)
    return t + 0.9 + dur


@move("pair_dance")
def pair_dance(a, t, partner=None, n=8, beat=0.45):
    """mirror dance: the two do the same step, one mirrored"""
    b = partner
    for p in (a, b):
        if p.view != "front":
            t = max(t, p.turn("front", 1, t))
    for i in range(n):
        k = 1 if i % 2 == 0 else -1
        for p, m in ((a, 1), (b, -1)):
            body(p, t + i * beat, beat, rotation=5 * k * m, x=10 * k * m)
            arms(p, t + i * beat, beat, r=120 if k * m > 0 else 30, l=-30 if k * m > 0 else -120, fr=20, fl=-20)
    for p in (a, b):
        body(p, t + n * beat, 0.25, rotation=0, x=0)
        rest_arms(p, t + n * beat, 0.25)
    return t + n * beat + 0.25


@move("ring_around")
def ring_around(a, t, others=(), n=8, beat=0.4):
    """everyone holds hands in a row and sways, then all fall down (squash) and pop up"""
    group = [a] + list(others)
    for p in group:
        if p.view != "front":
            t = max(t, p.turn("front", 1, t))
    for p in group:
        hands_to(p, t, 0.3, {s: out_pt(p, s, 0.95, 0.35) for s in "rl"})
        for i in range(n):
            k = 1 if i % 2 == 0 else -1
            body(p, t + 0.3 + i * beat, beat, rotation=6 * k)
            legs_front(p, t + 0.3 + i * beat, "r" if k > 0 else "l", 18, beat / 2)
            legs_front(p, t + 0.3 + i * beat + beat / 2, "r" if k > 0 else "l", 0, beat / 2, "sine.in")
        tf = t + 0.3 + n * beat
        body(p, tf, 0.3, "power2.in", rotation=0, scaleY=0.6, scaleX=1.15)
        p.mouth("wide", tf)
        body(p, tf + 0.9, 0.35, "back.out(2)", scaleY=1, scaleX=1)
        rest_arms(p, tf, 0.25)
        p.mouth("smile", tf + 1.2)
    return t + 0.3 + n * beat + 1.3


@move("pair_wave")
def pair_wave(a, t, partner=None):
    b = partner
    t = _face_each_other(a, b, t)
    for p in (a, b):
        p.wave(t, 1.4, "l")
        p.talk(t + 0.1, t + 1.0)
    return t + 1.4


@move("pair_chase")
def pair_chase(a, t, partner=None, dx=700):
    """a runs off, partner runs after"""
    b = partner
    ea = a.run(t, a.x + dx)
    eb = b.run(t + 0.4, b.x + dx)
    a.mouth("wide", t)
    b.mouth("wide", t + 0.4)
    return max(ea, eb)
