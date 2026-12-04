"""Move library batch 4: animal impressions, walk styles, playground, looking/hiding, little everyday reactions,
grown-up moves (carry, cane, phone, cook), counting and teaching gestures. Registers into moves4.MOVES.
"""
import math
import rig4
import moves4 as M
from moves4 import move, arms, rest_arms, body, front, geo, cx, screen, hr, hands_to, hop, slide, eyes_closed, brows, pupils, legs_front, spin_views, _touch_target
from moves4b import reach, land, wiggle_keys, shake, side_view, chest
from moves4c import S, R, out_pt, mid_pt, both

ALL = ("front", "3q", "side", "back")


def ends(a, t, dur=0.3):
    rest_arms(a, t, dur)
    body(a, t, dur, rotation=0, x=0, y=0, skewX=0, scaleX=1, scaleY=1)
    a.rot("head", 0, t, dur)
    pupils(a, t, 0, 0)
    brows(a, t, 0)
    a.mouth("smile", t)
    return t + dur


def travel(a, t, dx, d=None):
    d = d or (1 if dx > 0 else -1)
    if a.view not in ("3q", "side") or a.dir != d:
        t = a.turn("3q", d, t)
    return t


# ================================================================== animal impressions
@move("lion_roar")
def lion_roar(a, t):
    t = front(a, t)
    body(a, t, 0.3, scaleY=0.92)
    both(a, t, 0.3, lambda s: out_pt(a, s, 0.55, -0.15))
    for s in "rl":
        sg = 1 if s == "r" else -1
        a.rot(f"fore-{s}", -50 * sg, t + 0.3, 0.2)
    body(a, t + 0.4, 0.2, "back.out(2)", scaleY=1.06)
    a.mouth("wide", t + 0.4)
    brows(a, t + 0.4, 10)
    shake(a, t + 0.6, 0.7, 4, 0.06)
    return ends(a, t + 1.4)


@move("cat_stretch")
def cat_stretch(a, t):
    t = front(a, t)
    body(a, t, 0.4, scaleY=0.82, scaleX=1.1, rotation=6)
    both(a, t, 0.4, lambda s: out_pt(a, s, 0.6, 0.9))
    eyes_closed(a, t + 0.3)
    a.mouth("o", t + 0.4)
    body(a, t + 1.2, 0.4, scaleY=1.05, scaleX=0.97, rotation=-3)
    arms(a, t + 1.2, 0.4, r=125, l=-125, fr=0, fl=0)
    eyes_closed(a, t + 1.8, False)
    return ends(a, t + 1.9, 0.35)


@move("cat_paws")
def cat_paws(a, t, n=4):
    t = front(a, t)
    both(a, t, 0.25, lambda s: mid_pt(a, s, 1.6, 0.05))
    for i in range(n):
        s = "r" if i % 2 == 0 else "l"
        hands_to(a, t + 0.3 + i * 0.3, 0.15, {s: mid_pt(a, s, 1.9, -0.15)}, "power2.out")
        hands_to(a, t + 0.45 + i * 0.3, 0.15, {s: mid_pt(a, s, 1.6, 0.05)})
    a.mouth("o", t)
    a.rot("head", 8, t, 0.3)
    return ends(a, t + 0.4 + n * 0.3)


@move("dog_paws")
def dog_paws(a, t, dur=1.4):
    t = front(a, t)
    both(a, t, 0.25, lambda s: mid_pt(a, s, 1.6, 0.1))
    a.mouth("open", t)
    for i in range(int(dur / 0.16)):
        a.mouth("open" if i % 2 == 0 else "wide", t + 0.25 + i * 0.16)
        body(a, t + 0.25 + i * 0.16, 0.16, y=-6 if i % 2 == 0 else 0)
    return ends(a, t + 0.3 + dur)


@move("bunny_nose")
def bunny_nose(a, t, dur=1.2):
    t = front(a, t)
    hx, hy, hrx, hry = land(a)["head"]
    for s in "rl":
        reach(a, s, t, [(0, (cx(a) + screen(a, s) * hrx * 0.45, hy - hry * 1.1), 0.25, "back.out(1.6)")], hold=dur, face=True)
    for i in range(int(dur / 0.1)):
        a.rot("head", 3 if i % 2 == 0 else -1, t + 0.25 + i * 0.1, 0.1)
    a.mouth("o", t + 0.25)
    return ends(a, t + 0.55 + dur)


@move("snake_slither")
def snake_slither(a, t, n=6):
    t = front(a, t)
    both(a, t, 0.3, lambda s: mid_pt(a, s, 0.8, 0.38))     # palms together in front of the chest, the snake's head
    for i in range(n):
        k = 1 if i % 2 == 0 else -1
        body(a, t + 0.3 + i * 0.3, 0.3, skewX=10 * k, x=12 * k)
        both(a, t + 0.3 + i * 0.3, 0.3, lambda s, k=k: (mid_pt(a, s, 0.8, 0.38)[0] + 18 * k, mid_pt(a, s, 0.8, 0.38)[1]))
    a.mouth("o", t)
    return ends(a, t + 0.3 + n * 0.3)


