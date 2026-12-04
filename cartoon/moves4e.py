"""Move library batch 5: baby signs / simple words, transitions (enter, exit, pop), poses for singing,
hello-goodbye variants, bedtime, mealtime, bath time, emotions part 2. Registers into moves4.MOVES.
"""
import math
import rig4
import moves4 as M
from moves4 import move, arms, rest_arms, body, front, geo, cx, screen, hr, hands_to, hop, slide, eyes_closed, brows, pupils, legs_front, spin_views, _touch_target
from moves4b import reach, land, wiggle_keys, shake, chest
from moves4c import S, R, out_pt, mid_pt, both
from moves4d import ends

ALL = ("front", "3q", "side", "back")


# ================================================================== simple signs (toddler words)
@move("sign_more")
def sign_more(a, t, n=3):
    t = front(a, t)
    for i in range(n):
        both(a, t + i * 0.4, 0.2, lambda s: mid_pt(a, s, 1.4, 0.35))
        both(a, t + i * 0.4 + 0.2, 0.2, lambda s: mid_pt(a, s, 0.7, 0.35), "power2.in")
    a.talk(t, t + n * 0.4)
    return ends(a, t + n * 0.4)


@move("sign_all_done")
def sign_all_done(a, t, n=3):
    t = front(a, t)
    both(a, t, 0.2, lambda s: out_pt(a, s, 0.45, 0.0))
    for i in range(n):
        for s in "rl":
            base = rig4.ik(a.mod, a.view, s, *out_pt(a, s, 0.45, 0.0))[1]
            sg = 1 if s == "r" else -1
            a.rot(f"fore-{s}", base + (20 if i % 2 == 0 else -20) * sg, t + 0.2 + i * 0.25, 0.25)
        body(a, t + 0.2 + i * 0.25, 0.25, rotation=3 if i % 2 == 0 else -3)
    a.mouth("wide", t)
    return ends(a, t + 0.3 + n * 0.25)


@move("sign_please")
def sign_please(a, t, n=2):
    t = front(a, t)
    c = chest(a, "l", -hr(a), -6)
    keys = [(0, c, 0.2, "power2.out")]
    for i in range(n * 4):
        ang = i * math.pi / 2
        keys.append((0.2 + i * 0.15, (c[0] + 18 * math.cos(ang), c[1] + 18 * math.sin(ang)), 0.15, "none"))
    reach(a, "r", t, keys)
    a.rot("head", 6, t, 0.3)
    return ends(a, t + 0.45 + n * 0.6)


@move("sign_thank_you")
def sign_thank_you(a, t):
    t = front(a, t)
    m = land(a)["mouth"]
    reach(a, "r", t, [(0, (m[0], m[1] + 20), 0.25, "power2.out"), (0.4, out_pt(a, "r", 0.5, 0.2), 0.3, "power2.out")], hold=0.2, face=True)
    a.rot("head", 8, t + 0.4, 0.3)
    a.mouth("wide", t + 0.4)
    return ends(a, t + 1.2)


@move("sign_milk")
def sign_milk(a, t, n=4):
    t = front(a, t)
    p = mid_pt(a, "r", 2.0, 0.3)
    hands_to(a, t, 0.2, {"r": p})
    for i in range(n):
        a.rot("fore-r", rig4.ik(a.mod, a.view, "r", *p)[1] + (12 if i % 2 == 0 else -6) * (1 if screen(a, "r") > 0 else -1), t + 0.2 + i * 0.2, 0.2)
    return ends(a, t + 0.3 + n * 0.2)


@move("sign_eat")
def sign_eat(a, t, n=3):
    t = front(a, t)
    m = land(a)["mouth"]
    keys = []
    for i in range(n):
        keys += [(i * 0.4, (m[0] + screen(a, "r") * 6, m[1] + 4), 0.2, "power2.out"), (i * 0.4 + 0.2, (m[0] + screen(a, "r") * 30, m[1] + 30), 0.2, "sine.inOut")]
    reach(a, "r", t, keys, face=True)
    return ends(a, t + 0.3 + n * 0.4)


