"""Move library batch 7: seasons and holidays, weather 2, body-part songs 2, yoga for kids, more sports,
shapes and letters with the body, emotions 3. Registers into moves4.MOVES.
"""
import math
import rig4
import moves4 as M
from moves4 import move, arms, rest_arms, body, front, geo, cx, screen, hr, hands_to, hop, slide, eyes_closed, brows, pupils, legs_front, spin_views, _touch_target
from moves4b import reach, land, wiggle_keys, shake, chest
from moves4c import S, R, out_pt, mid_pt, both, overhead
from moves4d import ends

ALL = ("front", "3q", "side", "back")


def hold_pose(a, t, dur, r=None, l=None, fr=None, fl=None, **bodyprops):
    t = front(a, t)
    arms(a, t, 0.35, r=r, l=l, fr=fr, fl=fl, ease="back.out(1.4)")
    if bodyprops:
        body(a, t, 0.35, **bodyprops)
    eyes_closed(a, t + 0.4)
    eyes_closed(a, t + 0.35 + dur, False)
    return ends(a, t + 0.35 + dur, 0.35)


# ================================================================== yoga for kids
@move("yoga_tree")
def yoga_tree(a, t, dur=1.6):
    t = front(a, t)
    legs_front(a, t, "l", 70, 0.4)
    a.tw(f".vw-{a.view} .p-leg-l", {"x": 20 * (1 if screen(a, "l") < 0 else -1), "duration": 0.4}, t)
    overhead(a, t, 0.4, dur, 0.4, 1.0)
    for i in range(int(dur / 0.8)):
        body(a, t + 0.4 + i * 0.8, 0.8, rotation=2 if i % 2 == 0 else -2)
    eyes_closed(a, t + 0.5)
    legs_front(a, t + 0.4 + dur, "l", 0, 0.3)
    a.tw(f".vw-{a.view} .p-leg-l", {"x": 0, "duration": 0.3}, t + 0.4 + dur)
    eyes_closed(a, t + 0.4 + dur, False)
    return ends(a, t + 0.4 + dur, 0.3)


@move("yoga_star")
def yoga_star(a, t, dur=1.4):
    t = front(a, t)
    for s in "rl":
        piv = a.mod.PIV[a.view][f"leg-{s}"]
        sg = 1 if piv[0] < 200 else -1          # screen-left leg turns clockwise to step outward
        a.tw(f".vw-{a.view} .p-leg-{s}", {"rotation": sg * 12, "svgOrigin": f"{piv[0]} {piv[1]}", "duration": 0.4}, t)
        a.tw(f".vw-{a.view} .p-leg-{s}", {"rotation": 0, "svgOrigin": f"{piv[0]} {piv[1]}", "duration": 0.35}, t + 0.4 + dur)
    return hold_pose(a, t, dur, r=110, l=-110, fr=0, fl=0, scaleY=0.97)


@move("yoga_mountain")
def yoga_mountain(a, t, dur=1.4):
    t = front(a, t)
    overhead(a, t, 0.4, dur, 0.4, 1.0)
    body(a, t, 0.4, scaleY=1.05)
    eyes_closed(a, t + 0.4)
    eyes_closed(a, t + 0.4 + dur, False)
    return ends(a, t + 0.65 + dur)


@move("yoga_airplane")
def yoga_airplane(a, t, dur=1.4):
    t = front(a, t)
    legs_front(a, t, "r", 40, 0.4)
    return hold_pose(a, t, dur, r=90, l=-90, fr=0, fl=0, rotation=12) + 0.0


@move("yoga_frog")
def yoga_frog(a, t, dur=1.4):
    t = front(a, t)
    dep = a.fold_limit()
    a.fold(dep, t, 0.4, "power2.out")
    for s in "rl":       # knees out
        piv = a.mod.PIV[a.view][f"leg-{s}"]
        sg = 1 if piv[0] < 200 else -1
        a.tw(f".vw-{a.view} .p-leg-{s}", {"rotation": sg * 10, "svgOrigin": f"{piv[0]} {piv[1]}", "duration": 0.4}, t)
        a.tw(f".vw-{a.view} .p-leg-{s}", {"rotation": 0, "svgOrigin": f"{piv[0]} {piv[1]}", "duration": 0.35}, t + 0.4 + dur)
        reach(a, s, t, [(0, (cx(a) + screen(a, s) * hr(a) * 0.35, land(a)["toe"] - 16 - dep), 0.4, "power2.out")], hold=dur)
    eyes_closed(a, t + 0.5)
    eyes_closed(a, t + 0.4 + dur, False)
    body(a, t + 0.4 + dur, 0.35, scaleY=1)
    return ends(a, t + 0.4 + dur, 0.35)