@move("fish_swim")
def fish_swim(a, t, dur=1.6):
    t = front(a, t)
    fin = lambda s, k: (cx(a) + screen(a, s) * hr(a) * (1.7 if k else 1.35), S(a, s)[1] + R(a, s) * (0.62 if k else 0.78))
    both(a, t, 0.25, lambda s: fin(s, 0))     # hands as little fins by the hips
    a.mouth("o", t + 0.2)
    for i in range(int(dur / 0.3)):
        a.mouth("o" if i % 2 == 0 else "smile", t + 0.25 + i * 0.3)
        both(a, t + 0.25 + i * 0.3, 0.15, lambda s: fin(s, 1))
        both(a, t + 0.4 + i * 0.3, 0.15, lambda s: fin(s, 0))
        body(a, t + 0.25 + i * 0.3, 0.3, x=14 if i % 2 == 0 else -14, skewX=5 if i % 2 == 0 else -5)
    return ends(a, t + 0.3 + dur)


@move("crab_walk")
def crab_walk(a, t, dx=320, n=6):
    t = front(a, t)
    for s in "rl":
        sg = 1 if s == "r" else -1
        arms(a, t, 0.25, **{s: 100 * sg, f"f{s}": 90 * sg})
    step = 0.3
    for i in range(n):
        k = 1 if i % 2 == 0 else -1
        legs_front(a, t + 0.25 + i * step, "r" if k > 0 else "l", 22, step / 2)
        legs_front(a, t + 0.25 + i * step + step / 2, "r" if k > 0 else "l", 0, step / 2, "sine.in")
        body(a, t + 0.25 + i * step, step, rotation=5 * k, scaleY=0.92)
        for s in "rl":
            a.rot(f"fore-{s}", (70 if i % 2 == 0 else 100) * (1 if s == "r" else -1), t + 0.25 + i * step, step)
    slide(a, t + 0.25, a.x + dx, n * step, "none")
    return ends(a, t + 0.25 + n * step)


@move("duck_walk")
def duck_walk(a, t, dx=300, n=6):
    t = front(a, t)
    both(a, t, 0.25, lambda s: (S(a, s)[0] - screen(a, s) * hr(a) * 0.3, S(a, s)[1] + hr(a) * 0.9))
    step = 0.3
    for i in range(n):
        k = 1 if i % 2 == 0 else -1
        body(a, t + 0.25 + i * step, step, rotation=8 * k, scaleY=0.9)
        legs_front(a, t + 0.25 + i * step, "r" if k > 0 else "l", 14, step / 2)
        legs_front(a, t + 0.25 + i * step + step / 2, "r" if k > 0 else "l", 0, step / 2, "sine.in")
        for s in "rl":
            a.rot(f"arm-{s}", M._map(a, (30 if i % 2 == 0 else 6) * (1 if s == "r" else -1)) + rig4.ik(a.mod, a.view, s, S(a, s)[0] - screen(a, s) * hr(a) * 0.3, S(a, s)[1] + hr(a) * 0.9)[0],
                  t + 0.25 + i * step, step)
    slide(a, t + 0.25, a.x + dx, n * step, "none")
    a.mouth("o", t)
    return ends(a, t + 0.25 + n * step)


@move("horse_gallop")
def horse_gallop(a, t, dx=520, n=5):
    t = travel(a, t, dx)
    both(a, t, 0.2, lambda s: mid_pt(a, s, 1.8, 0.3))
    for i in range(n):
        tt = t + 0.2 + i * 0.4
        hop(a, tt, 60, 0.4)
        legs_front(a, tt, "r", 40, 0.15)
        legs_front(a, tt + 0.1, "l", 30, 0.15)
        legs_front(a, tt + 0.25, "r", 0, 0.15)
        legs_front(a, tt + 0.3, "l", 0, 0.1)
    slide(a, t + 0.2, a.x + dx, n * 0.4, "none")
    a.mouth("wide", t)
    return ends(a, t + 0.2 + n * 0.4)


@move("cow_moo")
def cow_moo(a, t):
    t = front(a, t)
    hx, hy, hrx, hry = land(a)["head"]
    for s in "rl":
        reach(a, s, t, [(0, (cx(a) + screen(a, s) * (hrx + hr(a)), hy - hry * 0.7), 0.25, "power2.out")], hold=1.0, face=True)
    a.mouth("o", t + 0.3)
    a.rot("head", -10, t + 0.3, 0.4)
    body(a, t + 0.3, 0.4, scaleY=1.04)
    return ends(a, t + 1.5)


@move("sheep_baa")
def sheep_baa(a, t):
    t = front(a, t)
    a.rot("head", -10, t, 0.2)          # chin up for a big baa-aa-aa
    for i in range(6):
        a.mouth("wide" if i % 2 == 0 else "o", t + 0.2 + i * 0.12)
        a.rot("head", -10 + (5 if i % 2 == 0 else -5), t + 0.2 + i * 0.12, 0.12)
        body(a, t + 0.2 + i * 0.12, 0.12, x=5 if i % 2 == 0 else -5)
    return ends(a, t + 1.0)


@move("pig_snort")
def pig_snort(a, t, n=3):
    t = front(a, t)
    nz = land(a)["nose"]
    if rig4.name(a.mod) == "grandpa4":
        both(a, t, 0.2, lambda s: (cx(a) + screen(a, s) * hr(a) * 0.9, land(a)["tummy"][1]))
        a.rot("head", -10, t, 0.2)
    else:
        reach(a, "r", t, [(0, (nz[0] + screen(a, "r") * 4, nz[1] + 4), 0.2, "power2.out")], hold=n * 0.3 + 0.2, face=True)
    for i in range(n):
        body(a, t + 0.3 + i * 0.3, 0.1, y=-10)
        body(a, t + 0.4 + i * 0.3, 0.2, y=0)
        a.mouth("o", t + 0.3 + i * 0.3)
        a.mouth("smile", t + 0.45 + i * 0.3)
    return ends(a, t + 0.7 + n * 0.3)


