"""Move library batch 6: more instruments, nursery-rhyme scenes, pretend play, garden and kitchen, more group moves.
Registers into moves4.MOVES.
"""
import math
import rig4
import moves4 as M
from moves4 import move, arms, rest_arms, body, front, geo, cx, screen, hr, hands_to, hop, slide, eyes_closed, brows, pupils, legs_front, spin_views, _touch_target
from moves4b import reach, land, wiggle_keys, shake, chest
from moves4c import S, R, out_pt, mid_pt, both
from moves4d import ends

ALL = ("front", "3q", "side", "back")


def bop(a, t, n, step, amp=6):
    for i in range(n):
        body(a, t + i * step, step / 2, y=-amp)
        body(a, t + i * step + step / 2, step / 2, y=0)


# ================================================================== instruments
@move("violin")
def violin(a, t, n=6, step=0.35):
    t = front(a, t)
    c = _touch_target(a, "l", "cheeks")[0]
    reach(a, "l", t, [(0, (c[0] + screen(a, "l") * 60, c[1] + 50), 0.25, "power2.out")], hold=n * step, face=True)
    bow0 = mid_pt(a, "r", 0.5, 0.15)
    bow1 = out_pt(a, "r", 0.6, 0.15)
    hands_to(a, t, 0.25, {"r": bow0})
    for i in range(n):
        hands_to(a, t + 0.25 + i * step, step, {"r": bow1 if i % 2 == 0 else bow0})
    a.rot("head", 10 * screen(a, "l"), t, 0.3)
    eyes_closed(a, t + 0.3)
    eyes_closed(a, t + 0.25 + n * step, False)
    return ends(a, t + 0.5 + n * step)


