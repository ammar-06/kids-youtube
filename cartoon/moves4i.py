"""Move library batch 9: thirty more everyday and nursery-song moves for the whole family. Registers into moves4.MOVES.
Every move ends back at rest (arms down, body straight, head level, smiling).
"""
import moves4 as M
from moves4 import move, arms, rest_arms, body, front, screen, hands_to, hop, slide, eyes_closed, brows, pupils, legs_front, _touch_target
from moves4b import reach, land, shake, chest
from moves4c import S, R, out_pt, mid_pt, both
from moves4d import ends, travel


def sg(s):
    return 1 if s == "r" else -1


# ================================================================== playful hands
@move("bubble_pop")
def bubble_pop(a, t, n=4):
    """poke bubbles floating all around: one finger here, there, up high, down low"""
    t = front(a, t)
    spots = [(0.75, -0.55), (0.55, -0.95), (0.85, -0.1), (0.5, -0.75), (0.8, -0.4), (0.6, -1.0)]
    for i in range(n):
        s = "r" if i % 2 == 0 else "l"
        fx, fy = spots[i % len(spots)]
        tt = t + i * 0.45
        hands_to(a, tt, 0.18, {s: out_pt(a, s, fx, fy)}, "power2.out")
        a.rot(f"arm-{s}", 0, tt + 0.3, 0.15)
        a.rot(f"fore-{s}", 0, tt + 0.3, 0.15)
        pupils(a, tt, screen(a, s) * 6, -6 if fy < -0.5 else 0)
        a.mouth("o" if i % 2 == 0 else "wide", tt + 0.16)
        body(a, tt + 0.16, 0.1, scaleY=1.03)
        body(a, tt + 0.26, 0.12, scaleY=1)
    return ends(a, t + n * 0.45 + 0.1)


@move("heart_hands")
def heart_hands(a, t, hold=1.4):
    """both hands meet above the head in a big heart, sway side to side"""
    t = front(a, t)
    both(a, t, 0.35, lambda s: mid_pt(a, s, 0.3, 0.22), "back.out(1.6)")     # a heart made with both hands in front of the chest
    a.mouth("wide", t + 0.2)
    n = int(hold / 0.5)
    for i in range(n):
        body(a, t + 0.35 + i * 0.5, 0.5, rotation=5 if i % 2 == 0 else -5)
        a.rot("head", 5 if i % 2 == 0 else -5, t + 0.35 + i * 0.5, 0.5)
    eyes_closed(a, t + 0.5)
    eyes_closed(a, t + 0.35 + hold - 0.1, False)
    return ends(a, t + 0.35 + hold, 0.35)


@move("count_stars")
def count_stars(a, t, n=5):
    """point at one star after another across the sky, counting"""
    t = front(a, t)
    s = "r"
    a.rot("head", -8, t, 0.3)
    for i in range(n):
        f = i / max(1, n - 1)
        arms(a, t + i * 0.42, 0.22, r=108 + 40 * f, fr=-8 if i % 2 else -18, ease="power2.out")
        pupils(a, t + i * 0.42, (-6 + 12 * f) * screen(a, "l"), -8)
        a.mouth("open" if i % 2 == 0 else "o", t + i * 0.42 + 0.12)
    return ends(a, t + n * 0.42 + 0.15)


@move("raindrop_catch")
def raindrop_catch(a, t, n=3):
    """cupped hands out in front, look up, catch a drop, giggle"""
    t = front(a, t)
    both(a, t, 0.3, lambda s: mid_pt(a, s, 1.8, 0.62))
    a.rot("head", -10, t, 0.3)
    pupils(a, t, 0, -8)
    for i in range(n):
        tt = t + 0.4 + i * 0.5
        both(a, tt, 0.12, lambda s: mid_pt(a, s, 1.8, 0.7), "power2.in")
        both(a, tt + 0.12, 0.2, lambda s: mid_pt(a, s, 1.8, 0.62), "back.out(2)")
        a.mouth("o", tt)
        a.mouth("wide", tt + 0.2)
    pupils(a, t + 0.4 + n * 0.5, 0, 6)
    a.rot("head", 8, t + 0.4 + n * 0.5, 0.25)
    return ends(a, t + 0.7 + n * 0.5)


