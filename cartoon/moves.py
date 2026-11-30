"""Move library (works for every character key). Each move: fn(st, k, t, ...) and returns the end time.
Combined with rig2d's own moves (walk_legs, hop, jump, spin, wave, dance, wiggle, clap, clap_seq, point,
rubber_point, hands_to, stomp, wag, nod, look, mouth, sing) and family_song's touch/bend.

    MOVES = {name: fn}; moves.do(st, name, k, t) plays one at time t
"""
import math
from rig2d import CAST, HANDS, HUMAN, BODY_CX, HAND_R

MOVES = {}


def move(name):
    def deco(fn):
        MOVES[name] = fn
        return fn
    return deco


def P(k):
    return CAST[k][1]


def arms(st, k, t, dur, r=None, l=None, fr=None, fl=None, ease="sine.inOut"):
    if r is not None:
        st.rot(k, "arm-r", r, t, dur, ease)
    if l is not None:
        st.rot(k, "arm-l", l, t, dur, ease)
    if fr is not None:
        st.rot(k, "fore-r", fr, t, dur, ease)
    if fl is not None:
        st.rot(k, "fore-l", fl, t, dur, ease)


def body(st, k, t, dur, ease="sine.inOut", **props):
    props.setdefault("transformOrigin", "50% 100%")
    st.tw(f"#c-{k} svg", dict(props, duration=dur, ease=ease), t)


def eyes(st, k, t, closed, dur=0.08):
    st.tw(f"#c-{k} .{P(k)}-lid", {"scaleY": 1 if closed else 0.001, "transformOrigin": "50% 0%", "duration": dur}, t)


def human(k):
    return k in HUMAN and P(k) != "bs"


def pts(st, k, y_frac, gap_mult, dx=(0, 0)):
    """hand targets: y as a fraction of arm length below the shoulder, gap in hand radii either side of centre"""
    piv = CAST[k][5]
    p = P(k)
    sx, sy = piv[f"{p}-arm-r"]
    ex, ey = piv[f"{p}-fore-r"]
    hx, hy = HANDS[k]["r"]
    L = math.hypot(ex - sx, ey - sy) + math.hypot(hx - ex, hy - ey)
    cx = BODY_CX[k]
    g = HAND_R[k] * gap_mult
    return {"r": (cx - g + dx[0], sy + y_frac * L), "l": (cx + g + dx[1], sy + y_frac * L)}


def hands(st, k, t, dur, y_frac, gap_mult, ease="sine.inOut", only=None):
    q = pts(st, k, y_frac, gap_mult)
    if only:
        q = {only: q[only]}
    st.hands_to(k, t, dur, q, ease)


# ------------------------------------------------------------------ locomotion
@move("run")
def run(st, k, t, dx=900, dur=1.2):
    """fast run across with a forward lean and quick steps"""
    body(st, k, t, 0.15, rotation=7 if dx > 0 else -7)
    st.tw(f"#c-{k}", {"x": f"+={dx}", "duration": dur, "ease": "power1.inOut"}, t)
    st.walk_legs(k, t, t + dur, 0.13)
    body(st, k, t + dur, 0.2, rotation=0)
    return t + dur + 0.2


@move("skip")
def skip(st, k, t, dx=700, n=4, step=0.42):
    for i in range(n):
        tt = t + i * step
        st.hop(k, tt, 70, step)
        st.rot(k, "leg-r" if i % 2 else "leg-l", -24 if i % 2 else 24, tt, step / 2)
        st.rot(k, "leg-r" if i % 2 else "leg-l", 0, tt + step / 2, step / 2)
        if human(k):
            arms(st, k, tt, step / 2, r=40 if i % 2 else -20, l=20 if i % 2 else -40)
    st.tw(f"#c-{k}", {"x": f"+={dx}", "duration": n * step, "ease": "none"}, t)
    if human(k):
        arms(st, k, t + n * step, 0.2, r=0, l=0)
    return t + n * step


