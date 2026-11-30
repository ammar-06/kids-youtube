"""Animate the 2D cast with GSAP: one Stage collects characters, scenery and tweens, then writes a Hyperframes page.

Every move is a timeline tween at a fixed time, so any frame can be seeked (Hyperframes renders deterministically).
Characters sit in a wrapper <div id="c-NAME"> (whole-body moves: x/y/scale/rotation) holding their rigged SVG.
"""
import json
import math
import os
import random
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import animals2d, family2d, mo2d, people2d  # noqa: E402

# name -> (svg maker, prefix, viewBox w, h, real height in "units", part pivots)
CAST = {
    "mo": (mo2d.mo_svg, "mo", 400, 640, 0.92, mo2d.PIVOTS),
    "zara": (people2d.zara, "zr", 400, 640, 0.95, people2d.PIVOTS["zara"]),
    "mom": (people2d.mom, "mm", 400, 900, 1.62, people2d.PIVOTS["mom"]),
    "dad": (people2d.dad, "dd", 400, 900, 1.72, people2d.PIVOTS["dad"]),
    "grandpa": (family2d.grandpa, "gp", 480, 900, 1.6, family2d.PIVOTS["grandpa"]),
    "biscuit": (family2d.biscuit, "bs", 420, 640, 0.78, family2d.PIVOTS["biscuit"]),
}
for _n, _h in (("cow", 0.95), ("pig", 0.72), ("duck", 0.55), ("sheep", 0.78), ("horse", 1.05), ("chicken", 0.55)):
    _p = animals2d.PREFIX[_n]
    CAST[_n] = (animals2d.ANIMALS[_n], _p, 400, 420, _h, {f"{_p}-head": animals2d.HEAD_PIVOT[_n]})

HUMAN = {"mo", "zara", "mom", "dad", "grandpa", "biscuit"}
# rest position of the character's own right hand (viewBox units); left hand mirrors it around BODY_CX
HANDS = {"mo": {"r": (50, 486)}, "zara": {"r": (54, 484)}, "mom": {"r": (54, 556)}, "dad": {"r": (48, 566)},
         "grandpa": {"r": (62, 650)}, "biscuit": {"r": (72, 432)}}
BODY_CX = {"mo": 200, "zara": 200, "mom": 200, "dad": 200, "grandpa": 240, "biscuit": 210}
HAND_R = {"mo": 17, "zara": 17, "mom": 18, "dad": 20, "grandpa": 22, "biscuit": 26}
HEAD_C = {"mo": (214, 132), "zara": (204, 128), "mom": (150, 96), "dad": (160, 98), "grandpa": (262, 146), "biscuit": (160, 122)}  # (centre y, half width)
HEAD_TOP = {"mo": 22, "zara": 64, "mom": 30, "dad": 36, "grandpa": -24, "biscuit": 34}
ARM_LOOK = {   # skin, skin dark, sleeve colour, arm width
    "mo": ("#d9996b", "#b8754c", "#4cb050", 27), "zara": ("#cf9168", "#ad6e47", "#9b6ad0", 27),
    "mom": ("#d49a70", "#b0744c", "#3f9a96", 26), "dad": ("#cc9068", "#a86c46", "#e8875a", 30),
    "grandpa": ("#d7a07a", "#b27852", "#e8504a", 36), "biscuit": ("#d9a15a", "#b07535", None, 42)}


def rubber_svg(name, vw, vh):
    """stretchy cartoon arms drawn over the head, hidden until a high clap needs them"""
    skin, dark, sleeve, w = ARM_LOOK[name]
    out = f'<svg class="rub" viewBox="0 0 {vw} {vh}"><g id="rb-{name}" opacity="0">'
    for side in ("r", "l"):
        out += (f'<polyline id="rb-{name}-{side}-o" points="0,0 0,0 0,0" fill="none" stroke="{dark}" stroke-width="{w + 3}" stroke-linecap="round" stroke-linejoin="round"/>'
                f'<polyline id="rb-{name}-{side}-f" points="0,0 0,0 0,0" fill="none" stroke="{skin}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
                + (f'<circle id="rb-{name}-{side}-s" r="{w * 0.85:.0f}" fill="{sleeve}"/>' if sleeve else "")
                + f'<circle id="rb-{name}-{side}-h" r="{HAND_R[name] * 1.05:.0f}" fill="{skin}" stroke="{dark}" stroke-width="2.5"/>')
    return out + '</g></svg>'


for _n, _h in HANDS.items():
    _x, _y = _h["r"]
    _h["l"] = (2 * BODY_CX[_n] - _x, _y)
NAMES = {"mo": "Mo", "zara": "Zara", "mom": "Mom", "dad": "Dad", "grandpa": "Grandpa", "biscuit": "Biscuit"}


