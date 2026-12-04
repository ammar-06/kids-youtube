"""Move library batch 3: nursery-rhyme / action-song gestures, sports, jobs, nature and weather mimes, vehicles.
Registers into moves4.MOVES. Every move: fn(actor, t, **kw) -> end time.
"""
import math
import rig4
import moves4 as M
from moves4 import move, arms, rest_arms, body, front, geo, cx, screen, hr, hands_to, hop, slide, eyes_closed, brows, pupils, legs_front, spin_views, _touch_target
from moves4b import reach, land, wiggle_keys, shake, side_view, chest


def S(a, s):
    return geo(a, s)["S"]


def R(a, s):
    return rig4.reach(geo(a, s))


def out_pt(a, s, fx, fy):
    sx, sy = S(a, s)
    return (sx + screen(a, s) * R(a, s) * fx, sy + R(a, s) * fy)


def mid_pt(a, s, gap, fy):
    return (cx(a) + screen(a, s) * hr(a) * gap, S(a, s)[1] + R(a, s) * fy)


def overhead(a, t, dur, hold, spread=0.45, lift=0.9, ease="power2.out"):
    """both hands up over the head (fingertips near each other). On the big-headed kids the real arm cannot get
    above the head and a stretchy one would lie across the face, so they make a tall V beside the head instead.
    Returns the time the arms are back down."""
    hx, hy, hrx, hry = land(a)["head"]
    pts = {s: (cx(a) + screen(a, s) * hr(a) * spread, hy - hry - hr(a) * lift) for s in "rl"}
    if all(rig4.can_reach(a.mod, a.view, s, *pts[s]) for s in "rl"):
        hands_to(a, t, dur, pts, ease)
    else:
        arms(a, t, dur, r=140, l=-140, fr=14, fl=-14, ease=ease)
    rest_arms(a, t + dur + hold, 0.25)
    return t + dur + hold + 0.25


def circle_keys(c, r, n, step, t0=0.0, rx=None, phase=0.0):
    rx = rx or r
    return [(t0 + i * step, (c[0] + rx * math.cos(phase + i * math.pi / 2), c[1] + r * math.sin(phase + i * math.pi / 2)), step, "none") for i in range(n)]


def both(a, t, dur, f, ease="sine.inOut"):
    """hands_to with a function side -> point"""
    hands_to(a, t, dur, {s: f(s) for s in "rl"}, ease)


# ================================================================== action songs
@move("wheels_roll")
def wheels_roll(a, t, n=4, step=0.5):
    """the wheels on the bus go round and round: forearms roll over each other"""
    t = front(a, t)
    for i in range(n * 4):
        ang = i * math.pi / 2
        q = {}
        for s in "rl":
            c = mid_pt(a, s, 0.2, 0.38)
            ph = ang + (0 if s == "r" else math.pi)
            q[s] = (c[0] + 26 * math.cos(ph), c[1] + 22 * math.sin(ph))
        hands_to(a, t + i * step / 4, step / 4, q, "none")
    for i in range(n):
        body(a, t + i * step, step / 2, y=-8)
        body(a, t + i * step + step / 2, step / 2, y=0)
    rest_arms(a, t + n * step, 0.25)
    return t + n * step + 0.25


@move("wipers")
def wipers(a, t, n=6, step=0.35):
    """the wipers on the bus go swish swish swish"""
    t = front(a, t)
    for i in range(n):
        k = 1 if i % 2 == 0 else -1
        for s in "rl":
            sg = 1 if s == "r" else -1
            arms(a, t + i * step, step, **{s: (95 + 25 * k) * sg, f"f{s}": (-40 * k - 30) * sg})
        body(a, t + i * step, step, rotation=3 * k)
    body(a, t + n * step, 0.2, rotation=0)
    rest_arms(a, t + n * step, 0.25)
    return t + n * step + 0.25


@move("horn_beep")
def horn_beep(a, t, n=3):
    """the horn on the bus goes beep beep beep: press the palm forward"""
    t = front(a, t)
    p = mid_pt(a, "r", 1.2, 0.3)
    keys = [(0, p, 0.2, "power2.out")]
    for i in range(n):
        keys += [(0.25 + i * 0.35, (p[0], p[1] + 14), 0.08, "power3.in"), (0.33 + i * 0.35, p, 0.15, "power2.out")]
        body(a, t + 0.25 + i * 0.35, 0.08, scaleY=0.97)
        body(a, t + 0.33 + i * 0.35, 0.15, scaleY=1)
        a.mouth("wide", t + 0.25 + i * 0.35)
        a.mouth("smile", t + 0.4 + i * 0.35)
    reach(a, "r", t, keys)
    return t + 0.5 + n * 0.35


@move("babies_cry")
def babies_cry(a, t, dur=1.4):
    """the babies on the bus go wah wah wah: fists rubbing the eyes"""
    t = front(a, t)
    for s in "rl":
        e = _touch_target(a, s, "eyes")[0]
        reach(a, s, t, [(0, (e[0], e[1] + 16), 0.25, "power2.out")] + wiggle_keys((e[0], e[1] + 16), (e[0] + screen(a, s) * 10, e[1] + 8), int(dur / 0.18), 0.18, t0=0.25), face=True)
    eyes_closed(a, t)
    a.mouth("wide", t + 0.2)
    shake(a, t + 0.3, dur - 0.3, 3, 0.1)
    eyes_closed(a, t + 0.25 + dur, False)
    a.mouth("smile", t + 0.3 + dur)
    return t + 0.5 + dur


@move("parents_shh")
def parents_shh(a, t):
    return M.MOVES["shh"](a, t, 1.2)


