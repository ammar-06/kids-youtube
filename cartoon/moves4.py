"""Move library for the four-view actors (actor4.Actor). Port of moves.py + rig2d's moves + family_song's touch/bend.

    import moves4
    t = moves4.do(a, "cheer", t)            # every move: fn(actor, t, **kw) -> end time
    moves4.MOVES                             # name -> fn

Arm angles use the front-view convention (arm-r positive / arm-l negative = swing outward and up); helpers flip them
for the back view and map them forward in the side view. Moves that need the camera turn the actor to the front first.
Hands that must reach something (clap, touch your nose, peekaboo) use arm IK; when the real arm is too short they
switch to a stretchy cartoon arm (rig4.rubber), like the old rig did.
"""
import math
import rig4

MOVES = {}
ALL_VIEWS = ("front", "3q", "side", "back")


def move(name):
    def deco(fn):
        MOVES[name] = fn
        return fn
    return deco


def do(a, name, t, **kw):
    return MOVES[name](a, t, **kw)


# ------------------------------------------------------------------ helpers
def _map(a, v, view=None):
    view = view or a.view
    if view == "back":
        return -v
    if view == "side":
        return -abs(v)
    return v


def _map_side(v, part):
    """arms seen from the side: raising 'outward' becomes reaching forward, never over the face;
    an arm raised high (over the head) stays high, pointing up and a little forward"""
    if part.startswith("arm"):
        return -abs(v) if abs(v) > 125 else -min(abs(v), 70)     # "out to the side" shows as forward and a little down, clear of the chin
    return -min(abs(v), 30)


def _hand_hidden(a, view, side, A, F):
    """would the hand (or the middle of the forearm) end up behind the head for arm / fore rotations A, F?"""
    g = rig4.geom(a.mod)[view][side]
    hx, hy, hrx, hry = rig4.land(a.mod, view)["head"]
    (sx, sy), (ex, ey), (px, py) = g["S"], g["E"], g["H"]

    def rot(x, y, d):
        c, s_ = math.cos(math.radians(d)), math.sin(math.radians(d))
        return x * c - y * s_, x * s_ + y * c
    e = rot(ex - sx, ey - sy, A)
    E = (sx + e[0], sy + e[1])
    h = rot(px - ex, py - ey, A + F)
    H = (E[0] + h[0], E[1] + h[1])
    M = ((E[0] + H[0]) / 2, (E[1] + H[1]) / 2)
    inside = lambda q: ((q[0] - hx) / (hrx * 1.02)) ** 2 + ((q[1] - hy) / (hry * 1.02)) ** 2 < 1      # whole hand clear of the head
    return inside(H) or inside(M)


def _keep_hands_visible(a, view, side, A, F):
    """a raised arm whose hand would vanish behind a big head opens out sideways until the hand shows"""
    if view not in ("front", "3q") or abs(A) <= 90 or not _hand_hidden(a, view, side, A, F):
        return A, F
    sg = 1 if A > 0 else -1
    for k in range(1, 23):
        A2, F2 = A - sg * 4 * k, F * max(0.0, 1 - k / 12)
        if not _hand_hidden(a, view, side, A2, F2):
            return A2, F2
    return A, F


def arms(a, t, dur, r=None, l=None, fr=None, fl=None, ease="sine.inOut", views=None):
    last = a.__dict__.setdefault("_arm_last", {"r": [0, 0], "l": [0, 0]})
    for view in (views or (a.view,)):
        vals = {"arm-r": r, "arm-l": l, "fore-r": fr, "fore-l": fl}
        if view != "side":
            for sd in "rl":
                A, F = vals[f"arm-{sd}"], vals[f"fore-{sd}"]
                if A is None and F is None:
                    continue
                A0 = last[sd][0] if A is None else A
                F0 = last[sd][1] if F is None else F
                A1, F1 = _keep_hands_visible(a, view, sd, _map(a, A0, view), _map(a, F0, view))
                last[sd] = [A0, F0]
                if (A1, F1) != (_map(a, A0, view), _map(a, F0, view)):
                    vals[f"arm-{sd}"], vals[f"fore-{sd}"] = _map(a, A1, view), _map(a, F1, view)     # _map is its own inverse
        for part, v in (("arm-r", vals["arm-r"]), ("arm-l", vals["arm-l"]), ("fore-r", vals["fore-r"]), ("fore-l", vals["fore-l"])):
            if v is not None:
                a.rot(part, _map_side(v, part) if view == "side" else _map(a, v, view), t, dur, ease, view)


def rest_arms(a, t, dur=0.3, views=None):
    a.__dict__["_arm_last"] = {"r": [0, 0], "l": [0, 0]}
    for view in (views or (a.view,)):
        for p in ("arm-r", "arm-l", "fore-r", "fore-l"):
            a.rot(p, 0, t, dur, "sine.inOut", view)


def body(a, t, dur, ease="sine.inOut", **props):
    a.all(props, t, dur, ease)


def front(a, t):
    """front-facing moves: turn to the camera unless already front / three-quarter"""
    if a.view in ("front", "3q"):
        return t
    return a.turn("front", 1, t)


def geo(a, side):
    return rig4.geom(a.mod)[a.view][side]


def cx(a):
    return rig4.geom(a.mod)["cx"][a.view]


def screen(a, side):
    """-1 if this arm is on screen-left in the current view, +1 if screen-right"""
    return -1 if geo(a, side)["S"][0] < cx(a) else 1


def hr(a):
    return geo(a, "r")["fw"] * 0.78


def pts(a, yf, gap, only=None):
    """hand targets: y = shoulder + yf * arm length, x = centre +- gap hand radii"""
    out = {}
    for side in (only or "rl"):
        g = geo(a, side)
        out[side] = (cx(a) + screen(a, side) * gap * hr(a), g["S"][1] + yf * rig4.reach(g))
    return out


def hands_to(a, t, dur, targets, ease="sine.inOut", out=1):
    for side, (x, y) in targets.items():
        arm, fore = rig4.ik(a.mod, a.view, side, x, y, out)
        a.rot(f"arm-{side}", arm, t, dur, ease)
        a.rot(f"fore-{side}", fore, t, dur, ease)