@move("yoga_butterfly")
def yoga_butterfly(a, t, n=6):
    t = front(a, t)
    body(a, t, 0.4, scaleY=0.72, scaleX=1.1)
    both(a, t, 0.4, lambda s: mid_pt(a, s, 0.8, 0.75))
    for i in range(n):
        for s in "rl":
            sg = -1 if a.mod.PIV[a.view][f"leg-{s}"][0] < 200 else 1
            piv = a.mod.PIV[a.view][f"leg-{s}"]
            a.tw(f".vw-{a.view} .p-leg-{s}", {"rotation": sg * (16 if i % 2 == 0 else 4), "svgOrigin": f"{piv[0]} {piv[1]}", "duration": 0.25}, t + 0.4 + i * 0.25)
    for s in "rl":
        piv = a.mod.PIV[a.view][f"leg-{s}"]
        a.tw(f".vw-{a.view} .p-leg-{s}", {"rotation": 0, "svgOrigin": f"{piv[0]} {piv[1]}", "duration": 0.25}, t + 0.4 + n * 0.25)
    return ends(a, t + 0.4 + n * 0.25, 0.35)


@move("yoga_cat_cow")
def yoga_cat_cow(a, t, n=2):
    t = front(a, t)
    dep = a.fold_limit()
    a.fold(dep, t, 0.4, "power2.out")
    for s in "rl":
        reach(a, s, t, [(0, (cx(a) + screen(a, s) * hr(a) * 1.2, land(a)["toe"] - 14 - dep), 0.4, "power2.out")], hold=n * 1.2)
    for i in range(n * 2):
        up = i % 2 == 0          # cow: head up, eyes up / cat: chin tucked, eyes down
        a.tw(M.part_sel(a, "head"), {"y": -4 if up else 10, "duration": 0.6, "ease": "sine.inOut"}, t + 0.4 + i * 0.6)
        pupils(a, t + 0.4 + i * 0.6, 0, -8 if up else 8, 0.4)
        a.fold(dep * (0.9 if up else 1.0), t + 0.4 + i * 0.6, 0.6)
    a.tw(M.part_sel(a, "head"), {"y": 0, "duration": 0.4}, t + 0.4 + n * 1.2)
    body(a, t + 0.4 + n * 1.2, 0.4, scaleY=1)
    return ends(a, t + 0.4 + n * 1.2, 0.4)


@move("yoga_breathe_flower")
def yoga_breathe_flower(a, t, n=2):
    t = front(a, t)
    for i in range(n):
        tt = t + i * 1.6
        both(a, tt, 0.8, lambda s: (land(a)["nose"][0] + screen(a, s) * hr(a) * 1.4, land(a)["nose"][1] + 50), "sine.inOut")
        a.mouth("smile", tt)
        eyes_closed(a, tt + 0.2)
        rest_arms(a, tt + 0.8, 0.8)
        a.mouth("o", tt + 0.8)
    eyes_closed(a, t + n * 1.6, False)
    return ends(a, t + n * 1.6)


@move("yoga_rest")
def yoga_rest(a, t, dur=2.0):
    t = front(a, t)
    body(a, t, 0.5, scaleY=0.6, scaleX=1.12)
    both(a, t, 0.5, lambda s: out_pt(a, s, 0.6, 0.85))
    a.rot("head", 14, t, 0.5)
    eyes_closed(a, t + 0.3, True, 0.4)
    eyes_closed(a, t + 0.5 + dur, False)
    return ends(a, t + 0.5 + dur, 0.5)


