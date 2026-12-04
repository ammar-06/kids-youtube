"""Move library batch 8: character signatures (each works for everyone, but is written with one family member in mind),
more two-character moves, more dog tricks, toddler moves. Registers into moves4.MOVES.
"""
import math
import rig4
import moves4 as M
from moves4 import move, arms, rest_arms, body, front, geo, cx, screen, hr, hands_to, hop, slide, eyes_closed, brows, pupils, legs_front, spin_views, _touch_target
from moves4b import reach, land, wiggle_keys, shake, chest
from moves4c import S, R, out_pt, mid_pt, both
from moves4d import ends

ALL = ("front", "3q", "side", "back")


def has(a, part):
    return part in a.mod.PIV.get(a.view, {})


# ================================================================== Grandpa
@move("stroke_beard")
def stroke_beard(a, t, n=3):
    t = front(a, t)
    c = land(a)["chin"]
    keys = [(0, (c[0] + screen(a, "r") * 10, c[1] - 10), 0.25, "power2.out")]
    for i in range(n):
        keys += [(0.25 + i * 0.5, (c[0] + screen(a, "r") * 6, c[1] + 30), 0.3, "sine.inOut"), (0.55 + i * 0.5, (c[0] + screen(a, "r") * 10, c[1] - 10), 0.2, "sine.inOut")]
    reach(a, "r", t, keys, face=True)
    pupils(a, t, 6, -6)
    a.rot("head", 6, t, 0.3)
    return ends(a, t + 0.5 + n * 0.5)


@move("back_ache")
def back_ache(a, t):
    t = front(a, t)
    body(a, t, 0.4, rotation=8, scaleY=0.94)
    hands_to(a, t, 0.4, {s: _touch_target(a, s, "hips")[0] for s in "rl"})
    a.mouth("o", t + 0.2)
    eyes_closed(a, t + 0.3)
    brows(a, t + 0.3, 6)
    body(a, t + 1.0, 0.5, rotation=-6, scaleY=1.03)
    eyes_closed(a, t + 1.0, False)
    a.mouth("wide", t + 1.3)
    return ends(a, t + 1.8)


@move("old_dance")
def old_dance(a, t, n=6):
    """a gentle shuffle with the hands clasped behind"""
    t = front(a, t)
    for i in range(n):
        k = 1 if i % 2 == 0 else -1
        body(a, t + i * 0.45, 0.45, rotation=4 * k, x=8 * k)
        legs_front(a, t + i * 0.45, "r" if k > 0 else "l", 14, 0.22)
        legs_front(a, t + i * 0.45 + 0.22, "r" if k > 0 else "l", 0, 0.22, "sine.in")
        a.rot("head", 5 * k, t + i * 0.45, 0.45)
    eyes_closed(a, t + 0.3)
    eyes_closed(a, t + n * 0.45, False)
    return ends(a, t + n * 0.45)


@move("wise_point")
def wise_point(a, t):
    t = front(a, t)
    hands_to(a, t, 0.25, {"l": out_pt(a, "l", 0.25, -0.55)}, "back.out(2)")
    a.talk(t + 0.2, t + 1.2)
    a.rot("head", -4, t, 0.3)
    for i in range(3):
        a.rot("fore-l", rig4.ik(a.mod, a.view, "l", *out_pt(a, "l", 0.25, -0.55))[1] + (8 if i % 2 == 0 else -8) * (1 if screen(a, "l") > 0 else -1), t + 0.3 + i * 0.3, 0.3)
    return ends(a, t + 1.4)


@move("hat_wave")
def hat_wave(a, t):
    return M.MOVES["tip_hat"](a, t)