@move("spider_climb")
def spider_climb(a, t, n=4, step=0.45):
    """itsy bitsy spider: fingers walk up (hands alternate climbing)"""
    t = front(a, t)
    top = S(a, "r")[1] + R(a, "r") * 0.15      # fingers climb from the tummy up the chest, in front of the body
    bot = S(a, "r")[1] + R(a, "r") * 0.5
    for i in range(n):
        f = i / max(1, n - 1)
        y = bot + (top - bot) * f
        s, o = ("r", "l") if i % 2 == 0 else ("l", "r")
        hands_to(a, t + i * step, step, {s: (cx(a) + screen(a, s) * hr(a) * 1.0, y - 20), o: (cx(a) + screen(a, o) * hr(a) * 1.0, y + 14)})
    pupils(a, t, 0, -6, 0.4)
    rest_arms(a, t + n * step, 0.3)
    pupils(a, t + n * step, 0, 0)
    return t + n * step + 0.3


@move("rain_fingers")
def rain_fingers(a, t, dur=1.4):
    """down came the rain: hands flutter down from high to low"""
    t = front(a, t)
    hi = lambda s: out_pt(a, s, 0.45, -0.5)
    lo = lambda s: out_pt(a, s, 0.5, 0.75)
    hands_to(a, t, 0.25, {s: hi(s) for s in "rl"})
    n = int(dur / 0.14)
    for i in range(n):
        f = (i + 1) / n
        k = 8 if i % 2 == 0 else -8
        hands_to(a, t + 0.25 + i * 0.14, 0.14, {s: (hi(s)[0] + (lo(s)[0] - hi(s)[0]) * f + k, hi(s)[1] + (lo(s)[1] - hi(s)[1]) * f) for s in "rl"}, "none")
    pupils(a, t, 0, -6)
    pupils(a, t + 0.25 + dur, 0, 6, 0.4)
    pupils(a, t + 0.6 + dur, 0, 0)
    rest_arms(a, t + 0.25 + dur, 0.3)
    return t + 0.55 + dur


@move("sun_circle")
def sun_circle(a, t, dur=1.2):
    """out came the sun: arms sweep up and out in a big circle"""
    t = front(a, t)
    arms(a, t, 0.3, r=-20, l=20, fr=-60, fl=60)
    arms(a, t + 0.3, dur * 0.6, r=122, l=-122, fr=-6, fl=6, ease="power2.out")
    body(a, t + 0.3, dur * 0.6, scaleY=1.05)
    a.mouth("wide", t + 0.4)
    rest_arms(a, t + 0.3 + dur, 0.4)
    body(a, t + 0.3 + dur, 0.4, scaleY=1)
    a.mouth("smile", t + 0.6 + dur)
    return t + 0.7 + dur


@move("twinkle")
def twinkle(a, t, dur=1.6):
    """twinkle twinkle: hands up, fingers flicker"""
    t = front(a, t)
    arms(a, t, 0.3, r=118, l=-118, fr=-20, fl=20)
    n = int(dur / 0.12)
    for i in range(n):
        k = 1 if i % 2 == 0 else -1
        arms(a, t + 0.3 + i * 0.12, 0.12, fr=-20 + 14 * k, fl=20 + 14 * k)
    pupils(a, t, 0, -8)
    pupils(a, t + 0.3 + dur, 0, 0)
    rest_arms(a, t + 0.3 + dur, 0.35)
    return t + 0.65 + dur


@move("diamond")
def diamond(a, t, hold=1.0):
    """like a diamond in the sky: fingertips meet above the head"""
    t = front(a, t)
    overhead(a, t, 0.3, hold, 0.5, 0.8)
    pupils(a, t, 0, -8)
    body(a, t, 0.3, scaleY=1.04)
    body(a, t + 0.3 + hold, 0.3, scaleY=1)
    pupils(a, t + 0.3 + hold, 0, 0)
    return t + 0.6 + hold


@move("row_boat")
def row_boat(a, t, strokes=3, step=0.9):
    return M.MOVES["row"](a, t, strokes, step)


@move("little_teapot")
def little_teapot(a, t):
    """I'm a little teapot: one hand on the hip (handle), the other out (spout), tip over"""
    t = front(a, t)
    hands_to(a, t, 0.3, {"r": _touch_target(a, "r", "hips")[0]})
    sg = screen(a, "l")
    hands_to(a, t + 0.5, 0.3, {"l": out_pt(a, "l", 0.7, -0.25)})
    a.mouth("wide", t)
    body(a, t + 1.2, 0.6, "power2.inOut", rotation=16 * sg)
    a.mouth("o", t + 1.2)
    body(a, t + 2.2, 0.5, "back.out(2)", rotation=0)
    rest_arms(a, t + 2.4, 0.3)
    a.mouth("smile", t + 2.4)
    return t + 2.7


@move("baby_shark")
def baby_shark(a, t, n=6, step=0.3, size="baby"):
    """chomping hands: baby = fingers, mummy/daddy = whole arms, grandpa = fists"""
    t = front(a, t)
    if size == "baby":
        c = mid_pt(a, "r", 0.0, 0.35)
        hi, lo = (c[0], c[1] - 12), (c[0], c[1] + 6)
        for i in range(n):
            hands_to(a, t + i * step, step / 2, {"r": (hi[0] + 8, hi[1]), "l": (lo[0] - 8, lo[1] + 20)}, "power2.out")
            hands_to(a, t + i * step + step / 2, step / 2, {"r": (hi[0] + 8, hi[1] + 14), "l": (lo[0] - 8, lo[1] + 8)}, "power2.in")
    else:
        for i in range(n):
            arms(a, t + i * step, step / 2, r=90, l=-30, fr=0, fl=-60, ease="power2.out")
            arms(a, t + i * step + step / 2, step / 2, r=40, l=-40, fr=-40, fl=-30, ease="power2.in")
    for i in range(n):
        body(a, t + i * step, step, y=-8 if i % 2 == 0 else 0)
        a.mouth("wide" if i % 2 == 0 else "smile", t + i * step)
    rest_arms(a, t + n * step, 0.25)
    return t + n * step + 0.25