# ================================================================== body shapes (letters, numbers, shapes)
@move("shape_letter_y")
def shape_letter_y(a, t):
    return hold_pose(a, t, 1.0, r=135, l=-135, fr=0, fl=0, scaleY=1.04)


@move("shape_letter_t")
def shape_letter_t(a, t):
    return hold_pose(a, t, 1.0, r=90, l=-90, fr=0, fl=0)


@move("shape_letter_i")
def shape_letter_i(a, t):
    return M.MOVES["yoga_mountain"](a, t, 1.0)


@move("shape_letter_c")
def shape_letter_c(a, t):
    t = front(a, t)
    arms(a, t, 0.35, r=130, l=-20, fr=40, fl=-60)
    body(a, t, 0.35, rotation=-14, skewX=-6)
    return ends(a, t + 1.4, 0.35)


@move("shape_letter_o")
def shape_letter_o(a, t):
    return M.MOVES["diamond"](a, t, 1.0)


@move("shape_letter_x")
def shape_letter_x(a, t):
    t = front(a, t)
    for s in "rl":
        piv = a.mod.PIV[a.view][f"leg-{s}"]
        sg = 1 if piv[0] < 200 else -1          # screen-left leg turns clockwise to step outward
        a.tw(f".vw-{a.view} .p-leg-{s}", {"rotation": sg * 14, "svgOrigin": f"{piv[0]} {piv[1]}", "duration": 0.35}, t)
        a.tw(f".vw-{a.view} .p-leg-{s}", {"rotation": 0, "svgOrigin": f"{piv[0]} {piv[1]}", "duration": 0.35}, t + 1.35)
    return hold_pose(a, t, 1.0, r=140, l=-140, fr=0, fl=0)


@move("shape_letter_l")
def shape_letter_l(a, t):
    t = front(a, t)
    arms(a, t, 0.35, r=130, fr=0, l=-90, fl=0)
    return ends(a, t + 1.4, 0.35)


@move("shape_circle_big")
def shape_circle_big(a, t):
    t = front(a, t)
    both(a, t, 0.3, lambda s: out_pt(a, s, 0.9, -0.1), "power2.out")
    overhead(a, t + 0.4, 0.5, 0.6, 0.6, 0.6, "sine.inOut")
    a.mouth("o", t + 0.6)
    return ends(a, t + 1.8)


@move("shape_triangle")
def shape_triangle(a, t):
    return M.MOVES["london_bridge"](a, t, 0.8)


@move("shape_square_draw")
def shape_square_draw(a, t):
    t = front(a, t)
    p = out_pt(a, "l", 0.55, -0.2)
    w = hr(a) * 3
    pts = [(p[0], p[1]), (p[0] + w, p[1]), (p[0] + w, p[1] + w), (p[0], p[1] + w), (p[0], p[1])]
    reach(a, "l", t, [(0, pts[0], 0.25, "power2.out")] + [(0.25 + i * 0.35, q, 0.35, "none") for i, q in enumerate(pts[1:])])
    pupils(a, t, 6 * screen(a, "l"), 0)
    return ends(a, t + 0.4 + 4 * 0.35)


@move("draw_circle_air")
def draw_circle_air(a, t, n=2):
    t = front(a, t)
    c = out_pt(a, "l", 0.5, 0.0)
    r = hr(a) * 1.8
    keys = [(0, (c[0] + r, c[1]), 0.25, "power2.out")]
    for i in range(n * 8):
        ang = (i + 1) * math.pi / 4
        keys.append((0.25 + i * 0.12, (c[0] + r * math.cos(ang), c[1] + r * math.sin(ang)), 0.12, "none"))
    reach(a, "l", t, keys)
    pupils(a, t, 6 * screen(a, "l"), 0)
    return ends(a, t + 0.4 + n * 0.96)


@move("draw_star_air")
def draw_star_air(a, t):
    t = front(a, t)
    c = out_pt(a, "l", 0.5, -0.1)
    r = hr(a) * 2
    pts = [(c[0] + r * math.sin(math.radians(a_)), c[1] - r * math.cos(math.radians(a_))) for a_ in (0, 144, 288, 72, 216, 0)]
    reach(a, "l", t, [(0, pts[0], 0.25, "power2.out")] + [(0.25 + i * 0.25, q, 0.25, "none") for i, q in enumerate(pts[1:])])
    a.mouth("wide", t + 1.5)
    return ends(a, t + 1.7)


