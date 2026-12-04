"""Background kit: every theme can be drawn at several times of day, in several kinds of weather and in a few
different layouts, and every look moves (clouds drift, trees sway, birds fly, rain falls, windows light up ...).

    import bgkit, bg_outdoor          # theme packs register themselves on import
    bgkit.count()                      -> number of looks
    back, front, animate = bgkit.build("farm", "sunset", "clear", 1, p="s3_")
    animate(st, t0, t1)                # adds the motion for a shot from t0 to t1

Same contract as scenes_lib: 1920x1080 world, every id prefixed with p, back_svg behind the characters,
front_svg in front of them (foreground leaves, rain, snow). The middle of the stage (x 520-1400, y 700-1000)
is kept clear for the characters.

Writing a theme:

    @bgkit.theme("farm", weathers=("clear", "cloudy", "rain"), layouts=3)
    def farm(k):                       # k: Ctx (k.p, k.rnd, k.time, k.weather, k.layout, k.night ...)
        k.sky(); k.far_hills(); k.ground(y=820)
        k.add("mid", barn_svg); k.anim(lambda st, t0, t1: ...)
"""
import json
import math
import os
import random
import re
import zlib

try:
    SUN_SPOTS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sun_spots.json")))
except (OSError, ValueError):
    SUN_SPOTS = {}
_GLOW = re.compile(r'<(?:circle|ellipse)[^>]*/>')


def _big_faint(tag):
    """a halo: a big circle / ellipse drawn see-through (lamp glow, window glow)"""
    r = re.search(r'(?:r|rx)="([\d.]+)"', tag)
    o = re.search(r'opacity="([\d.]+)"', tag)
    return bool(r and o and float(r.group(1)) >= 40 and float(o.group(1)) <= 0.4 and "filter=" not in tag)


S = '<svg width="1920" height="1080" viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;overflow:visible">'
TIMES = ("morning", "day", "sunset", "night")
WEATHERS = ("clear", "cloudy", "windy", "rain", "snow")
THEMES = {}

SKY = {   # gradient stops top -> horizon
    "morning": ["#8ec9ff", "#ffd7b0", "#ffe9c8"],
    "day": ["#4fb4ff", "#9fd8ff", "#e2f5ff"],
    "sunset": ["#5a5ac8", "#ff8a6a", "#ffc87a"],
    "night": ["#0b1238", "#1e2a6a", "#3a3a8a"],
}
SKY_W = {"cloudy": ["#8fb2d6", "#c8d8e8", "#e8eef4"], "rain": ["#6a7a92", "#9aa8ba", "#c4ccd6"], "snow": ["#a8b8d0", "#d4deea", "#f0f4fa"]}
TINT = {"morning": ("#ffd8b0", 0.18), "sunset": ("#ff8a5a", 0.26), "night": ("#1c2466", 0.58)}
TINT_W = {"rain": ("#6a7a92", 0.25), "cloudy": ("#9aaabb", 0.12), "snow": ("#dfe8ff", 0.12)}


def theme(name, times=TIMES, weathers=("clear", "cloudy", "windy"), arrangements=2, kind="outdoor"):
    """arrangements = genuinely different layouts (k.arr). Each also comes mirrored (k.mirror), which gives a
    second picture but is not counted as a new background."""
    def deco(fn):
        THEMES[name] = dict(fn=fn, times=tuple(times), weathers=tuple(weathers), layouts=arrangements * 2, arrangements=arrangements, kind=kind)
        return fn
    return deco


def looks(name=None):
    out = []
    for n, th in THEMES.items():
        if name and n != name:
            continue
        for t in th["times"]:
            for w in th["weathers"]:
                for l in range(th["layouts"]):
                    out.append((n, t, w, l))
    return out


def count():
    """distinct backgrounds: theme x time x weather x arrangement (mirror images not counted)"""
    return sum(len(t["times"]) * len(t["weathers"]) * t["arrangements"] for t in THEMES.values())


def look_id(n, t, w, l):
    return f"{n}/{t}/{w}/{l}"


def build(name, time="day", weather="clear", layout=0, p="bg_", seed=None):
    th = THEMES[name]
    k = Ctx(p, time, weather, layout, seed if seed is not None else zlib.crc32(f"{name}/{layout}".encode()) % 10007, th["kind"])
    k.name = name
    th["fn"](k)
    return k.svgs() + (k.animate,)


# ============================================================================================ helpers
def grad(id_, stops, vertical=True):
    """stops: colours spread evenly, or (offset, colour) pairs"""
    a = 'x1="0" y1="0" x2="0" y2="1"' if vertical else 'x1="0" y1="0" x2="1" y2="0"'
    n = len(stops)
    out = []
    for i, s_ in enumerate(stops):
        o, c = (s_ if isinstance(s_, tuple) else (i / max(1, n - 1), s_))
        out.append(f'<stop offset="{o:.3f}" stop-color="{c}"/>')
    return f'<linearGradient id="{id_}" {a}>' + "".join(out) + '</linearGradient>'


def rgrad(id_, stops):
    n = len(stops)
    return f'<radialGradient id="{id_}">' + "".join(f'<stop offset="{i / max(1, n - 1):.2f}" stop-color="{c}"/>' for i, c in enumerate(stops)) + '</radialGradient>'


def mix(c1, c2, f):
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * f):02x}" for x, y in zip(a, b))


def wave_path(y, amp, n, w=1920, phase=0.0, bottom=1080):
    pts = []
    for i in range(n + 1):
        x = w * i / n
        pts.append((x, y + amp * math.sin(i * 1.7 + phase)))
    d = f"M0 {bottom} L{pts[0][0]:.0f} {pts[0][1]:.0f}"
    for i in range(1, len(pts)):
        (x0, y0), (x1, y1) = pts[i - 1], pts[i]
        d += f" Q{(x0 + x1) / 2:.0f} {y0 + (y1 - y0) * 0.5 - amp * 0.5:.0f} {x1:.0f} {y1:.0f}"
    return d + f" L{w} {bottom}z"