@move("old_macdonald")
def old_macdonald(a, t, n=4, step=0.45):
    """thumbs in the braces, rocking heel to heel (e-i-e-i-o)"""
    t = front(a, t)
    both(a, t, 0.25, lambda s: mid_pt(a, s, 2.4, 0.15))
    for i in range(n):
        body(a, t + 0.25 + i * step, step, rotation=6 if i % 2 == 0 else -6)
        a.mouth("o" if i % 2 else "wide", t + 0.25 + i * step)
    body(a, t + 0.25 + n * step, 0.2, rotation=0)
    rest_arms(a, t + 0.25 + n * step, 0.25)
    a.mouth("smile", t + 0.25 + n * step)
    return t + 0.5 + n * step


@move("if_happy_clap")
def if_happy_clap(a, t):
    """clap clap (if you're happy and you know it)"""
    return M.clap_seq(a, [(t + 0.5, "mid"), (t + 0.85, "mid")], t)


@move("if_happy_stomp")
def if_happy_stomp(a, t):
    return M.MOVES["stomp"](a, t, 2, 0.4)


@move("if_happy_hooray")
def if_happy_hooray(a, t):
    return M.MOVES["cheer"](a, t, 0.9)


@move("open_shut")
def open_shut(a, t, n=4, step=0.4):
    """open shut them: hands spread then fists"""
    t = front(a, t)
    both(a, t, 0.25, lambda s: mid_pt(a, s, 2.2, 0.25))
    for i in range(n):
        k = i % 2 == 0
        arms(a, t + 0.25 + i * step, 0.1, fr=None)
        both(a, t + 0.25 + i * step, 0.12, lambda s, k=k: mid_pt(a, s, 2.8 if k else 1.8, 0.25 if k else 0.3), "power3.out")
    rest_arms(a, t + 0.25 + n * step, 0.25)
    return t + 0.5 + n * step


@move("roly_poly")
def roly_poly(a, t, n=6, step=0.3, up=False):
    """roly poly, up up up: forearms roll over each other, rising (up=True) or sinking"""
    t = front(a, t)
    for i in range(n * 4):
        f = i / (n * 4)
        ang = i * math.pi / 2
        q = {}
        for s in "rl":
            base = mid_pt(a, s, 0.2, (0.5 - 0.6 * f) if up else (0.1 + 0.5 * f))
            ph = ang + (0 if s == "r" else math.pi)
            q[s] = (base[0] + 22 * math.cos(ph), base[1] + 18 * math.sin(ph))
        hands_to(a, t + i * step / 4, step / 4, q, "none")
    body(a, t, n * step, scaleY=1.04 if up else 0.92)
    body(a, t + n * step, 0.3, scaleY=1)
    rest_arms(a, t + n * step, 0.3)
    return t + n * step + 0.3


@move("five_little_ducks")
def five_little_ducks(a, t, n=5, step=0.35):
    """counting on fingers, one at a time (hand held up, bouncing per count)"""
    t = front(a, t)
    g = geo(a, "l")
    p = out_pt(a, "l", 0.35, -0.2)
    reach(a, "l", t, [(0, p, 0.25, "power2.out")] + [(0.25 + i * step, (p[0], p[1] - (8 if i % 2 == 0 else 0)), step, "power2.out") for i in range(n)])
    for i in range(n):
        a.mouth("wide" if i % 2 == 0 else "open", t + 0.25 + i * step)
        a.rot("head", 4 if i % 2 == 0 else -4, t + 0.25 + i * step, step)
    a.rot("head", 0, t + 0.25 + n * step, 0.2)
    a.mouth("smile", t + 0.25 + n * step)
    pupils(a, t, 8 * screen(a, "l"), -4)
    pupils(a, t + 0.25 + n * step, 0, 0)
    return t + 0.5 + n * step


@move("hands_up_high")
def hands_up_high(a, t, hold=0.8):
    t = front(a, t)
    arms(a, t, 0.25, r=138, l=-138, fr=14, fl=-14, ease="back.out(2)")     # a big V: high, and never hidden behind a big head
    body(a, t, 0.25, scaleY=1.05)
    rest_arms(a, t + 0.25 + hold, 0.3)
    body(a, t + 0.25 + hold, 0.3, scaleY=1)
    return t + 0.55 + hold


@move("hands_down_low")
def hands_down_low(a, t, hold=0.8):
    t = front(a, t)
    both(a, t, 0.3, lambda s: out_pt(a, s, 0.3, 0.95))
    body(a, t, 0.3, scaleY=0.9, scaleX=1.04)
    rest_arms(a, t + 0.3 + hold, 0.3)
    body(a, t + 0.3 + hold, 0.3, scaleY=1, scaleX=1)
    return t + 0.6 + hold


@move("tall_small")
def tall_small(a, t):
    t = hands_up_high(a, t, 0.6)
    return hands_down_low(a, t, 0.6)


@move("turn_around")
def turn_around(a, t, dur=1.0):
    t = front(a, t)
    if a.view != "front":
        t = a.turn("front", 1, t)
    spin_views(a, t, dur)
    return t + dur + 0.1


@move("touch_ground")
def touch_ground(a, t, hold=0.6):
    return M.MOVES["touch_toes"](a, t, hold=hold)