@move("number_one")
def number_one(a, t):
    t = front(a, t)
    hands_to(a, t, 0.25, {"l": out_pt(a, "l", 0.25, -0.6)}, "back.out(2)")
    a.mouth("wide", t)
    return ends(a, t + 1.1)


@move("number_two")
def number_two(a, t):
    t = front(a, t)
    both(a, t, 0.25, lambda s: out_pt(a, s, 0.25, -0.6), "back.out(2)")
    a.mouth("wide", t)
    return ends(a, t + 1.1)


@move("number_ten")
def number_ten(a, t):
    return M.MOVES["high_ten"](a, t)


# ================================================================== seasons & holidays
@move("snowball_throw")
def snowball_throw(a, t):
    t = front(a, t)
    body(a, t, 0.3, scaleY=0.82)
    both(a, t, 0.3, lambda s: out_pt(a, s, 0.2, 0.9))
    both(a, t + 0.45, 0.25, lambda s: mid_pt(a, s, 0.8, 0.3))
    body(a, t + 0.45, 0.25, scaleY=1)
    rest_arms(a, t + 0.8, 0.2)
    return ends(a, M.MOVES["throw_ball"](a, t + 0.8))


@move("snow_angel")
def snow_angel(a, t, n=3):
    t = front(a, t)
    for i in range(n):
        arms(a, t + i * 0.6, 0.3, r=130, l=-130, fr=0, fl=0)
        arms(a, t + i * 0.6 + 0.3, 0.3, r=30, l=-30, fr=0, fl=0)
        for s in "rl":
            piv = a.mod.PIV[a.view][f"leg-{s}"]
            sg = 1 if piv[0] < 200 else -1          # screen-left leg turns clockwise to step outward
            a.tw(f".vw-{a.view} .p-leg-{s}", {"rotation": sg * 12, "svgOrigin": f"{piv[0]} {piv[1]}", "duration": 0.3}, t + i * 0.6)
            a.tw(f".vw-{a.view} .p-leg-{s}", {"rotation": 0, "svgOrigin": f"{piv[0]} {piv[1]}", "duration": 0.3}, t + i * 0.6 + 0.3)
    a.mouth("wide", t)
    eyes_closed(a, t + 0.2)
    eyes_closed(a, t + n * 0.6, False)
    return ends(a, t + n * 0.6)


@move("build_snowman")
def build_snowman(a, t):
    t = front(a, t)
    for i, fy in enumerate((0.85, 0.55, 0.25)):
        tt = t + i * 0.7
        both(a, tt, 0.3, lambda s, fy=fy: mid_pt(a, s, 2.6, fy))
        both(a, tt + 0.3, 0.3, lambda s, fy=fy: mid_pt(a, s, 2.0, fy))
        body(a, tt, 0.3, scaleY=0.86 + 0.06 * i)
    a.mouth("wide", t + 2.1)
    return ends(a, t + 2.3)


@move("catch_leaves")
def catch_leaves(a, t, n=3):
    t = front(a, t)
    for i in range(n):
        s = "r" if i % 2 == 0 else "l"
        hands_to(a, t + i * 0.5, 0.25, {s: out_pt(a, s, 0.6, -0.3)}, "power2.out")
        hands_to(a, t + i * 0.5 + 0.25, 0.25, {s: mid_pt(a, s, 1.4, 0.4)})
        pupils(a, t + i * 0.5, 6 * screen(a, s), -6)
        hop(a, t + i * 0.5, 30, 0.45)
    a.mouth("wide", t)
    return ends(a, t + n * 0.5)


@move("jump_leaf_pile")
def jump_leaf_pile(a, t):
    t2 = M.MOVES["squat_jump"](a, t)
    a.mouth("wide", t2)
    return M.MOVES["laugh"](a, t2, 0.8)


@move("beach_dig")
def beach_dig(a, t):
    return M.MOVES["dog_dig"](a, t, 8)