def hop(a, t, height=90, dur=0.48):
    q = dur / 4
    body(a, t, q * 0.6, "power1.out", scaleY=0.9, scaleX=1.05)
    body(a, t + q * 0.6, q * 1.5, "power2.out", scaleY=1.04, scaleX=0.97, y=-height)
    body(a, t + q * 2.1, q * 1.4, "power2.in", scaleY=1, scaleX=1, y=0)
    body(a, t + q * 3.5, q * 0.25, "power1.out", scaleY=0.93, scaleX=1.04)
    body(a, t + q * 3.75, q * 0.5, "back.out(3)", scaleY=1, scaleX=1)
    return t + dur


def slide(a, t, x1, dur, ease="power1.inOut"):
    a._x0()
    a.tw("", {"x": round(x1 - a._x0(), 2), "duration": dur, "ease": ease}, t)
    a.x = x1


def eyes_closed(a, t, closed=True, dur=0.08):
    a.tw(".p-lid", {"scaleY": 1 if closed else 0.001, "transformOrigin": "50% 0%", "duration": dur}, t)


def brows(a, t, y, dur=0.15):
    a.tw(f".vw-{a.view} .p-brows", {"y": y, "duration": dur}, t)


def pupils(a, t, x=0, y=0, dur=0.2):
    a.tw(".p-pupils", {"x": x, "y": y, "duration": dur}, t)


def legs_front(a, t, side, lift, dur, ease="sine.out"):
    """front / back / 3q legs are one piece: lift = move up (knee comes up towards the camera)"""
    a.tw(f".vw-{a.view} .p-leg-{side}", {"y": -lift, "scaleY": 1 - lift / 260, "svgOrigin": f"200 {a.sole}", "smoothOrigin": False, "duration": dur, "ease": ease}, t)


def spin_views(a, t, dur, d=1):
    """a real turn on the spot: front -> 3q -> side -> back -> side -> 3q -> front"""
    seq = [("3q", d), ("side", d), ("back", d), ("side", -d), ("3q", -d), ("front", 1)]
    step = dur / len(seq)
    for i, (v, dd) in enumerate(seq):
        tt = t + (i + 1) * step - step * 0.5
        a.face(dd if v in ("3q", "side") else 1, tt)
        a.show(v, tt, squash=False)
    a.face(1, t + dur)
    a.view, a.dir = "front", 1
    return t + dur


# ------------------------------------------------------------------ basics (rig2d)
@move("walk")
def walk(a, t, dx=500):
    return a.walk(t, a.x + dx)


@move("run")
def run(a, t, dx=800):
    return a.run(t, a.x + dx)


@move("jump")
def jump(a, t, height=150):
    t = front(a, t)
    a.mouth("wide", t)
    end = a.jump(t, height)
    a.mouth("smile", end - 0.2)
    return end


@move("hop")
def hop_move(a, t, height=90, n=3, dur=0.48):
    for i in range(n):
        hop(a, t + i * dur, height, dur)
    return t + n * dur


@move("wave")
def wave(a, t, dur=1.6, side="l"):
    t = front(a, t)
    a.talk(t + 0.1, t + dur - 0.4)
    return a.wave(t, dur, side)


@move("wave_both")
def wave_both(a, t, dur=1.6):
    t = front(a, t)
    a.wave(t, dur, "r")
    a.wave(t, dur, "l")
    a.mouth("wide", t)
    a.mouth("smile", t + dur)
    return t + dur


@move("spin")
def spin(a, t, dur=0.9):
    t = front(a, t)
    if a.view != "front":
        t = a.turn("front", 1, t)
    arms(a, t, dur * 0.3, r=70, l=-70, views=ALL_VIEWS)
    body(a, t, dur / 2, "sine.out", y=-26)
    body(a, t + dur / 2, dur / 2, "sine.in", y=0)
    spin_views(a, t, dur)
    rest_arms(a, t + dur, 0.25, ALL_VIEWS)
    return t + dur + 0.25


@move("twirl")
def twirl(a, t, turns=2, dur=1.4):
    t = front(a, t)
    if a.view != "front":
        t = a.turn("front", 1, t)
    arms(a, t, 0.2, r=120, l=-120, fr=20, fl=-20, views=ALL_VIEWS)
    for i in range(turns):
        spin_views(a, t + i * dur / turns, dur / turns)
    body(a, t, dur / 2, "sine.out", y=-20)
    body(a, t + dur / 2, dur / 2, "sine.in", y=0)
    rest_arms(a, t + dur, 0.3, ALL_VIEWS)
    a.mouth("wide", t)
    a.mouth("smile", t + dur)
    return t + dur + 0.3


@move("stomp")
def stomp(a, t, n=4, step=0.45):
    t = front(a, t)
    for i in range(n):
        side = "r" if i % 2 == 0 else "l"
        tt = t + i * step
        legs_front(a, tt, side, 42, step * 0.4, "power2.out")
        legs_front(a, tt + step * 0.4, side, 0, step * 0.18, "power3.in")
        body(a, tt + step * 0.58, 0.06, "power1.out", scaleY=0.95, scaleX=1.03)
        body(a, tt + step * 0.64, step * 0.3, "back.out(3)", scaleY=1, scaleX=1)
        hands_to(a, tt, step * 0.4, {"r": pts(a, 0.45, 3.2, "r")["r"], "l": pts(a, 0.45, 3.2, "l")["l"]})
    rest_arms(a, t + n * step, 0.25)
    return t + n * step + 0.25