@move("rock_baby")
def rock_baby(a, t, n=4, step=0.6):
    """rock-a-bye baby: arms cradle and rock"""
    t = front(a, t)
    for i in range(n):
        k = 1 if i % 2 == 0 else -1
        both(a, t + i * step, step, lambda s, k=k: (mid_pt(a, s, 1.8, 0.45)[0] + 22 * k, mid_pt(a, s, 1.8, 0.45)[1] - (10 if (s == "r") == (k > 0) else 0)))
        body(a, t + i * step, step, rotation=4 * k)
    eyes_closed(a, t + 0.3)
    body(a, t + n * step, 0.3, rotation=0)
    rest_arms(a, t + n * step, 0.3)
    eyes_closed(a, t + n * step, False)
    return t + n * step + 0.3


@move("wash_face")
def wash_face(a, t, n=3):
    t = front(a, t)
    for s in "rl":
        c = _touch_target(a, s, "cheeks")[0]
        keys = []
        for i in range(n * 4):
            ang = i * math.pi / 2 + (0 if s == "r" else math.pi)
            keys.append((i * 0.15, (c[0] + 14 * math.cos(ang), c[1] + 14 * math.sin(ang)), 0.15, "none"))
        reach(a, s, t, keys, face=True)
    eyes_closed(a, t)
    eyes_closed(a, t + n * 0.6 + 0.2, False)
    return t + n * 0.6 + 0.45


@move("put_on_hat")
def put_on_hat(a, t):
    t = front(a, t)
    hx, hy, hrx, hry = land(a)["head"]
    for s in "rl":
        reach(a, s, t, [(0, out_pt(a, s, 0.5, -0.2), 0.25, "power2.out"), (0.35, (cx(a) + screen(a, s) * hrx * 0.75, hy - hry * 0.9), 0.3, "power2.in")], hold=0.3, face=True)
    body(a, t + 0.65, 0.08, scaleY=0.96)
    body(a, t + 0.73, 0.2, scaleY=1)
    a.mouth("wide", t + 0.7)
    a.mouth("smile", t + 1.2)
    return t + 1.35


@move("tie_shoes")
def tie_shoes(a, t, dur=1.4):
    t = front(a, t)
    dep = a.fold_limit()
    a.fold(dep, t, 0.3, "power2.out")          # fold forward over the feet
    a.rot("head", 14, t, 0.3)
    pupils(a, t, 0, 8)
    leg = a.mod.PIV[a.view]["leg-r"][0]
    toe = land(a)["toe"] - 22 - dep          # the arms ride down with the fold: the hands land on the shoe tops
    for s in "rl":
        reach(a, s, t, [(0, (leg + screen(a, s) * 16, toe), 0.3, "power2.out")] + wiggle_keys((leg + screen(a, s) * 16, toe), (leg + screen(a, s) * 30, toe - 14), int(dur / 0.2), 0.2, t0=0.3))
    body(a, t + 0.3 + dur, 0.3, "back.out(2)", scaleY=1, scaleX=1)
    a.rot("head", 0, t + 0.3 + dur, 0.3)
    pupils(a, t + 0.3 + dur, 0, 0)
    return t + 0.85 + dur


@move("count_fingers")
def count_fingers(a, t, n=3):
    return five_little_ducks(a, t, n)


# ================================================================== sports
@move("swim_crawl")
def swim_crawl(a, t, n=4, step=0.55):
    t = front(a, t)
    for i in range(n):
        s, o = ("r", "l") if i % 2 == 0 else ("l", "r")
        sg = 1 if s == "r" else -1
        arms(a, t + i * step, step / 2, **{s: 145 * sg, f"f{s}": 10 * sg}, ease="sine.out")     # reach up over the head
        arms(a, t + i * step + step / 2, step / 2, **{s: 12 * sg, f"f{s}": -8 * sg}, ease="sine.in")   # and pull down to the hip
        a.rot("head", 8 * sg, t + i * step, step)
    a.rot("head", 0, t + n * step, 0.2)
    rest_arms(a, t + n * step, 0.25)
    a.mouth("o", t)
    a.mouth("smile", t + n * step)
    return t + n * step + 0.25


@move("bat_swing")
def bat_swing(a, t):
    t = front(a, t)
    sg = screen(a, "r")
    both(a, t, 0.35, lambda s: (S(a, "r")[0] + sg * R(a, "r") * 0.3 + (0 if s == "r" else -sg * hr(a) * 0.8), S(a, "r")[1] - R(a, "r") * 0.2))
    body(a, t, 0.35, rotation=-5 * sg)
    both(a, t + 0.6, 0.16, lambda s: (cx(a) - sg * R(a, "r") * 0.9 + (0 if s == "r" else sg * hr(a) * 0.8), S(a, "r")[1] + R(a, "r") * 0.35), "power3.in")
    body(a, t + 0.6, 0.16, "power3.in", rotation=8 * sg)
    pupils(a, t + 0.6, -8 * sg, 0)
    body(a, t + 1.0, 0.3, rotation=0)
    rest_arms(a, t + 1.0, 0.3)
    pupils(a, t + 1.0, 0, 0)
    a.mouth("wide", t + 0.7)
    a.mouth("smile", t + 1.2)
    return t + 1.3


@move("shoot_hoop")
def shoot_hoop(a, t):
    t = front(a, t)
    body(a, t, 0.3, "power2.out", scaleY=0.86)
    both(a, t, 0.3, lambda s: mid_pt(a, s, 0.9, -0.25))          # ball held up by the chin
    body(a, t + 0.35, 0.25, "power2.out", y=-90, scaleY=1.05)
    arms(a, t + 0.35, 0.14, r=145, l=-145, fr=12, fl=-12, ease="power2.out")     # release up high, held on the follow-through
    body(a, t + 0.6, 0.3, "power2.in", y=0, scaleY=1)
    pupils(a, t + 0.35, 0, -8)
    rest_arms(a, t + 1.15, 0.3)
    pupils(a, t + 1.3, 0, 0)
    a.mouth("wide", t + 1.0)
    a.mouth("smile", t + 1.45)
    return t + 1.5