@move("tiptoe")
def tiptoe(st, k, t, dx=400, n=6, step=0.38):
    body(st, k, t, 0.2, scaleY=1.04)
    if human(k):
        hands(st, k, t, 0.3, 0.3, 3.0)
    for i in range(n):
        st.tw(f"#c-{k} svg", {"y": -16, "duration": step / 2, "yoyo": True, "repeat": 1, "ease": "sine.inOut"}, t + i * step)
        st.rot(k, "leg-r" if i % 2 else "leg-l", 12, t + i * step, step / 2)
        st.rot(k, "leg-r" if i % 2 else "leg-l", 0, t + i * step + step / 2, step / 2)
    st.tw(f"#c-{k}", {"x": f"+={dx}", "duration": n * step, "ease": "none"}, t)
    eyes(st, k, t + 0.2, False)
    body(st, k, t + n * step, 0.2, scaleY=1)
    if human(k):
        arms(st, k, t + n * step, 0.3, r=0, l=0, fr=0, fl=0)
    return t + n * step + 0.3


@move("march")
def march(st, k, t, n=8, step=0.5):
    for i in range(n):
        s = 1 if i % 2 == 0 else -1
        st.rot(k, "leg-r" if s > 0 else "leg-l", -30 * s if s > 0 else 30, t + i * step, step / 2)
        st.rot(k, "leg-r" if s > 0 else "leg-l", 0, t + i * step + step / 2, step / 2)
        if human(k):
            arms(st, k, t + i * step, step, r=-50 * s, l=-50 * s)
        st.tw(f"#c-{k} svg", {"y": -10, "duration": step / 2, "yoyo": True, "repeat": 1}, t + i * step)
    if human(k):
        arms(st, k, t + n * step, 0.2, r=0, l=0)
    return t + n * step


@move("zoom_in")
def zoom_in(st, k, t, frm=-1400, dur=0.6):
    st.set(f"#c-{k}", {"x": frm, "opacity": 1}, t - 0.01)
    body(st, k, t, 0.1, skewX=-14 if frm < 0 else 14)
    st.tw(f"#c-{k}", {"x": 0, "duration": dur, "ease": "power3.out"}, t)
    body(st, k, t + dur, 0.3, ease="elastic.out(1, 0.4)", skewX=0)
    return t + dur + 0.3


@move("cartwheel")
def cartwheel(st, k, t, dx=500, dur=0.9):
    st.tw(f"#c-{k}", {"x": f"+={dx}", "duration": dur, "ease": "power1.inOut"}, t)
    body(st, k, t, dur, ease="power1.inOut", rotation=360 if dx > 0 else -360, transformOrigin="50% 55%")
    st.set(f"#c-{k} svg", {"rotation": 0}, t + dur + 0.01)
    if human(k):
        arms(st, k, t, 0.2, r=150, l=-150)
        arms(st, k, t + dur, 0.3, r=0, l=0)
    return t + dur + 0.3


@move("roll")
def roll(st, k, t, dx=400, dur=0.8):
    body(st, k, t, 0.15, scaleY=0.7, scaleX=1.1)
    st.tw(f"#c-{k}", {"x": f"+={dx}", "duration": dur, "ease": "power1.inOut"}, t + 0.1)
    body(st, k, t + 0.1, dur, ease="power1.inOut", rotation=360, transformOrigin="50% 70%")
    st.set(f"#c-{k} svg", {"rotation": 0}, t + dur + 0.12)
    body(st, k, t + dur + 0.1, 0.3, ease="back.out(2)", scaleY=1, scaleX=1)
    return t + dur + 0.4


# ------------------------------------------------------------------ whole-body actions
@move("cheer")
def cheer(st, k, t, dur=1.2):
    if human(k):
        arms(st, k, t, 0.2, r=150, l=-150, fr=-20, fl=20, ease="back.out(2)")
        for i in range(int(dur / 0.3)):
            arms(st, k, t + 0.2 + i * 0.3, 0.15, r=150 + (12 if i % 2 else -12), l=-150 - (12 if i % 2 else -12))
        arms(st, k, t + dur, 0.3, r=0, l=0, fr=0, fl=0)
    st.hop(k, t, 60, 0.5)
    st.mouth(k, "wide", t)
    st.mouth(k, "smile", t + dur)
    return t + dur + 0.3


@move("shimmy")
def shimmy(st, k, t, dur=1.2):
    n = int(dur / 0.12)
    for i in range(n):
        body(st, k, t + i * 0.12, 0.12, skewX=8 if i % 2 else -8)
    body(st, k, t + n * 0.12, 0.15, skewX=0)
    if human(k):
        hands(st, k, t, 0.2, 0.62, 5.0)
        st.arms_rest(k, t + dur, 0.2)
    return t + dur + 0.2