@move("dance")
def dance(a, t, dur=2.4, beat=0.5):
    t = front(a, t)
    n = int(dur / beat)
    for i in range(n):
        s = 1 if i % 2 == 0 else -1
        tt = t + i * beat
        body(a, tt, beat, rotation=4 * s, x=10 * s)
        arms(a, tt, beat, r=120 if s > 0 else 40, l=-40 if s > 0 else -120, fr=25 * s, fl=25 * s)
        legs_front(a, tt, "r" if s > 0 else "l", 24, beat / 2)
        legs_front(a, tt + beat / 2, "r" if s > 0 else "l", 0, beat / 2, "sine.in")
        a.rot("head", 6 * s, tt, beat)
    body(a, t + n * beat, 0.25, rotation=0, x=0)
    rest_arms(a, t + n * beat, 0.25)
    a.rot("head", 0, t + n * beat, 0.25)
    return t + n * beat + 0.25


@move("wiggle")
def wiggle(a, t, dur=1.2, beat=0.2):
    n = int(dur / beat)
    for i in range(n):
        body(a, t + i * beat, beat, rotation=6 if i % 2 == 0 else -6)
    body(a, t + n * beat, 0.2, rotation=0)
    return t + n * beat + 0.2


@move("bob")
def bob(a, t, dur=2.0, beat=0.5, amp=14):
    n = int(dur / beat)
    for i in range(n):
        body(a, t + i * beat, beat, y=-amp if i % 2 == 0 else 0)
    body(a, t + n * beat, 0.2, y=0)
    return t + n * beat + 0.2


def part_sel(a, part):
    return a.part(part)


@move("nod")
def nod(a, t, n=2, ang=8, beat=0.3):
    for i in range(n):
        a.rot("head", ang, t + i * beat, beat / 2)
        a.rot("head", 0, t + i * beat + beat / 2, beat / 2)
    return t + n * beat


@move("shake_head")
def shake_head(a, t, n=3, beat=0.24):
    t = front(a, t)
    for i in range(n):
        pupils(a, t + i * beat, 8 if i % 2 == 0 else -8, 0, beat * 0.8)
        a.rot("head", 5 if i % 2 == 0 else -5, t + i * beat, beat)
    pupils(a, t + n * beat, 0, 0)
    a.rot("head", 0, t + n * beat, 0.2)
    return t + n * beat + 0.2


@move("look_around")
def look_around(a, t, dur=1.6):
    t = front(a, t)
    pupils(a, t, -9, 0, 0.25)
    a.rot("head", 6, t, 0.3)
    pupils(a, t + dur / 2, 9, 0, 0.3)
    a.rot("head", -6, t + dur / 2, 0.35)
    pupils(a, t + dur, 0, 0)
    a.rot("head", 0, t + dur, 0.3)
    return t + dur + 0.3


@move("wag")
def wag(a, t, dur=1.2):
    if "tail" in a.mod.PIV.get("3q", {}):
        if a.view in ("front", "back"):          # the tail can't be seen from the front: turn a little to show it
            t = a.turn("3q", a.dir or 1, t)
            end = a.wag(t, t + dur)
            return front(a, end)
        return a.wag(t, t + dur)
    t = front(a, t)                              # people have no tail: a happy hip wiggle instead
    for i in range(int(dur / 0.2)):
        body(a, t + i * 0.2, 0.2, skewX=7 if i % 2 == 0 else -7)
    a.mouth("wide", t)
    body(a, t + dur, 0.2, skewX=0)
    a.mouth("smile", t + dur + 0.2)
    return t + dur + 0.2


@move("tip_hat")
def tip_hat(a, t):
    t = front(a, t)
    """hand up to the top of the head (the brim), lift the hat if there is one, little nod, hand down"""
    from moves4b import reach
    piv = a.mod.PIV[a.view].get("hat")
    top = _touch_target(a, "l", "head")[0]
    reach(a, "l", t, [(0, (top[0], top[1] + 6), 0.3, "power2.out")], hold=0.8, face=True)
    if piv:
        a.tw(f".vw-{a.view} .p-hat", {"rotation": -14, "y": -40, "svgOrigin": f"{piv[0]} {piv[1]}", "duration": 0.3, "ease": "back.out(2)"}, t + 0.3)
        a.tw(f".vw-{a.view} .p-hat", {"rotation": 0, "y": 0, "svgOrigin": f"{piv[0]} {piv[1]}", "duration": 0.35, "ease": "power2.inOut"}, t + 1.0)
    a.rot("head", 8, t + 0.35, 0.25)
    a.rot("head", 0, t + 0.9, 0.25)
    a.talk(t + 0.3, t + 1.0)
    return t + 1.5


@move("point")
def point(a, t, side="l", ang=-30, hold=1.0, dur=0.28):
    """straight arm towards screen angle ang (0 = right, -90 = up)"""
    if a.view in ("side", "back"):        # from behind or in profile the arm would cross the neck / chin
        t = front(a, t)
    g = geo(a, side)
    (sx, sy), L = g["S"], rig4.reach(g)
    r = math.radians(ang)
    hands_to(a, t, dur, {side: (sx + math.cos(r) * L * 0.97, sy + math.sin(r) * L * 0.97)}, "back.out(1.6)")
    a.rot(f"arm-{side}", 0, t + dur + hold, 0.3)
    a.rot(f"fore-{side}", 0, t + dur + hold, 0.3)
    return t + dur + hold + 0.3


@move("rubber_point")
def rubber_point(a, t, side="l", ang=-20, hold=1.0, reach=1.7):
    """stretchy cartoon arm shoots out and points"""
    if a.view in ("side", "back"):
        t = front(a, t)
    g = geo(a, side)
    (sx, sy), L = g["S"], rig4.reach(g) * reach
    r = math.radians(ang)
    tx, ty = sx + math.cos(r) * L, sy + math.sin(r) * L
    mid = (sx + math.cos(r) * L * 0.5, sy + math.sin(r) * L * 0.5)
    rig4.rubber(a, side, [(t, 0.22, "back.out(1.5)", mid, (tx, ty))], t + 0.22 + hold + 0.22)
    return t + 0.44 + hold


# ------------------------------------------------------------------ claps
def _clap_y(a, kind):
    g = geo(a, "r")
    sy, L = g["S"][1], rig4.reach(g)
    return {"mid": sy + 0.42 * L, "low": sy + 0.8 * L, "chest": sy + 0.3 * L}[kind]