@move("owl_hoot")
def owl_hoot(a, t):
    t = front(a, t)
    hands_to(a, t, 0.25, {s: (S(a, s)[0] - screen(a, s) * hr(a) * 0.3, S(a, s)[1] + hr(a) * 0.9) for s in "rl"})
    for i, (ang, px) in enumerate(((-14, -9), (14, 9), (0, 0))):
        a.rot("head", ang, t + 0.3 + i * 0.5, 0.3)
        pupils(a, t + 0.3 + i * 0.5, px, 0)
    a.mouth("o", t + 0.4)
    eyes_closed(a, t + 1.6)
    eyes_closed(a, t + 1.75, False)
    return ends(a, t + 1.8)


@move("frog_ribbit")
def frog_ribbit(a, t):
    t = front(a, t)
    body(a, t, 0.25, scaleY=0.78, scaleX=1.12)
    both(a, t, 0.25, lambda s: out_pt(a, s, 0.3, 0.85))
    a.mouth("wide", t + 0.3)
    body(a, t + 0.3, 0.1, scaleX=1.16)
    body(a, t + 0.4, 0.1, scaleX=1.12)
    a.mouth("smile", t + 0.6)
    a.mouth("wide", t + 0.8)
    body(a, t + 0.8, 0.1, scaleX=1.16)
    return ends(a, t + 1.1)


@move("bee_buzz")
def bee_buzz(a, t, dur=1.6):
    t = front(a, t)
    arms(a, t, 0.2, r=70, l=-70, fr=-20, fl=20)
    for i in range(int(dur / 0.06)):
        k = 1 if i % 2 == 0 else -1
        arms(a, t + 0.2 + i * 0.06, 0.06, r=70 + 6 * k, l=-70 - 6 * k)
    for i in range(int(dur / 0.4)):
        body(a, t + 0.2 + i * 0.4, 0.4, x=24 * math.sin(i * 1.7), y=-14 * abs(math.cos(i * 1.3)))
    a.mouth("o", t)
    return ends(a, t + 0.3 + dur)


@move("elephant_stomp")
def elephant_stomp(a, t):
    t2 = M.MOVES["elephant"](a, t, 2, 0.6)
    return M.MOVES["stomp"](a, t2, 2, 0.5)


@move("monkey_swing")
def monkey_swing(a, t):
    t = front(a, t)
    arms(a, t, 0.25, r=125, l=-125, fr=-30, fl=30)
    for i in range(4):
        body(a, t + 0.25 + i * 0.5, 0.5, rotation=12 if i % 2 == 0 else -12, y=-20)
    a.mouth("wide", t)
    return ends(a, t + 2.3)


@move("dinosaur_stomp")
def dinosaur_stomp(a, t, n=4):
    t = front(a, t)
    for s in "rl":
        sg = 1 if s == "r" else -1
        arms(a, t, 0.25, **{s: 30 * sg, f"f{s}": -110 * sg})
    brows(a, t, 8)
    a.mouth("wide", t)
    for i in range(n):
        s = "r" if i % 2 == 0 else "l"
        tt = t + 0.25 + i * 0.55
        legs_front(a, tt, s, 50, 0.2, "power2.out")
        legs_front(a, tt + 0.2, s, 0, 0.1, "power3.in")
        body(a, tt + 0.3, 0.06, scaleY=0.93, scaleX=1.05, rotation=6 if s == "r" else -6)
        body(a, tt + 0.36, 0.2, scaleY=1, scaleX=1)
    return ends(a, t + 0.3 + n * 0.55)


@move("penguin_slide")
def penguin_slide(a, t, dx=420):
    t = front(a, t)
    arms(a, t, 0.2, r=20, l=-20, fr=-25, fl=25)
    body(a, t + 0.2, 0.2, rotation=-10 if dx > 0 else 10, scaleY=0.92)
    slide(a, t + 0.2, a.x + dx, 1.0, "power2.out")
    a.mouth("wide", t + 0.2)
    return ends(a, t + 1.3)


@move("bird_peck")
def bird_peck(a, t, n=4):
    t = front(a, t)
    hands_to(a, t, 0.2, {s: (S(a, s)[0] - screen(a, s) * hr(a) * 0.3, S(a, s)[1] + hr(a) * 0.9) for s in "rl"})
    for i in range(n):
        a.rot("head", 18, t + 0.25 + i * 0.3, 0.12, "power2.in")
        a.rot("head", 0, t + 0.37 + i * 0.3, 0.18)
        body(a, t + 0.25 + i * 0.3, 0.12, rotation=6)
        body(a, t + 0.37 + i * 0.3, 0.18, rotation=0)
    return ends(a, t + 0.4 + n * 0.3)


# ================================================================== walk styles (side view gait variants)
def _gait(a, t, dx, cycle, A, K, sf, lean, arm_a, e0, e1, flight=0, arms_on=True, d=None):
    d = d or (1 if dx > 0 else -1)
    a._x0()
    if a.view != "side" or a.dir != d:
        t = a.turn("side", d, t)
    return a._gait(t, a.x + dx, cycle, A, K, sf, lean, arm_a, e0, e1, flight, arms=arms_on)


@move("stroll")
def stroll(a, t, dx=400):
    return _gait(a, t, dx, 0.7, 24, 45, 0.55, 1, 18, 8, 20)


@move("hurry")
def hurry(a, t, dx=600):
    return _gait(a, t, dx, 0.42, 34, 75, 0.48, 6, 38, 30, 60)