@move("flashlight_scan")
def flashlight_scan(a, t, dur=2.0):
    """arm straight out like holding a torch, slow sweep from one side to the other, eyes following"""
    t = front(a, t)
    s = "r"
    sx = screen(a, s)
    hands_to(a, t, 0.3, {s: out_pt(a, s, 0.95, -0.15)})
    pupils(a, t, sx * 7, -2)
    hands_to(a, t + 0.35, dur * 0.5, {s: out_pt(a, s, 0.6, -0.7)}, "sine.inOut")
    pupils(a, t + 0.35, sx * 5, -8, dur * 0.5)
    hands_to(a, t + 0.35 + dur * 0.5, dur * 0.5, {s: out_pt(a, s, 0.95, 0.1)}, "sine.inOut")
    pupils(a, t + 0.35 + dur * 0.5, sx * 7, 3, dur * 0.5)
    brows(a, t + 0.3, -5)
    a.mouth("o", t + 0.3)
    return ends(a, t + 0.4 + dur)


@move("paper_plane")
def paper_plane(a, t):
    """pinch a paper plane by the ear, throw it forward and watch it glide away"""
    t = front(a, t)
    s = "r"
    e = land(a)["ear"]
    reach(a, s, t, [(0, (cx_of(a) + screen(a, s) * (abs(cx_of(a) - e[0]) + 14), e[1] + 10), 0.35, "power2.out"),
                    (0.55, out_pt(a, s, 0.9, -0.45), 0.18, "power3.out")], hold=0.3, face=True)
    body(a, t + 0.35, 0.2, rotation=-4 * screen(a, s))
    body(a, t + 0.55, 0.2, "power2.out", rotation=6 * screen(a, s))
    pupils(a, t + 0.7, screen(a, s) * 8, -8, 0.5)
    a.rot("head", -8, t + 0.7, 0.4)
    a.mouth("wide", t + 0.7)
    return ends(a, t + 1.6)


def cx_of(a):
    return M.cx(a)


@move("drumroll_ta_da")
def drumroll_ta_da(a, t, dur=1.2):
    """quick pats on the knees, faster and faster, then arms up: ta-da!"""
    t = front(a, t)
    body(a, t, 0.25, scaleY=0.94)
    k = [s for s in "rl"]
    step, tt = 0.16, t + 0.25
    i = 0
    while tt < t + 0.25 + dur:
        s = k[i % 2]
        hands_to(a, tt, step * 0.5, {s: mid_pt(a, s, 1.6, 0.92)}, "power2.in")
        hands_to(a, tt + step * 0.5, step * 0.5, {s: mid_pt(a, s, 1.6, 0.78)}, "power2.out")
        tt += step
        step = max(0.07, step * 0.9)
        i += 1
    a.mouth("o", t + 0.25)
    arms(a, tt, 0.25, r=135, l=-135, fr=-10, fl=10, ease="back.out(2)")
    body(a, tt, 0.25, "back.out(2)", scaleY=1.06)
    hop(a, tt, 40, 0.4)
    a.mouth("wide", tt)
    return ends(a, tt + 0.9, 0.35)


@move("pizza_toss")
def pizza_toss(a, t, n=3):
    """spin a pizza on one hand above the head, toss it up and catch it"""
    t = front(a, t)
    s = "r"
    for i in range(n):
        tt = t + i * 0.6
        arms(a, tt, 0.25, r=118, fr=58, ease="power2.in")
        arms(a, tt + 0.25, 0.2, r=132, fr=30, ease="power3.out")
        pupils(a, tt + 0.25, 0, -9)
        a.rot("head", -8, tt + 0.25, 0.25)
        a.rot("head", 0, tt + 0.45, 0.2)
    a.mouth("wide", t + n * 0.6 - 0.2)
    return ends(a, t + n * 0.6 + 0.1)


@move("knead_dough")
def knead_dough(a, t, n=4):
    """push the dough down with one hand then the other, leaning in"""
    t = front(a, t)
    body(a, t, 0.3, scaleY=0.95, rotation=0)
    for i in range(n):
        s = "r" if i % 2 == 0 else "l"
        o = "l" if s == "r" else "r"
        tt = t + 0.3 + i * 0.4
        hands_to(a, tt, 0.2, {s: mid_pt(a, s, 0.8, 0.72), o: mid_pt(a, o, 1.2, 0.55)}, "power2.in")
        body(a, tt, 0.2, scaleY=0.92)
        body(a, tt + 0.2, 0.2, scaleY=0.96)
    a.mouth("smile", t)
    return ends(a, t + 0.4 + n * 0.4)