@move("chuckle")
def chuckle(a, t, dur=1.2):
    t = front(a, t)
    hands_to(a, t, 0.25, {s: _touch_target(a, s, "tummy")[0] for s in "rl"})
    eyes_closed(a, t)
    a.mouth("wide", t)
    for i in range(int(dur / 0.2)):
        body(a, t + 0.25 + i * 0.2, 0.2, scaleY=1.03 if i % 2 == 0 else 0.99, y=-4 if i % 2 == 0 else 0)
    eyes_closed(a, t + 0.25 + dur, False)
    return ends(a, t + 0.25 + dur)


# ================================================================== Mom
@move("braid_flip")
def braid_flip(a, t):
    t = front(a, t)
    if has(a, "braid"):
        a.rot("braid", -40, t, 0.25, "power2.out")
        a.rot("braid", 0, t + 0.25, 0.6, "elastic.out(1, 0.4)")
    a.rot("head", -10, t, 0.2)
    a.rot("head", 4, t + 0.2, 0.3)
    hands_to(a, t, 0.2, {"r": _touch_target(a, "r", "ears")[0]})
    a.mouth("wide", t + 0.2)
    eyes_closed(a, t + 0.2)
    eyes_closed(a, t + 0.5, False)
    return ends(a, t + 1.0)


@move("cheeks_aww")
def cheeks_aww(a, t, hold=1.0):
    t = front(a, t)
    for s in "rl":
        reach(a, s, t, [(0, _touch_target(a, s, "cheeks")[0], 0.25, "power2.out")], hold=hold, face=True)
    a.rot("head", 10, t, 0.3)
    eyes_closed(a, t + 0.2)
    a.mouth("wide", t + 0.2)
    for i in range(int(hold / 0.4)):
        body(a, t + 0.25 + i * 0.4, 0.4, rotation=3 if i % 2 == 0 else -3)
    eyes_closed(a, t + 0.25 + hold, False)
    return ends(a, t + 0.5 + hold)


@move("call_kids")
def call_kids(a, t):
    t2 = M.MOVES["call_out"](a, t, 0.8)
    return M.MOVES["come_here"](a, t2, 2)


@move("finger_wag")
def finger_wag(a, t, n=4):
    t = front(a, t)
    p = out_pt(a, "l", 0.3, -0.4)
    reach(a, "l", t, [(0, p, 0.2, "power2.out")] + wiggle_keys(p, (p[0] + screen(a, "l") * 20, p[1]), n * 2, 0.15, t0=0.2))
    brows(a, t, 6)
    a.mouth("o", t)
    a.rot("head", 5, t, 0.2)
    return ends(a, t + 0.45 + n * 0.3)


@move("graceful_spin")
def graceful_spin(a, t):
    t = front(a, t)
    if a.view != "front":
        t = a.turn("front", 1, t)
    arms(a, t, 0.4, r=90, l=-90, fr=-30, fl=30, views=ALL)
    spin_views(a, t + 0.2, 1.4)
    eyes_closed(a, t + 0.3)
    rest_arms(a, t + 1.6, 0.4, ALL)
    eyes_closed(a, t + 1.6, False)
    return ends(a, t + 1.6, 0.4)


# ================================================================== Dad
@move("flex_muscles")
def flex_muscles(a, t, hold=1.0):
    t = front(a, t)
    arms(a, t, 0.25, r=88, l=-88, fr=92, fl=-92, ease="back.out(2)")        # upper arms out, forearms straight up: muscles!
    body(a, t, 0.25, scaleY=1.04, scaleX=1.04)
    brows(a, t, 6)
    a.mouth("wide", t)
    shake(a, t + 0.3, hold * 0.6, 2)
    return ends(a, t + 0.25 + hold)


@move("thumbs_up_both")
def thumbs_up_both(a, t):
    t = front(a, t)
    both(a, t, 0.2, lambda s: out_pt(a, s, 0.35, 0.05), "back.out(2)")
    a.mouth("wide", t)
    hop(a, t, 20, 0.35)
    eyes_closed(a, t + 0.3)
    eyes_closed(a, t + 0.45, False)
    return ends(a, t + 1.1)