# ============================================================================================ context
class Ctx:
    LAYERS = ("sky", "far", "mid", "ground", "props", "lights", "front")

    def __init__(self, p, time, weather, layout, seed, kind):
        self.p, self.time, self.weather, self.layout, self.kind = p, time, weather, layout, kind
        self.rnd = random.Random(seed * 31 + layout)
        self.L = {n: [] for n in self.LAYERS}
        self.defs = []
        self.anims = []
        self.night = time == "night"
        self.n = 0
        self.mirror = layout % 2 == 1          # odd layouts are mirrored, so props swap sides
        self.arr = layout // 2                 # which arrangement

    # ---------------------------------------------------------------- plumbing
    def id(self, tag="e"):
        self.n += 1
        return f"{self.p}{tag}{self.n}"

    def add(self, layer, svg):
        self.L[layer].append(svg)

    def defs_add(self, s):
        self.defs.append(s)

    def anim(self, fn):
        self.anims.append(fn)

    def X(self, x):
        """x in the theme's own layout; mirrored layouts flip it"""
        return 1920 - x if self.mirror else x

    def animate(self, st, t0, t1):
        for fn in self.anims:
            fn(st, t0, t1)

    def svgs(self):
        tint = TINT.get(self.time) if self.kind == "outdoor" else (TINT.get(self.time) if self.time == "night" else None)
        tw = TINT_W.get(self.weather) if self.kind == "outdoor" else None
        over = ""
        mult = [1.0, 1.0, 1.0]                     # the same tint as a colour multiply, for the front layer
        for tt in (tint, tw):
            if tt:
                op = tt[1] if self.kind == "outdoor" else tt[1] * 0.8     # rooms at night: properly dim, lamps do the rest
                over += f'<rect width="1920" height="1080" fill="{tt[0]}" opacity="{op:.2f}" style="mix-blend-mode:multiply"/>'
                c = [int(tt[0][i:i + 2], 16) / 255 for i in (1, 3, 5)]
                mult = [m * (1 - op + op * ci) for m, ci in zip(mult, c)]
        p = self.p
        fx = ""
        scene = "".join(self.L["sky"]) + "".join(self.L["far"]) + "".join(self.L["mid"]) + "".join(self.L["ground"]) + "".join(self.L["props"])
        if self.time == "night":                   # multiply tints wash colours out; give them back some saturation
            fx += f'<filter id="{p}nsat"><feColorMatrix type="saturate" values="1.35"/></filter>'
            scene = f'<g filter="url(#{p}nsat)">{scene}</g>'
        front = "".join(self.L["front"])
        if mult != [1.0, 1.0, 1.0] and front:
            fx += (f'<filter id="{p}ftint"><feColorMatrix type="matrix" values="{mult[0]:.3f} 0 0 0 0 0 {mult[1]:.3f} 0 0 0 '
                   f'0 0 {mult[2]:.3f} 0 0 0 0 0 1 0"/></filter>')
            front = f'<g filter="url(#{p}ftint)">{front}</g>'
        lights = "".join(self.L["lights"])
        if lights:
            fx += f'<filter id="{p}glow" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="16"/></filter>'
            lights = _GLOW.sub(lambda m: m.group(0)[:-2] + f' filter="url(#{p}glow)"/>' if _big_faint(m.group(0)) else m.group(0), lights)
        back = f'{S}<defs>{"".join(self.defs)}{fx}</defs>' + scene + over + lights + '</svg>'
        front = f'{S}<defs>{fx}</defs>{front}</svg>' if front else f'{S}</svg>'
        return back, front

    # ---------------------------------------------------------------- sky
    def sky(self, sun=True, clouds=None, horizon=760):
        p = self.p
        stops = SKY_W.get(self.weather, SKY[self.time]) if self.time != "night" else SKY["night"]
        if self.weather in SKY_W and self.time in ("sunset", "morning"):
            stops = [mix(a, b, 0.5) for a, b in zip(SKY[self.time], SKY_W[self.weather])]
        self.defs_add(grad(p + "sky", stops))
        self.add("sky", f'<rect width="1920" height="1080" fill="url(#{p}sky)"/>')
        # where the sun / moon goes: a theme's own sun_x, else the clear patch of sky found by sun_spots.py, else the usual place
        spot = {}
        if getattr(self, "sun_x", None) is None and not getattr(self, "no_table", False):
            spot = SUN_SPOTS.get(f"{getattr(self, 'name', '')}/{self.arr}", {})

        def at(time, x0, y0):
            if getattr(self, "sun_x", None) is not None:
                lx, y = self.sun_x, y0
            elif time in spot:
                lx, y = spot[time][0], spot[time][1]
            else:
                lx, y = x0, y0
            self.orb_lx = lx                       # layout x of the sun / moon, for reflections on water
            return self.X(lx), y
        orb = None
        self.orb_lx = None
        self._orb_i = None
        if self.night:
            if self.weather != "rain":             # rain clouds hide the moon and stars
                self.stars(70)
                orb = at("night", 1560, 170)
                self._orb_i = len(self.L["sky"])
                self.moon(*orb)
        elif sun and self.weather in ("clear", "windy"):
            self._orb_i = len(self.L["sky"])
            if self.time == "sunset":              # low, but above the props so its face stays clear
                orb = at("sunset", 1500, min(horizon - 150, 260))
                self.sun(*orb, 110, ("#fff2c0", "#ffb060", "#ff7a3a"), face=True)
            elif self.time == "morning":
                orb = at("morning", 320, 260)
                self.sun(*orb, 90, face=True)
            else:
                orb = at("day", 1640, 150)
                self.sun(*orb, 84, face=True)
        if clouds is None:
            clouds = {"clear": 3, "windy": 4, "cloudy": 7, "rain": 8, "snow": 6}[self.weather]
        col = {"rain": ("#a8b2c2", "#8a96a8"), "cloudy": ("#f2f4f8", "#c8d2de"), "snow": ("#f6f8fc", "#d6dee8")}.get(
            self.weather, ("#ffffff", "#e6f2ff"))
        if self.time == "sunset" and self.weather not in ("rain", "cloudy", "snow"):     # grey weather keeps grey clouds
            col = ("#ffe0c8", "#f0a890")
        elif self.time == "sunset":
            col = tuple(mix(c, "#e8a890", 0.25) for c in col)
        if self.night:
            col = ("#727ab4", "#5a629c") if self.weather != "rain" else ("#5a628e", "#474e78")
        speed = 260 if self.weather == "windy" else 110
        for i in range(clouds):
            x = self.rnd.uniform(-100, 1900)
            y = self.rnd.uniform(70, 360 if self.weather in ("rain", "cloudy") else 300)
            if orb and abs(x - orb[0]) < 260 and abs(y - orb[1]) < 170:   # never parked over the sun's or moon's face
                x = (x + 560 + 100) % 2000 - 100
            s = self.rnd.uniform(0.55, 1.15) * (1.25 if self.weather in ("rain", "cloudy") else 1)
            cid = self.id("cl")
            self.add("sky", self.cloud(cid, x, y, s, col))
            dx = speed * (0.6 + 0.8 * self.rnd.random()) * (1 if i % 2 else 0.7)
            self.anim(lambda st, t0, t1, cid=cid, dx=dx: st.tw(f"#{cid}", {"x": dx * (t1 - t0) / 6, "duration": t1 - t0, "ease": "none"}, t0))
        if self.weather == "rain":
            self.rain()
        elif self.weather == "snow":
            self.snowfall()
        elif self.weather == "windy":
            self.wind_leaves(cols=getattr(self, "leaf_cols", None))
        if not self.night and self.weather in ("clear", "windy") and self.rnd.random() < 0.8:
            self.birds(3)

    def cloud(self, cid, x, y, s, col=("#ffffff", "#e6f2ff")):
        c, sh = col
        return (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><g id="{cid}"><ellipse cx="0" cy="10" rx="124" ry="34" fill="{sh}"/>'
                f'<ellipse cx="0" cy="0" rx="92" ry="42" fill="{c}"/><ellipse cx="-64" cy="12" rx="62" ry="31" fill="{c}"/>'
                f'<ellipse cx="66" cy="10" rx="66" ry="33" fill="{c}"/><ellipse cx="14" cy="-30" rx="58" ry="40" fill="{c}"/></g></g>')

    def sun(self, x, y, r, col=("#fff7b0", "#ffd84a", "#ffb41e"), face=True):
        sid = self.id("sun")
        self.defs_add(rgrad(sid + "G", col))
        rays = "".join(f'<path d="M-10 {-r - 66} L0 {-r - 18} L10 {-r - 66} Q0 {-r - 78} -10 {-r - 66}z" fill="{col[1]}" opacity="0.85" transform="rotate({a})"/>' for a in range(0, 360, 30))
        f = ""
        if face:
            f = (f'<ellipse cx="{-r * 0.33:.0f}" cy="{-r * 0.12:.0f}" rx="{r * 0.09:.0f}" ry="{r * 0.13:.0f}" fill="#7a4a12"/>'
                 f'<ellipse cx="{r * 0.33:.0f}" cy="{-r * 0.12:.0f}" rx="{r * 0.09:.0f}" ry="{r * 0.13:.0f}" fill="#7a4a12"/>'
                 f'<path d="M{-r * 0.36:.0f} {r * 0.22:.0f} Q0 {r * 0.55:.0f} {r * 0.36:.0f} {r * 0.22:.0f}" fill="none" stroke="#7a4a12" stroke-width="{r * 0.07:.0f}" stroke-linecap="round"/>'
                 f'<ellipse cx="{-r * 0.58:.0f}" cy="{r * 0.18:.0f}" rx="{r * 0.14:.0f}" ry="{r * 0.09:.0f}" fill="#ff8a6a" opacity="0.5"/>'
                 f'<ellipse cx="{r * 0.58:.0f}" cy="{r * 0.18:.0f}" rx="{r * 0.14:.0f}" ry="{r * 0.09:.0f}" fill="#ff8a6a" opacity="0.5"/>')
        self.add("sky", f'<g transform="translate({x:.0f} {y:.0f})"><circle r="{r * 1.9:.0f}" fill="{col[0]}" opacity="0.25"/>'
                        f'<g id="{sid}R">{rays}</g><circle r="{r}" fill="url(#{sid}G)"/>{f}</g>')
        self.anim(lambda st, t0, t1: st.tw(f"#{sid}R", {"rotation": 40 * (t1 - t0) / 6, "svgOrigin": "0 0", "duration": t1 - t0, "ease": "none"}, t0))

    def moon(self, x, y, r=64):
        mid = self.id("moon")
        self.add("sky", f'<g transform="translate({x:.0f} {y:.0f})"><circle r="{r * 2.2:.0f}" fill="#fff6c8" opacity="0.12"/><circle r="{r * 1.5:.0f}" fill="#fff6c8" opacity="0.14"/>'
                        f'<g id="{mid}"><circle r="{r}" fill="#fff4c4"/><circle cx="{r * 0.3:.0f}" cy="{-r * 0.2:.0f}" r="{r * 0.18:.0f}" fill="#ece0a8"/>'
                        f'<circle cx="{-r * 0.35:.0f}" cy="{r * 0.3:.0f}" r="{r * 0.12:.0f}" fill="#ece0a8"/>'
                        f'<path d="M{-r * 0.35:.0f} {r * 0.05:.0f} Q0 {r * 0.35:.0f} {r * 0.35:.0f} {r * 0.05:.0f}" fill="none" stroke="#b8a060" stroke-width="5" stroke-linecap="round"/></g></g>')
        self.anim(lambda st, t0, t1: st.tw(f"#{mid}", {"y": -10, "duration": 2.2, "yoyo": True, "repeat": int((t1 - t0) / 2.2), "ease": "sine.inOut"}, t0))

    def stars(self, n, ymax=560):
        ids = []
        for i in range(n):
            sid = self.id("st")
            ids.append(sid)
            x, y, r = self.rnd.uniform(0, 1920), self.rnd.uniform(10, ymax), self.rnd.uniform(1.6, 4.6)
            if i % 7 == 0:
                self.add("sky", f'<path id="{sid}" d="M{x:.0f} {y - r * 2.4:.0f} L{x + r * 0.7:.0f} {y - r * 0.7:.0f} L{x + r * 2.4:.0f} {y:.0f} L{x + r * 0.7:.0f} {y + r * 0.7:.0f} '
                                f'L{x:.0f} {y + r * 2.4:.0f} L{x - r * 0.7:.0f} {y + r * 0.7:.0f} L{x - r * 2.4:.0f} {y:.0f} L{x - r * 0.7:.0f} {y - r * 0.7:.0f}z" fill="#fff8d0"/>')
            else:
                self.add("sky", f'<circle id="{sid}" cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="#fff"/>')

        def tw(st, t0, t1):
            for i, sid in enumerate(ids[::2]):
                d = 0.5 + (i % 5) * 0.22
                st.tw(f"#{sid}", {"opacity": 0.2, "duration": d, "yoyo": True, "repeat": int((t1 - t0) / d), "ease": "sine.inOut"}, t0 + (i % 7) * 0.13)
        self.anim(tw)
        # a shooting star now and then
        ss = self.id("ss")
        self.add("sky", f'<g id="{ss}" opacity="0"><path d="M0 0 L-160 -60" stroke="#fff" stroke-width="4" stroke-linecap="round" opacity="0.7"/><circle r="5" fill="#fff"/></g>')
        sx, sy = self.rnd.uniform(500, 1500), self.rnd.uniform(80, 260)

        def shoot(st, t0, t1):
            t = t0 + 1.2
            while t < t1 - 0.6:
                st.tw(f"#{ss}", {"x": sx, "y": sy, "opacity": 1}, t, "set")
                st.tw(f"#{ss}", {"x": sx + 420, "y": sy + 160, "opacity": 0, "duration": 0.7, "ease": "power1.in"}, t)
                t += 4.5
        self.anim(shoot)

    def birds(self, n):
        for i in range(n):
            bid = self.id("bd")
            y = self.rnd.uniform(160, 380)
            s = self.rnd.uniform(0.6, 1.0)
            svg_b = (f'<g id="{bid}" transform="translate(-80 {y:.0f}) scale({s:.2f})"><g class="{bid}w">'
                     f'<path d="M-24 0 Q-12 -14 0 0 Q12 -14 24 0" fill="none" stroke="#3a3a4a" stroke-width="5" stroke-linecap="round"/></g></g>')
            if getattr(self, "_orb_i", None) is not None:      # birds fly behind the sun, never across its face
                self.L["sky"].insert(self._orb_i, svg_b)
                self._orb_i += 1
            else:
                self.add("sky", svg_b)
            d = self.rnd.uniform(9, 14)
            off = self.rnd.uniform(0, 4)

            def fly(st, t0, t1, bid=bid, y=y, s=s, d=d, off=off):
                t = t0 - off
                while t < t1:
                    st.tw(f"#{bid}", {"x": -80, "y": y}, max(t0, t), "set")
                    st.tw(f"#{bid}", {"x": 2000, "y": y - 60, "duration": d, "ease": "none"}, max(t0, t))
                    t += d + 2
                st.tw(f"#{bid} .{bid}w", {"scaleY": -0.6, "transformOrigin": "50% 100%", "duration": 0.22, "yoyo": True, "repeat": int((t1 - t0) / 0.22), "ease": "sine.inOut"}, t0)
            self.anim(fly)

    # ---------------------------------------------------------------- weather
    def rain(self, n=90):
        ids = []
        for i in range(n):
            rid = self.id("rn")
            ids.append(rid)
            x, y, l = self.rnd.uniform(-200, 1920), self.rnd.uniform(-1080, 0), self.rnd.uniform(26, 46)
            self.add("front", f'<path id="{rid}" d="M{x:.0f} {y:.0f} l-8 {l:.0f}" stroke="#d8e6ff" stroke-width="3" stroke-linecap="round" opacity="0.75"/>')

        def fall(st, t0, t1):
            for i, rid in enumerate(ids):
                d = 0.7 + (i % 5) * 0.08
                st.tw(f"#{rid}", {"y": 1180, "x": -120, "duration": d, "repeat": int((t1 - t0) / d) + 1, "ease": "none"}, t0 - (i % 9) * 0.08)
        self.anim(fall)

    def snowfall(self, n=70):
        ids = []
        for i in range(n):
            sid = self.id("sn")
            ids.append(sid)
            self.add("front", f'<circle id="{sid}" cx="{self.rnd.uniform(0, 1920):.0f}" cy="{self.rnd.uniform(-1080, -10):.0f}" r="{self.rnd.uniform(3, 8):.1f}" fill="#fff" opacity="0.95"/>')

        def fall(st, t0, t1):
            for i, sid in enumerate(ids):
                d = 5 + (i % 6) * 0.9
                st.tw(f"#{sid}", {"y": 1180, "x": 80 if i % 2 else -80, "duration": d, "repeat": int((t1 - t0) / d) + 1, "ease": "none"}, t0 - (i % 11) * 0.6)
        self.anim(fall)

    def wind_leaves(self, n=18, cols=None):
        if cols is None:
            cols = self.rnd.choice([("#7ac943", "#9ad85a", "#5fb63e"), ("#ffb43a", "#ff7a3a", "#e8542a", "#ffd23a"),
                                    ("#ffc8e0", "#ffa8cc", "#fff0f6"), ("#7ac943", "#ffb43a", "#ff7a3a"), ("#b8e07a", "#ffd23a", "#ffffff")])
        ids = []
        for i in range(n):
            lid = self.id("wl")
            ids.append(lid)
            self.add("front", f'<path id="{lid}" d="M0 0 Q10 -14 22 0 Q10 14 0 0z" fill="{cols[i % len(cols)]}" '
                              f'transform="translate({self.rnd.uniform(-400, -40):.0f} {self.rnd.uniform(150, 900):.0f})"/>')

        def blow(st, t0, t1):
            for i, lid in enumerate(ids):
                d = 3.2 + (i % 5) * 0.5
                st.tw(f"#{lid}", {"x": 2400, "y": -140 if i % 2 else 160, "rotation": 720, "transformOrigin": "50% 50%", "duration": d,
                                  "repeat": int((t1 - t0) / d) + 1, "ease": "none"}, t0 - (i % 7) * 0.5)
        self.anim(blow)

    # ---------------------------------------------------------------- far layers
    def far_hills(self, y=700, cols=None, n=2):
        cols = cols or ["#b8e68a", "#9ed46e"]
        if self.weather == "snow":      # snow covers the far hills whatever colour the theme asked for
            cols = [mix(c, "#eef3fa", 0.85) for c in cols]
        for i in range(n):
            self.add("far", f'<path d="{wave_path(y + i * 60, 40 - i * 8, 5 + i * 2, phase=self.rnd.uniform(0, 6))}" fill="{cols[i % len(cols)]}"/>')

    def far_mountains(self, y=700, cols=("#9fb6d8", "#7f9cc6"), snowcap=True):
        for j, c in enumerate(cols):
            d = f"M0 {y + 80}"
            x = -100 + j * 120
            peaks = []
            while x < 2020:
                w = self.rnd.uniform(260, 420)
                h = self.rnd.uniform(220, 380) - j * 60
                peaks.append((x + w / 2, y + 60 - h, w))
                d += f" L{x + w / 2:.0f} {y + 60 - h:.0f} L{x + w:.0f} {y + 60:.0f}"
                x += w * 0.8
            d += f" L1920 {y + 200} L0 {y + 200}z"
            self.add("far", f'<path d="{d}" fill="{c}" stroke-linejoin="round"/>')
            if snowcap and j == 0:
                for (px, py, w) in peaks:
                    self.add("far", f'<path d="M{px:.0f} {py:.0f} L{px - w * 0.13:.0f} {py + 70:.0f} Q{px - w * 0.05:.0f} {py + 56:.0f} {px:.0f} {py + 72:.0f} '
                                    f'Q{px + w * 0.05:.0f} {py + 56:.0f} {px + w * 0.13:.0f} {py + 70:.0f}z" fill="#ffffff"/>')

    def far_sea(self, y=640, col=("#3cb4e6", "#1e8ccc")):
        p = self.p
        self.defs_add(grad(p + "sea", list(col)))
        self.add("far", f'<rect x="0" y="{y}" width="1920" height="{1080 - y}" fill="url(#{p}sea)"/>')
        ids = []
        for i in range(14):
            gid = self.id("gl")
            ids.append(gid)
            self.add("far", f'<path id="{gid}" d="M{self.rnd.uniform(0, 1880):.0f} {self.rnd.uniform(y + 20, y + 140):.0f} q20 -8 40 0" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" opacity="0.7"/>')

        def glint(st, t0, t1):
            for i, gid in enumerate(ids):
                st.tw(f"#{gid}", {"opacity": 0.1, "x": 30, "duration": 1.2 + (i % 4) * 0.3, "yoyo": True, "repeat": int((t1 - t0) / 1.2), "ease": "sine.inOut"}, t0 + i * 0.1)
        self.anim(glint)

    def far_city(self, y=760, cols=("#8fa6d0", "#a9bce0")):
        for j, c in enumerate(cols):
            x = -20 + j * 50
            while x < 1940:
                w = self.rnd.uniform(70, 150)
                h = self.rnd.uniform(140, 360) - j * 60
                self.add("far", f'<rect x="{x:.0f}" y="{y - h:.0f}" width="{w:.0f}" height="{h + 40:.0f}" rx="6" fill="{c}"/>')
                if self.night:
                    for wy in range(int(y - h + 20), int(y), 34):
                        for wx in range(int(x + 12), int(x + w - 16), 26):
                            if self.rnd.random() < 0.45:
                                self.add("lights", f'<rect x="{wx}" y="{wy}" width="12" height="16" rx="2" fill="#ffe28a" opacity="{0.55 + 0.4 * self.rnd.random():.2f}"/>')
                x += w + self.rnd.uniform(6, 30)

    def far_trees(self, y=760, cols=("#5aa848", "#4a9a3c")):
        if self.weather == "snow":
            cols = [mix(c, "#e4ecf6", 0.8) for c in cols]
        for j, c in enumerate(cols):
            x = -40 + j * 40
            while x < 1960:
                r = self.rnd.uniform(50, 90)
                self.add("far", f'<circle cx="{x:.0f}" cy="{y - r * 0.6 + j * 30:.0f}" r="{r:.0f}" fill="{c}"/>')
                x += r * 1.2

    # ---------------------------------------------------------------- grounds
    def ground(self, y=820, cols=("#8fdc5e", "#5fb63e"), tufts=True, flowers=True, wave=24):
        p = self.p
        gid = self.id("gr")
        self.defs_add(grad(gid, list(cols)))
        top = cols[0]
        snowy = self.weather == "snow"
        if snowy:
            gid2 = self.id("gs")
            self.defs_add(grad(gid2, ["#ffffff", "#dde8f4"]))
        self.add("ground", f'<path d="{wave_path(y, wave, 4, phase=self.rnd.uniform(0, 6))}" fill="url(#{gid2 if snowy else gid})"/>')
        if tufts and not snowy:
            dk = mix(cols[1], "#000000", 0.15)
            for _ in range(60):
                x, yy = self.rnd.uniform(0, 1920), self.rnd.uniform(y + 30, 1075)
                self.add("ground", f'<path d="M{x:.0f} {yy:.0f} q4 -18 8 0 q4 -14 8 0" fill="none" stroke="{dk}" stroke-width="4" stroke-linecap="round"/>')
        if flowers and not snowy:
            self.flowers(30, y + 40, 1075)
        if self.weather == "rain":
            self.puddles(y)

    def flowers(self, n, y0, y1, cols=("#ff6f91", "#ffd23a", "#ffffff", "#b38cff", "#ff9a3a")):
        for i in range(n):
            x = self.rnd.uniform(10, 1910)
            if 560 < x < 1360 and self.rnd.random() < 0.6:
                continue
            y = self.rnd.uniform(y0, y1)
            c = cols[i % len(cols)]
            s = 0.6 + (y - y0) / max(1, (y1 - y0)) * 0.6
            self.add("ground", f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><path d="M0 0 v18" stroke="#3f9a32" stroke-width="3"/>'
                               + "".join(f'<circle cx="{8 * math.cos(a):.1f}" cy="{8 * math.sin(a):.1f}" r="7" fill="{c}"/>' for a in (0, 1.26, 2.51, 3.77, 5.03))
                               + '<circle r="5" fill="#ffb400"/></g>')

    def puddles(self, y):
        for i in range(3):
            x = self.rnd.uniform(200, 1700)
            yy = self.rnd.uniform(y + 80, 1040)
            pid = self.id("pd")
            self.add("ground", f'<ellipse cx="{x:.0f}" cy="{yy:.0f}" rx="110" ry="20" fill="#9ab4d0" opacity="0.8"/>'
                               f'<ellipse id="{pid}" cx="{x:.0f}" cy="{yy:.0f}" rx="20" ry="4" fill="none" stroke="#fff" stroke-width="3" opacity="0.8"/>')

            def rip(st, t0, t1, pid=pid):
                st.tw(f"#{pid}", {"attr": {"rx": 90, "ry": 16}, "opacity": 0, "duration": 0.9, "repeat": int((t1 - t0) / 0.9), "ease": "power1.out"}, t0)
            self.anim(rip)

    # ---------------------------------------------------------------- common props (all return svg; caller places the layer)
    def sway(self, gid, ang=1.6, origin="0 0", period=2.6):
        if self.weather == "windy":
            ang *= 2.2
            period *= 0.6
        off = self.rnd.uniform(0, period)       # drawn at build time, so the motion is the same every render
        self.anim(lambda st, t0, t1: st.tw(f"#{gid}", {"rotation": ang, "svgOrigin": origin, "duration": period, "yoyo": True,
                                                       "repeat": int((t1 - t0) / period) + 1, "ease": "sine.inOut"}, t0 - off))

    def bob(self, gid, dy=-10, period=1.6):
        self.anim(lambda st, t0, t1: st.tw(f"#{gid}", {"y": dy, "duration": period, "yoyo": True, "repeat": int((t1 - t0) / period) + 1, "ease": "sine.inOut"}, t0))

    def tree(self, x, y, s=1.0, kind="round", cols=None):
        """round | pine | palm | apple | blossom | autumn; snow on top in snowy weather"""
        gid = self.id("tr")
        snow = self.weather == "snow"
        if kind == "pine":
            c = cols or ("#2f8a4a", "#3fa058")
            body = (f'<rect x="-14" y="-60" width="28" height="70" fill="#7a4a2a"/>'
                    f'<g id="{gid}"><path d="M0 -420 L-130 -170 L130 -170z" fill="{c[1]}"/><path d="M0 -320 L-160 -60 L160 -60z" fill="{c[0]}"/>'
                    + ('<path d="M0 -420 L-50 -330 Q0 -350 50 -330z" fill="#fff"/><path d="M-150 -70 Q0 -110 150 -70 L130 -90 Q0 -120 -130 -90z" fill="#fff"/>' if snow else "")
                    + '</g>')
            origin = "0 -40"
        elif kind == "palm":
            c = cols or ("#3fae4a", "#2f9a3c")
            leaves = "".join(f'<path d="M0 0 Q{70 * math.cos(math.radians(a)):.0f} {70 * math.sin(math.radians(a)) - 40:.0f} {150 * math.cos(math.radians(a)):.0f} {150 * math.sin(math.radians(a)) + 10:.0f} '
                             f'Q{80 * math.cos(math.radians(a)):.0f} {80 * math.sin(math.radians(a)) - 10:.0f} 0 0z" fill="{c[i % 2]}"/>' for i, a in enumerate(range(-170, 10, 30)))
            if snow:     # a white blanket along the top of each frond, green showing underneath and at the tips
                leaves += "".join(f'<path d="M0 -4 Q{66 * math.cos(math.radians(a)):.0f} {66 * math.sin(math.radians(a)) - 46:.0f} {126 * math.cos(math.radians(a)):.0f} {126 * math.sin(math.radians(a)) - 6:.0f} '
                                  f'Q{74 * math.cos(math.radians(a)):.0f} {74 * math.sin(math.radians(a)) - 26:.0f} 0 -4z" fill="#ffffff" opacity="0.92"/>' for a in range(-170, 10, 30))
            body = (f'<path d="M-16 0 Q-30 -200 10 -420 L34 -416 Q0 -200 16 0z" fill="#b07a44"/>'
                    f'<g id="{gid}" transform="translate(22 -420)">{leaves}<circle cx="-10" cy="16" r="16" fill="#7a4a2a"/><circle cx="12" cy="20" r="15" fill="#6a3a1a"/></g>')
            origin = "22 -420"
        else:
            c = cols or {"round": ("#5fbf4a", "#4fae3c", "#78d562"), "apple": ("#5fbf4a", "#4fae3c", "#78d562"),
                         "blossom": ("#ffb8d8", "#ff9ac4", "#ffd0e4"), "autumn": ("#ff9a3a", "#e8642a", "#ffc23a")}.get(kind, ("#5fbf4a", "#4fae3c", "#78d562"))
            if snow:
                c = ("#5a9a72", "#4a8a64", "#6aaa80")     # winter green, with snow lying on top (below)
            extra = ""
            if kind == "apple" and not snow:
                extra = "".join(f'<circle cx="{dx}" cy="{dy}" r="15" fill="#ff4a4a"/><circle cx="{dx - 4}" cy="{dy - 5}" r="4" fill="#fff" opacity="0.6"/>'
                                for dx, dy in ((-60, -150), (40, -200), (70, -110), (-20, -250), (-90, -90)))
            if kind == "blossom":
                extra = "".join(f'<circle cx="{self.rnd.uniform(-120, 120):.0f}" cy="{self.rnd.uniform(-290, -70):.0f}" r="6" fill="#fff"/>' for _ in range(14))
            body = (f'<path d="M-22 10 L-16 -140 Q0 -150 16 -140 L22 10z" fill="#8a5a34"/>'
                    f'<g id="{gid}"><circle cy="-200" r="120" fill="{c[0]}"/><circle cx="-90" cy="-130" r="84" fill="{c[1]}"/><circle cx="92" cy="-140" r="90" fill="{c[1]}"/>'
                    f'<circle cx="-30" cy="-280" r="80" fill="{c[2]}"/><circle cx="40" cy="-180" r="60" fill="{c[2]}" opacity="0.5"/>{extra}'
                    + ('<path d="M-110 -250 Q-80 -330 -30 -356 Q20 -362 60 -318 Q110 -300 118 -240 Q90 -262 60 -250 Q20 -290 -20 -282 Q-70 -270 -110 -250z" fill="#ffffff"/>'
                       '<path d="M-170 -150 Q-150 -200 -100 -210 Q-60 -200 -40 -170 Q-90 -186 -170 -150z" fill="#f4f8ff"/>'
                       '<path d="M40 -170 Q70 -224 120 -226 Q170 -214 182 -160 Q130 -190 40 -170z" fill="#f4f8ff"/>' if snow else "") + '</g>')
            origin = "0 -100"
        self.sway(gid, 1.4, origin)
        return f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})">{body}</g>'

    def bush(self, x, y, s=1.0, col=("#4fae3c", "#5fbf4a", "#78d562"), berries=None):
        b = "".join(f'<circle cx="{dx}" cy="{dy}" r="9" fill="{berries}"/>' for dx, dy in ((-40, -40), (10, -70), (50, -30), (-10, -20))) if berries else ""
        snow = '<path d="M-90 -50 Q-40 -120 20 -100 Q80 -110 96 -40 Q40 -80 -90 -50z" fill="#fff"/>' if self.weather == "snow" else ""
        return (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><circle cx="-50" cy="-30" r="56" fill="{col[0]}"/><circle cx="40" cy="-36" r="62" fill="{col[1]}"/>'
                f'<circle cx="-4" cy="-70" r="56" fill="{col[2]}"/><rect x="-100" y="-30" width="200" height="32" rx="16" fill="{col[0]}"/>{b}{snow}</g>')

    def house(self, x, y, s=1.0, wall="#ffe6b8", roof="#e8574f", door="#a0603a", chimney=True):
        p = self.id("hs")
        win = "#ffe28a" if self.night else "#bfe6ff"
        smoke = ""
        if chimney:
            smoke = "".join(f'<circle id="{p}sm{i}" cx="300" cy="10" r="{16 + i * 6}" fill="#ffffff" opacity="0.8"/>' for i in range(3))
        svg = (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})">'
               + (f'<rect x="280" y="20" width="44" height="80" fill="{mix(roof, "#000000", 0.2)}"/>{smoke}' if chimney else "")
               + f'<rect x="0" y="120" width="380" height="280" rx="10" fill="{wall}"/><rect x="300" y="120" width="80" height="280" fill="#000" opacity="0.06"/>'
               f'<path d="M-30 136 L190 -20 L410 136z" fill="{roof}"/><path d="M-30 136 L190 -20 L410 136" fill="none" stroke="{mix(roof, "#000000", 0.2)}" stroke-width="10" stroke-linejoin="round"/>'
               f'<rect x="150" y="250" width="80" height="150" rx="40" fill="{door}"/><circle cx="212" cy="330" r="6" fill="#ffd23a"/>'
               + "".join(f'<rect x="{wx}" y="180" width="80" height="80" rx="10" fill="{win}" stroke="#fff" stroke-width="8"/><path d="M{wx + 40} 180 v80 M{wx} 220 h80" stroke="#fff" stroke-width="6"/>'
                         f'<rect x="{wx - 6}" y="262" width="92" height="16" rx="6" fill="#a0603a"/>'
                         + "".join(f'<circle cx="{wx + fx}" cy="258" r="8" fill="{fc}"/>' for fx, fc in ((12, "#ff6f91"), (40, "#ffd23a"), (68, "#b38cff")))
                         for wx in (40, 260)) + '</g>')
        if chimney:
            def smoke_anim(st, t0, t1, p=p):
                for i in range(3):
                    st.tw(f"#{p}sm{i}", {"y": -140, "x": 30, "scale": 1.8, "opacity": 0, "transformOrigin": "50% 50%", "duration": 2.4, "repeat": int((t1 - t0) / 2.4) + 1, "ease": "none"}, t0 - i * 0.8)
            self.anim(smoke_anim)
        if self.night:
            for wx in (40, 260):
                self.add("lights", f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><rect x="{wx}" y="180" width="80" height="80" rx="10" fill="#ffd86a" opacity="0.85"/>'
                                   f'<circle cx="{wx + 40}" cy="220" r="80" fill="#ffd86a" opacity="0.15"/></g>')
        return svg

    def fence(self, y, x0=0, x1=1920, col="#fff7ec", line="#e6d6bf"):
        out = "".join(f'<path d="M{x} {y + 90} v-90 l14 -18 l14 18 v90z" fill="{col}" stroke="{line}" stroke-width="3"/>' for x in range(int(x0), int(x1), 46))
        return out + f'<rect x="{x0}" y="{y + 18}" width="{x1 - x0}" height="14" fill="{col}"/><rect x="{x0}" y="{y + 58}" width="{x1 - x0}" height="14" fill="{col}"/>'

    def butterflies(self, n=3, cols=("#ff6fb0", "#ffb43a", "#7a8cff")):
        if self.night or self.weather in ("rain", "snow"):
            return
        for i in range(n):
            bid = self.id("bf")
            x, y = self.rnd.uniform(200, 1700), self.rnd.uniform(500, 820)
            c = cols[i % len(cols)]
            self.add("front", f'<g id="{bid}" transform="translate({x:.0f} {y:.0f})"><g class="{bid}w"><ellipse cx="-9" cy="-4" rx="10" ry="13" fill="{c}"/>'
                              f'<ellipse cx="9" cy="-4" rx="10" ry="13" fill="{c}"/><ellipse cx="-7" cy="9" rx="7" ry="8" fill="{c}"/><ellipse cx="7" cy="9" rx="7" ry="8" fill="{c}"/></g>'
                              f'<rect x="-2" y="-10" width="4" height="24" rx="2" fill="#3a2a2a"/></g>')

            def fl(st, t0, t1, bid=bid, x=x, y=y):
                st.tw(f"#{bid} .{bid}w", {"scaleX": 0.25, "transformOrigin": "50% 50%", "duration": 0.12, "yoyo": True, "repeat": int((t1 - t0) / 0.12), "ease": "sine.inOut"}, t0)
                t, j = t0, 0
                while t < t1:
                    st.tw(f"#{bid}", {"x": x + 160 * math.sin(j * 1.3), "y": y - 70 * abs(math.cos(j * 0.9)), "duration": 1.1, "ease": "sine.inOut"}, t)
                    t += 1.1
                    j += 1
            self.anim(fl)

    def fireflies(self, n=16):
        if self.weather in ("rain", "snow"):
            return
        for i in range(n):
            fid = self.id("ff")
            x, y = self.rnd.uniform(60, 1860), self.rnd.uniform(520, 1000)
            self.add("lights", f'<g id="{fid}" transform="translate({x:.0f} {y:.0f})"><circle r="16" fill="#fff38a" opacity="0.25"/><circle r="5" fill="#fffbd0"/></g>')

            def fl(st, t0, t1, fid=fid, x=x, y=y, i=i):
                st.tw(f"#{fid}", {"opacity": 0.15, "duration": 0.7 + (i % 4) * 0.2, "yoyo": True, "repeat": int((t1 - t0) / 0.7), "ease": "sine.inOut"}, t0 + i * 0.1)
                st.tw(f"#{fid}", {"x": x + 50 * (1 if i % 2 else -1), "y": y - 40, "duration": 2.5, "yoyo": True, "repeat": int((t1 - t0) / 2.5), "ease": "sine.inOut"}, t0)
            self.anim(fl)

    def lamp_post(self, x, y, s=1.0):
        svg = (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><rect x="-8" y="-300" width="16" height="300" fill="#3a4a6a"/>'
               f'<rect x="-30" y="-6" width="60" height="12" rx="6" fill="#3a4a6a"/><path d="M-26 -300 L26 -300 L18 -350 L-18 -350z" fill="#4a5a7a"/>'
               f'<rect x="-16" y="-344" width="32" height="40" rx="6" fill="{"#ffe28a" if self.night else "#e8f2ff"}"/></g>')
        if self.night:
            self.add("lights", f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><circle cy="-324" r="90" fill="#ffe28a" opacity="0.22"/>'
                               f'<ellipse cy="-4" rx="120" ry="24" fill="#ffe28a" opacity="0.22"/></g>')     # a soft pool of light on the ground (a cone read as a grey tent)
        return svg