@move("twirl")
def twirl(st, k, t, turns=2, dur=1.0):
    for i in range(turns):
        st.spin(k, t + i * dur / turns, dur / turns)
    if human(k):
        arms(st, k, t, 0.2, r=150, l=-150)
        arms(st, k, t + dur, 0.3, r=0, l=0)
    return t + dur + 0.3


@move("sway")
def sway(st, k, t, dur=2.4, beat=0.6):
    n = int(dur / beat)
    for i in range(n):
        body(st, k, t + i * beat, beat, rotation=6 if i % 2 == 0 else -6)
        if human(k):
            arms(st, k, t + i * beat, beat, r=20 if i % 2 else -20, l=20 if i % 2 else -20)
    body(st, k, t + n * beat, 0.3, rotation=0)
    if human(k):
        arms(st, k, t + n * beat, 0.3, r=0, l=0)
    return t + dur + 0.3


@move("bow")
def bow(st, k, t, dur=1.0):
    body(st, k, t, 0.35, scaleY=0.86, skewY=0)
    st.rot(k, "head", 20, t, 0.35)
    if human(k):
        hands(st, k, t, 0.35, 0.52, 0.5, only="r")
    body(st, k, t + dur, 0.35, scaleY=1)
    st.rot(k, "head", 0, t + dur, 0.35)
    if human(k):
        st.arms_rest(k, t + dur, 0.35)
    return t + dur + 0.4


@move("surprised")
def surprised(st, k, t):
    st.hop(k, t, 110, 0.45)
    st.mouth(k, "o", t)
    st.mouth(k, "smile", t + 1.0)
    if human(k):
        arms(st, k, t, 0.12, r=110, l=-110, fr=40, fl=-40, ease="back.out(3)")
        arms(st, k, t + 0.8, 0.3, r=0, l=0, fr=0, fl=0)
    st.tw(f"#c-{k} .{P(k)}-brows", {"y": -10, "duration": 0.1}, t)
    st.tw(f"#c-{k} .{P(k)}-brows", {"y": 0, "duration": 0.3}, t + 0.8)
    return t + 1.1


@move("laugh")
def laugh(st, k, t, dur=1.2):
    st.mouth(k, "wide", t)
    n = int(dur / 0.14)
    for i in range(n):
        st.tw(f"#c-{k} svg", {"y": -8 if i % 2 else 0, "duration": 0.07}, t + i * 0.14)
    eyes(st, k, t, True)
    eyes(st, k, t + dur, False)
    st.rot(k, "head", -8, t, 0.2)
    st.rot(k, "head", 0, t + dur, 0.2)
    if human(k):
        hands(st, k, t, 0.2, 0.55, 1.6)
        st.arms_rest(k, t + dur, 0.3)
    st.mouth(k, "smile", t + dur)
    return t + dur + 0.3


@move("shrug")
def shrug(st, k, t):
    if human(k):
        hands(st, k, t, 0.25, 0.25, 7.0, "back.out(2)")
        st.arms_rest(k, t + 0.9, 0.3)
    st.tw(f"#c-{k} svg", {"y": -8, "duration": 0.25, "yoyo": True, "repeat": 1, "repeatDelay": 0.4}, t)
    st.rot(k, "head", 10, t, 0.25)
    st.rot(k, "head", 0, t + 0.9, 0.3)
    return t + 1.2


@move("think")
def think(st, k, t, dur=1.4):
    if human(k):
        hands(st, k, t, 0.3, -0.1, 0.4, only="r")
        st.arms_rest(k, t + dur, 0.3)
    st.rot(k, "head", 8, t, 0.3)
    st.look(k, t, 6, 0.3)
    st.tw(f"#c-{k} .{P(k)}-pupils", {"y": -6, "duration": 0.3}, t)
    st.rot(k, "head", 0, t + dur, 0.3)
    st.look(k, t + dur, 0, 0.3)
    st.tw(f"#c-{k} .{P(k)}-pupils", {"y": 0, "duration": 0.3}, t + dur)
    return t + dur + 0.3