def _clap_pts(a, kind, closed):
    y = _clap_y(a, kind)
    gap = hr(a) * (1.0 if closed else 3.4)
    return {s: (cx(a) + screen(a, s) * gap, y) for s in "rl"}


def _high_clap(a, c):
    """stretchy arms shoot up and clap over the head exactly at time c"""
    L = rig4.land(a.mod, a.view)
    hx, hy, hrx, hry = L["head"]
    top = hy - hry - hr(a) * 2.6           # clearly above the head, not resting on it
    hop(a, c - 0.24, 60, 0.56)
    for s in "rl":
        sg = screen(a, s)
        e = rig4.elbow_for(a.mod, a.view, s, 0, 0, around_head=True)
        rig4.rubber(a, s, [(c - 0.34, 0.2, "back.out(1.4)", e, (cx(a) + sg * hr(a) * 3.6, top)),
                           (c - 0.06, 0.06, "power2.in", e, (cx(a) + sg * hr(a) * 0.95, top)),
                           (c + 0.04, 0.12, "power2.out", e, (cx(a) + sg * hr(a) * 3.6, top))], c + 0.46)
    pupils(a, c - 0.3, 0, -6, 0.15)
    pupils(a, c + 0.35, 0, 0)
    return c + 0.5


def clap_seq(a, items, t_start=None):
    """items = [(time, 'mid' | 'low' | 'high')]: the hands meet exactly on each time"""
    items = sorted(items)
    t0 = items[0][0] - 0.45 if t_start is None else t_start
    t0 = front(a, t0)
    prev = t0
    if items[0][1] != "high":
        hands_to(a, t0, 0.3, _clap_pts(a, items[0][1], False))
        prev = t0 + 0.3
    for i, (c, kind) in enumerate(items):
        if kind == "high":
            rest_arms(a, max(prev, c - 0.55), 0.18)
            prev = _high_clap(a, c)
            continue
        if kind == "low":
            body(a, c - 0.2, 0.18, "power2.out", scaleY=0.9, scaleX=1.04)
            body(a, c + 0.12, 0.3, "back.out(2)", scaleY=1, scaleX=1)
            pupils(a, c - 0.3, 0, 6, 0.15)
            pupils(a, c + 0.35, 0, 0)
        open_t = max(prev, c - 0.22)
        hands_to(a, open_t, max(0.06, c - 0.07 - open_t), _clap_pts(a, kind, False))
        hands_to(a, c - 0.07, 0.07, _clap_pts(a, kind, True), "power2.in")
        body(a, c, 0.05, "power1.out", scaleY=0.985)
        body(a, c + 0.05, 0.12, "power1.out", scaleY=1)
        nxt = items[i + 1] if i + 1 < len(items) else None
        if nxt and nxt[0] - c < 0.9 and nxt[1] != "high":
            d = min(0.16, nxt[0] - c - 0.1)
            hands_to(a, c + 0.02, d, _clap_pts(a, nxt[1], False), "power2.out")
            prev = c + 0.02 + d
        else:
            hands_to(a, c + 0.02, 0.14, _clap_pts(a, kind, False), "power2.out")
            prev = c + 0.16
    rest_arms(a, prev + 0.05, 0.3)
    return prev + 0.35


@move("clap")
def clap(a, t, n=4, beat=0.45):
    return clap_seq(a, [(t + 0.45 + i * beat, "mid") for i in range(n)], t)


@move("clap_low")
def clap_low(a, t, n=3, beat=0.55):
    return clap_seq(a, [(t + 0.45 + i * beat, "low") for i in range(n)], t)


@move("clap_high")
def clap_high(a, t, n=2, beat=0.9):
    t = front(a, t)
    return clap_seq(a, [(t + 0.6 + i * beat, "high") for i in range(n)], t)


@move("clap_mix")
def clap_mix(a, t):
    return clap_seq(a, [(t + 0.45, "mid"), (t + 0.9, "mid"), (t + 1.5, "low"), (t + 2.4, "high")], t)


# ------------------------------------------------------------------ touch (head, shoulders, knees and toes ...)
def _touch_target(a, side, what):
    L = rig4.land(a.mod, a.view)
    c, sg = cx(a), screen(a, side)
    hx, hy, hrx, hry = L["head"]
    g = geo(a, side)
    if what == "nose":
        return (L["nose"][0] + sg * 4, L["nose"][1] + 6), False
    if what == "mouth":
        return (L["mouth"][0] + sg * 4, L["mouth"][1]), False
    if what == "chin":
        return (L["chin"][0] + sg * hr(a) * 0.6, L["chin"][1] + 4), False
    if what == "head":
        return (c + sg * hrx * 0.4, hy - hry * 0.94), True
    if what == "ears":
        return (c + sg * L["ear"][0], L["ear"][1]), True
    if what == "eyes":
        return (c + sg * L["eye_dx"], L["eyes"] + 4), False
    if what == "cheeks":
        return (c + sg * (c - L["cheek"][0]), L["cheek"][1]), False
    if what == "shoulders":
        return (g["S"][0] - sg * hr(a) * 0.5, g["S"][1] - hr(a) * 0.45), False        # on top of the shoulder, not up by the ear
    if what == "tummy":
        return (c + sg * hr(a) * 1.4, L["tummy"][1]), False
    if what == "hips":
        return (c + sg * abs(g["S"][0] - c) * 1.02, g["S"][1] + rig4.reach(g) * 0.66), False
    leg = a.mod.PIV[a.view].get(f"leg-{side}", (c + sg * 40, 0))[0]
    if what == "knees":
        return (leg, L["knee"]), False
    if what == "toes":
        return (leg, L["toe"] - 10), False
    raise KeyError(what)