@move("sneak")
def sneak(a, t, dx=360):
    for s in "rl":
        a.rot(f"arm-{s}", -40, t + 0.2, 0.3, view="side")
        a.rot(f"fore-{s}", -80, t + 0.2, 0.3, view="side")
    a.all({"scaleY": 0.9}, t, 0.3)
    end = _gait(a, t, dx, 0.8, 22, 70, 0.6, 8, 0, 0, 0, arms_on=False)
    return ends(a, end)


@move("jog")
def jog(a, t, dx=600):
    return _gait(a, t, dx, 0.46, 30, 90, 0.42, 5, 34, 60, 85, 8)


@move("sprint")
def sprint(a, t, dx=900):
    return _gait(a, t, dx, 0.3, 46, 115, 0.34, 13, 52, 70, 78, 22)


@move("proud_march")
def proud_march(a, t, dx=420):
    a.all({"scaleY": 1.04}, t, 0.2)
    end = _gait(a, t, dx, 0.6, 30, 70, 0.5, -3, 42, 0, 6)
    a.all({"scaleY": 1}, end, 0.2)
    return end + 0.2


@move("sad_walk")
def sad_walk(a, t, dx=360):
    a.rot("head", 14, t + 0.2, 0.4, view="side")
    brows(a, t, 6)
    a.mouth("o", t)
    end = _gait(a, t, dx, 0.9, 18, 35, 0.6, 4, 8, 6, 10)
    return ends(a, end)


@move("happy_bounce_walk")
def happy_bounce_walk(a, t, dx=420):
    a.mouth("wide", t)
    end = _gait(a, t, dx, 0.45, 30, 80, 0.45, 2, 40, 20, 50, 18)
    a.mouth("smile", end)
    return end


@move("walk_backward")
def walk_backward(a, t, dx=-300):
    d = -1 if dx < 0 else 1
    t = side_view(a, t, -d)
    a._x0()
    n = 6
    step = 0.4
    for i in range(n):
        s, o = ("r", "l") if i % 2 == 0 else ("l", "r")
        tt = t + i * step
        a.rot(f"leg-{s}", 18, tt, step / 2)
        a.rot(f"shin-{s}", 40, tt, step / 2)
        a.rot(f"leg-{s}", 0, tt + step / 2, step / 2)
        a.rot(f"shin-{s}", 0, tt + step / 2, step / 2)
        a.all({"y": -6 if i % 2 == 0 else 0}, tt, step)
    slide(a, t, a.x + dx, n * step, "none")
    pupils(a, t, -6, 0)
    return ends(a, t + n * step)


@move("gallop_skip")
def gallop_skip(a, t, dx=560):
    return M.MOVES["skip"](a, t, dx=dx, n=5, step=0.36)


@move("tip_tap_walk")
def tip_tap_walk(a, t, dx=320):
    end = _gait(a, t, dx, 0.5, 18, 60, 0.5, -2, 14, 10, 20)
    return end


@move("baby_crawl")
def baby_crawl(a, t, dx=300):
    """down on hands and knees: folded over, hands patting the floor in turn while shuffling along"""
    t = front(a, t)
    dep = a.fold_limit()
    a.fold(dep, t, 0.35, "power2.out")
    a.rot("head", -6, t, 0.35)          # chin up, looking ahead
    floor = land(a)["toe"] - 14 - dep      # the arms ride down with the fold
    n, step = 6, 0.35
    for s in "rl":
        sg = screen(a, s)
        base = (cx(a) + sg * hr(a) * 1.25, floor)
        up = (cx(a) + sg * hr(a) * 1.45, floor - 34)
        keys = [(0, base, 0.35, "power2.out")]
        for i in range(n):
            if (i % 2 == 0) == (s == "r"):
                keys += [(0.35 + i * step, up, step / 2, "sine.out"), (0.35 + i * step + step / 2, base, step / 2, "sine.in")]
        reach(a, s, t, keys, hold=0.05)
    for i in range(n):
        body(a, t + 0.35 + i * step, step, skewX=4 if i % 2 == 0 else -4)
    slide(a, t + 0.35, a.x + dx, n * step, "none")
    a.mouth("wide", t + 0.35)
    body(a, t + 0.4 + n * step, 0.4, "back.out(2)", scaleY=1, scaleX=1, skewX=0)
    a.rot("head", 0, t + 0.4 + n * step, 0.3)
    a.mouth("smile", t + 0.4 + n * step)
    return t + 0.8 + n * step


# ================================================================== playground
@move("swing_pump")
def swing_pump(a, t, n=3):
    """on a swing: hands up holding the ropes, legs kick out going up and tuck coming back"""
    t = front(a, t)
    arms(a, t, 0.25, r=140, l=-140, fr=14, fl=-14)
    body(a, t, 0.25, y=-24)
    for i in range(n):
        tt = t + 0.25 + i * 1.0
        body(a, tt, 0.5, "sine.inOut", y=-58, x=26, scaleY=1.02)
        legs_front(a, tt, "r", 46, 0.5, "sine.inOut")
        legs_front(a, tt, "l", 46, 0.5, "sine.inOut")
        a.rot("head", -6, tt, 0.5)
        body(a, tt + 0.5, 0.5, "sine.inOut", y=-24, x=-22, scaleY=1)
        legs_front(a, tt + 0.5, "r", 0, 0.5, "sine.inOut")
        legs_front(a, tt + 0.5, "l", 0, 0.5, "sine.inOut")
        a.rot("head", 4, tt + 0.5, 0.5)
    a.mouth("wide", t)
    return ends(a, t + 0.25 + n * 1.0)