@move("sunscreen")
def sunscreen(a, t):
    t2 = M.MOVES["wash_face"](a, t, 2)
    return M.MOVES["scrub_arms"](a, t2, 4)


@move("hot_sand_hop")
def hot_sand_hop(a, t, n=6):
    t = front(a, t)
    for i in range(n):
        s = "r" if i % 2 == 0 else "l"
        legs_front(a, t + i * 0.22, s, 40, 0.11)
        legs_front(a, t + i * 0.22 + 0.11, s, 0, 0.11)
        hop(a, t + i * 0.22, 20, 0.22)
    arms(a, t, 0.2, r=70, l=-70, fr=-30, fl=30)
    a.mouth("o", t)
    return ends(a, t + n * 0.22 + 0.1)


@move("present_give")
def present_give(a, t):
    t = front(a, t)
    both(a, t, 0.3, lambda s: mid_pt(a, s, 2.2, 0.35))
    both(a, t + 0.5, 0.35, lambda s: out_pt(a, s, 0.5, 0.15))
    a.mouth("wide", t + 0.5)
    return ends(a, t + 1.5)


@move("party_blower")
def party_blower(a, t, n=3):
    t = front(a, t)
    m = land(a)["mouth"]
    reach(a, "r", t, [(0, (m[0] + screen(a, "r") * 10, m[1] + 6), 0.2, "power2.out")], hold=n * 0.4, face=True)
    for i in range(n):
        a.mouth("o", t + 0.2 + i * 0.4)
        body(a, t + 0.2 + i * 0.4, 0.15, scaleX=1.04)
        body(a, t + 0.35 + i * 0.4, 0.25, scaleX=1)
    return ends(a, t + 0.5 + n * 0.4)


@move("confetti_throw")
def confetti_throw(a, t):
    t = front(a, t)
    both(a, t, 0.25, lambda s: mid_pt(a, s, 1.2, 0.5))
    body(a, t, 0.25, scaleY=0.9)
    arms(a, t + 0.35, 0.2, r=125, l=-125, fr=-30, fl=30, ease="power3.out")
    body(a, t + 0.35, 0.2, scaleY=1.05, y=-30)
    a.mouth("wide", t + 0.35)
    body(a, t + 0.6, 0.3, y=0, scaleY=1)
    return ends(a, t + 1.3)


@move("lantern_hold")
def lantern_hold(a, t, dur=1.6):
    t = front(a, t)
    p = out_pt(a, "l", 0.45, -0.25)
    hands_to(a, t, 0.3, {"l": p})
    pupils(a, t, 6 * screen(a, "l"), -6)
    for i in range(int(dur / 0.8)):
        body(a, t + 0.3 + i * 0.8, 0.8, rotation=3 if i % 2 == 0 else -3)
    a.mouth("wide", t + 0.3)
    return ends(a, t + 0.3 + dur)


@move("fireworks_watch")
def fireworks_watch(a, t, n=3):
    t = front(a, t)
    a.rot("head", -12, t, 0.3)
    pupils(a, t, 0, -9)
    for i in range(n):
        tt = t + 0.4 + i * 0.6
        a.mouth("o", tt)
        brows(a, tt, -10, 0.1)
        hop(a, tt, 20, 0.3)
        a.mouth("wide", tt + 0.25)
        brows(a, tt + 0.3, 0)
    return ends(a, t + 0.4 + n * 0.6)


# ================================================================== weather 2
@move("umbrella_walk")
def umbrella_walk(a, t, dx=320):
    for v in ALL:
        a.rot("arm-l", -150 if v == "side" else (-130 if v != "back" else 130), t, 0.3, view=v)
        a.rot("fore-l", -10 if v == "side" else (20 if v != "back" else -20), t, 0.3, view=v)
    end = M.MOVES["stroll"](a, t + 0.3, dx)
    for v in ALL:
        a.rot("arm-l", 0, end, 0.3, view=v)
        a.rot("fore-l", 0, end, 0.3, view=v)
    return end + 0.3


@move("shiver_cold")
def shiver_cold(a, t):
    return M.MOVES["cold"](a, t, 1.4)


@move("fan_hot")
def fan_hot(a, t):
    return M.MOVES["hot"](a, t, 6)