@move("wash_car")
def wash_car(a, t, n=3):
    """big soapy circles with a sponge, first one hand then the other"""
    t = front(a, t)
    for i in range(n):
        s = "r" if i % 2 == 0 else "l"
        tt = t + i * 0.9
        c = mid_pt(a, s, 1.8, 0.42)
        r = R(a, s) * 0.16
        keys = [(c[0] + r, c[1]), (c[0], c[1] - r), (c[0] - r, c[1]), (c[0], c[1] + r), (c[0] + r, c[1])]
        for j, p in enumerate(keys):
            hands_to(a, tt + j * 0.18, 0.18, {s: p}, "none" if j else "power2.out")
        a.rot(f"arm-{s}", 0, tt + 0.9, 0.2)
        a.rot(f"fore-{s}", 0, tt + 0.9, 0.2)
        body(a, tt, 0.45, rotation=3 * screen(a, s))
        body(a, tt + 0.45, 0.45, rotation=0)
    a.mouth("open", t)
    return ends(a, t + n * 0.9 + 0.1)


@move("sandcastle_pat")
def sandcastle_pat(a, t, n=4):
    """squat down and pat the sand flat with both hands"""
    t = front(a, t)
    body(a, t, 0.35, scaleY=0.82, scaleX=1.06)
    both(a, t, 0.35, lambda s: mid_pt(a, s, 1.4, 0.92))
    for i in range(n):
        tt = t + 0.4 + i * 0.32
        both(a, tt, 0.14, lambda s: mid_pt(a, s, 1.4, 0.98), "power2.in")
        both(a, tt + 0.14, 0.18, lambda s: mid_pt(a, s, 1.4, 0.88), "power2.out")
    pupils(a, t, 0, 8)
    a.rot("head", 8, t, 0.3)
    return ends(a, t + 0.45 + n * 0.32, 0.4)


# ================================================================== food and everyday
@move("ice_cream_lick")
def ice_cream_lick(a, t, n=2):
    """hold a cone up by the chin, tilt the head for a lick, yum"""
    t = front(a, t)
    m = land(a)["mouth"]
    s = "r"
    reach(a, s, t, [(0, (m[0] + screen(a, s) * 44, m[1] + 74), 0.3, "power2.out")], hold=0.4 + n * 0.55, face=True)
    for i in range(n):
        tt = t + 0.35 + i * 0.55
        a.rot("head", 10 * screen(a, s), tt, 0.25)
        a.mouth("o", tt + 0.1)
        a.rot("head", 0, tt + 0.3, 0.25)
        a.mouth("smile", tt + 0.4)
    eyes_closed(a, t + 0.4)
    eyes_closed(a, t + 0.35 + n * 0.55, False)
    a.mouth("wide", t + 0.4 + n * 0.55)
    return ends(a, t + 0.95 + n * 0.55)


@move("pancake_flip")
def pancake_flip(a, t):
    """pan out in front, flick it up, watch the pancake fly, catch it"""
    t = front(a, t)
    s = "r"
    hands_to(a, t, 0.3, {s: mid_pt(a, s, 2.4, 0.5)}, "power2.out")
    hands_to(a, t + 0.4, 0.12, {s: mid_pt(a, s, 2.4, 0.6)}, "power2.in")
    hands_to(a, t + 0.52, 0.16, {s: mid_pt(a, s, 2.6, 0.34)}, "power3.out")
    pupils(a, t + 0.55, screen(a, s) * 3, -9, 0.3)
    a.rot("head", -10, t + 0.55, 0.3)
    a.mouth("o", t + 0.55)
    pupils(a, t + 1.0, screen(a, s) * 4, 6, 0.3)
    a.rot("head", 6, t + 1.0, 0.3)
    hands_to(a, t + 1.15, 0.15, {s: mid_pt(a, s, 2.4, 0.56)}, "power2.in")
    a.mouth("wide", t + 1.3)
    hop(a, t + 1.3, 26, 0.36)
    return ends(a, t + 1.8)