class Stage:
    def __init__(self, duration, unit_px=430, ground_y=930, width=1920, height=1080, cam_origin=(960, 700)):
        self.D = duration
        self.W, self.H = width, height
        self.cam_origin = cam_origin
        self.unit = unit_px          # screen px for 1 unit of character height
        self.ground = ground_y
        self.js = []
        self.html = []
        self.ui = []
        self.layers = {}
        self.chars = {}
        self.rnd = random.Random(5)

    # ------------------------------------------------------------------ low level
    def tw(self, sel, props, t, kind="to"):
        if t < 0:
            t = 0
        self.js.append(f"tl.{kind}({json.dumps(sel)}, {json.dumps(props)}, {t:.3f});")

    def set(self, sel, props, t):
        self.tw(sel, props, t, "set")

    def part(self, name, part):
        return f"#c-{name} .{CAST[name][1]}-{part}"

    def rot(self, name, part, ang, t, dur, ease="sine.inOut"):
        p = CAST[name][1]
        key = f"{p}-{part}"
        piv = CAST[name][5].get(key)
        if piv is None:
            return
        self.tw(f"#c-{name} .{key}", {"rotation": ang, "svgOrigin": f"{piv[0]} {piv[1]}", "duration": dur, "ease": ease}, t)

    def camera(self, t, scale=1.0, y=0, x=0, dur=1.0, ease="power2.inOut"):
        """camera move with parallax: the far hills move half as much, the sky barely at all"""
        self.tw("#cam", {"scale": scale, "x": x, "y": y, "duration": dur, "ease": ease}, t)
        self.tw("#lfar", {"scale": 1 + (scale - 1) * 0.5, "x": x * 0.5, "y": y * 0.5, "duration": dur, "ease": ease}, t)
        self.tw("#lsky", {"scale": 1 + (scale - 1) * 0.12, "x": x * 0.12, "y": y * 0.12, "duration": dur, "ease": ease}, t)

    # ------------------------------------------------------------------ setup
    def add(self, name, x, scale=1.0, z=10, flip=False, hidden=False, y=0):
        """x = screen x of the character's centre; feet on the ground line."""
        mk, p, vw, vh, units, piv = CAST[name]
        h = units * self.unit * scale
        w = h * vw / vh
        style = (f"position:absolute;left:{x - w / 2:.0f}px;top:{self.ground - h + y:.0f}px;width:{w:.0f}px;height:{h:.0f}px;z-index:{z};"
                 + ("opacity:0;" if hidden else ""))
        self.html.append(f'<div class="char" id="c-{name}" style="{style}">{mk()}{rubber_svg(name, vw, vh) if name in HANDS else ""}</div>')
        self.chars[name] = dict(x=x, w=w, h=h)
        if flip:
            self.set(f"#c-{name}", {"scaleX": -1}, 0)
        return self

    def scenery(self, svg):
        self.html.insert(0, svg)

    def overlay(self, html, ui=False):
        (self.ui if ui else self.html).append(html)

    # ------------------------------------------------------------------ whole-body moves
    def enter(self, name, t, frm="left", dur=1.6, walk=True):
        c = self.chars[name]
        dx = -1300 if frm == "left" else 1300
        self.set(f"#c-{name}", {"opacity": 1, "x": dx}, max(0, t - 0.01))
        self.tw(f"#c-{name}", {"x": 0, "duration": dur, "ease": "power1.out"}, t)
        if walk:
            self.walk_legs(name, t, t + dur)

    def exit(self, name, t, to="right", dur=1.4):
        dx = 1400 if to == "right" else -1400
        self.tw(f"#c-{name}", {"x": dx, "duration": dur, "ease": "power1.in"}, t)
        self.walk_legs(name, t, t + dur)

    def pop_in(self, name, t):
        self.set(f"#c-{name}", {"opacity": 1, "scale": 0, "transformOrigin": "50% 100%"}, t)
        self.tw(f"#c-{name}", {"scale": 1, "duration": 0.45, "ease": "back.out(2.2)"}, t)

    def move_to(self, name, x, t, dur=1.0):
        self.tw(f"#c-{name}", {"x": x - self.chars[name]["x"], "duration": dur, "ease": "power1.inOut"}, t)
        self.walk_legs(name, t, t + dur)

    def bob(self, name, t0, t1, beat=0.55, amp=8):
        i = 0
        t = t0
        while t < t1 - 0.05:
            self.tw(f"#c-{name}", {"y": -amp if i % 2 == 0 else 0, "duration": beat, "ease": "sine.inOut"}, t)
            t += beat
            i += 1
        self.tw(f"#c-{name}", {"y": 0, "duration": 0.2}, t1)

    def walk_legs(self, name, t0, t1, step=0.28):
        p = CAST[name][1]
        if name in HUMAN:
            n = 0
            t = t0
            while t < t1 - 0.05:
                s = 1 if n % 2 == 0 else -1
                self.rot(name, "leg-r", 14 * s, t, step)
                self.rot(name, "leg-l", -14 * s, t, step)
                self.rot(name, "arm-r", -10 * s, t, step)
                self.rot(name, "arm-l", -10 * s, t, step)
                t += step
                n += 1
            for prt in ("leg-r", "leg-l", "arm-r", "arm-l"):
                self.rot(name, prt, 0, t1, 0.2)
        else:   # animals: alternate leg sets lift, body rocks
            n = 0
            t = t0
            while t < t1 - 0.05:
                a, b = ("leg-a", "leg-b") if n % 2 == 0 else ("leg-b", "leg-a")
                self.tw(f"#c-{name} .{p}-{a}", {"y": -16, "duration": step / 2, "ease": "sine.out"}, t)
                self.tw(f"#c-{name} .{p}-{a}", {"y": 0, "duration": step / 2, "ease": "sine.in"}, t + step / 2)
                self.tw(f"#c-{name} svg", {"rotation": 2.5 if n % 2 == 0 else -2.5, "transformOrigin": "50% 100%", "duration": step, "ease": "sine.inOut"}, t)
                t += step
                n += 1
            self.tw(f"#c-{name} svg", {"rotation": 0, "duration": 0.2}, t1)

    def jump(self, name, t, height=160, arms=True):
        sel = f"#c-{name} svg"
        self.tw(sel, {"scaleY": 0.88, "scaleX": 1.07, "transformOrigin": "50% 100%", "duration": 0.13}, t)
        self.tw(sel, {"scaleY": 1.06, "scaleX": 0.96, "y": -height, "duration": 0.33, "ease": "power2.out"}, t + 0.13)
        self.tw(sel, {"scaleY": 1, "scaleX": 1, "y": 0, "duration": 0.3, "ease": "power2.in"}, t + 0.46)
        self.tw(sel, {"scaleY": 0.9, "scaleX": 1.06, "duration": 0.08}, t + 0.76)
        self.tw(sel, {"scaleY": 1, "scaleX": 1, "duration": 0.22, "ease": "back.out(3)"}, t + 0.84)
        if arms and name in HUMAN:
            self.rot(name, "arm-r", 140, t + 0.13, 0.25)
            self.rot(name, "arm-l", -140, t + 0.13, 0.25)
            self.rot(name, "arm-r", 0, t + 0.6, 0.3)
            self.rot(name, "arm-l", 0, t + 0.6, 0.3)

    def hop(self, name, t, height=90, dur=0.48):
        sel = f"#c-{name} svg"
        q = dur / 4
        self.tw(sel, {"scaleY": 0.9, "scaleX": 1.05, "transformOrigin": "50% 100%", "duration": q * 0.6}, t)
        self.tw(sel, {"scaleY": 1.04, "scaleX": 0.97, "y": -height, "duration": q * 1.5, "ease": "power2.out"}, t + q * 0.6)
        self.tw(sel, {"scaleY": 1, "scaleX": 1, "y": 0, "duration": q * 1.4, "ease": "power2.in"}, t + q * 2.1)
        self.tw(sel, {"scaleY": 0.93, "scaleX": 1.04, "duration": q * 0.25}, t + q * 3.5)
        self.tw(sel, {"scaleY": 1, "scaleX": 1, "duration": q * 0.5, "ease": "back.out(3)"}, t + q * 3.75)

    def spin(self, name, t, dur=0.8):
        sel = f"#c-{name} svg"
        self.tw(sel, {"scaleX": -1, "duration": dur / 2, "ease": "sine.inOut"}, t)
        self.tw(sel, {"scaleX": 1, "duration": dur / 2, "ease": "sine.inOut"}, t + dur / 2)
        self.tw(sel, {"y": -24, "duration": dur / 2, "ease": "sine.out"}, t)
        self.tw(sel, {"y": 0, "duration": dur / 2, "ease": "sine.in"}, t + dur / 2)
        if name in HUMAN:
            self.rot(name, "arm-r", 80, t, dur / 2)
            self.rot(name, "arm-l", -80, t, dur / 2)
            self.rot(name, "arm-r", 0, t + dur / 2, dur / 2)
            self.rot(name, "arm-l", 0, t + dur / 2, dur / 2)

    def stomp(self, name, t, side="r"):
        """lift one leg, slam it down with a squash and a little dust"""
        sg = 1 if side == "r" else -1
        self.rot(name, f"leg-{side}", -22 * sg, t, 0.16, "power2.out")
        self.rot(name, f"leg-{side}", 0, t + 0.16, 0.1, "power3.in")
        self.tw(f"#c-{name} svg", {"scaleY": 0.95, "scaleX": 1.03, "transformOrigin": "50% 100%", "duration": 0.06}, t + 0.26)
        self.tw(f"#c-{name} svg", {"scaleY": 1, "scaleX": 1, "duration": 0.18, "ease": "back.out(3)"}, t + 0.32)

    def wave(self, name, t, dur=2.0, side="r"):
        sg = 1 if side == "r" else -1
        self.rot(name, f"arm-{side}", 98 * sg, t, 0.4, "back.out(1.6)")
        self.rot(name, f"fore-{side}", 50 * sg, t, 0.4)
        n = max(2, int((dur - 0.8) / 0.3))
        for i in range(n):
            self.rot(name, f"fore-{side}", (25 if i % 2 == 0 else 62) * sg, t + 0.4 + i * 0.3, 0.3)
        self.rot(name, f"arm-{side}", 0, t + dur - 0.4, 0.4, "power2.inOut")
        self.rot(name, f"fore-{side}", 0, t + dur - 0.4, 0.4)

    # ------------------------------------------------------------------ arm IK: put a hand at a point
    def ik(self, name, side, tx, ty):
        """rotations (arm, fore) that bring the hand of `side` to (tx, ty) in the character's viewBox,
        elbow bending outwards. Works for any arm length, so every character's hands really meet."""
        p = CAST[name][1]
        piv = CAST[name][5]
        sx, sy = piv[f"{p}-arm-{side}"]
        ex, ey = piv[f"{p}-fore-{side}"]
        hx, hy = HANDS[name][side]
        L1 = math.hypot(ex - sx, ey - sy)
        L2 = math.hypot(hx - ex, hy - ey)
        dx, dy = tx - sx, ty - sy
        d = max(abs(L1 - L2) + 1e-3, min(L1 + L2 - 1e-3, math.hypot(dx, dy)))
        base = math.atan2(dy, dx)
        alpha = math.acos(max(-1, min(1, (L1 * L1 + d * d - L2 * L2) / (2 * L1 * d))))
        cx = BODY_CX[name]
        best = None
        for sgn in (1, -1):
            a1 = base + sgn * alpha
            elx = sx + L1 * math.cos(a1)
            ely = sy + L1 * math.sin(a1)
            a2 = math.atan2(ty - ely, tx - elx)
            score = abs(elx - cx)          # elbow away from the body
            if best is None or score > best[0]:
                best = (score, a1, a2)
        _, a1, a2 = best

        def nd(x):
            x = math.degrees(x)
            while x > 180:
                x -= 360
            while x < -180:
                x += 360
            return x
        arm = nd(a1 - math.atan2(ey - sy, ex - sx))
        fore = nd((a2 - math.atan2(hy - ey, hx - ex)) - math.radians(arm))
        return arm, fore

    def hands_to(self, name, t, dur, pts, ease="sine.inOut"):
        """pts = {'r': (x, y), 'l': (x, y)} in viewBox units"""
        for side, (x, y) in pts.items():
            a, f = self.ik(name, side, x, y)
            self.rot(name, f"arm-{side}", a, t, dur, ease)
            self.rot(name, f"fore-{side}", f, t, dur, ease)

    def clap_pts(self, name, kind, closed):
        """hand targets for a clap in front of the chest / up high / down low"""
        p = CAST[name][1]
        piv = CAST[name][5]
        sx, sy = piv[f"{p}-arm-r"]
        ex, ey = piv[f"{p}-fore-r"]
        hx, hy = HANDS[name]["r"]
        L = math.hypot(ex - sx, ey - sy) + math.hypot(hx - ex, hy - ey)
        cx = BODY_CX[name]
        gap = HAND_R[name] * (0.9 if closed else 3.4)
        if kind == "high":     # up at the chin (short cartoon arms can't reach over the big head); the body hops up
            y = sy - 0.12 * L
        elif kind == "low":    # down in front of the knees; the body crouches
            y = sy + 0.8 * L
        else:
            y = sy + 0.42 * L
        return {"r": (cx - gap, y), "l": (cx + gap, y)}

    def clap_seq(self, name, items, t_start=None):
        """items = [(time, kind)] with kind 'mid' | 'high' | 'low': hands meet exactly on each time"""
        if not items:
            return
        items = sorted(items)
        t0 = items[0][0] - 0.45 if t_start is None else t_start
        self.hands_to(name, t0, 0.3, self.clap_pts(name, items[0][1], False))
        prev = t0 + 0.3
        p = CAST[name][1]
        for i, (c, kind) in enumerate(items):
            if kind == "high":
                self.hop(name, c - 0.24, 70, 0.56)
                end = self.rubber_clap(name, c)
                prev = end
                self.tw(f"#c-{name} .{p}-pupils", {"y": -6, "duration": 0.15}, c - 0.3)
                self.tw(f"#c-{name} .{p}-pupils", {"y": 0, "duration": 0.2}, c + 0.35)
                continue
            elif kind == "low":
                sel = f"#c-{name} svg"
                self.tw(sel, {"scaleY": 0.9, "scaleX": 1.04, "transformOrigin": "50% 100%", "duration": 0.18, "ease": "power2.out"}, c - 0.2)
                self.tw(sel, {"scaleY": 1, "scaleX": 1, "duration": 0.3, "ease": "back.out(2)"}, c + 0.12)
                self.tw(f"#c-{name} .{p}-pupils", {"y": 6, "duration": 0.15}, c - 0.3)
                self.tw(f"#c-{name} .{p}-pupils", {"y": 0, "duration": 0.2}, c + 0.35)
            open_t = max(prev, c - 0.22)
            self.hands_to(name, open_t, max(0.06, c - 0.07 - open_t), self.clap_pts(name, kind, False))
            self.hands_to(name, c - 0.07, 0.07, self.clap_pts(name, kind, True), "power2.in")
            nxt = items[i + 1] if i + 1 < len(items) else None
            if nxt and nxt[0] - c < 0.9:
                self.hands_to(name, c + 0.02, min(0.16, nxt[0] - c - 0.1), self.clap_pts(name, nxt[1], False), "power2.out")
                prev = c + 0.02 + min(0.16, nxt[0] - c - 0.1)
            else:
                self.hands_to(name, c + 0.02, 0.14, self.clap_pts(name, kind, False), "power2.out")
                prev = c + 0.16
        self.arms_rest(name, prev + 0.05, 0.3)
        return prev + 0.35

    def rubber_clap(self, name, c, hold=0.0):
        """cartoon stretchy arms: hands shoot up and clap together above the head at time c"""
        p = CAST[name][1]
        piv = CAST[name][5]
        cx = BODY_CX[name]
        top = HEAD_TOP[name] - HAND_R[name] * 1.4

        def pts(side, mode):
            sx, sy = piv[f"{p}-arm-{side}"]
            ex, ey = piv[f"{p}-fore-{side}"]
            hx, hy = HANDS[name][side]
            sg = -1 if side == "r" else 1
            if mode == "rest":
                return [(sx, sy), (ex, ey), (hx, hy)]
            gap = HAND_R[name] * (0.85 if mode == "closed" else 3.6)
            tx, ty = cx + sg * gap, top
            hcy, hrx = HEAD_C[name]
            w = ARM_LOOK[name][3]
            # elbow out beside the head, so the stretchy arm goes round it, not across the face
            return [(sx, sy), (cx + sg * (hrx + w * 0.7), min(sy - 20, hcy + 10)), (tx, ty)]

        def go(mode, t, dur, ease="power2.out"):
            for side in ("r", "l"):
                q = pts(side, mode)
                ps = " ".join(f"{x:.1f},{y:.1f}" for x, y in q)
                if dur <= 0:
                    self.set(f"#rb-{name}-{side}-o", {"attr": {"points": ps}}, t)
                    self.set(f"#rb-{name}-{side}-f", {"attr": {"points": ps}}, t)
                    self.set(f"#rb-{name}-{side}-h", {"attr": {"cx": q[2][0], "cy": q[2][1]}}, t)
                    if ARM_LOOK[name][2]:
                        self.set(f"#rb-{name}-{side}-s", {"attr": {"cx": q[0][0], "cy": q[0][1]}}, t)
                else:
                    for k in ("o", "f"):
                        self.tw(f"#rb-{name}-{side}-{k}", {"attr": {"points": ps}, "duration": dur, "ease": ease}, t)
                    self.tw(f"#rb-{name}-{side}-h", {"attr": {"cx": q[2][0], "cy": q[2][1]}, "duration": dur, "ease": ease}, t)

        t0 = c - 0.34
        self.arms_rest(name, t0 - 0.2, 0.18)
        go("rest", t0, 0)
        for side in ("r", "l"):
            self.set(f"#c-{name} .{p}-arm-{side}", {"opacity": 0}, t0)
        self.set(f"#rb-{name}", {"opacity": 1}, t0)
        go("open", t0, 0.2, "back.out(1.4)")
        go("closed", c - 0.06, 0.06, "power2.in")
        go("open", c + 0.04 + hold, 0.12)
        go("rest", c + 0.2 + hold, 0.24, "power2.inOut")
        self.set(f"#rb-{name}", {"opacity": 0}, c + 0.45 + hold)
        for side in ("r", "l"):
            self.set(f"#c-{name} .{p}-arm-{side}", {"opacity": 1}, c + 0.45 + hold)
        return c + 0.5 + hold

    def clap(self, name, t, times):
        """claps in front of the chest at each time in `times`"""
        return self.clap_seq(name, [(c, "mid") for c in times], t)

    def clap_high(self, name, c):
        self.clap_seq(name, [(c, "high")])

    def rubber_point(self, name, side, t, ang, hold=1.0, reach=1.6):
        """stretchy cartoon arm that shoots out and points in direction ang (short toddler arms)"""
        p = CAST[name][1]
        piv = CAST[name][5]
        sx, sy = piv[f"{p}-arm-{side}"]
        ex, ey = piv[f"{p}-fore-{side}"]
        hx, hy = HANDS[name][side]
        L = (math.hypot(ex - sx, ey - sy) + math.hypot(hx - ex, hy - ey)) * reach
        a = math.radians(ang)
        tx, ty = sx + math.cos(a) * L, sy + math.sin(a) * L
        mx, my = sx + math.cos(a) * L * 0.5, sy + math.sin(a) * L * 0.5
        rest = f"{sx:.1f},{sy:.1f} {ex:.1f},{ey:.1f} {hx:.1f},{hy:.1f}"
        out = f"{sx:.1f},{sy:.1f} {mx:.1f},{my:.1f} {tx:.1f},{ty:.1f}"
        other = "l" if side == "r" else "r"
        g = f"#rb-{name}"
        self.arms_rest(name, t - 0.2, 0.15)
        for k in ("o", "f", "h", "s"):
            self.set(f"#rb-{name}-{other}-{k}", {"opacity": 0}, t)
            self.set(f"#rb-{name}-{side}-{k}", {"opacity": 1}, t)
        for k in ("o", "f"):
            self.set(f"#rb-{name}-{side}-{k}", {"attr": {"points": rest}}, t)
            self.tw(f"#rb-{name}-{side}-{k}", {"attr": {"points": out}, "duration": 0.22, "ease": "back.out(1.5)"}, t)
            self.tw(f"#rb-{name}-{side}-{k}", {"attr": {"points": rest}, "duration": 0.22, "ease": "power2.in"}, t + 0.22 + hold)
        self.set(f"#rb-{name}-{side}-h", {"attr": {"cx": hx, "cy": hy}}, t)
        self.tw(f"#rb-{name}-{side}-h", {"attr": {"cx": tx, "cy": ty}, "duration": 0.22, "ease": "back.out(1.5)"}, t)
        self.tw(f"#rb-{name}-{side}-h", {"attr": {"cx": hx, "cy": hy}, "duration": 0.22, "ease": "power2.in"}, t + 0.22 + hold)
        if ARM_LOOK[name][2]:
            self.set(f"#rb-{name}-{side}-s", {"attr": {"cx": sx, "cy": sy}}, t)
        self.set(f"#c-{name} .{p}-arm-{side}", {"opacity": 0}, t)
        self.set(g, {"opacity": 1}, t)
        self.set(g, {"opacity": 0}, t + 0.46 + hold)
        self.set(f"#c-{name} .{p}-arm-{side}", {"opacity": 1}, t + 0.46 + hold)
        for k in ("o", "f", "h", "s"):
            self.set(f"#rb-{name}-{other}-{k}", {"opacity": 1}, t + 0.47 + hold)

    def point(self, name, side, t, ang, hold=1.0, dur=0.28):
        """straight arm pointing in direction ang (degrees, screen: 0 = right, -90 = up) for `hold` seconds"""
        p = CAST[name][1]
        piv = CAST[name][5]
        sx, sy = piv[f"{p}-arm-{side}"]
        ex, ey = piv[f"{p}-fore-{side}"]
        hx, hy = HANDS[name][side]
        L = math.hypot(ex - sx, ey - sy) + math.hypot(hx - ex, hy - ey)
        a = math.radians(ang)
        self.hands_to(name, t, dur, {side: (sx + math.cos(a) * L * 0.97, sy + math.sin(a) * L * 0.97)}, "back.out(1.6)")
        self.rot(name, f"arm-{side}", 0, t + dur + hold, 0.3)
        self.rot(name, f"fore-{side}", 0, t + dur + hold, 0.3)

    def arms_rest(self, name, t, dur=0.3):
        for prt in ("arm-r", "fore-r", "arm-l", "fore-l"):
            self.rot(name, prt, 0, t, dur)

    def dance(self, name, t0, t1, beat=0.5):
        i = 0
        t = t0
        while t < t1 - 0.05:
            s = 1 if i % 2 == 0 else -1
            self.tw(f"#c-{name} svg", {"rotation": 4 * s, "x": 10 * s, "transformOrigin": "50% 100%", "duration": beat, "ease": "sine.inOut"}, t)
            if name in HUMAN:
                self.rot(name, "arm-r", 120 if s > 0 else 40, t, beat)
                self.rot(name, "arm-l", -40 if s > 0 else -120, t, beat)
                self.rot(name, "fore-r", 25 * s, t, beat)
                self.rot(name, "fore-l", 25 * s, t, beat)
                self.rot(name, "leg-r", -10 if s > 0 else 0, t, beat)
                self.rot(name, "leg-l", 0 if s > 0 else 10, t, beat)
            else:
                self.rot(name, "head", 8 * s, t, beat)
            t += beat
            i += 1
        self.tw(f"#c-{name} svg", {"rotation": 0, "x": 0, "duration": 0.25}, t1)
        if name in HUMAN:
            for prt in ("arm-r", "fore-r", "arm-l", "fore-l", "leg-r", "leg-l"):
                self.rot(name, prt, 0, t1, 0.25)

    def wag(self, name, t0, t1, speed=0.16):
        p = CAST[name][1]
        piv = CAST[name][5].get(f"{p}-tail", (60, 300))
        i = 0
        t = t0
        while t < t1:
            self.tw(f"#c-{name} .{p}-tail", {"rotation": 22 if i % 2 == 0 else -14, "svgOrigin": f"{piv[0]} {piv[1]}", "duration": speed, "ease": "sine.inOut"}, t)
            t += speed
            i += 1
        self.tw(f"#c-{name} .{p}-tail", {"rotation": 0, "svgOrigin": f"{piv[0]} {piv[1]}", "duration": 0.2}, t1)

    def wiggle(self, name, t0, t1, beat=0.25):
        i = 0
        t = t0
        while t < t1 - 0.02:
            self.tw(f"#c-{name} svg", {"rotation": 6 if i % 2 == 0 else -6, "transformOrigin": "50% 100%", "duration": beat, "ease": "sine.inOut"}, t)
            t += beat
            i += 1
        self.tw(f"#c-{name} svg", {"rotation": 0, "duration": 0.2}, t1)

    def tip_hat(self, name, t):
        p = CAST[name][1]
        piv = CAST[name][5].get(f"{p}-hat")
        if not piv:
            return
        self.tw(f"#c-{name} .{p}-hat", {"rotation": -14, "y": -40, "svgOrigin": f"{piv[0]} {piv[1]}", "duration": 0.35, "ease": "back.out(2)"}, t)
        self.tw(f"#c-{name} .{p}-hat", {"rotation": 0, "y": 0, "svgOrigin": f"{piv[0]} {piv[1]}", "duration": 0.4, "ease": "power2.inOut"}, t + 0.9)
        self.wave(name, t, 1.4, "l")

    def nod(self, name, t, ang=6, dur=0.5):
        self.rot(name, "head", ang, t, dur / 2)
        self.rot(name, "head", 0, t + dur / 2, dur / 2)

    def look(self, name, t, dx, dur=0.3):
        self.tw(f"#c-{name} .{CAST[name][1]}-pupils", {"x": dx, "duration": dur}, t)

    # ------------------------------------------------------------------ face
    def blinks(self, name, t0, t1):
        p = CAST[name][1]
        t = t0 + self.rnd.uniform(0.4, 2.0)
        while t < t1:
            self.tw(f"#c-{name} .{p}-lid", {"scaleY": 1, "transformOrigin": "50% 0%", "duration": 0.07}, t)
            self.tw(f"#c-{name} .{p}-lid", {"scaleY": 0.001, "transformOrigin": "50% 0%", "duration": 0.09}, t + 0.1)
            t += self.rnd.uniform(2.4, 4.6)

    def mouth(self, name, shape, t):
        p = CAST[name][1]
        for s in ("smile", "open", "o", "wide"):
            self.set(f"#c-{name} .{p}-m-{s}", {"opacity": 1 if s == shape else 0}, t)

    def sing(self, name, words):
        """mouth shapes from word timings [{'w','s','e'}]: open on each word, closed in the gaps"""
        last_e = None
        for w in words:
            txt = w["w"].lower()
            shape = "o" if any(v in txt for v in ("oo", "ou", "o!", "whee")) else ("wide" if txt.endswith("!") or len(txt) > 5 else "open")
            if last_e is not None and w["s"] - last_e > 0.12:
                self.mouth(name, "smile", last_e)
            self.mouth(name, shape, w["s"])
            mid = (w["s"] + w["e"]) / 2
            if w["e"] - w["s"] > 0.3:
                self.mouth(name, "open" if shape != "open" else "o", mid)
            last_e = w["e"]
        if last_e is not None:
            self.mouth(name, "smile", last_e + 0.05)

    # ------------------------------------------------------------------ output
    def write(self, out_dir, title, audio=None, extra_css="", fonts_from=None):
        os.makedirs(out_dir, exist_ok=True)
        here = os.path.dirname(os.path.abspath(__file__))
        root = os.path.dirname(here)
        for f in ("hyperframes.json", "package.json"):
            shutil.copy(os.path.join(root, "cartoon3d", "compare2d", f), os.path.join(out_dir, f))
        open(os.path.join(out_dir, "meta.json"), "w").write(json.dumps({"id": os.path.basename(out_dir), "name": os.path.basename(out_dir),
                                                                        "createdAt": "2026-11-29T01:00:00.000Z"}))
        aud = ""
        if audio:
            os.makedirs(os.path.join(out_dir, "assets"), exist_ok=True)
            shutil.copy(audio, os.path.join(out_dir, "assets", "song.wav"))
            aud = (f'<audio id="music" data-timeline-role="music" class="clip" data-start="0" data-duration="{self.D:.3f}" '
                   f'data-track-index="10" data-volume="1" src="assets/song.wav"></audio>')
        font = ""
        if fonts_from:
            os.makedirs(os.path.join(out_dir, "assets", "fonts"), exist_ok=True)
            shutil.copy(fonts_from, os.path.join(out_dir, "assets", "fonts", "rounded.ttf"))
            font = "@font-face{font-family:Rounded;src:url(assets/fonts/rounded.ttf);font-weight:300 700}"
        page = f'''<!doctype html>
<html lang="en"><head><meta charset="UTF-8" /><meta name="viewport" content="width={self.W}, height={self.H}" />
<title>{title}</title>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>{font}*{{margin:0;padding:0;box-sizing:border-box}}html,body{{width:{self.W}px;height:{self.H}px;overflow:hidden;background:#9fd8ff}}
#root{{position:relative;width:{self.W}px;height:{self.H}px;overflow:hidden;background:#9fd8ff}}.char svg{{position:absolute;left:0;top:0;width:100%;height:100%;overflow:visible}}
.abs{{position:absolute}}{extra_css}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{self.D:.3f}" data-width="{self.W}" data-height="{self.H}" data-fps="30">
<div class="abs" id="lsky" style="inset:0;transform-origin:{self.cam_origin[0]}px {self.cam_origin[1]}px">{self.layers.get("sky", "")}</div>
<div class="abs" id="lfar" style="inset:0;transform-origin:{self.cam_origin[0]}px {self.cam_origin[1]}px">{self.layers.get("far", "")}</div>
<div class="abs" id="cam" style="inset:0;transform-origin:{self.cam_origin[0]}px {self.cam_origin[1]}px">
{chr(10).join(self.html)}
</div>
{chr(10).join(self.ui)}
<div class="abs" id="fade" style="inset:0;background:#fff;opacity:0;z-index:99"></div>
{aud}
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(self.js)}
tl.set({{}}, {{}}, {self.D:.3f});
window.__timelines = window.__timelines || {{}}; window.__timelines["main"] = tl;
</script></body></html>'''
        open(os.path.join(out_dir, "index.html"), "w", encoding="utf-8").write(page)
        return len(self.js)