@move("slide_down")
def slide_down(a, t, dx=420):
    t = front(a, t)
    arms(a, t, 0.2, r=140, l=-140, fr=14, fl=-14)          # wheee: hands up
    body(a, t, 0.2, scaleY=0.88, skewX=6 if dx > 0 else -6)
    a.tw("", {"y": -60}, t - 0.01, "set")                    # from the top of a little slide
    a.tw("", {"y": 0, "duration": 0.9, "ease": "power1.in"}, t + 0.2)
    slide(a, t + 0.2, a.x + dx, 0.9, "power1.in")
    a.mouth("wide", t)
    return ends(a, t + 1.2)


@move("seesaw")
def seesaw(a, t, n=3):
    t = front(a, t)
    both(a, t, 0.25, lambda s: mid_pt(a, s, 1.4, 0.45))
    for i in range(n):
        body(a, t + 0.25 + i * 0.9, 0.45, y=-60, scaleY=1.03)
        body(a, t + 0.7 + i * 0.9, 0.45, y=0, scaleY=0.95)
        a.mouth("wide", t + 0.25 + i * 0.9)
        a.mouth("smile", t + 0.7 + i * 0.9)
    return ends(a, t + 0.3 + n * 0.9)


@move("hopscotch")
def hopscotch(a, t, dx=420):
    t = front(a, t)
    seq = (("one", 0), ("two", 1), ("one", 0), ("two", 1))
    n = len(seq)
    for i, (k, _) in enumerate(seq):
        tt = t + i * 0.45
        hop(a, tt, 50, 0.45)
        if k == "one":
            legs_front(a, tt, "l", 50, 0.15)
            legs_front(a, tt + 0.3, "l", 0, 0.15)
            arms(a, tt, 0.2, r=70, l=-70)
        else:
            for s in "rl":
                a.tw(f".vw-{a.view} .p-leg-{s}", {"x": (-14 if s == "r" else 14), "duration": 0.15}, tt)
                a.tw(f".vw-{a.view} .p-leg-{s}", {"x": 0, "duration": 0.15}, tt + 0.3)
            arms(a, tt, 0.2, r=30, l=-30)
    slide(a, t, a.x + dx, n * 0.45, "none")
    return ends(a, t + n * 0.45)


@move("hide_seek_count")
def hide_seek_count(a, t, dur=2.0):
    t2 = M.MOVES["touch_eyes"](a, t, hold=dur)
    a.talk(t + 0.3, t + dur)
    return t2


@move("ring_bell")
def ring_bell(a, t, n=4):
    t = front(a, t)
    p = out_pt(a, "l", 0.3, -0.45)
    reach(a, "l", t, [(0, p, 0.25, "power2.out")] + wiggle_keys(p, (p[0] + screen(a, "l") * 18, p[1] + 6), n * 2, 0.12, t0=0.25))
    a.mouth("wide", t + 0.25)
    return ends(a, t + 0.55 + n * 0.24)


@move("blow_bubbles")
def blow_bubbles(a, t, n=3):
    t = front(a, t)
    m = land(a)["mouth"]
    reach(a, "r", t, [(0, (m[0] + screen(a, "r") * 30, m[1] + 4), 0.25, "power2.out")], hold=n * 0.6, face=True)
    for i in range(n):
        body(a, t + 0.3 + i * 0.6, 0.3, scaleX=1.04, scaleY=0.98)
        body(a, t + 0.6 + i * 0.6, 0.3, scaleX=1, scaleY=1)
        a.mouth("o", t + 0.3 + i * 0.6)
        a.mouth("smile", t + 0.6 + i * 0.6)
    pupils(a, t + 0.3, 6, -6)
    return ends(a, t + 0.6 + n * 0.6)


@move("fly_kite")
def fly_kite(a, t, dur=2.0):
    t = front(a, t)
    p = out_pt(a, "l", 0.45, -0.55)
    reach(a, "l", t, [(0, p, 0.3, "power2.out")] + [(0.3 + i * 0.4, (p[0] + 16 * math.sin(i * 1.3), p[1] + 12 * math.cos(i)), 0.4, "sine.inOut") for i in range(int(dur / 0.4))])
    pupils(a, t, 6 * screen(a, "l"), -8)
    a.rot("head", -8, t, 0.3)
    for i in range(int(dur / 0.6)):
        body(a, t + 0.3 + i * 0.6, 0.6, rotation=4 if i % 2 == 0 else -2)
    a.mouth("wide", t + 0.4)
    return ends(a, t + 0.6 + dur)


@move("build_blocks")
def build_blocks(a, t, n=3):
    t = front(a, t)
    for i in range(n):
        y = 0.55 - 0.2 * i
        tt = t + i * 0.6
        both(a, tt, 0.25, lambda s, y=y: mid_pt(a, s, 2.2, 0.7))
        both(a, tt + 0.25, 0.3, lambda s, y=y: mid_pt(a, s, 2.2, y))
    pupils(a, t, 0, 6)
    a.mouth("wide", t + n * 0.6)
    return ends(a, t + n * 0.6 + 0.2)


# ================================================================== looking / hiding
for _name, _px, _py, _head in (("look_up", 0, -9, -10), ("look_down", 0, 9, 12), ("look_left", -9, 0, 0), ("look_right", 9, 0, 0)):
    def _mk(px, py, head):
        def fn(a, t, hold=0.8):
            t = front(a, t)
            pupils(a, t, px, py, 0.25)
            a.rot("head", head + (-6 if px < 0 else 6 if px > 0 else 0), t, 0.3)
            return ends(a, t + 0.3 + hold)
        return fn
    M.MOVES[_name] = _mk(_px, _py, _head)