@move("touch")
def touch(a, t, what="nose", hold=0.7, sides="rl", taps=()):
    """both (or one) hands on a body part; real arm when it reaches, stretchy arm when it doesn't"""
    t = front(a, t)
    if what in ("nose", "mouth") and sides == "rl":      # one hand: two forearms crossed over the face look odd
        sides = "r"
    if what == "knees":        # bend down to reach
        body(a, t, 0.25, "power2.out", scaleY=0.86, scaleX=1.05)
    elif what == "toes":       # fold forward: the upper body sinks over the thighs, the feet stay whole
        a.fold(a.fold_limit(), t, 0.25, "power2.out")
    if what in ("knees", "toes"):
        body(a, t + 0.25 + hold, 0.35, "back.out(2)", scaleY=1, scaleX=1)
        a.rot("head", 8 if what == "knees" else 14, t, 0.25)
        a.rot("head", 0, t + 0.25 + hold, 0.3)
        pupils(a, t, 0, 7)
        pupils(a, t + 0.25 + hold, 0, 0)
    if what == "eyes":
        eyes_closed(a, t + 0.2)
        eyes_closed(a, t + 0.25 + hold, False)
    dcr = a.crouch_depth(0.86) if what == "knees" else a.fold_limit() if what == "toes" else 0.0
    for side in sides:
        (tx, ty), around = _touch_target(a, side, what)
        if dcr:     # arms ride down with the crouch; toes stay on the floor, knees drop with the bent legs
            ty += (a.sole - ty) * dcr / a._leg_len() - dcr if what == "knees" else -dcr
        on_face = what in ("nose", "mouth", "chin", "eyes", "cheeks", "ears", "head")   # real arms are drawn under the head
        if not on_face and what != "shoulders" and rig4.can_reach(a.mod, a.view, side, tx, ty):
            hands_to(a, t, 0.24, {side: (tx, ty)}, "power2.out")
            for tp in taps:
                if t + 0.25 < tp - 0.1 < t + 0.24 + hold:
                    hands_to(a, tp - 0.12, 0.09, {side: (tx + screen(a, side) * 10, ty + 8)})
                    hands_to(a, tp - 0.03, 0.07, {side: (tx, ty)}, "power2.in")
            a.rot(f"arm-{side}", 0, t + 0.24 + hold, 0.24, "power2.in")
            a.rot(f"fore-{side}", 0, t + 0.24 + hold, 0.24, "power2.in")
        else:
            if what == "shoulders":
                # hands on the shoulders, elbows out and down. A real arm can't do it (the upper arm is longer
                # than the forearm, so the elbow ends up behind the head and both arms vanish).
                g = geo(a, side)
                e = (g["S"][0] + screen(a, side) * g["L1"] * 0.62, g["S"][1] + g["L1"] * 0.5)
            else:
                e = rig4.elbow_for(a.mod, a.view, side, tx, ty, around)
            keys = [(t, 0.24, "power2.out", e, (tx, ty))]
            for tp in taps:
                if t + 0.25 < tp - 0.1 < t + 0.24 + hold:
                    keys += [(tp - 0.12, 0.09, "sine.out", e, (tx + screen(a, side) * 10, ty + 8)), (tp - 0.03, 0.07, "power2.in", e, (tx, ty))]
            rig4.rubber(a, side, keys, t + 0.48 + hold, 0.24)
    return t + 0.5 + hold


for _w in ("nose", "head", "ears", "eyes", "cheeks", "shoulders", "tummy", "knees", "toes", "mouth", "hips"):
    MOVES[f"touch_{_w}"] = (lambda w: lambda a, t, **kw: touch(a, t, w, **kw))(_w)


@move("head_shoulders_knees_toes")
def hskt(a, t, beat=0.7):
    for i, w in enumerate(("head", "shoulders", "knees", "toes", "knees", "toes")):
        touch(a, t + i * beat, w, hold=beat - 0.55)
    return t + 6 * beat + 0.1


@move("bend")
def bend(a, t, hold=0.8):
    return touch(a, t, "toes", hold)


@move("blow_kiss")
def blow_kiss(a, t):
    t = front(a, t)
    a.mouth("o", t)
    touch(a, t, "mouth", 0.35, "r")
    point(a, t + 0.85, "r", -150 if screen(a, "r") < 0 else -30, 0.5)
    a.mouth("smile", t + 1.0)
    hop(a, t + 0.85, 30, 0.4)
    return t + 1.9


# ------------------------------------------------------------------ locomotion (moves.py)
@move("skip")
def skip(a, t, dx=600, n=4, step=0.42):
    d = 1 if dx > 0 else -1
    if a.view != "side" or a.dir != d:
        t = a.turn("side", d, t)
    for i in range(n):
        tt = t + i * step
        lead, back = ("r", "l") if i % 2 == 0 else ("l", "r")
        hop(a, tt, 60, step)
        a.rot(f"leg-{lead}", -42, tt, step * 0.4, "power2.out")
        a.rot(f"shin-{lead}", 74, tt, step * 0.4, "power2.out")
        a.rot(f"leg-{lead}", 0, tt + step * 0.5, step * 0.5)
        a.rot(f"shin-{lead}", 0, tt + step * 0.5, step * 0.5)
        a.rot(f"leg-{back}", 12, tt, step * 0.4)
        a.rot(f"leg-{back}", 0, tt + step * 0.5, step * 0.5)
        a.rot(f"arm-{back}", -46, tt, step / 2)
        a.rot(f"fore-{back}", -40, tt, step / 2)
        a.rot(f"arm-{lead}", 26, tt, step / 2)
        a.rot(f"fore-{lead}", -10, tt, step / 2)
    slide(a, t, a.x + dx, n * step, "none")
    rest_arms(a, t + n * step, 0.2)
    return t + n * step + 0.2


@move("tiptoe")
def tiptoe(a, t, dx=360):
    d = 1 if dx > 0 else -1
    if a.view != "side" or a.dir != d:
        t = a.turn("side", d, t)
    # sneaky hands up in front, eyes to the side
    a.rot("arm-r", -34, t, 0.3)
    a.rot("fore-r", -86, t, 0.3)
    a.rot("arm-l", -20, t, 0.3)
    a.rot("fore-l", -90, t, 0.3)
    pupils(a, t, -6, -2)
    a._x0()
    end = a._gait(t + 0.1, a.x + dx, 0.9, 16, 50, 0.56, -2.5, 0, 0, 0, 0, arms=False)
    pupils(a, end, 0, 0)
    rest_arms(a, end, 0.3)
    return end + 0.3