@move("xylophone")
def xylophone(a, t, n=8, step=0.22):
    t = front(a, t)
    for i in range(n):
        s = "r" if i % 2 == 0 else "l"
        x = cx(a) + (i - n / 2) * hr(a) * 0.5
        y = S(a, s)[1] + R(a, s) * 0.6
        hands_to(a, t + i * step, step / 2, {s: (x, y - 18)})
        hands_to(a, t + i * step + step / 2, step / 2, {s: (x, y)}, "power2.in")
    pupils(a, t, 0, 7)
    bop(a, t, n // 2, step * 2)
    return ends(a, t + n * step + 0.1)


@move("tambourine")
def tambourine(a, t, n=6):
    t = front(a, t)
    p = out_pt(a, "l", 0.5, -0.4)
    hands_to(a, t, 0.2, {"l": p})
    shake(a, t + 0.2, n * 0.3, 3, 0.06)
    for i in range(n):
        if i % 2 == 1:
            hands_to(a, t + 0.2 + i * 0.3, 0.1, {"r": (p[0] - screen(a, "l") * 20, p[1] + 10)}, "power3.in")
            hands_to(a, t + 0.3 + i * 0.3, 0.2, {"r": mid_pt(a, "r", 1.5, 0.3)})
    a.mouth("wide", t)
    return ends(a, t + 0.3 + n * 0.3)


@move("flute")
def flute(a, t, dur=1.8):
    t = front(a, t)
    m = land(a)["mouth"]
    for s, off in (("l", 1.6), ("r", 3.0)):
        reach(a, s, t, [(0, (m[0] + screen(a, "l") * hr(a) * off, m[1] + 6 + (0 if s == "l" else 6)), 0.25, "power2.out")]
              + wiggle_keys((m[0] + screen(a, "l") * hr(a) * off, m[1] + 6), (m[0] + screen(a, "l") * hr(a) * off, m[1] + 12), int(dur / 0.2), 0.2, t0=0.25), face=True)
    a.mouth("o", t + 0.2)
    a.rot("head", -6 * screen(a, "l"), t, 0.3)
    eyes_closed(a, t + 0.3)
    eyes_closed(a, t + 0.25 + dur, False)
    return ends(a, t + 0.55 + dur)


@move("big_drum")
def big_drum(a, t, n=4):
    t = front(a, t)
    for i in range(n):
        tt = t + i * 0.5
        arms(a, tt, 0.25, r=110, l=-110, fr=20, fl=-20, ease="power2.out")
        both(a, tt + 0.25, 0.12, lambda s: mid_pt(a, s, 1.8, 0.5), "power3.in")
        body(a, tt + 0.37, 0.06, scaleY=0.95)
        body(a, tt + 0.43, 0.07, scaleY=1)
        a.mouth("wide", tt + 0.37)
    return ends(a, t + n * 0.5)


@move("triangle_ding")
def triangle_ding(a, t, n=3):
    t = front(a, t)
    p = out_pt(a, "l", 0.4, -0.3)
    hands_to(a, t, 0.2, {"l": p})
    for i in range(n):
        hands_to(a, t + 0.3 + i * 0.6, 0.1, {"r": (p[0] - screen(a, "l") * 8, p[1] + 30)}, "power3.in")
        hands_to(a, t + 0.4 + i * 0.6, 0.3, {"r": mid_pt(a, "r", 1.0, 0.2)})
        eyes_closed(a, t + 0.4 + i * 0.6)
        eyes_closed(a, t + 0.6 + i * 0.6, False)
    return ends(a, t + 0.4 + n * 0.6)


@move("harp")
def harp(a, t, dur=1.8):
    t = front(a, t)
    for s in "rl":
        p0, p1 = out_pt(a, s, 0.4, -0.2), out_pt(a, s, 0.4, 0.4)
        reach(a, s, t, [(0, p0, 0.25, "power2.out")] + wiggle_keys(p0, p1, int(dur / 0.3), 0.3, t0=0.25 + (0.15 if s == "l" else 0)))
    eyes_closed(a, t + 0.3)
    for i in range(int(dur / 0.6)):
        body(a, t + 0.25 + i * 0.6, 0.6, rotation=3 if i % 2 == 0 else -3)
    eyes_closed(a, t + 0.25 + dur, False)
    return ends(a, t + 0.6 + dur)


@move("cymbals")
def cymbals(a, t, n=2):
    t = front(a, t)
    for i in range(n):
        tt = t + i * 0.8
        both(a, tt, 0.3, lambda s: out_pt(a, s, 0.8, 0.0))
        both(a, tt + 0.35, 0.1, lambda s: mid_pt(a, s, 1.0, 0.2), "power3.in")
        hop(a, tt + 0.4, 40, 0.4)
        eyes_closed(a, tt + 0.45)
        eyes_closed(a, tt + 0.7, False)
        a.mouth("wide", tt + 0.45)
    return ends(a, t + n * 0.8 + 0.1)


@move("trombone")
def trombone(a, t, n=3):
    t = front(a, t)
    m = land(a)["mouth"]
    reach(a, "r", t, [(0, (m[0] + screen(a, "r") * 10, m[1] + 14), 0.25, "power2.out")], hold=n * 0.6, face=True)
    for i in range(n):
        hands_to(a, t + 0.25 + i * 0.6, 0.3, {"l": out_pt(a, "l", 0.9, 0.1)})
        hands_to(a, t + 0.55 + i * 0.6, 0.3, {"l": mid_pt(a, "l", 1.6, 0.25)})
    a.mouth("o", t + 0.2)
    return ends(a, t + 0.5 + n * 0.6)


@move("air_guitar")
def air_guitar(a, t):
    t2 = M.MOVES["guitar"](a, t, 10, 0.18)
    return M.MOVES["fist_pump"](a, t2, 2)


# ================================================================== nursery-rhyme scenes
@move("humpty_fall")
def humpty_fall(a, t):
    """sat on a wall ... had a great fall"""
    t = front(a, t)
    body(a, t, 0.3, scaleY=0.86)
    for i in range(3):
        body(a, t + 0.3 + i * 0.3, 0.3, rotation=5 if i % 2 == 0 else -5)
    body(a, t + 1.2, 0.45, "power2.in", rotation=88, y=-round(land(a)["head"][2] * 1.02), scaleY=0.95)
    arms(a, t + 1.2, 0.3, r=110, l=-110, fr=40, fl=-40, ease="back.out(2)")
    a.mouth("o", t + 1.2)
    body(a, t + 2.0, 0.4, "back.out(1.6)", rotation=0, y=0, scaleY=1)
    return ends(a, t + 2.4)


@move("jack_jump_candle")
def jack_jump_candle(a, t):
    t = front(a, t)
    body(a, t, 0.2, scaleY=0.86)
    body(a, t + 0.2, 0.3, "power2.out", y=-150, x=60, scaleY=1.05)
    legs_front(a, t + 0.2, "r", 50, 0.2)
    legs_front(a, t + 0.3, "l", 30, 0.2)
    arms(a, t + 0.2, 0.2, r=90, l=-120, fr=0, fl=0)
    body(a, t + 0.5, 0.3, "power2.in", y=0, x=0, scaleY=1)
    legs_front(a, t + 0.5, "r", 0, 0.2)
    legs_front(a, t + 0.5, "l", 0, 0.2)
    a.mouth("wide", t + 0.2)
    return ends(a, t + 1.0)


@move("hickory_clock")
def hickory_clock(a, t, n=4):
    """tick tock: both arms swing together like a pendulum"""
    t = front(a, t)
    both(a, t, 0.25, lambda s: mid_pt(a, s, 0.8, 0.6))
    for i in range(n):
        k = 1 if i % 2 == 0 else -1
        both(a, t + 0.25 + i * 0.5, 0.5, lambda s, k=k: (mid_pt(a, s, 0.8, 0.6)[0] + 50 * k, mid_pt(a, s, 0.8, 0.6)[1] - 10))
        a.rot("head", 6 * k, t + 0.25 + i * 0.5, 0.5)
        a.mouth("o" if i % 2 == 0 else "smile", t + 0.25 + i * 0.5)
    return ends(a, t + 0.25 + n * 0.5)


@move("mouse_up_clock")
def mouse_up_clock(a, t):
    return M.MOVES["spider_climb"](a, t, 5, 0.35)


@move("baa_three_bags")
def baa_three_bags(a, t):
    return M.MOVES["count_up"](a, t, 3)


@move("little_star_wish")
def little_star_wish(a, t):
    t = front(a, t)
    both(a, t, 0.3, lambda s: mid_pt(a, s, 0.6, 0.15))
    eyes_closed(a, t + 0.3)
    a.rot("head", -6, t + 0.3, 0.4)
    eyes_closed(a, t + 1.6, False)
    t2 = M.MOVES["twinkle"](a, t + 1.6, 1.0)
    return t2


@move("london_bridge")
def london_bridge(a, t, hold=1.2):
    """arms up making the bridge"""
    t = front(a, t)
    hx, hy, hrx, hry = land(a)["head"]
    for s in "rl":
        reach(a, s, t, [(0, out_pt(a, s, 0.6, -0.65), 0.3, "power2.out")], hold=hold)
    body(a, t, 0.3, scaleY=1.03)
    body(a, t + 0.3 + hold, 0.4, "power2.in", scaleY=0.86)
    a.mouth("wide", t + 0.3 + hold)
    return ends(a, t + 0.9 + hold)


@move("pop_weasel")
def pop_weasel(a, t):
    t = front(a, t)
    body(a, t, 0.6, "power1.in", scaleY=0.8, scaleX=1.06)
    both(a, t, 0.6, lambda s: mid_pt(a, s, 1.0, 0.6))
    body(a, t + 0.7, 0.18, "back.out(3)", scaleY=1.08, scaleX=0.96, y=-80)
    arms(a, t + 0.7, 0.18, r=140, l=-140, fr=14, fl=-14, ease="back.out(3)")
    a.mouth("wide", t + 0.7)
    body(a, t + 0.9, 0.3, "power2.in", y=0, scaleY=1, scaleX=1)
    return ends(a, t + 1.4)


@move("hokey_turn")
def hokey_turn(a, t):
    t2 = M.MOVES["turn_around"](a, t, 1.0)
    return M.MOVES["clap"](a, t2, 3, 0.4)


@move("do_the_twist")
def do_the_twist(a, t):
    return M.MOVES["twist"](a, t, 6, 0.32)


@move("five_monkeys_bed")
def five_monkeys_bed(a, t, n=4):
    """jumping on the bed ... one fell off and bumped his head"""
    t = front(a, t)
    for i in range(n):
        a.jump(t + i * 0.9, 110)
    tt = t + n * 0.9
    body(a, tt, 0.3, "power2.in", rotation=30, y=20)
    a.mouth("o", tt)
    M.MOVES["touch_head"](a, tt + 0.3, hold=0.6)
    body(a, tt + 1.1, 0.3, rotation=0, y=0)
    return ends(a, tt + 1.4)


@move("teddy_turn_around")
def teddy_turn_around(a, t):
    t2 = M.MOVES["turn_around"](a, t, 0.9)
    t3 = M.MOVES["touch_ground"](a, t2, 0.5)
    return M.MOVES["hands_up_high"](a, t3, 0.6)


@move("ring_a_rosy_fall")
def ring_a_rosy_fall(a, t):
    t = front(a, t)
    for i in range(4):
        body(a, t + i * 0.4, 0.4, rotation=6 if i % 2 == 0 else -6)
    body(a, t + 1.6, 0.05, rotation=0)
    a.fold(a.fold_limit(), t + 1.65, 0.35, "power2.in")
    a.mouth("wide", t + 1.6)
    arms(a, t + 1.65, 0.3, r=60, l=-60, fr=30, fl=-30)
    eyes_closed(a, t + 2.0)
    eyes_closed(a, t + 2.4, False)
    body(a, t + 2.5, 0.35, "back.out(2)", scaleY=1, scaleX=1)
    return ends(a, t + 2.9)


# ================================================================== pretend play
@move("superhero_fly")
def superhero_fly(a, t, dx=500):
    d = 1 if dx > 0 else -1
    t = a.turn("3q", d, t) if (a.view != "3q" or a.dir != d) else t
    hands_to(a, t, 0.2, {"l": out_pt(a, "l", 0.6, -0.8)}, "power3.out")
    body(a, t, 0.3, "power2.out", y=-120, rotation=8 * d)
    slide(a, t + 0.2, a.x + dx, 1.2, "sine.inOut")
    body(a, t + 1.4, 0.3, "power2.in", y=0, rotation=0)
    a.mouth("wide", t)
    return front(a, ends(a, t + 1.8))


@move("superhero_pose")
def superhero_pose(a, t, hold=1.0):
    return M.MOVES["brave"](a, t)


@move("robot_walk")
def robot_walk(a, t, dx=300):
    t = front(a, t)
    arms(a, t, 0.1, r=12, l=-12, fr=78, fl=-78, ease="power4.out")
    n = 6
    for i in range(n):
        s = "r" if i % 2 == 0 else "l"
        arms(a, t + 0.1 + i * 0.35, 0.08, **({"fr": 110, "fl": -60} if s == "r" else {"fr": 60, "fl": -110}), ease="power4.out")
        legs_front(a, t + 0.1 + i * 0.35, s, 30, 0.08, "power4.out")
        legs_front(a, t + 0.27 + i * 0.35, s, 0, 0.08, "power4.in")
        a.rot("head", 5 if i % 2 == 0 else -5, t + 0.1 + i * 0.35, 0.08, "power4.out")
    slide(a, t + 0.1, a.x + dx, n * 0.35, "steps(6)")
    a.mouth("o", t)
    return ends(a, t + 0.2 + n * 0.35)


@move("pirate_look")
def pirate_look(a, t):
    t2 = M.MOVES["look_far"](a, t, 1.4)
    a.mouth("wide", t2 - 0.3)
    return t2


@move("astronaut_float")
def astronaut_float(a, t, dur=2.4):
    t = front(a, t)
    arms(a, t, 0.6, r=70, l=-70, fr=30, fl=-30, ease="sine.inOut")
    for i in range(int(dur / 1.2)):
        body(a, t + i * 1.2, 1.2, "sine.inOut", y=-60 if i % 2 == 0 else -20, rotation=8 if i % 2 == 0 else -8)
    a.mouth("o", t)
    return ends(a, t + dur, 0.6)


@move("princess_wave")
def princess_wave(a, t, n=4):
    t = front(a, t)
    p = out_pt(a, "l", 0.35, -0.2)
    reach(a, "l", t, [(0, p, 0.3, "power2.out")] + wiggle_keys(p, (p[0] + screen(a, "l") * 12, p[1] - 6), n * 2, 0.22, t0=0.3))
    body(a, t, 0.3, scaleY=1.03)
    a.rot("head", -5 * screen(a, "l"), t, 0.3)
    return ends(a, t + 0.6 + n * 0.44)


@move("knight_sword")
def knight_sword(a, t):
    t = front(a, t)
    hi = out_pt(a, "r", 0.5, -0.6)
    lo = mid_pt(a, "r", -0.5, 0.45)
    reach(a, "r", t, [(0, hi, 0.25, "power2.out"), (0.45, lo, 0.15, "power3.in"), (0.9, hi, 0.2, "power2.out")], hold=0.4)
    brows(a, t, 8)
    a.mouth("wide", t + 0.45)
    body(a, t + 0.45, 0.15, rotation=-8 * screen(a, "r"))
    body(a, t + 0.9, 0.2, rotation=0)
    return ends(a, t + 1.7)


@move("chef_toss")
def chef_toss(a, t):
    t = front(a, t)
    p = mid_pt(a, "r", 1.6, 0.35)
    reach(a, "r", t, [(0, p, 0.25, "power2.out"), (0.4, (p[0], p[1] - 40), 0.12, "power3.out"), (0.52, p, 0.2, "power2.in")], hold=0.6)
    pupils(a, t + 0.5, 0, -8)
    pupils(a, t + 1.0, 0, 6)
    a.mouth("o", t + 0.5)
    a.mouth("wide", t + 1.1)
    return ends(a, t + 1.4)


@move("detective_magnify")
def detective_magnify(a, t, dur=1.6):
    t = front(a, t)
    e = _touch_target(a, "r", "eyes")[0]
    reach(a, "r", t, [(0, (e[0] + screen(a, "r") * 30, e[1] + 10), 0.25, "power2.out")], hold=dur, face=True)
    body(a, t, 0.3, rotation=6, scaleY=0.95)
    for i in range(int(dur / 0.4)):
        pupils(a, t + 0.25 + i * 0.4, 6 if i % 2 == 0 else -6, 4, 0.3)
    return ends(a, t + 0.5 + dur)


@move("photographer")
def photographer(a, t):
    t = front(a, t)
    e = land(a)["eyes"]
    for s in "rl":
        reach(a, s, t, [(0, (cx(a) + screen(a, s) * hr(a) * 1.6, e + 20), 0.25, "power2.out")], hold=1.0, face=True)
    eyes_closed(a, t + 0.6)
    eyes_closed(a, t + 0.75, False)
    a.mouth("wide", t + 0.8)
    return ends(a, t + 1.5)


@move("doctor_check")
def doctor_check(a, t):
    return M.MOVES["doctor_listen"](a, t, 1.0)


@move("bus_driver")
def bus_driver(a, t):
    t2 = M.MOVES["drive_car"](a, t, 1.6)
    return M.MOVES["horn_beep"](a, t2, 2)


@move("train_conductor")
def train_conductor(a, t):
    t2 = M.MOVES["toot_toot"](a, t, 2)
    return front(a, M.MOVES["choo_choo"](a, t2, dx=300, dur=1.4))


# ================================================================== garden / kitchen
@move("plant_seed")
def plant_seed(a, t):
    t = front(a, t)
    body(a, t, 0.35, "power2.out", scaleY=0.8, scaleX=1.06)
    hands_to(a, t, 0.35, {"r": out_pt(a, "r", 0.35, 0.95)})
    hands_to(a, t + 0.6, 0.2, {"r": out_pt(a, "r", 0.3, 0.98)}, "power2.in")
    pupils(a, t, 0, 8)
    body(a, t + 1.0, 0.35, scaleY=1, scaleX=1)
    return ends(a, t + 1.35)


@move("pick_apple")
def pick_apple(a, t):
    t = front(a, t)
    p = out_pt(a, "l", 0.4, -0.75)
    reach(a, "l", t, [(0, p, 0.35, "power2.out"), (0.6, (p[0], p[1] + 20), 0.1, "power3.in"), (0.8, mid_pt(a, "l", 1.5, 0.3), 0.35, "power2.out")], hold=0.3)
    body(a, t, 0.35, scaleY=1.06)
    pupils(a, t, 4 * screen(a, "l"), -8)
    body(a, t + 0.7, 0.3, scaleY=1)
    a.mouth("wide", t + 1.0)
    return ends(a, t + 1.5)


@move("smell_flower")
def smell_flower(a, t):
    t = front(a, t)
    nz = land(a)["nose"]
    reach(a, "r", t, [(0, (nz[0] + screen(a, "r") * 20, nz[1] + 10), 0.3, "power2.out")], hold=0.9, face=True)
    eyes_closed(a, t + 0.35)
    body(a, t + 0.35, 0.5, scaleY=1.04)
    a.rot("head", -6, t + 0.35, 0.5)
    a.mouth("o", t + 0.35)
    eyes_closed(a, t + 1.2, False)
    a.mouth("wide", t + 1.2)
    return ends(a, t + 1.5)


@move("rake_leaves")
def rake_leaves(a, t, n=4):
    t = front(a, t)
    for i in range(n):
        tt = t + i * 0.55
        both(a, tt, 0.25, lambda s: (out_pt(a, "l", 0.7, 0.4)[0] + (0 if s == "l" else -screen(a, "l") * hr(a) * 2), out_pt(a, "l", 0.7, 0.4)[1] - (0 if s == "l" else 30)))
        both(a, tt + 0.25, 0.3, lambda s: (mid_pt(a, "l", 0.5, 0.6)[0] + (0 if s == "l" else -screen(a, "l") * hr(a) * 2), mid_pt(a, "l", 0.5, 0.6)[1] - (0 if s == "l" else 30)))
        body(a, tt, 0.25, rotation=-3)
        body(a, tt + 0.25, 0.3, rotation=2)
    return ends(a, t + n * 0.55)


@move("roll_dough")
def roll_dough(a, t, n=4):
    t = front(a, t)
    for i in range(n):
        f = 0.35 if i % 2 == 0 else 0.6
        both(a, t + i * 0.4, 0.4, lambda s, f=f: mid_pt(a, s, 2.0, f))
        body(a, t + i * 0.4, 0.4, scaleY=0.97 if i % 2 == 0 else 1)
    pupils(a, t, 0, 8)
    return ends(a, t + n * 0.4)


@move("crack_egg")
def crack_egg(a, t):
    t = front(a, t)
    p = mid_pt(a, "r", 0.0, 0.35)
    both(a, t, 0.25, lambda s: (p[0] + screen(a, s) * hr(a) * 0.6, p[1]))
    both(a, t + 0.35, 0.1, lambda s: (p[0] + screen(a, s) * hr(a) * 0.6, p[1] + 20), "power3.in")
    both(a, t + 0.55, 0.25, lambda s: (p[0] + screen(a, s) * hr(a) * 2.4, p[1] + 10))
    a.mouth("o", t + 0.45)
    a.mouth("wide", t + 0.8)
    pupils(a, t, 0, 8)
    return ends(a, t + 1.2)


@move("wipe_table")
def wipe_table(a, t, n=4):
    t = front(a, t)
    c = mid_pt(a, "r", 1.6, 0.6)
    keys = [(0, c, 0.2, "power2.out")]
    for i in range(n * 4):
        ang = i * math.pi / 2
        keys.append((0.2 + i * 0.12, (c[0] + 36 * math.cos(ang), c[1] + 14 * math.sin(ang)), 0.12, "none"))
    reach(a, "r", t, keys)
    pupils(a, t, 0, 8)
    return ends(a, t + 0.4 + n * 0.48)


@move("carry_tray")
def carry_tray(a, t, dx=300):
    return M.MOVES["carry_box"](a, t, dx)


@move("taste_yummy")
def taste_yummy(a, t):
    t2 = M.MOVES["chef_taste"](a, t)
    return M.MOVES["hungry"](a, t2, 1)


# ================================================================== whole-group helpers (play on one actor; call per actor)
@move("line_dance_step")
def line_dance_step(a, t):
    return M.MOVES["step:clap+step_touch"](a, t, 0.45, 8)


@move("conga_step")
def conga_step(a, t, dx=300):
    d = 1 if dx > 0 else -1
    t = a.turn("3q", d, t) if (a.view != "3q" or a.dir != d) else t
    both(a, t, 0.25, lambda s: out_pt(a, s, 0.6, 0.3))
    for i in range(6):
        tt = t + 0.25 + i * 0.35
        body(a, tt, 0.35, x=10 if i % 2 == 0 else -10, rotation=4 if i % 2 == 0 else -4)
        if i % 3 == 2:
            legs_front(a, tt, "r", 40, 0.15)
            legs_front(a, tt + 0.2, "r", 0, 0.15)
    slide(a, t + 0.25, a.x + dx, 2.1, "none")
    return ends(a, t + 2.4)


@move("wave_in_line")
def wave_in_line(a, t, delay=0.0):
    """a stadium wave: arms up then down, call with an increasing delay per actor"""
    t = front(a, t) + delay
    arms(a, t, 0.25, r=125, l=-125, fr=0, fl=0, ease="power2.out")
    body(a, t, 0.25, y=-30)
    a.mouth("wide", t)
    body(a, t + 0.35, 0.25, y=0)
    return ends(a, t + 0.4)


@move("bow_together")
def bow_together(a, t):
    return M.MOVES["bow"](a, t, 0.9)


@move("group_cheer")
def group_cheer(a, t):
    return M.MOVES["jump_for_joy"](a, t, 2)