@move("wind_hold_hat")
def wind_hold_hat(a, t, dur=1.4):
    t = front(a, t)
    hx, hy, hrx, hry = land(a)["head"]
    reach(a, "r", t, [(0, (cx(a) + screen(a, "r") * hrx * 0.3, hy - hry * 1.02), 0.2, "power2.out")], hold=dur, face=True)
    for i in range(int(dur / 0.3)):
        body(a, t + 0.2 + i * 0.3, 0.3, rotation=-8 if i % 2 == 0 else -4, x=-10)
    eyes_closed(a, t + 0.2)
    eyes_closed(a, t + 0.2 + dur, False)
    return ends(a, t + 0.45 + dur)


@move("rainbow_point")
def rainbow_point(a, t):
    t = front(a, t)
    both(a, t, 0.3, lambda s: out_pt(a, s, 0.85, 0.35), "power2.out")       # hands low and wide: the ends of the rainbow
    both(a, t + 0.35, 0.35, lambda s: out_pt(a, s, 0.95, -0.15))
    overhead(a, t + 0.75, 0.4, 0.45, 0.55, 0.7, "sine.inOut")              # and up over the top
    pupils(a, t, 0, -4)
    pupils(a, t + 0.75, 0, -8, 0.4)
    a.mouth("wide", t + 0.35)
    return ends(a, t + 1.9)


@move("stomp_puddle")
def stomp_puddle(a, t):
    return M.MOVES["splash_puddle"](a, t, 2)


@move("sun_hat_shade")
def sun_hat_shade(a, t):
    return M.MOVES["look_far"](a, t, 1.2)


# ================================================================== sports 2
@move("soccer_dribble")
def soccer_dribble(a, t, dx=400):
    d = 1 if dx > 0 else -1
    a._x0()
    if a.view != "side" or a.dir != d:
        t = a.turn("side", d, t)
    end = a._gait(t, a.x + dx, 0.5, 26, 70, 0.48, 4, 30, 30, 50, 0)
    return M.MOVES["kick_ball"](a, end, d)


@move("basketball_dribble")
def basketball_dribble(a, t):
    return M.MOVES["bounce_ball"](a, t, 6, 0.3)


@move("golf_swing")
def golf_swing(a, t):
    t = front(a, t)
    sg = screen(a, "r")
    low = lambda s: (cx(a) + (0 if s == "r" else sg * hr(a) * 0.6), S(a, s)[1] + R(a, s) * 0.8)
    back = lambda s: (S(a, "r")[0] + sg * R(a, "r") * 0.35 + (0 if s == "r" else -sg * hr(a) * 0.35), S(a, "r")[1] + R(a, "r") * 0.25)
    thr = lambda s: (S(a, "l")[0] - sg * R(a, "l") * 0.35 + (0 if s == "r" else -sg * hr(a) * 0.35), S(a, "l")[1] + R(a, "l") * 0.2)
    both(a, t, 0.3, low)
    pupils(a, t, 0, 8)
    both(a, t + 0.4, 0.4, back)
    body(a, t + 0.4, 0.4, rotation=-5 * sg)
    both(a, t + 0.9, 0.2, thr, "power3.in")
    body(a, t + 0.9, 0.2, rotation=6 * sg)
    pupils(a, t + 1.0, -8 * sg, -6)
    a.mouth("o", t + 1.1)
    return ends(a, t + 1.6)


@move("bowling")
def bowling(a, t):
    t = front(a, t)
    sg = screen(a, "r")
    reach(a, "r", t, [(0, out_pt(a, "r", 0.2, 0.9), 0.3, "power2.in"), (0.4, (cx(a) - sg * hr(a), S(a, "r")[1] + R(a, "r") * 0.85), 0.3, "power2.out")], hold=0.3)
    body(a, t, 0.3, scaleY=0.86)
    pupils(a, t + 0.5, -8 * sg, 4)
    body(a, t + 0.7, 0.3, scaleY=1)
    a.mouth("wide", t + 1.0)
    hop(a, t + 1.0, 40, 0.4)
    return ends(a, t + 1.5)