@move("march")
def march(a, t, n=8, step=0.5):
    t = front(a, t)
    for i in range(n):
        side, other = ("r", "l") if i % 2 == 0 else ("l", "r")
        tt = t + i * step
        legs_front(a, tt, side, 44, step / 2)
        legs_front(a, tt + step / 2, side, 0, step / 2, "sine.in")
        body(a, tt, step / 2, "sine.out", y=-10)
        body(a, tt + step / 2, step / 2, "sine.in", y=0)
        g = geo(a, other)
        hands_to(a, tt, step * 0.6, {other: (g["S"][0] - screen(a, other) * hr(a) * 0.6, g["S"][1] + rig4.reach(g) * 0.3),
                                     side: (geo(a, side)["H"][0] + screen(a, side) * 8, geo(a, side)["H"][1] - 6)})
    rest_arms(a, t + n * step, 0.25)
    return t + n * step + 0.25


@move("zoom_in")
def zoom_in(a, t, frm=-1400, dur=0.6):
    a._x0()
    a.tw("", {"x": round(a.x + frm - a._x0(), 1)}, t - 0.01, "set")
    body(a, t, 0.1, skewX=-14 if frm < 0 else 14)
    a.tw("", {"x": round(a.x - a._x0(), 1), "duration": dur, "ease": "power3.out"}, t)
    body(a, t + dur, 0.3, "elastic.out(1, 0.4)", skewX=0)
    return t + dur + 0.3


@move("cartwheel")
def cartwheel(a, t, dx=520, dur=0.9):
    t = front(a, t)
    arms(a, t, 0.2, r=150, l=-150)
    a.tw(".flip", {"rotation": 360 if dx > 0 else -360, "transformOrigin": "50% 55%", "duration": dur, "ease": "power1.inOut"}, t)
    a.tw(".flip", {"rotation": 0}, t + dur + 0.01, "set")
    slide(a, t, a.x + dx, dur)
    rest_arms(a, t + dur, 0.3)
    return t + dur + 0.3


@move("roll")
def roll(a, t, dx=420, dur=0.8):
    t = front(a, t)
    body(a, t, 0.15, "power1.out", scaleY=0.7, scaleX=1.1)
    a.tw(".flip", {"rotation": 360 if dx > 0 else -360, "transformOrigin": "50% 55%", "duration": dur, "ease": "power1.inOut"}, t + 0.1)
    a.tw(".flip", {"rotation": 0}, t + dur + 0.12, "set")
    slide(a, t + 0.1, a.x + dx, dur)
    body(a, t + dur + 0.1, 0.3, "back.out(2)", scaleY=1, scaleX=1)
    return t + dur + 0.4


@move("airplane")
def airplane(a, t, dx=600, dur=2.0):
    d = 1 if dx > 0 else -1
    t = a.turn("3q", d, t) if (a.view != "3q" or a.dir != d) else t
    arms(a, t, 0.25, r=88, l=-88, fr=0, fl=0)
    n = int(dur / 0.5)
    for i in range(n):
        body(a, t + i * 0.5, 0.5, rotation=9 if i % 2 == 0 else -9)
        side = "r" if i % 2 == 0 else "l"
        legs_front(a, t + i * 0.5, side, 26, 0.25)
        legs_front(a, t + i * 0.5 + 0.25, side, 0, 0.25, "sine.in")
    slide(a, t, a.x + dx, dur, "sine.inOut")
    body(a, t + dur, 0.3, rotation=0)
    rest_arms(a, t + dur, 0.3)
    return t + dur + 0.3


# ------------------------------------------------------------------ whole-body actions (moves.py)
@move("cheer")
def cheer(a, t, dur=1.2):
    t = front(a, t)
    arms(a, t, 0.2, r=125, l=-125, fr=-10, fl=10, ease="back.out(2)")
    for i in range(int(dur / 0.3)):
        k = 12 if i % 2 else -12
        arms(a, t + 0.2 + i * 0.3, 0.15, r=125 + k, l=-125 - k)
    rest_arms(a, t + dur, 0.3)
    hop(a, t, 60, 0.5)
    a.mouth("wide", t)
    a.mouth("smile", t + dur)
    return t + dur + 0.3


@move("shimmy")
def shimmy(a, t, dur=1.4):
    t = front(a, t)
    hands_to(a, t, 0.2, {s: _touch_target(a, s, "hips")[0] for s in "rl"})
    n = int(dur / 0.12)
    for i in range(n):
        body(a, t + i * 0.12, 0.12, skewX=7 if i % 2 else -7)
    body(a, t + n * 0.12, 0.15, skewX=0)
    rest_arms(a, t + dur, 0.2)
    return t + dur + 0.2


@move("sway")
def sway(a, t, dur=2.4, beat=0.6):
    n = int(dur / beat)
    for i in range(n):
        s = 1 if i % 2 == 0 else -1
        body(a, t + i * beat, beat, rotation=6 * s)
        arms(a, t + i * beat, beat, r=-20 * s, l=-20 * s)
        a.rot("head", 4 * s, t + i * beat, beat)
    body(a, t + n * beat, 0.3, rotation=0)
    rest_arms(a, t + n * beat, 0.3)
    a.rot("head", 0, t + n * beat, 0.3)
    return t + n * beat + 0.3


@move("bow")
def bow(a, t, dur=1.0):
    """a polite bow: hand on the tummy, a little dip and a big head nod (no sideways tipping)"""
    t = front(a, t)
    a.fold(a._leg_len() * 0.28, t, 0.35, "power2.out")
    a.tw(a.part("head"), {"y": round(hr(a) * 0.22, 1), "duration": 0.35, "ease": "power2.out"}, t)
    pupils(a, t, 0, 8)
    eyes_closed(a, t + 0.25)
    eyes_closed(a, t + dur, False)
    hands_to(a, t, 0.35, {"r": _touch_target(a, "r", "tummy")[0]})
    body(a, t + dur, 0.35, rotation=0, scaleY=1, y=0)
    a.tw(a.part("head"), {"y": 0, "duration": 0.35}, t + dur)
    pupils(a, t + dur, 0, 0)
    rest_arms(a, t + dur, 0.35)
    return t + dur + 0.4


