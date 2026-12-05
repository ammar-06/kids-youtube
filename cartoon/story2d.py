"""Story engine: a song as a sequence of SHOTS, each with its own animated background, its own small cast,
props and camera moves, joined by cartoon transitions. One 1920x1080 "world" per shot; the vertical Short
shows the same world scaled up and panned to each shot's focus (vector, so it stays sharp).

    sb = Story(D, layout)            # layout "h" (1920x1080) or "v" (1080x1920)
    sh = sb.shot(t0, t1, back_svg, front_svg, focus=960, trans="iris")
    k = sb.put(sh, "mo", x, ground=930, scale=1.0)   # returns the character key to animate with sb.st.<move>(k, ...)
    sb.prop(sh, svg_html, x, y, w, h) -> element id
    sb.write(out, title, audio, css)
"""
import json, math, os, random, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rig2d  # noqa: E402
from rig2d import Stage, CAST  # noqa: E402

TRANS = ("iris", "wipe", "slide", "zoom", "swirl", "bars")


class Shot:
    def __init__(self, i, t0, t1, focus, trans):
        self.i, self.t0, self.t1, self.focus, self.trans = i, t0, t1, focus, trans
        self.id = f"sh{i}"
        self.parts = []


class Story:
    def __init__(self, D, layout="h", unit=360):
        self.D, self.layout = D, layout
        W, H = (1920, 1080) if layout == "h" else (1080, 1920)
        self.st = Stage(D, unit_px=unit, ground_y=930, width=W, height=H)
        self.shots = []
        self.n = 0
        self.rnd = random.Random(7)
        self.ui = []

    # ---------------------------------------------------------------- shots
    def shot(self, t0, t1, back, front="", focus=960, trans="iris"):
        sh = Shot(len(self.shots), t0, t1, focus, trans)
        sh.back, sh.front = back, front
        self.shots.append(sh)
        return sh

    def put(self, sh, base, x, ground=930, scale=1.0, z=10, flip=False, hidden=False):
        key = f"{base}_{sh.i}_{self.n}"
        self.n += 1
        rig2d.alias(base, key)
        st = self.st
        g0 = st.ground
        st.ground = ground
        st.add(key, x, scale=scale, z=z, flip=flip, hidden=hidden)
        st.ground = g0
        html = st.html.pop()
        # make the drawing's internal ids (gradients, clip paths) unique to this copy
        suf = f"-{sh.i}x{self.n}"
        ids = set(re.findall(r'id="([^"]+)"', html)) - {f"c-{key}"}
        ids = {i for i in ids if not i.startswith("rb-")}
        for i in sorted(ids, key=len, reverse=True):
            html = html.replace(f'id="{i}"', f'id="{i}{suf}"').replace(f"url(#{i})", f"url(#{i}{suf})")
        sh.parts.append(html)
        return key

    def prop(self, sh, html, x, y, w, h, z=30, pid=None, hidden=True):
        pid = pid or f"pp{self.n}"
        self.n += 1
        sh.parts.append(f'<div class="abs prop" id="{pid}" style="left:{x - w / 2:.0f}px;top:{y - h / 2:.0f}px;width:{w:.0f}px;height:{h:.0f}px;'
                        f'z-index:{z}{";opacity:0" if hidden else ""}">{html}</div>')
        return pid

    def raw(self, sh, html):
        sh.parts.append(html)

    def pos(self, key):
        """screen geometry of a placed character: (left, top, w, h)"""
        c = self.st.chars[key]
        return c["x"] - c["w"] / 2, c.get("top", None), c["w"], c["h"]

    def hand_xy(self, key, side, ground=930):
        mk, p, vw, vh, units, piv = CAST[key]
        c = self.st.chars[key]
        hx, hy = rig2d.HANDS[key][side]
        left, top = c["x"] - c["w"] / 2, ground - c["h"]
        return left + hx / vw * c["w"], top + hy / vh * c["h"]

    # ---------------------------------------------------------------- camera inside a shot
    def cam(self, sh, t, scale=1.0, x=0, y=0, dur=1.0, ease="sine.inOut"):
        # never show past the world's edges: zoom in at least enough to cover the pan
        scale = max(scale, 1 + 2 * abs(x) / 1920 + 0.01 if x else scale, 1 + 2 * abs(y) / 1080 * 0.7 + (0.005 if y else 0) if y else scale)
        self.st.tw(f"#{sh.id}-cam", {"scale": scale, "x": x, "y": y, "duration": dur, "ease": ease}, t)

    def shake(self, sh, t, amt=10):
        for k, dx in enumerate((amt, -amt * 0.8, amt * 0.5, 0)):
            self.st.tw(f"#{sh.id}-cam", {"x": dx, "duration": 0.05}, t + k * 0.05)

    def focus(self, sh, t, x, dur=0.8):
        """vertical Short: pan the world so screen x is centred"""
        if self.layout == "v":
            self.st.tw(f"#{sh.id}-pan", {"x": -(x * 1.7778 - 540), "duration": dur, "ease": "power2.inOut"}, t)

    # ---------------------------------------------------------------- ui (screen space)
    def ui_html(self, html):
        self.ui.append(html)

    # ---------------------------------------------------------------- output
    def _transitions(self):
        st = self.st
        for k, sh in enumerate(self.shots):
            sel = f"#{sh.id}"
            if k == 0:
                st.set(sel, {"autoAlpha": 1}, 0)
                continue
            t = sh.t0
            prev = self.shots[k - 1]
            d = 0.55
            tr = sh.trans
            if tr == "cut":                      # hard cut on the beat (fast-paced videos)
                st.set(sel, {"autoAlpha": 1}, t - 0.01)
                st.set(f"#{prev.id}", {"autoAlpha": 0}, t + 0.02)
                continue
            if tr == "whip":                     # quick whip pan
                d = 0.3
                tr = "slide"
            st.set(sel, {"autoAlpha": 1}, t - d - 0.01)
            if tr == "iris":
                st.set(sel, {"clipPath": "circle(0% at 50% 55%)"}, t - d - 0.01)
                st.tw(sel, {"clipPath": "circle(120% at 50% 55%)", "duration": d, "ease": "power2.in"}, t - d)
            elif tr == "wipe":
                st.set(sel, {"clipPath": "inset(0% 0% 0% 100%)"}, t - d - 0.01)
                st.tw(sel, {"clipPath": "inset(0% 0% 0% 0%)", "duration": d, "ease": "power2.inOut"}, t - d)
            elif tr == "slide":
                st.set(sel, {"x": self.st.W}, t - d - 0.01)
                st.tw(sel, {"x": 0, "duration": d, "ease": "power3.out"}, t - d)
                st.tw(f"#{prev.id}", {"x": -self.st.W * 0.4, "duration": d, "ease": "power3.out"}, t - d)
            elif tr == "zoom":
                st.set(sel, {"scale": 0.2, "opacity": 0, "transformOrigin": "50% 50%"}, t - d - 0.01)
                st.tw(sel, {"scale": 1, "opacity": 1, "duration": d, "ease": "back.out(1.4)"}, t - d)
            elif tr == "swirl":
                st.set(sel, {"scale": 0.1, "rotation": -200, "opacity": 0, "transformOrigin": "50% 50%"}, t - d - 0.01)
                st.tw(sel, {"scale": 1, "rotation": 0, "opacity": 1, "duration": d + 0.1, "ease": "power2.out"}, t - d)
            elif tr == "bars":
                st.set(sel, {"clipPath": "inset(50% 0% 50% 0%)"}, t - d - 0.01)
                st.tw(sel, {"clipPath": "inset(0% 0% 0% 0%)", "duration": d, "ease": "power2.inOut"}, t - d)
            st.set(f"#{prev.id}", {"autoAlpha": 0}, t + 0.02)

    def write(self, out, title, audio, css, font):
        st = self.st
        self._transitions()
        v = self.layout == "v"
        shots_html = []
        for k, sh in enumerate(self.shots):
            pan0 = -(sh.focus * 1.7778 - 540) if v else 0
            world = (f'<div class="abs" id="{sh.id}-pan" style="left:0;top:0;width:1920px;height:1080px;transform-origin:0 0;'
                     f'transform:translate({pan0:.0f}px,0) scale({1.7778 if v else 1})">'
                     f'<div class="abs" id="{sh.id}-cam" style="left:0;top:0;width:1920px;height:1080px;transform-origin:50% 70%">'
                     f'{sh.back}{"".join(sh.parts)}<div class="abs" style="left:0;top:0;width:1920px;height:1080px;z-index:60;pointer-events:none">{sh.front}</div>'
                     f'</div></div>')
            if v:
                # GSAP owns the pan transform: set it explicitly so tweens start from the right place
                st.set(f"#{sh.id}-pan", {"x": pan0, "y": 0, "scale": 1.7778, "transformOrigin": "0 0"}, 0)
            shots_html.append(f'<div class="abs shot" id="{sh.id}" style="inset:0;overflow:hidden;visibility:hidden;opacity:0;z-index:{k + 1}">{world}</div>')
        st.html = shots_html
        st.ui = self.ui + st.ui
        return st.write(out, title, audio=audio, extra_css=css, fonts_from=font)