@move("swim_breast")
def swim_breast(a, t, n=3):
    t = front(a, t)
    for i in range(n):
        tt = t + i * 0.8
        both(a, tt, 0.3, lambda s: mid_pt(a, s, 0.5, 0.05))
        both(a, tt + 0.3, 0.3, lambda s: out_pt(a, s, 0.85, 0.15))
        both(a, tt + 0.6, 0.2, lambda s: mid_pt(a, s, 1.4, 0.4))
        a.mouth("o" if i % 2 == 0 else "smile", tt)
    return ends(a, t + n * 0.8)


@move("climb_ladder")
def climb_ladder(a, t, n=4):
    t = front(a, t)
    for i in range(n):
        s, o = ("r", "l") if i % 2 == 0 else ("l", "r")
        hands_to(a, t + i * 0.4, 0.2, {s: out_pt(a, s, 0.2, -0.75), o: out_pt(a, o, 0.2, -0.3)})
        legs_front(a, t + i * 0.4, o, 40, 0.2)
        legs_front(a, t + i * 0.4 + 0.2, o, 0, 0.2)
        body(a, t + i * 0.4, 0.4, y=-6 * (i + 1))
    pupils(a, t, 0, -8)
    body(a, t + n * 0.4, 0.4, y=0)
    return ends(a, t + n * 0.4 + 0.3)


@move("archery")
def archery(a, t):
    t = front(a, t)
    p = out_pt(a, "l", 0.95, -0.1)
    hands_to(a, t, 0.3, {"l": p, "r": mid_pt(a, "l", 0.6, 0.1)})
    hands_to(a, t + 0.4, 0.5, {"r": mid_pt(a, "r", 1.4, 0.0)})
    eyes_closed(a, t + 0.5)
    pupils(a, t, 8 * screen(a, "l"), 0)
    hands_to(a, t + 1.1, 0.1, {"r": out_pt(a, "r", 0.6, 0.1)}, "power3.out")
    eyes_closed(a, t + 1.1, False)
    a.mouth("wide", t + 1.2)
    return ends(a, t + 1.6)


@move("boxing_bag")
def boxing_bag(a, t):
    return M.MOVES["punch"](a, t, 6, 0.26)


@move("ballet_plie")
def ballet_plie(a, t, n=2):
    t = front(a, t)
    arms(a, t, 0.35, r=40, l=-40, fr=-50, fl=50)
    for i in range(n):
        body(a, t + 0.35 + i * 1.0, 0.5, scaleY=0.88, scaleX=1.04)
        arms(a, t + 0.35 + i * 1.0, 0.5, r=90, l=-90, fr=-20, fl=20)
        body(a, t + 0.85 + i * 1.0, 0.5, scaleY=1.02, scaleX=1)
        arms(a, t + 0.85 + i * 1.0, 0.5, r=125, l=-125, fr=-40, fl=40)
    eyes_closed(a, t + 0.4)
    eyes_closed(a, t + 0.35 + n * 1.0, False)
    return ends(a, t + 0.35 + n * 1.0, 0.4)


@move("ballet_pirouette")
def ballet_pirouette(a, t):
    t = front(a, t)
    if a.view != "front":
        t = a.turn("front", 1, t)
    arms(a, t, 0.25, r=125, l=-125, fr=-40, fl=40, views=ALL)
    legs_front(a, t, "l", 50, 0.25)
    body(a, t, 0.25, scaleY=1.05)
    spin_views(a, t + 0.25, 0.9)
    legs_front(a, t + 1.15, "l", 0, 0.2)
    rest_arms(a, t + 1.15, 0.3, ALL)
    return ends(a, t + 1.15, 0.3)