@move("dad_joke_laugh")
def dad_joke_laugh(a, t):
    t2 = M.MOVES["point_self"](a, t, 0.6)
    return M.MOVES["laugh"](a, t2, 1.0)


@move("silly_walk")
def silly_walk(a, t, dx=360):
    d = 1 if dx > 0 else -1
    a._x0()
    if a.view != "side" or a.dir != d:
        t = a.turn("side", d, t)
    end = a._gait(t, a.x + dx, 0.8, 50, 30, 0.5, -6, 50, 0, 10, 20)
    a.mouth("wide", t)
    return ends(a, end)


@move("referee_whistle")
def referee_whistle(a, t):
    t = front(a, t)
    m = land(a)["mouth"]
    reach(a, "r", t, [(0, (m[0] + screen(a, "r") * 8, m[1] + 6), 0.2, "power2.out")], hold=0.6, face=True)
    a.mouth("o", t + 0.2)
    body(a, t + 0.2, 0.1, scaleY=1.04)
    hands_to(a, t + 0.3, 0.2, {"l": out_pt(a, "l", 0.95, 0.0)}, "power3.out")
    a.rot("arm-l", 0, t + 1.2, 0.3)
    a.rot("fore-l", 0, t + 1.2, 0.3)
    return ends(a, t + 1.3)


@move("lift_kid_mime")
def lift_kid_mime(a, t):
    t = front(a, t)
    body(a, t, 0.35, scaleY=0.86)
    both(a, t, 0.35, lambda s: mid_pt(a, s, 2.4, 0.75))
    body(a, t + 0.5, 0.5, scaleY=1.03)
    arms(a, t + 0.5, 0.5, r=125, l=-125, fr=-20, fl=20)
    a.mouth("wide", t + 0.7)
    eyes_closed(a, t + 0.8)
    eyes_closed(a, t + 1.4, False)
    return ends(a, t + 1.6)


# ================================================================== Zara
@move("hair_flip")
def hair_flip(a, t):
    return braid_flip(a, t)


@move("dress_twirl")
def dress_twirl(a, t):
    t = front(a, t)
    if a.view != "front":
        t = a.turn("front", 1, t)
    both(a, t, 0.25, lambda s: out_pt(a, s, 0.55, 0.55))
    spin_views(a, t + 0.15, 1.0)
    if has(a, "skirt"):
        for v in ("side",):
            a.rot("skirt", 14, t + 0.4, 0.3, view=v)
            a.rot("skirt", 0, t + 0.8, 0.5, "elastic.out(1, 0.4)", view=v)
    a.mouth("wide", t)
    return ends(a, t + 1.2)


@move("ta_da")
def ta_da(a, t):
    t = front(a, t)
    body(a, t, 0.2, scaleY=0.9)
    both(a, t + 0.2, 0.2, lambda s: out_pt(a, s, 0.8, -0.35), "back.out(2.5)")
    body(a, t + 0.2, 0.2, "back.out(2)", scaleY=1.05)
    legs_front(a, t + 0.2, "l", 20, 0.2)
    a.mouth("wide", t + 0.2)
    legs_front(a, t + 1.1, "l", 0, 0.2)
    return ends(a, t + 1.2)


@move("giggle_hide")
def giggle_hide(a, t):
    t2 = M.MOVES["giggle"](a, t, 0.9)
    return M.MOVES["hide_face"](a, t2, 0.6)


@move("show_and_tell")
def show_and_tell(a, t):
    t = front(a, t)
    both(a, t, 0.3, lambda s: out_pt(a, s, 0.45, 0.2))
    a.talk(t + 0.2, t + 1.4)
    pupils(a, t, 0, 4)
    for i in range(3):
        body(a, t + 0.3 + i * 0.4, 0.4, rotation=3 if i % 2 == 0 else -3)
    return ends(a, t + 1.5)


