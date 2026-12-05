"""Animate a four-view character (mo4-style module) with GSAP tweens. Every pose is keyed at fixed times, so
Hyperframes can seek any frame.

    a = Actor(st, "mo", mo4, x=520, ground=950, height=380)
    st.html.append(a.html())
    t = a.turn("side", 1, 1.8)          # face screen-right in profile
    t = a.walk(t, 1080)                 # real walk cycle to x=1080 (feet planted, knees bend)
    t = a.turn("front", 1, t)

`st` only needs .tw(selector, props, time, kind="to"|"set").
DOM:  #id (world x / y)  >  .flip (scaleX +-1 = facing)  >  svg  >  .p-all (bob, squash, lean)  >  .vw-<view> ...
"""
import json
import math
import re

ORDER = ["front", "3q", "side", "back"]
_TAG = re.compile(r'<(/?)([a-zA-Z]+)\b[^>]*?(/?)>')


def _top_elements(body):
    """(start, end, class) of each top-level element in an svg fragment"""
    out, depth, start = [], 0, None
    for m in _TAG.finditer(body):
        close, selfclose = m.group(1), m.group(3)
        if close:
            depth -= 1
            if depth == 0:
                out.append((start, m.end()))
        elif selfclose:
            if depth == 0:
                out.append((m.start(), m.end()))
        else:
            if depth == 0:
                start = m.start()
            depth += 1
    res = []
    for a_, b_ in out:
        c = re.match(r'<[a-zA-Z]+\b[^>]*?class="([^"]*)"', body[a_:b_])
        res.append((a_, b_, c.group(1) if c else ""))
    return res


def wrap_upper(svg):
    """in every view, wrap each run of non-leg parts (body, arms, head, tail...) in <g class="p-up">, so a crouch can
    lower them in one tween without fighting the parts' own rotations"""
    out, pos = [], 0
    for m in re.finditer(r'<g class="vw vw-[a-z0-9]+"[^>]*>', svg):
        inner_start = m.end()
        # find the matching close of this view group
        depth, k = 1, inner_start
        for t in _TAG.finditer(svg, inner_start):
            if t.group(1):
                depth -= 1
            elif not t.group(3):
                depth += 1
            if depth == 0:
                k = t.start()
                break
        body = svg[inner_start:k]
        els = _top_elements(body)
        pre = ""
        if len(els) == 1 and els[0][2] == "" and body[els[0][0]:].startswith("<g"):     # a plain wrapper (Grandpa's translate)
            a_, b_, _ = els[0]
            open_end = body.index(">", a_) + 1
            pre, post = body[:open_end], body[b_ - 4:]
            body = body[open_end:b_ - 4]
            els = _top_elements(body)
        else:
            post = ""
        new, last, run = [], 0, []
        for a_, b_, c in els:
            is_leg = c.startswith("p-leg") or "p-shadow" in c
            if is_leg:
                if run:
                    new.append('<g class="p-up">' + body[run[0]:run[1]] + '</g>')
                    run = []
                # each leg in its own wrapper: the crouch scales the wrapper, so it never fights the leg's own rotation pivot
                new.append('<g class="p-lw">' + body[a_:b_] + '</g>' if c.startswith("p-leg") else body[a_:b_])
            else:
                run = [run[0] if run else a_, b_]
        if run:
            new.append('<g class="p-up">' + body[run[0]:run[1]] + '</g>')
        out.append(svg[pos:inner_start] + pre + "".join(new) + post)
        pos = k
    out.append(svg[pos:])
    return "".join(out)