@move("tummy_rumble")
def tummy_rumble(a, t):
    """both hands on the tummy, it rumbles (little shake), surprised face, then rub it in circles"""
    t = front(a, t)
    both(a, t, 0.3, lambda s: _touch_target(a, s, "tummy")[0])
    shake(a, t + 0.35, 0.4, 4, 0.05)
    a.mouth("o", t + 0.35)
    brows(a, t + 0.35, -8)
    pupils(a, t + 0.35, 0, 7)
    for i in range(3):
        tt = t + 0.85 + i * 0.36
        both(a, tt, 0.18, lambda s: (_touch_target(a, s, "tummy")[0][0] + screen(a, s) * 10, _touch_target(a, s, "tummy")[0][1] - 10))
        both(a, tt + 0.18, 0.18, lambda s: (_touch_target(a, s, "tummy")[0][0] - screen(a, s) * 6, _touch_target(a, s, "tummy")[0][1] + 10))
    a.mouth("smile", t + 0.9)
    brows(a, t + 0.9, 0)
    return ends(a, t + 2.0)


@move("hiccup")
def hiccup(a, t, n=3):
    """hand over the mouth, a little jolt for every hic, eyes wide"""
    t = front(a, t)
    m = land(a)["mouth"]
    reach(a, "r", t, [(0, (m[0] + screen(a, "r") * 8, m[1] + 6), 0.25, "power2.out")], hold=0.3 + n * 0.55, face=True)
    for i in range(n):
        tt = t + 0.4 + i * 0.55
        body(a, tt, 0.08, "power2.out", y=-18, scaleY=1.04)
        body(a, tt + 0.08, 0.2, "bounce.out", y=0, scaleY=1)
        brows(a, tt, -10, 0.08)
        brows(a, tt + 0.2, 0, 0.2)
    pupils(a, t, 0, -4)
    return ends(a, t + 0.85 + n * 0.55)


@move("zip_coat")
def zip_coat(a, t):
    """zip a coat all the way up from the tummy to the chin, then a proud pat"""
    t = front(a, t)
    s = "r"
    tum = _touch_target(a, s, "tummy")[0]
    chin = land(a)["chin"]
    reach(a, s, t, [(0, (cx_of(a), tum[1] + 20), 0.3, "power2.out"), (0.4, (cx_of(a), chin[1] + 30), 0.6, "power1.inOut")], hold=0.15, face=True)
    pupils(a, t, 0, 8)
    pupils(a, t + 0.4, 0, -2, 0.6)
    body(a, t + 1.1, 0.15, scaleY=1.04)
    a.mouth("wide", t + 1.1)
    hop(a, t + 1.3, 20, 0.34)
    return ends(a, t + 1.7)


# ================================================================== animals and nature
@move("jellyfish_wobble")
def jellyfish_wobble(a, t, dur=2.0):
    """float up and down, arms hanging loose and wavy like jellyfish tentacles"""
    t = front(a, t)
    n = int(dur / 0.5)
    for i in range(n):
        tt = t + i * 0.5
        up = i % 2 == 0
        body(a, tt, 0.5, y=-24 if up else 0, scaleY=1.03 if up else 0.97)
        arms(a, tt, 0.5, r=25 if up else 10, l=-25 if up else -10, fr=30 if up else -20, fl=-30 if up else 20)
    eyes_closed(a, t + 0.2)
    eyes_closed(a, t + dur, False)
    a.mouth("o", t)
    return ends(a, t + dur, 0.4)


@move("octopus_arms")
def octopus_arms(a, t, dur=2.0):
    """arms out to the sides, rippling up and down out of step, like an octopus swimming"""
    t = front(a, t)
    n = int(dur / 0.25)
    for i in range(n):
        w = [1, 0.4, -0.6, -1, -0.4, 0.6][i % 6]
        v = [-0.6, -1, -0.4, 0.6, 1, 0.4][i % 6]
        arms(a, t + i * 0.25, 0.25, r=80 + 20 * w, l=-80 - 20 * v, fr=-35 * w, fl=35 * v)
        body(a, t + i * 0.25, 0.25, y=-8 * abs(w))
    a.mouth("wide", t)
    return ends(a, t + n * 0.25, 0.35)


