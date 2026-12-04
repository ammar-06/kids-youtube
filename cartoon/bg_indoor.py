"""Indoor theme pack for bgkit. Every room has a window that shows the time of day (morning / day / sunset / night)
and the weather (clear / rain running down the glass / snow falling outside); sunlight falls on the floor by day and
lamps glow at night. Two genuinely different arrangements per room (each also mirrored by the kit).

    kitchen        fridge + cooker with steaming pot / sink under the window + dining table
    living_room    sofa, arc lamp, fireplace / bookcase, armchair, fish tank, ceiling fan
    bedroom        bed, wardrobe, star mobile / desk, canopy bed, fairy lights, paper balloon
    bathroom       bathtub with bubbles + duck, sink, mirror / claw-foot tub, porthole, vanity
    classroom      chalkboard, alphabet rug, teacher's desk, globe / hamster wheel, cubbies, pin board
    library        tall bookcases, arched window, ladder, beanbags / reading nook, librarian desk
    playroom       toy shelves, teepee, rocking horse / slide, ball pit, wall train, dollhouse
    toy_shop       shelves of toys, counter, plane on a string / window display, giant teddy, kites
    bakery         display counter with cakes, oven, bread shelves / turning cake stand, menu board
    doctor_office  exam bed, heart monitor, eye chart, fish tank / height chart, scale, cabinet
    art_room       easel, paintings on a line, paint shelf / craft table, colour wheel, drying rack
    music_room     piano + metronome, drum kit / xylophone, record player, instrument wall

Layout rules: floor top ~ y 800, the stage (x 520-1400) is kept free of anything taller than ~120 px.
"""
import math
import bgkit
from bgkit import mix, grad

FY = 800
FONT = 'font-family="Rounded, Fredoka, sans-serif" font-weight="700"'
RAINBOW = ["#ff5a5f", "#ff9a3a", "#ffd23a", "#4cc85a", "#3aa8ff", "#a26bff", "#ff7ac6"]


# ============================================================================================ small helpers
def rep(t0, t1, d):
    return int((t1 - t0) / d) + 1


def rgo(id_, stops):
    """radial gradient with opacity stops: (offset, colour, opacity)"""
    return f'<radialGradient id="{id_}">' + "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in stops) + '</radialGradient>'


def lgo(id_, stops, vertical=True):
    a = 'x1="0" y1="0" x2="0" y2="1"' if vertical else 'x1="0" y1="0" x2="1" y2="0"'
    return f'<linearGradient id="{id_}" {a}>' + "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{op}"/>' for o, c, op in stops) + '</linearGradient>'


def G(k, c1, c2, vertical=True):
    """cached two-stop gradient -> url(#id)"""
    cache = k.__dict__.setdefault("_gcache", {})
    key = (c1, c2, vertical)
    if key not in cache:
        gid = k.id("g")
        k.defs_add(grad(gid, [c1, c2], vertical))
        cache[key] = gid
    return f"url(#{cache[key]})"


def P(k, x, y, body, s=1.0, flip=False):
    """place a drawing (local origin) at layout x (mirrored by the kit); flip=True also mirrors the drawing itself"""
    sx = -s if (flip and k.mirror) else s
    return f'<g transform="translate({k.X(x):.0f} {y:.0f}) scale({sx:.3f} {s:.3f})">{body}</g>'


def RX(k, xa, xb):
    """mirrored x span -> (left, width)"""
    a, b = k.X(xa), k.X(xb)
    return min(a, b), abs(b - a)


def star_d(x, y, r, ri=None):
    ri = ri or r * 0.45
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else ri
        pts.append(f"{x + rr * math.cos(a):.1f} {y + rr * math.sin(a):.1f}")
    return "M" + " L".join(pts) + "z"


def heart_d(x, y, s):
    return (f"M{x:.1f} {y + 0.9 * s:.1f} C{x - 1.4 * s:.1f} {y - 0.1 * s:.1f} {x - 0.7 * s:.1f} {y - 1.1 * s:.1f} {x:.1f} {y - 0.35 * s:.1f} "
            f"C{x + 0.7 * s:.1f} {y - 1.1 * s:.1f} {x + 1.4 * s:.1f} {y - 0.1 * s:.1f} {x:.1f} {y + 0.9 * s:.1f}z")


def shadow(w, y=0, op=0.13):
    return f'<ellipse cx="0" cy="{y}" rx="{w:.0f}" ry="{max(6, w * 0.07):.0f}" fill="#2a1a3a" opacity="{op}"/>'


def txt(x, y, s, size, fill, anchor="middle", extra=""):
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" {FONT} font-size="{size}" fill="{fill}" {extra}>{s}</text>'


# ---------------------------------------------------------------- animation helpers (all register on k)
def a_sway(k, gid, ang, origin, period, phase=0.0):
    def f(st, t0, t1):
        st.tw(f"#{gid}", {"rotation": -ang, "svgOrigin": origin}, t0, "set")
        st.tw(f"#{gid}", {"rotation": ang, "svgOrigin": origin, "duration": period, "yoyo": True, "repeat": rep(t0, t1, period), "ease": "sine.inOut"}, t0 + phase)
    k.anim(f)


def a_bob(k, gid, dy, period, phase=0.0, dx=0, rot=0, origin="0 0"):
    def f(st, t0, t1):
        pr = {"y": dy, "duration": period, "yoyo": True, "repeat": rep(t0, t1, period), "ease": "sine.inOut"}
        if dx:
            pr["x"] = dx
        if rot:
            pr["rotation"] = rot
            pr["svgOrigin"] = origin
        st.tw(f"#{gid}", pr, t0 + phase)
    k.anim(f)


def a_spin(k, gid, origin, dps, start=0):
    def f(st, t0, t1):
        if start:
            st.tw(f"#{gid}", {"rotation": start, "svgOrigin": origin}, t0, "set")
        st.tw(f"#{gid}", {"rotation": start + dps * (t1 - t0), "svgOrigin": origin, "duration": t1 - t0, "ease": "none"}, t0)
    k.anim(f)


def a_pulse(k, gid, props, period, phase=0.0, ease="sine.inOut"):
    def f(st, t0, t1):
        pr = dict(props)
        pr.update({"duration": period, "yoyo": True, "repeat": rep(t0, t1, period), "ease": ease})
        st.tw(f"#{gid}", pr, t0 + phase)
    k.anim(f)


def a_tick(k, gid, start=0):
    """second hand: one 6 degree jump per second"""
    def f(st, t0, t1):
        n = max(1, int(t1 - t0))
        st.tw(f"#{gid}", {"rotation": start, "svgOrigin": "0 0"}, t0, "set")
        st.tw(f"#{gid}", {"rotation": start + 6 * n, "svgOrigin": "0 0", "duration": n, "ease": f"steps({n})"}, t0)
    k.anim(f)


def steam(k, x, y, n=3, s=1.0, col="#ffffff", ab=False):
    """rising curls of steam at layout x (already mirrored inside)"""
    out = ""
    ids = []
    for i in range(n):
        sid = k.id("stm")
        ids.append(sid)
        dx = (i - (n - 1) / 2) * 26 * s
        out += (f'<g transform="translate({(x if ab else k.X(x)) + dx:.0f} {y:.0f}) scale({s:.2f})"><path id="{sid}" d="M0 0 Q-14 -26 0 -52 Q14 -78 0 -104" fill="none" '
                f'stroke="{col}" stroke-width="12" stroke-linecap="round" opacity="0.75"/></g>')

    def f(st, t0, t1):
        for i, sid in enumerate(ids):
            st.tw(f"#{sid}", {"y": -50, "opacity": 0, "scaleX": 1.5, "transformOrigin": "50% 100%", "duration": 1.7,
                              "repeat": rep(t0, t1, 1.7), "ease": "none"}, t0 - i * 0.55)
    k.anim(f)
    return out