@move("sign_sleep")
def sign_sleep(a, t, hold=1.2):
    t = front(a, t)
    c = _touch_target(a, "l", "cheeks")[0]
    # one hand is the pillow under the cheek; a second hand from the far side would cross the face
    reach(a, "l", t, [(0, (c[0] + screen(a, "l") * 6, c[1] + 10), 0.3, "power2.out")], hold=hold, face=True)
    a.rot("head", 14 * screen(a, "l"), t, 0.3)
    eyes_closed(a, t + 0.2)
    a.mouth("o", t + 0.3)
    eyes_closed(a, t + 0.3 + hold, False)
    return ends(a, t + 0.55 + hold)


@move("sign_love")
def sign_love(a, t, hold=1.0):
    t = front(a, t)
    both(a, t, 0.3, lambda s: (S(a, "l" if s == "r" else "r")[0] - screen(a, s) * hr(a) * 0.3, S(a, s)[1] + hr(a) * 1.4))
    eyes_closed(a, t + 0.3)
    body(a, t + 0.3, hold, rotation=3, scaleY=1.02)
    eyes_closed(a, t + 0.3 + hold, False)
    return ends(a, t + 0.3 + hold)


@move("sign_help")
def sign_help(a, t):
    t = front(a, t)
    p = mid_pt(a, "r", 1.0, 0.45)
    both(a, t, 0.25, lambda s: (p[0] + (0 if s == "r" else screen(a, "l") * hr(a) * 0.2), p[1] + (0 if s == "r" else 16)))
    both(a, t + 0.4, 0.4, lambda s: (p[0] + (0 if s == "r" else screen(a, "l") * hr(a) * 0.2), p[1] - 60 + (0 if s == "r" else 16)))
    a.talk(t, t + 0.8)
    return ends(a, t + 1.0)


@move("sign_play")
def sign_play(a, t, n=4):
    t = front(a, t)
    both(a, t, 0.2, lambda s: mid_pt(a, s, 2.6, 0.3))
    for i in range(n):
        for s in "rl":
            sg = 1 if s == "r" else -1
            a.rot(f"fore-{s}", rig4.ik(a.mod, a.view, s, *mid_pt(a, s, 2.6, 0.3))[1] + (18 if i % 2 == 0 else -10) * sg, t + 0.2 + i * 0.2, 0.2)
    a.mouth("wide", t)
    return ends(a, t + 0.3 + n * 0.2)


# ================================================================== entrances / exits
@move("pop_up")
def pop_up(a, t):
    """pop up from below the frame bottom"""
    body(a, t - 0.01, 0.01, y=400)
    body(a, t, 0.35, "back.out(1.8)", y=0)
    a.mouth("wide", t + 0.2)
    arms(a, t + 0.2, 0.2, r=140, l=-140, fr=14, fl=-14, ease="back.out(2)")       # hands up in a V (points up in profile too)
    return ends(a, t + 0.9)


@move("drop_in")
def drop_in(a, t):
    body(a, t - 0.01, 0.01, y=-900)
    body(a, t, 0.45, "power2.in", y=0)
    body(a, t + 0.45, 0.08, scaleY=0.82, scaleX=1.12)
    body(a, t + 0.53, 0.3, "elastic.out(1, 0.4)", scaleY=1, scaleX=1)
    a.mouth("o", t)
    a.mouth("wide", t + 0.5)
    return ends(a, t + 1.0)


@move("spin_in")
def spin_in(a, t, frm=-700):
    a._x0()
    a.tw("", {"x": round(a.x + frm - a._x0(), 1)}, t - 0.01, "set")
    a.tw("", {"x": round(a.x - a._x0(), 1), "duration": 0.8, "ease": "power2.out"}, t)
    spin_views(a, t, 0.8)
    return ends(a, t + 0.9)