@move("sunflower_sway")
def sunflower_sway(a, t, dur=2.0):
    """hands frame the face like petals, sway slowly like a sunflower in the breeze"""
    t = front(a, t)
    n = int(dur / 0.6)
    for s in "rl":
        reach(a, s, t, [(0, _touch_target(a, s, "cheeks")[0], 0.3, "back.out(1.5)")], hold=n * 0.6 + 0.05, face=True)
    for i in range(n):
        d = 1 if i % 2 == 0 else -1
        body(a, t + 0.35 + i * 0.6, 0.6, rotation=6 * d)
        a.rot("head", 6 * d, t + 0.35 + i * 0.6, 0.6)
    eyes_closed(a, t + 0.4)
    eyes_closed(a, t + 0.3 + n * 0.6, False)
    a.mouth("smile", t)
    return ends(a, t + 0.35 + n * 0.6, 0.35)


@move("turtle_tuck")
def turtle_tuck(a, t):
    """hide inside the shell (shrink down, arms over the head), peek out, then pop up"""
    t = front(a, t)
    arms(a, t, 0.35, r=150, l=-150, fr=95, fl=-95)
    body(a, t, 0.35, scaleY=0.78, scaleX=1.08)
    eyes_closed(a, t + 0.3)
    eyes_closed(a, t + 1.0, False)
    pupils(a, t + 1.05, -6, 0)
    pupils(a, t + 1.3, 6, 0)
    body(a, t + 1.6, 0.25, "back.out(2)", scaleY=1.06, scaleX=0.97)
    arms(a, t + 1.6, 0.25, r=100, l=-100, fr=0, fl=0, ease="back.out(2)")
    a.mouth("wide", t + 1.6)
    return ends(a, t + 2.1)


@move("bee_dodge")
def bee_dodge(a, t, n=3):
    """a bee buzzes around: duck one way, then the other, swat, laugh"""
    t = front(a, t)
    brows(a, t, -8)
    a.mouth("o", t)
    for i in range(n):
        d = 1 if i % 2 == 0 else -1
        tt = t + i * 0.45
        body(a, tt, 0.18, "power2.out", x=26 * d, rotation=-8 * d, scaleY=0.92)
        body(a, tt + 0.25, 0.18, x=0, rotation=0, scaleY=1)
        pupils(a, tt, -6 * d, -6)
        s = "r" if (screen(a, "r") * d) < 0 else "l"
        hands_to(a, tt + 0.05, 0.15, {s: out_pt(a, s, 0.7, -0.6)}, "power2.out")
        a.rot(f"arm-{s}", 0, tt + 0.3, 0.15)
        a.rot(f"fore-{s}", 0, tt + 0.3, 0.15)
    a.mouth("wide", t + n * 0.45)
    brows(a, t + n * 0.45, 0)
    return ends(a, t + n * 0.45 + 0.3)


@move("giraffe_neck")
def giraffe_neck(a, t, hold=1.0):
    """stretch up tall on tiptoes, one hand high like a giraffe head nodding"""
    t = front(a, t)
    body(a, t, 0.4, "power2.out", scaleY=1.08, y=-14)
    arms(a, t, 0.4, r=138, fr=14)
    for i in range(int(hold / 0.4)):
        arms(a, t + 0.4 + i * 0.4, 0.4, fr=14 + (26 if i % 2 == 0 else 0))
    pupils(a, t, 0, -8)
    a.mouth("smile", t)
    return ends(a, t + 0.4 + hold, 0.4)


@move("ocean_waves")
def ocean_waves(a, t, n=4):
    """arms together making waves that roll from one side to the other"""
    t = front(a, t)
    for i in range(n):
        d = 1 if i % 2 == 0 else -1
        tt = t + i * 0.55
        arms(a, tt, 0.55, r=70 + 30 * d, l=-70 + 30 * d, fr=-25 * d, fl=-25 * d)
        body(a, tt, 0.55, rotation=5 * d, y=-10 if i % 2 == 0 else 0)
    a.mouth("open", t)
    return ends(a, t + n * 0.55, 0.35)


@move("balloon_float")
def balloon_float(a, t, dur=1.8):
    """hold a balloon string up high, rise on tiptoes and drift side to side"""
    t = front(a, t)
    arms(a, t, 0.35, r=138, fr=10)
    body(a, t + 0.2, 0.5, "sine.out", y=-26, scaleY=1.04)
    n = int(dur / 0.6)
    for i in range(n):
        d = 1 if i % 2 == 0 else -1
        body(a, t + 0.4 + i * 0.6, 0.6, rotation=4 * d, x=10 * d)
    pupils(a, t, 0, -8)
    a.mouth("wide", t + 0.3)
    return ends(a, t + 0.4 + n * 0.6, 0.45)