# ---------------------------------------------------------------------------------------------- scenery
def backyard(seed=3):
    """sunny garden: sky, sun, clouds, hills, the family house, fence, trees, flowers, grass"""
    r = random.Random(seed)
    clouds = "".join(
        f'<g class="cloud" id="cl{i}" transform="translate({x} {y}) scale({s})">'
        f'<ellipse cx="0" cy="0" rx="90" ry="40" fill="#fff"/><ellipse cx="-60" cy="12" rx="60" ry="30" fill="#fff"/>'
        f'<ellipse cx="62" cy="10" rx="64" ry="32" fill="#fff"/><ellipse cx="10" cy="-28" rx="56" ry="38" fill="#fff"/></g>'
        for i, (x, y, s) in enumerate(((260, 150, 1.0), (980, 100, 0.8), (1600, 170, 1.1), (1340, 60, 0.6))))
    flowers = ""
    for i in range(46):
        x = r.uniform(20, 1900)
        y = r.uniform(960, 1070)
        c = ["#ff6f91", "#ffd23a", "#ffffff", "#b38cff", "#ff9a3a"][i % 5]
        flowers += (f'<g transform="translate({x:.0f} {y:.0f}) scale({0.6 + (y - 960) / 160:.2f})">'
                    + "".join(f'<circle cx="{8 * math.cos(a):.1f}" cy="{8 * math.sin(a):.1f}" r="7" fill="{c}"/>' for a in (0, 1.26, 2.51, 3.77, 5.03))
                    + '<circle r="5" fill="#ffb400"/></g>')
    tufts = "".join(f'<path d="M{x:.0f} {y:.0f} q4 -18 8 0 q4 -14 8 0" fill="none" stroke="#4fa83a" stroke-width="4" stroke-linecap="round"/>'
                    for x, y in ((r.uniform(0, 1920), r.uniform(940, 1075)) for _ in range(70)))
    tree = lambda x, s: (f'<g transform="translate({x} 860) scale({s})"><rect x="-18" y="-40" width="36" height="140" rx="12" fill="#9a6a44"/>'
                         f'<circle cx="0" cy="-120" r="110" fill="#5fbf4a"/><circle cx="-70" cy="-70" r="70" fill="#56b443"/>'
                         f'<circle cx="74" cy="-74" r="74" fill="#6acb54"/><circle cx="-20" cy="-170" r="60" fill="#78d562"/>'
                         f'<circle cx="40" cy="-140" r="16" fill="#ff5a5f"/><circle cx="-50" cy="-100" r="14" fill="#ff5a5f"/><circle cx="60" cy="-60" r="14" fill="#ff5a5f"/></g>')
    house = ('<g transform="translate(1420 520)">'
             '<rect x="0" y="120" width="380" height="280" rx="10" fill="#ffe6b8"/><rect x="0" y="120" width="380" height="280" rx="10" fill="url(#hshade)"/>'
             '<path d="M-30 130 L190 -20 L410 130z" fill="#e8574f"/><path d="M-30 130 L190 -20 L410 130" fill="none" stroke="#c23a35" stroke-width="10" stroke-linejoin="round"/>'
             '<rect x="150" y="250" width="80" height="150" rx="40" fill="#a0603a"/><circle cx="212" cy="330" r="6" fill="#ffd23a"/>'
             '<rect x="40" y="180" width="80" height="80" rx="10" fill="#bfe6ff" stroke="#fff" stroke-width="8"/><path d="M80 180 v80 M40 220 h80" stroke="#fff" stroke-width="6"/>'
             '<rect x="260" y="180" width="80" height="80" rx="10" fill="#bfe6ff" stroke="#fff" stroke-width="8"/><path d="M300 180 v80 M260 220 h80" stroke="#fff" stroke-width="6"/>'
             '<rect x="280" y="20" width="40" height="70" fill="#c23a35"/></g>')
    fence = "".join(f'<path d="M{x} 900 v-90 l14 -18 l14 18 v90z" fill="#fff7ec" stroke="#e6d6bf" stroke-width="3"/>' for x in range(0, 1400, 46))
    fence += '<rect x="0" y="828" width="1400" height="14" fill="#fff7ec"/><rect x="0" y="868" width="1400" height="14" fill="#fff7ec"/>'
    return (f'<svg class="abs" id="scene" style="inset:0;z-index:0" viewBox="0 0 1920 1080" width="1920" height="1080">'
            f'<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7cc8ff"/><stop offset="1" stop-color="#d8f1ff"/></linearGradient>'
            f'<linearGradient id="grass" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8fdc5e"/><stop offset="1" stop-color="#5fb63e"/></linearGradient>'
            f'<linearGradient id="hshade" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity="0.1"/></linearGradient>'
            f'<radialGradient id="sun"><stop offset="0" stop-color="#fff6a8"/><stop offset="0.6" stop-color="#ffd23a"/><stop offset="1" stop-color="#ffb400"/></radialGradient></defs>'
            f'<rect width="1920" height="1080" fill="url(#sky)"/>'
            f'<g id="sunrays" transform="translate(1720 150)">' + "".join(f'<rect x="-6" y="-140" width="12" height="50" rx="6" fill="#ffe36a" transform="rotate({a})"/>' for a in range(0, 360, 30)) + '</g>'
            f'<circle cx="1720" cy="150" r="80" fill="url(#sun)"/>{clouds}'
            f'<path d="M0 700 Q300 560 700 680 Q1100 560 1500 660 Q1760 600 1920 650 L1920 1080 L0 1080z" fill="#a6e07a"/>'
            f'<path d="M0 780 Q420 700 900 770 Q1400 690 1920 760 L1920 1080 L0 1080z" fill="#97d86a"/>'
            f'{house}{tree(150, 1.0)}{tree(1270, 0.8)}{fence}'
            f'<rect x="0" y="880" width="1920" height="200" fill="url(#grass)"/>{tufts}{flowers}</svg>')


def alias(base, key):
    """register `key` as another copy of character `base` (same drawing and rig, its own page id)"""
    CAST[key] = CAST[base]
    for d in (HANDS, BODY_CX, HAND_R, ARM_LOOK, HEAD_C, HEAD_TOP):
        if base in d:
            d[key] = d[base]
    if base in HUMAN:
        HUMAN.add(key)
    NAMES[key] = NAMES.get(base, base)
    return key