@move("surprised")
def surprised(a, t):
    t = front(a, t)
    hop(a, t, 110, 0.45)
    a.mouth("o", t)
    a.mouth("smile", t + 1.0)
    arms(a, t, 0.12, r=110, l=-110, fr=40, fl=-40, ease="back.out(3)")
    rest_arms(a, t + 0.8, 0.3)
    brows(a, t, -12, 0.1)
    brows(a, t + 0.8, 0, 0.3)
    return t + 1.1


@move("laugh")
def laugh(a, t, dur=1.2):
    t = front(a, t)
    a.mouth("wide", t)
    n = int(dur / 0.14)
    for i in range(n):
        body(a, t + i * 0.14, 0.07, y=-8 if i % 2 else 0)
    body(a, t + n * 0.14, 0.07, y=0)
    eyes_closed(a, t)
    eyes_closed(a, t + dur, False)
    a.rot("head", -8, t, 0.2)
    a.rot("head", 0, t + dur, 0.2)
    hands_to(a, t, 0.2, {s: _touch_target(a, s, "tummy")[0] for s in "rl"})
    rest_arms(a, t + dur, 0.3)
    a.mouth("smile", t + dur)
    return t + dur + 0.3


@move("shrug")
def shrug(a, t):
    t = front(a, t)
    q = {}
    for s in "rl":
        g = geo(a, s)
        q[s] = (g["S"][0] + screen(a, s) * rig4.reach(g) * 0.55, g["S"][1] + rig4.reach(g) * 0.45)
    hands_to(a, t, 0.25, q, "back.out(2)", out=-1)
    rest_arms(a, t + 0.9, 0.3)
    body(a, t, 0.25, y=-8)
    body(a, t + 0.65, 0.25, y=0)
    a.rot("head", 10, t, 0.25)
    a.rot("head", 0, t + 0.9, 0.3)
    brows(a, t, -8)
    brows(a, t + 0.9, 0)
    a.mouth("o", t)
    a.mouth("smile", t + 0.9)
    return t + 1.2


@move("think")
def think(a, t, dur=1.4):
    t = front(a, t)
    touch(a, t, "chin", dur - 0.3, "r")
    a.rot("head", 8, t, 0.3)
    pupils(a, t, 6, -6, 0.3)
    a.rot("head", 0, t + dur, 0.3)
    pupils(a, t + dur, 0, 0, 0.3)
    return t + dur + 0.3


@move("yawn")
def yawn(a, t, dur=1.6):
    t = front(a, t)
    a.mouth("o", t + 0.2)
    eyes_closed(a, t + 0.2, True, 0.3)
    arms(a, t, 0.6, r=122, l=-122, fr=28, fl=-28)
    rest_arms(a, t + dur - 0.3, 0.4)
    body(a, t, 0.6, scaleY=1.06)
    body(a, t + dur - 0.3, 0.4, scaleY=1)
    eyes_closed(a, t + dur, False, 0.3)
    a.mouth("smile", t + dur)
    return t + dur + 0.3


@move("sleep")
def sleep(a, t, dur=3.0):
    t = front(a, t)
    eyes_closed(a, t, True, 0.4)
    a.rot("head", 14, t, 0.6)
    a.mouth("o", t + 0.4)
    n = int(dur / 1.4)
    for i in range(n):
        body(a, t + i * 1.4, 0.7, scaleY=1.02)
        body(a, t + i * 1.4 + 0.7, 0.7, scaleY=1)
    return t + dur


@move("wake")
def wake(a, t):
    eyes_closed(a, t, False, 0.2)
    a.rot("head", 0, t, 0.3)
    a.mouth("smile", t)
    return surprised(a, t + 0.2)


@move("peekaboo")
def peekaboo(a, t, hold=0.8):
    t = front(a, t)
    touch(a, t, "eyes", hold)
    a.mouth("wide", t + hold + 0.3)
    arms(a, t + hold + 0.5, 0.15, r=110, l=-110, fr=40, fl=-40, ease="back.out(3)")
    rest_arms(a, t + hold + 1.0, 0.3)
    a.mouth("smile", t + hold + 1.1)
    hop(a, t + hold + 0.45, 50, 0.4)
    return t + hold + 1.3


@move("flap")
def flap(a, t, dur=1.2):
    """chicken wings: hands tucked at the armpits, elbows flap"""
    t = front(a, t)
    for i in range(int(dur / 0.2)):
        q = {}
        for s in "rl":
            g = geo(a, s)
            q[s] = (g["S"][0] - screen(a, s) * hr(a) * 0.4, g["S"][1] + hr(a) * 0.8)
        hands_to(a, t + i * 0.2, 0.1, q)
        for s in "rl":
            a.rot(f"arm-{s}", _map(a, (26 if i % 2 else 4) * (1 if s == "r" else -1)) + rig4.ik(a.mod, a.view, s, *q[s])[0],
                  t + i * 0.2 + 0.1, 0.1)
    rest_arms(a, t + dur, 0.3)
    n = int(dur / 0.1)
    for i in range(n):
        body(a, t + i * 0.1, 0.1, y=-14 if i % 2 == 0 else 0)
    body(a, t + n * 0.1, 0.1, y=0)
    return t + dur + 0.3


@move("drum")
def drum(a, t, hits=8, step=0.25):
    t = front(a, t)
    for i in range(hits):
        side = "r" if i % 2 == 0 else "l"
        hands_to(a, t + i * step, step / 2, pts(a, 0.25, 3.4, side))
        hands_to(a, t + i * step + step / 2, step / 2, pts(a, 0.5, 3.4, side), "power2.in")
        body(a, t + i * step, step / 2, y=-6)
        body(a, t + i * step + step / 2, step / 2, y=0)
    rest_arms(a, t + hits * step, 0.3)
    return t + hits * step + 0.3