@move("shrink_away")
def shrink_away(a, t):
    a.all({"scale": 0.01, "opacity": 0}, t, 0.4, "back.in(2)")
    a.all({"scale": 1, "opacity": 1}, t + 0.8, 0.01)
    return t + 0.45


@move("grow_in")
def grow_in(a, t):
    a.all({"scale": 0.01}, t - 0.01, 0.01)
    a.all({"scale": 1}, t, 0.5, "back.out(2)")
    a.mouth("wide", t + 0.2)
    return ends(a, t + 0.8)


@move("bounce_in")
def bounce_in(a, t, frm=-600):
    a._x0()
    a.tw("", {"x": round(a.x + frm - a._x0(), 1)}, t - 0.01, "set")
    a.tw("", {"x": round(a.x - a._x0(), 1), "duration": 1.2, "ease": "none"}, t)
    for i in range(4):
        hop(a, t + i * 0.3, 70 - i * 12, 0.3)
    return ends(a, t + 1.3)


@move("wave_exit")
def wave_exit(a, t, dx=900):
    t = M.MOVES["wave"](a, t, 1.2, "l")
    return a.walk(t, a.x + dx)


@move("run_exit")
def run_exit(a, t, dx=1100):
    a.mouth("wide", t)
    return a.run(t, a.x + dx)


@move("tiptoe_in")
def tiptoe_in(a, t, dx=300):
    return M.MOVES["tiptoe"](a, t, dx=dx)


# ================================================================== singing poses
@move("sing_sway")
def sing_sway(a, t, dur=2.4):
    t = front(a, t)
    hands_to(a, t, 0.3, {"r": chest(a, "l", -hr(a) * 1.2, -8)})
    for i in range(int(dur / 0.6)):
        body(a, t + 0.3 + i * 0.6, 0.6, rotation=5 if i % 2 == 0 else -5)
    eyes_closed(a, t + 0.4)
    a.talk(t + 0.3, t + dur)
    eyes_closed(a, t + 0.3 + dur, False)
    return ends(a, t + 0.3 + dur)


@move("sing_big_note")
def sing_big_note(a, t, hold=1.4):
    t = front(a, t)
    both(a, t, 0.4, lambda s: out_pt(a, s, 0.85, -0.25), "power2.out")
    body(a, t, 0.4, scaleY=1.05, rotation=0)
    a.rot("head", -10, t, 0.4)
    a.mouth("o", t + 0.2)
    eyes_closed(a, t + 0.3)
    shake(a, t + 0.4, hold, 2, 0.08)
    eyes_closed(a, t + 0.4 + hold, False)
    return ends(a, t + 0.4 + hold)


@move("microphone")
def microphone(a, t, dur=2.0):
    t = front(a, t)
    m = land(a)["mouth"]
    reach(a, "r", t, [(0, (m[0] + screen(a, "r") * 10, m[1] + 40), 0.25, "power2.out")], hold=dur, face=True)
    hands_to(a, t + 0.3, 0.3, {"l": out_pt(a, "l", 0.7, -0.2)})
    a.talk(t + 0.3, t + dur)
    for i in range(int(dur / 0.5)):
        body(a, t + 0.3 + i * 0.5, 0.5, rotation=4 if i % 2 == 0 else -4, y=-6 if i % 2 == 0 else 0)
    return ends(a, t + 0.55 + dur)


@move("chorus_arm_wave")
def chorus_arm_wave(a, t, n=4):
    t = front(a, t)
    arms(a, t, 0.3, r=120, l=-120, fr=0, fl=0)
    for i in range(n):
        k = 1 if i % 2 == 0 else -1
        arms(a, t + 0.3 + i * 0.6, 0.6, r=120 + 16 * k, l=-120 + 16 * k)
        body(a, t + 0.3 + i * 0.6, 0.6, rotation=6 * k)
    a.talk(t + 0.3, t + 0.3 + n * 0.6)
    return ends(a, t + 0.3 + n * 0.6)