class Actor:
    def __init__(self, st, aid, mod, x, ground, height, z=10):
        self.st, self.id, self.mod = st, aid, mod
        self.x, self.ground, self.h = x, ground, height
        self.vbh = getattr(mod, "VB_H", 640)
        self.sole = getattr(mod, "SOLE", 632)
        self.w = height * 400 / self.vbh
        self.k = height / float(self.vbh)   # px per viewBox unit
        self.z = z
        self.view, self.dir = "front", 1
        self.sel = f"#{aid}"

    # ------------------------------------------------------------------ plumbing
    def html(self):
        import rig4
        svg = wrap_upper(self.mod.svg())
        assert svg.endswith("</g></svg>")
        svg = svg[:-len("</g></svg>")] + rig4.rubber_svg(self.mod) + "</g></svg>"
        return (f'<div class="actor" id="{self.id}" style="position:absolute;left:{self.x - self.w / 2:.1f}px;top:{self.ground - self.h * self.sole / self.vbh:.1f}px;'
                f'width:{self.w:.1f}px;height:{self.h:.1f}px;z-index:{self.z}"><div class="flip" style="width:100%;height:100%">{svg}</div></div>')

    def tw(self, sel, props, t, kind="to"):
        if "svgOrigin" in props and "smoothOrigin" not in props:
            props = dict(props, smoothOrigin=False)     # GSAP's origin smoothing leaves parts offset after scale/rotate
        dx = getattr(self.mod, "DX", 0)
        if dx and "svgOrigin" in props and sel and sel.lstrip().startswith(".vw-"):
            # parts inside a view sit in a translate(DX) wrapper and GSAP reads svgOrigin in their local frame
            ox, oy = str(props["svgOrigin"]).split()[:2]
            props = dict(props, svgOrigin=f"{float(ox) - dx:g} {oy}")
        if sel and ".p-lid" in sel and "scaleY" in props:
            # a closed eye is just the curve on the lid: the upper lash line fades while the lid is down
            lash = {"opacity": 0 if props["scaleY"] >= 0.9 else 0.85}
            if "duration" in props:
                lash["duration"] = props["duration"]
            self.st.tw(f"{self.sel} {sel.replace('.p-lid', '.p-lash')}", lash, max(0.0, t), kind)
        full = f"{self.sel} {sel}" if sel else self.sel
        if "svgOrigin" in props and " .p-" in f" {sel}" and hasattr(self.st, "js"):
            # A part's pivot is given in its own drawing coordinates. GSAP reads svgOrigin through the part's
            # current matrix, so on nested parts (a forearm inside the arm) a long run of quick tweens lets the
            # pivot creep until the forearm floats away. A bbox-relative transformOrigin, worked out from the
            # untransformed bbox when each tween starts, always lands exactly on the joint.
            ox, oy = (float(v) for v in str(props["svgOrigin"]).split()[:2])
            rest = {k: v for k, v in props.items() if k != "svgOrigin"}
            body = json.dumps(rest)[1:-1]
            fn = f'function(i,el){{var b=el.getBBox();return ({ox:g}-b.x)+"px "+({oy:g}-b.y)+"px";}}'
            self.st.js.append(f"tl.{kind}({json.dumps(full)}, {{{body}{', ' if body else ''}\"transformOrigin\": {fn}}}, {max(0.0, t):.3f});")
            return
        self.st.tw(full, props, max(0.0, t), kind)

    def part(self, part, view=None):
        return f".vw-{view or self.view} .p-{part}"

    def rot(self, part, ang, t, dur, ease="sine.inOut", view=None):
        v = view or self.view
        piv = self.mod.PIV[v].get(part)
        if piv is None:
            return
        self.tw(self.part(part, v), {"rotation": round(ang, 2), "svgOrigin": f"{piv[0]} {piv[1]}", "duration": dur, "ease": ease}, t)

    def all(self, props, t, dur=None, ease="sine.inOut"):
        """bob / squash / lean of the whole figure about the feet (viewBox units)"""
        p = dict(props, svgOrigin=f"200 {self.sole}", smoothOrigin=False)
        sy = p.get("scaleY")
        if isinstance(sy, (int, float)):
            # a squash lower than a little bounce is really a crouch: bend the legs and lower the upper body,
            # so the head and body keep their size instead of turning short and fat
            drop = (1 - sy) * self.sole if sy < 1 else 0.0
            d = min(drop, self._leg_len() * 0.3)        # legs bend a little; more would squash the feet away
            self._crouch(d, t, dur, ease)
            rest = drop - d
            p["scaleY"] = max(0.9, 1 - rest / self.sole) if sy < 1 else sy
            if sy < 1 and isinstance(p.get("scaleX"), (int, float)):
                p["scaleX"] = min(p["scaleX"], 1 + (1 - p["scaleY"]) * 0.5)
        r = p.get("rotation")
        if isinstance(r, (int, float)) and "skewX" not in p:
            # a lean about the soles: small angles become a slant so both feet stay flat on the floor
            if abs(r) <= 20:
                p["rotation"], p["skewX"] = 0, -r
            else:
                p["skewX"] = 0
        if dur is None:
            self.tw(".p-all", p, t, "set")
        else:
            self.tw(".p-all", dict(p, duration=dur, ease=ease), t)

    # ------------------------------------------------------------------ crouch
    def crouch_depth(self, sy):
        """how far the shoulders drop for a squash of sy (see all())"""
        return min((1 - sy) * self.sole, self._leg_len() * 0.3) if sy < 1 else 0.0

    def _leg_len(self, view=None):
        piv = self.mod.PIV.get(view or self.view, {}).get("leg-r")
        return max(40.0, self.sole - piv[1]) if piv else self.sole * 0.25

    def fold(self, depth, t, dur=None, ease="sine.inOut"):
        """bend forward, seen from the front: the knees bend a little and the upper body sinks over the thighs,
        so the head and hands come down towards the feet while the feet stay whole. depth = shoulder drop."""
        d = min(depth, self._leg_len() * 0.3)
        self._crouch(d, t, dur, ease, depth - d)

    def fold_limit(self):
        """deepest fold that still shows the shins and feet"""
        return self._leg_len() * 0.62

    def _crouch(self, d, t, dur=None, ease="sine.inOut", sink=0.0):
        v = self.view
        L = self._leg_len(v)
        kind = "set" if dur is None else "to"
        extra = {} if dur is None else {"duration": dur, "ease": ease}
        for sel in (f".vw-{v} .p-up", ".rb"):          # body / arms / head of this view, and the stretchy arms
            self.st.tw(f"{self.sel} {sel}", dict({"y": round(d + sink, 1)}, **extra), max(0.0, t), kind)
        dx = getattr(self.mod, "DX", 0)          # the wrapper sits inside Grandpa's translate, so its origin is local
        self.st.tw(f"{self.sel} .vw-{v} .p-lw", dict({"scaleY": round(1 - d / L, 3), "svgOrigin": f"{200 - dx:g} {self.sole}", "smoothOrigin": False}, **extra),
                   max(0.0, t), kind)

    # ------------------------------------------------------------------ views
    def show(self, view, t, squash=True):
        for v in self.mod.VIEWS:
            self.tw(f".vw-{v}", {"opacity": 1 if v == view else 0}, t, "set")
        if squash:
            self.all({"scaleX": 0.9, "scaleY": 1.03}, t - 0.06, 0.06, "power1.in")
            self.all({"scaleX": 1, "scaleY": 1}, t, 0.16, "back.out(2.5)")
        self.view = view

    def face(self, d, t):
        self.tw(".flip", {"scaleX": d, "transformOrigin": "50% 100%"}, t, "set")
        self.dir = d

    def rest(self, t, dur=0.18, view=None):
        v = view or self.view
        for part in self.mod.PIV[v]:
            if part not in ("body",):
                self.rot(part, 0, t, dur, "sine.inOut", v)

    def turn(self, view, d, t, step=0.1):
        """turn through the in-between views; d = +1 face screen-right, -1 screen-left (ignored for front/back)"""
        cur, cd = self.view, self.dir
        seq = []
        ci, ti = ORDER.index(cur), ORDER.index(view)
        if cur in ("3q", "side") and view in ("3q", "side") and cd != d:
            # turn round through the front
            seq = [(v, cd) for v in ORDER[ci - 1::-1]] + [(v, d) for v in ORDER[1:ti + 1]]
        elif ti > ci:
            seq = [(v, d) for v in ORDER[ci + 1:ti + 1]]
        elif ti < ci:
            seq = [(v, cd) for v in ORDER[ci - 1:ti:-1]] + [(view, d if view in ("3q", "side") else cd)]
        if not seq:
            return t
        self.rest(t - 0.12, 0.12)
        # the eyes lead the turn
        lead = 6 * (d if view != "front" else 0)
        self.tw(".p-pupils", {"x": lead, "duration": 0.12}, t - 0.16)
        self.tw(".p-pupils", {"x": 0, "duration": 0.15}, t + len(seq) * step)
        for i, (v, dd) in enumerate(seq):
            tt = t + i * step
            self.face(dd if v in ("3q", "side") else 1, tt)
            self.show(v, tt)
        return t + len(seq) * step + 0.12

    # ------------------------------------------------------------------ face
    def blink(self, t):
        self.tw(".p-lid", {"scaleY": 1, "transformOrigin": "50% 0%", "duration": 0.06}, t)
        self.tw(".p-lid", {"scaleY": 0.001, "transformOrigin": "50% 0%", "duration": 0.08}, t + 0.1)

    def mouth(self, shape, t):
        for s in ("smile", "open", "o", "wide"):
            self.tw(f".p-m-{s}", {"opacity": 1 if s == shape else 0}, t, "set")

    def talk(self, t0, t1, shapes=("open", "smile", "wide", "o", "open", "smile")):
        t, i = t0, 0
        while t < t1:
            self.mouth(shapes[i % len(shapes)], t)
            t += 0.16
            i += 1
        self.mouth("smile", t1)

    def look(self, dx, dy, t, dur=0.2):
        self.tw(".p-pupils", {"x": dx, "y": dy, "duration": dur}, t)

    # ------------------------------------------------------------------ locomotion (side view)
    def _gait(self, t0, x1, cycle, A, K, sf, lean, arm_a, elbow0, elbow1, flight, n=14, ramp=0.3, arms=True):
        """sampled gait: stance foot stays planted (hip height + body speed follow the stance leg)."""
        mod, L = self.mod, self.mod.LEG_LEN
        d = 1 if x1 >= self.x else -1
        if self.view != "side" or self.dir != d:
            t0 = self.turn("side", d, t0)
        S = L * math.sin(math.radians(A))
        v_units = 2 * S / (sf * cycle)                 # body speed while a foot is planted, viewBox units / s
        v = v_units * self.k                           # px / s
        dist = abs(x1 - self.x)
        T = dist / v + ramp * cycle                    # the ramps at both ends cover half the distance of a steady stretch
        steps = max(4, int(round(T / (cycle / n))))
        dt = T / steps

        def env(t):
            r = ramp * cycle
            return max(0.0, min(1.0, t / r, (T - t) / r))

        def leg(phi, e):
            if phi < sf:                               # stance: foot moves straight back under the hip
                u = phi / sf
                xr = S * e * (1 - 2 * u)
                th = math.degrees(math.asin(max(-1, min(1, xr / L))))
                kn = 0.0
                ft = -12 * e * max(0.0, 1 - u / 0.15)
            else:                                      # swing: knee folds, foot comes through
                u = (phi - sf) / (1 - sf)
                xr = -S * e * math.cos(math.pi * u)
                th = math.degrees(math.asin(max(-1, min(1, xr / L))))
                kn = K * e * math.sin(math.pi * u ** 0.8)
                ft = (26 * math.sin(math.pi * min(1.0, u / 0.6)) if u < 0.6 else 0.0) * e
                if u > 0.6:
                    ft = -12 * e * (u - 0.6) / 0.4
            return th, kn, ft

        x = self.x
        prev_t = t0
        frames = []
        for i in range(steps + 1):
            tt = i * dt
            e = env(tt)
            phi = (tt / cycle) % 1.0
            pr, pl = phi, (phi + 0.5) % 1.0
            thr, knr, ftr = leg(pr, e)
            thl, knl, ftl = leg(pl, e)
            # hip height from whichever leg is planted; a hop in the flight phase of a run
            st_th = [th for ph, th in ((pr, thr), (pl, thl)) if ph < sf]
            if st_th:
                drop = L * (1 - math.cos(math.radians(max(st_th, key=abs))))
                lift = 0.0
            else:
                drop = L * (1 - math.cos(math.radians(A * e)))
                fphase = ((phi - sf) % 0.5) / (0.5 - sf)
                lift = flight * e * math.sin(math.pi * fphase)
            frames.append(dict(t=t0 + tt, e=e, thr=thr, knr=knr, ftr=ftr, thl=thl, knl=knl, ftl=ftl, y=drop - lift, phi=phi))
        # emit
        for i, f in enumerate(frames):
            if i == 0:
                continue
            ts, du = frames[i - 1]["t"], dt
            e, phi = f["e"], f["phi"]
            for side, th, kn, ft in (("r", f["thr"], f["knr"], f["ftr"]), ("l", f["thl"], f["knl"], f["ftl"])):
                self.rot(f"leg-{side}", -th, ts, du, "none")
                self.rot(f"shin-{side}", kn, ts, du, "none")
                self.rot(f"foot-{side}", ft - (-th + kn), ts, du, "none")
            for side, ph in ((("r", phi), ("l", (phi + 0.5) % 1.0)) if arms else ()):
                sw = -math.cos(2 * math.pi * ph)                      # +1 = arm fully forward (opposite its leg)
                self.rot(f"arm-{side}", -arm_a * e * sw, ts, du, "none")
                self.rot(f"fore-{side}", -(elbow0 + (elbow1 - elbow0) * (0.5 + 0.5 * sw)) * e, ts, du, "none")
            self.all({"y": round(f["y"], 2), "rotation": round(lean * e, 2)}, ts, du, "none")
            self.rot("head", -lean * e * 0.6 + 2.2 * e * math.sin(4 * math.pi * phi - 0.9), ts, du, "none")
            self.rot("tuft", 7 * e * math.sin(4 * math.pi * phi - 1.6), ts, du, "none")
            self.rot("skirt", -lean * e * 0.8 + 3.5 * e * math.sin(4 * math.pi * phi - 2.0), ts, du, "none")
            self.rot("braid", 6 * e * math.sin(2 * math.pi * phi - 1.2) - lean * e, ts, du, "none")
            self.rot("tail", 18 * e * math.sin(4 * math.pi * phi), ts, du, "none")
            for ear, sg in (("ear-r", 1), ("ear-l", -1)):
                self.rot(ear, sg * 5 * e * math.sin(4 * math.pi * phi - 1.4) - lean * e * 0.8, ts, du, "none")
            # world x: speed scales with the envelope so planted feet don't slide
            x += d * v * 0.5 * (frames[i - 1]["e"] + e) * dt
            self.tw("", {"x": round(x - self._x0(), 2), "duration": du, "ease": "none"}, ts)
        # settle exactly on the target
        self.tw("", {"x": round(x1 - self._x0(), 2), "duration": 0.12, "ease": "sine.out"}, t0 + T)
        self.rest(t0 + T, 0.12)
        self.all({"y": 0, "rotation": 0}, t0 + T, 0.12)
        self.x = x1
        return t0 + T + 0.12

    def _x0(self):
        if not hasattr(self, "_home"):
            self._home = self.x
        return self._home

    def walk(self, t0, x1, cycle=0.52, A=33):
        self._x0()
        return self._gait(t0, x1, cycle, A, K=62, sf=0.5, lean=2.5, arm_a=30, elbow0=14, elbow1=38, flight=0)

    def run(self, t0, x1, cycle=0.36, A=40):
        self._x0()
        return self._gait(t0, x1, cycle, A, K=105, sf=0.36, lean=9, arm_a=48, elbow0=70, elbow1=95, flight=16)

    # ------------------------------------------------------------------ front-view actions
    def wave(self, t, dur=1.4, side="l"):
        sg = 1 if side == "r" else -1
        self.rot(f"arm-{side}", 100 * sg, t, 0.3, "back.out(1.6)")
        self.rot(f"fore-{side}", 48 * sg, t, 0.3)
        n = max(2, int((dur - 0.6) / 0.2))
        for i in range(n):
            self.rot(f"fore-{side}", (22 if i % 2 == 0 else 62) * sg, t + 0.3 + i * 0.2, 0.2)
        self.rot("head", -4 * sg, t, 0.3)
        self.rot("head", 0, t + dur - 0.25, 0.25)
        self.rot(f"arm-{side}", 0, t + dur - 0.3, 0.3, "power2.inOut")
        self.rot(f"fore-{side}", 0, t + dur - 0.3, 0.3)
        return t + dur

    def jump(self, t, height=150, arms=True):
        self.all({"scaleY": 0.86, "scaleX": 1.08}, t, 0.14, "power2.out")
        self.all({"scaleY": 1.06, "scaleX": 0.95, "y": -height}, t + 0.14, 0.32, "power2.out")
        self.all({"scaleY": 1, "scaleX": 1, "y": 0}, t + 0.46, 0.3, "power2.in")
        self.all({"scaleY": 0.9, "scaleX": 1.06}, t + 0.76, 0.07, "power1.out")
        self.all({"scaleY": 1, "scaleX": 1}, t + 0.83, 0.22, "back.out(3)")
        self.tw(".p-shadow", {"scale": 0.6, "opacity": 0.5, "svgOrigin": f"200 {self.sole}", "duration": 0.32, "ease": "power2.out"}, t + 0.14)
        self.tw(".p-shadow", {"scale": 1, "opacity": 1, "svgOrigin": f"200 {self.sole}", "duration": 0.3, "ease": "power2.in"}, t + 0.46)
        if arms:
            s_r, s_l = (1, -1) if self.view != "back" else (-1, 1)
            # hands up beside the head (straight up would hide them behind it)
            self.rot("arm-r", 112 * s_r, t + 0.12, 0.24, "back.out(1.5)")
            self.rot("arm-l", 112 * s_l, t + 0.12, 0.24, "back.out(1.5)")
            self.rot("fore-r", 42 * s_r, t + 0.12, 0.24)
            self.rot("fore-l", 42 * s_l, t + 0.12, 0.24)
            for prt in ("arm-r", "arm-l", "fore-r", "fore-l"):
                self.rot(prt, 0, t + 0.62, 0.3)
        self.rot("tuft", -14, t + 0.14, 0.3)
        self.rot("tuft", 10, t + 0.5, 0.25)
        self.rot("tuft", 0, t + 0.8, 0.3, "elastic.out(1, 0.4)")
        for ear, sg in (("ear-r", 1), ("ear-l", -1)):     # floppy ears lift on the way up, flap on landing
            self.rot(ear, sg * 22, t + 0.14, 0.3)
            self.rot(ear, -sg * 8, t + 0.5, 0.25)
            self.rot(ear, 0, t + 0.8, 0.4, "elastic.out(1, 0.4)")
        return t + 1.05

    def wag(self, t0, t1, speed=0.14, amp=24):
        """happy tail wag (dogs); ears bounce a little with it"""
        n = max(2, int((t1 - t0) / speed))
        for i in range(n):
            self.rot("tail", amp if i % 2 == 0 else -amp * 0.6, t0 + i * speed, speed)
        self.rot("tail", 0, t0 + n * speed, 0.2)
        for ear, sg in (("ear-r", 1), ("ear-l", -1)):
            self.rot(ear, sg * 6, t0, 0.2)
            self.rot(ear, 0, t0 + n * speed, 0.4, "elastic.out(1, 0.4)")
        return t0 + n * speed

    def idle(self, t0, t1, beat=0.6):
        """soft breathing while standing"""
        n = int((t1 - t0) / beat)
        for i in range(n):
            self.all({"scaleY": 1.012 if i % 2 == 0 else 1.0}, t0 + i * beat, beat)