# ================================================================== Mo (toddler)
@move("toddler_wobble")
def toddler_wobble(a, t, dx=260):
    t = front(a, t)
    arms(a, t, 0.2, r=60, l=-60, fr=-30, fl=30)
    n = 6
    for i in range(n):
        k = 1 if i % 2 == 0 else -1
        body(a, t + 0.2 + i * 0.35, 0.35, rotation=9 * k)
        legs_front(a, t + 0.2 + i * 0.35, "r" if k > 0 else "l", 18, 0.17)
        legs_front(a, t + 0.37 + i * 0.35, "r" if k > 0 else "l", 0, 0.17, "sine.in")
    slide(a, t + 0.2, a.x + dx, n * 0.35, "none")
    a.mouth("wide", t)
    return ends(a, t + 0.2 + n * 0.35)


@move("plop_sit")
def plop_sit(a, t):
    t = front(a, t)
    body(a, t, 0.3, "power2.in", scaleY=0.62, scaleX=1.12)
    arms(a, t + 0.2, 0.2, r=60, l=-60, fr=-40, fl=40)
    a.mouth("o", t + 0.3)
    eyes_closed(a, t + 0.3)
    eyes_closed(a, t + 0.45, False)
    a.mouth("wide", t + 0.6)
    body(a, t + 1.2, 0.4, "back.out(2)", scaleY=1, scaleX=1)
    return ends(a, t + 1.6)


@move("arms_up_pick_me")
def arms_up_pick_me(a, t, n=4):
    t = front(a, t)
    arms(a, t, 0.25, r=125, l=-125, fr=-10, fl=10, ease="back.out(2)")
    for i in range(n):
        hop(a, t + 0.25 + i * 0.3, 18, 0.3)
        arms(a, t + 0.25 + i * 0.3, 0.15, fr=-25 if i % 2 == 0 else 0, fl=25 if i % 2 == 0 else 0)
    pupils(a, t, 0, -7)
    a.mouth("wide", t)
    return ends(a, t + 0.3 + n * 0.3)


@move("thumb_suck")
def thumb_suck(a, t, hold=1.2):
    t = front(a, t)
    m = land(a)["mouth"]
    reach(a, "r", t, [(0, (m[0] + screen(a, "r") * 4, m[1] + 4), 0.25, "power2.out")], hold=hold, face=True)
    a.mouth("o", t + 0.2)
    a.tw(".p-lid", {"scaleY": 0.5, "transformOrigin": "50% 0%", "duration": 0.4}, t + 0.2)
    a.tw(".p-lid", {"scaleY": 0.001, "transformOrigin": "50% 0%", "duration": 0.2}, t + 0.25 + hold)
    return ends(a, t + 0.5 + hold)


@move("tantrum_stomp")
def tantrum_stomp(a, t):
    t = front(a, t)
    arms(a, t, 0.15, r=40, l=-40, fr=-40, fl=40)
    brows(a, t, 10)
    a.mouth("wide", t)
    for i in range(6):
        s = "r" if i % 2 == 0 else "l"
        legs_front(a, t + i * 0.18, s, 30, 0.09, "power2.out")
        legs_front(a, t + i * 0.18 + 0.09, s, 0, 0.09, "power3.in")
        arms(a, t + i * 0.18, 0.09, r=40 + (20 if i % 2 == 0 else 0), l=-40 - (20 if i % 2 == 1 else 0))
    return ends(a, t + 1.2)


@move("peek_boo_fingers")
def peek_boo_fingers(a, t):
    t2 = M.MOVES["peekaboo"](a, t, 0.6)
    return M.MOVES["giggle"](a, t2, 0.8)