@move("bounce_ball")
def bounce_ball(a, t, n=5, step=0.4):
    t = front(a, t)
    p = out_pt(a, "l", 0.35, 0.45)
    keys = [(0, p, 0.2, "power2.out")]
    for i in range(n):
        keys += [(0.2 + i * step, (p[0], p[1] + 24), step / 2, "power2.in"), (0.2 + i * step + step / 2, p, step / 2, "power2.out")]
    reach(a, "l", t, keys)
    pupils(a, t, 6 * screen(a, "l"), 8)
    pupils(a, t + 0.2 + n * step, 0, 0)
    return t + 0.45 + n * step


@move("ski")
def ski(a, t, dur=2.0):
    t = front(a, t)
    body(a, t, 0.3, scaleY=0.88, rotation=0)
    both(a, t, 0.3, lambda s: out_pt(a, s, 0.4, 0.6))
    for i in range(int(dur / 0.5)):
        k = 1 if i % 2 == 0 else -1
        body(a, t + 0.3 + i * 0.5, 0.5, x=26 * k, rotation=5 * k)
    body(a, t + 0.3 + dur, 0.3, x=0, rotation=0, scaleY=1)
    rest_arms(a, t + 0.3 + dur, 0.3)
    a.mouth("wide", t)
    a.mouth("smile", t + dur)
    return t + 0.6 + dur


@move("skate")
def skate(a, t, dx=500, n=4):
    d = 1 if dx > 0 else -1
    t = a.turn("3q", d, t) if (a.view != "3q" or a.dir != d) else t
    step = 0.6
    for i in range(n):
        k = 1 if i % 2 == 0 else -1
        legs_front(a, t + i * step, "r" if k > 0 else "l", 30, step / 2)
        legs_front(a, t + i * step + step / 2, "r" if k > 0 else "l", 0, step / 2, "sine.in")
        body(a, t + i * step, step, rotation=6 * k)
        arms(a, t + i * step, step, r=40 * k + 30, l=40 * k - 30)
    slide(a, t, a.x + dx, n * step, "sine.inOut")
    body(a, t + n * step, 0.3, rotation=0)
    rest_arms(a, t + n * step, 0.3)
    return t + n * step + 0.3


@move("weightlift")
def weightlift(a, t, n=2):
    t = front(a, t)
    for i in range(n):
        tt = t + i * 1.2
        both(a, tt, 0.3, lambda s: mid_pt(a, s, 3.0, 0.5))
        body(a, tt, 0.3, scaleY=0.88)
        arms(a, tt + 0.4, 0.4, r=122, l=-122, fr=-20, fl=20, ease="power2.out")
        body(a, tt + 0.4, 0.4, scaleY=1.03)
        shake(a, tt + 0.8, 0.3, 2)
    rest_arms(a, t + n * 1.2, 0.3)
    body(a, t + n * 1.2, 0.3, scaleY=1)
    brows(a, t, 8)
    brows(a, t + n * 1.2, 0)
    a.mouth("wide", t + 0.4)
    a.mouth("smile", t + n * 1.2)
    return t + n * 1.2 + 0.3


@move("goalkeeper")
def goalkeeper(a, t):
    t = front(a, t)
    sg = screen(a, "l")
    body(a, t, 0.25, scaleY=0.9)
    both(a, t, 0.25, lambda s: out_pt(a, s, 0.6, 0.3))
    body(a, t + 0.5, 0.25, "power2.out", rotation=-22 * sg, x=60 * sg, y=-40)
    arms(a, t + 0.5, 0.25, r=110, l=-120, fr=0, fl=0)
    body(a, t + 0.9, 0.35, "back.out(1.6)", rotation=0, x=0, y=0, scaleY=1)
    rest_arms(a, t + 0.9, 0.35)
    a.mouth("wide", t + 0.5)
    a.mouth("smile", t + 1.2)
    return t + 1.3


@move("cycle")
def cycle(a, t, dur=2.0):
    """pedalling in place: hands on handlebars, knees pumping"""
    t = front(a, t)
    both(a, t, 0.25, lambda s: mid_pt(a, s, 2.2, 0.35))
    st = 0.34
    n = int(dur / st)
    for i in range(n):
        s = "r" if i % 2 == 0 else "l"
        legs_front(a, t + 0.25 + i * st, s, 62, st / 2)
        legs_front(a, t + 0.25 + i * st + st / 2, s, 0, st / 2, "sine.in")
        body(a, t + 0.25 + i * st, st, rotation=3 if i % 2 == 0 else -3, y=-6 if i % 2 == 0 else 0)
    body(a, t + 0.25 + dur, 0.2, rotation=0)
    rest_arms(a, t + 0.25 + dur, 0.25)
    return t + 0.5 + dur


@move("karate")
def karate(a, t):
    t = front(a, t)
    sg = screen(a, "l")
    hands_to(a, t, 0.15, {"l": out_pt(a, "l", 0.95, -0.05), "r": mid_pt(a, "r", 1.0, 0.35)}, "power4.out")
    body(a, t, 0.15, rotation=-4 * sg)
    legs_front(a, t + 0.4, "l", 60, 0.15, "power3.out")
    legs_front(a, t + 0.7, "l", 0, 0.2)
    a.mouth("wide", t)
    brows(a, t, 8)
    body(a, t + 0.9, 0.25, rotation=0)
    rest_arms(a, t + 0.9, 0.25)
    brows(a, t + 0.9, 0)
    a.mouth("smile", t + 1.0)
    return t + 1.15