@move("finale_pose")
def finale_pose(a, t, hold=1.0):
    t = front(a, t)
    hop(a, t, 50, 0.4)
    arms(a, t + 0.2, 0.2, r=120, l=-40, fr=-10, fl=-60, ease="back.out(2)")
    body(a, t + 0.4, 0.2, rotation=-4)
    a.mouth("wide", t + 0.2)
    eyes_closed(a, t + 0.4)
    eyes_closed(a, t + 0.55, False)
    return ends(a, t + 0.6 + hold)


# ================================================================== hello / goodbye
@move("hello_big")
def hello_big(a, t):
    t = front(a, t)
    hop(a, t, 50, 0.45)
    a.wave(t + 0.1, 1.4, "l")
    a.wave(t + 0.1, 1.4, "r")
    a.mouth("wide", t)
    return ends(a, t + 1.6)


@move("hello_shy")
def hello_shy(a, t):
    t = front(a, t)
    hands_to(a, t, 0.3, {"r": mid_pt(a, "r", 1.0, 0.6)})
    a.rot("head", 10, t, 0.3)
    g = geo(a, "l")
    p = out_pt(a, "l", 0.3, 0.05)
    reach(a, "l", t + 0.3, [(0, p, 0.25, "power2.out")] + wiggle_keys(p, (p[0] + screen(a, "l") * 10, p[1]), 4, 0.2, t0=0.25))
    pupils(a, t, 4, 6)
    return ends(a, t + 1.6)


@move("bye_kiss")
def bye_kiss(a, t):
    return M.MOVES["blow_kiss"](a, t)


@move("bye_both_hands")
def bye_both_hands(a, t):
    return M.MOVES["wave_both"](a, t, 1.8)


@move("see_you_soon")
def see_you_soon(a, t):
    t2 = M.MOVES["point"](a, t, "l", -15, 0.6)
    return M.MOVES["wave"](a, t2, 1.2, "l")


# ================================================================== daily routines
@move("bedtime_yawn_stretch")
def bedtime_yawn_stretch(a, t):
    t2 = M.MOVES["yawn"](a, t)
    return M.MOVES["sleepy"](a, t2, 1.4)


@move("tuck_in")
def tuck_in(a, t):
    t = front(a, t)
    both(a, t, 0.3, lambda s: mid_pt(a, s, 2.0, 0.7))
    both(a, t + 0.4, 0.4, lambda s: mid_pt(a, s, 1.6, 0.2))
    eyes_closed(a, t + 0.8, True, 0.4)
    a.rot("head", 10, t + 0.8, 0.4)
    body(a, t + 0.8, 0.4, scaleY=0.97)
    eyes_closed(a, t + 1.7, False)          # snug and happy, then back to the scene
    return ends(a, t + 1.7)


@move("splash_bath")
def splash_bath(a, t, n=4):
    t = front(a, t)
    for i in range(n):
        s = "r" if i % 2 == 0 else "l"
        hands_to(a, t + i * 0.3, 0.12, {s: out_pt(a, s, 0.6, 0.55)}, "power3.in")
        hands_to(a, t + i * 0.3 + 0.12, 0.18, {s: out_pt(a, s, 0.6, 0.0)}, "power2.out")
    a.mouth("wide", t)
    eyes_closed(a, t + 0.1)
    eyes_closed(a, t + n * 0.3, False)
    return ends(a, t + n * 0.3 + 0.2)


@move("scrub_arms")
def scrub_arms(a, t, n=6):
    t = front(a, t)
    hands_to(a, t, 0.2, {"l": out_pt(a, "l", 0.6, 0.3)})
    o = out_pt(a, "l", 0.25, 0.15)
    i_ = out_pt(a, "l", 0.55, 0.28)
    reach(a, "r", t, [(0, o, 0.2, "power2.out")] + wiggle_keys(o, i_, n, 0.18, t0=0.2))
    pupils(a, t, 6 * screen(a, "l"), 6)
    return ends(a, t + 0.45 + n * 0.18)