# ================================================================== feelings and games
@move("shy_twist")
def shy_twist(a, t, n=4):
    """hands clasped low in front, twist a little side to side, eyes down, little smile"""
    t = front(a, t)
    both(a, t, 0.3, lambda s: mid_pt(a, s, 0.5, 0.9))
    pupils(a, t, 0, 7)
    a.rot("head", 8, t, 0.3)
    for i in range(n):
        d = 1 if i % 2 == 0 else -1
        body(a, t + 0.3 + i * 0.35, 0.35, rotation=4 * d, skewX=3 * d)
    a.mouth("smile", t)
    return ends(a, t + 0.3 + n * 0.35, 0.35)


@move("statue_freeze")
def statue_freeze(a, t):
    """dance, dance... freeze! hold a funny pose, wobble, then laugh"""
    t = front(a, t)
    for i in range(4):
        d = 1 if i % 2 == 0 else -1
        body(a, t + i * 0.25, 0.25, rotation=6 * d, y=-12 if i % 2 == 0 else 0)
        arms(a, t + i * 0.25, 0.25, r=110 if d > 0 else 40, l=-40 if d > 0 else -110, fr=-30, fl=30)
    tt = t + 1.0
    arms(a, tt, 0.12, r=130, l=-60, fr=-60, fl=20, ease="power3.out")
    body(a, tt, 0.12, rotation=-6, y=0)
    legs_front(a, tt, "l", 30, 0.12)
    eyes_closed(a, tt)
    a.mouth("o", tt)
    shake(a, tt + 0.7, 0.3, 3, 0.05)
    legs_front(a, tt + 1.0, "l", 0, 0.2, "sine.in")
    eyes_closed(a, tt + 1.0, False)
    a.mouth("wide", tt + 1.05)
    return ends(a, tt + 1.25)


@move("scarecrow_flop")
def scarecrow_flop(a, t):
    """arms stiff out to the sides like a scarecrow, then flop: arms, head and body droop"""
    t = front(a, t)
    arms(a, t, 0.3, r=90, l=-90, fr=0, fl=0, ease="back.out(1.6)")
    a.mouth("smile", t)
    tt = t + 1.0
    arms(a, tt, 0.25, r=78, l=-78, fr=-72, fl=72, ease="bounce.out")
    a.rot("head", 14, tt, 0.3, "bounce.out")
    body(a, tt, 0.3, "bounce.out", scaleY=0.94, rotation=4)
    eyes_closed(a, tt + 0.1)
    eyes_closed(a, tt + 0.9, False)
    a.mouth("wide", tt + 0.9)
    return ends(a, tt + 1.0, 0.35)


@move("tightrope_walk")
def tightrope_walk(a, t, dx=320, dur=2.4):
    """arms out for balance, slow careful steps, wobbling left and right"""
    t = travel(a, t, dx)
    arms(a, t, 0.3, r=88, l=-88, fr=0, fl=0)
    n = int(dur / 0.6)
    for i in range(n):
        d = 1 if i % 2 == 0 else -1
        tt = t + 0.3 + i * 0.6
        body(a, tt, 0.6, rotation=7 * d)
        arms(a, tt, 0.6, r=88 + 14 * d, l=-88 + 14 * d)
        s = "r" if i % 2 == 0 else "l"
        legs_front(a, tt, s, 22, 0.3)
        legs_front(a, tt + 0.3, s, 0, 0.3, "sine.in")
    slide(a, t + 0.3, a.x + dx, n * 0.6, "sine.inOut")
    brows(a, t, -6)
    a.mouth("o", t)
    end = t + 0.3 + n * 0.6
    end = front(a, end)
    return ends(a, end, 0.35)


@move("bunny_ears_hop")
def bunny_ears_hop(a, t, n=3):
    """hands on top of the head as floppy bunny ears, three little hops"""
    t = front(a, t)
    arms(a, t, 0.3, r=140, l=-140, fr=14, fl=-14)          # tall ears beside the head
    for i in range(n):
        hop(a, t + 0.3 + i * 0.48, 40, 0.48)
        arms(a, t + 0.3 + i * 0.48, 0.24, fr=34, fl=-34)       # floppy
        arms(a, t + 0.54 + i * 0.48, 0.24, fr=14, fl=-14)
    a.mouth("wide", t + 0.3)
    return ends(a, t + 0.3 + n * 0.48, 0.35)