@move("first_steps")
def first_steps(a, t, dx=200):
    t = front(a, t)
    arms(a, t, 0.3, r=80, l=-80, fr=-20, fl=20)
    n = 4
    for i in range(n):
        k = 1 if i % 2 == 0 else -1
        body(a, t + 0.3 + i * 0.55, 0.55, rotation=12 * k)
        legs_front(a, t + 0.3 + i * 0.55, "r" if k > 0 else "l", 22, 0.27)
        legs_front(a, t + 0.57 + i * 0.55, "r" if k > 0 else "l", 0, 0.27, "sine.in")
    slide(a, t + 0.3, a.x + dx, n * 0.55, "none")
    brows(a, t, -6)
    a.mouth("o", t)
    a.mouth("wide", t + 0.3 + n * 0.55)
    return ends(a, t + 0.3 + n * 0.55)


# ================================================================== Biscuit (dog tricks 2)
@move("dog_high_five")
def dog_high_five(a, t):
    t = front(a, t)
    hands_to(a, t, 0.25, {"l": out_pt(a, "l", 0.4, -0.5)}, "back.out(2)")
    body(a, t, 0.25, scaleY=0.92)
    a.mouth("open", t)
    if has(a, "tail"):
        a.wag(t, t + 1.0)
    return ends(a, t + 1.1)


@move("dog_play_dead")
def dog_play_dead(a, t, hold=1.2):
    t = front(a, t)
    body(a, t, 0.4, "power2.in", rotation=-86, y=-round(land(a)["head"][2] * 1.02), scaleY=0.95)    # lie on the side, head on the floor
    arms(a, t + 0.2, 0.2, r=120, l=-120, fr=40, fl=-40)         # paws up in the air
    legs_front(a, t + 0.2, "r", 40, 0.2)
    legs_front(a, t + 0.2, "l", 30, 0.2)
    legs_front(a, t + 0.4 + hold, "r", 0, 0.3)
    legs_front(a, t + 0.4 + hold, "l", 0, 0.3)
    eyes_closed(a, t + 0.4)
    a.mouth("o", t + 0.4)
    body(a, t + 0.4 + hold, 0.4, "back.out(2)", rotation=0, y=0, scaleY=1)
    eyes_closed(a, t + 0.4 + hold, False)
    a.mouth("wide", t + 0.6 + hold)
    return ends(a, t + 0.8 + hold)


@move("dog_fetch")
def dog_fetch(a, t, dx=600):
    a.mouth("open", t)
    end = a.run(t, a.x + dx)
    end = a.run(end + 0.3, a.x - dx)
    end = a.turn("front", 1, end)
    if has(a, "tail"):
        a.wag(end, end + 0.8)
    return ends(a, end + 0.8)


@move("dog_spin_trick")
def dog_spin_trick(a, t):
    return M.MOVES["dog_chase_tail"](a, t, 2, 0.6)


@move("dog_bark")
def dog_bark(a, t, n=3):
    t = front(a, t)
    for i in range(n):
        tt = t + i * 0.35
        body(a, tt, 0.08, "power3.out", scaleY=1.05, y=-10)
        a.mouth("wide", tt)
        body(a, tt + 0.08, 0.2, scaleY=1, y=0)
        a.mouth("smile", tt + 0.2)
        for ear, sg in (("ear-r", 1), ("ear-l", -1)):
            a.rot(ear, sg * 14, tt, 0.08)
            a.rot(ear, 0, tt + 0.08, 0.25, "elastic.out(1, 0.4)")
    return ends(a, t + n * 0.35 + 0.1)


@move("dog_ears_perk")
def dog_ears_perk(a, t):
    t = front(a, t)
    for ear, sg in (("ear-r", 1), ("ear-l", -1)):
        a.rot(ear, sg * 30, t, 0.15, "back.out(2)")
        a.rot(ear, 0, t + 1.0, 0.4, "elastic.out(1, 0.4)")
    a.rot("head", -8, t, 0.2)
    pupils(a, t, 7, -4)
    a.mouth("o", t)
    return ends(a, t + 1.3)