@move("peek_out")
def peek_out(a, t):
    """lean out from the side as if peeking round a tree"""
    t = front(a, t)
    body(a, t, 0.35, "power2.out", skewX=7, x=-34)          # lean out from the hip, feet stay put
    a.rot("head", -12, t, 0.35)
    hands_to(a, t, 0.35, {"r": (S(a, "r")[0] - screen(a, "r") * R(a, "r") * 0.35, S(a, "r")[1] + R(a, "r") * 0.25)})   # hand on the tree edge
    pupils(a, t, -8, 0)
    a.mouth("o", t + 0.3)
    body(a, t + 1.0, 0.3, "power2.in", skewX=0, x=0)
    a.rot("head", 0, t + 1.0, 0.3)
    rest_arms(a, t + 1.0, 0.3)
    a.mouth("wide", t + 1.3)
    hop(a, t + 1.3, 40, 0.4)
    return ends(a, t + 1.8)


@move("hide_face")
def hide_face(a, t, hold=1.0):
    t = front(a, t)
    for s in "rl":
        c = _touch_target(a, s, "cheeks")[0]
        reach(a, s, t, [(0, (c[0] - screen(a, s) * 20, c[1] - 10), 0.2, "power2.out")], hold=hold, face=True)
    body(a, t, 0.2, scaleY=0.92)
    eyes_closed(a, t)
    body(a, t + 0.2 + hold, 0.3, scaleY=1)
    eyes_closed(a, t + 0.2 + hold, False)
    return t + 0.5 + hold


@move("search")
def search(a, t, dur=2.0):
    """looking around for something, hand over the eyes, turning left and right"""
    return M.MOVES["look_far"](a, t, dur)


@move("found_it")
def found_it(a, t):
    t = front(a, t)
    a.mouth("o", t)
    brows(a, t, -10, 0.1)
    t2 = M.MOVES["point"](a, t + 0.2, "l", -20, 0.7)
    hop(a, t + 0.2, 50, 0.45)
    a.mouth("wide", t + 0.3)
    return ends(a, t2)


@move("double_take")
def double_take(a, t):
    t = front(a, t)
    pupils(a, t, 8, 0, 0.15)
    a.rot("head", -6, t, 0.15)
    pupils(a, t + 0.3, 0, 0, 0.15)
    a.rot("head", 0, t + 0.3, 0.15)
    pupils(a, t + 0.7, 9, 0, 0.1)
    a.rot("head", -10, t + 0.7, 0.1, "back.out(3)")
    brows(a, t + 0.7, -12, 0.1)
    a.mouth("o", t + 0.7)
    hop(a, t + 0.7, 40, 0.4)
    return ends(a, t + 1.5)


# ================================================================== little reactions
@move("yes_nod")
def yes_nod(a, t):
    a.mouth("wide", t)
    return ends(a, M.MOVES["nod"](a, t, 3, 10, 0.3))


@move("no_shake")
def no_shake(a, t):
    a.mouth("o", t)
    return ends(a, M.MOVES["shake_head"](a, t, 4, 0.22))


@move("thumbs_up")
def thumbs_up(a, t, hold=0.9):
    t = front(a, t)
    hands_to(a, t, 0.2, {"l": out_pt(a, "l", 0.35, 0.05)}, "back.out(2)")
    a.mouth("wide", t)
    eyes_closed(a, t + 0.2)
    eyes_closed(a, t + 0.4, False)
    hop(a, t, 20, 0.35)
    return ends(a, t + 0.2 + hold)


@move("wink")
def wink(a, t):
    t = front(a, t)
    a.tw(".vw-front .p-eye:first-of-type .p-lid, .vw-3q .p-eye:first-of-type .p-lid", {"scaleY": 1, "transformOrigin": "50% 0%", "duration": 0.08}, t)
    a.tw(".vw-front .p-eye:first-of-type .p-lid, .vw-3q .p-eye:first-of-type .p-lid", {"scaleY": 0.001, "transformOrigin": "50% 0%", "duration": 0.1}, t + 0.35)
    a.rot("head", -5, t, 0.15)
    a.mouth("wide", t)
    return ends(a, t + 0.6)


@move("yummy")
def yummy(a, t):
    t2 = M.MOVES["hungry"](a, t, 2)
    a.mouth("wide", t2 - 0.3)
    return t2


@move("phew")
def phew(a, t):
    t = front(a, t)
    hx, hy, hrx, hry = land(a)["head"]
    reach(a, "r", t, [(0, (cx(a) + screen(a, "r") * hrx * 0.3, hy - hry * 0.75), 0.2, "power2.out"), (0.3, (cx(a) - screen(a, "r") * hrx * 0.3, hy - hry * 0.75), 0.4, "sine.inOut")], face=True)
    a.mouth("o", t)
    body(a, t + 0.7, 0.3, scaleY=0.94)
    eyes_closed(a, t + 0.7)
    eyes_closed(a, t + 1.1, False)
    return ends(a, t + 1.2)


@move("ouch")
def ouch(a, t):
    t = front(a, t)
    leg = a.mod.PIV[a.view]["leg-l"]
    legs_front(a, t, "l", 50, 0.15)
    hands_to(a, t, 0.2, {s: (leg[0], land(a)["knee"] - 50) for s in "rl"})
    a.mouth("o", t)
    brows(a, t, 8)
    for i in range(5):
        hop(a, t + 0.2 + i * 0.25, 18, 0.25)
    legs_front(a, t + 1.45, "l", 0, 0.2)
    return ends(a, t + 1.5)