@move("row")
def row(a, t, strokes=4, step=0.9):
    t = front(a, t)
    for i in range(strokes):
        tt = t + i * step
        hands_to(a, tt, step / 2, pts(a, 0.6, 2.0))
        hands_to(a, tt + step / 2, step / 2, pts(a, 0.3, 4.2))
        body(a, tt, step / 2, rotation=0, scaleY=0.96)
        body(a, tt + step / 2, step / 2, scaleY=1)
    rest_arms(a, t + strokes * step, 0.3)
    return t + strokes * step + 0.3


@move("conduct")
def conduct(a, t, dur=2.4, beat=0.6):
    t = front(a, t)
    for i in range(int(dur / beat)):
        ang = (120, 60, 90, 30)[i % 4]
        arms(a, t + i * beat, beat * 0.8, r=ang, fr=30, ease="back.out(2)")
    arms(a, t + dur, 0.3, r=0, fr=0)
    a.rot("head", 6, t, 0.3)
    a.rot("head", 0, t + dur, 0.3)
    eyes_closed(a, t + 0.3)
    eyes_closed(a, t + dur - 0.2, False)
    return t + dur + 0.3


@move("high_ten")
def high_ten(a, t):
    t = front(a, t)
    arms(a, t, 0.2, r=135, l=-135, fr=-30, fl=30, ease="back.out(2.5)")
    rest_arms(a, t + 0.9, 0.3)
    for i in range(4):
        body(a, t + i * 0.15, 0.15, y=-20 if i % 2 == 0 else 0)
    a.mouth("wide", t)
    a.mouth("smile", t + 0.9)
    return t + 1.2


@move("stretch")
def stretch(a, t, dur=1.4):
    t = front(a, t)
    body(a, t, 0.5, scaleY=1.08, scaleX=0.96)
    arms(a, t, 0.5, r=140, l=-140, fr=14, fl=-14)        # a big high V, never hidden behind a big head
    a.rot("head", -8, t + 0.5, 0.4)
    eyes_closed(a, t + 0.4)
    body(a, t + dur, 0.4, "back.out(2)", scaleY=1, scaleX=1)
    a.rot("head", 0, t + dur, 0.3)
    rest_arms(a, t + dur, 0.4)
    eyes_closed(a, t + dur, False)
    return t + dur + 0.4


@move("squat_jump")
def squat_jump(a, t):
    t = front(a, t)
    body(a, t, 0.25, "power2.out", scaleY=0.78, scaleX=1.1)
    body(a, t + 0.25, 0.35, "power2.out", y=-200, scaleY=1.1, scaleX=0.94)
    arms(a, t + 0.25, 0.25, r=125, l=-125, fr=-6, fl=6)
    body(a, t + 0.6, 0.35, "bounce.out", y=0, scaleY=1, scaleX=1)
    rest_arms(a, t + 0.8, 0.3)
    a.mouth("wide", t + 0.25)
    a.mouth("smile", t + 1.0)
    return t + 1.1


@move("dizzy")
def dizzy(a, t, dur=1.6):
    t = front(a, t)
    for i in range(int(dur / 0.4)):
        body(a, t + i * 0.4, 0.4, rotation=10 if i % 2 == 0 else -10)
        a.rot("head", 14 if i % 2 else -14, t + i * 0.4, 0.4)
    for i in range(int(dur / 0.2)):
        pupils(a, t + i * 0.2, 8 * math.cos(i * 1.6), 8 * math.sin(i * 1.6), 0.2)
    pupils(a, t + dur, 0, 0)
    body(a, t + dur, 0.3, rotation=0)
    a.rot("head", 0, t + dur, 0.3)
    a.mouth("o", t)
    a.mouth("smile", t + dur)
    return t + dur + 0.3


@move("hula")
def hula(a, t, dur=2.0):
    t = front(a, t)
    for i in range(int(dur / 0.25)):
        body(a, t + i * 0.25, 0.25, x=12 * math.cos(i * math.pi / 2), skewX=6 * math.sin(i * math.pi / 2))
    for i in range(int(dur / 0.5)):
        s = 1 if i % 2 == 0 else -1
        arms(a, t + i * 0.5, 0.5, r=80 + 12 * s, l=-80 + 12 * s, fr=40 * s, fl=40 * s)
    rest_arms(a, t + dur, 0.3)
    body(a, t + dur, 0.3, x=0, skewX=0)
    return t + dur + 0.3


@move("hug")
def hug(a, t, dur=1.2, toward=1):
    """arms wrap forward (pair with another character moving close)"""
    t = front(a, t)
    hands_to(a, t, 0.3, pts(a, 0.36, 1.6), out=1)
    eyes_closed(a, t + 0.2)
    eyes_closed(a, t + dur, False)
    a.mouth("smile", t)
    body(a, t, 0.3, rotation=6 * toward)
    body(a, t + dur, 0.3, rotation=0)
    rest_arms(a, t + dur, 0.3)
    return t + dur + 0.3


@move("sing")
def sing(a, t, words=None):
    """mouth shapes from word timings [{'w','s','e'}]: open on each word, closed in the gaps"""
    if not words:
        words = [{"w": w, "s": t + i * 0.4, "e": t + i * 0.4 + 0.3} for i, w in enumerate(("la", "la", "loo!", "la"))]
    last_e = None
    for w in words:
        txt = w["w"].lower()
        shape = "o" if any(v in txt for v in ("oo", "ou", "o!", "whee")) else ("wide" if txt.endswith("!") or len(txt) > 5 else "open")
        if last_e is not None and w["s"] - last_e > 0.12:
            a.mouth("smile", last_e)
        a.mouth(shape, w["s"])
        if w["e"] - w["s"] > 0.3:
            a.mouth("open" if shape != "open" else "o", (w["s"] + w["e"]) / 2)
        last_e = w["e"]
    a.mouth("smile", last_e + 0.05)
    return last_e + 0.1