@move("tennis")
def tennis(a, t):
    t = front(a, t)
    sg = screen(a, "r")
    hands_to(a, t, 0.3, {"r": out_pt(a, "r", 0.85, 0.1)})
    body(a, t, 0.3, rotation=-6 * sg)
    hands_to(a, t + 0.5, 0.18, {"r": (cx(a) - sg * hr(a) * 2.5, S(a, "r")[1] + R(a, "r") * 0.15)}, "power3.in")
    body(a, t + 0.5, 0.18, rotation=8 * sg)
    hop(a, t + 0.55, 30, 0.4)
    body(a, t + 0.9, 0.3, rotation=0)
    rest_arms(a, t + 0.9, 0.3)
    a.mouth("wide", t + 0.6)
    a.mouth("smile", t + 1.0)
    return t + 1.2


# ================================================================== jobs / pretend play
@move("hammer")
def hammer(a, t, n=4, step=0.4):
    t = front(a, t)
    hi = out_pt(a, "r", 0.4, -0.2)
    lo = mid_pt(a, "r", 1.0, 0.55)
    hands_to(a, t, 0.2, {"l": mid_pt(a, "l", 1.5, 0.55)})
    keys = []
    for i in range(n):
        keys += [(i * step, hi, step * 0.55, "power2.out"), (i * step + step * 0.55, lo, step * 0.25, "power3.in")]
        body(a, t + i * step + step * 0.8, 0.05, scaleY=0.97)
        body(a, t + i * step + step * 0.85, 0.12, scaleY=1)
    reach(a, "r", t, keys)
    pupils(a, t, 0, 8)
    a.rot("arm-l", 0, t + n * step, 0.25)
    a.rot("fore-l", 0, t + n * step, 0.25)
    pupils(a, t + n * step, 0, 0)
    return t + n * step + 0.3


@move("saw")
def saw(a, t, n=5, step=0.3):
    t = front(a, t)
    p = mid_pt(a, "r", 2.0, 0.5)
    reach(a, "r", t, [(0, p, 0.2, "power2.out")] + wiggle_keys(p, (p[0] + screen(a, "r") * 50, p[1] - 8), n * 2, step / 2, t0=0.2))
    for i in range(n * 2):
        body(a, t + 0.2 + i * step / 2, step / 2, rotation=2 if i % 2 == 0 else -2)
    body(a, t + 0.2 + n * step, 0.2, rotation=0)
    return t + 0.45 + n * step


@move("chef_taste")
def chef_taste(a, t):
    t = front(a, t)
    m = land(a)["mouth"]
    reach(a, "r", t, [(0, chest(a, "r", 0, 30), 0.25, "power2.out"), (0.5, (m[0] + screen(a, "r") * 10, m[1] + 6), 0.25, "power2.out")], hold=0.4, face=True)
    a.mouth("o", t + 0.75)
    eyes_closed(a, t + 0.85)
    a.rot("head", -6, t + 0.85, 0.2)
    a.mouth("wide", t + 1.3)
    eyes_closed(a, t + 1.4, False)
    a.rot("head", 0, t + 1.4, 0.2)
    hop(a, t + 1.4, 30, 0.4)
    a.mouth("smile", t + 1.8)
    return t + 1.9


@move("doctor_listen")
def doctor_listen(a, t, hold=1.2):
    t = front(a, t)
    for s in "rl":
        e = _touch_target(a, s, "ears")[0]
        reach(a, s, t, [(0, e, 0.25, "power2.out")], hold=hold, face=True)
    pupils(a, t, 6, -6)
    a.rot("head", 6, t, 0.3)
    a.rot("head", 0, t + 0.25 + hold, 0.3)
    pupils(a, t + 0.25 + hold, 0, 0)
    a.mouth("o", t + 0.4)
    a.mouth("smile", t + 0.3 + hold)
    return t + 0.55 + hold


@move("firefighter_hose")
def firefighter_hose(a, t, dur=1.6):
    t = front(a, t)
    sg = screen(a, "l")
    hands_to(a, t, 0.3, {"l": out_pt(a, "l", 0.8, -0.1), "r": mid_pt(a, "l", 0.8, 0.25)})
    for i in range(int(dur / 0.4)):
        k = 1 if i % 2 == 0 else -1
        hands_to(a, t + 0.3 + i * 0.4, 0.4, {"l": out_pt(a, "l", 0.8, -0.1 - 0.15 * k), "r": (mid_pt(a, "l", 0.8, 0.25)[0], mid_pt(a, "l", 0.8, 0.25)[1] - 10 * k)})
    body(a, t + 0.3, 0.3, rotation=-4 * sg)
    shake(a, t + 0.3, dur, 2, 0.08)
    body(a, t + 0.3 + dur, 0.3, rotation=0)
    rest_arms(a, t + 0.3 + dur, 0.3)
    a.mouth("wide", t + 0.3)
    a.mouth("smile", t + 0.3 + dur)
    return t + 0.6 + dur


@move("police_stop")
def police_stop(a, t):
    t = M.MOVES["stop"](a, t, 0.8)
    return M.MOVES["come_here"](a, t, 2)


@move("pilot_wings")
def pilot_wings(a, t, dur=1.6):
    return M.MOVES["airplane"](a, t, dx=0, dur=dur)


@move("farmer_scatter")
def farmer_scatter(a, t, n=4, step=0.4):
    """scattering seed for the chickens"""
    t = front(a, t)
    hands_to(a, t, 0.2, {"l": mid_pt(a, "l", 1.2, 0.45)})
    keys = []
    for i in range(n):
        keys += [(i * step, mid_pt(a, "r", 0.5, 0.45), step * 0.4, "power2.in"), (i * step + step * 0.4, out_pt(a, "r", 0.85, 0.2), step * 0.6, "power2.out")]
    reach(a, "r", t, keys)
    pupils(a, t, 8 * screen(a, "r"), 8)
    a.rot("arm-l", 0, t + n * step, 0.25)
    a.rot("fore-l", 0, t + n * step, 0.25)
    pupils(a, t + n * step, 0, 0)
    return t + n * step + 0.3