@move("tickle_laugh")
def tickle_laugh(a, t):
    t = front(a, t)
    hands_to(a, t, 0.15, {s: (S(a, "l" if s == "r" else "r")[0] - screen(a, s) * hr(a) * 0.4, S(a, s)[1] + hr(a) * 1.3) for s in "rl"})
    eyes_closed(a, t)
    a.mouth("wide", t)
    for i in range(10):
        body(a, t + i * 0.1, 0.1, rotation=6 if i % 2 == 0 else -6, y=-6 if i % 2 == 0 else 0)
    eyes_closed(a, t + 1.0, False)
    return ends(a, t + 1.0)


@move("bored")
def bored(a, t, dur=1.6):
    t = front(a, t)
    c = _touch_target(a, "r", "cheeks")[0]
    reach(a, "r", t, [(0, (c[0], c[1] + 40), 0.3, "power2.out")], hold=dur, face=True)
    a.rot("head", 10 * screen(a, "r"), t, 0.4)
    a.tw(".p-lid", {"scaleY": 0.5, "transformOrigin": "50% 0%", "duration": 0.4}, t)
    pupils(a, t, 0, 6)
    a.tw(".p-lid", {"scaleY": 0.001, "transformOrigin": "50% 0%", "duration": 0.2}, t + 0.3 + dur)
    return ends(a, t + 0.55 + dur)


@move("surprise_gift")
def surprise_gift(a, t):
    t = front(a, t)
    both(a, t, 0.3, lambda s: mid_pt(a, s, 2.4, 0.4))
    pupils(a, t, 0, 7)
    both(a, t + 0.7, 0.15, lambda s: out_pt(a, s, 0.7, -0.1), "back.out(3)")
    a.mouth("o", t + 0.7)
    brows(a, t + 0.7, -12, 0.1)
    hop(a, t + 0.7, 60, 0.45)
    a.mouth("wide", t + 1.0)
    return ends(a, t + 1.6)


# ================================================================== grown-ups (work for everyone)
@move("carry_box")
def carry_box(a, t, dx=360):
    for v in ALL:
        for s in "rl":
            a.rot(f"arm-{s}", (-55 if v == "side" else (40 if s == "r" else -40) * (-1 if v == "back" else 1)), t, 0.3, view=v)
            a.rot(f"fore-{s}", (-60 if v == "side" else (-80 if s == "r" else 80) * (-1 if v == "back" else 1)), t, 0.3, view=v)
    end = _gait(a, t + 0.3, dx, 0.6, 24, 50, 0.55, -3, 0, 0, 0, arms_on=False)
    rest_arms(a, end, 0.3, ALL)
    return end + 0.3


@move("cane_walk")
def cane_walk(a, t, dx=320):
    a.rot("arm-r", 30, t, 0.3, view="side")
    a.rot("fore-r", -20, t, 0.3, view="side")
    end = _gait(a, t + 0.2, dx, 0.8, 20, 40, 0.6, 6, 0, 0, 0, arms_on=False)
    a.rot("arm-r", 0, end, 0.3, view="side")
    a.rot("fore-r", 0, end, 0.3, view="side")
    return end + 0.3


@move("phone_call")
def phone_call(a, t, dur=2.0):
    t = front(a, t)
    e = _touch_target(a, "r", "ears")[0]
    reach(a, "r", t, [(0, (e[0], e[1] + 10), 0.25, "power2.out")], hold=dur, face=True)
    a.talk(t + 0.3, t + dur)
    for i in range(int(dur / 0.8)):
        a.rot("head", 6 if i % 2 == 0 else -2, t + 0.3 + i * 0.8, 0.8)
    return ends(a, t + 0.55 + dur)


@move("rub_back")
def rub_back(a, t, dur=1.2):
    t = front(a, t)
    hands_to(a, t, 0.25, {s: _touch_target(a, s, "hips")[0] for s in "rl"})
    body(a, t + 0.25, 0.4, rotation=-6, scaleY=1.02)
    eyes_closed(a, t + 0.3)
    a.mouth("o", t + 0.3)
    for i in range(int(dur / 0.3)):
        body(a, t + 0.65 + i * 0.3, 0.3, rotation=-6 if i % 2 == 0 else -3)
    eyes_closed(a, t + 0.65 + dur, False)
    return ends(a, t + 0.7 + dur)


@move("stir_cook")
def stir_cook(a, t):
    return M.MOVES["stir_pot"](a, t, 4)


@move("pour")
def pour(a, t):
    t = front(a, t)
    p = out_pt(a, "l", 0.55, 0.15)
    reach(a, "l", t, [(0, p, 0.3, "power2.out"), (0.4, (p[0] - screen(a, "l") * 20, p[1] + 30), 0.5, "sine.inOut")], hold=0.5)
    pupils(a, t, 6 * screen(a, "l"), 6)
    return ends(a, t + 1.5)


@move("check_watch")
def check_watch(a, t):
    t = front(a, t)
    hands_to(a, t, 0.25, {"l": chest(a, "l", hr(a) * 0.6, 10)})
    pupils(a, t, 4 * screen(a, "l"), 8)
    a.rot("head", 8, t, 0.25)
    a.mouth("o", t + 0.5)
    brows(a, t + 0.5, -8)
    return ends(a, t + 1.3)


@move("clap_proud")
def clap_proud(a, t):
    t2 = M.clap_seq(a, [(t + 0.5 + i * 0.4, "mid") for i in range(3)], t)
    a.mouth("wide", t)
    eyes_closed(a, t + 0.4)
    eyes_closed(a, t2 - 0.2, False)
    return t2