@move("yawn")
def yawn(st, k, t, dur=1.6):
    st.mouth(k, "o", t + 0.2)
    eyes(st, k, t + 0.2, True, 0.3)
    if human(k):
        arms(st, k, t, 0.6, r=160, l=-160)
        arms(st, k, t + dur - 0.3, 0.4, r=0, l=0)
    body(st, k, t, 0.6, scaleY=1.06)
    body(st, k, t + dur - 0.3, 0.4, scaleY=1)
    eyes(st, k, t + dur, False, 0.3)
    st.mouth(k, "smile", t + dur)
    return t + dur + 0.3


@move("sleep")
def sleep(st, k, t, dur=3.0):
    eyes(st, k, t, True, 0.4)
    st.rot(k, "head", 14, t, 0.6)
    st.mouth(k, "o", t + 0.4)
    n = int(dur / 1.4)
    for i in range(n):
        body(st, k, t + i * 1.4, 0.7, scaleY=1.02)
        body(st, k, t + i * 1.4 + 0.7, 0.7, scaleY=1)
    return t + dur


@move("wake")
def wake(st, k, t):
    eyes(st, k, t, False, 0.2)
    st.rot(k, "head", 0, t, 0.3)
    st.mouth(k, "smile", t)
    return surprised(st, k, t + 0.2)


@move("peekaboo")
def peekaboo(st, k, t, hold=0.8):
    if human(k):
        hands(st, k, t, 0.25, -0.16, 1.0)
        hands(st, k, t + hold + 0.25, 0.15, -0.05, 9.0, "back.out(3)")
        st.arms_rest(k, t + hold + 0.9, 0.3)
    eyes(st, k, t, True)
    eyes(st, k, t + hold + 0.25, False)
    st.mouth(k, "wide", t + hold + 0.25)
    st.mouth(k, "smile", t + hold + 1.0)
    st.hop(k, t + hold + 0.25, 50, 0.4)
    return t + hold + 1.2


@move("airplane")
def airplane(st, k, t, dur=2.0, dx=600):
    if human(k):
        arms(st, k, t, 0.25, r=90, l=-90)
    n = int(dur / 0.5)
    for i in range(n):
        body(st, k, t + i * 0.5, 0.5, rotation=10 if i % 2 == 0 else -10)
    st.tw(f"#c-{k}", {"x": f"+={dx}", "duration": dur, "ease": "sine.inOut"}, t)
    st.walk_legs(k, t, t + dur, 0.18)
    body(st, k, t + dur, 0.3, rotation=0)
    if human(k):
        arms(st, k, t + dur, 0.3, r=0, l=0)
    return t + dur + 0.3


@move("flap")
def flap(st, k, t, dur=1.2):
    """chicken / bird wings"""
    if human(k):
        for i in range(int(dur / 0.2)):
            hands(st, k, t + i * 0.2, 0.1, 0.12, 2.6 if i % 2 else 4.2)
        st.arms_rest(k, t + dur, 0.3)
    st.tw(f"#c-{k} svg", {"y": -14, "duration": 0.1, "yoyo": True, "repeat": int(dur / 0.1)}, t)
    return t + dur + 0.3


@move("drum")
def drum(st, k, t, hits=8, step=0.25):
    if human(k):
        for i in range(hits):
            side = "r" if i % 2 == 0 else "l"
            hands(st, k, t + i * step, step / 2, 0.3, 3.4, only=side)
            hands(st, k, t + i * step + step / 2, step / 2, 0.5, 3.4, "power2.in", only=side)
        st.arms_rest(k, t + hits * step, 0.3)
    st.tw(f"#c-{k} svg", {"y": -6, "duration": step / 2, "yoyo": True, "repeat": hits * 2 - 1}, t)
    return t + hits * step + 0.3


@move("row")
def row(st, k, t, strokes=4, step=0.9):
    if human(k):
        for i in range(strokes):
            tt = t + i * step
            hands(st, k, tt, step / 2, 0.62, 2.0)
            hands(st, k, tt + step / 2, step / 2, 0.32, 4.0)
        st.arms_rest(k, t + strokes * step, 0.3)
    for i in range(strokes):
        body(st, k, t + i * step, step / 2, rotation=-6)
        body(st, k, t + i * step + step / 2, step / 2, rotation=4)
    body(st, k, t + strokes * step, 0.3, rotation=0)
    return t + strokes * step + 0.3