# ============================================================================================ room shell
def wallpaper(k, fy, cols, pattern=None, pc="#ffffff", op=0.35, y0=0, y1=None, sp=96):
    y1 = fy if y1 is None else y1
    out = f'<rect x="0" y="{y0}" width="1920" height="{y1 - y0}" fill="{G(k, cols[0], cols[1])}"/>'
    rows = range(y0 + sp // 2, y1, sp)
    if pattern == "stripes":
        out += "".join(f'<rect x="{x}" y="{y0}" width="{sp * 0.42:.0f}" height="{y1 - y0}" fill="{pc}" opacity="{op}"/>' for x in range(0, 1920, sp))
    elif pattern == "dots":
        out += "".join(f'<circle cx="{x + (sp // 2 if (j % 2) else 0)}" cy="{y}" r="{sp * 0.09:.1f}" fill="{pc}" opacity="{op}"/>'
                       for j, y in enumerate(rows) for x in range(0, 1960, sp))
    elif pattern == "stars":
        out += "".join(f'<path d="{star_d(x + (sp // 2 if (j % 2) else 0), y, sp * 0.13)}" fill="{pc}" opacity="{op}"/>'
                       for j, y in enumerate(rows) for x in range(0, 1960, sp))
    elif pattern == "hearts":
        out += "".join(f'<path d="{heart_d(x + (sp // 2 if (j % 2) else 0), y, sp * 0.1)}" fill="{pc}" opacity="{op}"/>'
                       for j, y in enumerate(rows) for x in range(0, 1960, sp))
    elif pattern == "diamonds":
        out += "".join(f'<rect x="{x - 9 + (sp // 2 if (j % 2) else 0)}" y="{y - 9}" width="18" height="18" rx="3" transform="rotate(45 {x + (sp // 2 if (j % 2) else 0)} {y})" fill="{pc}" opacity="{op}"/>'
                       for j, y in enumerate(rows) for x in range(0, 1960, sp))
    elif pattern == "flowers":
        for j, y in enumerate(rows):
            for x in range(0, 1960, sp):
                cx = x + (sp // 2 if j % 2 else 0)
                out += "".join(f'<circle cx="{cx + 8 * math.cos(a):.1f}" cy="{y + 8 * math.sin(a):.1f}" r="6.5" fill="{pc}" opacity="{op}"/>' for a in (0, 1.26, 2.51, 3.77, 5.03))
                out += f'<circle cx="{cx}" cy="{y}" r="4" fill="#ffffff" opacity="{op}"/>'
    elif pattern == "checks":
        out += "".join(f'<rect x="{x}" y="{y0}" width="{sp // 2}" height="{y1 - y0}" fill="{pc}" opacity="{op * 0.6}"/>' for x in range(0, 1920, sp))
        out += "".join(f'<rect x="0" y="{y}" width="1920" height="{sp // 2}" fill="{pc}" opacity="{op * 0.6}"/>' for y in range(y0, y1, sp))
    elif pattern == "tiles":
        out += "".join(f'<rect x="0" y="{y}" width="1920" height="4" fill="{pc}" opacity="{op}"/>' for y in range(y0, y1, sp))
        out += "".join(f'<rect x="{x}" y="{y0}" width="4" height="{y1 - y0}" fill="{pc}" opacity="{op}"/>' for x in range(0, 1920, sp))
    elif pattern == "subway":
        h = sp // 2
        for j, y in enumerate(range(y0, y1, h)):
            out += f'<rect x="0" y="{y}" width="1920" height="3" fill="{pc}" opacity="{op}"/>'
            out += "".join(f'<rect x="{x + (sp // 2 if j % 2 else 0)}" y="{y}" width="3" height="{h}" fill="{pc}" opacity="{op}"/>' for x in range(0, 1920, sp))
    elif pattern == "planks":
        out += "".join(f'<rect x="{x}" y="{y0}" width="4" height="{y1 - y0}" fill="{pc}" opacity="{op}"/>' for x in range(0, 1920, sp))
    elif pattern == "notes":
        for j, y in enumerate(rows):
            for x in range(0, 1960, sp):
                cx = x + (sp // 2 if j % 2 else 0)
                out += (f'<g transform="translate({cx} {y}) rotate({-12 if j % 2 else 10})" opacity="{op}"><ellipse cx="0" cy="8" rx="9" ry="7" fill="{pc}"/>'
                        f'<rect x="6" y="-18" width="4" height="27" fill="{pc}"/><path d="M8 -18 q12 4 10 14" stroke="{pc}" stroke-width="4" fill="none"/></g>')
    return out


def room(k, fy=FY, wall=("#fff3dc", "#ffe6c2"), pattern=None, pc="#ffffff", op=0.35, sp=96,
         wainscot=None, w_h=200, w_pat=None, w_pc="#ffffff", floor="boards", fcol=("#e7b47c", "#cf9358"), skirting="#ffffff", cornice=True):
    """wall + optional lower panel (wainscot) + skirting + perspective floor"""
    k.fy = fy
    out = wallpaper(k, fy, wall, pattern, pc, op, sp=sp)
    if wainscot:
        wy = fy - w_h
        out += wallpaper(k, fy, (wainscot, mix(wainscot, "#000000", 0.06)), w_pat, w_pc, 0.5, y0=wy, sp=64)
        if not w_pat:
            out += "".join(f'<rect x="{x + 18}" y="{wy + 30}" width="{150 - 36}" height="{w_h - 70}" rx="8" fill="#000" opacity="0.04"/>'
                           f'<rect x="{x + 18}" y="{wy + 30}" width="{150 - 36}" height="4" fill="#fff" opacity="0.4"/>' for x in range(0, 1920, 150))
        out += (f'<rect x="0" y="{wy - 14}" width="1920" height="18" rx="4" fill="{mix(wainscot, "#ffffff", 0.45)}"/>'
                f'<rect x="0" y="{wy + 2}" width="1920" height="6" fill="#000" opacity="0.06"/>')
    if cornice:
        out += f'<rect x="0" y="0" width="1920" height="26" fill="{mix(wall[0], "#ffffff", 0.5)}"/><rect x="0" y="26" width="1920" height="6" fill="#000" opacity="0.05"/>'
    out += (f'<rect x="0" y="{fy - 30}" width="1920" height="30" fill="{skirting}"/><rect x="0" y="{fy - 30}" width="1920" height="5" fill="#fff" opacity="0.6"/>'
            f'<rect x="0" y="{fy - 4}" width="1920" height="4" fill="#000" opacity="0.08"/>')
    k.add("far", out)
    k.add("ground", floor_svg(k, fy, floor, fcol))


def floor_svg(k, fy, kind, cols):
    vx, vy = 960, fy - 900
    sc = (1080 - vy) / (fy - vy)
    out = f'<rect x="0" y="{fy}" width="1920" height="{1080 - fy}" fill="{G(k, cols[0], cols[1])}"/>'
    dk = mix(cols[1], "#5a3a2a", 0.35)
    if kind == "boards":
        step = 96
        xs = list(range(-1400, 3400, step))
        for i, xt in enumerate(xs):
            xb = vx + (xt - vx) * sc
            if i % 2 == 0 and i + 1 < len(xs):
                xt2 = xs[i + 1]
                xb2 = vx + (xt2 - vx) * sc
                out += f'<path d="M{xt} {fy} L{xt2} {fy} L{xb2:.0f} 1080 L{xb:.0f} 1080z" fill="#ffffff" opacity="0.07"/>'
            out += f'<path d="M{xt} {fy} L{xb:.0f} 1080" stroke="{dk}" stroke-width="3" opacity="0.35"/>'
        rnd = k.rnd
        for i in range(len(xs) - 1):
            for _ in range(2):
                y = rnd.uniform(fy + 20, 1070)
                f = (y - vy) / (fy - vy)
                xa, xb_ = vx + (xs[i] - vx) * f, vx + (xs[i + 1] - vx) * f
                if -50 < xa < 1970:
                    out += f'<path d="M{xa:.0f} {y:.0f} L{xb_:.0f} {y:.0f}" stroke="{dk}" stroke-width="3" opacity="0.3"/>'
    elif kind in ("tiles", "lino"):
        c2 = cols[2] if len(cols) > 2 else mix(cols[0], "#000000", 0.08)
        step = 120 if kind == "tiles" else 190
        xs = list(range(-1800, 3800, step))
        ys = [fy]
        g = 26 if kind == "tiles" else 40
        while ys[-1] < 1080:
            ys.append(ys[-1] + g)
            g *= 1.28
        for j in range(len(ys) - 1):
            fa, fb = (ys[j] - vy) / (fy - vy), (ys[j + 1] - vy) / (fy - vy)
            for i in range(len(xs) - 1):
                if (i + j) % 2:
                    continue
                x1, x2 = xs[i], xs[i + 1]
                pts = [(vx + (x1 - vx) * fa, ys[j]), (vx + (x2 - vx) * fa, ys[j]), (vx + (x2 - vx) * fb, ys[j + 1]), (vx + (x1 - vx) * fb, ys[j + 1])]
                if max(p[0] for p in pts) < -10 or min(p[0] for p in pts) > 1930:
                    continue
                out += '<path d="M' + " L".join(f"{a:.0f} {b:.0f}" for a, b in pts) + f'z" fill="{c2}"/>'
        out += "".join(f'<rect x="0" y="{y:.0f}" width="1920" height="2" fill="#ffffff" opacity="0.35"/>' for y in ys[1:])
    elif kind == "carpet":
        rnd = k.rnd
        out += "".join(f'<circle cx="{rnd.uniform(0, 1920):.0f}" cy="{rnd.uniform(fy + 10, 1078):.0f}" r="{rnd.uniform(1.5, 3):.1f}" fill="#ffffff" opacity="0.18"/>' for _ in range(160))
    out += f'<rect x="0" y="{fy}" width="1920" height="26" fill="{G(k, "#2a1a3a", cols[0])}" opacity="0.13"/>'
    return out


def rug(k, x, y, w, h, cols, kind="oval"):
    """a rug lying on the floor, centre (x, y)"""
    X = k.X(x)
    if kind == "oval":
        out = (f'<ellipse cx="{X:.0f}" cy="{y + 6}" rx="{w / 2 + 6:.0f}" ry="{h / 2 + 4:.0f}" fill="#2a1a3a" opacity="0.1"/>'
               + "".join(f'<ellipse cx="{X:.0f}" cy="{y}" rx="{w / 2 * (1 - i * 0.2):.0f}" ry="{h / 2 * (1 - i * 0.2):.0f}" fill="{cols[i % len(cols)]}"/>' for i in range(4))
               + f'<ellipse cx="{X:.0f}" cy="{y}" rx="{w / 2 - 18:.0f}" ry="{h / 2 - 8:.0f}" fill="none" stroke="#ffffff" stroke-width="5" stroke-dasharray="18 14" opacity="0.7"/>')
    else:   # rectangle seen in perspective + fringes
        t, b = y - h / 2, y + h / 2
        sk = w * 0.08
        d = f"M{X - w / 2 + sk:.0f} {t:.0f} L{X + w / 2 - sk:.0f} {t:.0f} L{X + w / 2:.0f} {b:.0f} L{X - w / 2:.0f} {b:.0f}z"
        out = f'<path d="{d}" fill="{cols[0]}"/>'
        out += (f'<path d="M{X - w / 2 + sk + 26:.0f} {t + 12:.0f} L{X + w / 2 - sk - 26:.0f} {t + 12:.0f} L{X + w / 2 - 28:.0f} {b - 14:.0f} L{X - w / 2 + 28:.0f} {b - 14:.0f}z" '
                f'fill="{cols[1]}"/>')
        out += f'<ellipse cx="{X:.0f}" cy="{y:.0f}" rx="{w * 0.22:.0f}" ry="{h * 0.25:.0f}" fill="{cols[2 % len(cols)]}"/>'
        out += "".join(f'<path d="{star_d(X + dx * w * 0.32, y, h * 0.12, h * 0.05)}" fill="{cols[0]}"/>' for dx in (-1, 1))
        out += "".join(f'<rect x="{X - w / 2 + i * (w / 24):.0f}" y="{b:.0f}" width="4" height="12" fill="{cols[1]}"/>' for i in range(1, 24))
    return out


def finish(k):
    """mood of the light: warm morning, golden sunset, grey rain, cool snow (night tint is the kit's)"""
    t = {"morning": ("#ffcf9a", 0.12), "sunset": ("#ff9a5a", 0.18)}.get(k.time)
    w = {"rain": ("#7f8fae", 0.16), "snow": ("#cfdcff", 0.10)}.get(k.weather)
    out = ""
    for c in (t, w):
        if c:
            out += f'<rect width="1920" height="1080" fill="{c[0]}" opacity="{c[1]}" style="mix-blend-mode:multiply"/>'
    if k.night and not k.L["lights"]:        # a room with no lamp of its own still has the ceiling light on, not a flat murky dim
        gid = k.id("cl")
        k.defs_add(rgo(gid, [(0, "#ffe2a0", 0.34), (0.55, "#ffd88a", 0.14), (1, "#ffd88a", 0)]))
        k.add("lights", f'<ellipse cx="960" cy="240" rx="900" ry="560" fill="url(#{gid})"/>')
    if k.time == "sunset" and not k.night:
        gid = k.id("sg")
        k.defs_add(rgo(gid, [(0, "#ffb070", 0.22), (1, "#ffb070", 0)]))
        out += f'<ellipse cx="{k.__dict__.get("win_x", 960):.0f}" cy="420" rx="900" ry="600" fill="url(#{gid})"/>'
    k.add("props", out)


# ============================================================================================ window
def sky_stops(k):
    t, w = k.time, k.weather
    base = {"morning": ["#8ec9ff", "#ffd7b0", "#ffe9c8"], "day": ["#4fb4ff", "#9fd8ff", "#e2f5ff"],
            "sunset": ["#5a5ac8", "#ff8a6a", "#ffc87a"], "night": ["#0b1238", "#1e2a6a", "#3a3a8a"]}[t]
    if w == "rain":
        base = [mix(a, b, 0.7 if t != "night" else 0.3) for a, b in zip(base, ["#5f6f88", "#8e9cb0", "#b8c2d0"])]
    elif w == "snow":
        base = [mix(a, b, 0.6 if t != "night" else 0.3) for a, b in zip(base, ["#a8b8d0", "#d4deea", "#f0f4fa"])]
    return base


def _cloud(x, y, s, c, sh):
    return (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><ellipse cx="0" cy="10" rx="124" ry="34" fill="{sh}"/>'
            f'<ellipse cx="0" cy="0" rx="92" ry="42" fill="{c}"/><ellipse cx="-64" cy="12" rx="62" ry="31" fill="{c}"/>'
            f'<ellipse cx="66" cy="10" rx="66" ry="33" fill="{c}"/><ellipse cx="14" cy="-30" rx="58" ry="40" fill="{c}"/></g>')


def _view(k, w, h, view):
    """what you see through the glass, in the window's own coordinates (0..w, 0..h)"""
    t, wt, night = k.time, k.weather, k.night
    rnd = k.rnd
    m = min(w, h)
    out = ""
    # sun / moon / stars
    if night:
        ids = []
        for i in range(int(w * h / 5000) + 4):
            sid = k.id("ws")
            ids.append(sid)
            x, y, r = rnd.uniform(8, w - 8), rnd.uniform(8, h * 0.6), rnd.uniform(1.6, 3.4)
            out += (f'<path id="{sid}" d="{star_d(x, y, r * 2.2, r * 0.8)}" fill="#fff8d0"/>' if i % 4 == 0 else f'<circle id="{sid}" cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="#ffffff"/>')

        def tw(st, t0, t1, ids=ids):
            for i, sid in enumerate(ids):
                d = 0.6 + (i % 5) * 0.25
                st.tw(f"#{sid}", {"opacity": 0.25, "duration": d, "yoyo": True, "repeat": rep(t0, t1, d), "ease": "sine.inOut"}, t0 + (i % 6) * 0.17)
        k.anim(tw)
        if wt == "clear" or rnd.random() < 0.5:
            mx, my, r = w * 0.7, h * 0.26, m * 0.1
            mid = k.id("mo")
            out += (f'<circle cx="{mx:.0f}" cy="{my:.0f}" r="{r * 2.2:.0f}" fill="#fff6c8" opacity="0.13"/><g id="{mid}">'
                    f'<circle cx="{mx:.0f}" cy="{my:.0f}" r="{r:.0f}" fill="#fff4c4"/>'
                    f'<circle cx="{mx + r * 0.35:.0f}" cy="{my - r * 0.1:.0f}" r="{r:.0f}" fill="{sky_stops(k)[0]}" opacity="0.0"/>'
                    f'<circle cx="{mx + r * 0.3:.0f}" cy="{my - r * 0.25:.0f}" r="{r * 0.18:.0f}" fill="#ece0a8"/>'
                    f'<circle cx="{mx - r * 0.35:.0f}" cy="{my + r * 0.3:.0f}" r="{r * 0.13:.0f}" fill="#ece0a8"/>'
                    f'<path d="M{mx - r * 0.38:.0f} {my + r * 0.02:.0f} Q{mx:.0f} {my + r * 0.4:.0f} {mx + r * 0.38:.0f} {my + r * 0.02:.0f}" fill="none" stroke="#b8a060" stroke-width="3.5" stroke-linecap="round"/></g>')
            a_bob(k, mid, -6, 2.4)
    elif wt == "clear":
        pos = {"morning": (0.24, 0.52, 0.12), "day": (0.76, 0.22, 0.1), "sunset": (0.56, 0.66, 0.16)}[t]
        sx, sy, r = w * pos[0], h * pos[1], m * pos[2]
        col = {"morning": ("#fff1b0", "#ffc94a"), "day": ("#fff7b0", "#ffd84a"), "sunset": ("#ffe0a0", "#ff8a3a")}[t]
        gid = k.id("sung")
        k.defs_add(rgo(gid, [(0, col[0], 0.9), (0.45, col[0], 0.35), (1, col[0], 0)]))
        sid = k.id("sun")
        out += (f'<circle id="{sid}" cx="{sx:.0f}" cy="{sy:.0f}" r="{r * 3:.0f}" fill="url(#{gid})"/><circle cx="{sx:.0f}" cy="{sy:.0f}" r="{r:.0f}" fill="{col[1]}"/>'
                f'<circle cx="{sx - r * 0.25:.0f}" cy="{sy - r * 0.25:.0f}" r="{r * 0.55:.0f}" fill="{col[0]}" opacity="0.6"/>')
        a_pulse(k, sid, {"scale": 1.12, "transformOrigin": "50% 50%"}, 1.8)
    # clouds
    nc = {"clear": 2, "rain": 4, "snow": 3}[wt]
    cc = {"clear": ("#ffffff", "#e3f0ff"), "rain": ("#9aa4b4", "#7f8a9c"), "snow": ("#f2f5fa", "#d6dee8")}[wt]
    if t == "sunset" and wt == "clear":
        cc = ("#ffe0c8", "#f0a890")
    if night:
        cc = ("#4a5290", "#353c74") if wt == "clear" else ("#5a6290", "#454c7c")
    for i in range(nc):
        cid = k.id("wcl")
        x = rnd.uniform(-0.1, 0.9) * w if wt != "clear" else (0.15 + 0.5 * i) * w
        y = rnd.uniform(0.08, 0.38) * h
        out += f'<g id="{cid}">{_cloud(x, y, m / 380 * rnd.uniform(0.6, 0.95), *cc)}</g>'
        sp = 7 + 5 * rnd.random()
        k.anim(lambda st, t0, t1, cid=cid, sp=sp: st.tw(f"#{cid}", {"x": sp * (t1 - t0), "duration": t1 - t0, "ease": "none"}, t0))
    # landscape
    snow = wt == "snow"
    hy = h * 0.72
    hc = ("#a6dc78", "#86c85c") if not snow else ("#f4f8ff", "#e2eaf6")
    if view == "town":
        cols = ["#ff9a8a", "#ffd27a", "#9ad0ff", "#c8a8ff", "#a8e0b0", "#ffb8d8"]
        out += f'<path d="M0 {hy:.0f} Q{w * 0.5:.0f} {hy - h * 0.08:.0f} {w} {hy:.0f} L{w} {h} L0 {h}z" fill="{hc[0]}"/>'
        x = -20 + rnd.uniform(0, 30)
        j = 0
        lit = []
        while x < w + 20:
            bw = rnd.uniform(0.16, 0.24) * w
            bh = rnd.uniform(0.1, 0.2) * h
            by = hy + h * 0.06
            c = cols[(j + rnd.randrange(6)) % 6]
            rf = mix(c, "#7a3a4a", 0.35)
            out += (f'<rect x="{x:.0f}" y="{by - bh:.0f}" width="{bw:.0f}" height="{bh + 40:.0f}" fill="{c}"/>'
                    f'<path d="M{x - 6:.0f} {by - bh:.0f} L{x + bw / 2:.0f} {by - bh - bw * 0.42:.0f} L{x + bw + 6:.0f} {by - bh:.0f}z" fill="{"#f4f8ff" if snow else rf}"/>')
            for wx in (x + bw * 0.22, x + bw * 0.6):
                lit.append((wx, by - bh * 0.7, bw * 0.18, bh * 0.3))
            x += bw + rnd.uniform(4, 16)
            j += 1
        out += f'<path d="M0 {hy + h * 0.05:.0f} L{w} {hy + h * 0.05:.0f} L{w} {h} L0 {h}z" fill="{hc[1]}"/>'
        k._wlit = lit
    else:
        out += f'<path d="M0 {hy:.0f} Q{w * 0.3:.0f} {hy - h * 0.12:.0f} {w * 0.62:.0f} {hy - h * 0.02:.0f} Q{w * 0.85:.0f} {hy - h * 0.1:.0f} {w} {hy - h * 0.03:.0f} L{w} {h} L0 {h}z" fill="{hc[0]}"/>'
        # a tree or two
        for (tx, s, kind) in ((w * 0.16, m / 300, "round"), (w * 0.84, m / 340, "pine")):
            tid = k.id("wtr")
            ty = hy + h * 0.02
            if kind == "round":
                cc2 = ("#5fbf4a", "#78d562") if not snow else ("#e8f2ff", "#ffffff")
                body = (f'<rect x="-6" y="-40" width="12" height="44" fill="#8a5a34"/><g id="{tid}"><circle cy="-70" r="40" fill="{cc2[0]}"/>'
                        f'<circle cx="-26" cy="-48" r="26" fill="{cc2[0]}"/><circle cx="24" cy="-50" r="28" fill="{cc2[0]}"/><circle cx="-10" cy="-88" r="24" fill="{cc2[1]}"/></g>')
            else:
                body = (f'<rect x="-5" y="-14" width="10" height="18" fill="#8a5a34"/><g id="{tid}"><path d="M0 -120 L-40 -40 L40 -40z" fill="#3fa058"/><path d="M0 -90 L-50 -10 L50 -10z" fill="#2f8a4a"/>'
                        + ('<path d="M0 -120 L-16 -88 Q0 -96 16 -88z" fill="#fff"/><path d="M-46 -14 Q0 -30 46 -14 L40 -22 Q0 -36 -40 -22z" fill="#fff"/>' if snow else "") + '</g>')
            out += f'<g transform="translate({tx:.0f} {ty:.0f}) scale({s:.2f})">{body}</g>'
            a_sway(k, tid, 2.2 if wt == "rain" else 1.2, "0 -10", 2.2 + rnd.random())
        out += f'<path d="M0 {hy + h * 0.08:.0f} Q{w * 0.5:.0f} {hy + h * 0.02:.0f} {w} {hy + h * 0.09:.0f} L{w} {h} L0 {h}z" fill="{hc[1]}"/>'
        # fence
        fc = "#fff7ec" if not night else "#c8c8e0"
        fy0 = hy + h * 0.1
        out += "".join(f'<rect x="{fx:.0f}" y="{fy0:.0f}" width="{m * 0.03:.0f}" height="{h * 0.12:.0f}" rx="2" fill="{fc}"/>' for fx in [i * m * 0.09 for i in range(int(w / (m * 0.09)) + 1)])
        out += f'<rect x="0" y="{fy0 + h * 0.035:.0f}" width="{w}" height="{h * 0.025:.0f}" fill="{fc}"/>'
        if not snow and not night:
            out += "".join(f'<circle cx="{rnd.uniform(0, w):.0f}" cy="{rnd.uniform(fy0 + h * 0.12, h):.0f}" r="{m * 0.012:.1f}" fill="{c}"/>'
                           for c in ("#ff6f91", "#ffd23a", "#ffffff", "#b38cff", "#ff6f91", "#ffd23a"))
    # time-of-day colour on the outside world
    tint = {"morning": ("#ffc890", 0.16), "sunset": ("#ff7a50", 0.28), "night": ("#1a2266", 0.55)}.get(t)
    if tint:
        out += f'<rect width="{w}" height="{h}" fill="{tint[0]}" opacity="{tint[1]}" style="mix-blend-mode:multiply"/>'
    if view == "town" and night:
        for (wx, wy, ww, wh) in getattr(k, "_wlit", []):
            if rnd.random() < 0.7:
                out += f'<rect x="{wx:.0f}" y="{wy:.0f}" width="{ww:.0f}" height="{wh:.0f}" rx="2" fill="#ffd86a"/>'
    elif view == "town":
        for (wx, wy, ww, wh) in getattr(k, "_wlit", []):
            out += f'<rect x="{wx:.0f}" y="{wy:.0f}" width="{ww:.0f}" height="{wh:.0f}" rx="2" fill="#e8f6ff"/>'
    # a bird now and then
    if not night and wt == "clear":
        bid = k.id("wb")
        by = h * rnd.uniform(0.2, 0.4)
        out += (f'<g id="{bid}" transform="translate(-40 {by:.0f})"><path d="M-12 0 Q-6 -8 0 0 Q6 -8 12 0" fill="none" stroke="#3a3a4a" stroke-width="3" stroke-linecap="round"/></g>')
        def fly(st, t0, t1, bid=bid, by=by, w=w):
            t = t0 + 0.3
            while t < t1:
                st.tw(f"#{bid}", {"x": -40, "y": by}, t, "set")
                st.tw(f"#{bid}", {"x": w + 40, "y": by - 30, "duration": 4.0, "ease": "none"}, t)
                t += 5.5
        k.anim(fly)
    # weather
    if wt == "rain":
        ids = []
        for i in range(int(w / 14)):
            rid = k.id("wr")
            ids.append(rid)
            x, y = rnd.uniform(0, w + 30), rnd.uniform(-h, 0)
            out += f'<path id="{rid}" d="M{x:.0f} {y:.0f} l-5 {m * 0.08:.0f}" stroke="#e0ecff" stroke-width="2.5" stroke-linecap="round" opacity="0.75"/>'

        def fall(st, t0, t1, ids=ids, h=h):
            for i, rid in enumerate(ids):
                d = 0.55 + (i % 5) * 0.07
                st.tw(f"#{rid}", {"y": 2 * h, "x": -30, "duration": d, "repeat": rep(t0, t1, d), "ease": "none"}, t0 - (i % 9) * 0.07)
        k.anim(fall)
    elif wt == "snow":
        ids = []
        for i in range(int(w / 12)):
            sid = k.id("wf")
            ids.append(sid)
            out += f'<circle id="{sid}" cx="{rnd.uniform(0, w):.0f}" cy="{rnd.uniform(-h, h * 0.9):.0f}" r="{rnd.uniform(2.5, 5.5):.1f}" fill="#ffffff"/>'

        def fall(st, t0, t1, ids=ids, h=h):
            for i, sid in enumerate(ids):
                d = 3.2 + (i % 6) * 0.5
                st.tw(f"#{sid}", {"y": h * 1.1, "x": 24 if i % 2 else -24, "duration": d, "repeat": rep(t0, t1, d), "ease": "none"}, t0 - (i % 7) * 0.4)
        k.anim(fall)
    return out


def _glass_fx(k, w, h):
    """on the glass itself: shine, raindrops running down, snow piled in the corners"""
    m = min(w, h)
    out = (f'<path d="M{w * 0.08:.0f} {h:.0f} L{w * 0.38:.0f} 0 L{w * 0.48:.0f} 0 L{w * 0.18:.0f} {h:.0f}z" fill="#ffffff" opacity="0.12"/>'
           f'<path d="M{w * 0.55:.0f} {h:.0f} L{w * 0.82:.0f} 0 L{w * 0.86:.0f} 0 L{w * 0.59:.0f} {h:.0f}z" fill="#ffffff" opacity="0.1"/>')
    rnd = k.rnd
    if k.weather == "rain":
        ids = []
        for i in range(int(w / 26)):
            did = k.id("dr")
            ids.append(did)
            x, y, r = rnd.uniform(10, w - 10), rnd.uniform(0, h * 0.55), rnd.uniform(3.5, 6.5)
            out += (f'<g id="{did}"><path d="M{x:.0f} {y - r * 5:.0f} L{x:.0f} {y:.0f}" stroke="#ffffff" stroke-width="{r * 0.5:.1f}" opacity="0.35" stroke-linecap="round"/>'
                    f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="#e8f2ff" opacity="0.8"/><circle cx="{x - r * 0.3:.1f}" cy="{y - r * 0.3:.1f}" r="{r * 0.3:.1f}" fill="#fff"/></g>')
        out += "".join(f'<circle cx="{rnd.uniform(4, w - 4):.0f}" cy="{rnd.uniform(4, h - 4):.0f}" r="{rnd.uniform(1.5, 3.2):.1f}" fill="#e8f2ff" opacity="0.7"/>' for _ in range(int(w / 9)))

        def run(st, t0, t1, ids=ids, h=h):
            for i, did in enumerate(ids):
                d = 2.2 + (i % 4) * 0.6
                st.tw(f"#{did}", {"y": h * 0.6, "duration": d, "repeat": rep(t0, t1, d), "ease": "power2.in"}, t0 - (i % 5) * 0.5)
        k.anim(run)
    elif k.weather == "snow":
        out += (f'<path d="M0 {h} L0 {h - m * 0.1:.0f} Q{w * 0.12:.0f} {h - m * 0.06:.0f} {w * 0.3:.0f} {h - m * 0.02:.0f} L{w * 0.7:.0f} {h - m * 0.02:.0f} '
                f'Q{w * 0.88:.0f} {h - m * 0.07:.0f} {w} {h - m * 0.12:.0f} L{w} {h}z" fill="#ffffff" opacity="0.95"/>')
    return out


def window(k, cx, top, w, h, shape="rect", frame="#ffffff", curtain=None, view="garden", sill=True, beam=True, panes=True,
           valance=None, sill_items="", layer="mid", tie=True):
    """window at layout cx; shape rect | arch | round. curtain = colour (two drapes on a rod) or None."""
    X = k.X(cx)
    x0 = X - w / 2
    k.win_x = X
    cl = k.id("wclip")
    k.defs_add(grad(cl + "s", sky_stops(k)))
    if shape == "round":
        clip = f'<circle cx="{w / 2}" cy="{h / 2}" r="{w / 2}"/>'
        outer = (f'<circle cx="{w / 2}" cy="{h / 2 + 6}" r="{w / 2 + 26}" fill="#2a1a3a" opacity="0.1"/><circle cx="{w / 2}" cy="{h / 2}" r="{w / 2 + 24}" fill="{frame}"/>'
                 f'<circle cx="{w / 2}" cy="{h / 2}" r="{w / 2 + 8}" fill="{mix(frame, "#000000", 0.12)}"/>')
        bars = (f'<rect x="{w / 2 - 6}" y="0" width="12" height="{h}" fill="{frame}"/><rect x="0" y="{h / 2 - 6}" width="{w}" height="12" fill="{frame}"/>' if panes else "")
        bars += "".join(f'<circle cx="{w / 2 + (w / 2 + 16) * math.cos(a):.0f}" cy="{h / 2 + (w / 2 + 16) * math.sin(a):.0f}" r="5" fill="{mix(frame, "#000000", 0.2)}"/>' for a in [i * math.pi / 4 for i in range(8)])
    elif shape == "arch":
        r = w / 2
        clip = f'<path d="M0 {h} L0 {r} A{r} {r} 0 0 1 {w} {r} L{w} {h}z"/>'
        f_ = 18
        outer = (f'<path d="M{-f_ - 4} {h + f_ + 6} L{-f_ - 4} {r} A{r + f_ + 4} {r + f_ + 4} 0 0 1 {w + f_ + 4} {r} L{w + f_ + 4} {h + f_ + 6}z" fill="#2a1a3a" opacity="0.08"/>'
                 f'<path d="M{-f_} {h + f_} L{-f_} {r} A{r + f_} {r + f_} 0 0 1 {w + f_} {r} L{w + f_} {h + f_}z" fill="{frame}"/>'
                 f'<path d="M-6 {h + 6} L-6 {r} A{r + 6} {r + 6} 0 0 1 {w + 6} {r} L{w + 6} {h + 6}z" fill="{mix(frame, "#000000", 0.12)}"/>')
        bars = ""
        if panes:
            bars = (f'<rect x="{w / 2 - 6}" y="0" width="12" height="{h}" fill="{frame}"/><rect x="0" y="{r - 6}" width="{w}" height="12" fill="{frame}"/>'
                    f'<rect x="0" y="{r + (h - r) / 2 - 5:.0f}" width="{w}" height="10" fill="{frame}"/>'
                    + "".join(f'<path d="M{w / 2} {r} L{w / 2 + r * math.cos(a):.0f} {r - r * math.sin(a):.0f}" stroke="{frame}" stroke-width="10"/>' for a in (math.pi / 4, 3 * math.pi / 4)))
    else:
        clip = f'<rect width="{w}" height="{h}" rx="8"/>'
        outer = (f'<rect x="-22" y="-18" width="{w + 44}" height="{h + 40}" rx="20" fill="#2a1a3a" opacity="0.08"/>'
                 f'<rect x="-20" y="-20" width="{w + 40}" height="{h + 40}" rx="18" fill="{frame}"/>'
                 f'<rect x="-6" y="-6" width="{w + 12}" height="{h + 12}" rx="10" fill="{mix(frame, "#000000", 0.12)}"/>')
        bars = (f'<rect x="{w / 2 - 6}" y="0" width="12" height="{h}" fill="{frame}"/><rect x="0" y="{h * 0.42 - 6:.0f}" width="{w}" height="12" fill="{frame}"/>' if panes else "")
    k.defs_add(f'<clipPath id="{cl}">{clip}</clipPath>')
    inner = f'<rect width="{w}" height="{h}" fill="url(#{cl}s)"/>' + _view(k, w, h, view) + _glass_fx(k, w, h)
    out = f'<g transform="translate({x0:.0f} {top:.0f})">{outer}<g clip-path="url(#{cl})">{inner}</g>{bars}'
    # inner shadow at the top of the glass
    out += f'<g clip-path="url(#{cl})"><rect width="{w}" height="14" fill="#000" opacity="0.10"/><rect width="10" height="{h}" fill="#000" opacity="0.06"/></g>'
    if sill:
        sy = h + (20 if shape != "round" else 26)
        out += (f'<rect x="-40" y="{sy}" width="{w + 80}" height="24" rx="8" fill="{mix(frame, "#ffffff", 0.3)}"/>'
                f'<rect x="-34" y="{sy + 22}" width="{w + 68}" height="10" rx="5" fill="#2a1a3a" opacity="0.12"/>')
        if k.weather == "snow" and shape != "round":
            pass
        out += f'<g transform="translate(0 {sy})">{sill_items}</g>'
    out += '</g>'
    # curtains on a rod
    if curtain:
        cw = max(90, w * 0.3)
        L = h + 120
        ry = top - 46 if shape != "round" else top - 40
        out += _curtains(k, X, ry, w, cw, L, curtain, tie)
    if valance:
        vy = top - 40
        n = int((w + 80) / 60)
        sc = "".join(f'<path d="M{x0 - 40 + i * (w + 80) / n:.0f} {vy + 40} q{(w + 80) / n / 2:.0f} 34 {(w + 80) / n:.0f} 0" fill="{valance}"/>' for i in range(n))
        out += (f'<rect x="{x0 - 40:.0f}" y="{vy - 10}" width="{w + 80}" height="52" fill="{valance}"/>{sc}'
                + "".join(f'<rect x="{x0 - 40 + i * 30:.0f}" y="{vy - 10}" width="12" height="52" fill="#ffffff" opacity="0.35"/>' for i in range(int((w + 80) / 30)))
                + f'<rect x="{x0 - 40:.0f}" y="{vy + 2}" width="{w + 80}" height="10" fill="#ffffff" opacity="0.3"/>')
    k.add(layer, out)
    if beam:
        sunbeam(k, x0, top, w, h, shape)


def _curtains(k, X, ry, w, cw, L, col, tie=True):
    dk = mix(col, "#000000", 0.18)
    lt = mix(col, "#ffffff", 0.3)
    gid = k.id("cg")
    stops = []
    for i in range(9):
        stops.append((i / 8, [col, lt, col, dk][i % 4]))
    k.defs_add(grad(gid, stops, vertical=False))
    out = f'<rect x="{X - w / 2 - cw - 30:.0f}" y="{ry - 6:.0f}" width="{w + 2 * cw + 60:.0f}" height="12" rx="6" fill="#b07a4a"/>'
    out += "".join(f'<circle cx="{X + sgn * (w / 2 + cw + 34):.0f}" cy="{ry:.0f}" r="14" fill="#c98a5a"/>' for sgn in (-1, 1))
    for sgn in (-1, 1):
        gidc = k.id("cu")
        if tie:
            d = (f"M0 0 L{cw} 0 C{cw * 0.9:.0f} {L * 0.3:.0f} {cw * 0.42:.0f} {L * 0.48:.0f} {cw * 0.48:.0f} {L * 0.6:.0f} "
                 f"C{cw * 0.55:.0f} {L * 0.75:.0f} {cw * 0.85:.0f} {L * 0.9:.0f} {cw * 0.9:.0f} {L:.0f} L0 {L:.0f}z")
            band = f'<rect x="{-6}" y="{L * 0.58:.0f}" width="{cw * 0.56:.0f}" height="18" rx="9" fill="{dk}"/>'
        else:
            d = f"M0 0 L{cw} 0 Q{cw * 0.95:.0f} {L * 0.5:.0f} {cw * 1.05:.0f} {L:.0f} L0 {L:.0f}z"
            band = ""
        body = f'<path d="{d}" fill="url(#{gid})"/>{band}<rect x="0" y="0" width="{cw}" height="14" fill="{dk}" opacity="0.5"/>'
        ox = X + sgn * (w / 2 + cw + 10)
        out += f'<g transform="translate({ox:.0f} {ry:.0f}) scale({-sgn} 1)"><g id="{gidc}">{body}</g></g>'
        a_sway(k, gidc, 1.2 if k.weather != "rain" else 0.8, f"{cw / 2:.0f} 0", 2.6 + 0.4 * (sgn > 0), phase=0.3 * (sgn > 0))
    return out


def sunbeam(k, x0, top, w, h, shape="rect"):
    """light through the window: a soft shaft and a bright patch on the floor (by day), dust in the air"""
    if k.night or k.weather in ("rain", "snow"):       # no sun patches on a grey day
        return
    fy = getattr(k, "fy", FY)
    clear = k.weather == "clear"
    a = 0.22 if clear else 0.08
    col = {"morning": "#ffe2a8", "day": "#fffbe6", "sunset": "#ffb27a"}[k.time]
    cx = x0 + w / 2
    sh = (960 - cx) * 0.25 + {"morning": 160, "day": 40, "sunset": -200}[k.time] * (-1 if k.mirror else 1)
    pt, pb = fy + 40, fy + 40 + min(230, h * 0.62)
    q = [(x0 + sh * 0.5 + w * 0.08, pt), (x0 + w + sh * 0.5 - w * 0.08, pt), (x0 + w + sh + w * 0.12, pb), (x0 + sh - w * 0.12, pb)]
    bid = k.id("bm")
    k.defs_add(lgo(bid, [(0, col, a * 0.9), (1, col, a * 0.15)]))
    st = top + (min(w / 2, h * 0.8) if shape == "arch" else h * 0.45 if shape == "round" else 10)   # shaft starts where the glass is full width
    d = f"M{x0 + 10:.0f} {st:.0f} L{x0 + w - 10:.0f} {st:.0f} L{q[2][0]:.0f} {q[2][1]:.0f} L{q[3][0]:.0f} {q[3][1]:.0f}z"
    out = f'<path d="{d}" fill="url(#{bid})" opacity="0.55"/>'
    # the patch, split into four panes
    def lerp(p1, p2, f):
        return (p1[0] + (p2[0] - p1[0]) * f, p1[1] + (p2[1] - p1[1]) * f)
    for (u0, u1) in ((0, 0.47), (0.53, 1)):
        for (v0, v1) in ((0, 0.4), (0.46, 1)):
            pts = []
            for (u, v) in ((u0, v0), (u1, v0), (u1, v1), (u0, v1)):
                top_ = lerp(q[0], q[1], u)
                bot_ = lerp(q[3], q[2], u)
                pts.append(lerp(top_, bot_, v))
            out += '<path d="M' + " L".join(f"{p[0]:.0f} {p[1]:.0f}" for p in pts) + f'z" fill="{col}" opacity="{a * 1.3:.2f}"/>'
    if clear:
        ids = []
        for i in range(9):
            mid = k.id("dm")
            ids.append(mid)
            f = k.rnd.uniform(0.15, 0.85)
            yy = top + h * 0.5 + (pt - top - h * 0.5) * f
            xx = x0 + w * k.rnd.uniform(0.15, 0.85) + sh * f * 0.7
            out += f'<circle id="{mid}" cx="{xx:.0f}" cy="{yy:.0f}" r="{k.rnd.uniform(2, 4):.1f}" fill="#ffffff" opacity="0.7"/>'

        def drift(st, t0, t1, ids=ids):
            for i, mid in enumerate(ids):
                d = 2.4 + (i % 4) * 0.5
                st.tw(f"#{mid}", {"y": -40 if i % 2 else 30, "x": 24 if i % 3 else -20, "opacity": 0.2, "duration": d, "yoyo": True, "repeat": rep(t0, t1, d), "ease": "sine.inOut"}, t0 - i * 0.3)
        k.anim(drift)
    k.add("lights", f'<g filter="url(#{k.p}glow)">{out}</g>')      # soft light, not see-through boxes


# ============================================================================================ lamps (glow at night)
def glow(k, x, y, r, col="#ffd98a", a=0.5, gid_anim=True):
    """radial glow in the lights layer (night only); x already mirrored"""
    gid = k.id("gl")
    k.defs_add(rgo(gid, [(0, col, a), (0.35, col, a * 0.5), (1, col, 0)]))
    eid = k.id("glw")
    k.add("lights", f'<circle id="{eid}" cx="{x:.0f}" cy="{y:.0f}" r="{r:.0f}" fill="url(#{gid})"/>')
    if gid_anim:
        a_pulse(k, eid, {"opacity": 0.75}, 1.3 + k.rnd.random(), phase=k.rnd.random())
    return eid


def pendant(k, x, cord, col="#ff8a6a", s=1.0, layer="mid", cone=True):
    """ceiling lamp hanging on a cord, sways a little; at night it glows and throws a cone of light"""
    X = k.X(x)
    gid, lid = k.id("pd"), k.id("pdl")
    body = (f'<rect x="-2.5" y="0" width="5" height="{cord}" fill="#5a4a5a"/><rect x="-10" y="{cord - 8}" width="20" height="16" rx="4" fill="#5a4a5a"/>'
            f'<path d="M{-60 * s:.0f} {cord + 64 * s:.0f} Q{-56 * s:.0f} {cord:.0f} 0 {cord + 2:.0f} Q{56 * s:.0f} {cord:.0f} {60 * s:.0f} {cord + 64 * s:.0f}z" fill="{col}"/>'
            f'<path d="M{-40 * s:.0f} {cord + 22 * s:.0f} Q{-30 * s:.0f} {cord + 8:.0f} 0 {cord + 8:.0f}" stroke="#ffffff" stroke-width="6" fill="none" opacity="0.4" stroke-linecap="round"/>'
            f'<ellipse cx="0" cy="{cord + 64 * s:.0f}" rx="{60 * s:.0f}" ry="{9 * s:.0f}" fill="{mix(col, "#000000", 0.25)}"/>'
            f'<circle cx="0" cy="{cord + 68 * s:.0f}" r="{14 * s:.0f}" fill="{"#fff3b0" if k.night else "#f4efe6"}"/>')
    k.add(layer, f'<g transform="translate({X:.0f} 0)"><g id="{gid}">{body}</g></g>')
    sel = gid
    if k.night:
        cid = k.id("cone")
        k.defs_add(lgo(cid, [(0, "#ffe8a0", 0.42), (1, "#ffe8a0", 0)]))
        g2 = k.id("rg")
        k.defs_add(rgo(g2, [(0, "#fff4c0", 0.95), (0.25, "#ffe08a", 0.45), (1, "#ffd070", 0)]))
        k.add("lights", f'<g transform="translate({X:.0f} 0)"><g id="{lid}">'
                        + (f'<path d="M{-56 * s:.0f} {cord + 64 * s:.0f} L{-260 * s:.0f} {cord + 520 * s:.0f} L{260 * s:.0f} {cord + 520 * s:.0f} L{56 * s:.0f} {cord + 64 * s:.0f}z" fill="url(#{cid})"/>' if cone else "")
                        + f'<circle cx="0" cy="{cord + 66 * s:.0f}" r="{170 * s:.0f}" fill="url(#{g2})"/><circle cx="0" cy="{cord + 68 * s:.0f}" r="{14 * s:.0f}" fill="#fff8d0"/></g></g>')
        sel = f"{gid}, #{lid}"
    a_sway(k, sel, 1.6, "0 0", 2.8 + k.rnd.random())


def floor_lamp(k, x, y, col="#ffd27a", s=1.0, arc=False):
    """standing lamp, base at (x, y); returns svg; adds glow at night"""
    X = k.X(x)
    if arc:
        sgn = -1 if k.mirror else 1
        body = (f'<ellipse cx="0" cy="0" rx="46" ry="12" fill="#4a3a4a"/><path d="M0 0 L0 -300 Q0 -470 {sgn * 200} -470" fill="none" stroke="#4a3a4a" stroke-width="10" stroke-linecap="round"/>'
                f'<g transform="translate({sgn * 210} -470)"><path d="M-54 60 Q-50 -6 0 -6 Q50 -6 54 60z" fill="{col}"/><ellipse cx="0" cy="60" rx="54" ry="8" fill="{mix(col, "#000000", 0.25)}"/>'
                f'<circle cx="0" cy="64" r="12" fill="{"#fff3b0" if k.night else "#f4efe6"}"/></g>')
        lx, ly = X + sgn * 210 * s, y - 400 * s
    else:
        body = (f'<ellipse cx="0" cy="0" rx="40" ry="10" fill="#4a3a4a"/><rect x="-5" y="-330" width="10" height="330" fill="#6a5a6a"/>'
                f'<path d="M-70 -320 L70 -320 L48 -430 L-48 -430z" fill="{col}"/><path d="M-70 -320 L70 -320 L66 -306 L-66 -306z" fill="{mix(col, "#000000", 0.18)}"/>'
                f'<path d="M-30 -420 L-46 -330" stroke="#fff" stroke-width="7" opacity="0.35" stroke-linecap="round"/>')
        lx, ly = X, y - 370 * s
    if k.night:
        k.add("lights", f'<g transform="translate({X:.0f} {y:.0f}) scale({s})">' + (
            f'<path d="M-70 -320 L70 -320 L48 -430 L-48 -430z" fill="#fff0b0" opacity="0.75"/>' if not arc else "") + '</g>')
        glow(k, lx, ly, 300 * s, a=0.55)
    return f'<g transform="translate({X:.0f} {y:.0f}) scale({s})">{shadow(50, 0)}{body}</g>'


def table_lamp(k, x, y, col="#ffb3c8", s=1.0):
    """small lamp standing on furniture at (x, y)"""
    X = k.X(x)
    body = (f'<ellipse cx="0" cy="-30" rx="28" ry="30" fill="{mix(col, "#ffffff", 0.4)}"/><rect x="-4" y="-80" width="8" height="30" fill="#8a7a8a"/>'
            f'<path d="M-46 -76 L46 -76 L32 -140 L-32 -140z" fill="{col}"/><path d="M-20 -134 L-30 -84" stroke="#fff" stroke-width="6" opacity="0.4" stroke-linecap="round"/>')
    if k.night:
        k.add("lights", f'<g transform="translate({X:.0f} {y:.0f}) scale({s})"><path d="M-46 -76 L46 -76 L32 -140 L-32 -140z" fill="#fff0b0" opacity="0.8"/></g>')
        glow(k, X, y - 110 * s, 240 * s, a=0.55)
    return f'<g transform="translate({X:.0f} {y:.0f}) scale({s})">{body}</g>'


# ============================================================================================ wall things
def wall_clock(k, x, y, r=60, rim="#ff8a5a", face="#fffdf5", pend=False, cuckoo=False, layer="mid"):
    X = k.X(x)
    sid, mid_, pid = k.id("cs"), k.id("cm"), k.id("cp")
    dots = "".join(f'<circle cx="{r * 0.74 * math.cos(a):.1f}" cy="{r * 0.74 * math.sin(a):.1f}" r="{r * (0.07 if i % 3 == 0 else 0.04):.1f}" fill="#5a4a6a"/>'
                   for i, a in enumerate([j * math.pi / 6 for j in range(12)]))
    out = f'<g transform="translate({X:.0f} {y:.0f})">'
    if pend:
        out += (f'<g id="{pid}"><rect x="-3" y="0" width="6" height="{r * 2.4:.0f}" fill="#b07a4a"/><circle cx="0" cy="{r * 2.4:.0f}" r="{r * 0.28:.0f}" fill="#ffc94a"/>'
                f'<circle cx="{-r * 0.08:.0f}" cy="{r * 2.34:.0f}" r="{r * 0.1:.0f}" fill="#fff" opacity="0.6"/></g>')
        a_sway(k, pid, 14, "0 0", 1.0)
    out += (f'<circle cx="3" cy="6" r="{r + 10}" fill="#2a1a3a" opacity="0.1"/><circle r="{r + 10}" fill="{rim}"/><circle r="{r}" fill="{face}"/>'
            f'<circle cx="{-r * 0.25:.0f}" cy="{-r * 0.3:.0f}" r="{r * 0.5:.0f}" fill="#ffffff" opacity="0.5"/>{dots}'
            f'<rect x="-4" y="{-r * 0.5:.0f}" width="8" height="{r * 0.5:.0f}" rx="4" fill="#5a4a6a" transform="rotate({k.rnd.uniform(0, 360):.0f})"/>'
            f'<g id="{mid_}"><rect x="-3" y="{-r * 0.7:.0f}" width="6" height="{r * 0.7:.0f}" rx="3" fill="#5a4a6a"/></g>'
            f'<g id="{sid}"><rect x="-1.5" y="{-r * 0.8:.0f}" width="3" height="{r * 0.95:.0f}" fill="#ff4a5a"/></g><circle r="{r * 0.09:.1f}" fill="#ff4a5a"/></g>')
    a_tick(k, sid, k.rnd.randrange(60) * 6)
    a_spin(k, mid_, "0 0", 0.6, start=k.rnd.uniform(0, 360))
    k.add(layer, out)


def art_svg(art, w, h):
    """little pictures for frames, pin boards and easels; centred on 0,0"""
    a = ""
    if art == "sun":
        a = (f'<rect x="{-w / 2}" y="{-h / 2}" width="{w}" height="{h}" fill="#bfe6ff"/><circle cx="{-w * 0.18:.0f}" cy="{-h * 0.12:.0f}" r="{h * 0.17:.0f}" fill="#ffd23a"/>'
             f'<path d="M{-w / 2} {h / 2} L{-w * 0.1:.0f} {-h * 0.02:.0f} L{w * 0.12:.0f} {h * 0.22:.0f} L{w * 0.28:.0f} {h * 0.06:.0f} L{w / 2} {h / 2}z" fill="#5fbf4a"/>')
    elif art == "house":
        a = (f'<rect x="{-w / 2}" y="{-h / 2}" width="{w}" height="{h}" fill="#fff8e8"/><rect x="{-w * 0.2:.0f}" y="{-h * 0.02:.0f}" width="{w * 0.4:.0f}" height="{h * 0.34:.0f}" fill="#ff8a8a"/>'
             f'<path d="M{-w * 0.28:.0f} {0} L0 {-h * 0.3:.0f} L{w * 0.28:.0f} 0z" fill="#3aa8ff"/><rect x="{-w * 0.06:.0f}" y="{h * 0.12:.0f}" width="{w * 0.12:.0f}" height="{h * 0.2:.0f}" fill="#ffd23a"/>'
             f'<circle cx="{w * 0.3:.0f}" cy="{-h * 0.3:.0f}" r="{h * 0.1:.0f}" fill="#ffd23a"/><rect x="{-w / 2}" y="{h * 0.32:.0f}" width="{w}" height="{h * 0.18:.0f}" fill="#7ad85a"/>')
    elif art == "flower":
        a = (f'<rect x="{-w / 2}" y="{-h / 2}" width="{w}" height="{h}" fill="#ffe8f2"/><path d="M0 {h * 0.4:.0f} L0 0" stroke="#4cae4a" stroke-width="5"/>'
             + "".join(f'<circle cx="{h * 0.13 * math.cos(t_):.1f}" cy="{-h * 0.08 + h * 0.13 * math.sin(t_):.1f}" r="{h * 0.1:.1f}" fill="#ff6f9a"/>' for t_ in [i * 1.2566 for i in range(5)])
             + f'<circle cx="0" cy="{-h * 0.08:.0f}" r="{h * 0.08:.1f}" fill="#ffd23a"/>')
    elif art == "boat":
        a = (f'<rect x="{-w / 2}" y="{-h / 2}" width="{w}" height="{h}" fill="#c8ecff"/><rect x="{-w / 2}" y="{h * 0.15:.0f}" width="{w}" height="{h * 0.35:.0f}" fill="#3aa8ff"/>'
             f'<path d="M{-w * 0.25:.0f} {h * 0.12:.0f} L{w * 0.25:.0f} {h * 0.12:.0f} L{w * 0.16:.0f} {h * 0.26:.0f} L{-w * 0.16:.0f} {h * 0.26:.0f}z" fill="#ff5a5f"/>'
             f'<path d="M0 {h * 0.1:.0f} L0 {-h * 0.3:.0f} L{w * 0.2:.0f} {h * 0.06:.0f}z" fill="#fff"/>')
    elif art == "mountain":
        a = (f'<rect x="{-w / 2}" y="{-h / 2}" width="{w}" height="{h}" fill="#ffe2c8"/><path d="M{-w / 2} {h / 2} L{-w * 0.15:.0f} {-h * 0.2:.0f} L{w * 0.1:.0f} {h * 0.1:.0f} L{w * 0.25:.0f} {-h * 0.05:.0f} L{w / 2} {h / 2}z" fill="#8a7ad8"/>'
             f'<path d="M{-w * 0.15:.0f} {-h * 0.2:.0f} L{-w * 0.24:.0f} {-h * 0.02:.0f} L{-w * 0.06:.0f} {-h * 0.02:.0f}z" fill="#fff"/><circle cx="{w * 0.25:.0f}" cy="{-h * 0.25:.0f}" r="{h * 0.1:.0f}" fill="#ff9a5a"/>')
    elif art == "family":   # child's drawing of the family
        a = f'<rect x="{-w / 2}" y="{-h / 2}" width="{w}" height="{h}" fill="#fffef6"/>'
        for i, (fx, fh, c) in enumerate(((-0.3, 0.5, "#3aa8ff"), (-0.1, 0.46, "#ff6f9a"), (0.1, 0.3, "#4cc85a"), (0.28, 0.26, "#ffb02a"))):
            px, top_ = w * fx, h * 0.38 - h * fh
            a += (f'<circle cx="{px:.0f}" cy="{top_:.0f}" r="{h * 0.07:.0f}" fill="none" stroke="#5a4a6a" stroke-width="3"/>'
                  f'<path d="M{px:.0f} {top_ + h * 0.07:.0f} L{px:.0f} {h * 0.22:.0f} M{px - h * 0.08:.0f} {top_ + h * 0.15:.0f} L{px + h * 0.08:.0f} {top_ + h * 0.15:.0f} '
                  f'M{px:.0f} {h * 0.22:.0f} L{px - h * 0.06:.0f} {h * 0.36:.0f} M{px:.0f} {h * 0.22:.0f} L{px + h * 0.06:.0f} {h * 0.36:.0f}" stroke="{c}" stroke-width="4" stroke-linecap="round" fill="none"/>')
        a += f'<circle cx="{w * 0.36:.0f}" cy="{-h * 0.34:.0f}" r="{h * 0.08:.0f}" fill="#ffd23a"/>'
    elif art == "fish":
        a = (f'<rect x="{-w / 2}" y="{-h / 2}" width="{w}" height="{h}" fill="#bfe8ff"/><ellipse cx="0" cy="0" rx="{w * 0.24:.0f}" ry="{h * 0.16:.0f}" fill="#ff9a3a"/>'
             f'<path d="M{w * 0.2:.0f} 0 L{w * 0.38:.0f} {-h * 0.14:.0f} L{w * 0.38:.0f} {h * 0.14:.0f}z" fill="#ff9a3a"/><circle cx="{-w * 0.12:.0f}" cy="{-h * 0.03:.0f}" r="{h * 0.03:.0f}" fill="#2a2a3a"/>')
    elif art == "rainbow":
        a = f'<rect x="{-w / 2}" y="{-h / 2}" width="{w}" height="{h}" fill="#f2fbff"/>'
        a += "".join(f'<path d="M{-w * 0.38 + i * 7:.0f} {h * 0.3:.0f} A{w * 0.38 - i * 7:.0f} {w * 0.38 - i * 7:.0f} 0 0 1 {w * 0.38 - i * 7:.0f} {h * 0.3:.0f}" fill="none" stroke="{c}" stroke-width="7"/>'
                     for i, c in enumerate(RAINBOW[:6]))
    return a


def frame_pic(k, x, y, w, h, art="sun", fcol="#ffbf3a", tilt=0, layer="mid"):
    X = k.X(x)
    a = art_svg(art, w, h)
    pin = f'<path d="M{-w * 0.3:.0f} {-h / 2 - 8:.0f} L0 {-h / 2 - 40:.0f} L{w * 0.3:.0f} {-h / 2 - 8:.0f}" fill="none" stroke="#8a7a6a" stroke-width="3"/><circle cx="0" cy="{-h / 2 - 40:.0f}" r="5" fill="#8a7a6a"/>'
    out = (f'<g transform="translate({X:.0f} {y:.0f}) rotate({tilt})">{pin}<rect x="{-w / 2 - 12 + 4}" y="{-h / 2 - 12 + 8}" width="{w + 24}" height="{h + 24}" rx="8" fill="#2a1a3a" opacity="0.1"/>'
           f'<rect x="{-w / 2 - 12}" y="{-h / 2 - 12}" width="{w + 24}" height="{h + 24}" rx="8" fill="{fcol}"/>{a}'
           f'<rect x="{-w / 2 - 12}" y="{-h / 2 - 12}" width="{w + 24}" height="8" rx="4" fill="#ffffff" opacity="0.3"/></g>')
    k.add(layer, out)


def books(rnd, x0, y, width, hmin=50, hmax=84, cols=None):
    """row of books standing on a shelf top y, starting at local x0"""
    cols = cols or ["#ff6f6f", "#3aa8ff", "#ffc23a", "#4cc85a", "#a26bff", "#ff9a3a", "#ff7ac6", "#40c8c0"]
    out, x = "", x0
    while x < x0 + width - 14:
        bw = rnd.uniform(14, 24)
        bh = rnd.uniform(hmin, hmax)
        c = rnd.choice(cols)
        if rnd.random() < 0.1 and x + bh < x0 + width:   # a book lying flat
            out += f'<rect x="{x:.0f}" y="{y - bw:.0f}" width="{bh:.0f}" height="{bw:.0f}" rx="3" fill="{c}"/><rect x="{x + 6:.0f}" y="{y - bw / 2 - 2:.0f}" width="{bh - 12:.0f}" height="4" fill="#fff" opacity="0.5"/>'
            x += bh + 4
            continue
        out += (f'<rect x="{x:.0f}" y="{y - bh:.0f}" width="{bw:.0f}" height="{bh:.0f}" rx="3" fill="{c}"/>'
                f'<rect x="{x:.0f}" y="{y - bh * 0.8:.0f}" width="{bw:.0f}" height="5" fill="#fff" opacity="0.45"/><rect x="{x:.0f}" y="{y - bh * 0.3:.0f}" width="{bw:.0f}" height="5" fill="#fff" opacity="0.45"/>'
                f'<rect x="{x + bw - 4:.0f}" y="{y - bh:.0f}" width="4" height="{bh:.0f}" fill="#000" opacity="0.1"/>')
        x += bw + 1.5
    return out


def plant(k, kind="leafy", s=1.0, pot="#ff8a5a"):
    """pot plant, local origin at the pot's bottom centre; leaves sway"""
    lid = k.id("pl")
    potg = (f'<path d="M-34 -60 L34 -60 L26 0 L-26 0z" fill="{pot}"/><rect x="-38" y="-68" width="76" height="16" rx="6" fill="{mix(pot, "#ffffff", 0.2)}"/>'
            f'<path d="M14 -56 L20 -4" stroke="#000" opacity="0.08" stroke-width="10"/>')
    if kind == "leafy":
        leaves = "".join(f'<path d="M0 -64 Q{dx * 0.4:.0f} {-64 + dy * 0.6:.0f} {dx:.0f} {-64 + dy:.0f} Q{dx * 0.8:.0f} {-64 + dy * 0.3:.0f} 0 -64z" fill="{c}"/>'
                         for dx, dy, c in ((-70, -90, "#3fae4a"), (60, -110, "#4cc85a"), (-20, -150, "#5ad86a"), (30, -70, "#3fae4a"), (-50, -50, "#4cc85a"), (80, -50, "#5ad86a")))
    elif kind == "cactus":
        leaves = ('<rect x="-16" y="-170" width="32" height="110" rx="16" fill="#4cbf6a"/><path d="M-16 -110 L-36 -110 Q-46 -110 -46 -120 L-46 -140" fill="none" stroke="#4cbf6a" stroke-width="18" stroke-linecap="round"/>'
                  '<path d="M16 -90 L34 -90 Q42 -90 42 -100 L42 -128" fill="none" stroke="#4cbf6a" stroke-width="18" stroke-linecap="round"/><circle cx="0" cy="-174" r="10" fill="#ff7ac6"/>')
    elif kind == "flower":
        leaves = ('<path d="M0 -64 L0 -150 M0 -100 L-30 -140 M0 -90 L30 -130" stroke="#3fae4a" stroke-width="6" fill="none"/>'
                  + "".join(f'<g transform="translate({fx} {fy_})">' + "".join(f'<circle cx="{10 * math.cos(a):.1f}" cy="{10 * math.sin(a):.1f}" r="9" fill="{c}"/>' for a in (0, 1.26, 2.51, 3.77, 5.03))
                            + '<circle r="7" fill="#ffd23a"/></g>' for fx, fy_, c in ((0, -156, "#ff6f9a"), (-32, -142, "#ffb02a"), (32, -132, "#a26bff"))))
    else:   # trailing ivy
        leaves = "".join(f'<path d="M{sx} -64 Q{sx * 2} {-20 + j * 10} {sx * 1.6} {40 + j * 30}" stroke="#3fae4a" stroke-width="4" fill="none"/>'
                         + "".join(f'<ellipse cx="{sx * (1.3 + 0.2 * i)}" cy="{-30 + i * 28 + j * 10}" rx="10" ry="7" fill="#4cc85a"/>' for i in range(3 + j))
                         for j, sx in enumerate((-24, 26, -10)))
        leaves += '<ellipse cx="0" cy="-70" rx="40" ry="20" fill="#3fae4a"/>'
    a_sway(k, lid, 2.5, "0 -64", 2.4 + k.rnd.random())
    return f'<g transform="scale({s})">{shadow(36, 0)}<g id="{lid}">{leaves}</g>{potg}</g>'


def bunting(k, x0, x1, y, sag=60, cols=RAINBOW, size=1.0, layer="mid"):
    """flags on a string between layout x0 and x1 (sways)"""
    a, b = k.X(x0), k.X(x1)
    a, b = min(a, b), max(a, b)
    bid = k.id("bn")
    out = f'<path d="M{a:.0f} {y} Q{(a + b) / 2:.0f} {y + sag * 2} {b:.0f} {y}" fill="none" stroke="#b08a6a" stroke-width="4"/>'
    n = int((b - a) / (64 * size))
    for i in range(1, n):
        t = i / n
        x = a + (b - a) * t
        yy = y + sag * 2 * 2 * t * (1 - t)
        c = cols[i % len(cols)]
        out += f'<path d="M{x - 24 * size:.0f} {yy - 2:.0f} L{x + 24 * size:.0f} {yy - 2:.0f} L{x:.0f} {yy + 48 * size:.0f}z" fill="{c}"/>'
    k.add(layer, f'<g id="{bid}">{out}</g>')
    a_bob(k, bid, 5, 1.6)


def wall_shelf(k, x, y, w, items="", col="#c98a5a", layer="mid"):
    """shelf on brackets, local x from -w/2..w/2, items drawn with their base at y=0"""
    X = k.X(x)
    out = (f'<g transform="translate({X:.0f} {y})">{items}<rect x="{-w / 2}" y="0" width="{w}" height="18" rx="5" fill="{col}"/>'
           f'<rect x="{-w / 2}" y="14" width="{w}" height="6" fill="#000" opacity="0.08"/>'
           f'<path d="M{-w / 2 + 30} 18 l0 30 l24 -30z M{w / 2 - 30} 18 l0 30 l-24 -30z" fill="{mix(col, "#000000", 0.2)}"/></g>')
    k.add(layer, out)


def fishtank(k, w=230, h=150, fish=3):
    """glass tank, local origin at bottom centre; fish swim back and forth, bubbles rise"""
    out = (f'<rect x="{-w / 2}" y="{-h}" width="{w}" height="{h}" rx="10" fill="#7fd4ff" opacity="0.85"/>'
           f'<rect x="{-w / 2}" y="{-h}" width="{w}" height="16" rx="6" fill="#bfeaff"/>'
           f'<path d="M{-w / 2} -10 Q{-w / 4:.0f} -30 0 -14 Q{w / 4:.0f} -28 {w / 2} -12 L{w / 2} 0 L{-w / 2} 0z" fill="#ffe0a0"/>'
           + "".join(f'<path d="M{wx} -12 Q{wx - 10} {-h * 0.4:.0f} {wx + 4} {-h * 0.7:.0f}" stroke="#3fae4a" stroke-width="7" fill="none" stroke-linecap="round"/>' for wx in (-w * 0.35, -w * 0.28, w * 0.3))
           + f'<circle cx="{w * 0.1:.0f}" cy="-18" r="10" fill="#c8a8ff"/><circle cx="{w * 0.18:.0f}" cy="-14" r="7" fill="#ff9ac0"/>')
    fcols = ["#ff8a2a", "#ffd23a", "#ff5a8a", "#5ad0ff"]
    for i in range(fish):
        fid, fl = k.id("fs"), k.id("ff")
        fy_ = -h * (0.3 + 0.18 * i)
        fx = -w * 0.25 + i * w * 0.2
        c = fcols[i % 4]
        out += (f'<g transform="translate({fx:.0f} {fy_:.0f})"><g id="{fid}"><g id="{fl}"><ellipse rx="17" ry="11" fill="{c}"/><path d="M-14 0 L-30 -11 L-30 11z" fill="{c}"/>'
                f'<circle cx="8" cy="-3" r="3" fill="#2a2a3a"/><path d="M-2 -10 Q4 -18 8 -9" fill="{c}"/></g></g></g>')
        dist = w * 0.45
        d = 2.6 + i * 0.7

        def swim(st, t0, t1, fid=fid, fl=fl, dist=dist, d=d, i=i):
            t, j = t0 - i * 0.8, 0
            while t < t1:
                st.tw(f"#{fl}", {"scaleX": 1 if j % 2 == 0 else -1, "transformOrigin": "50% 50%"}, max(t0, t), "set")
                st.tw(f"#{fid}", {"x": dist if j % 2 == 0 else 0, "y": -8 if j % 2 == 0 else 6, "duration": d, "ease": "sine.inOut"}, max(t0, t))
                t += d
                j += 1
        k.anim(swim)
    bids = []
    for i in range(5):
        bid = k.id("bb")
        bids.append(bid)
        out += f'<circle id="{bid}" cx="{w * 0.3 + (i % 2) * 8:.0f}" cy="-20" r="{3 + i % 3}" fill="none" stroke="#ffffff" stroke-width="2"/>'

    def bub(st, t0, t1, bids=bids, h=h):
        for i, bid in enumerate(bids):
            st.tw(f"#{bid}", {"y": -h + 34, "opacity": 0, "duration": 1.6, "repeat": rep(t0, t1, 1.6), "ease": "none"}, t0 - i * 0.32)
    k.anim(bub)
    out += (f'<rect x="{-w / 2 + 10}" y="{-h + 20}" width="14" height="{h - 40}" rx="7" fill="#ffffff" opacity="0.35"/>'
            f'<rect x="{-w / 2 - 6}" y="{-h - 6}" width="{w + 12}" height="12" rx="6" fill="#4a4a6a"/><rect x="{-w / 2 - 6}" y="-6" width="{w + 12}" height="12" rx="6" fill="#4a4a6a"/>')
    return out


def cat(k, kind="sit", col="#ffa94a", stripe="#e0802a"):
    """a cat; local origin on the ground under it. sit: tail swishes; sleep: breathes and tail flicks"""
    tid, bid = k.id("ct"), k.id("cb")
    if kind == "sleep":
        out = (f'{shadow(70, 0)}<g id="{tid}"><path d="M60 -10 Q110 -10 100 -40" fill="none" stroke="{col}" stroke-width="16" stroke-linecap="round"/></g>'
               f'<g id="{bid}"><ellipse cx="0" cy="-34" rx="72" ry="36" fill="{col}"/>'
               + "".join(f'<path d="M{sx} -66 q8 18 0 34" stroke="{stripe}" stroke-width="7" fill="none" stroke-linecap="round"/>' for sx in (-14, 8, 30))
               + f'<circle cx="-56" cy="-40" r="30" fill="{col}"/><path d="M-80 -60 L-76 -84 L-60 -66z M-48 -66 L-38 -86 L-30 -62z" fill="{col}"/>'
               f'<path d="M-70 -42 q6 5 12 0 M-50 -42 q6 5 12 0" stroke="#5a3a2a" stroke-width="3" fill="none" stroke-linecap="round"/>'
               f'<ellipse cx="-74" cy="-30" rx="7" ry="4" fill="#ff9aa0" opacity="0.7"/></g>')
        a_pulse(k, bid, {"scaleY": 1.06, "transformOrigin": "50% 100%"}, 1.4)
        a_sway(k, tid, 12, "60 -10", 1.8)
    else:
        out = (f'{shadow(46, 0)}<g id="{tid}"><path d="M30 -8 Q80 -10 74 -60 Q70 -90 86 -100" fill="none" stroke="{col}" stroke-width="13" stroke-linecap="round"/></g>'
               f'<path d="M-36 0 Q-44 -70 -10 -90 Q24 -96 36 -60 Q44 -20 36 0z" fill="{col}"/>'
               + "".join(f'<path d="M{sx} -70 q8 14 0 28" stroke="{stripe}" stroke-width="6" fill="none" stroke-linecap="round"/>' for sx in (-6, 12))
               + f'<g id="{bid}"><circle cx="0" cy="-112" r="34" fill="{col}"/><path d="M-30 -126 L-28 -160 L-6 -140z M30 -126 L28 -160 L6 -140z" fill="{col}"/>'
               f'<path d="M-24 -130 L-24 -150 L-12 -138z M24 -130 L24 -150 L12 -138z" fill="#ff9aa0"/>'
               f'<ellipse cx="-12" cy="-114" rx="5" ry="7" fill="#2a2a3a"/><ellipse cx="12" cy="-114" rx="5" ry="7" fill="#2a2a3a"/>'
               f'<path d="M-4 -102 L4 -102 L0 -97z" fill="#ff7a8a"/><path d="M0 -97 q-6 6 -12 2 M0 -97 q6 6 12 2" stroke="#5a3a2a" stroke-width="2.5" fill="none"/>'
               f'<path d="M-18 -100 L-42 -104 M-18 -96 L-40 -92 M18 -100 L42 -104 M18 -96 L40 -92" stroke="#fff" stroke-width="2" opacity="0.8"/></g>'
               f'<ellipse cx="-14" cy="-4" rx="12" ry="7" fill="{mix(col, "#ffffff", 0.3)}"/><ellipse cx="14" cy="-4" rx="12" ry="7" fill="{mix(col, "#ffffff", 0.3)}"/>')
        a_sway(k, tid, 10, "30 -8", 1.2)
        a_sway(k, bid, 4, "0 -80", 2.6)
    return out


def counter_unit(k, w, h, col="#8fd8c8", top="#f4ede4", doors=2, drawers=True):
    """base cabinet + worktop, local origin bottom-left, spans x 0..w, height h"""
    dk = mix(col, "#000000", 0.12)
    out = (f'<rect x="0" y="{-h}" width="{w}" height="{h}" fill="{col}"/><rect x="0" y="-16" width="{w}" height="16" fill="{dk}"/>'
           f'<rect x="-10" y="{-h - 24}" width="{w + 20}" height="26" rx="6" fill="{top}"/><rect x="-10" y="{-h - 24}" width="{w + 20}" height="6" rx="3" fill="#ffffff" opacity="0.6"/>'
           f'<rect x="0" y="{-h + 2}" width="{w}" height="10" fill="#000" opacity="0.08"/>')
    dw = w / doors
    for i in range(doors):
        x = i * dw
        if drawers:
            out += f'<rect x="{x + 12:.0f}" y="{-h + 22}" width="{dw - 24:.0f}" height="{h * 0.2:.0f}" rx="8" fill="{mix(col, "#ffffff", 0.15)}"/><rect x="{x + dw / 2 - 22:.0f}" y="{-h + 22 + h * 0.1 - 4:.0f}" width="44" height="8" rx="4" fill="#ffffff" opacity="0.9"/>'
            y0 = -h + 34 + h * 0.2
        else:
            y0 = -h + 22
        out += (f'<rect x="{x + 12:.0f}" y="{y0:.0f}" width="{dw - 24:.0f}" height="{-28 - y0:.0f}" rx="10" fill="{mix(col, "#ffffff", 0.15)}"/>'
                f'<circle cx="{x + (dw - 32 if i % 2 == 0 else 32):.0f}" cy="{(y0 - 28) / 2 + 6:.0f}" r="7" fill="#ffffff" opacity="0.9"/>')
    return out


def tiles_rect(x, y, w, h, c1, c2, sz=48):
    out = f'<rect x="{x:.0f}" y="{y:.0f}" width="{w:.0f}" height="{h:.0f}" fill="{c1}"/>'
    for j in range(int(h / sz) + 1):
        for i in range(int(w / sz) + 1):
            if (i + j) % 2:
                out += f'<rect x="{x + i * sz:.0f}" y="{y + j * sz:.0f}" width="{min(sz, x + w - x - i * sz):.0f}" height="{min(sz, h - j * sz):.0f}" fill="{c2}"/>'
    out += "".join(f'<rect x="{x:.0f}" y="{y + j * sz:.0f}" width="{w:.0f}" height="2" fill="#ffffff" opacity="0.6"/>' for j in range(int(h / sz) + 1))
    out += "".join(f'<rect x="{x + i * sz:.0f}" y="{y:.0f}" width="2" height="{h:.0f}" fill="#ffffff" opacity="0.6"/>' for i in range(int(w / sz) + 1))
    return out


# ============================================================================================ KITCHEN
def fridge(k):
    """local origin bottom centre, 320 x 560"""
    rnd = k.rnd
    mags = (f'<g transform="translate(-60 -360) rotate(-6)"><rect x="-40" y="-32" width="80" height="64" rx="4" fill="#fffef6"/><circle cx="-14" cy="-8" r="12" fill="#ffd23a"/>'
            f'<path d="M-34 26 L-6 2 L10 18 L22 8 L36 26z" fill="#5fbf4a"/><circle cx="0" cy="-34" r="7" fill="#ff5a5f"/></g>'
            + "".join(f'<g transform="translate({mx} {my}) rotate({rnd.uniform(-12, 12):.0f})">{txt(0, 0, ch, 44, c)}</g>' for mx, my, ch, c in ((40, -190, "A", "#ff5a5f"), (78, -200, "B", "#3aa8ff"), (60, -150, "C", "#4cc85a")))
            + f'<path d="{heart_d(70, -380, 14)}" fill="#ff7ac6"/><path d="{star_d(-70, -170, 20)}" fill="#ffb02a"/>')
    return (f'{shadow(170, 0)}<rect x="-160" y="-560" width="320" height="560" rx="38" fill="{G(k, "#e6f6ff", "#b8dcf2")}"/>'
            f'<rect x="120" y="-552" width="34" height="544" rx="16" fill="#000" opacity="0.05"/>'
            f'<rect x="-160" y="-392" width="320" height="10" fill="#9cc4e0"/><rect x="-138" y="-540" width="40" height="120" rx="20" fill="#ffffff" opacity="0.5"/>'
            f'<rect x="108" y="-500" width="16" height="80" rx="8" fill="#8ab8d8"/><rect x="108" y="-360" width="16" height="140" rx="8" fill="#8ab8d8"/>'
            f'<rect x="-150" y="-12" width="300" height="12" rx="6" fill="#8ab8d8"/>{mags}')


def stove(k, w=300):
    """cooker built into a counter run: local origin bottom-left"""
    on = "#ff9a4a"
    out = (f'<rect x="0" y="-290" width="{w}" height="290" fill="#eef0f6"/><rect x="0" y="-16" width="{w}" height="16" fill="#c8ccd8"/>'
           f'<rect x="-6" y="-314" width="{w + 12}" height="26" rx="6" fill="#d8dce6"/>'
           f'<rect x="24" y="-230" width="{w - 48}" height="190" rx="16" fill="#3a3a4e"/><rect x="40" y="-214" width="{w - 80}" height="120" rx="12" fill="{on}" opacity="0.35"/>'
           f'<rect x="60" y="-262" width="{w - 120}" height="12" rx="6" fill="#c8ccd8"/>'
           + "".join(f'<circle cx="{40 + i * (w - 80) / 3:.0f}" cy="-268" r="11" fill="#5a5a6a"/>' for i in range(4)))
    gid = k.id("ov")
    out += f'<rect id="{gid}" x="40" y="-214" width="{w - 80}" height="120" rx="12" fill="#ffc46a" opacity="0.25"/>'
    a_pulse(k, gid, {"opacity": 0.6}, 0.9)
    return out


def pot(k, col="#ff5a5f"):
    """cooking pot on the hob, origin bottom centre; lid jiggles"""
    lid = k.id("lid")
    out = (f'<rect x="-78" y="-96" width="156" height="96" rx="18" fill="{col}"/><rect x="-78" y="-96" width="156" height="20" fill="#ffffff" opacity="0.2"/>'
           f'<rect x="-98" y="-74" width="26" height="14" rx="7" fill="{mix(col, "#000000", 0.2)}"/><rect x="72" y="-74" width="26" height="14" rx="7" fill="{mix(col, "#000000", 0.2)}"/>'
           f'<g id="{lid}"><path d="M-84 -96 Q0 -128 84 -96z" fill="{mix(col, "#000000", 0.15)}"/><circle cx="0" cy="-118" r="10" fill="#4a3a4a"/></g>')
    a_pulse(k, lid, {"y": -5, "rotation": 2, "svgOrigin": "0 -96"}, 0.18, ease="power1.inOut")
    return out


def kettle(k, col="#3aa8ff"):
    return (f'<path d="M-60 0 Q-74 -80 -30 -100 L30 -100 Q74 -80 60 0z" fill="{col}"/><path d="M-50 -20 Q-56 -70 -26 -88" stroke="#fff" stroke-width="8" opacity="0.35" fill="none" stroke-linecap="round"/>'
            f'<path d="M58 -40 Q96 -60 104 -98" stroke="{col}" stroke-width="16" fill="none" stroke-linecap="round"/>'
            f'<path d="M-36 -100 Q0 -160 36 -100" stroke="#4a3a4a" stroke-width="10" fill="none"/><ellipse cx="0" cy="-104" rx="30" ry="8" fill="{mix(col, "#000000", 0.2)}"/>')


def teapot(col="#ff8ab8"):
    return (f'<ellipse cx="0" cy="-40" rx="56" ry="42" fill="{col}"/><path d="M50 -50 Q86 -60 92 -86" stroke="{col}" stroke-width="13" fill="none" stroke-linecap="round"/>'
            f'<path d="M-50 -60 Q-90 -50 -52 -20" stroke="{col}" stroke-width="10" fill="none"/><ellipse cx="0" cy="-80" rx="30" ry="9" fill="{mix(col, "#000000", 0.15)}"/>'
            f'<circle cx="0" cy="-92" r="8" fill="{mix(col, "#000000", 0.15)}"/><circle cx="-18" cy="-44" r="9" fill="#fff" opacity="0.7"/><circle cx="12" cy="-34" r="9" fill="#fff" opacity="0.7"/>'
            f'<ellipse cx="-24" cy="-58" rx="10" ry="16" fill="#fff" opacity="0.3"/>')


def fruit_bowl():
    return ('<circle cx="-30" cy="-42" r="22" fill="#ff5a5f"/><circle cx="8" cy="-50" r="22" fill="#ffb02a"/><circle cx="36" cy="-38" r="20" fill="#8ad04a"/>'
            '<path d="M-10 -66 Q10 -90 40 -70 Q20 -60 -10 -66z" fill="#ffe14a"/><path d="M-70 -40 Q-66 0 0 0 Q66 0 70 -40z" fill="#40c8c0"/>'
            '<path d="M-70 -40 L70 -40" stroke="#2aa8a0" stroke-width="5"/><path d="M-40 -32 Q-30 -10 -10 -8" stroke="#fff" stroke-width="5" opacity="0.4" fill="none"/>')


def jar(x, h, col, lid="#ff8a5a", fill="#ffd27a"):
    return (f'<rect x="{x - 26}" y="{-h}" width="52" height="{h}" rx="12" fill="#e8f6ff" opacity="0.85"/><rect x="{x - 22}" y="{-h * 0.7:.0f}" width="44" height="{h * 0.7 - 4:.0f}" rx="9" fill="{fill}"/>'
            f'<rect x="{x - 28}" y="{-h - 12}" width="56" height="16" rx="6" fill="{lid}"/><rect x="{x - 18}" y="{-h + 10}" width="8" height="{h - 26}" rx="4" fill="#fff" opacity="0.6"/>')


def mug(x, col):
    return (f'<rect x="{x - 18}" y="-40" width="36" height="40" rx="8" fill="{col}"/><path d="M{x + 16} -30 q16 0 16 12 q0 12 -16 12" stroke="{col}" stroke-width="6" fill="none"/>'
            f'<rect x="{x - 12}" y="-34" width="6" height="26" rx="3" fill="#fff" opacity="0.4"/>')


@bgkit.theme("kitchen", times=bgkit.TIMES, weathers=("clear", "rain", "snow"), arrangements=2, kind="indoor")
def kitchen(k):
    X = k.X
    if k.arr == 0:
        room(k, FY, ("#fff6e2", "#ffe8c6"), "dots", "#ffcf96", 0.45, sp=110, floor="tiles", fcol=("#fdf3e4", "#f1dcc4", "#f4b9a6"))
        # tiled splash-back behind the cooker run, wall cupboards above
        a, wd = RX(k, 1380, 1920)
        k.add("far", tiles_rect(a, 330, wd, 300, "#e2f6f1", "#ffffff", 50))
        cup = "".join(f'<g transform="translate({i * 230} 0)"><rect x="0" y="0" width="220" height="210" rx="14" fill="#8fd8c8"/><rect x="14" y="14" width="192" height="182" rx="10" fill="#a6e4d6"/>'
                      f'<rect x="{180 if i % 2 == 0 else 26}" y="140" width="14" height="44" rx="7" fill="#fff"/><rect x="0" y="198" width="220" height="12" fill="#000" opacity="0.08"/></g>' for i in range(2))
        k.add("mid", P(k, 1440, 110, cup, flip=True))
        window(k, 960, 200, 400, 280, curtain=None, valance="#ff8a8a", view="garden",
               sill_items=f'<g transform="translate(70 0) scale(0.55)">{plant(k, "flower", pot="#ff8a5a")}</g><g transform="translate(330 0) scale(0.5)">{plant(k, "cactus", pot="#3aa8ff")}</g>')
        wall_clock(k, 1300, 250, 56, rim="#4cc85a")
        pendant(k, 600, 150, "#ffb02a", 0.9)
        # cooker run on the right
        cr = (counter_unit(k, 150, 290, "#8fd8c8", doors=1) + f'<g transform="translate(150 0)">{stove(k, 280)}</g>'
              + f'<g transform="translate(430 0)">{counter_unit(k, 150, 290, "#8fd8c8", doors=1)}</g>')
        x_run = 1410
        k.add("props", P(k, x_run, 940, cr, flip=True))
        k.add("props", P(k, 1640, 628, pot(k, "#ff5a5f"), 0.8) + steam(k, 1640, 525, 3, 0.8))
        k.add("props", P(k, 1782, 628, kettle(k, "#3aa8ff"), 0.8, flip=True) + steam(k, 1866, 545, 2, 0.55))
        k.add("props", P(k, 1880, 628, '<rect x="-24" y="-80" width="48" height="80" rx="10" fill="#ffb02a"/>'
                         '<path d="M-10 -80 L-20 -150 M2 -80 L4 -160 M12 -80 L24 -140" stroke="#b07a4a" stroke-width="7" stroke-linecap="round"/>'
                         '<ellipse cx="-20" cy="-154" rx="10" ry="16" fill="#b07a4a"/><rect x="18" y="-150" width="14" height="18" rx="3" fill="#8a8a9a"/>'))
        k.add("props", P(k, 1485, 628, fruit_bowl(), 0.9))
        # fridge on the left with a cat asleep on top
        k.add("props", P(k, 270, 950, fridge(k)))
        k.add("props", P(k, 250, 390, cat(k, "sleep", "#9a8aa0", "#7a6a80"), 0.8, flip=True))
        # pet bowl + mat
        k.add("props", P(k, 1560, 990, '<ellipse cx="0" cy="0" rx="190" ry="26" fill="#ff9a8a"/><ellipse cx="0" cy="-2" rx="168" ry="18" fill="#ffb8a8"/>'))
        k.add("props", P(k, 470, 962, '<path d="M-40 -26 L40 -26 L30 0 L-30 0z" fill="#3aa8ff"/><ellipse cx="0" cy="-26" rx="40" ry="8" fill="#a8622a"/><text x="0" y="-6" text-anchor="middle" font-size="16" fill="#fff">&#9829;</text>'))
    else:
        room(k, FY, ("#e9f8f0", "#d6f0e2"), "stripes", "#ffffff", 0.45, sp=110, wainscot="#ffffff", w_h=240, w_pat="tiles", w_pc="#bfe0d6",
             floor="boards", fcol=("#e7b47c", "#cf9358"))
        # sink run under the window on the left
        window(k, 270, 170, 320, 280, curtain=None, valance="#ffb02a", view="town",
               sill_items=f'<g transform="translate(60 0) scale(0.45)">{plant(k, "leafy", pot="#ff8a5a")}</g><g transform="translate(260 0) scale(0.45)">{plant(k, "flower", pot="#a26bff")}</g>')
        sink = (counter_unit(k, 520, 300, "#ffc46a", doors=3, drawers=False)
                + f'<rect x="170" y="-322" width="190" height="20" rx="8" fill="#c8d4e2"/><rect x="180" y="-318" width="170" height="10" rx="5" fill="#9aaabf"/>'
                + '<path d="M265 -322 L265 -390 Q265 -410 290 -410 L310 -410 Q320 -410 320 -396 L320 -384" fill="none" stroke="#b8c4d4" stroke-width="12" stroke-linecap="round"/>'
                + '<rect x="250" y="-336" width="30" height="16" rx="5" fill="#b8c4d4"/>')
        drip = k.id("drp")
        sink += f'<circle id="{drip}" cx="320" cy="-372" r="6" fill="#7fd0ff"/>'
        k.anim(lambda st, t0, t1: st.tw(f"#{drip}", {"y": 50, "opacity": 0, "duration": 0.8, "repeat": rep(t0, t1, 1.4), "repeatDelay": 0.6, "ease": "power2.in"}, t0))
        # dish rack
        sink += ('<g transform="translate(70 -324)"><rect x="-50" y="-14" width="100" height="14" rx="4" fill="#8a8aa0"/>'
                 + "".join(f'<ellipse cx="{-30 + i * 22}" cy="-50" rx="8" ry="42" fill="{c}"/>' for i, c in enumerate(("#fff", "#bfe6ff", "#ffd8e8", "#fff")))
                 + '</g><g transform="translate(450 -324)">' + mug(0, "#ff6f9a") + mug(44, "#3aa8ff") + '</g>')
        k.add("props", P(k, 0, 940, sink, flip=True))
        # open shelves, clock and hanging utensils over the middle wall
        wall_clock(k, 960, 190, 72, rim="#ff8a5a", pend=False)
        sh1 = jar(-200, 80, "#fff", "#ff8a5a", "#ffd27a") + jar(-130, 66, "#fff", "#4cc85a", "#ffb0c0") + jar(-60, 90, "#fff", "#3aa8ff", "#f4e2c4") + mug(20, "#ffb02a") + mug(70, "#4cc85a") + mug(120, "#a26bff") + jar(200, 70, "#fff", "#ff5a5f", "#c8a070")
        wall_shelf(k, 960, 400, 520, sh1, "#c98a5a")
        rail = k.id("ut")
        hang = f'<rect x="-240" y="-6" width="480" height="12" rx="6" fill="#b8c4d4"/>'
        for i, (ux, kind) in enumerate(((-180, "pan"), (-80, "ladle"), (10, "spoon"), (100, "whisk"), (190, "pan2"))):
            uid = k.id("utl")
            if kind in ("pan", "pan2"):
                c = "#ff5a5f" if kind == "pan" else "#3aa8ff"
                u = f'<rect x="-5" y="0" width="10" height="70" rx="5" fill="#4a3a4a"/><circle cx="0" cy="110" r="46" fill="{c}"/><circle cx="0" cy="110" r="34" fill="{mix(c, "#000000", 0.2)}"/>'
            elif kind == "ladle":
                u = '<rect x="-4" y="0" width="8" height="110" rx="4" fill="#c8a070"/><path d="M-26 110 Q0 150 26 110z" fill="#c8a070"/>'
            elif kind == "spoon":
                u = '<rect x="-4" y="0" width="8" height="100" rx="4" fill="#ffb02a"/><ellipse cx="0" cy="118" rx="16" ry="24" fill="#ffb02a"/>'
            else:
                u = '<rect x="-4" y="0" width="8" height="60" rx="4" fill="#8a8aa0"/>' + "".join(f'<ellipse cx="0" cy="96" rx="{r}" ry="38" fill="none" stroke="#b8c4d4" stroke-width="4"/>' for r in (6, 14, 20))
            hang += f'<g transform="translate({ux} 0)"><circle r="7" fill="#8a8aa0"/><g id="{uid}">{u}</g></g>'
            a_sway(k, uid, 4, "0 0", 1.6 + i * 0.2, phase=i * 0.2)
        k.add("mid", f'<g transform="translate({X(960):.0f} 470)" id="{rail}">{hang}</g>')
        # dining table on the right with a pendant over it
        tx = 1660
        chairs = "".join(f'<g transform="translate({cx_} 0)"><rect x="-70" y="-300" width="140" height="20" rx="10" fill="#ff8a6a"/><rect x="-60" y="-290" width="16" height="150" rx="6" fill="#ff8a6a"/>'
                         f'<rect x="44" y="-290" width="16" height="150" rx="6" fill="#ff8a6a"/><rect x="-60" y="-240" width="120" height="14" rx="6" fill="#ff8a6a"/>'
                         f'<rect x="-60" y="-140" width="16" height="140" fill="#e8705a"/><rect x="44" y="-140" width="16" height="140" fill="#e8705a"/></g>' for cx_ in (-110, 110))
        table = (f'{shadow(250, 0)}{chairs}<rect x="-200" y="-200" width="22" height="200" rx="6" fill="#b07a4a"/><rect x="178" y="-200" width="22" height="200" rx="6" fill="#b07a4a"/>'
                 f'<rect x="-230" y="-214" width="460" height="26" rx="8" fill="#c98a5a"/>'
                 f'<path d="M-234 -214 L234 -214 L234 -150 Q210 -130 188 -150 Q164 -130 140 -150 Q116 -130 92 -150 Q68 -130 44 -150 Q20 -130 -4 -150 Q-28 -130 -52 -150 Q-76 -130 -100 -150 Q-124 -130 -148 -150 Q-172 -130 -196 -150 Q-216 -130 -234 -150z" fill="#ff8a8a"/>'
                 + "".join(f'<rect x="{x_}" y="-214" width="24" height="70" fill="#ffffff" opacity="0.45"/>' for x_ in range(-226, 226, 48))
                 + f'<g transform="translate(-90 -214)">{teapot("#ffb02a")}</g><g transform="translate(100 -214)">{fruit_bowl()}</g>'
                 + f'<g transform="translate(10 -214)">{mug(0, "#4cc85a")}</g>')
        k.add("props", P(k, tx, 950, table))
        k.add("props", steam(k, X(tx) - 90 + 92, 950 - 214 - 90, 2, 0.6, ab=True))
        pendant(k, tx, 300, "#4cc85a", 1.0)
        k.add("props", P(k, 1460, 990, cat(k, "sit", "#ffa94a", "#e0802a"), 0.75, flip=True))
    finish(k)


# ============================================================================================ LIVING ROOM
def sofa(k, w=440, col="#7a8cff", cushions=("#ffd23a", "#ff7ac6")):
    """local origin bottom centre"""
    dk, lt = mix(col, "#000000", 0.15), mix(col, "#ffffff", 0.18)
    hw = w / 2
    out = (f'{shadow(hw + 10, 0)}<rect x="{-hw + 30}" y="-40" width="20" height="40" fill="#8a5a3a"/><rect x="{hw - 50}" y="-40" width="20" height="40" fill="#8a5a3a"/>'
           f'<rect x="{-hw + 20}" y="-280" width="{w - 40}" height="190" rx="40" fill="{dk}"/>'
           f'<rect x="{-hw + 60}" y="-150" width="{w - 120}" height="80" rx="24" fill="{lt}"/>'
           f'<rect x="{-hw + 50}" y="-100" width="{w - 100}" height="70" rx="20" fill="{col}"/>'
           f'<rect x="{-hw}" y="-180" width="80" height="150" rx="36" fill="{col}"/><rect x="{hw - 80}" y="-180" width="80" height="150" rx="36" fill="{col}"/>'
           f'<rect x="{-hw + 8}" y="-174" width="40" height="16" rx="8" fill="#fff" opacity="0.3"/><rect x="{hw - 72}" y="-174" width="40" height="16" rx="8" fill="#fff" opacity="0.3"/>'
           f'<path d="M{-hw + 90} -96 L{hw - 90} -96" stroke="{dk}" stroke-width="3"/><path d="M0 -150 L0 -30" stroke="{dk}" stroke-width="3" opacity="0.6"/>')
    out += (f'<g transform="translate({-hw + 130} -150) rotate(-12)"><rect x="-50" y="-50" width="100" height="90" rx="24" fill="{cushions[0]}"/><circle cx="0" cy="-5" r="10" fill="#fff" opacity="0.6"/></g>'
            f'<g transform="translate({hw - 140} -150) rotate(10)"><rect x="-46" y="-46" width="92" height="86" rx="24" fill="{cushions[1]}"/><path d="{heart_d(0, -4, 14)}" fill="#fff" opacity="0.7"/></g>')
    return out


def fireplace(k):
    """local origin bottom centre, ~400 wide; fire flickers, logs glow"""
    fl = [k.id("fl") for _ in range(3)]
    fire = (f'<g transform="translate(0 -40)"><g id="{fl[0]}"><path d="M-70 0 Q-80 -60 -40 -100 Q-30 -60 -10 -70 Q-10 -130 30 -150 Q20 -90 50 -80 Q60 -110 70 -70 Q80 -30 70 0z" fill="#ff7a2a"/></g>'
            f'<g id="{fl[1]}"><path d="M-46 0 Q-50 -50 -20 -80 Q-10 -50 4 -56 Q6 -96 30 -110 Q28 -60 46 -50 Q56 -20 46 0z" fill="#ffb02a"/></g>'
            f'<g id="{fl[2]}"><path d="M-24 0 Q-28 -30 -8 -50 Q0 -34 10 -40 Q16 -60 24 -64 Q28 -20 24 0z" fill="#fff1a0"/></g></g>')
    for i, f in enumerate(fl):
        a_pulse(k, f, {"scaleY": 1.18 - i * 0.03, "scaleX": 0.92, "svgOrigin": "0 0"}, 0.22 + i * 0.07, phase=i * 0.05)
    logs = '<rect x="-90" y="-40" width="180" height="26" rx="13" fill="#8a5a3a" transform="rotate(-6)"/><rect x="-90" y="-30" width="180" height="26" rx="13" fill="#a0683a" transform="rotate(6)"/>'
    gid = k.id("fg")
    k.defs_add(rgo(gid, [(0, "#ffb050", 0.8), (1, "#ff8a2a", 0)]))
    glow_ = k.id("fgl")
    out = (f'{shadow(220, 0)}<rect x="-210" y="-380" width="420" height="380" rx="10" fill="{G(k, "#f2e4d6", "#e2cbb8")}"/>'
           + "".join(f'<rect x="{x_}" y="{y_}" width="58" height="26" rx="5" fill="#d8bca4" opacity="0.6"/>' for y_ in range(-360, -20, 36) for x_ in range(-196 + (y_ // 36 % 2) * 30, 190, 66))
           + f'<path d="M-130 0 L-130 -200 Q-130 -260 -70 -260 L70 -260 Q130 -260 130 -200 L130 0z" fill="#3a2a3a"/>'
           f'<circle id="{glow_}" cx="0" cy="-90" r="160" fill="url(#{gid})"/>{logs}{fire}'
           f'<rect x="-250" y="-410" width="500" height="34" rx="10" fill="#c98a5a"/><rect x="-250" y="-386" width="500" height="10" fill="#000" opacity="0.1"/>'
           f'<rect x="-240" y="-24" width="480" height="24" rx="6" fill="#b8a094"/>')
    a_pulse(k, glow_, {"opacity": 0.6}, 0.35)
    return out


def bookcase(k, w=260, h=520, col="#c98a5a", shelves=4, extra=None):
    """local origin bottom centre"""
    rnd = k.rnd
    dk = mix(col, "#000000", 0.2)
    hw = w / 2
    out = f'{shadow(hw + 10, 0)}<rect x="{-hw}" y="{-h}" width="{w}" height="{h}" rx="10" fill="{col}"/><rect x="{-hw + 14}" y="{-h + 14}" width="{w - 28}" height="{h - 40}" fill="{dk}"/>'
    sh = (h - 40) / shelves
    for i in range(shelves):
        y = -h + 14 + sh * (i + 1)
        if extra and i in extra:
            out += f'<g transform="translate(0 {y:.0f})">{extra[i]}</g>'
        else:
            out += books(rnd, -hw + 18, y - 4, w - 36, sh * 0.5, sh * 0.82)
        out += f'<rect x="{-hw + 14}" y="{y - 4:.0f}" width="{w - 28}" height="12" fill="{col}"/><rect x="{-hw + 14}" y="{y + 8:.0f}" width="{w - 28}" height="5" fill="#000" opacity="0.1"/>'
    out += f'<rect x="{-hw}" y="{-h}" width="{w}" height="14" rx="6" fill="{mix(col, "#ffffff", 0.2)}"/>'
    return out


def armchair(k, col="#ff8a6a"):
    dk, lt = mix(col, "#000000", 0.15), mix(col, "#ffffff", 0.2)
    return (f'{shadow(130, 0)}<rect x="-90" y="-40" width="16" height="40" fill="#8a5a3a"/><rect x="74" y="-40" width="16" height="40" fill="#8a5a3a"/>'
            f'<path d="M-90 -110 Q-100 -290 0 -290 Q100 -290 90 -110z" fill="{dk}"/><rect x="-80" y="-120" width="160" height="70" rx="22" fill="{lt}"/>'
            f'<rect x="-130" y="-170" width="60" height="140" rx="28" fill="{col}"/><rect x="70" y="-170" width="60" height="140" rx="28" fill="{col}"/>'
            f'<rect x="-100" y="-70" width="200" height="40" rx="12" fill="{col}"/>'
            f'<g transform="translate(-10 -150) rotate(-8)"><rect x="-40" y="-36" width="80" height="70" rx="20" fill="#ffd23a"/></g>')


def ceiling_fan(k, x, y=0, drop=110):
    X = k.X(x)
    fid = k.id("fan")
    blades = "".join(f'<g transform="rotate({a})"><path d="M10 -14 Q140 -30 170 0 Q140 30 10 14z" fill="#c98a5a"/></g>' for a in (0, 90, 180, 270))
    out = (f'<g transform="translate({X:.0f} {y})"><rect x="-4" y="0" width="8" height="{drop}" fill="#8a7a8a"/>'
           f'<g transform="translate(0 {drop}) scale(1 0.16)"><g id="{fid}">{blades}</g></g>'
           f'<path d="M-30 {drop - 8} Q0 {drop - 30} 30 {drop - 8} L24 {drop + 14} L-24 {drop + 14}z" fill="#8a7a8a"/>'
           f'<path d="M-26 {drop + 14} Q0 {drop + 56} 26 {drop + 14}z" fill="{"#fff3b0" if k.night else "#f4efe6"}"/></g>')
    a_spin(k, fid, "0 0", 300)
    k.add("mid", out)
    if k.night:
        glow(k, X, y + drop + 30, 300, a=0.5)


@bgkit.theme("living_room", times=bgkit.TIMES, weathers=("clear", "rain", "snow"), arrangements=2, kind="indoor")
def living_room(k):
    X = k.X
    if k.arr == 0:
        room(k, FY, ("#fff0e4", "#ffe0cc"), "diamonds", "#ffc4a8", 0.5, sp=100, floor="boards", fcol=("#d9a06a", "#bd8250"))
        window(k, 960, 170, 440, 330, curtain="#5ac8b8", view="garden",
               sill_items=f'<g transform="translate(60 0) scale(0.5)">{plant(k, "leafy", pot="#ffb02a")}</g><g transform="translate(380 0) scale(0.45)">{plant(k, "flower", pot="#ff7ac6")}</g>')
        frame_pic(k, 180, 330, 120, 90, "family", "#ffbf3a", -3)
        frame_pic(k, 360, 300, 90, 110, "flower", "#ff8a8a", 2)
        k.add("props", rug(k, 960, 960, 1000, 150, ["#ffb8a8", "#ffd8c8", "#ff9a8a", "#ffe8dc"], "oval"))
        k.add("props", P(k, 290, 960, sofa(k, 440, "#7a8cff"), flip=True))
        k.add("props", P(k, 200, 862, cat(k, "sleep", "#ffa94a", "#e0802a"), 0.7, flip=True))
        k.add("props", floor_lamp(k, 40, 900, "#ffd27a", 1.0, arc=True))
        fp_x = 1660
        k.add("props", P(k, fp_x, 950, fireplace(k)))
        mant = (f'<g transform="translate(-160 0)">{plant(k, "ivy", 0.55, "#4cc85a")}</g>'
                f'<g transform="translate(150 0)"><rect x="-24" y="-80" width="48" height="80" rx="8" fill="#ff8a8a"/><rect x="-16" y="-72" width="32" height="40" rx="4" fill="#bfe6ff"/></g>'
                f'<g transform="translate(200 0)"><rect x="-14" y="-60" width="28" height="60" rx="14" fill="#a26bff"/></g>')
        k.add("props", P(k, fp_x, 950 - 410, mant))
        # mantel clock
        mc = k.id("mc")
        k.add("props", P(k, fp_x - 20, 540, f'<path d="M-50 0 L-50 -70 Q0 -130 50 -70 L50 0z" fill="#c98a5a"/><circle cx="0" cy="-66" r="32" fill="#fffdf5"/>'
                         f'<g transform="translate(0 -66)"><g id="{mc}"><rect x="-1.5" y="-28" width="3" height="30" fill="#ff4a5a"/></g><rect x="-3" y="-18" width="6" height="18" fill="#5a4a6a" transform="rotate(130)"/><circle r="4" fill="#5a4a6a"/></g>'))
        a_tick(k, mc, k.rnd.randrange(60) * 6)
        frame_pic(k, fp_x, 300, 220, 150, "mountain", "#c98a5a", 0)
        if k.night:
            glow(k, X(fp_x), 870, 380, "#ffa04a", 0.55)
        # little things on the rug
        k.add("props", P(k, 1270, 985, '<circle r="30" cy="-30" fill="#ff5a5f"/><path d="M-30 -30 Q0 -52 30 -30 M-30 -30 Q0 -8 30 -30" stroke="#fff" stroke-width="6" fill="none"/>'))
    else:
        room(k, FY, ("#eaf2ff", "#d6e4ff"), "stripes", "#ffffff", 0.5, sp=120, wainscot="#b8d0ff", w_h=230, floor="boards", fcol=("#e2b07c", "#c48c58"))
        ceiling_fan(k, 960, 0, 90)
        window(k, 960, 230, 380, 290, curtain="#ffb02a", view="town", sill_items=f'<g transform="translate(190 0) scale(0.5)">{plant(k, "cactus", pot="#ff7ac6")}</g>')
        frame_pic(k, 520, 320, 110, 140, "boat", "#3aa8ff", -2)
        frame_pic(k, 1400, 320, 130, 100, "sun", "#ff8a8a", 3)
        frame_pic(k, 520, 520, 80, 80, "rainbow", "#ffbf3a", -2)
        k.add("props", rug(k, 960, 965, 980, 160, ["#7ad0c0", "#a8e8dc", "#ffd23a"], "rect"))
        k.add("props", P(k, 150, 950, bookcase(k, 260, 560, "#c98a5a")))
        k.add("props", P(k, 390, 960, armchair(k, "#ff8a6a"), flip=True))
        # low cabinet with a fish tank and lamp on the right
        cab = (f'{shadow(240, 0)}<rect x="-230" y="-200" width="460" height="200" rx="14" fill="#ffffff"/><rect x="-230" y="-200" width="460" height="16" rx="8" fill="#f2f2f8"/>'
               + "".join(f'<rect x="{-216 + i * 148}" y="-170" width="136" height="150" rx="10" fill="#eef2fb"/><circle cx="{-148 + i * 148}" cy="-96" r="7" fill="#c8b8a8"/>' for i in range(3))
               + f'<g transform="translate(-60 -200)">{fishtank(k, 240, 150, 3)}</g><g transform="translate(150 -200)">{books(k.rnd, -40, 0, 70, 40, 60)}</g>')
        k.add("props", P(k, 1650, 950, cab, flip=True))
        k.add("props", table_lamp(k, 1840 if not k.mirror else 1840, 750, "#ff7ac6", 1.0))
        k.add("props", P(k, 1815, 980, plant(k, "leafy", 1.3, "#4cc85a")))
        wall_clock(k, 1650, 330, 54, rim="#a26bff", pend=True)
        k.add("props", P(k, 640, 990, '<path d="M-30 0 L30 0 L22 -30 L-22 -30z" fill="#ffd23a"/><rect x="-26" y="-60" width="52" height="30" rx="6" fill="#3aa8ff"/><rect x="-18" y="-86" width="36" height="26" rx="6" fill="#ff5a5f"/>', 1.0))
    finish(k)


# ============================================================================================ BEDROOM
def bed(k, w=420, wood="#c98a5a", blanket="#7ab8ff", sheet="#ffffff", pattern="stars"):
    """local origin bottom centre; headboard on the left (flip the group to put it on the right)"""
    hw = w / 2
    dk = mix(wood, "#000000", 0.18)
    bl_dk = mix(blanket, "#000000", 0.12)
    out = (f'{shadow(hw + 20, 0)}<rect x="{-hw + 10}" y="-60" width="22" height="60" fill="{dk}"/><rect x="{hw - 34}" y="-60" width="22" height="60" fill="{dk}"/>'
           f'<path d="M{-hw} 0 L{-hw} -300 Q{-hw} -350 {-hw + 30} -350 Q{-hw + 60} -350 {-hw + 60} -300 L{-hw + 60} 0z" fill="{wood}"/>'
           f'<circle cx="{-hw + 30}" cy="-300" r="14" fill="{mix(wood, "#ffffff", 0.3)}"/>'
           f'<rect x="{hw - 50}" y="-230" width="50" height="230" rx="22" fill="{wood}"/><circle cx="{hw - 25}" cy="-206" r="11" fill="{mix(wood, "#ffffff", 0.3)}"/>'
           f'<rect x="{-hw + 40}" y="-120" width="{w - 80}" height="60" rx="10" fill="{dk}"/>'
           f'<rect x="{-hw + 50}" y="-200" width="{w - 100}" height="90" rx="22" fill="{sheet}"/>'
           f'<ellipse cx="{-hw + 130}" cy="-206" rx="76" ry="36" fill="#ffffff"/><ellipse cx="{-hw + 130}" cy="-200" rx="66" ry="22" fill="#eef2ff"/>'
           f'<path d="M{-hw + 200} -214 Q{-hw + 260} -230 {hw - 60} -212 L{hw - 52} -96 Q{hw - 110} -80 {hw - 170} -96 Q0 -80 {-hw + 190} -96z" fill="{blanket}"/>'
           f'<path d="M{-hw + 200} -214 Q{-hw + 260} -230 {hw - 60} -212 L{hw - 58} -190 Q{-hw + 250} -206 {-hw + 202} -188z" fill="#ffffff" opacity="0.5"/>')
    if pattern == "stars":
        out += "".join(f'<path d="{star_d(sx, sy, 12)}" fill="#ffe14a"/>' for sx, sy in ((-hw + 250, -160), (-hw + 320, -124), (-hw + 380, -170), (hw - 90, -130), (-hw + 290, -190)) if sx < hw - 60)
    else:
        out += "".join(f'<path d="{heart_d(sx, sy, 11)}" fill="#ffffff" opacity="0.8"/>' for sx, sy in ((-hw + 250, -160), (-hw + 320, -124), (-hw + 380, -170), (hw - 90, -130)) if sx < hw - 60)
    out += f'<path d="M{-hw + 190} -96 Q0 -80 {hw - 170} -96 Q{hw - 110} -80 {hw - 52} -96 L{hw - 52} -104 Q0 -92 {-hw + 190} -104z" fill="{bl_dk}"/>'
    return out


def teddy(k, col="#c98a4a", s=1.0):
    hid = k.id("td")
    lt = mix(col, "#ffffff", 0.35)
    out = (f'<g transform="scale({s})">{shadow(50, 0)}<ellipse cx="-30" cy="-14" rx="24" ry="16" fill="{col}"/><ellipse cx="30" cy="-14" rx="24" ry="16" fill="{col}"/>'
           f'<ellipse cx="0" cy="-60" rx="46" ry="52" fill="{col}"/><ellipse cx="0" cy="-52" rx="28" ry="32" fill="{lt}"/>'
           f'<ellipse cx="-44" cy="-74" rx="14" ry="26" fill="{col}" transform="rotate(20 -44 -74)"/><ellipse cx="44" cy="-74" rx="14" ry="26" fill="{col}" transform="rotate(-20 44 -74)"/>'
           f'<g id="{hid}"><circle cx="-30" cy="-160" r="16" fill="{col}"/><circle cx="30" cy="-160" r="16" fill="{col}"/><circle cx="-30" cy="-160" r="8" fill="{lt}"/><circle cx="30" cy="-160" r="8" fill="{lt}"/>'
           f'<circle cx="0" cy="-128" r="42" fill="{col}"/><ellipse cx="0" cy="-114" rx="18" ry="14" fill="{lt}"/><ellipse cx="0" cy="-120" rx="7" ry="5" fill="#3a2a2a"/>'
           f'<circle cx="-15" cy="-136" r="5" fill="#2a1a1a"/><circle cx="15" cy="-136" r="5" fill="#2a1a1a"/><path d="M-6 -108 Q0 -103 6 -108" stroke="#3a2a2a" stroke-width="2.5" fill="none"/>'
           f'<path d="M-18 -88 L0 -80 L18 -88 L18 -72 L0 -80 L-18 -72z" fill="#ff5a7a"/></g></g>')
    a_sway(k, hid, 5, "0 -90", 2.2 + k.rnd.random())
    return out


def wardrobe(k, w=280, h=520, col="#ffd9a8", trim="#ff9ab0"):
    hw = w / 2
    dk = mix(col, "#000000", 0.1)
    return (f'{shadow(hw + 10, 0)}<rect x="{-hw + 12}" y="-30" width="20" height="30" fill="#a8743e"/><rect x="{hw - 32}" y="-30" width="20" height="30" fill="#a8743e"/>'
            f'<rect x="{-hw}" y="{-h}" width="{w}" height="{h - 24}" rx="18" fill="{col}"/><rect x="{-hw - 10}" y="{-h - 20}" width="{w + 20}" height="30" rx="12" fill="{trim}"/>'
            f'<rect x="{-hw + 16}" y="{-h + 26}" width="{hw - 22}" height="{h - 170}" rx="12" fill="{dk}"/><rect x="6" y="{-h + 26}" width="{hw - 22}" height="{h - 170}" rx="12" fill="{dk}"/>'
            f'<rect x="{-hw + 16}" y="-124" width="{w - 32}" height="80" rx="12" fill="{dk}"/><rect x="-30" y="-90" width="60" height="12" rx="6" fill="{trim}"/>'
            f'<circle cx="-18" cy="{-h / 2 - 60:.0f}" r="10" fill="{trim}"/><circle cx="18" cy="{-h / 2 - 60:.0f}" r="10" fill="{trim}"/>'
            f'<path d="{heart_d(-hw / 2 + 4, -h + 90, 18)}" fill="{trim}" opacity="0.8"/><path d="{star_d(hw / 2 - 4, -h + 90, 20)}" fill="{trim}" opacity="0.8"/>'
            f'<rect x="{hw - 40}" y="{-h + 10}" width="22" height="{h - 50}" rx="10" fill="#000" opacity="0.05"/>')


def toy_chest(k, col="#4cc85a", w=150):
    hw = w / 2
    return (f'{shadow(hw + 6, 0)}<rect x="{-hw}" y="-100" width="{w}" height="100" rx="12" fill="{col}"/><rect x="{-hw - 6}" y="-118" width="{w + 12}" height="26" rx="10" fill="{mix(col, "#000000", 0.15)}"/>'
            f'<path d="{star_d(0, -50, 24)}" fill="#ffe14a"/><rect x="{-hw}" y="-14" width="{w}" height="14" rx="6" fill="#000" opacity="0.1"/>')


def fishbowl(k, r=46):
    fid, fl = k.id("fb"), k.id("fbf")
    out = (f'{shadow(r * 0.8, 0)}<circle cx="0" cy="{-r}" r="{r}" fill="#9fe0ff" opacity="0.85"/><path d="M{-r * 0.9:.0f} {-r * 1.35:.0f} Q0 {-r * 1.5:.0f} {r * 0.9:.0f} {-r * 1.35:.0f}" fill="none" stroke="#ffffff" stroke-width="4" opacity="0.7"/>'
           f'<ellipse cx="0" cy="-6" rx="{r * 0.7:.0f}" ry="8" fill="#ffe0a0"/><path d="M{-r * 0.4:.0f} -8 q-8 -30 4 -50" stroke="#3fae4a" stroke-width="6" fill="none" stroke-linecap="round"/>'
           f'<g transform="translate({-r * 0.3:.0f} {-r:.0f})"><g id="{fid}"><g id="{fl}"><ellipse rx="13" ry="9" fill="#ff8a2a"/><path d="M-11 0 L-24 -9 L-24 9z" fill="#ff8a2a"/><circle cx="6" cy="-2" r="2.5" fill="#222"/></g></g></g>'
           f'<ellipse cx="{-r * 0.45:.0f}" cy="{-r * 1.3:.0f}" rx="{r * 0.14:.0f}" ry="{r * 0.28:.0f}" fill="#ffffff" opacity="0.5"/>'
           f'<ellipse cx="0" cy="{-r * 1.82:.0f}" rx="{r * 0.62:.0f}" ry="8" fill="#7fd0f0"/>')

    def swim(st, t0, t1, fid=fid, fl=fl, r=r):
        t, j = t0, 0
        while t < t1:
            st.tw(f"#{fl}", {"scaleX": 1 if j % 2 == 0 else -1, "transformOrigin": "50% 50%"}, t, "set")
            st.tw(f"#{fid}", {"x": r * 0.6 if j % 2 == 0 else 0, "y": -6 if j % 2 == 0 else 4, "duration": 1.8, "ease": "sine.inOut"}, t)
            t += 1.8
            j += 1
    k.anim(swim)
    return out


def mobile(k, x, bar_y=150, items=("star", "moon", "cloud", "star"), col="#ffe14a", w=200):
    """baby mobile from the ceiling: the cross bar sways, every charm bobs on its string"""
    X = k.X(x)
    mid = k.id("mb")
    out = f'<g transform="translate({X:.0f} 0)"><rect x="-2" y="0" width="4" height="{bar_y}" fill="#b0a0c0"/><g id="{mid}">'
    out += f'<path d="M{-w / 2} {bar_y} Q0 {bar_y - 30} {w / 2} {bar_y}" stroke="#c98a5a" stroke-width="8" fill="none" stroke-linecap="round"/>'
    n = len(items)
    for i, it in enumerate(items):
        ix = -w / 2 + i * w / (n - 1)
        L = 60 + (i % 2) * 50
        cid = k.id("ch")
        if it == "star":
            c = f'<path d="{star_d(0, 0, 24)}" fill="{col}"/>'
        elif it == "moon":
            c = '<path d="M8 -26 A26 26 0 1 0 8 26 A20 20 0 1 1 8 -26z" fill="#fff1a0"/>'
        elif it == "cloud":
            c = '<g transform="scale(0.32)">' + _cloud(0, 0, 1, "#ffffff", "#dfe8ff") + '</g>'
        elif it == "heart":
            c = f'<path d="{heart_d(0, 0, 20)}" fill="#ff7ac6"/>'
        elif it == "planet":
            c = '<circle r="20" fill="#7a8cff"/><ellipse rx="34" ry="8" fill="none" stroke="#ffb02a" stroke-width="5"/>'
        elif it == "bird":
            c = '<ellipse rx="22" ry="14" fill="#3aa8ff"/><circle cx="18" cy="-8" r="10" fill="#3aa8ff"/><path d="M26 -8 l10 3 -10 4z" fill="#ffb02a"/><path d="M-6 -6 Q4 -30 14 -6z" fill="#8ad0ff"/>'
        else:   # plane
            c = '<rect x="-30" y="-8" width="60" height="16" rx="8" fill="#ff5a5f"/><path d="M-6 -6 L-14 -30 L4 -30 L10 -6z M-6 6 L-14 30 L4 30 L10 6z" fill="#3aa8ff"/>'
        out += f'<path d="M{ix:.0f} {bar_y - 8} L{ix:.0f} {bar_y + L}" stroke="#b0a0c0" stroke-width="2"/><g transform="translate({ix:.0f} {bar_y + L + 22})"><g id="{cid}">{c}</g></g>'
        a_bob(k, cid, -10, 1.1 + 0.2 * i, phase=i * 0.2, rot=10, origin="0 -22")
    out += '</g></g>'
    a_sway(k, mid, 6, f"0 {bar_y}", 2.4)
    k.add("mid", out)


def fairy_lights(k, x0, x1, y, sag=50, n=14):
    """string of little bulbs; they twinkle, and glow at night"""
    a, b = sorted((k.X(x0), k.X(x1)))
    out = f'<path d="M{a:.0f} {y} Q{(a + b) / 2:.0f} {y + sag * 2} {b:.0f} {y}" stroke="#6a8a5a" stroke-width="3" fill="none"/>'
    lit = ""
    ids = []
    cols = ["#ffe14a", "#ff8ac0", "#8ad0ff", "#b0ff8a", "#ffb04a"]
    for i in range(1, n):
        t = i / n
        x = a + (b - a) * t
        yy = y + sag * 2 * 2 * t * (1 - t)
        c = cols[i % 5]
        bid = k.id("fl")
        ids.append(bid)
        out += f'<rect x="{x - 4:.0f}" y="{yy - 2:.0f}" width="8" height="8" fill="#6a8a5a"/>'
        if k.night:
            lit += f'<g id="{bid}"><circle cx="{x:.0f}" cy="{yy + 16:.0f}" r="26" fill="{c}" opacity="0.35"/><ellipse cx="{x:.0f}" cy="{yy + 14:.0f}" rx="7" ry="10" fill="{c}"/></g>'
        else:
            out += f'<ellipse id="{bid}" cx="{x:.0f}" cy="{yy + 14:.0f}" rx="7" ry="10" fill="{c}"/>'
    k.add("mid", out)
    if lit:
        k.add("lights", lit)

    def tw(st, t0, t1, ids=ids):
        for i, bid in enumerate(ids):
            st.tw(f"#{bid}", {"opacity": 0.35, "duration": 0.7, "yoyo": True, "repeat": rep(t0, t1, 0.7), "ease": "sine.inOut"}, t0 + (i % 3) * 0.45)
    k.anim(tw)


def glow_stickers(k, pts):
    """glow-in-the-dark star stickers: pale by day, glowing at night"""
    ids = []
    for (x, y, r) in pts:
        X = k.X(x)
        sid = k.id("gs")
        ids.append(sid)
        if k.night:
            k.add("lights", f'<g id="{sid}"><circle cx="{X:.0f}" cy="{y}" r="{r * 2.2:.0f}" fill="#eaff9a" opacity="0.25"/><path d="{star_d(X, y, r)}" fill="#f4ffb0"/></g>')
        else:
            k.add("mid", f'<path id="{sid}" d="{star_d(X, y, r)}" fill="#fffbd0"/>')

    def tw(st, t0, t1, ids=ids):
        for i, sid in enumerate(ids):
            st.tw(f"#{sid}", {"opacity": 0.4, "duration": 0.9 + (i % 3) * 0.3, "yoyo": True, "repeat": rep(t0, t1, 0.9), "ease": "sine.inOut"}, t0 + i * 0.2)
    k.anim(tw)


def paper_balloon(k, x, L=200, col="#ff8a8a"):
    X = k.X(x)
    bid = k.id("pb")
    out = (f'<g transform="translate({X:.0f} 0)"><rect x="-1.5" y="0" width="3" height="{L}" fill="#b0a0c0"/><g id="{bid}">'
           f'<ellipse cx="0" cy="{L + 60}" rx="56" ry="66" fill="{col}"/>'
           + "".join(f'<path d="M0 {L - 6} Q{dx} {L + 60} 0 {L + 126}" stroke="{mix(col, "#ffffff", 0.45)}" stroke-width="7" fill="none"/>' for dx in (-60, -24, 24, 60))
           + f'<path d="M-30 {L + 116} L-16 {L + 150} M30 {L + 116} L16 {L + 150}" stroke="#8a6a4a" stroke-width="3"/><rect x="-18" y="{L + 148}" width="36" height="26" rx="6" fill="#c98a5a"/></g></g>')
    a_bob(k, bid, 14, 2.0, rot=4, origin=f"0 {L}")
    k.add("mid", out)


def desk(k, w=360, h=270, col="#ffffff", top="#c98a5a"):
    hw = w / 2
    return (f'{shadow(hw + 10, 0)}<rect x="{-hw + 10}" y="{-h}" width="24" height="{h}" fill="{mix(col, "#000000", 0.08)}"/>'
            f'<rect x="{hw - 140}" y="{-h}" width="130" height="{h}" rx="8" fill="{col}"/>'
            + "".join(f'<rect x="{hw - 130}" y="{-h + 30 + i * 76}" width="110" height="64" rx="8" fill="{mix(col, "#000000", 0.05)}"/><rect x="{hw - 95}" y="{-h + 58 + i * 76}" width="40" height="8" rx="4" fill="#ff9ab0"/>' for i in range(3))
            + f'<rect x="{-hw - 10}" y="{-h - 22}" width="{w + 20}" height="24" rx="8" fill="{top}"/><rect x="{-hw - 10}" y="{-h - 22}" width="{w + 20}" height="6" rx="3" fill="#fff" opacity="0.4"/>')


def globe(k, r=40, spin=True):
    gid = k.id("gb")
    land = (f'<g id="{gid}">' + "".join(f'<path d="M{dx:.0f} {-r * 0.4:.0f} q{r * 0.4:.0f} -10 {r * 0.5:.0f} {r * 0.2:.0f} q-10 {r * 0.4:.0f} -{r * 0.2:.0f} {r * 0.6:.0f} q-{r * 0.3:.0f} -{r * 0.3:.0f} -{r * 0.3:.0f} -{r * 0.8:.0f}z" fill="#5fc85a"/>'
                                        for dx in (-r * 2.6, -r * 1.3, 0, r * 1.3)) + '</g>')
    cl = k.id("gbc")
    k.defs_add(f'<clipPath id="{cl}"><circle cx="0" cy="0" r="{r}"/></clipPath>')
    out = (f'<rect x="-34" y="-10" width="68" height="10" rx="5" fill="#8a6a4a"/><rect x="-5" y="{-r - 40}" width="10" height="34" fill="#8a6a4a"/>'
           f'<g transform="translate(0 {-r - 34})"><circle r="{r}" fill="#4aaeff"/><g clip-path="url(#{cl})">{land}</g>'
           f'<path d="M{-r - 8} 0 A{r + 8} {r + 8} 0 0 1 {r + 8} 0" fill="none" stroke="#c9a24a" stroke-width="5" transform="rotate(-20)"/><circle cx="{-r * 0.35:.0f}" cy="{-r * 0.35:.0f}" r="{r * 0.25:.0f}" fill="#fff" opacity="0.35"/></g>')
    if spin:
        k.anim(lambda st, t0, t1: st.tw(f"#{gid}", {"x": r * 1.3, "duration": 1.6, "repeat": rep(t0, t1, 1.6), "ease": "none"}, t0))
    return out


def canopy(k, x, top=110, bottom=640, w=440, col="#ffd0e4"):
    """fabric canopy from a crown on the ceiling down around a bed"""
    X = k.X(x)
    gid = k.id("cn")
    lt = mix(col, "#ffffff", 0.4)
    H = bottom - top
    out = (f'<g transform="translate({X:.0f} {top})"><g id="{gid}"><path d="M-30 0 Q{-w * 0.45:.0f} {H * 0.4:.0f} {-w * 0.55:.0f} {H} L{-w * 0.4:.0f} {H} Q{-w * 0.2:.0f} {H * 0.4:.0f} -10 20z" fill="{col}" opacity="0.92"/>'
           f'<path d="M30 0 Q{w * 0.45:.0f} {H * 0.4:.0f} {w * 0.55:.0f} {H} L{w * 0.4:.0f} {H} Q{w * 0.2:.0f} {H * 0.4:.0f} 10 20z" fill="{col}" opacity="0.92"/>'
           f'<path d="M-20 10 Q{-w * 0.3:.0f} {H * 0.5:.0f} {-w * 0.48:.0f} {H}" stroke="{lt}" stroke-width="8" fill="none"/>'
           f'<path d="M20 10 Q{w * 0.3:.0f} {H * 0.5:.0f} {w * 0.48:.0f} {H}" stroke="{lt}" stroke-width="8" fill="none"/></g>'
           f'<path d="M-50 0 L-40 -40 L-20 -16 L0 -50 L20 -16 L40 -40 L50 0z" fill="#ffd23a"/><rect x="-56" y="-6" width="112" height="16" rx="8" fill="#ffb02a"/></g>')
    a_sway(k, gid, 1.4, "0 0", 3.0)
    k.add("mid", out)


def nightstand():
    return ('<rect x="-60" y="-190" width="120" height="190" rx="12" fill="#ffd9a8"/><rect x="-50" y="-170" width="100" height="70" rx="8" fill="#f2c890"/>'
            '<rect x="-50" y="-90" width="100" height="70" rx="8" fill="#f2c890"/><circle cx="0" cy="-136" r="7" fill="#ff9ab0"/><circle cx="0" cy="-56" r="7" fill="#ff9ab0"/>'
            '<rect x="-66" y="-200" width="132" height="16" rx="6" fill="#f2b880"/>')


@bgkit.theme("bedroom", times=bgkit.TIMES, weathers=("clear", "rain", "snow"), arrangements=2, kind="indoor")
def bedroom(k):
    if k.arr == 0:
        room(k, FY, ("#efe6ff", "#e0d2ff"), "stars", "#ffffff", 0.55, sp=110, floor="boards", fcol=("#e3b07a", "#c48c58"))
        window(k, 960, 180, 380, 320, curtain="#ff9ac0", view="garden",
               sill_items=f'<g transform="translate(300 0) scale(0.4)">{teddy(k, "#ffb8d0")}</g><g transform="translate(70 0) scale(0.45)">{plant(k, "flower", pot="#a26bff")}</g>')
        frame_pic(k, 540, 330, 100, 80, "rainbow", "#ffbf3a", -3)
        glow_stickers(k, [(160, 250, 18), (260, 200, 12), (360, 270, 15), (220, 330, 10), (430, 190, 11)])
        mobile(k, 1440, 200, ("star", "moon", "cloud", "star"))
        k.add("props", rug(k, 960, 965, 760, 140, ["#c8b0ff", "#e4d8ff", "#ffd23a", "#f4eeff"], "oval"))
        k.add("props", P(k, 100, 950, nightstand()))
        k.add("props", table_lamp(k, 100, 750, "#ffe14a", 0.9))
        k.add("props", P(k, 320, 955, bed(k, 400, "#c98a5a", "#7ab8ff") + f'<g transform="translate(-60 -214)">{teddy(k, "#c98a4a", 0.55)}</g>', flip=True))
        k.add("props", P(k, 1730, 950, wardrobe(k, 280, 540), flip=True))
        k.add("props", P(k, 1490, 960, toy_chest(k, "#4cc85a", 150) + f'<g transform="translate(0 -118)">{fishbowl(k, 40)}</g>'))
        k.add("props", P(k, 640, 990, '<rect x="-34" y="-34" width="34" height="34" rx="6" fill="#ff5a5f"/><rect x="2" y="-34" width="34" height="34" rx="6" fill="#3aa8ff"/><rect x="-16" y="-68" width="34" height="34" rx="6" fill="#ffd23a"/>'))
    else:
        room(k, FY, ("#e4f4ff", "#cfe8ff"), "stripes", "#ffffff", 0.55, sp=110, wainscot="#a8d4f8", w_h=180, floor="carpet", fcol=("#b8c8f0", "#98acdc"))
        window(k, 960, 180, 320, 370, shape="arch", curtain="#ffd23a", view="town")
        fairy_lights(k, 560, 1360, 120, 40, 16)
        paper_balloon(k, 640, 170, "#ff8a8a")
        paper_balloon(k, 1300, 120, "#8ad0ff")
        dk_ = desk(k, 360, 270) + f'<g transform="translate(-120 -292)">{globe(k, 34)}</g><g transform="translate(-20 -292)">{books(k.rnd, -30, 0, 70, 40, 64)}</g>'
        k.add("props", P(k, 250, 950, dk_, flip=True))
        k.add("props", table_lamp(k, 360, 658, "#ff9ab0", 0.9))
        k.add("props", P(k, 210, 960, '<rect x="-60" y="-200" width="120" height="110" rx="30" fill="#ff8a6a"/><rect x="-66" y="-100" width="132" height="26" rx="12" fill="#ff8a6a"/>'
                         '<rect x="-50" y="-80" width="12" height="80" fill="#c86a4a"/><rect x="38" y="-80" width="12" height="80" fill="#c86a4a"/>'))
        sh = (f'<g transform="translate(-120 0)">{teddy(k, "#ffb8d0", 0.42)}</g>' + books(k.rnd, -60, 0, 80, 44, 66)
              + '<g transform="translate(90 0)"><path d="M-14 0 L-14 -70 Q0 -100 14 -70 L14 0z" fill="#ff5a5f"/><circle cx="0" cy="-50" r="7" fill="#bfe6ff"/><path d="M-14 -10 L-26 4 L-14 0z M14 -10 L26 4 L14 0z" fill="#ffb02a"/></g>')
        wall_shelf(k, 250, 400, 320, sh, "#ffffff")
        canopy(k, 1660, 110, 700, 460, "#ffd0e4")
        k.add("props", P(k, 1660, 955, bed(k, 440, "#ffffff", "#ff9ac0", pattern="hearts"), flip=True))
        k.add("props", P(k, 1440, 985, teddy(k, "#c98a4a", 0.5)))
        k.add("props", rug(k, 960, 965, 700, 130, ["#ffe14a", "#fff4a8", "#ffb02a", "#fffbe0"], "oval"))
    finish(k)


# ============================================================================================ BATHROOM
def bathtub(k, w=520, feet=False, duck=True, boat=False):
    """origin bottom centre; foam on top breathes, the duck bobs"""
    hw = w / 2
    out = shadow(hw, 0)
    if feet:
        out += "".join(f'<path d="M{fx - 16} -40 Q{fx} 10 {fx + 16} -40z" fill="#ffc94a"/>' for fx in (-hw + 60, hw - 60))
        out += f'<path d="M{-hw} -230 L{hw} -230 Q{hw} -40 {hw - 90} -34 L{-hw + 90} -34 Q{-hw} -40 {-hw} -230z" fill="{G(k, "#ffffff", "#dfe8f4")}"/>'
        top = -230
    else:
        out += (f'<path d="M{-hw} -210 L{hw} -210 L{hw} -20 Q{hw} 0 {hw - 20} 0 L{-hw + 20} 0 Q{-hw} 0 {-hw} -20z" fill="{G(k, "#ffffff", "#dfe8f4")}"/>'
                f'<rect x="{-hw + 30}" y="-180" width="{w - 60}" height="150" rx="20" fill="#000" opacity="0.03"/>')
        top = -210
    out += f'<rect x="{-hw - 14}" y="{top - 16}" width="{w + 28}" height="28" rx="14" fill="#f4f8ff"/><rect x="{-hw - 14}" y="{top - 16}" width="{w + 28}" height="8" rx="4" fill="#fff"/>'
    fids = []
    for i in range(int(w / 52)):
        fid = k.id("fo")
        fids.append(fid)
        fx = -hw + 30 + i * 52 + k.rnd.uniform(-8, 8)
        r = k.rnd.uniform(26, 42)
        out += f'<circle id="{fid}" cx="{fx:.0f}" cy="{top - 18 - r * 0.4:.0f}" r="{r:.0f}" fill="#ffffff"/><circle cx="{fx - r * 0.3:.0f}" cy="{top - 26 - r * 0.6:.0f}" r="{r * 0.25:.0f}" fill="#eaf4ff"/>'

    def foam(st, t0, t1, fids=fids):
        for i, fid in enumerate(fids):
            st.tw(f"#{fid}", {"scale": 1.1, "transformOrigin": "50% 50%", "duration": 0.8 + (i % 3) * 0.2, "yoyo": True, "repeat": rep(t0, t1, 0.8), "ease": "sine.inOut"}, t0 + i * 0.13)
    k.anim(foam)
    if duck:
        did = k.id("dk")
        out += (f'<g transform="translate({hw * 0.35:.0f} {top - 40})"><g id="{did}"><ellipse cx="0" cy="0" rx="40" ry="26" fill="#ffd23a"/><circle cx="24" cy="-28" r="20" fill="#ffd23a"/>'
                f'<path d="M40 -28 L60 -22 L40 -16z" fill="#ff8a00"/><circle cx="28" cy="-32" r="4" fill="#222"/><path d="M-20 -8 Q-4 -20 10 -6" stroke="#ffb400" stroke-width="5" fill="none"/></g></g>')
        a_bob(k, did, -10, 0.9, rot=6, origin="0 20")
    if boat:
        bid = k.id("bt")
        out += (f'<g transform="translate({-hw * 0.4:.0f} {top - 30})"><g id="{bid}"><path d="M-36 0 L36 0 L26 18 L-26 18z" fill="#ff5a5f"/><path d="M0 0 L0 -50 L28 -6z" fill="#fff"/>'
                f'<rect x="-2" y="-52" width="4" height="52" fill="#8a6a4a"/></g></g>')
        a_bob(k, bid, -8, 1.2, phase=0.3, rot=-8, origin="0 18")
    return out


def bubbles_rise(k, x0, x1, y0, n=10, h=600):
    """soap bubbles floating up from the tub, drifting towards the room"""
    out = ""
    ids = []
    for i in range(n):
        bid = k.id("sb")
        ids.append(bid)
        x = k.X(k.rnd.uniform(x0, x1))
        r = k.rnd.uniform(9, 22)
        out += (f'<g id="{bid}"><circle cx="{x:.0f}" cy="{y0}" r="{r:.0f}" fill="#e8f6ff" opacity="0.35" stroke="#ffffff" stroke-width="3"/>'
                f'<circle cx="{x - r * 0.35:.0f}" cy="{y0 - r * 0.35:.0f}" r="{r * 0.22:.0f}" fill="#fff"/></g>')
    sgn = 1 if (x0 + x1) / 2 < 960 else -1
    if k.mirror:
        sgn = -sgn

    def up(st, t0, t1, ids=ids):
        for i, bid in enumerate(ids):
            d = 3.4 + (i % 4) * 0.6
            st.tw(f"#{bid}", {"y": -h, "x": sgn * (80 + (i % 3) * 60), "opacity": 0, "duration": d, "repeat": rep(t0, t1, d), "ease": "sine.out"}, t0 - i * 0.45)
    k.anim(up)
    k.add("props", out)


def pedestal_sink(k):
    did = k.id("sd")
    out = (f'{shadow(70, 0)}<path d="M-40 0 L-30 -230 L30 -230 L40 0z" fill="{G(k, "#ffffff", "#e2ecf6")}"/>'
           f'<path d="M-120 -300 L120 -300 Q120 -230 0 -222 Q-120 -230 -120 -300z" fill="#ffffff"/><rect x="-128" y="-316" width="256" height="24" rx="12" fill="#f4f8ff"/>'
           f'<rect x="-8" y="-362" width="16" height="50" rx="6" fill="#b8c4d4"/><path d="M0 -360 Q0 -380 30 -380 L44 -380" stroke="#b8c4d4" stroke-width="12" fill="none" stroke-linecap="round"/>'
           f'<circle cx="-44" cy="-330" r="10" fill="#ff7a8a"/><circle cx="44" cy="-330" r="10" fill="#7ab8ff"/>'
           f'<circle id="{did}" cx="44" cy="-368" r="5" fill="#7fd0ff"/>'
           f'<g transform="translate(-90 -316)"><rect x="-16" y="-44" width="32" height="44" rx="8" fill="#4cc85a"/><rect x="-10" y="-80" width="6" height="40" rx="3" fill="#ff5a5f"/><rect x="2" y="-74" width="6" height="34" rx="3" fill="#3aa8ff"/>'
           f'<rect x="-12" y="-92" width="10" height="14" rx="3" fill="#fff"/><rect x="0" y="-86" width="10" height="14" rx="3" fill="#fff"/></g>'
           f'<g transform="translate(92 -316)"><ellipse cx="0" cy="-10" rx="22" ry="10" fill="#ffb8d8"/></g>')
    k.anim(lambda st, t0, t1: st.tw(f"#{did}", {"y": 70, "opacity": 0, "duration": 0.7, "repeat": rep(t0, t1, 1.5), "repeatDelay": 0.8, "ease": "power2.in"}, t0 + 0.2))
    return out


def mirror(k, x, y, w=200, h=250, frame="#ffb02a", oval=True):
    X = k.X(x)
    sid = k.id("sp")
    shape = (f'<ellipse rx="{w / 2 + 14}" ry="{h / 2 + 14}" fill="{frame}"/><ellipse rx="{w / 2}" ry="{h / 2}" fill="{G(k, "#dff4ff", "#b8e0f8")}"/>' if oval else
             f'<rect x="{-w / 2 - 14}" y="{-h / 2 - 14}" width="{w + 28}" height="{h + 28}" rx="28" fill="{frame}"/><rect x="{-w / 2}" y="{-h / 2}" width="{w}" height="{h}" rx="18" fill="{G(k, "#dff4ff", "#b8e0f8")}"/>')
    out = (f'<g transform="translate({X:.0f} {y})"><ellipse cx="6" cy="10" rx="{w / 2 + 14}" ry="{h / 2 + 14}" fill="#2a1a3a" opacity="0.08"/>{shape}'
           f'<path d="M{-w * 0.25:.0f} {-h * 0.2:.0f} L{-w * 0.05:.0f} {-h * 0.36:.0f} M{-w * 0.3:.0f} {-h * 0.02:.0f} L{w * 0.05:.0f} {-h * 0.3:.0f}" stroke="#fff" stroke-width="10" stroke-linecap="round" opacity="0.7"/>'
           f'<path id="{sid}" d="{star_d(w * 0.25, -h * 0.25, 14, 4)}" fill="#ffffff"/></g>')
    a_pulse(k, sid, {"scale": 0.2, "opacity": 0.2, "transformOrigin": "50% 50%"}, 0.7)
    k.add("mid", out)


def towel_rail(k, x, y, col="#ff7ac6", w=160, ring=False):
    X = k.X(x)
    tid = k.id("tw")
    if ring:
        out = (f'<g transform="translate({X:.0f} {y})"><circle r="10" fill="#b8c4d4"/><circle cy="30" r="30" fill="none" stroke="#b8c4d4" stroke-width="6"/>'
               f'<g id="{tid}"><path d="M-34 40 Q0 20 34 40 L40 200 Q0 214 -40 200z" fill="{col}"/><rect x="-38" y="170" width="76" height="16" fill="#fff" opacity="0.6"/></g></g>')
        a_sway(k, tid, 3, "0 30", 2.2)
    else:
        out = (f'<g transform="translate({X:.0f} {y})"><rect x="{-w / 2 - 20}" y="-6" width="{w + 40}" height="12" rx="6" fill="#b8c4d4"/>'
               f'<circle cx="{-w / 2 - 20}" cy="0" r="9" fill="#9aa8ba"/><circle cx="{w / 2 + 20}" cy="0" r="9" fill="#9aa8ba"/>'
               f'<g id="{tid}"><rect x="{-w / 2}" y="-4" width="{w}" height="230" rx="16" fill="{col}"/><rect x="{-w / 2}" y="170" width="{w}" height="20" fill="#fff" opacity="0.55"/>'
               f'<rect x="{-w / 2}" y="-4" width="{w}" height="30" rx="12" fill="{mix(col, "#000000", 0.12)}"/></g></g>')
        a_sway(k, tid, 2, "0 0", 2.6)
    k.add("mid", out)


def shower_curtain(k, x, rail_y, w=200, col="#8ad0f0", rail_x0=0, rail_x1=1920, bottom=None):
    """bunched shower curtain hanging from a rail, swaying"""
    X = k.X(x)
    cid = k.id("sc")
    a, b = sorted((k.X(rail_x0), k.X(rail_x1)))
    L = (bottom or FY - 120) - rail_y
    gid = k.id("scg")
    k.defs_add(grad(gid, [(i / 8, [col, mix(col, "#ffffff", 0.4), col, mix(col, "#000000", 0.12)][i % 4]) for i in range(9)], vertical=False))
    out = (f'<rect x="{a:.0f}" y="{rail_y - 6}" width="{b - a:.0f}" height="12" rx="6" fill="#b8c4d4"/>'
           f'<g transform="translate({X - w / 2:.0f} {rail_y})"><g id="{cid}"><path d="M0 0 L{w} 0 Q{w * 1.02:.0f} {L * 0.6:.0f} {w * 1.06:.0f} {L} L{-w * 0.06:.0f} {L} Q{-w * 0.02:.0f} {L * 0.6:.0f} 0 0z" fill="url(#{gid})"/>'
           + "".join(f'<circle cx="{i * w / 6:.0f}" cy="2" r="7" fill="none" stroke="#9aa8ba" stroke-width="3"/>' for i in range(7))
           + "".join(f'<circle cx="{w * fx:.0f}" cy="{L * fy_:.0f}" r="10" fill="#ffffff" opacity="0.6"/>' for fx, fy_ in ((0.2, 0.3), (0.6, 0.5), (0.35, 0.75), (0.8, 0.2)))
           + '</g></g>')
    a_sway(k, cid, 1.5, f"{w / 2:.0f} 0", 2.8)
    k.add("mid", out)


def sconce(k, x, y, col="#ffe8a0"):
    X = k.X(x)
    out = (f'<g transform="translate({X:.0f} {y})"><rect x="-14" y="-6" width="28" height="40" rx="8" fill="#c9a24a"/>'
           f'<path d="M-30 -50 L30 -50 L20 0 L-20 0z" fill="{col if not k.night else "#fff3b0"}"/><path d="M-30 -50 L30 -50" stroke="#fff" stroke-width="4" opacity="0.5"/></g>')
    k.add("mid", out)
    if k.night:
        k.add("lights", f'<path d="M{X - 30:.0f} {y - 50} L{X + 30:.0f} {y - 50} L{X + 20:.0f} {y} L{X - 20:.0f} {y}z" fill="#fff3b0" opacity="0.8"/>')
        glow(k, X, y - 26, 220, a=0.5)


DUCK_SMALL = ('<ellipse cx="0" cy="-16" rx="26" ry="16" fill="#ffd23a"/><circle cx="16" cy="-36" r="13" fill="#ffd23a"/><path d="M28 -36 l12 3 -12 5z" fill="#ff8a00"/>'
              '<circle cx="18" cy="-40" r="2.5" fill="#222"/>')


@bgkit.theme("bathroom", times=bgkit.TIMES, weathers=("clear", "rain", "snow"), arrangements=2, kind="indoor")
def bathroom(k):
    if k.arr == 0:
        room(k, FY, ("#d4f1ff", "#bfe6fb"), "tiles", "#ffffff", 0.8, sp=80, floor="tiles", fcol=("#ffffff", "#e6f2fa", "#c4e2f4"), skirting="#9ad4f0")
        window(k, 960, 200, 300, 230, curtain=None, valance="#7ac8f0", view="garden",
               sill_items=f'<g transform="translate(60 0) scale(0.45)">{plant(k, "ivy", pot="#ff8a5a")}</g><g transform="translate(240 0)">{DUCK_SMALL}</g>')
        shower_curtain(k, 1855, 250, 150, "#ffb8d8", 1400, 1920, bottom=720)
        wall_shelf(k, 1600, 500, 260, '<rect x="-100" y="-70" width="40" height="70" rx="12" fill="#ff7ac6"/><rect x="-50" y="-90" width="36" height="90" rx="10" fill="#4cc85a"/>'
                   '<rect x="-46" y="-104" width="28" height="16" rx="4" fill="#fff"/><rect x="0" y="-60" width="50" height="60" rx="14" fill="#3aa8ff"/>'
                   f'<g transform="translate(80 0)">{DUCK_SMALL}</g>', "#ffffff")
        k.add("props", P(k, 1610, 960, bathtub(k, 520, duck=True), flip=True))
        tap = k.id("tp")
        k.add("props", P(k, 1890, 700, f'<rect x="-10" y="-70" width="20" height="70" fill="#b8c4d4"/><path d="M10 -60 L-40 -60 Q-56 -60 -56 -44 L-56 -36" fill="none" stroke="#b8c4d4" stroke-width="16" stroke-linecap="round"/>'
                         f'<circle id="{tap}" cx="-56" cy="-26" r="6" fill="#7fd0ff"/>', flip=True))
        k.anim(lambda st, t0, t1: st.tw(f"#{tap}", {"y": 40, "opacity": 0, "duration": 0.6, "repeat": rep(t0, t1, 1.2), "repeatDelay": 0.6, "ease": "power2.in"}, t0))
        bubbles_rise(k, 1460, 1800, 690, 12, 560)
        mirror(k, 300, 360, 190, 240, "#ffb02a")
        sconce(k, 150, 330)
        k.add("props", P(k, 300, 950, pedestal_sink(k)))
        towel_rail(k, 80, 430, "#ff7ac6", 110)
        k.add("props", P(k, 960, 985, '<rect x="-150" y="-30" width="300" height="60" rx="26" fill="#ffb8d8"/><rect x="-136" y="-20" width="272" height="40" rx="18" fill="none" stroke="#fff" stroke-width="4" stroke-dasharray="12 10"/>'))
        k.add("props", P(k, 500, 975, '<path d="M-36 0 L36 0 L30 -56 L-30 -56z" fill="#a8e0ff"/><rect x="-40" y="-64" width="80" height="14" rx="6" fill="#7ac8f0"/>'))
    else:
        room(k, FY, ("#fff4f8", "#ffe6f0"), "dots", "#ffb8d0", 0.5, sp=90, wainscot="#bff0e0", w_h=300, w_pat="tiles", w_pc="#ffffff",
             floor="tiles", fcol=("#fff8ee", "#f2e6da", "#bfe8dc"))
        window(k, 960, 200, 240, 240, shape="round", frame="#7ad0c0", view="garden")
        k.add("mid", P(k, 250, 0, '<rect x="-6" y="0" width="12" height="300" fill="#b8c4d4"/><path d="M0 300 Q0 330 40 330" stroke="#b8c4d4" stroke-width="12" fill="none"/>'
                                  '<ellipse cx="50" cy="336" rx="34" ry="12" fill="#9aa8ba"/>', flip=True))
        k.add("props", P(k, 280, 950, bathtub(k, 460, feet=True, duck=True, boat=True), flip=True))
        bubbles_rise(k, 120, 460, 680, 10, 520)
        towel_rail(k, 560, 460, "#ffd23a", ring=True)
        van = (f'{shadow(190, 0)}<rect x="-180" y="-250" width="360" height="250" rx="14" fill="#ffffff"/><rect x="-166" y="-226" width="160" height="210" rx="10" fill="#f2f6fb"/>'
               f'<rect x="6" y="-226" width="160" height="210" rx="10" fill="#f2f6fb"/><circle cx="-24" cy="-120" r="8" fill="#7ad0c0"/><circle cx="24" cy="-120" r="8" fill="#7ad0c0"/>'
               f'<rect x="-196" y="-276" width="392" height="30" rx="10" fill="#7ad0c0"/><ellipse cx="0" cy="-266" rx="100" ry="12" fill="#e2ecf6"/>'
               f'<rect x="-8" y="-330" width="16" height="56" rx="6" fill="#b8c4d4"/><path d="M0 -326 Q0 -346 26 -346 L36 -346" stroke="#b8c4d4" stroke-width="12" fill="none" stroke-linecap="round"/>'
               f'<g transform="translate(-140 -276)"><rect x="-16" y="-44" width="32" height="44" rx="8" fill="#ff7ac6"/><rect x="-10" y="-80" width="6" height="40" rx="3" fill="#ffd23a"/><rect x="2" y="-74" width="6" height="34" rx="3" fill="#3aa8ff"/></g>'
               f'<g transform="translate(140 -276)"><rect x="-20" y="-60" width="40" height="60" rx="12" fill="#a26bff"/><rect x="-8" y="-76" width="16" height="18" rx="4" fill="#fff"/></g>')
        k.add("props", P(k, 1640, 950, van, flip=True))
        mirror(k, 1640, 420, 240, 200, "#7ad0c0", oval=False)
        sconce(k, 1450, 400)
        sconce(k, 1830, 400)
        k.add("props", P(k, 1490, 990, '<rect x="-60" y="-50" width="120" height="50" rx="10" fill="#ffd23a"/><rect x="-50" y="-60" width="100" height="16" rx="8" fill="#ffb02a"/>'))
        towel_rail(k, 1830, 560, "#7ab8ff", ring=True)
        k.add("props", P(k, 960, 990, '<ellipse cx="0" cy="0" rx="170" ry="34" fill="#7ad0c0"/><ellipse cx="0" cy="-2" rx="150" ry="24" fill="#a8e8dc"/>'))
    finish(k)


# ============================================================================================ CLASSROOM
def chalkboard(k, w=640, h=310):
    hw = w / 2
    return (f'<rect x="{-hw - 22}" y="{-h - 22}" width="{w + 44}" height="{h + 44}" rx="16" fill="#c98a5a"/><rect x="{-hw}" y="{-h}" width="{w}" height="{h}" rx="8" fill="#3f7a5a"/>'
            f'<rect x="{-hw}" y="{-h}" width="{w}" height="{h * 0.4:.0f}" rx="8" fill="#ffffff" opacity="0.04"/>'
            + txt(-hw + 140, -h + 100, "A B C", 72, "#ffffff", extra='opacity="0.92"')
            + txt(-hw + 140, -h + 200, "1 2 3", 64, "#ffe98a", extra='opacity="0.92"')
            + f'<g transform="translate({hw - 150} {-h + 100})" opacity="0.9"><circle r="38" fill="none" stroke="#ffe98a" stroke-width="6"/>'
            + "".join(f'<path d="M{48 * math.cos(a):.0f} {48 * math.sin(a):.0f} L{66 * math.cos(a):.0f} {66 * math.sin(a):.0f}" stroke="#ffe98a" stroke-width="6" stroke-linecap="round"/>' for a in [i * math.pi / 4 for i in range(8)])
            + '</g>'
            + f'<g transform="translate({hw - 150} {-h + 230})" opacity="0.9"><path d="M-60 30 L-60 -20 L0 -60 L60 -20 L60 30z" fill="none" stroke="#ffffff" stroke-width="6" stroke-linejoin="round"/>'
            + '<rect x="-16" y="0" width="32" height="30" fill="none" stroke="#ff9ac0" stroke-width="6"/></g>'
            + f'<path d="{heart_d(0, -h + 150, 26)}" fill="none" stroke="#ff9ac0" stroke-width="6"/>'
            + f'<rect x="{-hw - 10}" y="0" width="{w + 20}" height="18" rx="6" fill="#b07a4a"/>'
            + "".join(f'<rect x="{-hw + 40 + i * 30}" y="-8" width="22" height="9" rx="4" fill="{c}"/>' for i, c in enumerate(("#ffffff", "#ffe98a", "#ff9ac0", "#9ad8ff")))
            + f'<rect x="{hw - 120}" y="-16" width="70" height="20" rx="5" fill="#5a4a6a"/><rect x="{hw - 120}" y="-16" width="70" height="8" rx="4" fill="#d8c8a8"/>')


def letter_banner(k, y=58, letters="ABCDEFGHIJKLMNOPQRSTUVWXYZ", x0=50, x1=1870):   # the whole alphabet
    """alphabet cards on a string; not mirrored so it always reads left to right"""
    bid = k.id("ab")
    n = len(letters)
    out = f'<path d="M{x0} {y} Q960 {y + 60} {x1} {y}" stroke="#b08a6a" stroke-width="3" fill="none"/>'
    for i, ch in enumerate(letters):
        t = (i + 0.5) / n
        x = x0 + (x1 - x0) * t
        yy = y + 60 * 2 * t * (1 - t)
        c = RAINBOW[i % len(RAINBOW)]
        out += (f'<g transform="translate({x:.0f} {yy:.0f}) rotate({(-4 if i % 2 else 4)})"><rect x="-30" y="2" width="60" height="70" rx="8" fill="#ffffff"/>'
                f'<rect x="-30" y="2" width="60" height="12" rx="6" fill="{c}"/>{txt(0, 60, ch, 42, c)}<circle cx="0" cy="0" r="4" fill="#8a6a4a"/></g>')
    k.add("mid", f'<g id="{bid}">{out}</g>')
    a_bob(k, bid, 4, 1.8)


def cubbies(k, w=440, h=220, cols=3, rows=2):
    hw = w / 2
    out = f'{shadow(hw + 10, 0)}<rect x="{-hw}" y="{-h}" width="{w}" height="{h}" rx="12" fill="#ffd9a8"/>'
    cw, ch = (w - 20) / cols, (h - 20) / rows
    bins = ["#ff6f6f", "#3aa8ff", "#ffc23a", "#4cc85a", "#a26bff", "#ff9a3a"]
    for j in range(rows):
        for i in range(cols):
            x, y = -hw + 10 + i * cw, -h + 10 + j * ch
            c = bins[(i + j * cols) % 6]
            out += (f'<rect x="{x + 6:.0f}" y="{y + 6:.0f}" width="{cw - 12:.0f}" height="{ch - 12:.0f}" rx="8" fill="#e8bf8a"/>'
                    f'<rect x="{x + 14:.0f}" y="{y + ch * 0.4:.0f}" width="{cw - 28:.0f}" height="{ch * 0.6 - 10:.0f}" rx="8" fill="{c}"/>'
                    f'<rect x="{x + cw / 2 - 16:.0f}" y="{y + ch * 0.55:.0f}" width="32" height="8" rx="4" fill="#ffffff" opacity="0.7"/>')
    return out


def backpack(col, s=1.0):
    return (f'<g transform="scale({s})"><path d="M-40 0 L-44 -90 Q-44 -120 0 -120 Q44 -120 44 -90 L40 0z" fill="{col}"/><rect x="-28" y="-60" width="56" height="44" rx="12" fill="{mix(col, "#ffffff", 0.3)}"/>'
            f'<path d="M-16 -120 Q0 -140 16 -120" stroke="{mix(col, "#000000", 0.2)}" stroke-width="7" fill="none"/></g>')


def pin_board(k, x, y, w, h, arts, col="#d8a872"):
    """cork board with pinned drawings that flutter"""
    X = k.X(x)
    out = (f'<g transform="translate({X:.0f} {y})"><rect x="{-w / 2 - 14}" y="{-h / 2 - 14}" width="{w + 28}" height="{h + 28}" rx="12" fill="#c98a5a"/>'
           f'<rect x="{-w / 2}" y="{-h / 2}" width="{w}" height="{h}" rx="6" fill="{col}"/>'
           + "".join(f'<circle cx="{k.rnd.uniform(-w / 2, w / 2):.0f}" cy="{k.rnd.uniform(-h / 2, h / 2):.0f}" r="2" fill="#b0824a"/>' for _ in range(40)))
    n = len(arts)
    for i, a in enumerate(arts):
        pid = k.id("pp")
        px = -w / 2 + (i + 0.5) * w / n
        py = -h / 2 + 16 + (i % 2) * 20
        pw, ph = w / n - 26, h * 0.7
        out += (f'<g transform="translate({px:.0f} {py:.0f})"><g id="{pid}"><g transform="translate(0 {ph / 2:.0f}) rotate({k.rnd.uniform(-5, 5):.0f})">'
                f'<rect x="{-pw / 2 + 4:.0f}" y="{-ph / 2 + 6:.0f}" width="{pw:.0f}" height="{ph:.0f}" fill="#000" opacity="0.08"/>{art_svg(a, pw, ph)}</g></g>'
                f'<circle r="7" fill="{RAINBOW[i % 7]}"/></g>')
        a_sway(k, pid, 2.5, "0 0", 1.8 + i * 0.3, phase=i * 0.2)
    out += '</g>'
    k.add("mid", out)


def hamster_cage(k):
    wid, hid = k.id("hw"), k.id("hm")
    spokes = "".join(f'<path d="M0 0 L{46 * math.cos(a):.0f} {46 * math.sin(a):.0f}" stroke="#c8d4e2" stroke-width="4"/>' for a in [i * math.pi / 4 for i in range(8)])
    out = (f'<rect x="-120" y="-16" width="240" height="16" rx="6" fill="#4cc85a"/><path d="M-110 -16 L-110 -150 Q0 -210 110 -150 L110 -16" fill="#e8f6ff" opacity="0.25"/>'
           + "".join(f'<path d="M{x_} -16 L{x_} {-150 - 50 * (1 - (x_ / 110) ** 2):.0f}" stroke="#9aaabf" stroke-width="3"/>' for x_ in range(-110, 111, 20))
           + f'<ellipse cx="-50" cy="-24" rx="40" ry="10" fill="#ffe0a0"/>'
           f'<g transform="translate(40 -66)"><circle r="50" fill="none" stroke="#ff8a5a" stroke-width="8"/><g id="{wid}">{spokes}</g><rect x="-6" y="0" width="12" height="54" fill="#ff8a5a"/></g>'
           f'<g transform="translate(40 -26)"><g id="{hid}"><ellipse cx="0" cy="0" rx="22" ry="16" fill="#f0b070"/><circle cx="16" cy="-8" r="11" fill="#f0b070"/>'
           f'<circle cx="14" cy="-18" r="5" fill="#ff9aa0"/><circle cx="20" cy="-9" r="2.5" fill="#222"/><ellipse cx="-6" cy="4" rx="12" ry="8" fill="#fff4e0"/></g></g>')
    a_spin(k, wid, "0 0", 420)
    a_bob(k, hid, -5, 0.18)
    return out


def abacus(k):
    out = (f'{shadow(90, 0)}<rect x="-90" y="-250" width="16" height="250" rx="6" fill="#c98a5a"/><rect x="74" y="-250" width="16" height="250" rx="6" fill="#c98a5a"/>'
           f'<rect x="-96" y="-260" width="192" height="18" rx="8" fill="#b07a4a"/><rect x="-96" y="-80" width="192" height="16" rx="8" fill="#b07a4a"/>')
    for j in range(5):
        y = -228 + j * 32
        out += f'<rect x="-74" y="{y - 2}" width="148" height="4" fill="#8a6a4a"/>'
        bid = k.id("bd")
        c = RAINBOW[j]
        out += f'<g id="{bid}">' + "".join(f'<ellipse cx="{-60 + i * 18}" cy="{y}" rx="9" ry="12" fill="{c}"/>' for i in range(3)) + '</g>'
        out += "".join(f'<ellipse cx="{24 + i * 18}" cy="{y}" rx="9" ry="12" fill="{c}"/>' for i in range(2))
        k.anim(lambda st, t0, t1, bid=bid, j=j: st.tw(f"#{bid}", {"x": 34, "duration": 0.5, "yoyo": True, "repeat": rep(t0, t1, 2.4), "repeatDelay": 1.4, "ease": "power2.inOut"}, t0 + j * 0.35))
    return out


def teacher_desk(k, w=400, h=250):
    hw = w / 2
    return (f'{shadow(hw + 10, 0)}<rect x="{-hw}" y="{-h}" width="{w}" height="{h}" rx="10" fill="#c98a5a"/><rect x="{-hw + 20}" y="{-h + 26}" width="{w - 40}" height="{h - 50}" rx="8" fill="#b07a4a"/>'
            f'<rect x="{-hw + 30}" y="{-h + 36}" width="{w * 0.35:.0f}" height="60" rx="8" fill="#c98a5a"/><rect x="{-hw + 30 + w * 0.35 / 2 - 20:.0f}" y="{-h + 62}" width="40" height="8" rx="4" fill="#ffd27a"/>'
            f'<rect x="{-hw - 14}" y="{-h - 22}" width="{w + 28}" height="26" rx="8" fill="#a8743e"/><rect x="{-hw - 14}" y="{-h - 22}" width="{w + 28}" height="6" rx="3" fill="#fff" opacity="0.3"/>')


def apple():
    return ('<circle cx="0" cy="-26" r="26" fill="#ff4a4a"/><path d="M0 -50 q4 -12 10 -16" stroke="#6a4a2a" stroke-width="4" fill="none"/>'
            '<path d="M4 -56 q16 -10 22 2 q-14 6 -22 -2z" fill="#4cc85a"/><circle cx="-9" cy="-34" r="6" fill="#fff" opacity="0.5"/>')


def alpha_rug(k, x, y, w, h, nx=7, ny=3):
    """carpet of coloured squares in perspective"""
    X = k.X(x)
    out = f'<ellipse cx="{X:.0f}" cy="{y + h / 2 + 4:.0f}" rx="{w / 2 + 10:.0f}" ry="14" fill="#2a1a3a" opacity="0.1"/>'
    top = y - h / 2
    for j in range(ny):
        for i in range(nx):
            fa, fb = j / ny, (j + 1) / ny
            wa, wb = w * (0.84 + 0.16 * fa), w * (0.84 + 0.16 * fb)
            ya, yb = top + h * fa, top + h * fb
            xa0, xa1 = X - wa / 2 + wa * i / nx, X - wa / 2 + wa * (i + 1) / nx
            xb0, xb1 = X - wb / 2 + wb * i / nx, X - wb / 2 + wb * (i + 1) / nx
            c = RAINBOW[(i + j * 3) % len(RAINBOW)]
            out += f'<path d="M{xa0:.0f} {ya:.0f} L{xa1:.0f} {ya:.0f} L{xb1:.0f} {yb:.0f} L{xb0:.0f} {yb:.0f}z" fill="{c}" stroke="#ffffff" stroke-width="4"/>'
            out += f'<ellipse cx="{(xa0 + xa1 + xb0 + xb1) / 4:.0f}" cy="{(ya + yb) / 2:.0f}" rx="{(xa1 - xa0) * 0.18:.0f}" ry="{(yb - ya) * 0.22:.0f}" fill="#ffffff" opacity="0.55"/>'
    return out


def easel(k, art="rainbow", h=460, col="#c98a5a", drip=False):
    out = (f'{shadow(110, 0)}<path d="M-90 0 L-40 {-h} M90 0 L40 {-h} M0 {-h} L0 0" stroke="{col}" stroke-width="16" stroke-linecap="round"/>'
           f'<rect x="-130" y="{-h - 10}" width="260" height="300" rx="8" fill="#ffffff"/><rect x="-140" y="{-h - 20}" width="280" height="22" rx="8" fill="#5a4a6a"/>'
           f'<g transform="translate(0 {-h + 140})">{art_svg(art, 240, 270)}</g><rect x="-140" y="{-h + 288}" width="280" height="16" rx="6" fill="{col}"/>')
    if drip:
        did = k.id("pdr")
        out += f'<g id="{did}"><rect x="60" y="{-h + 278}" width="10" height="16" rx="5" fill="#3aa8ff"/><circle cx="65" cy="{-h + 296}" r="6" fill="#3aa8ff"/></g>'
        k.anim(lambda st, t0, t1: st.tw(f"#{did}", {"y": 60, "opacity": 0, "duration": 1.2, "repeat": rep(t0, t1, 2.0), "repeatDelay": 0.8, "ease": "power2.in"}, t0 + 0.3))
    return out


@bgkit.theme("classroom", times=bgkit.TIMES, weathers=("clear", "rain", "snow"), arrangements=2, kind="indoor")
def classroom(k):
    X = k.X
    if k.arr == 0:
        room(k, FY, ("#fff8dc", "#ffefc4"), None, floor="lino", fcol=("#eef2fa", "#dce4f0", "#c8d6ec"), wainscot="#c9a27a", w_h=170)
        letter_banner(k)
        k.add("mid", f'<g transform="translate({X(960):.0f} 560)">{chalkboard(k, 620, 300)}</g>')
        window(k, 270, 230, 280, 340, curtain="#7ac8ff", view="garden")
        k.add("props", P(k, 270, 955, cubbies(k, 440, 210) + f'<g transform="translate(-140 -210)">{backpack("#ff6f6f", 0.8)}</g><g transform="translate(-40 -210)">{backpack("#3aa8ff", 0.7)}</g>'
                         f'<g transform="translate(120 -210)">{fishbowl(k, 36)}</g>', flip=True))
        k.add("props", alpha_rug(k, 960, 975, 820, 110))
        dsk = teacher_desk(k, 400, 250) + f'<g transform="translate(-120 -272)">{globe(k, 38)}</g><g transform="translate(20 -272)">{apple()}</g>' + f'<g transform="translate(110 -272)">{books(k.rnd, -40, 0, 90, 34, 60)}</g>'
        k.add("props", P(k, 1650, 955, dsk, flip=True))
        wall_clock(k, 1650, 300, 62, rim="#3aa8ff")
        k.add("props", P(k, 1820, 975, plant(k, "leafy", 1.1, "#ffb02a")))
        frame_pic(k, 1440, 380, 90, 110, "flower", "#ff8a8a", 3)
    else:
        room(k, FY, ("#e8f8ec", "#d4f0dc"), "dots", "#ffffff", 0.55, sp=100, floor="boards", fcol=("#e7b47c", "#cf9358"), wainscot="#ffd8a8", w_h=190)
        nl = "".join(f'<g transform="translate({600 + i * 80} 150)"><rect x="-32" y="-34" width="64" height="68" rx="10" fill="{RAINBOW[i % 7]}"/>{txt(0, 18, str(i + 1), 46, "#ffffff")}</g>' for i in range(10))
        k.add("mid", nl)
        pin_board(k, 960, 390, 560, 230, ["house", "sun", "family", "rainbow"])
        window(k, 1650, 180, 320, 320, curtain="#ff9a8a", view="town")
        k.add("props", P(k, 1650, 955, f'{shadow(220, 0)}<rect x="-210" y="-180" width="420" height="180" rx="12" fill="#ffffff"/><rect x="-196" y="-160" width="190" height="140" rx="10" fill="#f2f4fa"/>'
                         f'<rect x="6" y="-160" width="190" height="140" rx="10" fill="#f2f4fa"/><circle cx="-24" cy="-90" r="7" fill="#ffb02a"/><circle cx="24" cy="-90" r="7" fill="#ffb02a"/>'
                         f'<g transform="translate(-60 -180)">{hamster_cage(k)}</g><g transform="translate(140 -180)">{plant(k, "cactus", 0.6, "#3aa8ff")}</g>', flip=True))
        k.add("props", P(k, 180, 955, easel(k, "rainbow")))
        k.add("props", P(k, 410, 960, abacus(k)))
        wall_clock(k, 390, 230, 56, rim="#ff7ac6")
        k.add("props", rug(k, 960, 965, 760, 130, ["#7ac8ff", "#b8e2ff", "#ffd23a", "#e8f6ff"], "oval"))
        for bx, c in ((1400, "#4cc85a"), (1460, "#ff9a3a")):
            k.add("props", P(k, bx, 990, backpack(c, 0.6)))
    finish(k)


# ============================================================================================ LIBRARY
def ladder(h=520):
    return (f'<path d="M-40 0 L-10 {-h} M40 0 L70 {-h}" stroke="#b07a4a" stroke-width="14" stroke-linecap="round"/>'
            + "".join(f'<path d="M{-40 + 30 * f:.0f} {-h * f:.0f} L{40 + 30 * f:.0f} {-h * f:.0f}" stroke="#c98a5a" stroke-width="10" stroke-linecap="round"/>' for f in [i / 7 for i in range(1, 7)]))


def beanbag(col):
    return (f'{shadow(90, 0)}<path d="M-90 0 Q-110 -60 -50 -96 Q0 -120 50 -96 Q110 -60 90 0z" fill="{col}"/>'
            f'<path d="M-50 -80 Q0 -60 50 -80" stroke="{mix(col, "#000000", 0.15)}" stroke-width="6" fill="none"/><ellipse cx="-36" cy="-80" rx="18" ry="10" fill="#fff" opacity="0.3"/>')


def open_book(k, flip_page=True):
    pid = k.id("pg")
    out = ('<path d="M-70 -6 Q-36 -22 0 -8 Q36 -22 70 -6 L70 4 Q36 -10 0 4 Q-36 -10 -70 4z" fill="#c8524a"/>'
           '<path d="M-64 -8 Q-34 -22 0 -10 L0 -2 Q-34 -14 -64 0z" fill="#fffdf4"/><path d="M64 -8 Q34 -22 0 -10 L0 -2 Q34 -14 64 0z" fill="#fffdf4"/>'
           + "".join(f'<path d="M{sx} {-10 + i * 4} q{20 if sx > 0 else -20} -6 {40 if sx > 0 else -40} 0" stroke="#b8b0c8" stroke-width="2" fill="none"/>' for sx in (8, -8) for i in range(2))
           + f'<g id="{pid}"><path d="M0 -10 Q30 -24 60 -12 L60 -4 Q30 -16 0 -2z" fill="#ffffff"/></g>')
    if flip_page:
        k.anim(lambda st, t0, t1: st.tw(f"#{pid}", {"scaleX": -1, "svgOrigin": "0 0", "duration": 0.6, "repeat": rep(t0, t1, 2.6), "repeatDelay": 2.0, "ease": "power1.inOut"}, t0 + 0.4))
    return out


@bgkit.theme("library", times=bgkit.TIMES, weathers=("clear", "rain", "snow"), arrangements=2, kind="indoor")
def library(k):
    if k.arr == 0:
        room(k, FY, ("#f6ecd8", "#ecdcc0"), "diamonds", "#e2c8a0", 0.5, sp=90, wainscot="#b07a4a", w_h=180, floor="boards", fcol=("#c8925e", "#a87444"))
        window(k, 960, 150, 360, 420, shape="arch", frame="#fff4e0", view="garden")
        wall_clock(k, 960, 100, 32, rim="#b07a4a")
        pendant(k, 680, 170, "#4cae6a", 0.85)
        pendant(k, 1240, 170, "#4cae6a", 0.85)
        k.add("props", rug(k, 960, 968, 860, 140, ["#c8524a", "#e8806a", "#ffd27a", "#f4a08a"], "oval"))
        k.add("props", P(k, 150, 955, bookcase(k, 290, 660, "#a8743e", 5)))
        k.add("props", P(k, 400, 955, bookcase(k, 220, 560, "#c98a5a", 4)))
        k.add("props", P(k, 1770, 955, bookcase(k, 290, 660, "#a8743e", 5)))
        k.add("props", P(k, 1530, 955, bookcase(k, 220, 560, "#c98a5a", 4)))
        k.add("props", P(k, 1620, 955, ladder(560), flip=True))
        k.add("props", P(k, 150, 295, cat(k, "sit", "#5a5a6a", "#4a4a5a"), 0.75, flip=True))
        k.add("props", P(k, 1770, 295, globe(k, 36, True)))
        k.add("props", P(k, 590, 985, beanbag("#ffb02a")) + P(k, 1330, 990, beanbag("#7ab8ff")))
        k.add("props", P(k, 1330, 905, open_book(k), 0.9))
    else:
        room(k, FY, ("#e8f0ff", "#d4e2fa"), "stripes", "#ffffff", 0.45, sp=100, wainscot="#8a9ad8", w_h=170, floor="carpet", fcol=("#d86a5a", "#b8524a"))
        bunting(k, 40, 1880, 50, 40, size=0.9)
        window(k, 270, 210, 260, 260, shape="round", frame="#ffffff", view="town")
        nook = (f'{shadow(220, 0)}<rect x="-210" y="-170" width="420" height="170" rx="16" fill="#ffffff"/>'
                + "".join(f'<rect x="{-196 + i * 132}" y="-150" width="120" height="130" rx="10" fill="#eef2fb"/>' + books(k.rnd, -186 + i * 132, -24, 100, 40, 70) for i in range(3))
                + '<rect x="-220" y="-210" width="440" height="50" rx="24" fill="#ff8a6a"/>'
                '<g transform="translate(-140 -230) rotate(-10)"><rect x="-44" y="-40" width="88" height="80" rx="22" fill="#ffd23a"/></g>'
                '<g transform="translate(130 -230) rotate(8)"><rect x="-40" y="-38" width="80" height="76" rx="22" fill="#7ad0c0"/></g>')
        k.add("props", P(k, 270, 955, nook, flip=True))
        k.add("props", floor_lamp(k, 470, 960, "#ffd27a", 1.0))
        wall_shelf(k, 960, 330, 560, books(k.rnd, -270, 0, 300, 50, 80) + f'<g transform="translate(140 0)">{plant(k, "ivy", 0.6, "#ff8a5a")}</g><g transform="translate(230 0)">{teddy(k, "#c98a4a", 0.35)}</g>')
        wall_shelf(k, 960, 520, 560, f'<g transform="translate(-200 0)">{globe(k, 30, True)}</g>' + books(k.rnd, -140, 0, 380, 46, 78))
        k.add("props", P(k, 960, 912, f'{shadow(380, 0)}<rect x="-370" y="-110" width="740" height="110" rx="10" fill="#c98a5a"/>'
                         + "".join(f'<rect x="{-356 + i * 182}" y="-96" width="170" height="86" rx="6" fill="#a8743e"/>' + books(k.rnd, -350 + i * 182, -14, 156, 46, 74) for i in range(4))
                         + '<rect x="-380" y="-122" width="760" height="20" rx="8" fill="#b07a4a"/>'))
        dsk = (teacher_desk(k, 420, 250) + f'<g transform="translate(-130 -272)">{books(k.rnd, -40, 0, 90, 30, 50)}</g>'
               + f'<g transform="translate(20 -272)">{open_book(k)}</g>'
               + '<g transform="translate(140 -272)"><rect x="-12" y="-40" width="24" height="30" rx="6" fill="#c8524a"/><rect x="-22" y="-12" width="44" height="12" rx="4" fill="#5a4a6a"/></g>')
        k.add("props", P(k, 1610, 955, dsk, flip=True))
        k.add("props", table_lamp(k, 1500, 683, "#4cae6a", 0.8))
        k.add("props", P(k, 1800, 955, f'{shadow(70, 0)}<rect x="-70" y="-320" width="140" height="320" rx="8" fill="#a8743e"/>'
                         + "".join(f'<rect x="-58" y="{-306 + j * 60}" width="54" height="50" rx="4" fill="#c98a5a"/><rect x="4" y="{-306 + j * 60}" width="54" height="50" rx="4" fill="#c98a5a"/>'
                                   f'<rect x="-40" y="{-286 + j * 60}" width="18" height="6" rx="3" fill="#ffd27a"/><rect x="22" y="{-286 + j * 60}" width="18" height="6" rx="3" fill="#ffd27a"/>' for j in range(5)), flip=True))
        wall_clock(k, 1610, 300, 58, rim="#8a9ad8", pend=True)
        k.add("props", P(k, 1800, 635, cat(k, "sleep", "#ffa94a", "#e0802a"), 0.6, flip=True))
    finish(k)


# ============================================================================================ toys (shared by playroom / toy shop)
def toy(kind, c="#ff5a5f", s=1.0):
    """small toy standing on y=0"""
    lt = mix(c, "#ffffff", 0.35)
    if kind == "ball":
        b = (f'<circle cx="0" cy="-26" r="26" fill="{c}"/><path d="M-26 -26 Q0 -40 26 -26 M-26 -26 Q0 -12 26 -26" stroke="#fff" stroke-width="5" fill="none"/>'
             f'<circle cx="-9" cy="-36" r="6" fill="#fff" opacity="0.5"/>')
    elif kind == "block":
        b = f'<rect x="-24" y="-48" width="48" height="48" rx="7" fill="{c}"/><path d="{star_d(0, -24, 12)}" fill="#fff" opacity="0.85"/><rect x="-24" y="-48" width="48" height="8" rx="4" fill="#fff" opacity="0.3"/>'
    elif kind == "blocks":
        b = (f'<rect x="-48" y="-44" width="44" height="44" rx="6" fill="#ff5a5f"/><rect x="2" y="-44" width="44" height="44" rx="6" fill="#3aa8ff"/>'
             f'<rect x="-22" y="-88" width="44" height="44" rx="6" fill="#ffd23a"/><circle cx="-26" cy="-22" r="8" fill="#fff" opacity="0.8"/><circle cx="24" cy="-22" r="8" fill="#fff" opacity="0.8"/>')
    elif kind == "car":
        b = (f'<path d="M-46 -14 L-46 -34 L-24 -36 L-12 -56 L18 -56 L32 -36 L46 -32 L46 -14z" fill="{c}"/><path d="M-8 -50 L14 -50 L24 -36 L-18 -36z" fill="#bfe6ff"/>'
             f'<circle cx="-26" cy="-12" r="12" fill="#3a3a4a"/><circle cx="26" cy="-12" r="12" fill="#3a3a4a"/><circle cx="-26" cy="-12" r="5" fill="#ddd"/><circle cx="26" cy="-12" r="5" fill="#ddd"/>')
    elif kind == "rocket":
        b = (f'<path d="M-16 -10 L-16 -80 Q0 -116 16 -80 L16 -10z" fill="#ffffff"/><path d="M-16 -80 Q0 -116 16 -80z" fill="{c}"/><circle cx="0" cy="-58" r="8" fill="#3aa8ff"/>'
             f'<path d="M-16 -30 L-30 -4 L-16 -10z M16 -30 L30 -4 L16 -10z" fill="{c}"/><rect x="-10" y="-10" width="20" height="10" fill="#8a8aa0"/>')
    elif kind == "duck":
        b = DUCK_SMALL
    elif kind == "drum":
        b = (f'<rect x="-34" y="-50" width="68" height="46" fill="{c}"/><ellipse cx="0" cy="-50" rx="34" ry="10" fill="#fff4e0"/><ellipse cx="0" cy="-4" rx="34" ry="10" fill="{mix(c, "#000000", 0.2)}"/>'
             f'<path d="M-34 -44 L-12 -10 L12 -44 L34 -10" stroke="#ffd23a" stroke-width="4" fill="none"/>')
    elif kind == "robot":
        b = (f'<rect x="-24" y="-60" width="48" height="50" rx="8" fill="#9aaabf"/><rect x="-20" y="-104" width="40" height="38" rx="8" fill="#b8c4d4"/>'
             f'<circle cx="-9" cy="-86" r="5" fill="#3aa8ff"/><circle cx="9" cy="-86" r="5" fill="#3aa8ff"/><rect x="-2" y="-120" width="4" height="16" fill="#8a8aa0"/><circle cx="0" cy="-122" r="5" fill="#ff5a5f"/>'
             f'<rect x="-12" y="-46" width="24" height="12" rx="3" fill="{c}"/><rect x="-18" y="-12" width="12" height="12" fill="#8a8aa0"/><rect x="6" y="-12" width="12" height="12" fill="#8a8aa0"/>')
    elif kind == "doll":
        b = (f'<path d="M-26 0 L-16 -50 L16 -50 L26 0z" fill="{c}"/><circle cx="0" cy="-66" r="18" fill="#ffd8b8"/><path d="M-20 -70 Q0 -96 20 -70 L22 -50 L16 -66 L-16 -66 L-22 -50z" fill="#8a4a2a"/>'
             f'<circle cx="-6" cy="-66" r="2.5" fill="#2a1a1a"/><circle cx="6" cy="-66" r="2.5" fill="#2a1a1a"/><path d="M-5 -58 Q0 -54 5 -58" stroke="#c84a4a" stroke-width="2" fill="none"/>')
    elif kind == "gift":
        b = (f'<rect x="-30" y="-56" width="60" height="56" rx="6" fill="{c}"/><rect x="-6" y="-56" width="12" height="56" fill="#fff" opacity="0.85"/>'
             f'<path d="M0 -56 Q-20 -76 -24 -60 Q-14 -50 0 -56 Q14 -50 24 -60 Q20 -76 0 -56z" fill="#ffffff"/>')
    elif kind == "box":
        b = (f'<rect x="-36" y="-80" width="72" height="80" rx="6" fill="{c}"/><rect x="-28" y="-70" width="56" height="44" rx="6" fill="#ffffff" opacity="0.85"/>'
             f'<circle cx="0" cy="-48" r="12" fill="{lt}"/><rect x="-36" y="-14" width="72" height="8" fill="#fff" opacity="0.4"/>')
    elif kind == "train":
        b = (f'<rect x="-40" y="-46" width="56" height="32" rx="6" fill="{c}"/><rect x="2" y="-74" width="38" height="60" rx="6" fill="{c}"/><rect x="8" y="-68" width="26" height="20" rx="4" fill="#bfe6ff"/>'
             f'<rect x="-34" y="-66" width="14" height="22" rx="3" fill="#3a3a4a"/><circle cx="-26" cy="-10" r="11" fill="#3a3a4a"/><circle cx="24" cy="-10" r="11" fill="#3a3a4a"/>')
    elif kind == "xylo":
        b = "".join(f'<rect x="{-50 + i * 17}" y="{-34 + i * 2}" width="14" height="{30 - i * 3}" rx="3" fill="{RAINBOW[i]}"/>' for i in range(6)) + '<rect x="-54" y="-8" width="108" height="8" rx="4" fill="#c98a5a"/>'
    else:   # teddy face toy
        b = (f'<circle cx="-20" cy="-60" r="12" fill="{c}"/><circle cx="20" cy="-60" r="12" fill="{c}"/><circle cx="0" cy="-36" r="34" fill="{c}"/>'
             f'<ellipse cx="0" cy="-26" rx="14" ry="10" fill="{lt}"/><circle cx="-11" cy="-42" r="4" fill="#2a1a1a"/><circle cx="11" cy="-42" r="4" fill="#2a1a1a"/><circle cx="0" cy="-30" r="4" fill="#2a1a1a"/>')
    return f'<g transform="scale({s})">{b}</g>'


TOYS = [("ball", "#ff5a5f"), ("car", "#3aa8ff"), ("blocks", "#ffd23a"), ("rocket", "#ff5a5f"), ("drum", "#4cc85a"), ("robot", "#ffb02a"),
        ("doll", "#ff7ac6"), ("teddy", "#c98a4a"), ("duck", "#ffd23a"), ("train", "#a26bff"), ("xylo", "#ffffff"), ("ball", "#4cc85a"), ("car", "#ff9a3a")]


def toy_shelves(k, w=440, h=560, shelves=4, col="#ffffff", trim="#ff9ab0", start=0):
    """tall open shelving filled with toys; origin bottom centre"""
    hw = w / 2
    dk = mix(col, "#000000", 0.06)
    out = f'{shadow(hw + 10, 0)}<rect x="{-hw}" y="{-h}" width="{w}" height="{h}" rx="12" fill="{col}"/><rect x="{-hw + 14}" y="{-h + 14}" width="{w - 28}" height="{h - 36}" fill="{dk}"/>'
    sh = (h - 36) / shelves
    j = start
    for i in range(shelves):
        y = -h + 14 + sh * (i + 1)
        n = 3 if w < 400 else 4
        for q in range(n):
            kind, c = TOYS[j % len(TOYS)]
            j += 3
            out += f'<g transform="translate({-hw + 14 + (q + 0.5) * (w - 28) / n:.0f} {y - 4:.0f})">{toy(kind, c, min(1.0, sh / 110))}</g>'
        out += f'<rect x="{-hw + 14}" y="{y - 4:.0f}" width="{w - 28}" height="12" fill="{trim}"/><rect x="{-hw + 14}" y="{y + 8:.0f}" width="{w - 28}" height="5" fill="#000" opacity="0.08"/>'
    out += f'<rect x="{-hw - 6}" y="{-h - 8}" width="{w + 12}" height="20" rx="8" fill="{trim}"/>'
    return out


def rocking_horse(k, col="#ff9a5a"):
    hid = k.id("rh")
    body = (f'<path d="M-110 -10 Q0 30 110 -10" stroke="#c94a3a" stroke-width="14" fill="none" stroke-linecap="round"/>'
            f'<path d="M-60 -20 L-50 -80 M60 -20 L50 -80" stroke="#c98a5a" stroke-width="12" stroke-linecap="round"/>'
            f'<ellipse cx="0" cy="-110" rx="80" ry="40" fill="{col}"/><path d="M50 -130 Q70 -200 100 -200 Q130 -196 124 -170 L84 -150 L70 -110z" fill="{col}"/>'
            f'<path d="M66 -190 Q50 -170 40 -130 L54 -126 Q62 -164 80 -190z" fill="#ffd23a"/><circle cx="104" cy="-182" r="5" fill="#2a1a1a"/>'
            f'<path d="M-76 -116 Q-110 -110 -112 -70" stroke="#ffd23a" stroke-width="16" fill="none" stroke-linecap="round"/>'
            f'<rect x="-30" y="-152" width="50" height="30" rx="10" fill="#3aa8ff"/><path d="M96 -170 L120 -170" stroke="#c94a3a" stroke-width="4"/>')
    k.anim(lambda st, t0, t1: (st.tw(f"#{hid}", {"rotation": -8, "svgOrigin": "0 0"}, t0, "set"),
                               st.tw(f"#{hid}", {"rotation": 8, "svgOrigin": "0 0", "duration": 0.9, "yoyo": True, "repeat": rep(t0, t1, 0.9), "ease": "sine.inOut"}, t0)))
    return f'{shadow(110, 0)}<g id="{hid}">{body}</g>'


def teepee(k, w=380, h=480, cols=("#fff4e0", "#7ad0c0")):
    fid = k.id("tf")
    hw = w / 2
    stripes = "".join(f'<path d="M{-hw + (hw * (i / 6)):.0f} {-h * (i / 6):.0f} L{hw - (hw * (i / 6)):.0f} {-h * (i / 6):.0f} L{hw - hw * ((i + 0.5) / 6):.0f} {-h * ((i + 0.5) / 6):.0f} L{-hw + hw * ((i + 0.5) / 6):.0f} {-h * ((i + 0.5) / 6):.0f}z" fill="{cols[1]}" opacity="0.6"/>' for i in range(0, 5, 2))
    out = (f'{shadow(hw + 20, 0)}<path d="M-30 {-h - 60} L20 {-h + 40} M30 {-h - 60} L-20 {-h + 40} M0 {-h - 70} L0 {-h + 40}" stroke="#c98a5a" stroke-width="10" stroke-linecap="round"/>'
           f'<path d="M{-hw} 0 L0 {-h} L{hw} 0z" fill="{cols[0]}"/>{stripes}'
           f'<path d="M-70 0 L0 {-h * 0.55:.0f} L70 0z" fill="#5a3a5a"/><path d="M-70 0 L0 {-h * 0.55:.0f} L-20 0z" fill="{cols[0]}"/><path d="M70 0 L0 {-h * 0.55:.0f} L30 0z" fill="{mix(cols[0], "#000000", 0.08)}"/>'
           f'<ellipse cx="0" cy="-18" rx="40" ry="16" fill="#ffd23a"/>'
           f'<g transform="translate(0 {-h - 66})"><rect x="-2" y="0" width="4" height="36" fill="#8a6a4a"/><g id="{fid}"><path d="M2 0 L44 10 L2 22z" fill="#ff5a7a"/></g></g>'
           + "".join(f'<path d="M{-hw * f + 6:.0f} {-h * (1 - f) + 30:.0f} L{-hw * f + 24:.0f} {-h * (1 - f) + 34:.0f} L{-hw * f + 14:.0f} {-h * (1 - f) + 56:.0f}z" fill="{RAINBOW[i]}"/>' for i, f in enumerate((0.45, 0.6, 0.75)))
           + "".join(f'<path d="M{hw * f - 6:.0f} {-h * (1 - f) + 30:.0f} L{hw * f - 24:.0f} {-h * (1 - f) + 34:.0f} L{hw * f - 14:.0f} {-h * (1 - f) + 56:.0f}z" fill="{RAINBOW[i + 3]}"/>' for i, f in enumerate((0.45, 0.6, 0.75))))
    k.anim(lambda st, t0, t1: st.tw(f"#{fid}", {"scaleX": 0.6, "svgOrigin": "2 10", "duration": 0.4, "yoyo": True, "repeat": rep(t0, t1, 0.4), "ease": "sine.inOut"}, t0))
    return out


def spinning_top(k, c1="#ff5a5f", c2="#ffd23a"):
    """a top spinning on the floor: it wobbles and its dots whizz round"""
    sid, bid = k.id("top"), k.id("tpb")
    cl = k.id("tpc")
    k.defs_add(f'<clipPath id="{cl}"><path d="M0 0 L-46 -40 Q0 -70 46 -40z"/></clipPath>')
    dots = "".join(f'<circle cx="{x}" cy="-34" r="6" fill="{c}"/>' for x, c in ((-60, "#ffffff"), (-30, "#3aa8ff"), (0, "#ffffff"), (30, "#3aa8ff"), (60, "#ffffff")))
    out = (f'{shadow(36, 0)}<g id="{sid}"><path d="M0 0 L-46 -40 Q0 -70 46 -40z" fill="{c1}"/>'
           f'<g clip-path="url(#{cl})"><g id="{bid}">{dots}</g></g>'
           f'<path d="M-46 -40 Q0 -70 46 -40 Q0 -54 -46 -40z" fill="{c2}"/><rect x="-4" y="-80" width="8" height="24" rx="4" fill="#8a6a4a"/></g>')
    a_pulse(k, sid, {"rotation": 6, "svgOrigin": "0 0"}, 0.5)
    k.anim(lambda st, t0, t1: st.tw(f"#{bid}", {"x": 30, "duration": 0.12, "repeat": rep(t0, t1, 0.12), "ease": "none"}, t0))
    return out


def balloons(k, x, y, n=3, cols=("#ff5a7a", "#3aa8ff", "#ffd23a", "#4cc85a"), L=220):
    """bunch of balloons tied at (layout x, y)"""
    X = k.X(x)
    out = ""
    for i in range(n):
        bid = k.id("bl")
        dx = (i - (n - 1) / 2) * 56
        dy = -L - (i % 2) * 40
        c = cols[i % len(cols)]
        out += (f'<g transform="translate({X:.0f} {y})"><g id="{bid}"><path d="M0 0 Q{dx * 0.3:.0f} {dy * 0.5:.0f} {dx:.0f} {dy + 50:.0f}" stroke="#9a9aaa" stroke-width="2.5" fill="none"/>'
                f'<ellipse cx="{dx:.0f}" cy="{dy:.0f}" rx="40" ry="50" fill="{c}"/><path d="M{dx - 6:.0f} {dy + 48:.0f} L{dx + 6:.0f} {dy + 48:.0f} L{dx:.0f} {dy + 58:.0f}z" fill="{c}"/>'
                f'<ellipse cx="{dx - 13:.0f}" cy="{dy - 18:.0f}" rx="9" ry="15" fill="#fff" opacity="0.5"/></g></g>')
        a_bob(k, bid, -12, 1.4 + i * 0.2, phase=i * 0.3, rot=(3 if i % 2 else -3), origin="0 0")
    return out


def wall_train(k, x0, x1, y):
    """little train going back and forth on a track shelf"""
    a, b = sorted((k.X(x0), k.X(x1)))
    tid = k.id("trn")
    wheels = []
    cars = ""
    for i, (dx, c) in enumerate(((0, "#ff5a5f"), (-90, "#3aa8ff"), (-170, "#ffd23a"))):
        if i == 0:
            cars += (f'<g transform="translate({dx} 0)"><rect x="-40" y="-46" width="56" height="34" rx="6" fill="{c}"/><rect x="0" y="-78" width="40" height="66" rx="6" fill="{c}"/>'
                     f'<rect x="7" y="-70" width="26" height="20" rx="4" fill="#bfe6ff"/><rect x="-34" y="-70" width="16" height="26" rx="3" fill="#3a3a4a"/>'
                     f'<path d="M40 -12 L56 -12 L40 -34z" fill="#3a3a4a"/></g>')
        else:
            cars += (f'<g transform="translate({dx} 0)"><rect x="-34" y="-44" width="68" height="32" rx="6" fill="{c}"/><rect x="-26" y="-60" width="52" height="18" rx="4" fill="{mix(c, "#ffffff", 0.4)}"/>'
                     f'<rect x="38" y="-26" width="16" height="5" fill="#5a4a5a"/></g>')
        for wx in (dx - 20, dx + 20):
            wid = k.id("whl")
            wheels.append(wid)
            cars += f'<g transform="translate({wx} -10)"><g id="{wid}"><circle r="11" fill="#3a3a4a"/><rect x="-2" y="-9" width="4" height="18" fill="#c8c8d8"/></g></g>'
    smoke = k.id("smk")
    cars += f'<circle id="{smoke}" cx="-22" cy="-84" r="10" fill="#ffffff" opacity="0.8"/>'
    out = (f'<rect x="{a - 10:.0f}" y="{y}" width="{b - a + 20:.0f}" height="16" rx="6" fill="#c98a5a"/><rect x="{a - 10:.0f}" y="{y + 12}" width="{b - a + 20:.0f}" height="6" fill="#000" opacity="0.08"/>'
           f'<rect x="{a:.0f}" y="{y - 4}" width="{b - a:.0f}" height="5" fill="#8a8aa0"/>'
           + "".join(f'<path d="M{a + 40:.0f} {y + 16} l0 30 l24 -30z M{b - 40:.0f} {y + 16} l0 30 l-24 -30z" fill="#a8743e"/>' for _ in range(1))
           + f'<g transform="translate({a + 190:.0f} {y - 2})"><g id="{tid}">{cars}</g></g>')
    span = b - a - 260

    def go(st, t0, t1):
        d = 4.0
        st.tw(f"#{tid}", {"x": span, "duration": d, "yoyo": True, "repeat": rep(t0, t1, d), "ease": "sine.inOut"}, t0)
        for wid in wheels:
            st.tw(f"#{wid}", {"rotation": 360 * (t1 - t0), "svgOrigin": "0 0", "duration": t1 - t0, "ease": "none"}, t0)
        st.tw(f"#{smoke}", {"y": -50, "scale": 2, "opacity": 0, "transformOrigin": "50% 50%", "duration": 0.9, "repeat": rep(t0, t1, 0.9), "ease": "none"}, t0)
    k.anim(go)
    k.add("mid", out)


def dollhouse(k):
    wins = [(-80, -230), (40, -230), (-80, -130), (40, -130)]
    lit = "#ffd86a" if k.night else "#bfe6ff"
    out = (f'<rect x="-150" y="-280" width="300" height="280" rx="8" fill="#ffd8e8"/><path d="M-176 -270 L0 -400 L176 -270z" fill="#ff7aa0"/>'
           f'<rect x="-150" y="-180" width="300" height="10" fill="#ffb8d0"/><circle cx="0" cy="-320" r="24" fill="#fff"/><circle cx="0" cy="-320" r="16" fill="{lit}"/>'
           + "".join(f'<rect x="{wx}" y="{wy}" width="44" height="56" rx="6" fill="{lit}"/><rect x="{wx - 4}" y="{wy + 54}" width="52" height="8" rx="3" fill="#fff"/><path d="M{wx + 22} {wy} v56 M{wx} {wy + 28} h44" stroke="#fff" stroke-width="4"/>' for wx, wy in wins)
           + '<rect x="-20" y="-78" width="40" height="78" rx="18" fill="#a26bff"/><circle cx="10" cy="-40" r="4" fill="#ffd23a"/>'
           '<g transform="translate(110 -40)"><circle r="14" fill="#4cc85a"/><rect x="-3" y="10" width="6" height="30" fill="#8a6a4a"/></g>')
    return out


def ball_pit(k, w=420):
    hw = w / 2
    out = f'{shadow(hw + 10, 0)}<rect x="{-hw}" y="-120" width="{w}" height="120" rx="40" fill="#3aa8ff"/>'
    ids = []
    for row in range(3):
        for i in range(int(w / 44)):
            bx = -hw + 26 + i * 44 + (row % 2) * 20
            if bx > hw - 20:
                continue
            by = -118 - row * 18 + (6 if i % 2 else 0)
            c = RAINBOW[(i * 3 + row * 2) % 7]
            if row == 2 and i % 3 == 0:
                bid = k.id("pb")
                ids.append(bid)
                out += f'<circle id="{bid}" cx="{bx}" cy="{by}" r="20" fill="{c}"/>'
            else:
                out += f'<circle cx="{bx}" cy="{by}" r="20" fill="{c}"/><circle cx="{bx - 6}" cy="{by - 6}" r="5" fill="#fff" opacity="0.5"/>'
    out += f'<rect x="{-hw}" y="-100" width="{w}" height="100" rx="36" fill="#3aa8ff"/><rect x="{-hw + 20}" y="-90" width="{w - 40}" height="14" rx="7" fill="#fff" opacity="0.35"/>'
    out += "".join(f'<path d="{star_d(sx, -44, 14)}" fill="#ffd23a"/>' for sx in range(int(-hw + 50), int(hw - 30), 80))

    def jig(st, t0, t1, ids=ids):
        for i, bid in enumerate(ids):
            st.tw(f"#{bid}", {"y": -14, "duration": 0.5, "yoyo": True, "repeat": rep(t0, t1, 0.5), "ease": "sine.inOut"}, t0 + i * 0.27)
    k.anim(jig)
    return out


def slide(k):
    """indoor slide: ladder on the left, chute down to the right (local origin = foot of the ladder)"""
    return (f'<rect x="-20" y="-330" width="14" height="330" fill="#ff9a3a"/><rect x="60" y="-330" width="14" height="330" fill="#ff9a3a"/>'
            + "".join(f'<rect x="-20" y="{-40 - i * 50}" width="94" height="10" rx="4" fill="#ffb02a"/>' for i in range(6))
            + '<rect x="-30" y="-346" width="120" height="22" rx="8" fill="#ff5a5f"/><path d="M-30 -346 L-30 -400 M90 -346 L90 -400 M-30 -396 L90 -396" stroke="#ff5a5f" stroke-width="10" stroke-linecap="round" fill="none"/>'
            '<path d="M70 -336 Q180 -330 230 -200 Q270 -100 360 -90 L360 -60 Q250 -64 206 -180 Q170 -296 70 -306z" fill="#4cc85a"/>'
            '<path d="M76 -330 Q176 -324 222 -200" stroke="#fff" stroke-width="5" opacity="0.4" fill="none"/>')


@bgkit.theme("playroom", times=bgkit.TIMES, weathers=("clear", "rain", "snow"), arrangements=2, kind="indoor")
def playroom(k):
    if k.arr == 0:
        room(k, FY, ("#ffe6ef", "#ffd4e2"), "dots", "#ffffff", 0.6, sp=90, floor="boards", fcol=("#f0c890", "#dca870"))
        bunting(k, 40, 1880, 40, 40)
        window(k, 960, 190, 380, 300, curtain="#ffd23a", view="garden")
        frame_pic(k, 250, 380, 120, 90, "family", "#7ad0c0", 3)
        frame_pic(k, 530, 330, 90, 110, "house", "#ff8a8a", -3)
        mobile(k, 1430, 130, ("cloud", "plane", "cloud"), w=160)
        sconce(k, 1450, 520, "#ffe08a")
        k.add("props", rug(k, 960, 968, 840, 140, ["#ffe14a", "#7ad0c0", "#ff9ac0"], "rect"))
        k.add("props", P(k, 250, 955, toy_shelves(k, 440, 330, 2, "#ffffff", "#ff9ab0") + f'<g transform="translate(-130 -338)">{toy("rocket", "#ff5a5f", 1.2)}</g>'
                         f'<g transform="translate(20 -338)">{teddy(k, "#c98a4a", 0.6)}</g><g transform="translate(140 -338)">{toy("drum", "#3aa8ff", 1.2)}</g>', flip=True))
        k.add("props", P(k, 1710, 955, teepee(k), flip=True))
        k.add("props", P(k, 1480, 975, rocking_horse(k), 0.9, flip=True))
        k.add("props", P(k, 640, 985, toy("blocks", "#ffffff", 0.9)))
        k.add("props", P(k, 1290, 990, spinning_top(k)))
        k.add("props", P(k, 1850, 1010, toy("ball", "#4cc85a", 1.3)))
    else:
        room(k, FY, ("#e4fbf2", "#cff2e4"), "stars", "#ffd23a", 0.45, sp=110, floor="tiles", fcol=("#fff1d0", "#f8e0b0", "#ffd6a0"))
        # rainbow painted on the wall around the window
        X = k.X(960)
        k.add("far", "".join(f'<path d="M{X - r:.0f} 560 A{r} {r} 0 0 1 {X + r:.0f} 560" fill="none" stroke="{c}" stroke-width="30" opacity="0.8"/>'
                             for r, c in zip(range(390, 210, -30), RAINBOW[:6])))
        k.add("far", "".join(_cloud(X + sgn * 380, 570, 0.7, "#ffffff", "#e8f2ff") for sgn in (-1, 1)))
        window(k, 960, 260, 320, 240, curtain=None, view="town")
        wall_train(k, 560, 1360, 650)
        k.add("props", P(k, 70, 955, slide(k), flip=True))
        k.add("props", P(k, 330, 960, ball_pit(k, 380), flip=True))
        k.add("props", P(k, 1660, 955, f'{shadow(190, 0)}<rect x="-190" y="-110" width="380" height="110" rx="12" fill="#c98a5a"/><rect x="-200" y="-124" width="400" height="22" rx="8" fill="#b07a4a"/>'
                         f'<g transform="translate(0 -124)">{dollhouse(k)}</g>', flip=True))
        if k.night:
            glow(k, k.X(1660), 955 - 124 - 200, 260, a=0.35)
        k.add("props", balloons(k, 1790, 900, 3))
        k.add("props", P(k, 1440, 960, toy_chest(k, "#ff7ac6", 140) + f'<g transform="translate(-30 -112)">{toy("ball", "#ffd23a", 0.8)}</g><g transform="translate(30 -112)">{toy("car", "#3aa8ff", 0.7)}</g>'))
        k.add("props", P(k, 960, 990, '<ellipse cx="0" cy="0" rx="300" ry="40" fill="#ffffff" opacity="0.6"/><ellipse cx="0" cy="-2" rx="270" ry="30" fill="#a8e8dc"/>'))
        pendant(k, 1660, 150, "#ff9ac0", 0.8, cone=False)
    finish(k)


# ============================================================================================ TOY SHOP
def shop_sign(k, x, y, word, col="#ff5a7a", w=360):
    X = k.X(x)
    sid = k.id("sgn")
    out = (f'<g transform="translate({X:.0f} {y})"><path d="M{-w * 0.3:.0f} -60 L0 -110 L{w * 0.3:.0f} -60" stroke="#8a7a6a" stroke-width="3" fill="none"/><circle cx="0" cy="-110" r="6" fill="#8a7a6a"/>'
           f'<g id="{sid}"><rect x="{-w / 2 + 6}" y="-54" width="{w}" height="104" rx="26" fill="#2a1a3a" opacity="0.1"/><rect x="{-w / 2}" y="-60" width="{w}" height="104" rx="26" fill="{col}"/>'
           f'<rect x="{-w / 2 + 10}" y="-50" width="{w - 20}" height="84" rx="20" fill="none" stroke="#ffffff" stroke-width="4" stroke-dasharray="14 10"/>'
           f'{txt(0, 12, word, 58, "#ffffff")}</g></g>')
    a_sway(k, sid, 1.5, "0 -60", 2.4)
    k.add("mid", out)


def register(k):
    """generic till; drawer pops out now and then"""
    did = k.id("drw")
    return (f'<rect x="-70" y="-30" width="140" height="30" rx="6" fill="#5a6a8a"/><g id="{did}"><rect x="-64" y="-24" width="128" height="20" rx="4" fill="#7a8aaa"/></g>'
            f'<path d="M-70 -30 L-56 -100 L56 -100 L70 -30z" fill="#7a8aaa"/>'
            + "".join(f'<rect x="{-44 + i * 22}" y="{-86 + j * 18}" width="16" height="12" rx="3" fill="{["#ffffff", "#ffd23a", "#ff9ac0"][(i + j) % 3]}"/>' for i in range(4) for j in range(3))
            + '<rect x="-36" y="-140" width="72" height="36" rx="6" fill="#3a4a6a"/><rect x="-28" y="-132" width="56" height="20" rx="3" fill="#8affb0"/>')


def pinwheel(k, c=RAINBOW):
    pid = k.id("pw")
    blades = "".join(f'<path d="M0 0 L0 -40 Q30 -30 0 0z" fill="{c[i % len(c)]}" transform="rotate({i * 90})"/>' for i in range(4))
    k.anim(lambda st, t0, t1: st.tw(f"#{pid}", {"rotation": 400 * (t1 - t0), "svgOrigin": "0 0", "duration": t1 - t0, "ease": "none"}, t0))
    return f'<rect x="-3" y="0" width="6" height="110" fill="#c98a5a"/><g id="{pid}">{blades}</g><circle r="6" fill="#ffffff"/>'


def jack_in_box(k):
    jid = k.id("jb")
    out = (f'<g id="{jid}"><path d="M-14 -40 q20 -10 0 -20 q-20 -10 0 -20 q20 -10 0 -20" stroke="#8a8aa0" stroke-width="6" fill="none"/>'
           f'<circle cx="0" cy="-114" r="26" fill="#ffd8b8"/><path d="M-26 -126 L-40 -150 L-12 -136 L0 -164 L12 -136 L40 -150 L26 -126z" fill="#a26bff"/>'
           f'<circle cx="-9" cy="-116" r="3.5" fill="#222"/><circle cx="9" cy="-116" r="3.5" fill="#222"/><circle cx="0" cy="-106" r="6" fill="#ff5a5f"/>'
           f'<path d="M-10 -98 Q0 -92 10 -98" stroke="#c84a4a" stroke-width="2.5" fill="none"/></g>'
           f'<rect x="-40" y="-70" width="80" height="70" rx="8" fill="#ff5a5f"/><path d="{star_d(0, -36, 18)}" fill="#ffd23a"/><rect x="-44" y="-76" width="88" height="12" rx="4" fill="#ffb02a"/>'
           f'<rect x="38" y="-44" width="20" height="6" fill="#8a8aa0"/><circle cx="60" cy="-41" r="7" fill="#ffd23a"/>')

    def pop(st, t0, t1):
        st.tw(f"#{jid}", {"y": 0, "scaleY": 0.2, "svgOrigin": "0 -40"}, t0, "set")
        t = t0 + 0.4
        while t < t1:
            st.tw(f"#{jid}", {"y": 0, "scaleY": 1, "svgOrigin": "0 -40", "duration": 0.35, "ease": "back.out(3)"}, t)
            st.tw(f"#{jid}", {"y": 0, "scaleY": 0.2, "svgOrigin": "0 -40", "duration": 0.3, "ease": "power2.in"}, t + 1.8)
            t += 2.8
    k.anim(pop)
    return out


def kite(k, x, y, col="#ff5a7a", col2="#ffd23a"):
    X = k.X(x)
    kid = k.id("kt")
    tail = "".join(f'<path d="M{-6 + (i % 2) * 12} {90 + i * 30} l12 -8 l0 16z" fill="{RAINBOW[i]}"/>' for i in range(5))
    out = (f'<g transform="translate({X:.0f} 0)"><rect x="-1.5" y="0" width="3" height="{y - 70}" fill="#b0a0c0"/><g transform="translate(0 {y})"><g id="{kid}">'
           f'<path d="M0 -80 L56 0 L0 90 L-56 0z" fill="{col}"/><path d="M0 -80 L0 90 M-56 0 L56 0" stroke="{col2}" stroke-width="5"/>'
           f'<path d="M0 -80 L56 0 L0 0z" fill="#ffffff" opacity="0.25"/><path d="M0 90 Q-14 130 6 170 Q-10 210 4 240" stroke="#8a7a6a" stroke-width="2.5" fill="none"/>{tail}</g></g></g>')
    a_sway(k, kid, 7, "0 -80", 2.2 + k.rnd.random())
    k.add("mid", out)


def toy_plane(k, x, L=230):
    X = k.X(x)
    pid = k.id("tpl")
    prop = k.id("prp")
    out = (f'<g transform="translate({X:.0f} 0)"><g id="{pid}"><rect x="-1.5" y="0" width="3" height="{L}" fill="#b0a0c0"/>'
           f'<g transform="translate(0 {L + 20})"><ellipse rx="70" ry="20" fill="#ff5a5f"/><path d="M-20 -10 L-40 -60 L0 -60 L14 -10z" fill="#3aa8ff"/><path d="M-20 10 L-40 40 L0 40 L10 10z" fill="#2a8ad8"/>'
           f'<path d="M-62 -4 L-84 -40 L-60 -40 L-46 -8z" fill="#3aa8ff"/><ellipse cx="30" cy="-6" rx="18" ry="10" fill="#bfe6ff"/>'
           f'<g transform="translate(72 0)"><g id="{prop}"><rect x="-4" y="-30" width="8" height="60" rx="4" fill="#5a4a6a"/></g><circle r="6" fill="#ffd23a"/></g></g></g></g>')
    a_sway(k, pid, 12, "0 0", 1.8)
    k.anim(lambda st, t0, t1: st.tw(f"#{prop}", {"scaleY": 0.15, "svgOrigin": "0 0", "duration": 0.07, "yoyo": True, "repeat": rep(t0, t1, 0.07), "ease": "none"}, t0))
    k.add("mid", out)


def shop_counter(k, w=440, h=240, col="#ff9ab0", top="#fff4e0"):
    hw = w / 2
    return (f'{shadow(hw + 10, 0)}<rect x="{-hw}" y="{-h}" width="{w}" height="{h}" rx="12" fill="{col}"/>'
            + "".join(f'<rect x="{-hw + 18 + i * (w - 36) / 3:.0f}" y="{-h + 30}" width="{(w - 36) / 3 - 14:.0f}" height="{h - 60}" rx="10" fill="{mix(col, "#ffffff", 0.2)}"/>' for i in range(3))
            + "".join(f'<path d="{star_d(-hw + 18 + (i + 0.5) * (w - 36) / 3 - 7, -h / 2, 16)}" fill="#ffffff" opacity="0.8"/>' for i in range(3))
            + f'<rect x="{-hw - 14}" y="{-h - 22}" width="{w + 28}" height="26" rx="10" fill="{top}"/><rect x="{-hw - 14}" y="{-h + 2}" width="{w + 28}" height="8" fill="#000" opacity="0.08"/>')


@bgkit.theme("toy_shop", times=bgkit.TIMES, weathers=("clear", "rain", "snow"), arrangements=2, kind="indoor")
def toy_shop(k):
    if k.arr == 0:
        room(k, FY, ("#fff0d8", "#ffe2b8"), "stripes", "#ffd0a0", 0.5, sp=100, floor="tiles", fcol=("#fff4ec", "#ffe8da", "#ffc8b8"))
        shop_sign(k, 960, 130, "TOYS", "#ff5a7a", 300)
        window(k, 960, 240, 480, 270, curtain=None, valance="#ff6f6f", view="town",
               sill_items=f'<g transform="translate(90 0)">{toy("teddy", "#c98a4a", 0.9)}</g><g transform="translate(240 0)">{toy("robot", "#ffb02a", 0.8)}</g><g transform="translate(390 0)">{toy("car", "#3aa8ff", 0.9)}</g>')
        k.add("props", P(k, 240, 955, toy_shelves(k, 440, 600, 4, "#ffffff", "#ff9a3a"), flip=True))
        wall_shelf(k, 1650, 330, 420, "".join(f'<g transform="translate({-160 + i * 80} 0)">{toy("box", RAINBOW[i], 0.9)}</g>' for i in range(5)), "#c98a5a")
        wall_shelf(k, 1650, 500, 420, "".join(f'<g transform="translate({-150 + i * 100} 0)">{toy(kd, c, 0.9)}</g>' for i, (kd, c) in enumerate((("gift", "#ff5a5f"), ("doll", "#ff7ac6"), ("gift", "#4cc85a"), ("duck", "#ffd23a")))), "#c98a5a")
        cnt = shop_counter(k, 440, 240) + f'<g transform="translate(-120 -262)">{register(k)}</g>' + f'<g transform="translate(40 -262)">{jack_in_box(k)}</g>'
        cnt += f'<g transform="translate(160 -262)"><rect x="-26" y="-50" width="52" height="50" rx="10" fill="#bfe6ff" opacity="0.8"/>{pinwheel(k)}</g>'
        k.add("props", P(k, 1660, 955, cnt))
        k.add("props", balloons(k, 1430, 715, 3))
        toy_plane(k, 1390, 150)
        k.add("props", P(k, 590, 990, toy("ball", "#3aa8ff", 1.2)))
        k.add("props", P(k, 960, 990, '<rect x="-220" y="-24" width="440" height="48" rx="22" fill="#ff8a8a"/><rect x="-200" y="-14" width="400" height="28" rx="14" fill="none" stroke="#fff" stroke-width="4" stroke-dasharray="14 10"/>'))
    else:
        room(k, FY, ("#e8f0ff", "#d4e0ff"), "dots", "#ffffff", 0.6, sp=90, floor="boards", fcol=("#e7b47c", "#cf9358"), wainscot="#ffb8a0", w_h=150)
        shop_sign(k, 960, 120, "TOY SHOP", "#3aa8ff", 400)
        window(k, 960, 220, 520, 290, shape="arch", curtain=None, view="town", panes=True,
               sill_items=f'<g transform="translate(130 0)">{toy("rocket", "#ff5a5f", 1.0)}</g><g transform="translate(260 0)">{toy("doll", "#a26bff", 1.0)}</g><g transform="translate(390 0)">{toy("train", "#4cc85a", 0.9)}</g>')
        kite(k, 600, 300, "#ff5a7a", "#ffd23a")
        kite(k, 1320, 260, "#3aa8ff", "#ffffff")
        k.add("props", P(k, 170, 955, teddy(k, "#c98a4a", 2.3), flip=True))
        k.add("props", balloons(k, 300, 640, 2, ("#ff7ac6", "#ffd23a")))
        k.add("props", P(k, 420, 955, toy_shelves(k, 200, 260, 2, "#ffffff", "#4cc85a", start=4), flip=True))
        k.add("props", P(k, 1700, 955, toy_shelves(k, 420, 620, 4, "#ffffff", "#3aa8ff", start=2), flip=True))
        # robot on top of the shelves waving
        rid = k.id("rarm")
        rob = (f'<g transform="scale(1.4)">{toy("robot", "#ff5a5f")}<g transform="translate(24 -56)"><g id="{rid}"><rect x="0" y="-6" width="34" height="12" rx="6" fill="#9aaabf"/>'
               f'<circle cx="38" cy="0" r="8" fill="#b8c4d4"/></g></g><rect x="-36" y="-62" width="12" height="30" rx="6" fill="#9aaabf"/></g>')
        k.add("props", P(k, 1620, 955 - 628, rob, flip=True))
        k.anim(lambda st, t0, t1: (st.tw(f"#{rid}", {"rotation": 20, "svgOrigin": "0 0"}, t0, "set"),
                                   st.tw(f"#{rid}", {"rotation": -50, "svgOrigin": "0 0", "duration": 0.4, "yoyo": True, "repeat": rep(t0, t1, 0.4), "ease": "sine.inOut"}, t0)))
        k.add("props", P(k, 1800, 955 - 628, toy("ball", "#ffd23a", 1.1)))
        k.add("props", P(k, 1320, 990, spinning_top(k, "#3aa8ff", "#ffd23a")))
        k.add("props", P(k, 640, 990, toy("car", "#ff5a5f", 1.3), flip=True))
    finish(k)


# ============================================================================================ BAKERY
def cupcake(c="#ff9ac0", s=1.0):
    return (f'<g transform="scale({s})"><path d="M-22 0 L-28 -34 L28 -34 L22 0z" fill="#ffb02a"/><path d="M-16 0 L-20 -34 M0 0 L0 -34 M16 0 L20 -34" stroke="#e8902a" stroke-width="3"/>'
            f'<path d="M-32 -34 Q-34 -60 -10 -62 Q0 -80 14 -62 Q34 -60 32 -34z" fill="{c}"/><circle cx="2" cy="-74" r="7" fill="#ff3b4a"/>'
            + "".join(f'<rect x="{dx}" y="{dy}" width="6" height="3" rx="1.5" fill="{cc}" transform="rotate({dx * 7} {dx} {dy})"/>' for dx, dy, cc in ((-18, -46, "#3aa8ff"), (8, -50, "#ffd23a"), (-4, -40, "#4cc85a"), (18, -42, "#fff")))
            + '</g>')


def donut(c="#ff7ac6", s=1.0):
    return (f'<g transform="scale({s})"><ellipse cx="0" cy="-16" rx="32" ry="16" fill="#e8a060"/><path d="M-30 -18 Q-30 -34 0 -34 Q30 -34 30 -18 Q20 -10 0 -12 Q-20 -10 -30 -18z" fill="{c}"/>'
            f'<ellipse cx="0" cy="-22" rx="9" ry="4" fill="#c07040"/>'
            + "".join(f'<rect x="{dx}" y="{dy}" width="6" height="3" rx="1.5" fill="{cc}"/>' for dx, dy, cc in ((-20, -28, "#fff"), (12, -30, "#ffd23a"), (-6, -32, "#3aa8ff"), (20, -22, "#4cc85a")))
            + '</g>')


def loaf(kind="bread", s=1.0):
    if kind == "baguette":
        b = '<rect x="-70" y="-24" width="140" height="24" rx="12" fill="#e8a050"/>' + "".join(f'<path d="M{x} -20 l14 -4" stroke="#fff0c8" stroke-width="4" stroke-linecap="round"/>' for x in (-50, -20, 10, 40))
    elif kind == "croissant":
        b = '<path d="M-44 0 Q-50 -30 -20 -36 Q0 -44 20 -36 Q50 -30 44 0 Q30 -14 0 -16 Q-30 -14 -44 0z" fill="#f0b050"/><path d="M-20 -34 L-14 -16 M0 -40 L0 -16 M20 -34 L14 -16" stroke="#d08a30" stroke-width="4"/>'
    else:
        b = '<path d="M-46 0 Q-50 -50 0 -50 Q50 -50 46 0z" fill="#e8a050"/><path d="M-24 -40 l10 14 M0 -46 l10 16 M24 -40 l8 14" stroke="#fff0c8" stroke-width="5" stroke-linecap="round"/>'
    return f'<g transform="scale({s})">{b}</g>'


def layer_cake(k, candles=0, cols=("#ffb8d8", "#fff4f8")):
    out = (f'<rect x="-90" y="-10" width="180" height="10" rx="5" fill="#ffffff"/><rect x="-80" y="-80" width="160" height="72" rx="14" fill="{cols[0]}"/>'
           f'<rect x="-56" y="-140" width="112" height="62" rx="12" fill="{cols[1]}"/>'
           f'<path d="M-80 -70 Q-70 -56 -60 -70 Q-50 -56 -40 -70 Q-30 -56 -20 -70 Q-10 -56 0 -70 Q10 -56 20 -70 Q30 -56 40 -70 Q50 -56 60 -70 Q70 -56 80 -70 L80 -80 L-80 -80z" fill="#ffffff"/>'
           + "".join(f'<circle cx="{x}" cy="-30" r="7" fill="#ff5a7a"/>' for x in (-50, -16, 18, 52)))
    for i in range(candles):
        cx = -36 + i * 24
        fid = k.id("cf")
        out += (f'<rect x="{cx - 4}" y="-176" width="8" height="36" rx="3" fill="{RAINBOW[i % 7]}"/>'
                f'<g transform="translate({cx} -176)"><g id="{fid}"><path d="M0 -24 Q10 -10 0 0 Q-10 -10 0 -24z" fill="#ffb02a"/><path d="M0 -14 Q4 -6 0 -2 Q-4 -6 0 -14z" fill="#fff6a0"/></g></g>')
        a_pulse(k, fid, {"scaleY": 1.3, "scaleX": 0.8, "svgOrigin": "0 0"}, 0.13 + i * 0.02)
    if not candles:
        out += '<circle cx="0" cy="-150" r="12" fill="#ff3b4a"/><path d="M0 -162 q4 -10 10 -12" stroke="#4a8a3a" stroke-width="3" fill="none"/>'
    return out


def display_case(k, w=460, base="#c98a5a"):
    """bakery counter with a glass case of cakes; origin bottom centre"""
    hw = w / 2
    out = (f'{shadow(hw + 10, 0)}<rect x="{-hw}" y="-170" width="{w}" height="170" rx="12" fill="{base}"/>'
           + "".join(f'<rect x="{-hw + 16 + i * (w - 32) / 4:.0f}" y="-150" width="{(w - 32) / 4 - 12:.0f}" height="130" rx="10" fill="{mix(base, "#ffffff", 0.15)}"/>' for i in range(4))
           + f'<rect x="{-hw - 10}" y="-186" width="{w + 20}" height="20" rx="8" fill="#fff4e0"/>'
           f'<rect x="{-hw + 6}" y="-340" width="{w - 12}" height="156" rx="16" fill="#dff4ff" opacity="0.55"/>'
           f'<rect x="{-hw + 6}" y="-266" width="{w - 12}" height="8" fill="#ffffff" opacity="0.9"/>')
    for i in range(5):
        out += f'<g transform="translate({-hw + 50 + i * (w - 100) / 4:.0f} -266)">{cupcake(RAINBOW[(i * 2) % 7] if i % 2 else "#ff9ac0", 0.75)}</g>'
    for i in range(5):
        out += f'<g transform="translate({-hw + 50 + i * (w - 100) / 4:.0f} -190)">{donut(["#ff7ac6", "#8a5a3a", "#ffd23a", "#a8e0ff", "#ff7ac6"][i], 0.9)}</g>'
    out += (f'<rect x="{-hw + 6}" y="-340" width="{w - 12}" height="156" rx="16" fill="none" stroke="#ffffff" stroke-width="6"/>'
            f'<path d="M{-hw + 40} -330 L{-hw + 90} -196 M{-hw + 70} -330 L{-hw + 110} -230" stroke="#ffffff" stroke-width="10" opacity="0.4" stroke-linecap="round"/>'
            f'<rect x="{-hw}" y="-352" width="{w}" height="16" rx="8" fill="{base}"/>')
    return out


def brick_oven(k, w=400):
    hw = w / 2
    fl = [k.id("of") for _ in range(2)]
    gid = k.id("og")
    k.defs_add(rgo(gid, [(0, "#ffb050", 0.85), (1, "#ff8a2a", 0)]))
    out = (f'{shadow(hw + 10, 0)}<rect x="{-hw}" y="-220" width="{w}" height="220" rx="10" fill="#d8bca4"/>'
           + "".join(f'<rect x="{x_}" y="{y_}" width="58" height="26" rx="5" fill="#c8a890" opacity="0.7"/>' for y_ in range(-206, -20, 36) for x_ in range(int(-hw + 12 + (y_ // 36 % 2) * 30), int(hw - 50), 66))
           + f'<path d="M{-hw + 20} -220 Q{-hw + 20} -480 0 -490 Q{hw - 20} -480 {hw - 20} -220z" fill="#e8705a"/>'
           + "".join(f'<path d="M{-hw + 20 + i * 40} -220 Q{-hw + 30 + i * 36} -{400 + (i % 2) * 40} {-60 + i * 30} -480" stroke="#d05a48" stroke-width="5" fill="none" opacity="0.5"/>' for i in range(4))
           + f'<path d="M-110 -220 L-110 -300 Q-110 -380 0 -380 Q110 -380 110 -300 L110 -220z" fill="#3a2a3a"/>'
           f'<circle cx="0" cy="-270" r="130" fill="url(#{gid})"/>'
           f'<g transform="translate(0 -232)"><g id="{fl[0]}"><path d="M-60 0 Q-70 -50 -30 -80 Q-20 -40 0 -60 Q10 -100 40 -110 Q30 -60 60 -40 Q70 -20 60 0z" fill="#ff8a2a"/></g>'
           f'<g id="{fl[1]}"><path d="M-30 0 Q-34 -30 -10 -50 Q0 -30 10 -36 Q20 -60 30 -60 Q36 -20 30 0z" fill="#ffe08a"/></g></g>'
           f'<rect x="-130" y="-232" width="260" height="20" rx="8" fill="#c8a890"/>'
           f'<rect x="-30" y="-560" width="60" height="80" fill="#c8a890"/><rect x="-36" y="-570" width="72" height="16" rx="6" fill="#b8987e"/>'
           f'<g transform="translate({-hw + 60} -230)">{loaf("bread", 0.8)}</g><g transform="translate({hw - 60} -230)">{loaf("bread", 0.8)}</g>')
    for i, f in enumerate(fl):
        a_pulse(k, f, {"scaleY": 1.2, "scaleX": 0.9, "svgOrigin": "0 0"}, 0.24 + i * 0.08)
    return out


def bread_rack(k, w=360, h=560):
    hw = w / 2
    out = f'{shadow(hw + 10, 0)}<rect x="{-hw}" y="{-h}" width="22" height="{h}" rx="6" fill="#a8743e"/><rect x="{hw - 22}" y="{-h}" width="22" height="{h}" rx="6" fill="#a8743e"/>'
    kinds = (("baguette", "baguette"), ("bread", "bread"), ("croissant", "croissant"), ("bread", "croissant"))
    for i in range(4):
        y = -h + 120 + i * 130
        out += f'<rect x="{-hw}" y="{y}" width="{w}" height="14" rx="6" fill="#c98a5a"/>'
        out += f'<path d="M{-hw + 30} {y} L{-hw + 40} {y - 50} L{hw - 40} {y - 50} L{hw - 30} {y}z" fill="#e8c890"/>'
        out += "".join(f'<path d="M{-hw + 40 + j * 30} {y - 46} L{-hw + 34 + j * 30} {y - 4}" stroke="#d8b070" stroke-width="3"/>' for j in range(int((w - 80) / 30) + 1))
        a, b = kinds[i]
        out += f'<g transform="translate(-70 {y - 40})">{loaf(a, 0.8)}</g><g transform="translate(70 {y - 40})">{loaf(b, 0.8)}</g>'
    out += f'<rect x="{-hw - 10}" y="{-h - 16}" width="{w + 20}" height="20" rx="8" fill="#b07a4a"/>'
    return out


def menu_board(k, x, y, items=(("cupcake", "2"), ("donut", "1"), ("bread", "3"))):
    X = k.X(x)
    out = f'<g transform="translate({X:.0f} {y})"><rect x="-160" y="-110" width="320" height="220" rx="14" fill="#c98a5a"/><rect x="-146" y="-96" width="292" height="192" rx="8" fill="#3a4a4a"/>'
    for i, (kind, price) in enumerate(items):
        yy = -50 + i * 60
        pic = cupcake("#ff9ac0", 0.5) if kind == "cupcake" else (donut("#ff7ac6", 0.7) if kind == "donut" else loaf("bread", 0.55))
        out += f'<g transform="translate(-90 {yy + 22})">{pic}</g><path d="M-50 {yy} L60 {yy}" stroke="#ffffff" stroke-width="3" stroke-dasharray="6 8" opacity="0.6"/>{txt(100, yy + 16, price, 44, "#ffe98a")}'
    out += '</g>'
    k.add("mid", out)


def hanging_sign(k, x, y, kind="cupcake"):
    """sign on a bracket sticking out of the wall, swinging"""
    X = k.X(x)
    sid = k.id("hs")
    pic = cupcake("#ff9ac0", 1.3) if kind == "cupcake" else loaf("bread", 1.2)
    out = (f'<g transform="translate({X:.0f} {y})"><rect x="-90" y="-8" width="180" height="12" rx="6" fill="#5a4a6a"/><path d="M-90 -2 L-60 -40" stroke="#5a4a6a" stroke-width="6"/>'
           f'<g id="{sid}"><path d="M-50 4 L-50 30 M50 4 L50 30" stroke="#5a4a6a" stroke-width="3"/><circle cx="0" cy="90" r="64" fill="#fff4e0" stroke="#ff9ab0" stroke-width="10"/>'
           f'<g transform="translate(0 130)">{pic}</g></g></g>')
    a_sway(k, sid, 4, "0 0", 2.0)
    k.add("mid", out)


@bgkit.theme("bakery", times=bgkit.TIMES, weathers=("clear", "rain", "snow"), arrangements=2, kind="indoor")
def bakery(k):
    if k.arr == 0:
        room(k, FY, ("#fff3e6", "#ffe4cc"), "stripes", "#ffc8d0", 0.55, sp=90, wainscot="#ff9ab0", w_h=170, floor="tiles", fcol=("#fff6ee", "#f8e8dc", "#e8c0a8"))
        shop_sign(k, 960, 120, "BAKERY", "#ff8aa0", 360)
        window(k, 960, 230, 400, 260, curtain=None, valance="#ff8aa0", view="town",
               sill_items=f'<g transform="translate(100 0)">{layer_cake(k)}</g><g transform="translate(300 0)">{cupcake("#a8e0ff", 1.0)}</g>')
        wall_shelf(k, 560, 430, 220, f'<g transform="translate(-50 0)">{loaf("bread", 0.9)}</g><g transform="translate(50 0)">{loaf("croissant", 0.9)}</g>', "#c98a5a")
        wall_shelf(k, 560, 600, 220, f'<g transform="translate(0 0)">{loaf("baguette", 1.0)}</g>', "#c98a5a")
        menu_board(k, 1650, 330)
        pendant(k, 640, 110, "#ff8aa0", 0.8)
        pendant(k, 1280, 110, "#ff8aa0", 0.8)
        k.add("props", P(k, 1650, 955, display_case(k, 460) + f'<g transform="translate(-120 -352)">{layer_cake(k, 0, ("#ffd27a", "#fff8e8"))}</g>'
                         f'<g transform="translate(90 -352)"><rect x="-60" y="-12" width="120" height="12" rx="6" fill="#c8d4e2"/>{loaf("bread", 0.7)}</g>'))
        k.add("props", steam(k, 1740, 580, 2, 0.6))
        k.add("props", P(k, 250, 955, brick_oven(k), flip=True))
        k.add("props", steam(k, 110, 690, 2, 0.55) + steam(k, 390, 690, 2, 0.55))
        if k.night:
            glow(k, k.X(250), 700, 260, "#ffa04a", 0.45)
        k.add("props", P(k, 960, 990, '<rect x="-180" y="-24" width="360" height="48" rx="22" fill="#ffb8c8"/><rect x="-160" y="-14" width="320" height="28" rx="14" fill="none" stroke="#fff" stroke-width="4" stroke-dasharray="14 10"/>'))
    else:
        room(k, FY, ("#e8faf4", "#d2f2e6"), "dots", "#ffffff", 0.7, sp=90, wainscot="#ffffff", w_h=260, w_pat="subway", w_pc="#bfe0d6", floor="boards", fcol=("#e0aa74", "#c48c58"))
        window(k, 960, 200, 460, 300, curtain=None, valance="#4cc85a", view="garden")
        hanging_sign(k, 1420, 210, "cupcake")
        pendant(k, 640, 130, "#ffd23a", 0.8)
        pendant(k, 1280, 130, "#ffd23a", 0.8)
        k.add("props", P(k, 290, 955, display_case(k, 460, "#7ad0c0") + f'<g transform="translate(0 -352)">{layer_cake(k, 4)}</g>', flip=True))
        if k.night:
            glow(k, k.X(290), 955 - 540, 160, "#ffc060", 0.5)
        k.add("props", P(k, 1700, 955, bread_rack(k), flip=True))
        k.add("props", steam(k, 1630, 600, 2, 0.5) + steam(k, 1770, 860, 2, 0.5))
        wall_clock(k, 1700, 240, 54, rim="#4cc85a")
        k.add("props", P(k, 1440, 990, '<path d="M-60 0 L-50 -80 L50 -80 L60 0z" fill="#c98a5a"/><path d="M-50 -80 Q0 -150 50 -80" stroke="#a8743e" stroke-width="8" fill="none"/>'
                         f'<g transform="translate(-20 -80)">{loaf("baguette", 0.6)}</g><g transform="translate(20 -82)">{loaf("bread", 0.6)}</g>'))
        k.add("props", rug(k, 960, 968, 700, 120, ["#7ad0c0", "#bff0e0", "#ffffff"], "rect"))
    finish(k)


# ============================================================================================ DOCTOR'S OFFICE
def exam_bed(k, w=420):
    hw = w / 2
    return (f'{shadow(hw + 10, 0)}<rect x="{-hw + 30}" y="-200" width="16" height="200" fill="#9aaabf"/><rect x="{hw - 46}" y="-200" width="16" height="200" fill="#9aaabf"/>'
            f'<rect x="{-hw + 20}" y="-60" width="{w - 40}" height="12" rx="6" fill="#9aaabf"/>'
            f'<rect x="{-hw}" y="-250" width="{w}" height="64" rx="22" fill="#7ad0c0"/><rect x="{-hw}" y="-250" width="{w}" height="18" rx="9" fill="#ffffff" opacity="0.3"/>'
            f'<path d="M{-hw + 70} -256 L{hw - 10} -256 L{hw - 10} -232 L{-hw + 70} -232z" fill="#ffffff" opacity="0.9"/>'
            f'<path d="M{-hw} -250 L{-hw} -300 Q{-hw} -330 {-hw + 40} -320 L{-hw + 90} -250z" fill="#7ad0c0"/>'
            f'<ellipse cx="{-hw + 60}" cy="-268" rx="50" ry="20" fill="#ffffff"/>'
            f'<rect x="{hw - 16}" y="-262" width="30" height="50" rx="12" fill="#e8eef6"/>'
            f'<g transform="translate({hw - 60} 0)"><rect x="-50" y="-70" width="100" height="70" rx="8" fill="#ffffff"/><rect x="-50" y="-36" width="100" height="6" fill="#e2e8f0"/></g>')


def heart_monitor(k):
    """screen with a running heartbeat line"""
    cl = k.id("ecg")
    lid = k.id("ecgl")
    k.defs_add(f'<clipPath id="{cl}"><rect x="-90" y="-150" width="180" height="110" rx="8"/></clipPath>')
    beat = ""
    for i in range(6):
        x = -90 + i * 60
        beat += f"L{x} -95 L{x + 18} -95 L{x + 24} -125 L{x + 32} -70 L{x + 38} -100 L{x + 44} -95 L{x + 60} -95 "
    out = (f'<rect x="-10" y="-30" width="20" height="30" fill="#8a8aa0"/><rect x="-50" y="-8" width="100" height="10" rx="5" fill="#8a8aa0"/>'
           f'<rect x="-104" y="-164" width="208" height="138" rx="14" fill="#5a6a8a"/><rect x="-90" y="-150" width="180" height="110" rx="8" fill="#1e3a4a"/>'
           f'<g clip-path="url(#{cl})"><g id="{lid}"><path d="M-90 -95 {beat}" fill="none" stroke="#5aff9a" stroke-width="4" stroke-linejoin="round"/></g></g>'
           f'<path d="{heart_d(70, -136, 8)}" fill="#ff5a7a"/>')
    k.anim(lambda st, t0, t1: st.tw(f"#{lid}", {"x": -120, "duration": 1.2, "repeat": rep(t0, t1, 1.2), "ease": "none"}, t0))
    return out


def lolly_jar():
    return ('<rect x="-30" y="-70" width="60" height="70" rx="14" fill="#e8f6ff" opacity="0.8"/><rect x="-34" y="-80" width="68" height="14" rx="6" fill="#ff7ac6"/>'
            + "".join(f'<rect x="{dx - 1.5}" y="-110" width="3" height="60" fill="#ffffff"/><circle cx="{dx}" cy="-110" r="12" fill="{c}"/>' for dx, c in ((-14, "#ff5a5f"), (0, "#ffd23a"), (14, "#3aa8ff")))
            + '<rect x="-24" y="-60" width="8" height="50" rx="4" fill="#ffffff" opacity="0.6"/>')


def eye_chart(k, x, y):
    X = k.X(x)
    rows = (("E", 44), ("F P", 34), ("T O Z", 26), ("L P E D", 20), ("P E C F D", 15))
    out = f'<g transform="translate({X:.0f} {y})"><rect x="-80" y="-130" width="160" height="260" rx="10" fill="#ffffff"/><rect x="-80" y="-130" width="160" height="20" rx="10" fill="#7ac8f0"/>'
    yy = -66
    for s, sz in rows:
        out += txt(0, yy, s, sz, "#3a4a6a")
        yy += sz + 10
    out += '<rect x="-80" y="104" width="160" height="26" rx="10" fill="#ff8a8a"/></g>'
    k.add("mid", out)


def heart_poster(k, x, y):
    X = k.X(x)
    out = (f'<g transform="translate({X:.0f} {y})"><rect x="-80" y="-100" width="160" height="200" rx="12" fill="#fff4f8"/><rect x="-80" y="-100" width="160" height="200" rx="12" fill="none" stroke="#ff9ab0" stroke-width="8"/>'
           f'<path d="{heart_d(0, -10, 50)}" fill="#ff5a7a"/><circle cx="-18" cy="-20" r="6" fill="#2a1a2a"/><circle cx="18" cy="-20" r="6" fill="#2a1a2a"/>'
           f'<path d="M-14 0 Q0 14 14 0" stroke="#2a1a2a" stroke-width="4" fill="none" stroke-linecap="round"/><ellipse cx="-30" cy="-2" rx="9" ry="5" fill="#ffb8c8"/><ellipse cx="30" cy="-2" rx="9" ry="5" fill="#ffb8c8"/>'
           f'<path d="M-60 70 L-30 70 L-20 52 L-8 86 L4 60 L12 70 L60 70" stroke="#ff5a7a" stroke-width="5" fill="none" stroke-linejoin="round"/></g>')
    k.add("mid", out)


def giraffe_chart(k, x, top=230, bottom=FY - 30):
    """height chart on the wall shaped like a giraffe; reads the same in both mirrors"""
    X = k.X(x)
    eid = k.id("ge")
    H = bottom - top
    spots = "".join(f'<ellipse cx="{(i % 2) * 24 - 12}" cy="{140 + i * 70}" rx="14" ry="18" fill="#e09a3a"/>' for i in range(int((H - 180) / 70)))
    marks = "".join(f'<rect x="30" y="{H - j * 100:.0f}" width="26" height="4" fill="#ffffff"/>{txt(76, H - j * 100 + 8, str(j * 20), 20, "#ffffff")}' for j in range(1, int(H / 100)))
    out = (f'<g transform="translate({X:.0f} {top})"><rect x="-26" y="70" width="52" height="{H - 70}" rx="20" fill="#ffc94a"/>{spots}'
           f'<rect x="20" y="0" width="80" height="{H}" rx="10" fill="#7ac8f0"/>{marks}'
           f'<ellipse cx="0" cy="50" rx="46" ry="38" fill="#ffc94a"/><ellipse cx="30" cy="64" rx="24" ry="18" fill="#ffd98a"/>'
           f'<circle cx="-6" cy="40" r="6" fill="#2a1a1a"/><circle cx="42" cy="60" r="3" fill="#8a5a2a"/><circle cx="30" cy="62" r="3" fill="#8a5a2a"/>'
           f'<rect x="-30" y="-6" width="8" height="26" rx="4" fill="#e09a3a"/><circle cx="-26" cy="-8" r="8" fill="#a86a2a"/>'
           f'<rect x="-10" y="-10" width="8" height="26" rx="4" fill="#e09a3a"/><circle cx="-6" cy="-12" r="8" fill="#a86a2a"/>'
           f'<g id="{eid}"><ellipse cx="-44" cy="24" rx="18" ry="9" fill="#ffc94a"/></g></g>')
    a_sway(k, eid, 14, "-30 26", 1.2)
    k.add("mid", out)


def weigh_scale(k):
    nid = k.id("nd")
    return (f'{shadow(70, 0)}<rect x="-70" y="-30" width="140" height="30" rx="10" fill="#e8eef6"/><rect x="-10" y="-230" width="20" height="200" fill="#c8d4e2"/>'
            f'<circle cx="0" cy="-260" r="46" fill="#ffffff" stroke="#7ac8f0" stroke-width="10"/>'
            + "".join(f'<rect x="-1.5" y="-298" width="3" height="10" fill="#8a9ab0" transform="rotate({a} 0 -260)"/>' for a in range(-120, 121, 30))
            + f'<g id="{nid}"><rect x="-2.5" y="-294" width="5" height="36" rx="2" fill="#ff5a5f"/></g><circle cx="0" cy="-260" r="6" fill="#3a4a6a"/>'
            + '<rect x="-60" y="-36" width="120" height="10" rx="5" fill="#7ac8f0"/>') + _anim_needle(k, nid)


def _anim_needle(k, nid):
    k.anim(lambda st, t0, t1: (st.tw(f"#{nid}", {"rotation": -25, "svgOrigin": "0 -260"}, t0, "set"),
                               st.tw(f"#{nid}", {"rotation": 25, "svgOrigin": "0 -260", "duration": 1.4, "yoyo": True, "repeat": rep(t0, t1, 1.4), "ease": "elastic.out(1, 0.4)"}, t0)))
    return ""


def med_cabinet(k, x, y):
    X = k.X(x)
    out = (f'<g transform="translate({X:.0f} {y})"><rect x="-76" y="-90" width="152" height="180" rx="14" fill="#ffffff"/><rect x="-76" y="-90" width="152" height="180" rx="14" fill="none" stroke="#c8d4e2" stroke-width="6"/>'
           f'<path d="M-14 -40 h28 v26 h26 v28 h-26 v26 h-28 v-26 h-26 v-28 h26z" fill="#ff5a5f"/><rect x="-2" y="-80" width="4" height="160" fill="#e2e8f0"/></g>')
    k.add("mid", out)


@bgkit.theme("doctor_office", times=bgkit.TIMES, weathers=("clear", "rain", "snow"), arrangements=2, kind="indoor")
def doctor_office(k):
    if k.arr == 0:
        room(k, FY, ("#eef8ff", "#dcefff"), "dots", "#ffffff", 0.7, sp=100, wainscot="#bfe8dc", w_h=200, floor="lino", fcol=("#f2f6fa", "#dfe8f0", "#cfe0ec"))
        window(k, 960, 200, 360, 280, curtain="#8ad0f0", view="garden")
        heart_poster(k, 560, 380)
        eye_chart(k, 1390, 380)
        k.add("props", P(k, 290, 955, exam_bed(k, 420), flip=True))
        k.add("props", P(k, 500, 975, '<rect x="-46" y="-60" width="92" height="60" rx="10" fill="#7ac8f0"/><rect x="-52" y="-68" width="104" height="14" rx="6" fill="#5ab0e0"/>'))
        frame_pic(k, 240, 360, 140, 100, "boat", "#7ad0c0", -2)
        dsk = (desk(k, 400, 250, "#ffffff", "#7ad0c0") + f'<g transform="translate(-90 -272)">{heart_monitor(k)}</g><g transform="translate(70 -272)">{lolly_jar()}</g>'
               + '<g transform="translate(140 -272)"><path d="M-30 -4 Q-40 -50 -10 -50 Q20 -50 16 -20" stroke="#3a4a6a" stroke-width="6" fill="none"/><circle cx="16" cy="-12" r="12" fill="#c8d4e2"/></g>')
        k.add("props", P(k, 1660, 955, dsk))
        wall_clock(k, 1660, 280, 58, rim="#7ac8f0")
        k.add("props", P(k, 1820, 975, plant(k, "leafy", 1.1, "#7ad0c0")))
        k.add("props", P(k, 960, 985, '<ellipse cx="0" cy="0" rx="200" ry="32" fill="#bfe8dc"/><ellipse cx="0" cy="-2" rx="176" ry="22" fill="#d8f4ec"/>'))
    else:
        room(k, FY, ("#fff4f0", "#ffe6de"), "hearts", "#ffb8c0", 0.35, sp=100, wainscot="#a8d8f0", w_h=190, floor="lino", fcol=("#effaf6", "#dcf2ea", "#c4eadc"))
        window(k, 960, 210, 340, 270, curtain=None, valance="#ff9aa0", view="town")
        giraffe_chart(k, 110)
        med_cabinet(k, 440, 330)
        k.add("props", P(k, 330, 955, weigh_scale(k)))
        wall_shelf(k, 620, 560, 200, f'<g transform="translate(-30 0)">{fishbowl(k, 40)}</g><g transform="translate(60 0)">{plant(k, "cactus", 0.45, "#ff9aa0")}</g>')
        wall_clock(k, 620, 300, 50, rim="#ff9aa0")
        shower_curtain(k, 1470, 150, 120, "#bfe8dc", 1400, 1870, bottom=860)
        k.add("props", P(k, 1680, 955, exam_bed(k, 420)))
        frame_pic(k, 1700, 340, 140, 110, "sun", "#a8d8f0", 2)
        k.add("props", P(k, 1820, 975, plant(k, "flower", 1.0, "#a8d8f0")))
        k.add("props", P(k, 960, 985, '<ellipse cx="0" cy="0" rx="200" ry="32" fill="#ffb8c8"/><ellipse cx="0" cy="-2" rx="176" ry="22" fill="#ffd8e0"/>'))
    finish(k)


# ============================================================================================ ART ROOM
def splotches(k, n=26, y1=FY - 40):
    out = ""
    for i in range(n):
        x, y = k.rnd.uniform(0, 1920), k.rnd.uniform(60, y1)
        c = RAINBOW[i % 7]
        r = k.rnd.uniform(12, 26)
        out += f'<g opacity="0.22"><circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.0f}" fill="{c}"/>' + "".join(
            f'<circle cx="{x + r * 1.5 * math.cos(a):.0f}" cy="{y + r * 1.5 * math.sin(a):.0f}" r="{r * 0.3:.0f}" fill="{c}"/>' for a in (0.5, 2.0, 3.6, 5.0)) + '</g>'
    k.add("far", out)


def floor_splats(k, n=7):
    out = ""
    for i in range(n):
        x = k.rnd.choice((k.rnd.uniform(60, 500), k.rnd.uniform(1420, 1860)))
        y = k.rnd.uniform(FY + 60, 1060)
        c = RAINBOW[(i * 2) % 7]
        out += f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{k.rnd.uniform(22, 40):.0f}" ry="{k.rnd.uniform(7, 12):.0f}" fill="{c}" opacity="0.7"/><ellipse cx="{x + 46:.0f}" cy="{y + 4:.0f}" rx="8" ry="3" fill="{c}" opacity="0.7"/>'
    k.add("ground", out)


def clothesline(k, x0, x1, y, arts):
    a, b = sorted((k.X(x0), k.X(x1)))
    out = f'<path d="M{a:.0f} {y} Q{(a + b) / 2:.0f} {y + 50} {b:.0f} {y}" stroke="#a89888" stroke-width="3" fill="none"/>'
    out += f'<circle cx="{a:.0f}" cy="{y}" r="8" fill="#8a7a6a"/><circle cx="{b:.0f}" cy="{y}" r="8" fill="#8a7a6a"/>'
    n = len(arts)
    for i, art in enumerate(arts):
        t = (i + 0.5) / n
        x = a + (b - a) * t
        yy = y + 50 * 2 * t * (1 - t)
        pid = k.id("cl")
        out += (f'<g transform="translate({x:.0f} {yy:.0f})"><g id="{pid}"><g transform="translate(0 64)">{art_svg(art, 100, 120)}</g>'
                f'<rect x="-6" y="-8" width="12" height="22" rx="3" fill="{RAINBOW[(i + 3) % 7]}"/></g></g>')
        a_sway(k, pid, 4, "0 0", 1.6 + (i % 3) * 0.3, phase=i * 0.15)
    k.add("mid", out)


def colour_wheel(k, x, y, r=100, spin=False):
    X = k.X(x)
    wid = k.id("cw")
    segs = ""
    for i, c in enumerate(RAINBOW[:6] + ["#ff7ac6"] * 0):
        a0, a1 = i * math.pi / 3, (i + 1) * math.pi / 3
        segs += f'<path d="M0 0 L{r * math.cos(a0):.1f} {r * math.sin(a0):.1f} A{r} {r} 0 0 1 {r * math.cos(a1):.1f} {r * math.sin(a1):.1f}z" fill="{c}"/>'
    out = (f'<g transform="translate({X:.0f} {y})"><circle r="{r + 14}" fill="#ffffff"/><g id="{wid}">{segs}</g><circle r="{r * 0.3:.0f}" fill="#ffffff"/>'
           f'<circle cx="{-r * 0.4:.0f}" cy="{-r * 0.4:.0f}" r="{r * 0.18:.0f}" fill="#fff" opacity="0.3"/></g>')
    if spin:
        a_spin(k, wid, "0 0", 30)
    k.add("mid", out)


def brush_jar(k, s=1.0):
    bid = k.id("bj")
    brushes = "".join(f'<g transform="rotate({a})"><rect x="-3" y="-110" width="6" height="90" rx="3" fill="{c}"/><path d="M-5 -110 Q0 -136 5 -110z" fill="{t}"/></g>'
                      for a, c, t in ((-14, "#c98a5a", "#ff5a5f"), (-4, "#ffd23a", "#3aa8ff"), (8, "#c98a5a", "#4cc85a"), (18, "#a26bff", "#ffd23a")))
    out = f'<g transform="scale({s})"><g id="{bid}">{brushes}</g><path d="M-30 0 L-34 -60 L34 -60 L30 0z" fill="#bfe6ff" opacity="0.85"/><rect x="-36" y="-66" width="72" height="10" rx="4" fill="#9fd0ef"/></g>'
    a_sway(k, bid, 4, "0 -40", 1.4 + k.rnd.random())
    return out


def paint_pot(c):
    return (f'<rect x="-24" y="-44" width="48" height="44" rx="8" fill="#ffffff"/><rect x="-24" y="-44" width="48" height="14" rx="6" fill="{c}"/>'
            f'<path d="M-10 -32 q4 18 0 22" stroke="{c}" stroke-width="6" stroke-linecap="round"/><ellipse cx="0" cy="-44" rx="24" ry="6" fill="{mix(c, "#000000", 0.15)}"/>')


def art_shelf(k, w=380, h=420):
    hw = w / 2
    out = f'{shadow(hw + 10, 0)}<rect x="{-hw}" y="{-h}" width="{w}" height="{h}" rx="12" fill="#ffffff"/><rect x="{-hw + 14}" y="{-h + 14}" width="{w - 28}" height="{h - 36}" fill="#f2eef8"/>'
    sh = (h - 36) / 3
    for i in range(3):
        y = -h + 14 + sh * (i + 1)
        if i == 0:
            out += "".join(f'<g transform="translate({-hw + 50 + j * 70} {y - 4:.0f})">{paint_pot(RAINBOW[j])}</g>' for j in range(5))
        elif i == 1:
            out += f'<g transform="translate({-hw + 70} {y - 4:.0f})">{brush_jar(k, 0.8)}</g>'
            out += "".join(f'<rect x="{-hw + 140 + j * 34}" y="{y - 100:.0f}" width="26" height="96" rx="13" fill="{c}"/>' for j, c in enumerate(("#ffe14a", "#ff9ac0", "#8ad0ff", "#b0ff8a")))
            out += f'<g transform="translate({hw - 50} {y - 4:.0f})">{brush_jar(k, 0.7)}</g>'
        else:
            out += "".join(f'<rect x="{-hw + 30 + j * 60}" y="{y - 70:.0f}" width="50" height="66" rx="6" fill="{c}"/>' for j, c in enumerate(("#ff5a5f", "#ffd23a", "#4cc85a", "#3aa8ff", "#a26bff")))
        out += f'<rect x="{-hw + 14}" y="{y - 4:.0f}" width="{w - 28}" height="12" fill="#ffb02a"/>'
    out += f'<rect x="{-hw - 6}" y="{-h - 8}" width="{w + 12}" height="20" rx="8" fill="#ffb02a"/>'
    return out


def craft_table(k, w=440):
    hw = w / 2
    return (f'{shadow(hw + 10, 0)}<rect x="{-hw + 20}" y="-180" width="18" height="180" fill="#ffb02a"/><rect x="{hw - 38}" y="-180" width="18" height="180" fill="#ffb02a"/>'
            f'<rect x="{-hw}" y="-200" width="{w}" height="26" rx="10" fill="#ff7a6a"/>'
            f'<g transform="translate({-hw + 80} -200)"><rect x="-50" y="-36" width="100" height="36" rx="6" fill="#ffd23a"/>'
            + "".join(f'<rect x="{-42 + i * 14}" y="-60" width="10" height="30" rx="3" fill="{RAINBOW[i]}"/><path d="M{-42 + i * 14} -60 L{-37 + i * 14} -72 L{-32 + i * 14} -60z" fill="{RAINBOW[i]}"/>' for i in range(6))
            + '</g>'
            f'<g transform="translate(0 -200) rotate(-6)"><rect x="-60" y="-6" width="120" height="6" fill="#ffffff"/><path d="M-50 -6 L-20 -6" stroke="#ff5a5f" stroke-width="4"/>'
            f'<circle cx="20" cy="-12" r="12" fill="#ffffff"/><circle cx="20" cy="-12" r="7" fill="#3aa8ff"/></g>'
            f'<g transform="translate({hw - 80} -200)"><ellipse cx="-20" cy="-14" rx="22" ry="14" fill="#ff9ac0"/><ellipse cx="14" cy="-12" rx="18" ry="12" fill="#8ad0ff"/><ellipse cx="0" cy="-26" rx="14" ry="10" fill="#b0ff8a"/></g>')


def drying_rack(k, w=220, h=520):
    hw = w / 2
    out = f'{shadow(hw, 0)}<rect x="{-hw}" y="{-h}" width="16" height="{h}" rx="6" fill="#9aaabf"/><rect x="{hw - 16}" y="{-h}" width="16" height="{h}" rx="6" fill="#9aaabf"/>'
    arts = ("sun", "flower", "rainbow", "house", "boat")
    for i in range(5):
        y = -h + 40 + i * 90
        out += f'<rect x="{-hw}" y="{y}" width="{w}" height="6" fill="#b8c4d4"/>'
        out += f'<g transform="translate(0 {y + 2}) scale(1 0.35)">{art_svg(arts[i], w - 40, 120)}</g>'
    return out


@bgkit.theme("art_room", times=bgkit.TIMES, weathers=("clear", "rain", "snow"), arrangements=2, kind="indoor")
def art_room(k):
    if k.arr == 0:
        room(k, FY, ("#fffaf0", "#fff0dc"), None, floor="boards", fcol=("#efcf9e", "#d8b07a"))
        splotches(k)
        floor_splats(k)
        clothesline(k, 520, 1400, 130, ["sun", "house", "flower", "rainbow", "family", "boat"])
        colour_wheel(k, 960, 480, 100)
        k.add("mid", "".join(f'<g transform="translate({k.X(x):.0f} {y}) rotate({r})" opacity="0.9"><ellipse cx="0" cy="0" rx="20" ry="24" fill="{c}"/>'
                             + "".join(f'<ellipse cx="{fx}" cy="{fy_}" rx="7" ry="13" fill="{c}" transform="rotate({fr} {fx} {fy_})"/>' for fx, fy_, fr in ((-20, -26, -20), (-7, -34, -5), (7, -34, 5), (20, -26, 20), (28, 2, 60)))
                             + '</g>' for x, y, r, c in ((780, 440, -10, "#ff5a5f"), (1140, 440, 12, "#3aa8ff"), (790, 560, 8, "#ffd23a"), (1130, 560, -6, "#4cc85a"))))
        window(k, 1680, 160, 300, 230, curtain=None, valance="#a26bff", view="garden")
        k.add("props", P(k, 300, 955, easel(k, "flower", drip=True), flip=True))
        k.add("props", P(k, 470, 960, '<rect x="-40" y="-90" width="12" height="90" fill="#c98a5a"/><rect x="28" y="-90" width="12" height="90" fill="#c98a5a"/><rect x="-50" y="-104" width="100" height="20" rx="8" fill="#ffb02a"/>'
                         '<g transform="translate(0 -108)"><path d="M-44 0 Q-50 -30 -10 -34 Q30 -38 44 -14 Q40 4 10 2 Q0 -10 -10 2z" fill="#f4d8b0"/>'
                         + "".join(f'<circle cx="{px}" cy="{py}" r="7" fill="{c}"/>' for px, py, c in ((-28, -16, "#ff5a5f"), (-10, -24, "#ffd23a"), (10, -24, "#4cc85a"), (28, -16, "#3aa8ff"))) + '</g>'))
        shelf = art_shelf(k) + f'<g transform="translate(-100 -428)"><rect x="-26" y="-50" width="52" height="50" rx="10" fill="#ff9ac0"/>{pinwheel(k)}</g>'
        shelf += f'<g transform="translate(-30 -428)"><rect x="-6" y="-50" width="12" height="50" fill="#c98a5a"/><g transform="translate(0 -60)">{pinwheel(k, ["#3aa8ff", "#ffd23a"])}</g></g>'
        k.add("props", P(k, 1680, 955, shelf, flip=True))
        k.add("props", P(k, 960, 990, '<ellipse cx="0" cy="0" rx="260" ry="36" fill="#ffffff" opacity="0.7"/><ellipse cx="-60" cy="0" rx="40" ry="10" fill="#ff9ac0" opacity="0.8"/><ellipse cx="70" cy="6" rx="30" ry="8" fill="#8ad0ff" opacity="0.8"/>'))
    else:
        room(k, FY, ("#eef6ff", "#dbeaff"), "dots", "#ffb8d0", 0.6, sp=100, floor="tiles", fcol=("#ffffff", "#f2f2f8", "#ffe0b8"))
        floor_splats(k, 5)
        # paper chain garland
        gid = k.id("pch")
        ch = "".join(f'<ellipse cx="{40 + i * 46}" cy="{60 + 60 * math.sin(math.pi * (i * 46 % 960) / 960):.0f}" rx="26" ry="14" fill="none" stroke="{RAINBOW[i % 7]}" stroke-width="9"/>' for i in range(41))
        k.add("mid", f'<g id="{gid}">{ch}</g>')
        a_bob(k, gid, 5, 1.7)
        window(k, 960, 210, 400, 290, curtain="#ff8a5a", view="garden")
        mobile(k, 1420, 150, ("star", "heart", "star"), "#ffb02a", w=150)
        pin_board(k, 280, 390, 380, 190, ["sun", "rainbow", "flower"])
        k.add("props", P(k, 280, 955, craft_table(k, 440), flip=True))
        k.add("props", P(k, 160, 985, '<rect x="-40" y="-80" width="80" height="20" rx="8" fill="#3aa8ff"/><rect x="-34" y="-62" width="10" height="62" fill="#2a8ad8"/><rect x="24" y="-62" width="10" height="62" fill="#2a8ad8"/>'))
        k.add("props", P(k, 420, 985, '<rect x="-40" y="-80" width="80" height="20" rx="8" fill="#4cc85a"/><rect x="-34" y="-62" width="10" height="62" fill="#3aa84a"/><rect x="24" y="-62" width="10" height="62" fill="#3aa84a"/>'))
        k.add("props", P(k, 1540, 955, easel(k, "sun", drip=True), flip=True))
        k.add("props", P(k, 1800, 955, drying_rack(k), flip=True))
        colour_wheel(k, 1800, 300, 70, spin=True)
        k.add("props", P(k, 960, 990, '<ellipse cx="0" cy="0" rx="220" ry="32" fill="#ffd8a8"/><ellipse cx="0" cy="-2" rx="196" ry="22" fill="#ffe8c8"/>'))
    finish(k)


# ============================================================================================ MUSIC ROOM
def notes_float(k, x, y, n=5, spread=140):
    """music notes drifting up and fading"""
    out = ""
    ids = []
    for i in range(n):
        nid = k.id("nt")
        ids.append(nid)
        c = RAINBOW[(i * 2) % 7]
        nx = k.X(x) + k.rnd.uniform(-spread / 2, spread / 2)
        if i % 2:
            g = f'<ellipse cx="0" cy="0" rx="12" ry="9" fill="{c}"/><rect x="8" y="-40" width="5" height="40" fill="{c}"/><path d="M10 -40 q16 6 12 20" stroke="{c}" stroke-width="5" fill="none"/>'
        else:
            g = f'<ellipse cx="0" cy="0" rx="11" ry="8" fill="{c}"/><ellipse cx="34" cy="-6" rx="11" ry="8" fill="{c}"/><rect x="8" y="-40" width="5" height="40" fill="{c}"/><rect x="42" y="-46" width="5" height="40" fill="{c}"/><path d="M8 -42 L47 -48 L47 -38 L8 -32z" fill="{c}"/>'
        out += f'<g transform="translate({nx:.0f} {y})"><g id="{nid}" opacity="0">{g}</g></g>'

    def fl(st, t0, t1, ids=ids):
        for i, nid in enumerate(ids):
            d = 2.4
            t = t0 + i * 0.48 - d
            while t < t1:
                if t + d > t0:
                    st.tw(f"#{nid}", {"opacity": 0, "y": 0, "x": 0}, max(t0, t), "set")
                    st.tw(f"#{nid}", {"opacity": 1, "y": -60, "x": 10, "duration": d * 0.3, "ease": "sine.out"}, max(t0, t))
                    st.tw(f"#{nid}", {"opacity": 0, "y": -220, "x": -20 if i % 2 else 30, "duration": d * 0.7, "ease": "sine.in"}, max(t0, t) + d * 0.3)
                t += d
    k.anim(fl)
    k.add("props", out)


def piano(k, w=440):
    hw = w / 2
    mid = k.id("met")
    keys = "".join(f'<rect x="{-hw + 30 + i * (w - 60) / 14:.0f}" y="-250" width="{(w - 60) / 14 - 3:.0f}" height="60" rx="3" fill="#ffffff"/>' for i in range(14))
    keys += "".join(f'<rect x="{-hw + 30 + (i + 0.65) * (w - 60) / 14:.0f}" y="-250" width="{(w - 60) / 14 * 0.6:.0f}" height="36" rx="2" fill="#2a2a3a"/>' for i in range(13) if i % 7 not in (2, 6))
    out = (f'{shadow(hw + 10, 0)}<rect x="{-hw + 20}" y="-60" width="24" height="60" fill="#5a2a3a"/><rect x="{hw - 44}" y="-60" width="24" height="60" fill="#5a2a3a"/>'
           f'<rect x="{-hw}" y="-420" width="{w}" height="370" rx="18" fill="{G(k, "#a8524a", "#7a3a3a")}"/><rect x="{-hw + 20}" y="-400" width="{w - 40}" height="130" rx="10" fill="#8a3a3a"/>'
           f'<rect x="{-hw - 10}" y="-436" width="{w + 20}" height="26" rx="10" fill="#b8625a"/>'
           f'<rect x="{-hw + 10}" y="-262" width="{w - 20}" height="80" rx="6" fill="#5a2a3a"/>{keys}'
           f'<rect x="{-hw + 10}" y="-196" width="{w - 20}" height="18" rx="6" fill="#b8625a"/>'
           f'<rect x="-70" y="-392" width="140" height="100" rx="6" fill="#fffdf4"/>'
           + "".join(f'<path d="M-60 {-372 + j * 18} L60 {-372 + j * 18}" stroke="#b8b0c8" stroke-width="2"/>' for j in range(5))
           + '<ellipse cx="-30" cy="-344" rx="7" ry="5" fill="#3a2a4a"/><rect x="-25" y="-370" width="3" height="26" fill="#3a2a4a"/><ellipse cx="20" cy="-326" rx="7" ry="5" fill="#3a2a4a"/><rect x="25" y="-352" width="3" height="26" fill="#3a2a4a"/>'
           f'<g transform="translate({hw - 70} -436)"><path d="M-30 0 L-14 -100 L14 -100 L30 0z" fill="#ffd27a"/><g id="{mid}"><rect x="-2.5" y="-90" width="5" height="86" fill="#5a3a3a"/><rect x="-9" y="-70" width="18" height="12" rx="3" fill="#5a3a3a"/></g></g>'
           f'<g transform="translate({-hw + 80} -436)">{plant(k, "flower", 0.5, "#ffb02a")}</g>')
    k.anim(lambda st, t0, t1: (st.tw(f"#{mid}", {"rotation": -24, "svgOrigin": "0 -4"}, t0, "set"),
                               st.tw(f"#{mid}", {"rotation": 24, "svgOrigin": "0 -4", "duration": 0.5, "yoyo": True, "repeat": rep(t0, t1, 0.5), "ease": "sine.inOut"}, t0)))
    out += f'<g transform="translate(0 40)"><rect x="-110" y="-80" width="220" height="30" rx="10" fill="#7a3a3a"/><rect x="-96" y="-54" width="14" height="54" fill="#5a2a3a"/><rect x="82" y="-54" width="14" height="54" fill="#5a2a3a"/></g>'
    return out


def drum_kit(k):
    cid, hid, sid = k.id("cym"), k.id("hh"), k.id("stk")
    out = (f'{shadow(230, 0)}'
           f'<g transform="translate(-150 0)"><rect x="-3" y="-330" width="6" height="330" fill="#9aaabf"/><path d="M-40 0 L0 -60 L40 0" stroke="#9aaabf" stroke-width="5" fill="none"/>'
           f'<g transform="translate(0 -330)"><g id="{cid}"><ellipse rx="80" ry="14" fill="#ffd23a"/><ellipse rx="80" ry="5" fill="#ffe98a"/><circle r="8" fill="#c9a24a"/></g></g></g>'
           f'<g transform="translate(170 0)"><rect x="-3" y="-250" width="6" height="250" fill="#9aaabf"/><path d="M-36 0 L0 -50 L36 0" stroke="#9aaabf" stroke-width="5" fill="none"/>'
           f'<g transform="translate(0 -250)"><g id="{hid}"><ellipse cx="0" cy="-8" rx="56" ry="10" fill="#ffd23a"/></g><ellipse cx="0" cy="4" rx="56" ry="10" fill="#e8b82a"/></g></g>'
           f'<circle cx="0" cy="-130" r="130" fill="#3aa8ff"/><circle cx="0" cy="-130" r="108" fill="#e8f6ff"/><path d="{star_d(0, -130, 56)}" fill="#ffd23a"/><circle cx="0" cy="-130" r="130" fill="none" stroke="#2a88d8" stroke-width="10"/>'
           f'<rect x="-120" y="-16" width="20" height="16" fill="#9aaabf"/><rect x="100" y="-16" width="20" height="16" fill="#9aaabf"/>'
           f'<g transform="translate(-70 -270)"><rect x="-50" y="-30" width="100" height="56" rx="8" fill="#ff5a5f"/><ellipse cx="0" cy="-30" rx="50" ry="12" fill="#fff4e0"/></g>'
           f'<g transform="translate(70 -260)"><rect x="-44" y="-26" width="88" height="50" rx="8" fill="#ff5a5f"/><ellipse cx="0" cy="-26" rx="44" ry="11" fill="#fff4e0"/></g>'
           f'<g transform="translate(150 -150)"><rect x="-56" y="-20" width="112" height="44" rx="8" fill="#ff5a5f"/><ellipse cx="0" cy="-20" rx="56" ry="12" fill="#fff4e0"/>'
           f'<rect x="-4" y="24" width="8" height="126" fill="#9aaabf"/></g>'
           f'<g transform="translate(150 -172)"><g id="{sid}"><rect x="-4" y="-80" width="8" height="80" rx="4" fill="#c98a5a" transform="rotate(30)"/></g></g>')
    a_pulse(k, cid, {"rotation": 8, "svgOrigin": "0 0"}, 0.3)
    a_pulse(k, hid, {"y": 8}, 0.25)
    k.anim(lambda st, t0, t1: st.tw(f"#{sid}", {"rotation": -26, "svgOrigin": "0 0", "duration": 0.25, "yoyo": True, "repeat": rep(t0, t1, 0.25), "ease": "power2.in"}, t0))
    return out


def guitar(k, x, y, col="#ff9a3a", s=1.0, uke=False):
    X = k.X(x)
    gid = k.id("gt")
    L = 150 if uke else 210
    out = (f'<g transform="translate({X:.0f} {y}) scale({s})"><circle cx="0" cy="0" r="6" fill="#8a7a6a"/><g id="{gid}" transform="rotate(-8)">'
           f'<rect x="-10" y="8" width="20" height="{L * 0.55:.0f}" fill="#8a5a3a"/><rect x="-14" y="0" width="28" height="30" rx="6" fill="#6a4a3a"/>'
           f'<ellipse cx="0" cy="{L * 0.6:.0f}" rx="{46 if uke else 60}" ry="{44 if uke else 56}" fill="{col}"/><ellipse cx="0" cy="{L * 0.92:.0f}" rx="{56 if uke else 74}" ry="{54 if uke else 68}" fill="{col}"/>'
           f'<circle cx="0" cy="{L * 0.68:.0f}" r="{16 if uke else 22}" fill="#3a2a2a"/><rect x="-24" y="{L * 1.08:.0f}" width="48" height="10" rx="4" fill="#6a4a3a"/>'
           + "".join(f'<path d="M{dx} 20 L{dx} {L * 1.1:.0f}" stroke="#ffffff" stroke-width="1.5" opacity="0.8"/>' for dx in (-6, -2, 2, 6))
           + f'<ellipse cx="{-20 if uke else -26}" cy="{L * 0.86:.0f}" rx="10" ry="20" fill="#ffffff" opacity="0.25"/></g></g>')
    a_sway(k, gid, 2, "0 0", 2.6)
    k.add("mid", out)


def record_player(k):
    rid = k.id("rec")
    aid = k.id("arm")
    out = (f'<rect x="-120" y="-50" width="240" height="50" rx="10" fill="#c98a5a"/><rect x="-120" y="-50" width="240" height="10" rx="5" fill="#d8a070"/>'
           f'<g transform="translate(-20 -56) scale(1 0.3)"><g id="{rid}"><circle r="84" fill="#2a2a3a"/>'
           + "".join(f'<circle r="{r}" fill="none" stroke="#4a4a5a" stroke-width="2"/>' for r in (70, 58, 46))
           + '<circle r="26" fill="#ff5a7a"/><rect x="-4" y="-24" width="8" height="12" fill="#ffffff"/><circle r="4" fill="#fff"/></g></g>'
           f'<g transform="translate(90 -60)"><circle r="10" fill="#9aaabf"/><g id="{aid}"><path d="M0 0 L-30 -10 L-84 0" stroke="#9aaabf" stroke-width="6" fill="none" stroke-linecap="round"/><rect x="-94" y="-6" width="16" height="10" rx="3" fill="#5a6a8a"/></g></g>')
    a_spin(k, rid, "0 0", 200)
    a_pulse(k, aid, {"rotation": 2, "svgOrigin": "0 0"}, 0.6)
    return out


def speaker(k, h=280, col="#4a4a6a"):
    cid, tid = k.id("spk"), k.id("tw")
    out = (f'{shadow(70, 0)}<rect x="-70" y="{-h}" width="140" height="{h}" rx="16" fill="{col}"/><rect x="-60" y="{-h + 10}" width="10" height="{h - 20}" rx="5" fill="#fff" opacity="0.1"/>'
           f'<g transform="translate(0 {-h * 0.32:.0f})"><circle r="52" fill="#2a2a3e"/><g id="{cid}"><circle r="40" fill="#6a6a8a"/><circle r="14" fill="#2a2a3e"/></g></g>'
           f'<g transform="translate(0 {-h * 0.75:.0f})"><circle r="26" fill="#2a2a3e"/><g id="{tid}"><circle r="16" fill="#6a6a8a"/></g></g>')
    a_pulse(k, cid, {"scale": 1.12, "svgOrigin": "0 0"}, 0.22)
    a_pulse(k, tid, {"scale": 1.15, "svgOrigin": "0 0"}, 0.16)
    return out


def xylophone_stand(k):
    mid = k.id("mlt")
    bars = "".join(f'<rect x="{-110 + i * 28}" y="{-200 + i * 4}" width="22" height="{70 - i * 6}" rx="5" fill="{RAINBOW[i]}"/><circle cx="{-99 + i * 28}" cy="{-190 + i * 4}" r="3" fill="#fff"/>' for i in range(8) if i < 7)
    out = (f'{shadow(130, 0)}<path d="M-100 0 L-80 -150 M100 0 L80 -150 M-100 0 L100 -150 M100 0 L-100 -150" stroke="#c98a5a" stroke-width="10" stroke-linecap="round"/>'
           f'<rect x="-124" y="-160" width="248" height="16" rx="6" fill="#a8743e"/>{bars}'
           f'<g transform="translate(40 -210)"><g id="{mid}"><rect x="-3" y="-70" width="6" height="70" rx="3" fill="#c98a5a" transform="rotate(-30)"/><circle cx="35" cy="-60" r="10" fill="#ff5a7a"/></g></g>')
    a_pulse(k, mid, {"rotation": 18, "svgOrigin": "0 0"}, 0.3, ease="power2.in")
    return out


def tambourine(k, x, y):
    X = k.X(x)
    tid = k.id("tb")
    out = (f'<g transform="translate({X:.0f} {y})"><circle cx="0" cy="-60" r="5" fill="#8a7a6a"/><path d="M0 -60 L0 -40" stroke="#8a7a6a" stroke-width="2"/><g id="{tid}"><circle r="42" fill="#ffd23a"/><circle r="32" fill="#fff4e0"/>'
           + "".join(f'<ellipse cx="{38 * math.cos(a):.0f}" cy="{38 * math.sin(a):.0f}" rx="8" ry="5" fill="#c9c9d9" transform="rotate({math.degrees(a):.0f} {38 * math.cos(a):.0f} {38 * math.sin(a):.0f})"/>' for a in [i * math.pi / 3 for i in range(6)])
           + '</g></g>')
    a_sway(k, tid, 6, "0 -40", 1.0)
    k.add("mid", out)


def trumpet(k, x, y):
    X = k.X(x)
    return k.add("mid", f'<g transform="translate({X:.0f} {y}) rotate(-12)"><circle cx="0" cy="-30" r="5" fill="#8a7a6a"/><rect x="-80" y="-6" width="140" height="12" rx="6" fill="#ffc94a"/>'
                        f'<path d="M60 -6 L110 -34 L110 34 L60 6z" fill="#ffd23a"/><ellipse cx="110" cy="0" rx="8" ry="34" fill="#e8b82a"/><rect x="-10" y="-22" width="8" height="18" fill="#e8b82a"/>'
                        f'<rect x="6" y="-22" width="8" height="18" fill="#e8b82a"/><rect x="22" y="-22" width="8" height="18" fill="#e8b82a"/><path d="M-60 6 Q-40 40 0 30 Q30 24 40 6" stroke="#ffc94a" stroke-width="10" fill="none"/></g>')


def maracas(k):
    a, b = k.id("mr"), k.id("mr")
    out = (f'<g transform="translate(-20 0)"><g id="{a}"><rect x="-4" y="-60" width="8" height="60" rx="4" fill="#c98a5a"/><ellipse cx="0" cy="-80" rx="22" ry="28" fill="#ff5a7a"/><path d="M-20 -80 L20 -80" stroke="#ffd23a" stroke-width="5"/></g></g>'
           f'<g transform="translate(24 0)"><g id="{b}"><rect x="-4" y="-60" width="8" height="60" rx="4" fill="#c98a5a"/><ellipse cx="0" cy="-80" rx="22" ry="28" fill="#4cc85a"/><path d="M-20 -80 L20 -80" stroke="#ffd23a" stroke-width="5"/></g></g>')
    a_pulse(k, a, {"rotation": -16, "svgOrigin": "0 0"}, 0.18)
    a_pulse(k, b, {"rotation": 16, "svgOrigin": "0 0"}, 0.18, phase=0.09)
    return out


@bgkit.theme("music_room", times=bgkit.TIMES, weathers=("clear", "rain", "snow"), arrangements=2, kind="indoor")
def music_room(k):
    if k.arr == 0:
        room(k, FY, ("#f4ecff", "#e4d8ff"), "notes", "#b8a0e8", 0.45, sp=110, wainscot="#b8a0e8", w_h=180, floor="boards", fcol=("#d9a06a", "#bd8250"))
        window(k, 960, 200, 380, 280, curtain="#ffb02a", view="garden")
        guitar(k, 1420, 230, "#ff9a3a", 1.0)
        for i, (x, y) in enumerate(((520, 300), (520, 480))):
            k.add("mid", f'<g transform="translate({k.X(x):.0f} {y})"><circle r="62" fill="#2a2a3a"/>' + "".join(f'<circle r="{r}" fill="none" stroke="#4a4a5a" stroke-width="2"/>' for r in (52, 42, 32))
                  + f'<circle r="20" fill="{["#ff5a7a", "#3aa8ff"][i]}"/><circle r="3" fill="#fff"/><circle cx="-24" cy="-24" r="10" fill="#fff" opacity="0.15"/></g>')
        k.add("props", P(k, 270, 955, piano(k, 440), flip=True))
        notes_float(k, 270, 520, 5, 260)
        k.add("props", P(k, 1660, 955, drum_kit(k), flip=True))
        notes_float(k, 1660, 650, 3, 200)
        k.add("props", rug(k, 960, 968, 860, 140, ["#a26bff", "#c8a8ff", "#ffd23a", "#e8dcff"], "oval"))
        pendant(k, 1660, 120, "#a26bff", 0.8, cone=True)
    else:
        room(k, FY, ("#fff6e0", "#ffe8c0"), "stripes", "#ffd8a0", 0.5, sp=110, wainscot="#c98a5a", w_h=200, floor="boards", fcol=("#c8925e", "#a87444"))
        window(k, 960, 170, 320, 360, shape="arch", curtain="#a26bff", view="town")
        guitar(k, 560, 240, "#4cc85a", 1.0, uke=True)
        tambourine(k, 560, 560)
        trumpet(k, 1330, 300)
        guitar(k, 1360, 400, "#ff5a7a", 0.9, uke=True)
        k.add("props", P(k, 140, 955, f'{shadow(110, 0)}<rect x="-100" y="-250" width="200" height="250" rx="20" fill="#ff5a5f"/><ellipse cx="0" cy="-250" rx="100" ry="26" fill="#fff4e0"/>'
                         f'<path d="M-100 -210 L-50 -40 L0 -210 L50 -40 L100 -210" stroke="#ffd23a" stroke-width="8" fill="none"/><ellipse cx="0" cy="-4" rx="100" ry="20" fill="#d84a4a"/>'))
        k.add("props", P(k, 380, 955, xylophone_stand(k), flip=True))
        cab = (f'{shadow(210, 0)}<rect x="-200" y="-200" width="400" height="200" rx="14" fill="#ffffff"/>'
               + "".join(f'<rect x="{-186 + i * 128}" y="-180" width="116" height="160" rx="10" fill="#f4eee6"/>' + "".join(f'<rect x="{-176 + i * 128 + j * 12}" y="-150" width="9" height="124" rx="2" fill="{RAINBOW[(i + j) % 7]}"/>' for j in range(8)) for i in range(3))
               + f'<g transform="translate(-20 -200)">{record_player(k)}</g><g transform="translate(150 -200)">{maracas(k)}</g>')
        k.add("props", P(k, 1520, 955, cab, flip=True))
        notes_float(k, 1500, 690, 4, 160)
        k.add("props", P(k, 1810, 955, speaker(k, 300)))          # whole speaker inside the frame
        k.add("props", P(k, 1230, 990, '<ellipse cx="0" cy="-30" rx="44" ry="30" fill="#ffb02a"/><rect x="-6" y="-120" width="12" height="70" fill="#c98a5a"/>'
                         '<rect x="-12" y="-134" width="24" height="20" rx="4" fill="#5a3a3a"/>', flip=True))
        k.add("props", rug(k, 960, 968, 760, 130, ["#ff9a5a", "#ffd0a0", "#a26bff"], "rect"))
    finish(k)