@move("gymnast_split_jump")
def gymnast_split_jump(a, t):
    t = front(a, t)
    body(a, t, 0.2, scaleY=0.85)
    body(a, t + 0.2, 0.3, "power2.out", y=-160, scaleY=1.05)
    for s in "rl":
        piv = a.mod.PIV[a.view][f"leg-{s}"]
        sg = 1 if piv[0] < 200 else -1          # screen-left leg turns clockwise to step outward
        a.tw(f".vw-{a.view} .p-leg-{s}", {"rotation": sg * 30, "svgOrigin": f"{piv[0]} {piv[1]}", "duration": 0.2}, t + 0.25)
        a.tw(f".vw-{a.view} .p-leg-{s}", {"rotation": 0, "svgOrigin": f"{piv[0]} {piv[1]}", "duration": 0.2}, t + 0.5)
    arms(a, t + 0.2, 0.2, r=120, l=-120, fr=0, fl=0)
    body(a, t + 0.5, 0.3, "power2.in", y=0, scaleY=1)
    a.mouth("wide", t + 0.2)
    return ends(a, t + 1.0)


# ================================================================== emotions 3
@move("happy_dance_small")
def happy_dance_small(a, t):
    return M.MOVES["step:snap+bounce"](a, t, 0.4, 6)


@move("sad_sigh")
def sad_sigh(a, t):
    t = front(a, t)
    body(a, t, 0.5, scaleY=1.04)
    a.rot("head", -6, t, 0.5)
    body(a, t + 0.6, 0.6, "power2.in", scaleY=0.93)
    a.rot("head", 14, t + 0.6, 0.6)
    brows(a, t + 0.6, 6)
    a.mouth("o", t + 0.6)
    eyes_closed(a, t + 0.7)
    eyes_closed(a, t + 1.6, False)
    return ends(a, t + 1.8)


@move("cheer_up")
def cheer_up(a, t):
    t2 = sad_sigh(a, t)
    return M.MOVES["surprised_happy"](a, t2)


@move("so_proud_clap")
def so_proud_clap(a, t):
    return M.MOVES["clap_proud"](a, t)


@move("surprised_gasp")
def surprised_gasp(a, t):
    t = front(a, t)
    m = land(a)["mouth"]
    for s in "rl":
        reach(a, s, t, [(0, (m[0] + screen(a, s) * hr(a) * 0.7, m[1] + 4), 0.15, "power3.out")], hold=0.7, face=True)
    a.mouth("o", t)
    brows(a, t, -12, 0.1)
    body(a, t, 0.15, scaleY=1.04)
    body(a, t + 0.85, 0.3, scaleY=1)
    return ends(a, t + 1.15)


@move("thinking_hmm")
def thinking_hmm(a, t):
    t2 = M.MOVES["think"](a, t, 1.0)
    return M.MOVES["found_it"](a, t2)


@move("silly_face")
def silly_face(a, t):
    t = front(a, t)
    for s in "rl":
        e = _touch_target(a, s, "ears")[0]
        reach(a, s, t, [(0, (e[0] + screen(a, s) * 14, e[1]), 0.2, "power2.out")] + wiggle_keys((e[0] + screen(a, s) * 14, e[1]), (e[0] + screen(a, s) * 30, e[1] - 10), 6, 0.12, t0=0.2), face=True)
    a.mouth("wide", t)
    pupils(a, t, 0, 0)
    for i in range(6):
        a.rot("head", 8 if i % 2 == 0 else -8, t + 0.2 + i * 0.12, 0.12)
    return ends(a, t + 1.2)


@move("kiss_cheek")
def kiss_cheek(a, t):
    t = front(a, t)
    a.mouth("o", t)
    a.rot("head", 10 * screen(a, "l"), t, 0.3)
    body(a, t, 0.3, rotation=8 * screen(a, "l"), x=20 * screen(a, "l"))
    eyes_closed(a, t + 0.2)
    body(a, t + 0.8, 0.3, rotation=0, x=0)
    eyes_closed(a, t + 0.8, False)
    a.mouth("wide", t + 0.8)
    return ends(a, t + 1.2)


@move("hug_tight")
def hug_tight(a, t):
    t = front(a, t)
    both(a, t, 0.3, lambda s: mid_pt(a, s, 0.8, 0.35))
    eyes_closed(a, t + 0.2)
    body(a, t + 0.3, 0.2, scaleX=0.96)
    for i in range(3):
        body(a, t + 0.5 + i * 0.3, 0.3, rotation=4 if i % 2 == 0 else -4)
    body(a, t + 1.4, 0.3, scaleX=1, rotation=0)
    eyes_closed(a, t + 1.4, False)
    return ends(a, t + 1.7)