@move("painter_roller")
def painter_roller(a, t, n=3, step=0.7):
    t = front(a, t)
    hi = out_pt(a, "l", 0.55, -0.4)
    lo = out_pt(a, "l", 0.55, 0.45)
    keys = [(0, lo, 0.25, "power2.out")]
    for i in range(n):
        keys += [(0.25 + i * step, hi, step / 2, "sine.inOut"), (0.25 + i * step + step / 2, lo, step / 2, "sine.inOut")]
    reach(a, "l", t, keys)
    for i in range(n * 2):
        body(a, t + 0.25 + i * step / 2, step / 2, scaleY=1.04 if i % 2 == 0 else 0.97)
    body(a, t + 0.25 + n * step, 0.2, scaleY=1)
    pupils(a, t, 8 * screen(a, "l"), 0)
    pupils(a, t + 0.25 + n * step, 0, 0)
    return t + 0.5 + n * step


@move("teacher_point")
def teacher_point(a, t, n=3):
    t = front(a, t)
    keys = []
    for i in range(n):
        keys += [(i * 0.6, out_pt(a, "l", 0.85, (-0.45, -0.25, -0.4)[i % 3]), 0.25, "power2.out")]     # tapping words up on the board
    reach(a, "l", t, keys, hold=0.3)
    a.talk(t, t + n * 0.6)
    pupils(a, t, 8 * screen(a, "l"), 0)
    pupils(a, t + n * 0.6 + 0.2, 0, 0)
    return t + n * 0.6 + 0.6


@move("magician")
def magician(a, t):
    """wave a wand ... ta-da!"""
    t = front(a, t)
    p = mid_pt(a, "r", 1.5, 0.3)
    reach(a, "r", t, [(0, p, 0.2, "power2.out")] + [(0.2 + i * 0.1, (p[0] + 14 * math.cos(i * 1.6), p[1] + 10 * math.sin(i * 1.6)), 0.1, "none") for i in range(8)])
    a.mouth("o", t)
    M.MOVES["jazz_hands"](a, t + 1.25, 0.6)
    return t + 2.2


# ================================================================== nature / weather mimes
@move("flower_grow")
def flower_grow(a, t):
    """crouch as a seed, then grow and open like a flower"""
    t = front(a, t)
    body(a, t, 0.4, "power2.out", scaleY=0.7, scaleX=1.1)
    both(a, t, 0.4, lambda s: mid_pt(a, s, 1.0, 0.1))
    eyes_closed(a, t + 0.2)
    body(a, t + 0.8, 0.8, "power1.inOut", scaleY=1.05, scaleX=0.98)
    arms(a, t + 0.8, 0.8, r=118, l=-118, fr=30, fl=-30, ease="power1.inOut")
    eyes_closed(a, t + 1.6, False)
    a.mouth("wide", t + 1.6)
    body(a, t + 2.2, 0.4, scaleY=1, scaleX=1)
    rest_arms(a, t + 2.2, 0.4)
    a.mouth("smile", t + 2.4)
    return t + 2.6


@move("wind_blow")
def wind_blow(a, t, dur=1.6):
    """swaying hard in the wind, arms up"""
    t = front(a, t)
    arms(a, t, 0.3, r=118, l=-118, fr=20, fl=-20)
    for i in range(int(dur / 0.4)):
        k = 1 if i % 2 == 0 else -1
        body(a, t + 0.3 + i * 0.4, 0.4, rotation=12 * k)
        arms(a, t + 0.3 + i * 0.4, 0.4, r=118 + 14 * k, l=-118 + 14 * k)
    body(a, t + 0.3 + dur, 0.3, rotation=0)
    rest_arms(a, t + 0.3 + dur, 0.3)
    a.mouth("o", t)
    a.mouth("smile", t + dur)
    return t + 0.6 + dur


@move("snowflake_fall")
def snowflake_fall(a, t, dur=2.0):
    """twirl slowly down to a crouch like a falling snowflake"""
    t = front(a, t)
    if a.view != "front":
        t = a.turn("front", 1, t)
    arms(a, t, 0.3, r=95, l=-95, fr=-30, fl=30, views=("front", "3q", "side", "back"))
    spin_views(a, t + 0.2, dur * 0.7)
    body(a, t + 0.2, dur, "sine.in", scaleY=0.75, scaleX=1.08)
    body(a, t + 0.2 + dur, 0.4, "back.out(2)", scaleY=1, scaleX=1)
    rest_arms(a, t + 0.2 + dur, 0.3, ("front", "3q", "side", "back"))
    return t + 0.7 + dur


@move("thunder_jump")
def thunder_jump(a, t):
    t = front(a, t)
    body(a, t, 0.1, scaleY=0.9)
    body(a, t + 0.1, 0.15, "power3.out", y=-90, scaleY=1.06)
    arms(a, t + 0.1, 0.12, r=110, l=-110, fr=40, fl=-40, ease="back.out(3)")
    brows(a, t + 0.1, -12, 0.1)
    a.mouth("o", t + 0.1)
    body(a, t + 0.25, 0.25, "power2.in", y=0, scaleY=1)
    shake(a, t + 0.5, 0.5, 4, 0.05)
    rest_arms(a, t + 0.9, 0.3)
    brows(a, t + 0.9, 0)
    a.mouth("smile", t + 1.1)
    return t + 1.2