@move("conduct")
def conduct(st, k, t, dur=2.4, beat=0.6):
    if human(k):
        for i in range(int(dur / beat)):
            a = (120, 60, 90, 30)[i % 4]
            st.rot(k, "arm-r", a, t + i * beat, beat * 0.8, "back.out(2)")
            st.rot(k, "fore-r", 30, t + i * beat, beat * 0.8)
        arms(st, k, t + dur, 0.3, r=0, fr=0)
    st.rot(k, "head", 6, t, 0.3)
    st.rot(k, "head", 0, t + dur, 0.3)
    return t + dur + 0.3


@move("high_ten")
def high_ten(st, k, t):
    """both hands up, fingers spread, little bounce"""
    if human(k):
        arms(st, k, t, 0.2, r=135, l=-135, fr=-30, fl=30, ease="back.out(2.5)")
        arms(st, k, t + 0.9, 0.3, r=0, l=0, fr=0, fl=0)
    st.tw(f"#c-{k} svg", {"y": -20, "duration": 0.15, "yoyo": True, "repeat": 3}, t)
    return t + 1.2


@move("stretch")
def stretch(st, k, t, dur=1.4):
    body(st, k, t, 0.5, scaleY=1.08, scaleX=0.96)
    if human(k):
        arms(st, k, t, 0.5, r=170, l=-170)
    st.rot(k, "head", -8, t + 0.5, 0.4)
    body(st, k, t + dur, 0.4, ease="back.out(2)", scaleY=1, scaleX=1)
    st.rot(k, "head", 0, t + dur, 0.3)
    if human(k):
        arms(st, k, t + dur, 0.4, r=0, l=0)
    return t + dur + 0.4


@move("squat_jump")
def squat_jump(st, k, t):
    body(st, k, t, 0.25, scaleY=0.78, scaleX=1.1)
    st.tw(f"#c-{k} svg", {"y": -200, "scaleY": 1.1, "scaleX": 0.94, "duration": 0.35, "ease": "power2.out"}, t + 0.25)
    if human(k):
        arms(st, k, t + 0.25, 0.25, r=170, l=-170)
    st.tw(f"#c-{k} svg", {"y": 0, "scaleY": 1, "scaleX": 1, "duration": 0.35, "ease": "bounce.out"}, t + 0.6)
    if human(k):
        arms(st, k, t + 0.8, 0.3, r=0, l=0)
    return t + 1.1


@move("dizzy")
def dizzy(st, k, t, dur=1.6):
    for i in range(int(dur / 0.4)):
        body(st, k, t + i * 0.4, 0.4, rotation=10 if i % 2 == 0 else -10, transformOrigin="50% 90%")
        st.rot(k, "head", 14 if i % 2 else -14, t + i * 0.4, 0.4)
    st.tw(f"#c-{k} .{P(k)}-pupils", {"x": 8, "duration": 0.2, "yoyo": True, "repeat": int(dur / 0.2)}, t)
    body(st, k, t + dur, 0.3, rotation=0)
    st.rot(k, "head", 0, t + dur, 0.3)
    return t + dur + 0.3


@move("hula")
def hula(st, k, t, dur=2.0):
    for i in range(int(dur / 0.25)):
        body(st, k, t + i * 0.25, 0.25, x=12 * math.cos(i * math.pi / 2), skewX=6 * math.sin(i * math.pi / 2))
    if human(k):
        arms(st, k, t, 0.3, r=80, l=-80, fr=40, fl=-40)
        arms(st, k, t + dur, 0.3, r=0, l=0, fr=0, fl=0)
    body(st, k, t + dur, 0.3, x=0, skewX=0)
    return t + dur + 0.3


@move("hug")
def hug(st, k, t, dur=1.2, toward=1):
    """arms wrap forward (pair with another character moving close)"""
    if human(k):
        hands(st, k, t, 0.3, 0.38, 2.2)
        st.arms_rest(k, t + dur, 0.3)
    eyes(st, k, t + 0.2, True)
    eyes(st, k, t + dur, False)
    st.mouth(k, "smile", t)
    body(st, k, t, 0.3, rotation=6 * toward)
    body(st, k, t + dur, 0.3, rotation=0)
    return t + dur + 0.3


def do(st, name, k, t, **kw):
    return MOVES[name](st, k, t, **kw)