@move("dry_towel")
def dry_towel(a, t, n=6):
    t = front(a, t)
    hx, hy, hrx, hry = land(a)["head"]
    for s in "rl":
        p = (cx(a) + screen(a, s) * hrx * 0.6, hy - hry * 0.6)
        reach(a, s, t, [(0, p, 0.25, "power2.out")] + wiggle_keys(p, (p[0], p[1] + 30), n, 0.14, t0=0.25), face=True)
    eyes_closed(a, t)
    for i in range(n):
        a.rot("head", 6 if i % 2 == 0 else -6, t + 0.25 + i * 0.14, 0.14)
    eyes_closed(a, t + 0.3 + n * 0.14, False)
    return ends(a, t + 0.5 + n * 0.14)


@move("get_dressed")
def get_dressed(a, t):
    t = front(a, t)
    arms(a, t, 0.3, r=125, l=-125, fr=0, fl=0)
    both(a, t + 0.5, 0.4, lambda s: out_pt(a, s, 0.2, 0.55))
    body(a, t + 0.5, 0.15, scaleY=0.96)
    body(a, t + 0.65, 0.25, scaleY=1)
    a.mouth("wide", t + 0.9)
    hop(a, t + 0.9, 30, 0.4)
    return ends(a, t + 1.4)


@move("put_shoes_on")
def put_shoes_on(a, t):
    return M.MOVES["tie_shoes"](a, t, 1.0)


@move("cleanup_toys")
def cleanup_toys(a, t, n=3):
    t = front(a, t)
    for i in range(n):
        tt = t + i * 0.8
        body(a, tt, 0.25, "power2.out", scaleY=0.82, scaleX=1.04)
        both(a, tt, 0.25, lambda s: out_pt(a, s, 0.35, 0.95))
        body(a, tt + 0.4, 0.3, scaleY=1, scaleX=1)
        both(a, tt + 0.4, 0.3, lambda s: mid_pt(a, s, 1.4, 0.35))
    return ends(a, t + n * 0.8)


@move("set_table")
def set_table(a, t, n=3):
    t = front(a, t)
    for i in range(n):
        s = "r" if i % 2 == 0 else "l"
        hands_to(a, t + i * 0.5, 0.25, {s: mid_pt(a, s, 1.6, 0.35)})
        hands_to(a, t + i * 0.5 + 0.25, 0.25, {s: out_pt(a, s, 0.7, 0.45)}, "power2.out")
    pupils(a, t, 0, 7)
    return ends(a, t + n * 0.5 + 0.2)


@move("blow_candles")
def blow_candles(a, t):
    t = front(a, t)
    body(a, t, 0.45, scaleY=1.05)          # big breath in
    a.mouth("smile", t)
    a.rot("head", -4, t, 0.4)
    body(a, t + 0.45, 0.1, scaleY=1)
    a.fold(a._leg_len() * 0.22, t + 0.55, 0.25, "power2.out")     # lean over the cake and blow
    a.mouth("o", t + 0.6)
    a.rot("head", 12, t + 0.55, 0.25)
    a.rot("head", 0, t + 1.2, 0.2)
    a.mouth("wide", t + 1.3)
    hop(a, t + 1.3, 40, 0.4)
    end = M.clap_seq(a, [(t + 1.8, "mid"), (t + 2.15, "mid"), (t + 2.5, "mid")], t + 1.4)
    return ends(a, end)


@move("open_present")
def open_present(a, t):
    return M.MOVES["surprise_gift"](a, t)


# ================================================================== feelings part 2
@move("grumpy")
def grumpy(a, t, dur=1.4):
    t = front(a, t)
    both(a, t, 0.3, lambda s: (S(a, "l" if s == "r" else "r")[0] - screen(a, s) * hr(a) * 0.6, S(a, s)[1] + hr(a) * 1.8))
    brows(a, t, 10)
    a.mouth("o", t)
    a.rot("head", 8, t, 0.3)
    for i in range(int(dur / 0.4)):
        body(a, t + 0.3 + i * 0.4, 0.4, rotation=2 if i % 2 == 0 else -2)
    return ends(a, t + 0.3 + dur)