@move("sun_shine")
def sun_shine(a, t, dur=1.2):
    """face up to the sun, arms open, eyes closed, warm"""
    t = front(a, t)
    arms(a, t, 0.4, r=80, l=-80, fr=-30, fl=30)
    a.rot("head", -8, t, 0.4)
    eyes_closed(a, t + 0.3)
    body(a, t + 0.3, dur, rotation=0, scaleY=1.03)
    rest_arms(a, t + 0.4 + dur, 0.35)
    a.rot("head", 0, t + 0.4 + dur, 0.35)
    body(a, t + 0.4 + dur, 0.35, scaleY=1)
    eyes_closed(a, t + 0.4 + dur, False)
    return t + 0.75 + dur


@move("splash_puddle")
def splash_puddle(a, t, n=3):
    t = front(a, t)
    for i in range(n):
        tt = t + i * 0.55
        hop(a, tt, 70, 0.5)
        arms(a, tt, 0.2, r=70, l=-70, fr=-30, fl=30)
        arms(a, tt + 0.38, 0.12, r=100, l=-100, fr=10, fl=-10, ease="power3.out")
        a.mouth("wide", tt + 0.4)
    rest_arms(a, t + n * 0.55, 0.3)
    a.mouth("smile", t + n * 0.55)
    return t + n * 0.55 + 0.3


@move("catch_snowflake")
def catch_snowflake(a, t):
    t = front(a, t)
    pupils(a, t, 0, -8)
    a.rot("head", -6, t, 0.3)
    m = land(a)["mouth"]
    a.mouth("wide", t + 0.4)
    hop(a, t + 0.5, 30, 0.4)
    a.mouth("o", t + 0.9)
    a.rot("head", 0, t + 1.0, 0.3)
    pupils(a, t + 1.0, 0, 0)
    eyes_closed(a, t + 1.0)
    eyes_closed(a, t + 1.4, False)
    a.mouth("smile", t + 1.4)
    return t + 1.5


@move("tiptoe_quiet")
def tiptoe_quiet(a, t, dx=300):
    t2 = M.MOVES["shh"](a, t, 0.6)
    return M.MOVES["tiptoe"](a, t2, dx=dx)


# ================================================================== vehicles
@move("drive_car")
def drive_car(a, t, dur=2.0):
    t = front(a, t)
    both(a, t, 0.25, lambda s: mid_pt(a, s, 2.3, 0.3))
    for i in range(int(dur / 0.5)):
        k = 1 if i % 2 == 0 else -1
        hands_to(a, t + 0.25 + i * 0.5, 0.5, {"r": (mid_pt(a, "r", 2.3, 0.3)[0], mid_pt(a, "r", 2.3, 0.3)[1] - 14 * k),
                                             "l": (mid_pt(a, "l", 2.3, 0.3)[0], mid_pt(a, "l", 2.3, 0.3)[1] + 14 * k)})
        body(a, t + 0.25 + i * 0.5, 0.5, rotation=4 * k, y=-6 if i % 2 == 0 else 0)
    body(a, t + 0.25 + dur, 0.25, rotation=0, y=0)
    rest_arms(a, t + 0.25 + dur, 0.25)
    a.mouth("wide", t)
    a.mouth("smile", t + dur)
    return t + 0.5 + dur


@move("choo_choo")
def choo_choo(a, t, dx=500, dur=2.0):
    """train: arms pump like wheels while shuffling along"""
    d = 1 if dx > 0 else -1
    t = a.turn("3q", d, t) if (a.view != "3q" or a.dir != d) else t
    n = int(dur / 0.3)
    for i in range(n):
        k = 1 if i % 2 == 0 else -1
        arms(a, t + i * 0.3, 0.3, r=30 * k, l=30 * k, fr=-90, fl=90)
        legs_front(a, t + i * 0.3, "r" if k > 0 else "l", 18, 0.15)
        legs_front(a, t + i * 0.3 + 0.15, "r" if k > 0 else "l", 0, 0.15, "sine.in")
    slide(a, t, a.x + dx, dur, "none")
    a.mouth("o", t)
    a.mouth("wide", t + dur / 2)
    rest_arms(a, t + dur, 0.25)
    a.mouth("smile", t + dur)
    return t + dur + 0.25


@move("toot_toot")
def toot_toot(a, t, n=2):
    """pull the train whistle"""
    t = front(a, t)
    hi = out_pt(a, "l", 0.3, -0.5)
    keys = [(0, hi, 0.25, "power2.out")]
    for i in range(n):
        keys += [(0.3 + i * 0.5, (hi[0], hi[1] + 50), 0.15, "power2.in"), (0.45 + i * 0.5, hi, 0.25, "power2.out")]
        a.mouth("o", t + 0.3 + i * 0.5)
        a.mouth("smile", t + 0.6 + i * 0.5)
    reach(a, "l", t, keys)
    return t + 0.7 + n * 0.5


@move("helicopter")
def helicopter(a, t, turns=2, dur=1.6):
    t = front(a, t)
    if a.view != "front":
        t = a.turn("front", 1, t)
    for v in ("front", "3q", "side", "back"):
        arms(a, t, 0.2, r=90, l=-90, fr=0, fl=0, views=(v,))
    for i in range(turns):
        spin_views(a, t + 0.2 + i * dur / turns, dur / turns)
    body(a, t + 0.2, dur / 2, "sine.out", y=-30)
    body(a, t + 0.2 + dur / 2, dur / 2, "sine.in", y=0)
    rest_arms(a, t + 0.2 + dur, 0.3, ("front", "3q", "side", "back"))
    return t + 0.5 + dur


@move("boat_rock")
def boat_rock(a, t, n=4, step=0.6):
    t = front(a, t)
    both(a, t, 0.25, lambda s: out_pt(a, s, 0.7, 0.3))
    for i in range(n):
        k = 1 if i % 2 == 0 else -1
        body(a, t + 0.25 + i * step, step, rotation=9 * k)
    body(a, t + 0.25 + n * step, 0.3, rotation=0)
    rest_arms(a, t + 0.25 + n * step, 0.3)
    return t + 0.55 + n * step