@move("dog_head_tilt")
def dog_head_tilt(a, t, n=2):
    t = front(a, t)
    for i in range(n):
        a.rot("head", 16 if i % 2 == 0 else -16, t + i * 0.6, 0.25, "back.out(2)")
        pupils(a, t + i * 0.6, 4 if i % 2 == 0 else -4, -3)
    a.mouth("o", t)
    return ends(a, t + n * 0.6 + 0.2)


@move("dog_jump_catch")
def dog_jump_catch(a, t):
    t = front(a, t)
    pupils(a, t, 0, -8)
    a.mouth("wide", t + 0.2)
    a.jump(t + 0.1, 170)
    a.mouth("o", t + 0.6)
    if has(a, "tail"):
        a.wag(t + 1.15, t + 1.8)
    return ends(a, t + 1.9)


# ================================================================== two characters
@move("pair_clap_hands")
def pair_clap_hands(a, t, partner=None, n=4):
    """pat-a-cake: two characters facing each other clap their own hands, then each other's"""
    b = partner
    from moves4_steps import _face_each_other
    t = _face_each_other(a, b, t)
    for i in range(n):
        tt = t + i * 0.5
        for p in (a, b):
            if i % 2 == 0:
                both(p, tt, 0.15, lambda s, p=p: mid_pt(p, s, 2.6, 0.4))
                both(p, tt + 0.15, 0.1, lambda s, p=p: mid_pt(p, s, 1.0, 0.4), "power2.in")
            else:
                both(p, tt, 0.25, lambda s, p=p: out_pt(p, s, 0.55, 0.05), "power2.out")
            p.mouth("wide" if i % 2 else "open", tt)
    for p in (a, b):
        ends(p, t + n * 0.5)
    return t + n * 0.5 + 0.3


@move("pair_spin_holding")
def pair_spin_holding(a, t, partner=None):
    b = partner
    for p in (a, b):
        if p.view != "front":
            t = max(t, p.turn("front", 1, t))
    for p in (a, b):
        both(p, t, 0.3, lambda s, p=p: out_pt(p, s, 0.8, 0.2))
        spin_views(p, t + 0.3, 1.2)
        p.mouth("wide", t + 0.3)
        ends(p, t + 1.5)
    return t + 1.8


@move("pair_bow")
def pair_bow(a, t, partner=None):
    b = partner
    from moves4_steps import _face_each_other
    t = _face_each_other(a, b, t)
    for p in (a, b):
        M.MOVES["bow"](p, t, 0.8)
    return t + 1.3


@move("pair_whisper")
def pair_whisper(a, t, partner=None):
    b = partner
    from moves4_steps import _face_each_other
    t = _face_each_other(a, b, t)
    m = land(a)["mouth"]
    reach(a, "r", t, [(0, (m[0] + screen(a, "r") * hr(a) * 1.2, m[1]), 0.25, "power2.out")], hold=1.0, face=True)
    body(a, t, 0.3, rotation=8 * a.dir)
    a.talk(t + 0.3, t + 1.2)
    b.rot("head", 8 * -b.dir, t + 0.2, 0.3)
    pupils(b, t + 0.2, 6 * -b.dir, -4)
    b.mouth("o", t + 0.6)
    b.mouth("wide", t + 1.3)
    body(a, t + 1.3, 0.3, rotation=0)
    ends(b, t + 1.6)
    return ends(a, t + 1.6)


@move("pair_race")
def pair_race(a, t, partner=None, dx=900):
    b = partner
    ea = a.run(t, a.x + dx)
    eb = b.run(t, b.x + dx * 0.95)
    return max(ea, eb)


@move("pair_point_each")
def pair_point_each(a, t, partner=None):
    b = partner
    from moves4_steps import _face_each_other
    t = _face_each_other(a, b, t)
    for p in (a, b):
        M.MOVES["point"](p, t, "l", -10, 0.6)
        p.mouth("wide", t + 0.2)
        M.MOVES["laugh"](p, t + 1.2, 0.8)
    return t + 2.3