@move("surprised_happy")
def surprised_happy(a, t):
    t2 = M.MOVES["surprised"](a, t)
    return M.MOVES["cheer"](a, t2, 0.9)


@move("nervous")
def nervous(a, t, dur=1.4):
    t = front(a, t)
    both(a, t, 0.25, lambda s: mid_pt(a, s, 0.8, 0.35))
    for i in range(int(dur / 0.15)):
        both(a, t + 0.25 + i * 0.15, 0.15, lambda s, i=i: (mid_pt(a, s, 0.8, 0.35)[0] + (6 if (i + (s == "l")) % 2 else -6), mid_pt(a, s, 0.8, 0.35)[1]))
    pupils(a, t, 6, 0, 0.2)
    pupils(a, t + dur / 2, -6, 0, 0.2)
    brows(a, t, -6)
    return ends(a, t + 0.3 + dur)


@move("calm_breath")
def calm_breath(a, t, n=2):
    t = front(a, t)
    for i in range(n):
        tt = t + i * 1.6
        arms(a, tt, 0.8, r=135, l=-135, fr=12, fl=-12, ease="sine.inOut")      # arms float up while breathing in
        body(a, tt, 0.8, scaleY=1.05)
        eyes_closed(a, tt + 0.1)
        a.mouth("smile", tt)
        arms(a, tt + 0.8, 0.8, r=0, l=0, fr=0, fl=0, ease="sine.inOut")
        body(a, tt + 0.8, 0.8, scaleY=1)
        a.mouth("o", tt + 0.8)
    eyes_closed(a, t + n * 1.6, False)
    return ends(a, t + n * 1.6)


@move("jump_for_joy")
def jump_for_joy(a, t, n=3):
    t = front(a, t)
    for i in range(n):
        a.jump(t + i * 1.05, 140 + 20 * i)
    a.mouth("wide", t)
    return ends(a, t + n * 1.05)


@move("celebrate_spin")
def celebrate_spin(a, t):
    t2 = M.MOVES["twirl"](a, t, 1, 0.8)
    return M.MOVES["fist_pump"](a, t2, 2)


@move("sulk")
def sulk(a, t, dur=1.4):
    t = front(a, t)
    if a.view != "back":
        t = a.turn("back", 1, t)
    a.rot("head", 10, t, 0.3)                    # seen from behind: head down, shoulders slumped (arms stay out of sight)
    body(a, t + 0.3, dur, scaleY=0.96)
    rest_arms(a, t + 0.3 + dur, 0.3)
    a.rot("head", 0, t + 0.3 + dur, 0.3)
    t2 = a.turn("front", 1, t + 0.6 + dur)
    a.mouth("wide", t2)
    return ends(a, t2 + 0.2)


@move("peek_back")
def peek_back(a, t):
    """turn to look over the shoulder, then back to the camera"""
    t2 = a.turn("3q", -1, t)
    pupils(a, t2, -8, 0)
    a.rot("head", 6, t2, 0.2)
    t3 = a.turn("front", 1, t2 + 0.7)
    a.mouth("o", t2)
    return ends(a, t3)


@move("hug_self_happy")
def hug_self_happy(a, t):
    return M.MOVES["love"](a, t, 1.4)


@move("brave")
def brave(a, t):
    t = front(a, t)
    hands_to(a, t, 0.25, {s: _touch_target(a, s, "hips")[0] for s in "rl"})
    body(a, t, 0.3, "back.out(2)", scaleY=1.06)
    a.rot("head", -10, t, 0.3)
    brows(a, t, 6)
    a.mouth("wide", t + 0.2)
    pupils(a, t, 7, -3)
    return ends(a, t + 1.3)