@move("pat_head")
def pat_head(a, t, n=3):
    """patting someone short on the head (hand out low to the side)"""
    t = front(a, t)
    p = out_pt(a, "l", 0.78, 0.62)          # down at the height of a little one's head
    reach(a, "l", t, [(0, p, 0.25, "power2.out")] + wiggle_keys(p, (p[0], p[1] + 16), n * 2, 0.18, t0=0.25))
    pupils(a, t, 7 * screen(a, "l"), 7)
    a.rot("head", 8, t, 0.3)
    return ends(a, t + 0.5 + n * 0.36)


@move("pick_up")
def pick_up(a, t):
    t = front(a, t)
    body(a, t, 0.35, "power2.out", scaleY=0.82, scaleX=1.05)
    both(a, t, 0.35, lambda s: out_pt(a, s, 0.35, 0.95))
    body(a, t + 0.6, 0.45, scaleY=1, scaleX=1)
    both(a, t + 0.6, 0.45, lambda s: mid_pt(a, s, 1.6, 0.35))
    a.mouth("wide", t + 1.0)
    return ends(a, t + 1.6)


@move("garden_dig")
def garden_dig(a, t):
    return M.MOVES["dig"](a, t, 3)


@move("fishing")
def fishing(a, t, dur=2.0):
    """holding a rod out in front, waiting ... a bite! pull up"""
    t = front(a, t)
    lo = {"l": out_pt(a, "l", 0.75, 0.2), "r": mid_pt(a, "l", 0.6, 0.45)}
    hi = {"l": out_pt(a, "l", 0.6, -0.35), "r": mid_pt(a, "l", 0.6, 0.15)}
    hands_to(a, t, 0.3, lo)
    for i in range(int(dur / 0.5)):
        body(a, t + 0.3 + i * 0.5, 0.5, rotation=2 if i % 2 == 0 else 0)
    pupils(a, t, 7 * screen(a, "l"), 4)
    hands_to(a, t + 0.3 + dur, 0.2, hi, "power3.out")
    body(a, t + 0.3 + dur, 0.2, rotation=-5 * screen(a, "l"))
    a.mouth("wide", t + 0.3 + dur)
    hop(a, t + 0.3 + dur, 30, 0.4)
    return ends(a, t + 0.9 + dur)


@move("read_newspaper")
def read_newspaper(a, t, dur=2.0):
    return M.MOVES["read_book"](a, t, dur)


@move("sip_tea")
def sip_tea(a, t):
    return M.MOVES["drink"](a, t, 1.0)


# ================================================================== counting / teaching
@move("count_up")
def count_up(a, t, n=5):
    t = front(a, t)
    for i in range(n):
        s = "l" if i < 3 else "r"
        p = out_pt(a, s, 0.4, -0.25)
        hands_to(a, t + i * 0.45, 0.2, {s: p}, "back.out(2)")
        a.mouth("wide" if i % 2 == 0 else "open", t + i * 0.45)
        hop(a, t + i * 0.45, 14, 0.3)
    return ends(a, t + n * 0.45 + 0.3)


@move("big_small")
def big_small(a, t):
    t = front(a, t)
    both(a, t, 0.3, lambda s: out_pt(a, s, 0.95, -0.1))
    body(a, t, 0.3, scaleY=1.05)
    a.mouth("wide", t)
    both(a, t + 0.9, 0.3, lambda s: mid_pt(a, s, 0.8, 0.35))
    body(a, t + 0.9, 0.3, scaleY=0.9)
    a.mouth("o", t + 0.9)
    return ends(a, t + 1.7)


@move("up_down")
def up_down(a, t):
    t = front(a, t)
    arms(a, t, 0.3, r=125, l=-125, fr=-6, fl=6)
    pupils(a, t, 0, -8)
    both(a, t + 0.9, 0.3, lambda s: out_pt(a, s, 0.3, 0.95))
    body(a, t + 0.9, 0.3, scaleY=0.88)
    pupils(a, t + 0.9, 0, 8)
    return ends(a, t + 1.7)


@move("left_right")
def left_right(a, t):
    t = front(a, t)
    hands_to(a, t, 0.3, {"l": out_pt(a, "l", 0.95, 0.0)})
    pupils(a, t, 8 * screen(a, "l"), 0)
    rest_arms(a, t + 0.8, 0.2)
    hands_to(a, t + 0.9, 0.3, {"r": out_pt(a, "r", 0.95, 0.0)})
    pupils(a, t + 0.9, 8 * screen(a, "r"), 0)
    return ends(a, t + 1.7)


@move("fast_slow")
def fast_slow(a, t):
    t = front(a, t)
    for i in range(8):
        arms(a, t + i * 0.1, 0.1, r=60 if i % 2 == 0 else 20, l=-20 if i % 2 == 0 else -60)
    for i in range(3):
        arms(a, t + 0.8 + i * 0.6, 0.6, r=60 if i % 2 == 0 else 20, l=-20 if i % 2 == 0 else -60)
    eyes_closed(a, t + 0.9)
    eyes_closed(a, t + 2.5, False)
    return ends(a, t + 2.6)


@move("loud_quiet")
def loud_quiet(a, t):
    t2 = M.MOVES["call_out"](a, t, 0.8)
    return M.MOVES["shh"](a, t2, 0.8)


@move("open_arms_welcome")
def open_arms_welcome(a, t, hold=1.0):
    t = front(a, t)
    both(a, t, 0.35, lambda s: out_pt(a, s, 0.85, -0.05), "back.out(1.6)")
    a.mouth("wide", t)
    body(a, t, 0.35, scaleY=1.03)
    return ends(a, t + 0.35 + hold)
