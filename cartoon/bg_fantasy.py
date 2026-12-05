"""Fantasy theme pack for bgkit (soft shaded flat 2D, no outlines). Every theme moves; odd layouts are mirrored.

    outer_space      alien planet surface, ringed planets that turn, rocket (flying / on its launch pad), UFO, galaxy
    moon_surface     grey moon hills and craters, Earth turning in the sky, little rover driving, lander, moon base
    rainbow_land     pastel hills under a big rainbow, lollipop trees, rainbow waterfall, pot of gold, balloon
    candy_land       frosting ground, ice-cream hills, gingerbread house, lollipops, candy canes, cupcake castle
    dinosaur_valley  friendly long-neck / triceratops / stegosaurus, volcano with gentle smoke, ferns, pterodactyl
    fairy_garden     giant flowers, mushroom houses, glowing fairies, sparkles, dandelion seeds
    cloud_kingdom    castle on the clouds, rainbow bridge, floating islands, waving flags
    toy_land         giant blocks, toy soldiers, spinning tops, toy train, jack-in-the-box, bouncing ball
    pirate_cove      sea with a rocking pirate ship, palm tree, treasure chest, crab, rocks
    dream_night      bedtime: sleepy moon with a face, floating stars, sheep jumping over a fence

Night-only themes (space, moon, dream) are drawn in their own night colours, so they are lifted above the kit's
night tint (see untint()).
"""
import math
import bgkit
from bgkit import mix, grad


# ============================================================================================ helpers
def rg(id_, stops, cx=0.5, cy=0.5, r=0.5):
    """radial gradient; stops = (offset, colour, opacity)"""
    return (f'<radialGradient id="{id_}" cx="{cx}" cy="{cy}" r="{r}">'
            + "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in stops) + '</radialGradient>')


def G(x, y, s=1.0, inner="", flip=False):
    return f'<g transform="translate({x:.0f} {y:.0f}) scale({-s if flip else s:.3f} {s:.3f})">{inner}</g>'


def rep(t0, t1, d):
    return int((t1 - t0) / d) + 1


def loop(k, sel, props, period, yoyo=True, ease="sine.inOut", delay=0.0):
    def f(st, t0, t1):
        pr = dict(props)
        pr.update(duration=period, repeat=rep(t0, t1, period), ease=ease)
        if yoyo:
            pr["yoyo"] = True
        st.tw(sel, pr, t0 - delay)
    k.anim(f)


def spin(k, sel, deg_per_s, origin="0 0"):
    k.anim(lambda st, t0, t1: st.tw(sel, {"rotation": deg_per_s * (t1 - t0), "svgOrigin": origin, "duration": t1 - t0, "ease": "none"}, t0))


def star4(r, x=0, y=0):
    q = r * 0.16
    return (f'M{x} {y - r} Q{x + q} {y - q} {x + r} {y} Q{x + q} {y + q} {x} {y + r} Q{x - q} {y + q} {x - r} {y} Q{x - q} {y - q} {x} {y - r}z')


def star5(r, x=0, y=0, inner=0.5):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * inner
        pts.append(f"{x + rr * math.cos(a):.1f} {y + rr * math.sin(a):.1f}")
    return "M" + " L".join(pts) + "z"


def sparkles(k, n, box, cols=("#ffffff", "#fff3a0", "#ffd0f0"), layer="lights", rmin=8, rmax=18, avoid_stage=False):
    """twinkling 4-point sparkles in box (x0, y0, x1, y1) given in theme coords (mirrored by k.X)"""
    ids = []
    x0, y0, x1, y1 = box
    for i in range(n):
        x = k.rnd.uniform(x0, x1)
        y = k.rnd.uniform(y0, y1)
        if avoid_stage and 500 < x < 1420 and y > 420:
            y = k.rnd.uniform(y0, 400)
        sid = k.id("sk")
        ids.append(sid)
        k.add(layer, f'<g transform="translate({k.X(x):.0f} {y:.0f})"><path id="{sid}" d="{star4(k.rnd.uniform(rmin, rmax))}" fill="{cols[i % len(cols)]}"/></g>')

    def tw(st, t0, t1):
        for i, sid in enumerate(ids):
            d = 0.55 + (i % 4) * 0.18
            st.tw(f"#{sid}", {"scale": 0.15, "opacity": 0.2, "rotation": 45, "svgOrigin": "0 0", "duration": d, "yoyo": True,
                              "repeat": rep(t0, t1, d), "ease": "sine.inOut"}, t0 - (i % 6) * 0.21)
    k.anim(tw)


def untint(k):
    """night-only themes have their own night palette: move everything above the kit's night multiply overlay"""
    k.L["lights"] = sum((k.L[n] for n in ("sky", "far", "mid", "ground", "props")), []) + k.L["lights"]
    for n in ("sky", "far", "mid", "ground", "props"):
        k.L[n] = []


def puff_cloud(cid, x, y, s, col="#ffffff", shade="#e6ecff"):
    return (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><g id="{cid}"><ellipse cx="0" cy="12" rx="130" ry="36" fill="{shade}"/>'
            f'<circle cx="-70" cy="0" r="44" fill="{col}"/><circle cx="-10" cy="-30" r="62" fill="{col}"/><circle cx="62" cy="-8" r="50" fill="{col}"/>'
            f'<ellipse cx="0" cy="10" rx="122" ry="32" fill="{col}"/><ellipse cx="-24" cy="-48" rx="26" ry="14" fill="#fff" opacity="0.6"/></g></g>')


def crater(x, y, rx, dark, light):
    ry = rx * 0.3
    return (f'<ellipse cx="{x:.0f}" cy="{y + ry * 0.15:.0f}" rx="{rx:.0f}" ry="{ry:.0f}" fill="{light}"/>'
            f'<ellipse cx="{x:.0f}" cy="{y - ry * 0.05:.0f}" rx="{rx * 0.84:.0f}" ry="{ry * 0.72:.0f}" fill="{dark}"/>')


def planet_ground(k, y, cols, rim=None, craters=None, bump=40):
    """convex planet horizon: top at y in the middle, lower at the edges"""
    gid = k.id("pg")
    k.defs_add(grad(gid, list(cols)))
    d = f"M-20 1100 L-20 {y + bump} Q960 {y - bump} 1940 {y + bump} L1940 1100z"
    out = f'<path d="{d}" fill="url(#{gid})"/>'
    if rim:
        out += f'<path d="M-20 {y + bump} Q960 {y - bump} 1940 {y + bump}" fill="none" stroke="{rim}" stroke-width="10" opacity="0.8"/>'
    if craters:
        dark, light, spots = craters
        for (x, yy, r) in spots:
            out += crater(k.X(x), yy, r, dark, light)
    k.add("ground", out)


def planet(k, x, y, r, base, dark, light, ring=None, kind="spots", speed=1.0, face=False, tilt=-14):
    """a turning planet: its markings slide across inside a clip (that reads as spinning).
    kind: spots | bands | earth.  ring = colour of a tilted ring (back half behind, front half in front)."""
    pid = k.id("pl")
    k.defs_add(f'<clipPath id="{pid}c"><circle r="{r}"/></clipPath>')
    k.defs_add(rg(pid + "sh", [(0, "#ffffff", 0.0), (0.62, "#ffffff", 0.0), (1, "#10083a", 0.45)], cx=0.38, cy=0.36, r=0.75))
    w = 2 * r
    marks = ""
    rnd = k.rnd
    if kind == "bands":
        for j in range(-3, 4):
            yy = j * r * 0.27
            c = (dark, light)[j % 2]
            marks += f'<path d="M{-r * 3} {yy:.0f} Q{-r * 2} {yy - r * 0.08:.0f} {-r} {yy:.0f} T{r} {yy:.0f} T{r * 3} {yy:.0f}" stroke="{c}" stroke-width="{r * 0.13:.0f}" fill="none" opacity="0.85"/>'
        marks += f'<ellipse cx="{r * 0.3:.0f}" cy="{r * 0.3:.0f}" rx="{r * 0.22:.0f}" ry="{r * 0.12:.0f}" fill="{dark}"/>'
        marks += f'<ellipse cx="{r * 0.3 - w:.0f}" cy="{r * 0.3:.0f}" rx="{r * 0.22:.0f}" ry="{r * 0.12:.0f}" fill="{dark}"/>'
    else:
        spots = []
        for j in range(7 if kind == "spots" else 6):
            spots.append((rnd.uniform(-r, r), rnd.uniform(-r * 0.75, r * 0.75), rnd.uniform(0.1, 0.24) * r * (1.6 if kind == "earth" else 1)))
        for (sx, sy, sr) in spots:
            for off in (0, -w):
                if kind == "earth":
                    marks += (f'<path d="M{sx + off - sr:.0f} {sy:.0f} Q{sx + off - sr * 0.6:.0f} {sy - sr * 0.9:.0f} {sx + off + sr * 0.2:.0f} {sy - sr * 0.7:.0f} '
                              f'Q{sx + off + sr * 1.1:.0f} {sy - sr * 0.4:.0f} {sx + off + sr * 0.8:.0f} {sy + sr * 0.4:.0f} Q{sx + off + sr * 0.2:.0f} {sy + sr * 1.1:.0f} {sx + off - sr * 0.5:.0f} {sy + sr * 0.6:.0f}z" fill="{dark}"/>')
                else:
                    marks += f'<circle cx="{sx + off:.0f}" cy="{sy:.0f}" r="{sr:.0f}" fill="{dark}"/><circle cx="{sx + off - sr * 0.2:.0f}" cy="{sy - sr * 0.2:.0f}" r="{sr * 0.55:.0f}" fill="{light}" opacity="0.5"/>'
    clouds = ""
    if kind == "earth":
        for j in range(4):
            cx_, cy_ = rnd.uniform(-r, r), rnd.uniform(-r * 0.7, r * 0.7)
            for off in (0, -w):
                clouds += f'<ellipse cx="{cx_ + off:.0f}" cy="{cy_:.0f}" rx="{r * 0.3:.0f}" ry="{r * 0.07:.0f}" fill="#ffffff" opacity="0.85"/>'
    ring_back = ring_front = ""
    if ring:
        ring_back = (f'<g transform="rotate({tilt})"><path d="M{-r * 1.75:.0f} 0 A{r * 1.75:.0f} {r * 0.42:.0f} 0 0 1 {r * 1.75:.0f} 0" fill="none" stroke="{ring}" stroke-width="{r * 0.16:.0f}" opacity="0.9"/>'
                     f'<path d="M{-r * 1.45:.0f} 0 A{r * 1.45:.0f} {r * 0.32:.0f} 0 0 1 {r * 1.45:.0f} 0" fill="none" stroke="{mix(ring, "#ffffff", 0.4)}" stroke-width="{r * 0.07:.0f}" opacity="0.8"/></g>')
        ring_front = (f'<g transform="rotate({tilt})"><path d="M{-r * 1.75:.0f} 0 A{r * 1.75:.0f} {r * 0.42:.0f} 0 0 0 {r * 1.75:.0f} 0" fill="none" stroke="{ring}" stroke-width="{r * 0.16:.0f}"/>'
                      f'<path d="M{-r * 1.45:.0f} 0 A{r * 1.45:.0f} {r * 0.32:.0f} 0 0 0 {r * 1.45:.0f} 0" fill="none" stroke="{mix(ring, "#ffffff", 0.4)}" stroke-width="{r * 0.07:.0f}"/></g>')
    fc = ""
    if face:
        fc = (f'<path d="M{-r * 0.42:.0f} {-r * 0.05:.0f} q{r * 0.12:.0f} {-r * 0.14:.0f} {r * 0.24:.0f} 0 M{r * 0.18:.0f} {-r * 0.05:.0f} q{r * 0.12:.0f} {-r * 0.14:.0f} {r * 0.24:.0f} 0" '
              f'stroke="#3a2a5a" stroke-width="{r * 0.06:.0f}" fill="none" stroke-linecap="round"/>'
              f'<path d="M{-r * 0.2:.0f} {r * 0.22:.0f} Q0 {r * 0.42:.0f} {r * 0.2:.0f} {r * 0.22:.0f}" stroke="#3a2a5a" stroke-width="{r * 0.06:.0f}" fill="none" stroke-linecap="round"/>'
              f'<ellipse cx="{-r * 0.5:.0f}" cy="{r * 0.2:.0f}" rx="{r * 0.12:.0f}" ry="{r * 0.07:.0f}" fill="#ff7aa8" opacity="0.6"/>'
              f'<ellipse cx="{r * 0.5:.0f}" cy="{r * 0.2:.0f}" rx="{r * 0.12:.0f}" ry="{r * 0.07:.0f}" fill="#ff7aa8" opacity="0.6"/>')
    glow = f'<circle r="{r * 1.35:.0f}" fill="{light}" opacity="0.12"/>'
    svg = (f'<g transform="translate({x:.0f} {y:.0f})">{glow}{ring_back}<circle r="{r}" fill="{base}"/>'
           f'<g clip-path="url(#{pid}c)"><g id="{pid}m">{marks}</g><g id="{pid}k">{clouds}</g></g>'
           f'<circle r="{r}" fill="url(#{pid}sh)"/><ellipse cx="{-r * 0.38:.0f}" cy="{-r * 0.45:.0f}" rx="{r * 0.22:.0f}" ry="{r * 0.12:.0f}" fill="#fff" opacity="0.35" transform="rotate(-30 {-r * 0.38:.0f} {-r * 0.45:.0f})"/>'
           f'{fc}{ring_front}</g>')
    per = 16 / speed
    k.anim(lambda st, t0, t1: st.tw(f"#{pid}m", {"x": w, "duration": per, "repeat": rep(t0, t1, per), "ease": "none"}, t0 - per * 0.3))
    if clouds:
        k.anim(lambda st, t0, t1: st.tw(f"#{pid}k", {"x": w, "duration": per * 0.7, "repeat": rep(t0, t1, per * 0.7), "ease": "none"}, t0 - per * 0.5))
    return svg


def rocket_svg(fid, body="#ffffff", trim="#ff4a5a", win="#5ac8ff", flame=True):
    """rocket pointing up, nozzle at (0, 0), ~320 tall"""
    f = ""
    if flame:
        f = (f'<g id="{fid}"><path d="M-34 0 Q-30 70 0 150 Q30 70 34 0z" fill="#ff8a2a"/><path d="M-22 0 Q-18 50 0 105 Q18 50 22 0z" fill="#ffd23a"/>'
             f'<path d="M-10 0 Q-8 26 0 56 Q8 26 10 0z" fill="#fffbe0"/></g>')
    return (f + f'<rect x="-32" y="-22" width="64" height="26" rx="8" fill="#8a8fa8"/>'
            f'<path d="M-62 -100 Q-110 -60 -100 10 L-56 -30z" fill="{trim}"/><path d="M62 -100 Q110 -60 100 10 L56 -30z" fill="{trim}"/>'
            f'<path d="M0 -330 Q78 -250 68 -110 Q64 -40 52 -18 L-52 -18 Q-64 -40 -68 -110 Q-78 -250 0 -330z" fill="{body}"/>'
            f'<path d="M30 -300 Q76 -230 66 -110 Q62 -40 52 -18 L28 -18 Q44 -120 30 -300z" fill="#000" opacity="0.08"/>'
            f'<path d="M0 -330 Q40 -298 56 -250 L-56 -250 Q-40 -298 0 -330z" fill="{trim}"/>'
            f'<circle cy="-170" r="38" fill="#c8d0e8"/><circle cy="-170" r="28" fill="{win}"/><ellipse cx="-9" cy="-180" rx="9" ry="6" fill="#fff" opacity="0.8"/>'
            f'<rect x="-8" y="-110" width="16" height="92" rx="8" fill="{trim}"/>')


def ufo_svg(lid, beam_id=None):
    lights = "".join(f'<circle class="{lid}" cx="{x}" cy="6" r="9" fill="{c}"/>' for x, c in ((-80, "#ff6fb0"), (-40, "#ffe14a"), (0, "#6affc8"), (40, "#ff6fb0"), (80, "#ffe14a")))
    beam = (f'<path id="{beam_id}" d="M-40 24 L-120 300 L120 300 L40 24z" fill="#b8fff0" opacity="0.28"/>' if beam_id else "")
    return (f'{beam}<ellipse cx="0" cy="-26" rx="54" ry="46" fill="#bff6ff" opacity="0.85"/><ellipse cx="-16" cy="-44" rx="16" ry="10" fill="#fff" opacity="0.8"/>'
            f'<ellipse cx="0" cy="4" rx="130" ry="34" fill="#9aa6d8"/><ellipse cx="0" cy="-4" rx="124" ry="26" fill="#c8d0f4"/>'
            f'<ellipse cx="0" cy="18" rx="70" ry="14" fill="#6a76a8"/>{lights}')


# ============================================================================================ outer space
def space_backdrop(k, top=("#090a2e", "#1c1656", "#3b2378")):
    p = k.p
    k.defs_add(grad(p + "spc", list(top)))
    k.add("sky", f'<rect width="1920" height="1080" fill="url(#{p}spc)"/>')
    for i, (x, y, rx, ry, c, a) in enumerate(((k.X(420), 360, 620, 300, "#ff5fc8", 0.22), (k.X(1500), 520, 560, 260, "#3fd8ff", 0.16), (k.X(1000), 160, 500, 200, "#9a6aff", 0.18))):
        nid = k.id("nb")
        k.defs_add(rg(nid, [(0, c, a), (0.5, c, a * 0.5), (1, c, 0)]))
        k.add("sky", f'<ellipse id="{nid}e" cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="url(#{nid})"/>')
        loop(k, f"#{nid}e", {"opacity": 0.55}, 3.2 + i * 0.7)
    k.stars(110, ymax=860)


def crystals(k, x, y, s, cols=("#7af0ff", "#c08aff"), flip=False):
    cid = k.id("cr")
    c1, c2 = cols
    inner = (f'<g id="{cid}g"><ellipse cx="0" cy="-60" rx="120" ry="110" fill="{c1}" opacity="0.18"/></g>'
             f'<path d="M-60 0 L-74 -90 L-50 -140 L-34 -86 L-30 0z" fill="{c2}"/><path d="M-50 -140 L-34 -86 L-30 0 L-44 0z" fill="#fff" opacity="0.25"/>'
             f'<path d="M-24 0 L-30 -150 L0 -220 L26 -150 L22 0z" fill="{c1}"/><path d="M0 -220 L26 -150 L22 0 L4 0z" fill="#000" opacity="0.1"/>'
             f'<path d="M-6 -200 L-12 -150 L-4 -60" stroke="#fff" stroke-width="6" fill="none" opacity="0.6" stroke-linecap="round"/>'
             f'<path d="M24 0 L30 -70 L58 -110 L70 -60 L60 0z" fill="{mix(c2, c1, 0.5)}"/>'
             f'<ellipse cx="0" cy="2" rx="90" ry="12" fill="#000" opacity="0.15"/>')
    k.add("props", G(x, y, s, inner, flip))
    loop(k, f"#{cid}g", {"opacity": 0.2, "scale": 0.8, "svgOrigin": "0 -60"}, 1.4 + k.rnd.random() * 0.6)


def alien_plant(k, x, y, s, col="#ff7ad8", bulb="#fff27a", flip=False):
    aid = k.id("ap")
    inner = (f'<path d="M-30 0 Q-60 -60 -40 -110" stroke="{mix(col, "#3a1a5a", 0.3)}" stroke-width="12" fill="none" stroke-linecap="round"/>'
             f'<path d="M20 0 Q50 -50 40 -90" stroke="{mix(col, "#3a1a5a", 0.3)}" stroke-width="10" fill="none" stroke-linecap="round"/>'
             f'<g id="{aid}"><path d="M0 0 Q-20 -100 10 -200" stroke="{col}" stroke-width="16" fill="none" stroke-linecap="round"/>'
             f'<circle cx="10" cy="-214" r="44" fill="{bulb}" opacity="0.25"/><circle cx="10" cy="-214" r="28" fill="{bulb}"/><circle cx="2" cy="-222" r="9" fill="#fff" opacity="0.8"/></g>'
             f'<circle cx="-40" cy="-118" r="18" fill="{bulb}"/><circle cx="40" cy="-98" r="14" fill="{bulb}"/>'
             f'<ellipse cx="-4" cy="0" rx="70" ry="22" fill="{mix(col, "#3a1a5a", 0.4)}"/><ellipse cx="-14" cy="-8" rx="40" ry="10" fill="{col}" opacity="0.6"/>')
    k.add("props", G(x, y, s, inner, flip))
    loop(k, f"#{aid}", {"rotation": 7, "svgOrigin": "0 0"}, 1.8 + k.rnd.random() * 0.8, delay=k.rnd.random())


@bgkit.theme("outer_space", times=("night",), weathers=("clear",), arrangements=3, kind="fantasy")
def outer_space(k):
    X, fl = k.X, k.mirror
    space_backdrop(k)
    if k.arr == 0:      # alien crystal planet, ringed planet, rocket flying past
        k.add("far", planet(k, X(330), 250, 120, "#ffa25a", "#e8703a", "#ffd08a", ring="#ffe08a", kind="bands", speed=1.0))
        k.add("far", planet(k, X(1580), 170, 58, "#7ad0ff", "#4a9ae8", "#c8f0ff", kind="spots", speed=1.6))
        k.add("far", planet(k, X(1120), 110, 26, "#ff8ad8", "#d85ab8", "#ffd0f0", kind="spots", speed=2.0))
        planet_ground(k, 830, ("#b47aff", "#7a4ad8", "#5a32a8"), rim="#d8b8ff",
                      craters=("#6a3cc0", "#c89aff", [(300, 960, 110), (1640, 990, 130), (980, 1030, 70), (760, 900, 50), (1250, 920, 60)]))
        crystals(k, X(170), 900, 1.15, flip=fl)
        crystals(k, X(1780), 930, 1.0, ("#ffb0f0", "#7af0ff"), flip=not fl)
        crystals(k, X(430), 870, 0.6, ("#a0ffd8", "#ffb0f0"), flip=not fl)
        # the rocket flies through the upper sky, bottom-left to top-right (mirrored: right to left)
        rid, fid = k.id("rk"), k.id("fl")
        sgn = -1 if fl else 1
        k.add("mid", f'<g id="{rid}" transform="translate({X(-300)} 700) rotate({62 * sgn}) scale(0.62)">{rocket_svg(fid)}</g>')
        k.anim(lambda st, t0, t1: st.tw(f"#{fid}", {"scaleY": 1.35, "scaleX": 0.85, "svgOrigin": "0 0", "duration": 0.09, "yoyo": True, "repeat": rep(t0, t1, 0.09), "ease": "sine.inOut"}, t0))

        def fly(st, t0, t1):
            t = t0 - 2.0
            while t < t1:
                st.tw(f"#{rid}", {"x": X(-300), "y": 700}, t, "set")
                st.tw(f"#{rid}", {"x": X(2250), "y": 60, "duration": 7.5, "ease": "none"}, t)
                t += 9.0
        k.anim(fly)
    elif k.arr == 1:    # rocket waiting on its launch pad, big gas giant, satellite
        k.add("far", planet(k, X(380), 260, 170, "#ff9aa8", "#e86a8a", "#ffd0d8", kind="bands", speed=0.7, face=True))
        k.add("far", planet(k, X(1180), 130, 40, "#ffe27a", "#e8b84a", "#fff4c0", kind="spots", speed=1.8))
        sat = k.id("sat")
        k.add("far", f'<g transform="translate({X(800)} 330)"><g id="{sat}"><rect x="-90" y="-16" width="60" height="32" fill="#5a8aff"/><rect x="30" y="-16" width="60" height="32" fill="#5a8aff"/>'
                     f'<path d="M-90 0 h180" stroke="#c8d0e8" stroke-width="4"/><path d="M-70 -16 v32 M-50 -16 v32 M50 -16 v32 M70 -16 v32" stroke="#8ab0ff" stroke-width="3"/>'
                     f'<rect x="-22" y="-26" width="44" height="52" rx="8" fill="#e8ecf8"/><circle cy="-34" r="10" fill="#ff5a6a"/></g></g>')
        k.anim(lambda st, t0, t1: st.tw(f"#{sat}", {"x": 260 if not fl else -260, "y": -60, "rotation": 50, "svgOrigin": "0 0", "duration": t1 - t0 + 2, "ease": "none"}, t0 - 1))
        planet_ground(k, 834, ("#6ae8d8", "#2fb8b0", "#1e8a90"), rim="#b8fff4",
                      craters=("#1f9a98", "#8ff0e4", [(260, 950, 120), (1000, 1020, 80), (720, 880, 46), (1200, 900, 56), (1820, 1040, 90)]))
        # launch pad + rocket on the right
        rx = X(1660)
        smoke_ids = [k.id("sm") for _ in range(4)]
        fid = k.id("fl")
        pad = (f'<rect x="-150" y="-30" width="300" height="40" rx="12" fill="#5a6488"/><rect x="-150" y="-30" width="300" height="12" rx="6" fill="#8a94b8"/>'
               f'<rect x="96" y="-500" width="26" height="480" fill="#ff8a3a"/>' + "".join(f'<path d="M96 {-480 + j * 60} l26 30" stroke="#d8662a" stroke-width="6"/>' for j in range(8))
               + f'<rect x="60" y="-330" width="50" height="12" fill="#ff8a3a"/>')
        k.add("props", G(rx, 850, 1.0, pad, fl))
        rkt, blink = k.id("rk"), k.id("bl")
        k.add("props", G(rx, 820, 1.0, f'<g id="{rkt}"><g transform="scale(1.15)">{rocket_svg(fid, flame=False)}</g></g>'
                                         f'<circle id="{blink}" cx="109" cy="-512" r="12" fill="#ff5a6a"/>', fl))
        k.add("props", "".join(f'<circle id="{sid}" cx="{rx + (j - 1.5) * 70:.0f}" cy="836" r="{34 + j % 2 * 10}" fill="#f0f0ff" opacity="0.85"/>' for j, sid in enumerate(smoke_ids)))
        loop(k, f"#{rkt}", {"x": 2.5, "y": -2}, 0.07, ease="none")
        loop(k, f"#{blink}", {"opacity": 0.15}, 0.5, ease="steps(1)")

        def smoke(st, t0, t1):
            for j, sid in enumerate(smoke_ids):
                st.tw(f"#{sid}", {"x": (j - 1.5) * 90, "y": -40, "scale": 1.8, "opacity": 0, "svgOrigin": f"{rx + (j - 1.5) * 70:.0f} 840",
                                  "duration": 1.8, "repeat": rep(t0, t1, 1.8), "ease": "power1.out"}, t0 - j * 0.45)
        k.anim(smoke)
        for (x, y, s) in ((240, 900, 1.0), (520, 875, 0.6)):
            k.add("props", G(X(x), y, s, '<ellipse cx="0" cy="0" rx="80" ry="22" fill="#000" opacity="0.15"/><path d="M-70 0 Q-80 -70 -10 -84 Q60 -90 74 -20 Q76 0 60 4z" fill="#3fa8a8"/>'
                                          '<path d="M-40 -60 Q0 -84 40 -64" stroke="#8ff0e4" stroke-width="10" fill="none" stroke-linecap="round" opacity="0.7"/>'))
    else:               # UFO, spiral galaxy, comet, glowing alien plants
        gal = k.id("gx")
        arms = "".join(f'<path d="M0 0 Q60 -10 90 -60 Q110 -110 70 -150" stroke="{c}" stroke-width="{w}" fill="none" stroke-linecap="round" opacity="0.6" transform="rotate({a})"/>'
                       for a, c, w in ((0, "#c8a8ff", 22), (120, "#ff9ad8", 20), (240, "#9ae0ff", 22), (60, "#ffffff", 6), (180, "#ffffff", 6), (300, "#ffffff", 6)))
        k.add("far", f'<g transform="translate({X(1450)} 230) scale(1 0.62)"><g id="{gal}"><circle r="150" fill="#b48aff" opacity="0.12"/>{arms}<circle r="34" fill="#fff6d8"/><circle r="56" fill="#fff6d8" opacity="0.3"/></g></g>')
        spin(k, f"#{gal}", 14)
        k.add("far", planet(k, X(220), 170, 64, "#9affb8", "#4ad89a", "#d8ffe8", ring="#ff9ad8", kind="spots", speed=1.3, tilt=12))
        com = k.id("cm")
        k.add("far", f'<g id="{com}" opacity="0"><path d="M0 0 L-260 -90 L-250 -70z" fill="#bff6ff" opacity="0.5"/><path d="M0 -8 L-200 -100 L-200 -86 L0 8z" fill="#fff" opacity="0.35"/><circle r="14" fill="#fff"/><circle r="26" fill="#bff6ff" opacity="0.4"/></g>')

        def comet(st, t0, t1):
            t = t0 + 0.4
            while t < t1:
                st.tw(f"#{com}", {"x": X(300), "y": 80, "opacity": 1, "scaleX": -1 if fl else 1}, t, "set")
                st.tw(f"#{com}", {"x": X(1500), "y": 330, "duration": 5.0, "ease": "none"}, t)
                st.tw(f"#{com}", {"opacity": 0, "duration": 0.6}, t + 4.4)
                t += 7.0
        k.anim(comet)
        planet_ground(k, 832, ("#ffb07a", "#ff7a8a", "#d8507a"), rim="#ffd8b0",
                      craters=("#e0607a", "#ffc0a0", [(330, 980, 120), (1560, 960, 100), (980, 1040, 76), (720, 890, 40), (1280, 900, 50)]))
        alien_plant(k, X(150), 900, 1.2, flip=fl)
        alien_plant(k, X(330), 870, 0.75, "#8af0ff", "#ffb0f0", flip=not fl)
        alien_plant(k, X(1830), 930, 1.1, "#b08aff", "#a0ffd8", flip=not fl)
        alien_plant(k, X(1620), 880, 0.7, flip=fl)
        uid, lid, bid = k.id("ufo"), k.id("ul"), k.id("ub")
        k.add("mid", f'<g transform="translate({X(360)} 430) scale(0.9)"><g id="{uid}">{ufo_svg(lid, bid)}</g></g>')
        loop(k, f"#{uid}", {"y": -36, "rotation": 4, "svgOrigin": "0 0"}, 1.6)
        loop(k, f"#{bid}", {"opacity": 0.08}, 0.9)
        k.anim(lambda st, t0, t1: st.tw(f".{lid}", {"opacity": 0.25, "duration": 0.3, "yoyo": True, "repeat": rep(t0, t1, 0.3), "stagger": 0.12, "ease": "none"}, t0))
    sparkles(k, 10, (40, 40, 1880, 600), cols=("#ffffff", "#fff3a0", "#bff6ff"), layer="sky", rmin=7, rmax=14)
    untint(k)


# ============================================================================================ moon surface
def earth(k, x, y, r):
    return planet(k, x, y, r, "#3a9aff", "#4fc85a", "#bfe6ff", kind="earth", speed=0.8)


def rover(k, x, y, s, flip=False, roam=110):
    rid, wid, aid, lid, did = k.id("rv"), k.id("wh"), k.id("an"), k.id("lt"), k.id("ds")
    wheel = lambda cx: (f'<g transform="translate({cx} 0)"><circle r="26" fill="#4a4e68"/><circle r="15" fill="#9aa2c0"/>'
                        f'<g class="{wid}"><path d="M-15 0 H15 M0 -15 V15" stroke="#4a4e68" stroke-width="5"/></g></g>')
    inner = (f'<g id="{rid}"><ellipse cx="0" cy="26" rx="120" ry="12" fill="#000" opacity="0.18"/>'
             f'<path d="M-90 -10 L-70 -40 L70 -40 L90 -10z" fill="#8a90b0"/>'
             f'<rect x="-100" y="-74" width="200" height="56" rx="16" fill="#f4f4fa"/><rect x="-100" y="-34" width="200" height="16" rx="6" fill="#d8dcea"/>'
             f'<rect x="40" y="-66" width="46" height="30" rx="8" fill="#5ac8ff"/><rect x="46" y="-62" width="14" height="10" rx="3" fill="#fff" opacity="0.7"/>'
             f'<rect x="-92" y="-108" width="130" height="20" rx="4" fill="#3a5ad8" transform="rotate(-6 -27 -98)"/>'
             f'<path d="M-80 -108 v20 M-50 -110 v20 M-20 -112 v20 M10 -114 v20" stroke="#7a9aff" stroke-width="3" transform="rotate(-6 -27 -98)"/>'
             f'<path d="M-30 -88 v-14" stroke="#8a90b0" stroke-width="6"/>'
             f'<path d="M70 -74 V-140" stroke="#8a90b0" stroke-width="6"/><g transform="translate(70 -146)"><g id="{did}"><path d="M-26 -10 Q0 26 26 -10z" fill="#e8ecf8"/><path d="M0 0 L0 -22" stroke="#8a90b0" stroke-width="4"/><circle cy="-24" r="5" fill="#ff5a6a"/></g></g>'
             f'<circle id="{lid}" cx="96" cy="-50" r="8" fill="#fff27a"/>'
             + wheel(-64) + wheel(0) + wheel(64) + '</g>')
    k.add("props", G(x, y, s, inner, flip))
    d = roam / 40
    k.anim(lambda st, t0, t1: st.tw(f"#{rid}", {"x": -roam, "duration": d, "yoyo": True, "repeat": rep(t0, t1, d), "ease": "sine.inOut"}, t0))
    k.anim(lambda st, t0, t1: st.tw(f".{wid}", {"rotation": -360 * (t1 - t0) / 2.0, "svgOrigin": "0 0", "duration": t1 - t0, "ease": "none"}, t0))
    loop(k, f"#{did}", {"rotation": 35, "svgOrigin": "0 0"}, 1.3)
    loop(k, f"#{lid}", {"opacity": 0.1}, 0.4, ease="steps(1)")


def lander(k, x, y, s, flip=False):
    lid = k.id("ld")
    inner = (f'<ellipse cx="0" cy="6" rx="190" ry="18" fill="#000" opacity="0.18"/>'
             f'<path d="M-70 -110 L-150 0 M70 -110 L150 0 M-40 -100 L-70 0 M40 -100 L70 0" stroke="#c8ccdc" stroke-width="10" stroke-linecap="round"/>'
             f'<ellipse cx="-150" cy="2" rx="30" ry="8" fill="#a8acc0"/><ellipse cx="150" cy="2" rx="30" ry="8" fill="#a8acc0"/>'
             f'<ellipse cx="-70" cy="2" rx="22" ry="6" fill="#a8acc0"/><ellipse cx="70" cy="2" rx="22" ry="6" fill="#a8acc0"/>'
             f'<path d="M-100 -170 L100 -170 L120 -110 L80 -80 L-80 -80 L-120 -110z" fill="#ffc83a"/><path d="M40 -170 L100 -170 L120 -110 L80 -80 L50 -80z" fill="#e8a020"/>'
             f'<path d="M-60 -150 L-20 -100 M10 -160 L40 -110" stroke="#fff3a0" stroke-width="6" opacity="0.6" stroke-linecap="round"/>'
             f'<path d="M-80 -170 L-60 -280 L60 -280 L80 -170z" fill="#eef0f8"/><path d="M30 -280 L60 -280 L80 -170 L44 -170z" fill="#000" opacity="0.08"/>'
             f'<path d="M-30 -260 L30 -260 L26 -210 L-26 -210z" fill="#3a4a8a"/><path d="M-22 -254 L0 -254 L-6 -230 L-24 -230z" fill="#7ab0ff" opacity="0.8"/>'
             f'<path d="M-50 -280 V-330" stroke="#c8ccdc" stroke-width="6"/><circle id="{lid}" cx="-50" cy="-336" r="10" fill="#ff5a6a"/>'
             f'<rect x="-16" y="-80" width="32" height="40" fill="#8a90b0"/>')
    k.add("props", G(x, y, s, inner, flip))
    loop(k, f"#{lid}", {"opacity": 0.15}, 0.6, ease="steps(1)")


def flag(k, x, y, s, col="#ff5a8a", flip=False):
    fid = k.id("fg")
    inner = (f'<rect x="-5" y="-260" width="10" height="260" rx="4" fill="#d8dcea"/><circle cy="-262" r="9" fill="#ffd23a"/>'
             f'<g id="{fid}"><path d="M5 -250 Q60 -264 120 -250 Q118 -200 120 -160 Q60 -174 5 -160z" fill="{col}"/>'
             f'<path d="{star5(22, 62, -206)}" fill="#fff"/></g><ellipse cx="0" cy="2" rx="40" ry="8" fill="#000" opacity="0.15"/>')
    k.add("props", G(x, y, s, inner, flip))
    loop(k, f"#{fid}", {"skewY": 5, "scaleX": 0.92, "svgOrigin": "5 -205"}, 1.2)


def moon_base(k, x, y, s, flip=False):
    ids = [k.id("mb") for _ in range(3)]
    inner = (f'<ellipse cx="0" cy="6" rx="250" ry="22" fill="#000" opacity="0.18"/>'
             f'<rect x="-230" y="-60" width="140" height="64" rx="20" fill="#e8eaf4"/><rect x="-230" y="-20" width="140" height="14" fill="#c8ccdc"/>'
             f'<path d="M-160 0 A160 160 0 0 1 160 0z" fill="#bff0ff" opacity="0.55"/>'
             f'<path d="M-60 0 Q-80 -50 -50 -70 Q-30 -40 -40 0z" fill="#4fc85a"/><path d="M20 0 Q10 -80 40 -100 Q60 -60 40 0z" fill="#5ad86a"/><circle cx="38" cy="-104" r="12" fill="#ff7ad8"/>'
             f'<path d="M-160 0 A160 160 0 0 1 160 0" fill="none" stroke="#e8eaf4" stroke-width="14"/><path d="M-110 -110 A120 120 0 0 1 -20 -150" stroke="#fff" stroke-width="12" fill="none" opacity="0.7" stroke-linecap="round"/>'
             f'<rect x="150" y="-30" width="90" height="34" rx="10" fill="#e8eaf4"/><path d="M200 -30 V-150" stroke="#c8ccdc" stroke-width="8"/>'
             f'<g transform="translate(200 -160)"><g id="{ids[0]}"><path d="M-50 -20 Q0 40 50 -20z" fill="#f4f4fa"/><path d="M0 4 L0 -40" stroke="#c8ccdc" stroke-width="4"/><circle cy="-42" r="6" fill="#ff5a6a"/></g></g>'
             + "".join(f'<circle class="{ids[1]}" cx="{cx}" cy="-40" r="9" fill="{c}"/>' for cx, c in ((-200, "#ff5a6a"), (-170, "#ffe14a"), (-140, "#5affb8"), (-110, "#5ac8ff"))))
    k.add("props", G(x, y, s, inner, flip))
    loop(k, f"#{ids[0]}", {"rotation": 30, "svgOrigin": "0 0"}, 2.2)
    k.anim(lambda st, t0, t1: st.tw(f".{ids[1]}", {"opacity": 0.2, "duration": 0.35, "yoyo": True, "repeat": rep(t0, t1, 0.35), "stagger": 0.18, "ease": "none"}, t0))


def moon_ground(k, y, far_y, cols=("#d8d4e8", "#b4b0cc", "#9894b4"), far_cols=("#8e8aac", "#a8a4c4"), spots=()):
    p = k.p
    k.defs_add(grad(p + "mg", list(cols)))
    k.add("far", f'<path d="{bgkit.wave_path(far_y, 46, 4, phase=k.rnd.uniform(0, 6))}" fill="{far_cols[0]}"/>')
    k.add("far", f'<path d="{bgkit.wave_path(far_y + 60, 30, 6, phase=k.rnd.uniform(0, 6))}" fill="{far_cols[1]}"/>')
    for i in range(8):
        cx = k.rnd.uniform(0, 1920)
        k.add("far", crater(cx, far_y + 80 + k.rnd.uniform(0, 30), k.rnd.uniform(26, 60), mix(far_cols[1], "#5a5680", 0.3), mix(far_cols[1], "#ffffff", 0.3)))
    k.add("ground", f'<path d="{bgkit.wave_path(y, 18, 3, phase=k.rnd.uniform(0, 6))}" fill="url(#{p}mg)"/>')
    for (x, yy, r) in spots:
        k.add("ground", crater(k.X(x), yy, r, "#a29ec0", "#ecebf6"))
    for _ in range(26):
        x, yy = k.rnd.uniform(0, 1920), k.rnd.uniform(y + 40, 1070)
        k.add("ground", f'<ellipse cx="{x:.0f}" cy="{yy:.0f}" rx="{k.rnd.uniform(5, 14):.0f}" ry="{k.rnd.uniform(3, 6):.0f}" fill="#8a86a8" opacity="0.5"/>')


@bgkit.theme("moon_surface", times=("night",), weathers=("clear",), arrangements=3, kind="fantasy")
def moon_surface(k):
    X, fl = k.X, k.mirror
    space_backdrop(k, ("#05061c", "#10123a", "#24205a"))
    if k.arr == 0:      # Earth high on the left, lander on the right, rover on the left
        k.add("far", earth(k, X(330), 230, 100))
        moon_ground(k, 836, 690, spots=((300, 1000, 120), (1100, 1040, 80), (1500, 930, 60), (700, 900, 46)))
        lander(k, X(1650), 880, 1.05, fl)
        rover(k, X(330), 950, 0.95, not fl)
        flag(k, X(1880), 905, 0.75, flip=not fl)
    elif k.arr == 1:    # big Earth rising over the moon hills, rover right, flag left
        k.add("sky", earth(k, X(1500), 640, 250))
        moon_ground(k, 840, 670, far_cols=("#7e7aa0", "#9894b8"), spots=((1700, 1010, 130), (420, 980, 90), (900, 1050, 70)))
        rover(k, X(1650), 960, 1.1, fl)
        flag(k, X(300), 890, 1.0, "#5ac8ff", flip=fl)
        rid, fid = k.id("rk"), k.id("fl")
        k.add("mid", f'<g transform="translate({X(500)} 260) rotate({-35 if not fl else 35}) scale(0.32)"><g id="{rid}">{rocket_svg(fid, "#ffe8f0", "#7a6aff")}</g></g>')
        loop(k, f"#{rid}", {"y": -60, "svgOrigin": "0 0"}, 2.0)
        k.anim(lambda st, t0, t1: st.tw(f"#{fid}", {"scaleY": 1.4, "svgOrigin": "0 0", "duration": 0.09, "yoyo": True, "repeat": rep(t0, t1, 0.09), "ease": "none"}, t0))
    else:               # moon base with dome garden, small Earth high up, rover
        k.add("far", earth(k, X(1240), 170, 62))
        k.add("far", planet(k, X(260), 140, 40, "#ffb07a", "#e8805a", "#ffe0c0", ring="#ffe08a", kind="bands", speed=1.4))
        moon_ground(k, 832, 700, far_cols=("#9690b8", "#aca8c8"), spots=((980, 1020, 110), (1350, 920, 50), (600, 940, 60)))
        moon_base(k, X(1660), 900, 1.0, fl)
        rover(k, X(290), 960, 0.9, not fl, roam=140)
        # a big crater rim in the left foreground
        k.add("props", G(X(180), 1060, 1.0, '<ellipse cx="0" cy="0" rx="260" ry="70" fill="#ecebf6"/><ellipse cx="0" cy="-6" rx="210" ry="48" fill="#a29ec0"/>'
                                            '<ellipse cx="30" cy="4" rx="150" ry="30" fill="#8e8aac"/>', fl))
    sparkles(k, 8, (40, 40, 1880, 560), cols=("#ffffff", "#bff6ff"), layer="sky", rmin=7, rmax=13)
    untint(k)


# ============================================================================================ shared fantasy props
RB = ("#ff5a6a", "#ff9a3a", "#ffd83a", "#5ad86a", "#4ab0ff", "#9a6aff")


def pastel_sky(k, stops, a=0.45):
    """soft pastel wash over the kit sky (inserted right above the sky gradient, under sun and clouds)"""
    if k.night:
        return
    if k.time == "sunset":
        a *= 0.5
    gid = k.id("ps")
    k.defs_add(grad(gid, list(stops)))
    k.L["sky"].insert(1, f'<rect width="1920" height="1080" fill="url(#{gid})" opacity="{a}"/>')


def rainbow_arc(k, cx, cy, r, w=34, alpha=0.92, cols=RB):
    rid = k.id("rb")
    bands = "".join(f'<path d="M{cx - (r - i * w):.0f} {cy} A{r - i * w:.0f} {r - i * w:.0f} 0 0 1 {cx + r - i * w:.0f} {cy}" fill="none" stroke="{c}" stroke-width="{w + 1}"/>'
                    for i, c in enumerate(cols))
    shine = f'<path d="M{cx - (r - w * 0.3):.0f} {cy} A{r - w * 0.3:.0f} {r - w * 0.3:.0f} 0 0 1 {cx + r - w * 0.3:.0f} {cy}" fill="none" stroke="#fff" stroke-width="5" opacity="0.5"/>'
    svg = f'<g id="{rid}" opacity="{alpha}">{bands}{shine}</g>'
    loop(k, f"#{rid}", {"opacity": alpha * 0.72}, 2.4)
    return svg


def smiley_cloud(k, x, y, s, col="#ffffff", shade="#ffe0f0"):
    cid = k.id("sc")
    face = ('<circle cx="-34" cy="-6" r="7" fill="#6a4a7a"/><circle cx="20" cy="-6" r="7" fill="#6a4a7a"/>'
            '<path d="M-20 12 Q-7 24 6 12" stroke="#6a4a7a" stroke-width="5" fill="none" stroke-linecap="round"/>'
            '<ellipse cx="-52" cy="10" rx="11" ry="6" fill="#ff9ac8" opacity="0.7"/><ellipse cx="38" cy="10" rx="11" ry="6" fill="#ff9ac8" opacity="0.7"/>')
    svg = puff_cloud(cid, x, y, s, col, shade)[:-len('</g></g>')] + face + '</g></g>'
    loop(k, f"#{cid}", {"y": -14}, 1.8 + k.rnd.random(), delay=k.rnd.random())
    return svg


def lollipop(k, x, y, s=1.0, col="#ff7ac6", h=300, R=86, stripe="#ffffff"):
    lid = k.id("lp")
    pts = []
    turns = 3.2
    for i in range(90):
        t = i / 89
        a = t * turns * 2 * math.pi
        rr = R * 0.92 * t
        pts.append(f"{rr * math.cos(a):.1f} {rr * math.sin(a):.1f}")
    spiral = "M" + " L".join(pts)
    snow = ('<path d="M-70 -50 Q0 -110 70 -50 Q40 -70 0 -66 Q-40 -70 -70 -50z" fill="#fff"/>' if k.weather == "snow" else "")
    inner = (f'<rect x="-9" y="{-h}" width="18" height="{h}" rx="9" fill="#fff8f0"/>'
             f'<path d="M0 {-h} V0" stroke="#ff8aa8" stroke-width="18" stroke-dasharray="14 22" opacity="0.6"/>'
             f'<ellipse cx="0" cy="2" rx="40" ry="10" fill="#000" opacity="0.12"/>'
             f'<g transform="translate(0 {-h - R + 10})"><circle r="{R + 6}" fill="{mix(col, "#ffffff", 0.5)}"/><g id="{lid}"><circle r="{R}" fill="{col}"/>'
             f'<path d="{spiral}" fill="none" stroke="{stripe}" stroke-width="{R * 0.16:.0f}" stroke-linecap="round" opacity="0.9"/></g>'
             f'<ellipse cx="{-R * 0.4:.0f}" cy="{-R * 0.45:.0f}" rx="{R * 0.22:.0f}" ry="{R * 0.12:.0f}" fill="#fff" opacity="0.55" transform="rotate(-35 {-R * 0.4:.0f} {-R * 0.45:.0f})"/>{snow}</g>')
    spin(k, f"#{lid}", (40 + k.rnd.uniform(0, 30)) * (1 if k.rnd.random() < 0.5 else -1))
    return G(x, y, s, inner)


def balloon(k, x, y, s=1.0, cols=RB):
    bid = k.id("hb")
    k.defs_add(f'<clipPath id="{bid}c"><path d="M0 -170 C110 -170 130 -60 90 0 Q50 50 26 80 L-26 80 Q-50 50 -90 0 C-130 -60 -110 -170 0 -170z"/></clipPath>')
    stripes = "".join(f'<rect x="{-130 + i * 44}" y="-180" width="44" height="270" fill="{cols[i % len(cols)]}"/>' for i in range(6))
    inner = (f'<g id="{bid}"><g clip-path="url(#{bid}c)">{stripes}<path d="M60 -170 C130 -120 110 0 40 80 L130 80 L130 -180z" fill="#000" opacity="0.1"/></g>'
             f'<ellipse cx="-44" cy="-110" rx="18" ry="34" fill="#fff" opacity="0.35" transform="rotate(20 -44 -110)"/>'
             f'<path d="M-24 80 L-22 130 M24 80 L22 130" stroke="#8a6a4a" stroke-width="4"/>'
             f'<rect x="-30" y="128" width="60" height="44" rx="10" fill="#c8864a"/><rect x="-30" y="128" width="60" height="12" rx="6" fill="#a8642a"/></g>')
    loop(k, f"#{bid}", {"y": -40, "rotation": 4, "svgOrigin": "0 150"}, 2.6 + k.rnd.random())
    return G(x, y, s, inner)


# ============================================================================================ rainbow land
def rainbow_falls(k, x, y_top, s=1.0, flip=False):
    """pastel cliff (left of x) with a rainbow waterfall falling into a pool at y ~ 900"""
    fid = k.id("wf")
    pid = k.id("wp")
    h = 900 - y_top
    k.defs_add(f'<clipPath id="{fid}c"><rect x="0" y="0" width="132" height="{h}"/></clipPath>')
    bands = "".join(f'<rect x="{i * 22}" y="0" width="23" height="{h}" fill="{c}"/>' for i, c in enumerate(RB))
    dashes = "".join(f'<rect x="{6 + (j % 6) * 22}" y="{(j * 53) % h - h}" width="8" height="40" rx="4" fill="#fff" opacity="0.6"/>' for j in range(36))
    cliff = f"M-420 {h + 80} L-420 -30 Q-380 -76 -300 -66 Q-200 -96 -120 -52 Q-20 -44 6 -8 Q22 6 18 40 Q0 {h * 0.4:.0f} 24 {h * 0.7:.0f} L20 {h + 60}z"
    k.defs_add(f'<clipPath id="{fid}k"><path d="{cliff}"/></clipPath>')
    stones = ""
    for row, yy in enumerate(range(-40, h + 80, 84)):
        xx = -440 + (row % 2) * 60
        j = 0
        while xx < 40:
            w = 120 + ((row * 7 + j * 5) % 4) * 14
            c = ("#bfa6fa", "#d4c2ff", "#b49aee", "#c8b4ff")[(row + j) % 4]
            stones += f'<rect x="{xx}" y="{yy}" width="{w - 10}" height="76" rx="34" fill="{c}"/><rect x="{xx + 16}" y="{yy + 10}" width="{w * 0.4:.0f}" height="12" rx="6" fill="#fff" opacity="0.3"/>'
            xx += w
            j += 1
    flowers = "".join(f'<g transform="translate({fx} {fy})">' + "".join(f'<circle cx="{7 * math.cos(q):.1f}" cy="{7 * math.sin(q):.1f}" r="7" fill="{fc}"/>' for q in (0, 1.26, 2.51, 3.77, 5.03))
                      + '<circle r="5" fill="#ffd23a"/></g>' for fx, fy, fc in ((-340, -78, "#ff8ac8"), (-250, -88, "#ffffff"), (-170, -72, "#ffd23a"), (-80, -50, "#ff8ac8")))
    inner = (f'<path d="{cliff}" fill="#b49aee"/><g clip-path="url(#{fid}k)">{stones}</g>'
             f'<path d="M-410 -40 Q-300 -100 -160 -70 Q-40 -50 20 -16 Q24 6 4 8 Q-120 -30 -200 -24 Q-320 -24 -410 10z" fill="#8ff0b8"/>'
             + "".join(f'<rect x="{dx}" y="-36" width="22" height="{dl}" rx="11" fill="#8ff0b8"/>' for dx, dl in ((-380, 64), (-300, 46), (-220, 70), (-130, 50), (-50, 40)))
             + flowers
             + f'<g transform="translate(0 -4)" clip-path="url(#{fid}c)">{bands}<g id="{fid}">{dashes}<g transform="translate(0 {h})">{dashes}</g></g></g>'
             f'<ellipse cx="66" cy="{h + 30}" rx="200" ry="44" fill="#9ae8ff"/><ellipse cx="66" cy="{h + 26}" rx="160" ry="30" fill="#c8f6ff"/>'
             + "".join(f'<circle class="{pid}" cx="{66 + dx}" cy="{h + 14}" r="{r}" fill="#fff" opacity="0.9"/>' for dx, r in ((-60, 22), (-20, 30), (30, 26), (80, 22), (120, 16))))
    k.add("props", G(x, y_top, s, inner, flip))
    k.anim(lambda st, t0, t1: st.tw(f"#{fid}", {"y": h, "duration": 1.4, "repeat": rep(t0, t1, 1.4), "ease": "none"}, t0))
    k.anim(lambda st, t0, t1: st.tw(f".{pid}", {"scale": 1.25, "svgOrigin": f"66 {h + 14}", "duration": 0.5, "yoyo": True, "repeat": rep(t0, t1, 0.5), "stagger": 0.1, "ease": "sine.inOut"}, t0))


def pot_of_gold(k, x, y, s=1.0, flip=False):
    cid = k.id("cn")
    coins = "".join(f'<ellipse cx="{dx}" cy="{dy}" rx="20" ry="14" fill="#ffd23a"/><ellipse cx="{dx}" cy="{dy - 3}" rx="14" ry="8" fill="#ffe88a"/>'
                    for dx, dy in ((-60, -96), (-30, -112), (0, -104), (32, -116), (60, -98), (-14, -128), (18, -134), (-44, -120), (46, -124)))
    inner = (f'<ellipse cx="0" cy="4" rx="120" ry="18" fill="#000" opacity="0.15"/>'
             f'<path d="M-96 -90 Q-118 -20 -70 0 L70 0 Q118 -20 96 -90z" fill="#4a3a6a"/><path d="M40 -90 L96 -90 Q118 -20 70 0 L30 0 Q70 -40 40 -90z" fill="#000" opacity="0.15"/>'
             f'{coins}<rect x="-104" y="-100" width="208" height="22" rx="11" fill="#5a4a7a"/>'
             f'<path d="M-70 -60 Q-74 -30 -56 -16" stroke="#7a6a9a" stroke-width="8" fill="none" stroke-linecap="round"/>'
             f'<g transform="translate(70 -150)"><g id="{cid}"><circle r="22" fill="#ffd23a"/><circle r="15" fill="#ffe88a"/><path d="{star5(8)}" fill="#ffc21a"/></g></g>')
    k.add("props", G(x, y, s, inner, flip))
    k.anim(lambda st, t0, t1: st.tw(f"#{cid}", {"scaleX": -1, "y": -30, "svgOrigin": "0 0", "duration": 0.6, "yoyo": True, "repeat": rep(t0, t1, 0.6), "ease": "sine.inOut"}, t0))
    xx = 1920 - x if k.mirror else x       # sparkles() mirrors its box itself
    sparkles(k, 5, (xx - 120 * s, y - 260 * s, xx + 120 * s, y - 120 * s), cols=("#fff6b0", "#ffffff"), rmin=8, rmax=14)


def cotton_tree(k, x, y, s=1.0, cols=("#ffb8e0", "#ff9ad0", "#ffd8f0")):
    return k.tree(x, y, s, "round", cols=cols)


@bgkit.theme("rainbow_land", weathers=("clear", "cloudy", "windy", "snow"), arrangements=2)
def rainbow_land(k):
    X, fl = k.X, k.mirror
    k.sky()
    pastel_sky(k, ["#d8b8ff", "#ffc8e8", "#fff0d8"], 0.5)
    snow = k.weather == "snow"
    hills = ["#d8c4ff", "#ffc4e4"] if not snow else ["#eef0ff", "#f4ecfa"]
    if k.arr == 0:      # big rainbow over the whole valley, smiley clouds at its feet, lollipop trees
        k.add("far", rainbow_arc(k, 960, 820, 820, 36))
        k.far_hills(720, hills)
        c1, c2 = (("#ffffff", "#ffe0f4"), ("#fff8ff", "#e8e0ff")) if not snow else (("#ffd8ee", "#f4b8dc"), ("#dcd4ff", "#c4b8f4"))   # tinted so they show on snow
        k.add("far", smiley_cloud(k, X(250), 690, 1.4, *c1) + smiley_cloud(k, X(1680), 700, 1.3, *c2))
        k.ground(840, ("#a8f0c8", "#6ad8a0"))
        k.add("props", cotton_tree(k, X(1770), 860, 0.8, ("#c8b0ff", "#b49aff", "#e0d4ff")))
        k.add("props", lollipop(k, X(140), 880, 1.0, "#ff7ac6", 300))
        k.add("props", lollipop(k, X(400), 850, 0.7, "#8ad0ff", 280))
        k.add("props", lollipop(k, X(1560), 870, 0.95, "#ffd27a", 290))
        k.add("props", lollipop(k, X(1760), 900, 0.75, "#a8f08a", 260))
        k.add("mid", balloon(k, X(560), 230, 0.6))
    else:               # off-centre rainbow ending in a pot of gold, rainbow waterfall from a pastel cliff
        k.add("far", rainbow_arc(k, X(1260), 860, 560, 32))
        k.far_hills(730, hills)
        k.ground(844, ("#b0f0d0", "#74d8a8"))
        rainbow_falls(k, X(290), 430, 1.0, fl)
        pot_of_gold(k, X(1790), 930, 0.95, fl)
        k.add("props", lollipop(k, X(1560), 860, 0.8, "#c8a8ff", 300))
        k.add("props", cotton_tree(k, X(1480), 830, 0.55))
        k.add("sky", balloon(k, X(860), 200, 0.5, ("#ff9ac8", "#ffffff")))
        k.add("sky", smiley_cloud(k, X(560), 300, 0.7))
    sparkles(k, 14, (40, 60, 1880, 760), avoid_stage=True)
    k.butterflies(3, ("#ff6fb0", "#9a6aff", "#4ab0ff"))
    if k.night:
        k.fireflies(16)


# ============================================================================================ candy land
SPRINK = ("#ff5a8a", "#ffd23a", "#5ac8ff", "#7ae08a", "#b08aff", "#ffffff", "#ff9a3a")


def icecream_hills(k, y, cols=("#ffb0d0", "#a8ecd0", "#c89070", "#fff0c0", "#d8b8ff")):
    """big ice-cream scoop mounds with dripping cream caps along the horizon"""
    snow = k.weather == "snow"
    x = -120 + k.rnd.uniform(0, 80)
    i = 0
    while x < 2040:
        r = k.rnd.uniform(170, 250)
        c = cols[i % len(cols)]
        cap = "#ffffff" if (snow or c == "#c89070") else mix(c, "#ffffff", 0.55)
        cy = y + k.rnd.uniform(-10, 40)
        drips = "".join(f'<rect x="{x + dx - 11:.0f}" y="{cy - r * 0.62:.0f}" width="22" height="{dl:.0f}" rx="11" fill="{cap}"/>'
                        for dx, dl in ((-r * 0.55, 70), (-r * 0.2, 96), (r * 0.18, 60), (r * 0.5, 84)))
        k.add("far", f'<ellipse cx="{x:.0f}" cy="{cy:.0f}" rx="{r:.0f}" ry="{r * 0.9:.0f}" fill="{c}"/>'
                     f'<path d="M{x - r * 0.78:.0f} {cy - r * 0.55:.0f} Q{x:.0f} {cy - r * 1.25:.0f} {x + r * 0.78:.0f} {cy - r * 0.55:.0f} Q{x:.0f} {cy - r * 0.62:.0f} {x - r * 0.78:.0f} {cy - r * 0.55:.0f}z" fill="{cap}"/>'
                     f'{drips}<ellipse cx="{x - r * 0.3:.0f}" cy="{cy - r * 0.6:.0f}" rx="{r * 0.18:.0f}" ry="{r * 0.07:.0f}" fill="#fff" opacity="0.6"/>')
        if i % 3 == 1:
            k.add("far", f'<circle cx="{x + 10:.0f}" cy="{cy - r * 0.92:.0f}" r="26" fill="#ff3a5a"/><path d="M{x + 10:.0f} {cy - r * 0.92 - 24:.0f} q10 -30 30 -36" stroke="#5a8a3a" stroke-width="5" fill="none"/>'
                         f'<circle cx="{x + 2:.0f}" cy="{cy - r * 0.92 - 8:.0f}" r="7" fill="#fff" opacity="0.6"/>')
        x += r * 1.35
        i += 1


def frosting_ground(k, y, cols=("#ffd0e8", "#ff9ccc")):
    k.ground(y, cols, tufts=False, flowers=False)
    if k.weather == "snow":
        return
    for _ in range(110):
        x, yy = k.rnd.uniform(0, 1920), k.rnd.uniform(y + 26, 1075)
        a = k.rnd.uniform(0, 180)
        k.add("ground", f'<rect x="{x - 9:.0f}" y="{yy - 3:.0f}" width="18" height="6" rx="3" fill="{SPRINK[_ % len(SPRINK)]}" transform="rotate({a:.0f} {x:.0f} {yy:.0f})"/>')


def candy_cane(x, y, s=1.0, flip=False, h=240):
    inner = (f'<path d="M0 0 V{-h} A44 44 0 0 1 88 {-h}" fill="none" stroke="#ffffff" stroke-width="30" stroke-linecap="round"/>'
             f'<path d="M0 0 V{-h} A44 44 0 0 1 88 {-h}" fill="none" stroke="#ff4a6a" stroke-width="30" stroke-dasharray="20 22"/>'
             f'<path d="M-8 -10 V{-h}" stroke="#fff" stroke-width="5" opacity="0.5" stroke-linecap="round"/><ellipse cx="0" cy="4" rx="30" ry="8" fill="#000" opacity="0.12"/>')
    return G(x, y, s, inner, flip)


def gumdrop(k, x, y, s=1.0, col="#7ae08a"):
    gid = k.id("gd")
    inner = (f'<ellipse cx="0" cy="2" rx="62" ry="12" fill="#000" opacity="0.12"/><g id="{gid}"><path d="M-60 0 Q-64 -96 0 -100 Q64 -96 60 0z" fill="{col}"/>'
             f'<path d="M20 -96 Q64 -80 60 0 L30 0 Q46 -60 20 -96z" fill="#000" opacity="0.1"/><ellipse cx="-24" cy="-66" rx="12" ry="20" fill="#fff" opacity="0.5" transform="rotate(25 -24 -66)"/>'
             + "".join(f'<circle cx="{dx}" cy="{dy}" r="3.5" fill="#fff" opacity="0.7"/>' for dx, dy in ((-30, -30), (10, -50), (30, -20), (-6, -16), (-40, -60), (24, -76)))
             + ('<path d="M-46 -60 Q0 -118 46 -60 Q20 -80 0 -78 Q-24 -80 -46 -60z" fill="#fff"/>' if k.weather == "snow" else "") + '</g>')
    loop(k, f"#{gid}", {"scaleY": 0.9, "scaleX": 1.06, "svgOrigin": "0 0"}, 0.7 + k.rnd.random() * 0.3, delay=k.rnd.random())
    return G(x, y, s, inner)


def gingerbread_house(k, x, y, s=1.0, flip=False):
    sm = [k.id("sm") for _ in range(3)]
    win = "#ffe28a" if k.night else "#bfe6ff"
    gum = "".join(f'<path d="M{gx - 16} {gy} Q{gx} {gy - 32} {gx + 16} {gy}z" fill="{c}"/>'
                  for gx, gy, c in ((-140, -232, "#ff5a8a"), (-90, -276, "#ffd23a"), (-40, -320, "#5ac8ff"), (40, -320, "#7ae08a"), (90, -276, "#b08aff"), (140, -232, "#ff9a3a")))
    snow = '<path d="M-210 -238 L0 -420 L210 -238 L180 -250 L0 -398 L-180 -250z" fill="#fff"/>' if k.weather == "snow" else ""
    inner = (f'<ellipse cx="0" cy="4" rx="230" ry="20" fill="#000" opacity="0.14"/>'
             f'<rect x="90" y="-420" width="54" height="110" fill="#b8662e"/><rect x="82" y="-430" width="70" height="22" rx="10" fill="#fff"/>'
             + "".join(f'<circle id="{c}" cx="117" cy="-440" r="{18 + j * 6}" fill="#fff" opacity="0.85"/>' for j, c in enumerate(sm))
             + f'<rect x="-180" y="-250" width="360" height="250" rx="16" fill="#d0803e"/><rect x="100" y="-250" width="80" height="250" fill="#000" opacity="0.07"/>'
             f'<path d="M-180 -40 Q-150 -20 -120 -40 Q-90 -20 -60 -40 Q-30 -20 0 -40 Q30 -20 60 -40 Q90 -20 120 -40 Q150 -20 180 -40" stroke="#fff" stroke-width="10" fill="none" stroke-linecap="round"/>'
             f'<path d="M-220 -230 L0 -410 L220 -230z" fill="#ff8ac0"/><path d="M0 -410 L220 -230 L120 -230z" fill="#000" opacity="0.08"/>'
             f'<path d="M-228 -226 Q-200 -236 -190 -250 Q-170 -240 -150 -272 Q-130 -262 -110 -290 Q-90 -280 -70 -310 Q-50 -300 -30 -330 Q-10 -320 0 -410" stroke="#fff" stroke-width="14" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
             f'<path d="M228 -226 Q200 -236 190 -250 Q170 -240 150 -272 Q130 -262 110 -290 Q90 -280 70 -310 Q50 -300 30 -330 Q10 -320 0 -410" stroke="#fff" stroke-width="14" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
             f'{gum}{snow}'
             f'<path d="M-50 0 V-110 A50 50 0 0 1 50 -110 V0z" fill="#ff4a6a"/><path d="M-50 0 V-110 A50 50 0 0 1 50 -110 V0" fill="none" stroke="#fff" stroke-width="12" stroke-dasharray="16 16"/>'
             f'<circle cx="28" cy="-60" r="7" fill="#ffd23a"/>'
             + "".join(f'<rect x="{wx}" y="-190" width="74" height="74" rx="12" fill="{win}"/><path d="M{wx} -190 h74 v74 h-74z M{wx + 37} -190 v74 M{wx} -153 h74" stroke="#fff" stroke-width="8" fill="none" stroke-linejoin="round"/>'
                       for wx in (-160, 86))
             + f'<circle cx="-123" cy="-226" r="9" fill="#ff5a8a"/><circle cx="123" cy="-226" r="9" fill="#5ac8ff"/>')
    k.add("props", G(x, y, s, inner, flip))
    if k.night:
        k.add("lights", G(x, y, s, "".join(f'<circle cx="{wx + 37}" cy="-153" r="80" fill="#ffd86a" opacity="0.18"/>' for wx in (-160, 86)), flip))

    def smoke(st, t0, t1):
        for i, c in enumerate(sm):
            st.tw(f"#{c}", {"y": -150, "x": 30, "scale": 1.8, "opacity": 0, "svgOrigin": "117 -440", "duration": 2.4, "repeat": rep(t0, t1, 2.4), "ease": "none"}, t0 - i * 0.8)
    k.anim(smoke)


def cupcake(cx, cy, w, h, wrap, frost, night=False, win=True):
    """cupcake tower block, base at cy; returns svg"""
    stripes = "".join(f'<path d="M{cx - w / 2 + i * w / 6:.0f} {cy} L{cx - w / 2 * 1.15 + i * w * 1.15 / 6:.0f} {cy - h}" stroke="{mix(wrap, "#ffffff", 0.35)}" stroke-width="{w / 22:.0f}"/>' for i in range(1, 6))
    wcol = "#ffe28a" if night else "#bfe6ff"
    window = (f'<path d="M{cx - w * 0.1:.0f} {cy - h * 0.25:.0f} V{cy - h * 0.6:.0f} A{w * 0.1:.0f} {w * 0.1:.0f} 0 0 1 {cx + w * 0.1:.0f} {cy - h * 0.6:.0f} V{cy - h * 0.25:.0f}z" fill="{wcol}" stroke="#fff" stroke-width="6"/>' if win else "")
    return (f'<path d="M{cx - w / 2:.0f} {cy} L{cx - w / 2 * 1.15:.0f} {cy - h} L{cx + w / 2 * 1.15:.0f} {cy - h} L{cx + w / 2:.0f} {cy}z" fill="{wrap}"/>{stripes}{window}'
            f'<ellipse cx="{cx}" cy="{cy - h:.0f}" rx="{w * 0.66:.0f}" ry="{h * 0.36:.0f}" fill="{frost}"/>'
            f'<ellipse cx="{cx}" cy="{cy - h * 1.3:.0f}" rx="{w * 0.5:.0f}" ry="{h * 0.32:.0f}" fill="{mix(frost, "#ffffff", 0.2)}"/>'
            f'<ellipse cx="{cx}" cy="{cy - h * 1.56:.0f}" rx="{w * 0.3:.0f}" ry="{h * 0.24:.0f}" fill="{mix(frost, "#ffffff", 0.35)}"/>'
            f'<ellipse cx="{cx - w * 0.25:.0f}" cy="{cy - h * 1.36:.0f}" rx="{w * 0.12:.0f}" ry="{h * 0.07:.0f}" fill="#fff" opacity="0.6"/>')


def cupcake_castle(k, x, y, s=1.0, flip=False):
    fl_ids = [k.id("pf") for _ in range(3)]
    night = k.night

    def pennant(fx, fy, col, fid):
        return (f'<path d="M{fx} {fy} V{fy - 90}" stroke="#c8a070" stroke-width="6"/>'
                f'<g id="{fid}"><path d="M{fx + 3} {fy - 90} L{fx + 70} {fy - 72} L{fx + 3} {fy - 52}z" fill="{col}"/></g>')
    inner = (f'<ellipse cx="0" cy="6" rx="300" ry="24" fill="#000" opacity="0.14"/>'
             # side wafer towers with ice-cream cone roofs
             + "".join(f'<rect x="{tx - 40}" y="-380" width="80" height="380" fill="#f2c27a"/>'
                       + "".join(f'<path d="M{tx - 40} {yy} h80" stroke="#d8a058" stroke-width="5"/>' for yy in range(-350, 0, 40))
                       + f'<path d="M{tx - 58} -380 L{tx} -520 L{tx + 58} -380z" fill="#ffb0d0"/>'
                       f'<path d="M{tx - 58} -380 Q{tx - 30} -366 {tx} -380 Q{tx + 30} -366 {tx + 58} -380" stroke="#fff" stroke-width="10" fill="none"/>'
                       f'<rect x="{tx - 16}" y="-300" width="32" height="50" rx="16" fill="{"#ffe28a" if night else "#bfe6ff"}"/>'
                       + pennant(tx, -520, c, fid) for tx, c, fid in ((-230, "#5ac8ff", fl_ids[0]), (230, "#ffd23a", fl_ids[1])))
             + cupcake(0, 0, 340, 170, "#ff7aa8", "#fff4f8", night, win=False)
             + f'<path d="M-46 0 V-90 A46 46 0 0 1 46 -90 V0z" fill="#b8507a"/><circle cx="26" cy="-46" r="6" fill="#ffd23a"/>'
             + cupcake(0, -250, 220, 120, "#8ad0ff", "#ffe0f0", night)
             + f'<circle cx="0" cy="-470" r="34" fill="#ff3a5a"/><circle cx="-10" cy="-482" r="9" fill="#fff" opacity="0.6"/>'
             f'<path d="M0 -500 q10 -40 40 -50" stroke="#5a8a3a" stroke-width="6" fill="none"/>'
             + pennant(0, -540, "#ff5a8a", fl_ids[2])
             + "".join(f'<rect x="{sx - 6}" y="{sy - 2}" width="12" height="4" rx="2" fill="{SPRINK[i % 7]}" transform="rotate({i * 47} {sx} {sy})"/>'
                       for i, (sx, sy) in enumerate(((-120, -230), (-60, -270), (10, -244), (80, -262), (130, -226), (-40, -320), (40, -330), (-90, -300), (100, -296)))))
    k.add("props", G(x, y, s, inner, flip))
    for i, (fid, o) in enumerate(zip(fl_ids, ("-227 -500", "233 -500", "3 -520"))):
        loop(k, f"#{fid}", {"scaleX": 0.72, "skewY": 8, "svgOrigin": o}, 0.5 + i * 0.07)


def chocolate_river(k, y0, y1):
    rid = k.id("ch")
    k.defs_add(grad(rid + "g", ["#a0643a", "#7a4426"]))
    k.add("far", f'<path d="M-20 {y0} Q480 {y0 - 14} 960 {y0} T1940 {y0} L1940 {y1} L-20 {y1}z" fill="url(#{rid}g)"/>')
    swirls = "".join(f'<path d="M{x} {y0 + 16 + (i % 3) * 14} q30 -10 60 0 t60 0" stroke="#c88a5a" stroke-width="5" fill="none" stroke-linecap="round" opacity="0.8"/>'
                     for i, x in enumerate(range(-400, 2000, 170)))
    k.add("far", f'<g id="{rid}">{swirls}</g>')
    k.anim(lambda st, t0, t1: st.tw(f"#{rid}", {"x": 340, "duration": 4, "repeat": rep(t0, t1, 4), "ease": "none"}, t0))


def cone_tree(k, x, y, s=1.0, scoops=("#ffb0d0", "#a8ecd0")):
    tid = k.id("ct")
    inner = (f'<ellipse cx="0" cy="4" rx="50" ry="10" fill="#000" opacity="0.12"/>'
             f'<g id="{tid}"><path d="M-62 -230 L0 0 L62 -230z" fill="#f2c27a"/>'
             + "".join(f'<path d="M{-62 + i * 24} -230 L{-18 + i * 12} {-60 + 0}" stroke="#d8a058" stroke-width="4"/>' for i in range(0, 1))
             + '<path d="M-50 -186 L40 -230 M-40 -146 L52 -196 M-28 -100 L44 -146 M-16 -56 L30 -90 M50 -186 L-40 -230 M40 -146 L-52 -196 M28 -100 L-44 -146 M16 -56 L-30 -90" stroke="#d8a058" stroke-width="4"/>'
             f'<circle cx="0" cy="-262" r="74" fill="{scoops[0]}"/><path d="M-74 -250 Q-60 -214 -40 -236 Q-20 -206 0 -232 Q20 -206 40 -236 Q60 -214 74 -250" fill="{scoops[0]}"/>'
             f'<circle cx="0" cy="-360" r="58" fill="{scoops[1]}"/><path d="M-58 -350 Q-44 -320 -26 -340 Q-8 -316 10 -338 Q30 -318 58 -350" fill="{scoops[1]}"/>'
             f'<ellipse cx="-26" cy="-384" rx="16" ry="9" fill="#fff" opacity="0.6"/><ellipse cx="-30" cy="-290" rx="18" ry="10" fill="#fff" opacity="0.5"/>'
             f'<circle cx="0" cy="-424" r="16" fill="#ff3a5a"/>'
             + ('<path d="M-50 -390 Q0 -440 50 -390 Q20 -404 0 -402 Q-24 -404 -50 -390z" fill="#fff"/>' if k.weather == "snow" else "") + '</g>')
    k.sway(tid, 2.2, "0 0", 2.4)
    return G(x, y, s, inner)


def floating_hearts(k, n, box, cols=("#ff7ab0", "#ffb0d0", "#ff5a8a", "#ffd0e8")):
    x0, y0, x1, y1 = box
    for i in range(n):
        hid = k.id("ht")
        x, y = k.X(k.rnd.uniform(x0, x1)), k.rnd.uniform(y0, y1)
        sc = k.rnd.uniform(0.6, 1.1)
        k.add("lights", f'<g transform="translate({x:.0f} {y:.0f}) scale({sc:.2f})"><path id="{hid}" d="M0 10 C-30 -10 -24 -36 -8 -36 C0 -36 0 -28 0 -26 C0 -28 0 -36 8 -36 C24 -36 30 -10 0 10z" fill="{cols[i % len(cols)]}" opacity="0.85"/></g>')
        d = 3.5 + (i % 3) * 0.8
        k.anim(lambda st, t0, t1, hid=hid, d=d, i=i: st.tw(f"#{hid}", {"y": -220, "x": 30 if i % 2 else -30, "opacity": 0, "duration": d, "repeat": rep(t0, t1, d), "ease": "sine.out"}, t0 - i * 0.9))


@bgkit.theme("candy_land", weathers=("clear", "cloudy", "windy", "snow"), arrangements=2)
def candy_land(k):
    X, fl = k.X, k.mirror
    k.sky()
    pastel_sky(k, ["#ffc8f0", "#ffd8e8", "#fff4e0"], 0.45)
    if k.arr == 0:      # gingerbread house, giant lollipops, candy canes and gumdrops
        icecream_hills(k, 790)
        frosting_ground(k, 842)
        gingerbread_house(k, X(270), 880, 1.0, fl)
        k.add("props", lollipop(k, X(1620), 880, 1.05, "#ff7ac6", 330) + lollipop(k, X(1830), 900, 0.8, "#8ad0ff", 300, stripe="#fff6a0"))
        k.add("props", lollipop(k, X(1440), 850, 0.6, "#ffd23a", 300))
        k.add("props", candy_cane(X(520), 900, 0.7, fl) + candy_cane(X(1470), 930, 0.85, not fl))
        k.add("props", gumdrop(k, X(470), 960, 0.8, "#7ae08a") + gumdrop(k, X(1560), 990, 1.0, "#b08aff") + gumdrop(k, X(90), 1000, 1.1, "#ffd23a"))
    else:               # cupcake castle across a chocolate river, ice-cream cone trees
        icecream_hills(k, 760, ("#d8b8ff", "#ffb0d0", "#fff0c0", "#a8ecd0"))
        chocolate_river(k, 790, 860)
        frosting_ground(k, 846, ("#c8f0e0", "#8ee0c0"))
        cupcake_castle(k, X(1630), 880, 0.95, fl)
        k.add("props", cone_tree(k, X(150), 900, 1.0) + cone_tree(k, X(380), 870, 0.75, ("#fff0c0", "#d8b8ff")))
        k.add("props", candy_cane(X(1420), 940, 0.6, not fl))
        k.add("props", gumdrop(k, X(520), 940, 0.7, "#ff5a8a") + gumdrop(k, X(260), 1010, 1.0, "#5ac8ff") + gumdrop(k, X(1860), 1020, 0.9, "#ffd23a"))
    floating_hearts(k, 7, (60, 300, 1860, 700))
    sparkles(k, 10, (40, 60, 1880, 700), avoid_stage=True)
    if k.night:
        k.fireflies(14)


# ============================================================================================ dinosaur valley
def volcano(k, x, y, s=1.0, flip=False):
    """cone behind the hills; base at y. Gentle puffs of smoke, glowing lava top"""
    sm = [k.id("vs") for _ in range(4)]
    gl = k.id("vg")
    snow = k.weather == "snow"
    side = "#8a6a9a" if not snow else "#c8c0dc"
    inner = (f'<path d="M-420 0 Q-260 -120 -110 -330 Q-60 -380 0 -372 Q60 -380 110 -330 Q260 -120 420 0z" fill="{side}"/>'
             f'<path d="M30 -376 Q60 -380 110 -330 Q260 -120 420 0 L160 0 Q120 -200 30 -376z" fill="#000" opacity="0.1"/>'
             f'<path d="M-110 -330 Q-60 -380 0 -372 Q60 -380 110 -330 Q60 -340 0 -336 Q-60 -340 -110 -330z" fill="#5a3a5a"/>'
             + ('<path d="M-230 -180 Q-160 -250 -110 -330 Q-60 -350 -20 -340 L-50 -300 Q-120 -260 -170 -190z" fill="#fff" opacity="0.7"/>' if snow else
                '<path d="M-300 -60 Q-200 -120 -120 -240" stroke="#9a7aaa" stroke-width="18" fill="none" stroke-linecap="round" opacity="0.6"/>')
             + "".join(f'<path d="{d}" fill="#ff8a3a" stroke="#e8542a" stroke-width="4" stroke-linejoin="round"/>'
                       f'<path d="{c}" fill="none" stroke="#ffd23a" stroke-width="5" stroke-linecap="round" opacity="0.85"/>'
                       for d, c in (("M-92 -336 Q-104 -304 -124 -276 Q-138 -254 -130 -246 Q-118 -242 -108 -260 Q-90 -292 -64 -336z", "M-84 -330 Q-96 -300 -112 -276"),
                                    ("M-10 -338 Q-14 -314 -8 -300 Q0 -290 8 -300 Q14 -314 12 -338z", "M0 -334 Q-2 -316 0 -306"),
                                    ("M48 -338 Q70 -310 92 -288 Q104 -274 114 -282 Q120 -294 104 -310 Q88 -326 78 -340z", "M60 -334 Q78 -312 98 -294")))
             + f'<path d="M-60 -338 Q0 -350 60 -338 Q0 -330 -60 -338z" fill="#ffd23a"/>'
             f'<g id="{gl}"><ellipse cx="0" cy="-350" rx="120" ry="44" fill="#ffb03a" opacity="0.35"/></g>'
             + "".join(f'<g id="{c}" opacity="0.75"><circle cx="-14" cy="-386" r="{18 + j * 3}" fill="#f4eef8"/><circle cx="12" cy="-392" r="{22 + j * 3}" fill="#f4eef8"/>'
                       f'<circle cx="0" cy="-404" r="{16 + j * 3}" fill="#ffffff"/></g>' for j, c in enumerate(sm)))
    k.add("far", G(x, y, s, inner, flip))
    loop(k, f"#{gl}", {"opacity": 0.4, "scale": 1.2, "svgOrigin": "0 -350"}, 1.2)
    if k.night:
        k.add("lights", G(x, y, s, '<ellipse cx="0" cy="-350" rx="150" ry="70" fill="#ff9a3a" opacity="0.25"/>', flip))
    drift = 60 if k.weather != "windy" else 220

    def smoke(st, t0, t1):
        for j, c in enumerate(sm):
            st.tw(f"#{c}", {"y": -240, "x": drift, "scale": 2.2, "opacity": 0, "svgOrigin": "0 -390", "duration": 4.0, "repeat": rep(t0, t1, 4.0), "ease": "sine.out"}, t0 - j * 1.0)
    k.anim(smoke)


def fern(k, x, y, s=1.0, col=("#3fa04a", "#5abf5a"), flip=False):
    fid = k.id("fn")
    fronds = ""
    for i, a in enumerate((-70, -40, -12, 14, 42, 72)):
        c = col[i % 2]
        L = 220 - abs(a) * 0.9
        rad = math.radians(a - 90)
        ex, ey = L * math.cos(rad), L * math.sin(rad)
        mx, my = ex * 0.5 + (-ey) * 0.18, ey * 0.5 + ex * 0.18
        leaf = "".join(f'<ellipse cx="{ex * t + mx * 0:.0f}" cy="{ey * t:.0f}" rx="{(1 - t) * 26 + 8:.0f}" ry="9" fill="{c}" transform="rotate({a - 90 + (55 if j % 2 else -55):.0f} {ex * t:.0f} {ey * t:.0f})"/>'
                       for j, t in enumerate([q / 10 for q in range(2, 10)]))
        fronds += f'<path d="M0 0 Q{mx:.0f} {my:.0f} {ex:.0f} {ey:.0f}" stroke="{mix(c, "#000000", 0.2)}" stroke-width="6" fill="none"/>{leaf}'
    if k.weather == "snow":
        for a in (-70, -40, -12, 14, 42, 72):
            L = 220 - abs(a) * 0.9
            rad = math.radians(a - 90)
            fronds += (f'<ellipse cx="{L * 0.82 * math.cos(rad):.0f}" cy="{L * 0.82 * math.sin(rad) - 6:.0f}" rx="22" ry="11" fill="#ffffff" '
                       f'transform="rotate({a:.0f} {L * 0.82 * math.cos(rad):.0f} {L * 0.82 * math.sin(rad) - 6:.0f})"/>')
    inner = f'<g id="{fid}">{fronds}</g>'
    k.sway(fid, 3.0, "0 0", 2.2)
    return G(x, y, s, inner, flip)


def dino_face(ex, ey, r=1.0, col="#2a2a3a"):
    return (f'<circle cx="{ex}" cy="{ey}" r="{12 * r:.0f}" fill="#fff"/><circle cx="{ex + 3 * r:.0f}" cy="{ey}" r="{7 * r:.0f}" fill="{col}"/>'
            f'<circle cx="{ex + 5 * r:.0f}" cy="{ey - 3 * r:.0f}" r="{2.5 * r:.1f}" fill="#fff"/>')


def longneck(k, x, y, s=1.0, col="#6ad0a8", spot="#4ab890", belly="#c8f4dc", flip=False):
    """brachiosaurus-type, faces +x (right); feet at 0. ~560 tall at s=1"""
    hid, tid = k.id("ln"), k.id("lt")
    dk = mix(col, "#000000", 0.18)
    inner = (f'<ellipse cx="0" cy="6" rx="260" ry="22" fill="#000" opacity="0.14"/>'
             f'<g id="{tid}"><path d="M-150 -170 Q-300 -150 -400 -40 Q-410 -20 -390 -24 Q-280 -90 -140 -100z" fill="{dk}"/></g>'
             f'<rect x="-130" y="-140" width="56" height="140" rx="26" fill="{dk}"/><rect x="60" y="-140" width="56" height="140" rx="26" fill="{dk}"/>'
             f'<ellipse cx="0" cy="-180" rx="190" ry="120" fill="{col}"/><path d="M-160 -130 Q0 -40 170 -130 Q100 -70 0 -66 Q-110 -70 -160 -130z" fill="{belly}"/>'
             f'<rect x="-90" y="-130" width="60" height="130" rx="28" fill="{col}"/><rect x="100" y="-130" width="60" height="130" rx="28" fill="{col}"/>'
             + "".join(f'<path d="M{fx - 22} -6 h44" stroke="#fff" stroke-width="8" stroke-linecap="round" opacity="0.7"/>' for fx in (-60, 130))
             + "".join(f'<circle cx="{sx}" cy="{sy}" r="{sr}" fill="{spot}"/>' for sx, sy, sr in ((-80, -240, 26), (-10, -270, 18), (50, -230, 22), (-120, -190, 14), (20, -200, 12)))
             + f'<g id="{hid}"><path d="M90 -240 Q150 -330 170 -520 Q180 -580 230 -590 L250 -540 Q240 -380 180 -170z" fill="{col}"/>'
             f'<path d="M190 -480 Q200 -400 190 -330" stroke="{belly}" stroke-width="16" fill="none" stroke-linecap="round" opacity="0.8"/>'
             f'<ellipse cx="250" cy="-590" rx="74" ry="48" fill="{col}"/><ellipse cx="300" cy="-574" rx="36" ry="26" fill="{col}"/>'
             f'{dino_face(252, -606, 1.3)}<path d="M282 -566 Q300 -552 322 -566" stroke="#2a4a3a" stroke-width="5" fill="none" stroke-linecap="round"/>'
             f'<ellipse cx="266" cy="-572" rx="14" ry="8" fill="#ff8aa8" opacity="0.6"/><circle cx="318" cy="-590" r="4" fill="#2a4a3a"/>'
             + "".join(f'<circle cx="{sx}" cy="{sy}" r="{sr}" fill="{spot}"/>' for sx, sy, sr in ((170, -420, 12), (150, -320, 14), (220, -626, 9)))
             + '</g>')
    k.add("props", G(x, y, s, inner, flip))
    loop(k, f"#{hid}", {"rotation": -6, "svgOrigin": "130 -220"}, 1.9)
    loop(k, f"#{tid}", {"rotation": 6, "svgOrigin": "-150 -140"}, 1.3)


def triceratops(k, x, y, s=1.0, col="#ffa24a", frill="#ffd27a", flip=False):
    hid, tid = k.id("tc"), k.id("tt")
    dk = mix(col, "#000000", 0.18)
    inner = (f'<ellipse cx="0" cy="6" rx="150" ry="16" fill="#000" opacity="0.14"/>'
             f'<g id="{tid}"><path d="M-100 -100 Q-180 -90 -210 -40 Q-170 -60 -96 -60z" fill="{dk}"/></g>'
             f'<rect x="-86" y="-80" width="40" height="80" rx="18" fill="{dk}"/><rect x="40" y="-80" width="40" height="80" rx="18" fill="{dk}"/>'
             f'<ellipse cx="-10" cy="-100" rx="120" ry="72" fill="{col}"/><path d="M-110 -70 Q-10 -10 100 -70 Q40 -40 -10 -38 Q-70 -40 -110 -70z" fill="{mix(col, "#ffffff", 0.45)}"/>'
             f'<rect x="-56" y="-70" width="42" height="70" rx="18" fill="{col}"/><rect x="62" y="-70" width="42" height="70" rx="18" fill="{col}"/>'
             + "".join(f'<circle cx="{sx}" cy="{sy}" r="{sr}" fill="{dk}" opacity="0.5"/>' for sx, sy, sr in ((-50, -140, 14), (0, -150, 10), (-80, -110, 9)))
             + f'<g id="{hid}"><circle cx="100" cy="-130" r="70" fill="{frill}"/>'
             + "".join(f'<circle cx="{100 + 58 * math.cos(math.radians(a)):.0f}" cy="{-130 + 58 * math.sin(math.radians(a)):.0f}" r="9" fill="{col}"/>' for a in range(-200, 30, 38))
             + f'<ellipse cx="150" cy="-100" rx="66" ry="50" fill="{col}"/><ellipse cx="196" cy="-86" rx="30" ry="24" fill="{mix(col, "#ffffff", 0.3)}"/>'
             f'<path d="M124 -142 L110 -210 L146 -148z" fill="#fff8e8"/><path d="M168 -140 L178 -206 L192 -136z" fill="#fff8e8"/><path d="M200 -104 L222 -140 L218 -96z" fill="#fff8e8"/>'
             f'{dino_face(158, -116, 1.0)}<path d="M180 -72 Q198 -62 216 -76" stroke="#6a3a1a" stroke-width="4" fill="none" stroke-linecap="round"/>'
             f'<ellipse cx="170" cy="-84" rx="12" ry="7" fill="#ff7a7a" opacity="0.5"/></g>')
    k.add("props", G(x, y, s, inner, flip))
    loop(k, f"#{hid}", {"rotation": 7, "svgOrigin": "90 -100"}, 0.9, delay=0.3)
    loop(k, f"#{tid}", {"rotation": -10, "svgOrigin": "-96 -80"}, 0.6)


def stegosaurus(k, x, y, s=1.0, col="#b08aff", plate="#ff8ac0", flip=False):
    hid, tid = k.id("sg"), k.id("st")
    dk = mix(col, "#000000", 0.18)
    plates = "".join(f'<path d="M{px - 26} {py + 20} Q{px - 10} {py - 46} {px} {py - 52} Q{px + 10} {py - 46} {px + 26} {py + 20}z" fill="{plate}" transform="rotate({a} {px} {py})"/>'
                     for px, py, a in ((-120, -150, -30), (-70, -196, -15), (-10, -212, 0), (50, -200, 12), (100, -164, 26)))
    inner = (f'<ellipse cx="0" cy="6" rx="200" ry="18" fill="#000" opacity="0.14"/>'
             f'<g id="{tid}"><path d="M-130 -90 Q-230 -90 -290 -150 Q-230 -60 -120 -50z" fill="{dk}"/>'
             f'<path d="M-270 -150 L-300 -196 L-250 -150z M-240 -124 L-262 -176 L-224 -120z" fill="#fff4e0"/></g>'
             f'{plates}<rect x="-110" y="-90" width="46" height="90" rx="20" fill="{dk}"/><rect x="60" y="-90" width="46" height="90" rx="20" fill="{dk}"/>'
             f'<path d="M-160 -80 Q-140 -200 -10 -200 Q120 -200 150 -80 Q150 -40 100 -40 L-120 -40 Q-170 -40 -160 -80z" fill="{col}"/>'
             f'<path d="M-140 -60 Q-10 -20 130 -60 L130 -44 L-130 -44z" fill="{mix(col, "#ffffff", 0.45)}"/>'
             f'<rect x="-76" y="-80" width="46" height="80" rx="20" fill="{col}"/><rect x="90" y="-80" width="46" height="80" rx="20" fill="{col}"/>'
             f'<g id="{hid}"><path d="M130 -100 Q190 -110 210 -80 Q236 -60 214 -40 Q180 -30 130 -50z" fill="{col}"/>'
             f'{dino_face(196, -80, 0.85)}<path d="M206 -50 Q218 -44 228 -54" stroke="#4a2a6a" stroke-width="4" fill="none" stroke-linecap="round"/></g>'
             + "".join(f'<circle cx="{sx}" cy="{sy}" r="{sr}" fill="{dk}" opacity="0.45"/>' for sx, sy, sr in ((-60, -150, 14), (10, -160, 10), (60, -130, 12), (-100, -110, 9))))
    k.add("props", G(x, y, s, inner, flip))
    loop(k, f"#{hid}", {"rotation": 8, "svgOrigin": "130 -70"}, 1.1)
    loop(k, f"#{tid}", {"rotation": 9, "svgOrigin": "-130 -70"}, 0.8, delay=0.2)


def pterodactyl(k, y, s=0.7, col="#ff9ab0", period=11.0, off=0.0):
    pid, wid = k.id("pt"), k.id("pw")
    fl = k.mirror
    body = (f'<g class="{wid}"><path d="M-10 -6 Q-90 -90 -160 -40 Q-100 -40 -20 10z" fill="{col}"/><path d="M10 -6 Q90 -90 160 -40 Q100 -40 20 10z" fill="{mix(col, "#000000", 0.1)}"/></g>'
            f'<ellipse cx="0" cy="0" rx="30" ry="18" fill="{col}"/><path d="M24 -10 Q60 -20 84 -4 Q60 4 26 6z" fill="{col}"/><path d="M30 -12 L0 -40 L20 -10z" fill="{mix(col, "#000000", 0.15)}"/>'
            f'<circle cx="40" cy="-8" r="5" fill="#2a2a3a"/><path d="M48 0 Q60 4 70 0" stroke="#7a3a4a" stroke-width="3" fill="none"/>')
    x0, x1 = (-200, 2120) if not fl else (2120, -200)
    k.add("sky", f'<g id="{pid}" transform="translate({x0} {y}) scale({-s if fl else s} {s})">{body}</g>')

    def fly(st, t0, t1):
        t = t0 - off
        while t < t1:
            st.tw(f"#{pid}", {"x": x0, "y": y}, t, "set")
            st.tw(f"#{pid}", {"x": x1, "y": y - 80, "duration": period, "ease": "none"}, t)
            t += period + 2
        st.tw(f"#{pid} .{wid}", {"scaleY": -0.5, "svgOrigin": "0 0", "duration": 0.35, "yoyo": True, "repeat": rep(t0, t1, 0.35), "ease": "sine.inOut"}, t0)
    k.anim(fly)


def egg_nest(k, x, y, s=1.0, flip=False):
    eids = [k.id("eg") for _ in range(3)]
    eggs = ""
    for i, (ex, c) in enumerate(((-50, "#fff4d8"), (0, "#d8f4ff"), (50, "#ffe0f0"))):
        eggs += (f'<g id="{eids[i]}"><ellipse cx="{ex}" cy="-52" rx="30" ry="40" fill="{c}"/>'
                 f'<circle cx="{ex - 8}" cy="-64" r="6" fill="{mix(c, "#ff9a5a", 0.4)}"/><circle cx="{ex + 10}" cy="-40" r="5" fill="{mix(c, "#5a9aff", 0.4)}"/>'
                 f'<ellipse cx="{ex - 12}" cy="-70" rx="7" ry="11" fill="#fff" opacity="0.7"/></g>')
    inner = (f'<ellipse cx="0" cy="4" rx="120" ry="16" fill="#000" opacity="0.14"/>{eggs}'
             f'<path d="M-110 -30 Q0 20 110 -30 Q100 6 0 10 Q-100 6 -110 -30z" fill="#c8964a"/>'
             + "".join(f'<path d="M{-100 + i * 24} {-24 + (i % 2) * 6} q30 10 60 -4" stroke="#a8763a" stroke-width="5" fill="none" stroke-linecap="round"/>' for i in range(8)))
    k.add("props", G(x, y, s, inner, flip))
    def wobble(st, t0, t1):
        t, i = t0 + 0.3, 0
        while t < t1:
            e = eids[i % 3]
            st.tw(f"#{e}", {"rotation": 10 if i % 2 else -10, "svgOrigin": f"{-50 + (i % 3) * 50} -14", "duration": 0.16, "yoyo": True, "repeat": 5, "ease": "sine.inOut"}, t)
            t += 1.3
            i += 1
    k.anim(wobble)


@bgkit.theme("dinosaur_valley", weathers=("clear", "cloudy", "windy", "rain", "snow"), arrangements=2)
def dinosaur_valley(k):
    X, fl = k.X, k.mirror
    k.sky()
    snow = k.weather == "snow"
    if k.arr == 0:      # volcano far left, long-neck on the right, baby triceratops left, ferns
        volcano(k, X(430), 740, 1.0, fl)
        k.far_hills(720, ["#a8dc7a", "#8ccc62"] if not snow else ["#e8f0fa", "#dce6f2"])
        k.far_trees(790, ("#8ed46a", "#7cc65a") if not snow else ("#dfe9f4", "#d2dfee"))
        k.ground(840, ("#9adc64", "#5fb63e"), flowers=False)
        k.add("props", k.tree(X(1805), 870, 0.9, "palm"))
        longneck(k, X(1600), 885, 0.95, flip=not fl)      # whole body in frame
        triceratops(k, X(260), 970, 0.95, flip=fl)
        k.add("props", fern(k, X(470), 930, 0.7) + fern(k, X(1430), 950, 0.8))
        k.add("front", fern(k, X(60), 1100, 1.4))
        pterodactyl(k, 250, 1.0, off=2.0)
    else:               # volcano far right, lake, stegosaurus left, egg nest right, palms
        k.far_mountains(700, ("#9fc0a8", "#86ac92") if not snow else ("#c4d2e6", "#aebfda"), snowcap=snow)
        volcano(k, X(1450), 730, 1.15, fl)
        k.far_hills(740, ["#a8dc7a", "#8ccc62"] if not snow else ["#e8f0fa", "#dce6f2"])
        k.ground(846, ("#a6e070", "#6cbe44"), flowers=False)
        lid = k.id("lk")
        ice = snow
        k.add("ground", f'<ellipse cx="{X(300)}" cy="880" rx="300" ry="44" fill="#5a9a4a"/><ellipse cx="{X(300)}" cy="878" rx="280" ry="34" fill="{"#d8ecff" if ice else "#5ab8e8"}"/>'
                        f'<ellipse id="{lid}" cx="{X(250)}" cy="872" rx="120" ry="8" fill="#fff" opacity="0.45"/>')
        loop(k, f"#{lid}", {"x": 60 if not fl else -60, "opacity": 0.15}, 1.8)
        k.add("props", k.tree(X(1830), 880, 1.0, "palm") + k.tree(X(1500), 860, 0.75, "palm"))
        stegosaurus(k, X(290), 990, 0.95, flip=fl)
        egg_nest(k, X(1620), 990, 1.0, fl)
        k.add("props", fern(k, X(560), 900, 0.6) + fern(k, X(1380), 930, 0.75, flip=True))
        k.add("front", fern(k, X(1880), 1110, 1.3, flip=True))
        pterodactyl(k, 210, 0.95, "#8ad0ff", off=0.5)
        pterodactyl(k, 330, 0.7, "#ffb07a", period=13, off=5.0)
    if not snow:
        k.flowers(14, 880, 1070)
    k.butterflies(2)
    if k.night:
        k.fireflies(12)


# ============================================================================================ fairy garden
def flower_face(r, col="#7a3a2a"):
    return (f'<circle cx="{-r * 0.32:.0f}" cy="{-r * 0.12:.0f}" r="{r * 0.1:.1f}" fill="{col}"/><circle cx="{r * 0.32:.0f}" cy="{-r * 0.12:.0f}" r="{r * 0.1:.1f}" fill="{col}"/>'
            f'<path d="M{-r * 0.3:.0f} {r * 0.18:.0f} Q0 {r * 0.45:.0f} {r * 0.3:.0f} {r * 0.18:.0f}" stroke="{col}" stroke-width="{r * 0.08:.1f}" fill="none" stroke-linecap="round"/>'
            f'<ellipse cx="{-r * 0.55:.0f}" cy="{r * 0.15:.0f}" rx="{r * 0.14:.0f}" ry="{r * 0.08:.0f}" fill="#ff7a7a" opacity="0.55"/>'
            f'<ellipse cx="{r * 0.55:.0f}" cy="{r * 0.15:.0f}" rx="{r * 0.14:.0f}" ry="{r * 0.08:.0f}" fill="#ff7a7a" opacity="0.55"/>')


def giant_flower(k, x, y, s=1.0, kind="daisy", col="#ffffff", centre="#ffc83a", h=440, lean=0, face=False, flip=False):
    fid, bid = k.id("gf"), k.id("gb")
    bx, by = lean, -h
    stem = (f'<path d="M0 0 Q{lean * 0.2:.0f} {-h * 0.5:.0f} {bx:.0f} {by:.0f}" stroke="#4aa84a" stroke-width="16" fill="none" stroke-linecap="round"/>'
            f'<path d="M0 {-h * 0.3:.0f} Q-90 {-h * 0.42:.0f} -120 {-h * 0.32:.0f} Q-70 {-h * 0.22:.0f} 0 {-h * 0.26:.0f}z" fill="#5abf5a"/>'
            f'<path d="M4 {-h * 0.5:.0f} Q90 {-h * 0.62:.0f} 120 {-h * 0.52:.0f} Q70 {-h * 0.42:.0f} 4 {-h * 0.46:.0f}z" fill="#4aae4a"/>')
    snow = k.weather == "snow"
    if kind == "daisy":
        petals = "".join(f'<ellipse cx="0" cy="-62" rx="22" ry="48" fill="{col}" transform="rotate({a})"/>' for a in range(0, 360, 30))
        petals += "".join(f'<ellipse cx="0" cy="-58" rx="10" ry="30" fill="{mix(col, "#000000", 0.06)}" transform="rotate({a + 15})"/>' for a in range(0, 360, 60))
        head = f'<g id="{bid}">{petals}</g><circle r="44" fill="{centre}"/><circle r="44" fill="url(#{k.p}fgsh)"/>' + (flower_face(44) if face else "")
    elif kind == "tulip":
        head = (f'<g id="{bid}"><path d="M-60 -20 Q-74 -110 -30 -130 Q-10 -80 0 -60 Q10 -80 30 -130 Q74 -110 60 -20 Q40 30 0 32 Q-40 30 -60 -20z" fill="{col}"/>'
                f'<path d="M-24 -10 Q-20 -110 0 -140 Q20 -110 24 -10 Q0 10 -24 -10z" fill="{mix(col, "#ffffff", 0.25)}"/>'
                f'<path d="M-40 -60 Q-44 -20 -24 4" stroke="#fff" stroke-width="7" fill="none" opacity="0.5" stroke-linecap="round"/></g>')
    else:   # bell: an arching stem with drooping bells
        bells = "".join(f'<g transform="translate({bx2} {by2})"><path d="M0 0 v18" stroke="#4aa84a" stroke-width="5"/>'
                        f'<path d="M-26 52 Q-30 14 0 14 Q30 14 26 52 Q20 44 13 52 Q6 44 0 52 Q-6 44 -13 52 Q-20 44 -26 52z" fill="{col}"/>'
                        f'<path d="M-14 46 Q-16 26 -2 22" stroke="#fff" stroke-width="5" fill="none" opacity="0.5"/></g>' for bx2, by2 in ((-40, 4), (-100, 30), (-150, 70)))
        head = f'<g id="{bid}"><path d="M0 0 Q-80 -50 -160 60" stroke="#4aa84a" stroke-width="9" fill="none"/>{bells}</g>'
    if snow and kind != "bell":
        head += '<path d="M-50 -60 Q0 -96 50 -60 Q20 -70 0 -68 Q-24 -70 -50 -60z" fill="#fff"/>'
    inner = f'<g id="{fid}">{stem}<g transform="translate({bx:.0f} {by:.0f})">{head}</g></g>'
    k.sway(fid, 2.4, "0 0", 2.6 + k.rnd.random())
    if kind == "daisy":
        loop(k, f"#{bid}", {"rotation": 14, "svgOrigin": "0 0"}, 2.0)
    elif kind == "bell":
        loop(k, f"#{bid}", {"rotation": 6, "svgOrigin": "0 0"}, 1.2)
    return G(x, y, s, inner, flip)


def mushroom_house(k, x, y, s=1.0, cap="#ff5a6a", flip=False, chimney=True):
    sm = [k.id("ms") for _ in range(3)]
    lamp = k.id("ml")
    win = "#ffe28a" if k.night else "#bfe6ff"
    snow = k.weather == "snow"
    dots = "".join(f'<ellipse cx="{dx}" cy="{dy}" rx="{r}" ry="{r * 0.8:.0f}" fill="#fff" opacity="0.95"/>' for dx, dy, r in ((-110, -300, 22), (-30, -350, 26), (70, -320, 20), (130, -276, 14), (-150, -262, 12), (20, -290, 12)))
    inner = (f'<ellipse cx="0" cy="6" rx="200" ry="20" fill="#000" opacity="0.14"/>'
             f'<path d="M-96 0 Q-120 -120 -84 -230 L84 -230 Q120 -120 96 0z" fill="#fff2dc"/><path d="M40 -230 L84 -230 Q120 -120 96 0 L50 0 Q76 -120 40 -230z" fill="#000" opacity="0.07"/>'
             f'<path d="M-40 0 V-80 A40 40 0 0 1 40 -80 V0z" fill="#b8784a"/><path d="M-40 -80 A40 40 0 0 1 40 -80" stroke="#8a5a34" stroke-width="6" fill="none"/>'
             f'<circle cx="22" cy="-44" r="6" fill="#ffd23a"/>'
             f'<circle cx="-50" cy="-160" r="32" fill="#c8a070"/><circle cx="-50" cy="-160" r="24" fill="{win}"/><path d="M-74 -160 h48 M-50 -184 v48" stroke="#c8a070" stroke-width="5"/>'
             f'<rect x="-50" y="-4" width="100" height="14" rx="7" fill="#c8c0b8"/><rect x="-36" y="10" width="72" height="12" rx="6" fill="#b8b0a8"/>'
             + (f'<rect x="96" y="-420" width="30" height="80" rx="6" fill="#8a6a5a"/>' + "".join(f'<circle id="{c}" cx="111" cy="-430" r="{14 + j * 6}" fill="#fff" opacity="0.85"/>' for j, c in enumerate(sm)) if chimney else "")
             + f'<path d="M-230 -220 Q-210 -380 0 -390 Q210 -380 230 -220 Q120 -190 0 -192 Q-120 -190 -230 -220z" fill="{cap}"/>'
             f'<path d="M60 -386 Q210 -370 230 -220 Q180 -204 140 -200 Q170 -300 60 -386z" fill="#000" opacity="0.1"/>'
             + (f'<path d="M-200 -300 Q-120 -390 0 -390 Q120 -390 200 -300 Q120 -340 0 -344 Q-120 -340 -200 -300z" fill="#fff"/>' if snow else dots)
             + f'<path d="M-226 -218 Q0 -170 226 -218" stroke="{mix(cap, "#000000", 0.2)}" stroke-width="10" fill="none" stroke-linecap="round"/>'
             f'<path d="M110 -206 V-150" stroke="#8a6a5a" stroke-width="4"/><g id="{lamp}"><circle cx="110" cy="-140" r="14" fill="#ffe28a"/><circle cx="110" cy="-140" r="30" fill="#ffe28a" opacity="0.3"/></g>')
    k.add("props", G(x, y, s, inner, flip))
    if k.night:
        k.add("lights", G(x, y, s, '<circle cx="-50" cy="-160" r="70" fill="#ffd86a" opacity="0.2"/><circle cx="110" cy="-140" r="60" fill="#ffe28a" opacity="0.22"/>', flip))
    loop(k, f"#{lamp}", {"opacity": 0.5}, 0.9)
    if chimney:
        def smoke(st, t0, t1):
            for i, c in enumerate(sm):
                st.tw(f"#{c}", {"y": -130, "x": 24, "scale": 1.7, "opacity": 0, "svgOrigin": "111 -430", "duration": 2.4, "repeat": rep(t0, t1, 2.4), "ease": "none"}, t0 - i * 0.8)
        k.anim(smoke)


def small_mushrooms(x, y, s=1.0, cap="#ff8ac0", flip=False):
    inner = "".join(f'<g transform="translate({dx} 0) scale({sc})"><ellipse cx="0" cy="2" rx="40" ry="8" fill="#000" opacity="0.12"/><path d="M-16 0 Q-20 -40 -12 -60 L12 -60 Q20 -40 16 0z" fill="#fff2dc"/>'
                    f'<path d="M-50 -56 Q-44 -110 0 -112 Q44 -110 50 -56 Q0 -44 -50 -56z" fill="{c}"/><circle cx="-18" cy="-86" r="7" fill="#fff"/><circle cx="16" cy="-92" r="6" fill="#fff"/><circle cx="32" cy="-70" r="4" fill="#fff"/></g>'
                    for dx, sc, c in ((0, 1.0, cap), (60, 0.7, "#b08aff"), (-50, 0.55, "#ffb03a")))
    return G(x, y, s, inner, flip)


def fairies(k, n, box, cols=("#fff27a", "#ffb0f0", "#a0f8ff")):
    x0, y0, x1, y1 = box
    for i in range(n):
        fid, wid = k.id("fy"), k.id("fw")
        x, y = k.X(k.rnd.uniform(x0, x1)), k.rnd.uniform(y0, y1)
        c = cols[i % len(cols)]
        k.add("lights", f'<g transform="translate({x:.0f} {y:.0f})"><g id="{fid}"><circle r="34" fill="{c}" opacity="0.3"/><circle r="18" fill="{c}" opacity="0.5"/>'
                        f'<g class="{wid}"><ellipse cx="-16" cy="-12" rx="18" ry="11" fill="#ffffff" opacity="0.85" transform="rotate(-30 -16 -12)"/>'
                        f'<ellipse cx="16" cy="-12" rx="18" ry="11" fill="#ffffff" opacity="0.85" transform="rotate(30 16 -12)"/></g>'
                        f'<circle r="11" fill="{c}"/><circle r="5" fill="#fff"/></g></g>')
        ph = k.rnd.uniform(0, 6)

        def fly(st, t0, t1, fid=fid, wid=wid, ph=ph, i=i):
            st.tw(f"#{fid} .{wid}", {"scaleY": 0.3, "svgOrigin": "0 -10", "duration": 0.1, "yoyo": True, "repeat": rep(t0, t1, 0.1), "ease": "none"}, t0)
            t, j = t0 - 0.3, 0
            while t < t1:
                st.tw(f"#{fid}", {"x": 90 * math.sin(ph + j * 0.9), "y": 50 * math.sin(ph * 1.3 + j * 1.4), "duration": 1.0, "ease": "sine.inOut"}, t)
                t += 1.0
                j += 1
            st.tw(f"#{fid}", {"opacity": 0.55, "duration": 0.6 + (i % 3) * 0.2, "yoyo": True, "repeat": rep(t0, t1, 0.6), "ease": "sine.inOut"}, t0)
        k.anim(fly)


def floating_seeds(k, n=8):
    if k.weather in ("rain", "snow"):
        return
    for i in range(n):
        sid = k.id("ds")
        x, y = k.rnd.uniform(-100, 1700), k.rnd.uniform(200, 700)
        k.add("lights", f'<g id="{sid}" transform="translate({x:.0f} {y:.0f})"><path d="M0 0 v16" stroke="#e8e0d0" stroke-width="2"/>'
                        + "".join(f'<path d="M0 0 L{10 * math.cos(math.radians(a)):.1f} {10 * math.sin(math.radians(a)):.1f}" stroke="#fff" stroke-width="2"/>' for a in range(-180, 1, 30))
                        + '<circle r="2.5" fill="#fff"/></g>')
        d = 7 + (i % 3) * 2
        k.anim(lambda st, t0, t1, sid=sid, d=d, i=i, x=x, y=y: st.tw(f"#{sid}", {"x": x + 500, "y": y - 140 + (i % 2) * 120, "rotation": 30, "duration": d, "yoyo": True,
                                                                           "repeat": rep(t0, t1, d), "ease": "sine.inOut"}, t0 - i * 0.7))


def stepping_stones(k, pts):
    return "".join(f'<ellipse cx="{k.X(x):.0f}" cy="{y + 4}" rx="{r}" ry="{r * 0.36:.0f}" fill="#000" opacity="0.1"/><ellipse cx="{k.X(x):.0f}" cy="{y}" rx="{r}" ry="{r * 0.34:.0f}" fill="#d8d0e0"/>'
                   f'<ellipse cx="{k.X(x) - r * 0.2:.0f}" cy="{y - r * 0.08:.0f}" rx="{r * 0.5:.0f}" ry="{r * 0.14:.0f}" fill="#fff" opacity="0.5"/>' for x, y, r in pts)


@bgkit.theme("fairy_garden", weathers=("clear", "cloudy", "windy", "snow"), arrangements=2)
def fairy_garden(k):
    X, fl = k.X, k.mirror
    k.sky()
    pastel_sky(k, ["#c8d8ff", "#e8d8ff", "#f0ffe8"], 0.4)
    k.defs_add(rg(k.p + "fgsh", [(0, "#ffffff", 0.0), (0.7, "#ffffff", 0.0), (1, "#a0602a", 0.35)], cx=0.4, cy=0.35, r=0.7))
    snow = k.weather == "snow"
    k.far_hills(720, ["#b8e8a8", "#9adc8a"] if not snow else ["#eef2fa", "#e2e8f4"])
    k.far_trees(790, ("#8fd09a", "#7ac48a") if not snow else ("#e6edf6", "#dbe4f0"))
    if k.arr == 0:      # mushroom house left, giant flowers right, stepping stones
        k.ground(842, ("#9ae07a", "#5fbf4a"))
        mushroom_house(k, X(280), 900, 1.05, flip=fl)
        k.add("props", small_mushrooms(X(500), 930, 0.9, flip=fl) + small_mushrooms(X(70), 1000, 1.1, "#5ac8ff", flip=not fl))
        k.add("props", giant_flower(k, X(1540), 900, 1.0, "daisy", "#ffffff", "#ffc83a", 470, lean=-20, face=True))
        k.add("props", giant_flower(k, X(1760), 930, 1.1, "tulip", "#ff6fa0", h=420, lean=20))
        k.add("props", giant_flower(k, X(1900), 880, 1.0, "bell", "#a88aff", h=380, flip=fl))
        k.add("ground", stepping_stones(k, ((640, 1000, 50), (800, 960, 42), (960, 930, 36), (1100, 905, 30), (1220, 885, 24))))
    else:               # giant flowers left, two mushroom houses right, lily pond
        k.ground(846, ("#a6e48a", "#68c454"))
        k.add("props", giant_flower(k, X(140), 900, 1.15, "daisy", "#ffd0e8", "#ffd23a", 500, lean=30, face=True))
        k.add("props", giant_flower(k, X(360), 880, 0.9, "tulip", "#ffb03a", h=380, lean=-20))
        k.add("props", giant_flower(k, X(40), 860, 0.8, "bell", "#7ac8ff", h=380, flip=not fl))
        mushroom_house(k, X(1765), 880, 0.8, "#ff8ac0", flip=not fl, chimney=False)
        mushroom_house(k, X(1580), 910, 1.05, "#7a8aff", flip=not fl)
        pid = k.id("pn")
        ice = snow
        k.add("ground", f'<ellipse cx="{X(330)}" cy="1000" rx="240" ry="50" fill="{"#c8d8e8" if ice else "#6ab84a"}"/><ellipse cx="{X(330)}" cy="998" rx="222" ry="40" fill="{"#a8d4f0" if ice else "#7ad0f0"}"/>'
                        + (f'<ellipse cx="{X(290)}" cy="990" rx="90" ry="9" fill="#ffffff" opacity="0.7"/>' if ice else "")
                        + ("" if ice else f'<g id="{pid}"><ellipse cx="{X(260)}" cy="992" rx="40" ry="12" fill="#4aae4a"/><ellipse cx="{X(400)}" cy="1006" rx="34" ry="10" fill="#5abf5a"/>'
                                          f'<circle cx="{X(400)}" cy="998" r="10" fill="#ff8ac0"/></g>'))
        if not ice:
            loop(k, f"#{pid}", {"x": 14, "y": 3}, 2.2)
        k.add("props", small_mushrooms(X(1380), 940, 0.7, "#ffd23a"))
    fairies(k, 6, (120, 380, 1800, 760))
    floating_seeds(k, 7)
    sparkles(k, 12, (40, 60, 1880, 760), avoid_stage=True)
    k.butterflies(3)
    if k.night:
        k.fireflies(20)


# ============================================================================================ cloud kingdom
def cloud_floor(k, y, cols=("#ffffff", "#e4e0ff")):
    gid = k.id("cf")
    k.defs_add(grad(gid, [cols[0], cols[1]]))
    shade = mix(cols[1], "#b8b0f0", 0.3)
    puffs = ""
    x = -60
    while x < 1990:
        r = k.rnd.uniform(60, 110)
        puffs += f'<circle cx="{x:.0f}" cy="{y + 30 - r * 0.3:.0f}" r="{r:.0f}" fill="{cols[0]}"/>'
        x += r * 1.15
    k.add("ground", f'<rect x="0" y="{y + 20}" width="1920" height="{1080 - y}" fill="url(#{gid})"/>{puffs}')
    for i in range(7):
        x, yy, r = k.rnd.uniform(0, 1920), k.rnd.uniform(y + 90, 1060), k.rnd.uniform(50, 90)
        k.add("ground", f'<ellipse cx="{x:.0f}" cy="{yy:.0f}" rx="{r * 1.8:.0f}" ry="{r * 0.35:.0f}" fill="{shade}" opacity="0.35"/>')


def far_cloudbank(k, y, cols=("#fbe8ff", "#e8e4ff")):
    for j, c in enumerate(cols):
        x = -80 + j * 70
        while x < 2000:
            r = k.rnd.uniform(70, 130) - j * 15
            k.add("far", f'<circle cx="{x:.0f}" cy="{y + j * 40 - r * 0.25:.0f}" r="{r:.0f}" fill="{c}"/>')
            x += r * 1.3
        k.add("far", f'<rect x="0" y="{y + j * 40}" width="1920" height="200" fill="{c}"/>')


def cloud_base(x, y, w, col="#ffffff", shade="#e4e0ff"):
    """a cloud cushion centred at x, top of the cushion around y"""
    out = f'<ellipse cx="{x:.0f}" cy="{y + 50:.0f}" rx="{w * 0.55:.0f}" ry="50" fill="{shade}"/>'
    n = max(3, int(w / 80))
    for i in range(n):
        cx = x - w / 2 + (i + 0.5) * w / n
        r = 56 + (i % 2) * 18
        out += f'<circle cx="{cx:.0f}" cy="{y + 20 - (i % 2) * 10:.0f}" r="{r}" fill="{col}"/>'
    return out


def castle(k, x, y, s=1.0, flip=False, layer="props", walls="#fff0f8", towers=("#ffd8ec", "#e4d8ff"), roofs=("#9a7aff", "#ff8ac0")):
    fl_ids = [k.id("cfg") for _ in range(3)]
    win = "#ffe28a" if k.night else "#9ad8ff"
    snow = k.weather == "snow"

    def tower(tx, base, w, h, tc, rc, fid):
        roof_h = w * 1.3
        return (f'<rect x="{tx - w / 2:.0f}" y="{base - h:.0f}" width="{w:.0f}" height="{h:.0f}" fill="{tc}"/>'
                f'<rect x="{tx + w * 0.18:.0f}" y="{base - h:.0f}" width="{w * 0.32:.0f}" height="{h:.0f}" fill="#000" opacity="0.06"/>'
                f'<path d="M{tx - w * 0.62:.0f} {base - h:.0f} L{tx:.0f} {base - h - roof_h:.0f} L{tx + w * 0.62:.0f} {base - h:.0f}z" fill="{rc}"/>'
                f'<path d="M{tx:.0f} {base - h - roof_h:.0f} L{tx + w * 0.62:.0f} {base - h:.0f} L{tx + w * 0.2:.0f} {base - h:.0f}z" fill="#000" opacity="0.1"/>'
                + (f'<path d="M{tx - w * 0.4:.0f} {base - h - roof_h * 0.35:.0f} L{tx:.0f} {base - h - roof_h:.0f} L{tx + w * 0.4:.0f} {base - h - roof_h * 0.35:.0f}z" fill="#fff"/>' if snow else "")
                + f'<rect x="{tx - w * 0.66:.0f}" y="{base - h - 8:.0f}" width="{w * 1.32:.0f}" height="16" rx="8" fill="#ffd86a"/>'
                f'<path d="M{tx - w * 0.16:.0f} {base - h * 0.45:.0f} V{base - h * 0.7:.0f} A{w * 0.16:.0f} {w * 0.16:.0f} 0 0 1 {tx + w * 0.16:.0f} {base - h * 0.7:.0f} V{base - h * 0.45:.0f}z" fill="{win}"/>'
                f'<path d="M{tx:.0f} {base - h - roof_h:.0f} V{base - h - roof_h - 60:.0f}" stroke="#d8b060" stroke-width="5"/><circle cx="{tx:.0f}" cy="{base - h - roof_h:.0f}" r="7" fill="#ffd23a"/>'
                f'<g id="{fid}"><path d="M{tx + 2:.0f} {base - h - roof_h - 60:.0f} Q{tx + 30:.0f} {base - h - roof_h - 66:.0f} {tx + 58:.0f} {base - h - roof_h - 52:.0f} L{tx + 2:.0f} {base - h - roof_h - 34:.0f}z" fill="{rc}"/></g>')
    crenel = "".join(f'<rect x="{cx}" y="-292" width="34" height="34" rx="6" fill="{walls}"/>' for cx in range(-150, 150, 58))
    inner = (tower(-150, -170, 90, 300, towers[1], roofs[0], fl_ids[0]) + tower(150, -170, 90, 300, towers[1], roofs[0], fl_ids[1])
             + f'<rect x="-170" y="-260" width="340" height="250" fill="{walls}"/>{crenel}'
             + tower(0, -260, 120, 200, towers[0], roofs[1], fl_ids[2])
             + f'<path d="M-56 -10 V-110 A56 56 0 0 1 56 -110 V-10z" fill="#c8a0e0"/><path d="M-56 -110 A56 56 0 0 1 56 -110" stroke="#ffd86a" stroke-width="10" fill="none"/>'
             + "".join(f'<path d="M{wx - 18} -150 V-190 A18 18 0 0 1 {wx + 18} -190 V-150z" fill="{win}"/>' for wx in (-110, 110))
             + f'<path d="M-10 -60 h20" stroke="#ffd86a" stroke-width="6"/>'
             + cloud_base(0, -30, 520))
    k.add(layer, G(x, y, s, inner, flip))
    if k.night:
        k.add("lights", G(x, y, s, "".join(f'<circle cx="{wx}" cy="{wy}" r="60" fill="#ffd86a" opacity="0.18"/>' for wx, wy in ((-150, -320), (150, -320), (0, -380), (-110, -170), (110, -170))), flip))
    for i, (fid, tx, top) in enumerate(zip(fl_ids, (-150, 150, 0), (-170 - 300 - 117 - 60, -170 - 300 - 117 - 60, -260 - 200 - 156 - 60))):
        loop(k, f"#{fid}", {"scaleX": 0.7, "skewY": 10, "svgOrigin": f"{tx + 2} {top + 13}"}, 0.45 + i * 0.06)


def rainbow_bridge(k, x0, y0, x1, y1, lift, w=16):
    """rainbow band from (x0,y0) to (x1,y1) arching up by lift; a shimmer runs along it"""
    mx, my = (x0 + x1) / 2, min(y0, y1) - lift
    sid = k.id("rs")
    d = f"M{x0:.0f} {y0:.0f} Q{mx:.0f} {my:.0f} {x1:.0f} {y1:.0f}"
    bands = "".join(f'<path d="M{x0:.0f} {y0 - (i - 2.5) * w:.0f} Q{mx:.0f} {my - (i - 2.5) * w:.0f} {x1:.0f} {y1 - (i - 2.5) * w:.0f}" stroke="{c}" stroke-width="{w + 1}" fill="none"/>'
                    for i, c in enumerate(RB))
    svg = (bands + f'<path id="{sid}" d="M{x0:.0f} {y0 + w * 2:.0f} Q{mx:.0f} {my + w * 2:.0f} {x1:.0f} {y1 + w * 2:.0f}" stroke="#fff" stroke-width="5" fill="none" '
           f'stroke-dasharray="30 90" stroke-linecap="round" opacity="0.8"/>')
    k.anim(lambda st, t0, t1: st.tw(f"#{sid}", {"strokeDashoffset": -120 * (t1 - t0) / 1.0, "duration": t1 - t0, "ease": "none"}, t0))
    return svg


def wisp(x, y, s=1.0, col="#ffffff", shade="#e4e0ff"):
    """a small cloud puff"""
    return (f'<ellipse cx="{x:.0f}" cy="{y + 12 * s:.0f}" rx="{48 * s:.0f}" ry="{13 * s:.0f}" fill="{shade}"/>'
            f'<circle cx="{x - 24 * s:.0f}" cy="{y:.0f}" r="{18 * s:.0f}" fill="{col}"/><circle cx="{x:.0f}" cy="{y - 9 * s:.0f}" r="{25 * s:.0f}" fill="{col}"/>'
            f'<circle cx="{x + 25 * s:.0f}" cy="{y + 2 * s:.0f}" r="{17 * s:.0f}" fill="{col}"/>')


def floating_island(k, x, y, s=1.0, tree=True, flip=False):
    """a lump of rock hanging in the sky: grassy (or snowy) top with a soil rim, a jagged rock point underneath,
    small cloud puffs at its sides"""
    iid = k.id("fi")
    snow = k.weather == "snow"
    rock = ('<path d="M-112 6 Q-104 34 -84 50 L-72 80 Q-52 98 -40 124 L-16 148 Q0 170 10 150 L30 122 Q48 104 58 84 L76 56 Q102 36 112 6z" fill="#b494da"/>'
            '<path d="M10 150 L30 122 Q48 104 58 84 L76 56 Q102 36 112 6 L66 22 Q46 74 10 150z" fill="#000" opacity="0.14"/>'
            '<path d="M-92 42 Q-20 58 74 44 M-62 92 Q-6 104 44 92" fill="none" stroke="#7d5ea8" stroke-width="4" stroke-linecap="round" opacity="0.35"/>')
    rim = '<path d="M-112 0 Q0 34 112 0 L112 12 Q0 48 -112 12z" fill="#c99467"/>'
    top_c = "#ffffff" if snow else "#9adc6a"
    top = f'<path d="M-112 0 Q-60 -22 0 -22 Q60 -22 112 0 Q60 22 0 24 Q-60 22 -112 0z" fill="{top_c}"/>'
    if snow:        # snow spills over the rim in little drips
        top += "".join(f'<ellipse cx="{dx}" cy="{dy}" rx="11" ry="{ry}" fill="#ffffff"/>'
                       for dx, dy, ry in ((-92, 10, 9), (-56, 20, 12), (-14, 26, 10), (30, 24, 13), (72, 16, 9)))
        top += '<path d="M-112 0 Q-60 -22 0 -22 Q60 -22 112 0" fill="none" stroke="#dfe8f6" stroke-width="4" opacity="0.8"/>'
    else:
        top += '<path d="M-100 4 Q-40 18 30 16 Q80 12 104 2" fill="none" stroke="#6fbf4a" stroke-width="5" stroke-linecap="round" opacity="0.6"/>'
    plant = ""
    if tree:
        plant = (f'<rect x="-8" y="-80" width="16" height="70" rx="6" fill="#a8744a"/><circle cx="0" cy="-110" r="52" fill="{"#ffb0d8" if not snow else "#f0f4fa"}"/><circle cx="-30" cy="-84" r="34" fill="{"#ff9ac8" if not snow else "#e4eaf4"}"/>'
                 f'<circle cx="30" cy="-90" r="36" fill="{"#ffc8e4" if not snow else "#ffffff"}"/>')
    puffs = wisp(-112, 46, 1.0, "#ffffff", "#eae6ff") + wisp(110, 70, 0.85, "#ffffff", "#eae6ff")
    inner = f'<g id="{iid}">{rock}{rim}{top}{plant}{puffs}</g>'
    loop(k, f"#{iid}", {"y": -22}, 2.2 + k.rnd.random(), delay=k.rnd.random() * 2)
    return G(x, y, s, inner, flip)


@bgkit.theme("cloud_kingdom", weathers=("clear", "windy", "snow"), arrangements=2)
def cloud_kingdom(k):
    X, fl = k.X, k.mirror
    k.sky()
    pastel_sky(k, ["#b8c8ff", "#e8d8ff", "#fff0f8"], 0.4)
    far_cloudbank(k, 700, ("#fbe8ff", "#eee8ff") if not k.night else ("#7a74b8", "#6c66a8"))
    if k.arr == 0:      # castle right, rainbow bridge high over to a floating island on the left
        k.add("far", rainbow_bridge(k, X(1440), 520, X(470), 410, 300))
        k.add("far", floating_island(k, X(400), 430, 0.9))
        castle(k, X(1640), 885, 1.0, fl)
        cloud_floor(k, 870)
        k.add("far", floating_island(k, X(1000), 170, 0.45, tree=False))
    else:               # small castle on a floating island left, rainbow bridge rising off to the right
        isl = k.id("ci")
        k.add("mid", f'<g id="{isl}">' + G(X(330), 650, 0.72, '<path d="M-260 30 Q-200 220 0 300 Q200 220 260 30z" fill="#c8a8e0"/>'
                                                              '<path d="M40 290 Q200 200 250 40 L260 30 Q200 220 0 300z" fill="#000" opacity="0.08"/>' + cloud_base(0, 230, 380), fl))
        castle(k, X(330), 650, 0.72, fl, layer="mid")
        k.add("mid", '</g>')
        loop(k, f"#{isl}", {"y": -20}, 2.6)
        k.add("far", rainbow_bridge(k, X(1470), 870, X(1665), 330, 60))
        k.add("far", floating_island(k, X(1680), 260, 0.7) + floating_island(k, X(1300), 140, 0.45, tree=False))
        cloud_floor(k, 872)
        k.add("mid", balloon(k, X(900), 220, 0.55))
    # little cloud puffs drifting in the front corners
    for (cx, cy, sc) in ((60, 1060, 1.3), (1880, 1070, 1.2)):
        pid = k.id("fp")
        k.add("front", puff_cloud(pid, k.X(cx), cy, sc, "#ffffff", "#ece8ff"))
        loop(k, f"#{pid}", {"y": -16, "x": 20}, 2.4 + k.rnd.random())
    sparkles(k, 14, (40, 60, 1880, 760), avoid_stage=True)
    if k.night:
        k.fireflies(10)


def mirror_wrap(k, svg):
    """wrap a moving element whose tweens use unmirrored x values: the whole group is mirrored instead"""
    return f'<g transform="matrix(-1 0 0 1 1920 0)">{svg}</g>' if k.mirror else svg


# ============================================================================================ toy land
TOYC = ("#ff5a6a", "#ffc83a", "#4ab0ff", "#5ad86a", "#b08aff", "#ff9a3a")


def block(x, y, sz, col, letter="", snow=False):
    """toy block; (x, y) = bottom centre of the front face"""
    d = sz * 0.26
    h = sz / 2
    lt, dk = mix(col, "#ffffff", 0.3), mix(col, "#000000", 0.18)
    out = (f'<path d="M{x - h:.0f} {y - sz:.0f} L{x - h + d:.0f} {y - sz - d:.0f} L{x + h + d:.0f} {y - sz - d:.0f} L{x + h:.0f} {y - sz:.0f}z" fill="{"#ffffff" if snow else lt}"/>'
           f'<path d="M{x + h:.0f} {y - sz:.0f} L{x + h + d:.0f} {y - sz - d:.0f} L{x + h + d:.0f} {y - d:.0f} L{x + h:.0f} {y:.0f}z" fill="{dk}"/>'
           f'<rect x="{x - h:.0f}" y="{y - sz:.0f}" width="{sz:.0f}" height="{sz:.0f}" rx="{sz * 0.06:.0f}" fill="{col}"/>'
           f'<rect x="{x - h + sz * 0.1:.0f}" y="{y - sz * 0.9:.0f}" width="{sz * 0.8:.0f}" height="{sz * 0.8:.0f}" rx="{sz * 0.08:.0f}" fill="none" stroke="{lt}" stroke-width="{sz * 0.05:.0f}"/>')
    if letter:
        out += (f'<text x="{x:.0f}" y="{y - sz * 0.25:.0f}" text-anchor="middle" font-family="Rounded,Fredoka,sans-serif" font-weight="700" '
                f'font-size="{sz * 0.62:.0f}" fill="#ffffff">{letter}</text>')
    return out


def block_tower(k, x, y, s=1.0, flip=False):
    tid = k.id("bt")
    snow = k.weather == "snow"
    inner = (f'<ellipse cx="20" cy="4" rx="190" ry="18" fill="#000" opacity="0.14"/>'
             + block(-70, 0, 150, TOYC[0], "A") + block(90, 0, 150, TOYC[2], "B") + block(10, -150 - 39, 140, TOYC[3], "C")
             + f'<g id="{tid}">' + block(20, -290 - 36 - 39, 124, TOYC[1], "D", snow) + '</g>')
    k.add("props", G(x, y, s, inner, flip))
    loop(k, f"#{tid}", {"rotation": 4, "svgOrigin": "80 -365"}, 1.1)


def toy_soldier(k, x, y, s=1.0, coat="#e8414a", flip=False):
    sid, aid, bid = k.id("ts"), k.id("ta"), k.id("tb")
    inner = (f'<ellipse cx="0" cy="4" rx="70" ry="12" fill="#000" opacity="0.15"/><g id="{sid}">'
             f'<rect x="-30" y="-100" width="26" height="96" rx="8" fill="#3a5ad8"/><rect x="4" y="-100" width="26" height="96" rx="8" fill="#3a5ad8"/>'
             f'<rect x="-34" y="-18" width="32" height="20" rx="8" fill="#2a2a3a"/><rect x="2" y="-18" width="32" height="20" rx="8" fill="#2a2a3a"/>'
             f'<rect x="-44" y="-230" width="88" height="140" rx="22" fill="{coat}"/><rect x="10" y="-230" width="34" height="140" rx="14" fill="#000" opacity="0.08"/>'
             f'<path d="M-40 -220 L38 -110 M40 -220 L-38 -110" stroke="#fff" stroke-width="10" stroke-linecap="round"/>'
             f'<rect x="-46" y="-118" width="92" height="16" rx="6" fill="#2a2a3a"/><rect x="-10" y="-120" width="20" height="20" rx="4" fill="#ffd23a"/>'
             f'<rect x="-58" y="-226" width="28" height="18" rx="9" fill="#ffd23a"/><rect x="30" y="-226" width="28" height="18" rx="9" fill="#ffd23a"/>'
             f'<rect x="-60" y="-216" width="20" height="96" rx="10" fill="{coat}"/><circle cx="-50" cy="-118" r="12" fill="#ffe0c8"/>'
             f'<g id="{aid}"><rect x="40" y="-216" width="20" height="90" rx="10" fill="{coat}"/><circle cx="50" cy="-124" r="12" fill="#ffe0c8"/>'
             f'<rect x="46" y="-200" width="8" height="90" rx="4" fill="#8a5a34" transform="rotate(-30 50 -124)"/></g>'
             f'<rect x="-14" y="-252" width="28" height="26" fill="#ffe0c8"/><circle cx="0" cy="-270" r="34" fill="#ffe0c8"/>'
             f'<circle cx="-12" cy="-272" r="5" fill="#2a2a3a"/><circle cx="12" cy="-272" r="5" fill="#2a2a3a"/>'
             f'<path d="M-10 -256 Q0 -248 10 -256" stroke="#c84a4a" stroke-width="4" fill="none" stroke-linecap="round"/>'
             f'<circle cx="-22" cy="-260" r="8" fill="#ff8a8a" opacity="0.6"/><circle cx="22" cy="-260" r="8" fill="#ff8a8a" opacity="0.6"/>'
             f'<g id="{bid}"><rect x="-38" y="-400" width="76" height="120" rx="34" fill="#2a2a4a"/><rect x="-38" y="-300" width="76" height="16" rx="6" fill="#ffd23a"/>'
             f'<path d="{star5(14, 0, -340)}" fill="#ffd23a"/><circle cx="18" cy="-404" r="12" fill="#ff5a6a"/></g>'
             f'<path d="M-30 -284 Q0 -230 30 -284" stroke="#ffd23a" stroke-width="4" fill="none"/></g>')
    k.add("props", G(x, y, s, inner, flip))
    loop(k, f"#{aid}", {"rotation": -24, "svgOrigin": "50 -210"}, 0.5, ease="power1.inOut")
    loop(k, f"#{sid}", {"y": -8}, 0.5, ease="sine.inOut")
    loop(k, f"#{bid}", {"rotation": 3, "svgOrigin": "0 -290"}, 1.0)


def spinning_top(k, x, y, s=1.0, cols=("#ff5a6a", "#ffd23a", "#4ab0ff"), flip=False):
    tid, sid = k.id("tp"), k.id("tps")
    k.defs_add(f'<clipPath id="{sid}c"><path d="M-110 -110 Q-110 -170 0 -176 Q110 -170 110 -110 Q60 -50 0 0 Q-60 -50 -110 -110z"/></clipPath>')
    stripes = "".join(f'<rect x="{-330 + i * 55}" y="-190" width="56" height="200" fill="{cols[i % len(cols)]}"/>' for i in range(12))
    inner = (f'<ellipse id="{tid}sh" cx="0" cy="2" rx="80" ry="12" fill="#000" opacity="0.15"/><g id="{tid}">'
             f'<g clip-path="url(#{sid}c)"><g id="{sid}">{stripes}</g><path d="M40 -170 Q110 -160 110 -110 Q60 -50 0 0 Q40 -80 40 -170z" fill="#000" opacity="0.12"/></g>'
             f'<ellipse cx="0" cy="-158" rx="96" ry="22" fill="{mix(cols[0], "#ffffff", 0.4)}"/><rect x="-12" y="-226" width="24" height="70" rx="10" fill="#c8864a"/>'
             f'<circle cx="0" cy="-228" r="16" fill="#ffd23a"/><ellipse cx="-50" cy="-140" rx="20" ry="8" fill="#fff" opacity="0.5"/></g>')
    k.add("props", G(x, y, s, inner, flip))
    k.anim(lambda st, t0, t1: st.tw(f"#{sid}", {"x": 165, "duration": 0.35, "repeat": rep(t0, t1, 0.35), "ease": "none"}, t0))
    loop(k, f"#{tid}", {"rotation": 7, "svgOrigin": "0 0"}, 0.6)
    loop(k, f"#{tid}", {"x": 30}, 2.2)


def toy_train(k, y, s=0.8, period=12.0):
    trid = k.id("tn")
    smk = [k.id("tsm") for _ in range(3)]
    wid = k.id("tw")
    wheel = lambda cx, r: f'<g transform="translate({cx} 0)"><circle r="{r}" fill="#3a3a4a"/><g class="{wid}"><path d="M{-r + 5} 0 H{r - 5} M0 {-r + 5} V{r - 5}" stroke="#c8c8d8" stroke-width="4"/></g><circle r="5" fill="#ffd23a"/></g>'
    eng = (f'<rect x="0" y="-130" width="90" height="110" rx="12" fill="#ff5a6a"/><rect x="12" y="-116" width="64" height="44" rx="8" fill="#bfe6ff"/>'
           f'<rect x="-8" y="-142" width="106" height="18" rx="8" fill="#4ab0ff"/>'
           f'<rect x="90" y="-90" width="110" height="70" rx="20" fill="#4ab0ff"/><rect x="150" y="-128" width="28" height="44" rx="6" fill="#3a3a4a"/>'
           f'<rect x="142" y="-136" width="44" height="14" rx="6" fill="#ffd23a"/><path d="M200 -20 L234 -10 L200 -50z" fill="#ffd23a"/>'
           + "".join(f'<circle id="{c}" cx="164" cy="-150" r="{12 + i * 5}" fill="#fff" opacity="0.9"/>' for i, c in enumerate(smk))
           + wheel(36, 24) + wheel(120, 18) + wheel(176, 18))
    wagon = lambda x0, c, cargo: (f'<g transform="translate({x0} 0)"><rect x="0" y="-80" width="150" height="62" rx="10" fill="{c}"/><rect x="0" y="-80" width="150" height="12" rx="6" fill="#fff" opacity="0.4"/>'
                                  + cargo + wheel(30, 18) + wheel(120, 18) + f'<rect x="150" y="-44" width="20" height="8" fill="#3a3a4a"/></g>')
    cargo1 = block(45, -80, 50, TOYC[3], "") + block(105, -80, 50, TOYC[4], "")
    cargo2 = '<circle cx="75" cy="-112" r="34" fill="#ff9a3a"/><path d="M41 -112 H109 M75 -146 V-78" stroke="#fff" stroke-width="6" opacity="0.7"/>'
    svg = f'<g id="{trid}" transform="translate(-900 {y}) scale({s})">' + wagon(-340, "#b08aff", cargo2) + wagon(-170, "#5ad86a", cargo1) + eng + '</g>'
    k.add("far", mirror_wrap(k, svg))

    def go(st, t0, t1):
        t = t0 - 3.0
        while t < t1:
            st.tw(f"#{trid}", {"x": -400}, t, "set")
            st.tw(f"#{trid}", {"x": 2300, "duration": period, "ease": "none"}, t)
            t += period + 1.5
        st.tw(f".{wid}", {"rotation": 360 * (t1 - t0) / 1.2, "svgOrigin": "0 0", "duration": t1 - t0, "ease": "none"}, t0)
        for i, c in enumerate(smk):
            st.tw(f"#{c}", {"y": -90, "x": -60, "scale": 1.8, "opacity": 0, "svgOrigin": "164 -150", "duration": 1.2, "repeat": rep(t0, t1, 1.2), "ease": "none"}, t0 - i * 0.4)
    k.anim(go)


def track(y):
    return (f'<rect x="0" y="{y}" width="1920" height="18" fill="#c8864a"/>'
            + "".join(f'<rect x="{x}" y="{y - 4}" width="14" height="26" rx="3" fill="#a8642a"/>' for x in range(10, 1920, 46))
            + f'<rect x="0" y="{y - 6}" width="1920" height="6" fill="#8a8aa0"/>')


def jack_in_box(k, x, y, s=1.0, flip=False):
    jid, cid = k.id("jb"), k.id("jc")
    zig = "M0 0 " + " ".join(f"L{(-26 if i % 2 else 26)} {-14 - i * 16}" for i in range(9)) + " L0 -160"
    inner = (f'<ellipse cx="20" cy="4" rx="150" ry="16" fill="#000" opacity="0.14"/>'
             + block(0, 0, 220, "#ff7ab0")
             + "".join(f'<path d="{star5(22, sx, sy)}" fill="#ffd23a"/>' for sx, sy in ((-60, -170), (50, -70), (-50, -60), (60, -170)))
             + f'<path d="M-110 -220 L-140 -330 L60 -330 L110 -220z" fill="#ff9ac8"/><path d="M-110 -220 L-140 -330" stroke="#e86a9a" stroke-width="6"/>'
             f'<g transform="translate(140 -110)"><g id="{cid}"><rect x="-6" y="-6" width="60" height="12" rx="6" fill="#c8c8d8"/><circle cx="54" cy="0" r="12" fill="#ff5a6a"/></g></g>'
             f'<g transform="translate(16 -260)"><g id="{jid}"><path d="{zig}" stroke="#c8c8d8" stroke-width="10" fill="none" stroke-linejoin="round"/>'
             f'<g transform="translate(0 -200)"><circle r="56" fill="#ffe0c8"/><circle cx="-20" cy="-6" r="7" fill="#2a2a3a"/><circle cx="20" cy="-6" r="7" fill="#2a2a3a"/>'
             f'<path d="M-24 16 Q0 40 24 16" stroke="#c84a4a" stroke-width="6" fill="none" stroke-linecap="round"/><circle cx="0" cy="6" r="10" fill="#ff5a6a"/>'
             f'<circle cx="-36" cy="14" r="10" fill="#ff8a8a" opacity="0.6"/><circle cx="36" cy="14" r="10" fill="#ff8a8a" opacity="0.6"/>'
             f'<path d="M-50 -30 L0 -130 L50 -30z" fill="#4ab0ff"/><path d="M0 -130 L50 -30 L20 -30z" fill="#000" opacity="0.1"/><circle cx="0" cy="-132" r="16" fill="#ffd23a"/>'
             f'<path d="M-56 -30 Q-28 -16 0 -30 Q28 -16 56 -30" stroke="#ffd23a" stroke-width="12" fill="none" stroke-linecap="round"/></g></g></g>')
    k.add("props", G(x, y, s, inner, flip))
    loop(k, f"#{jid}", {"scaleY": 0.72, "rotation": 6, "svgOrigin": "0 0"}, 0.55, ease="power1.inOut")
    spin(k, f"#{cid}", 160)


def ring_stacker(k, x, y, s=1.0, flip=False):
    rid = k.id("rs")
    rings = "".join(f'<ellipse cx="0" cy="{-40 - i * 52}" rx="{120 - i * 16}" ry="32" fill="{c}"/><ellipse cx="{-30 + i * 3}" cy="{-50 - i * 52}" rx="{30 - i * 3}" ry="8" fill="#fff" opacity="0.4"/>'
                    for i, c in enumerate(RB))
    inner = (f'<ellipse cx="0" cy="4" rx="150" ry="16" fill="#000" opacity="0.14"/><path d="M-140 0 Q-140 -30 0 -32 Q140 -30 140 0z" fill="#ffc83a"/>'
             f'<g id="{rid}"><rect x="-14" y="-380" width="28" height="360" rx="14" fill="#ffd23a"/>{rings}<circle cx="0" cy="-376" r="40" fill="#ff5a6a"/><circle cx="-12" cy="-388" r="12" fill="#fff" opacity="0.5"/></g>')
    k.add("props", G(x, y, s, inner, flip))
    loop(k, f"#{rid}", {"rotation": 3, "svgOrigin": "0 -20"}, 0.9)


def bouncy_ball(k, x, y, s=1.0, h=220):
    bid, sid = k.id("bb"), k.id("bs")
    W = "#ffffff" if k.weather != "snow" else "#ffe6f2"       # white panels would vanish on snow
    segs = "".join(f'<path d="M0 0 L{70 * math.cos(math.radians(a)):.1f} {70 * math.sin(math.radians(a)):.1f} A70 70 0 0 1 {70 * math.cos(math.radians(a + 60)):.1f} {70 * math.sin(math.radians(a + 60)):.1f}z" fill="{c}"/>'
                   for a, c in zip(range(0, 360, 60), ("#ff5a6a", W, "#4ab0ff", W, "#ffd23a", W)))
    inner = (f'<ellipse id="{sid}" cx="0" cy="2" rx="60" ry="12" fill="#000" opacity="0.18"/>'
             f'<g id="{bid}"><g transform="translate(0 -70)"><g id="{bid}r">{segs}<circle r="16" fill="#fff"/><circle r="70" fill="none" stroke="#8a6a9a" stroke-width="4" opacity="0.6"/></g>'
             f'<ellipse cx="-24" cy="-30" rx="18" ry="10" fill="#fff" opacity="0.6"/></g></g>')
    k.add("props", G(x, y, s, inner))
    d = 0.55
    k.anim(lambda st, t0, t1: st.tw(f"#{bid}", {"y": -h, "duration": d, "yoyo": True, "repeat": rep(t0, t1, d), "ease": "power2.out"}, t0))
    k.anim(lambda st, t0, t1: st.tw(f"#{sid}", {"scale": 0.5, "opacity": 0.06, "svgOrigin": "0 2", "duration": d, "yoyo": True, "repeat": rep(t0, t1, d), "ease": "power2.out"}, t0))
    spin(k, f"#{bid}r", 200)


def pinwheel(k, x, y, s=1.0):
    pid = k.id("pw")
    blades = "".join(f'<path d="M0 0 L0 -90 Q60 -80 60 -20z" fill="{c}" transform="rotate({a})"/>' for a, c in zip((0, 90, 180, 270), ("#ff5a6a", "#ffd23a", "#4ab0ff", "#5ad86a")))
    inner = (f'<rect x="-6" y="-300" width="12" height="300" rx="6" fill="#c8864a"/>'
             f'<g transform="translate(0 -300)"><g id="{pid}">{blades}</g><circle r="12" fill="#fff"/></g>')
    spin(k, f"#{pid}", 300 if k.weather == "windy" else 150)
    return G(x, y, s, inner)


def toy_plane(k, y, s=0.6, period=10.0, off=0.0):
    pid, prop = k.id("tpl"), k.id("tpp")
    body = (f'<path d="M-120 -10 Q-130 -40 -110 -50 L-90 -20z" fill="#ff5a6a"/><rect x="-120" y="-24" width="200" height="44" rx="22" fill="#ffd23a"/>'
            f'<rect x="-40" y="-60" width="70" height="120" rx="12" fill="#ff5a6a"/><circle cx="20" cy="-14" r="16" fill="#bfe6ff"/>'
            f'<rect x="80" y="-12" width="14" height="24" rx="4" fill="#3a3a4a"/><g transform="translate(94 0)"><g id="{prop}"><rect x="-4" y="-50" width="8" height="100" rx="4" fill="#8a8aa0"/></g></g>')
    svg = f'<g id="{pid}" transform="translate(-300 {y}) scale({s})">{body}</g>'
    k.add("mid", mirror_wrap(k, svg))
    loop(k, f"#{prop}", {"scaleY": 0.15, "svgOrigin": "0 0"}, 0.06, ease="none")

    def fly(st, t0, t1):
        t = t0 - off
        while t < t1:
            st.tw(f"#{pid}", {"x": -300, "y": y}, t, "set")
            st.tw(f"#{pid}", {"x": 2250, "duration": period, "ease": "none"}, t)
            st.tw(f"#{pid}", {"y": y - 90, "duration": period / 4, "yoyo": True, "repeat": 3, "ease": "sine.inOut"}, t)
            t += period + 1.0
    k.anim(fly)


@bgkit.theme("toy_land", weathers=("clear", "cloudy", "windy", "snow"), arrangements=2)
def toy_land(k):
    X, fl = k.X, k.mirror
    k.sky()
    pastel_sky(k, ["#bfe0ff", "#e0f0ff", "#fff4e0"], 0.3)
    snow = k.weather == "snow"
    if k.arr == 0:      # block tower left, toy soldiers right, train on its track, spinning top
        k.far_hills(700, ["#b8e8a0", "#a0dc88"] if not snow else ["#eef2fa", "#e2e8f4"])
        for i, (bx, by, sz) in enumerate(((880, 776, 70), (960, 776, 70), (920, 706, 60), (1260, 778, 60), (600, 778, 60))):
            k.add("far", block(X(bx), by, sz, mix(TOYC[i % 6], "#ffffff", 0.45), "", snow))
        k.add("far", track(790))
        toy_train(k, 772, 0.75)
        k.ground(844, ("#a8e890", "#6cc85a"), flowers=False)
        block_tower(k, X(230), 920, 1.0)
        toy_soldier(k, X(1580), 900, 1.0, flip=not fl)
        toy_soldier(k, X(1790), 930, 1.1, "#4a7aff", flip=not fl)
        spinning_top(k, X(470), 990, 0.8)
    else:               # jack-in-the-box left, ring stacker right, toy plane, bouncing ball, pinwheels
        k.far_hills(710, ["#c8d8ff", "#b0c8f8"] if not snow else ["#eef2fa", "#e2e8f4"])
        # a castle built from toy blocks far away
        cx = X(1300)
        for (dx, dy, sz, c) in ((-120, 780, 80, 0), (-40, 780, 80, 2), (40, 780, 80, 3), (120, 780, 80, 4), (-120, 700, 80, 1), (120, 700, 80, 5), (-120, 620, 60, 2), (120, 620, 60, 0)):
            k.add("far", block(cx + dx, dy, sz, mix(TOYC[c], "#ffffff", 0.4), "", snow))
        k.add("far", f'<path d="M{cx - 160} 560 L{cx - 120} 480 L{cx - 80} 560z M{cx + 80} 560 L{cx + 120} 480 L{cx + 160} 560z" fill="{mix("#ff5a6a", "#ffffff", 0.4)}"/>')
        k.ground(844, ("#b8ecc0", "#7ed09a"), flowers=False)
        k.add("props", pinwheel(k, X(470), 900, 0.8) + pinwheel(k, X(1810), 900, 0.8))
        jack_in_box(k, X(250), 960, 1.0)
        ring_stacker(k, X(1660), 940, 1.0, fl)
        bouncy_ball(k, X(1490), 1010, 0.85, 200)
        toy_plane(k, 230, 0.6)
    sparkles(k, 8, (40, 60, 1880, 600), avoid_stage=True)
    k.butterflies(2)
    if k.night:
        k.fireflies(10)


# ============================================================================================ pirate cove
def beach(k, y, sea_y=620):
    p = k.p
    k.far_sea(sea_y, ("#3cc0e8", "#1e94d0") if k.weather in ("clear", "windy") else ("#6aaac8", "#4a8ab0"))
    fid = k.id("foam")
    k.defs_add(grad(p + "sand", ["#ffe6a8", "#f2c880"]))
    k.add("ground", f'<g id="{fid}"><path d="M-60 {y - 6} Q180 {y - 30} 420 {y - 8} Q660 {y + 12} 900 {y - 10} Q1140 {y - 30} 1380 {y - 8} Q1620 {y + 12} 1860 {y - 10} Q2000 {y - 24} 2040 {y - 10} L2040 {y + 30} L-60 {y + 30}z" fill="#ffffff" opacity="0.85"/></g>')
    k.add("ground", f'<path d="M0 {y} Q480 {y - 18} 960 {y + 2} Q1440 {y + 20} 1920 {y} L1920 1080 L0 1080z" fill="url(#{p}sand)"/>')
    loop(k, f"#{fid}", {"x": 50, "y": 6}, 1.8)
    for i in range(30):
        x, yy = k.rnd.uniform(0, 1920), k.rnd.uniform(y + 40, 1075)
        k.add("ground", f'<ellipse cx="{x:.0f}" cy="{yy:.0f}" rx="{k.rnd.uniform(3, 7):.0f}" ry="2.5" fill="#d8a860" opacity="0.6"/>')
    if k.weather == "rain":
        k.puddles(y)


def pirate_ship(k, x, y, s=1.0, flip=False):
    """waterline at y; faces +x; ~540 wide, ~560 tall"""
    sid, fid, wid = k.id("ps"), k.id("pf"), k.id("pwv")
    sail = lambda mx, top, w, h: (f'<path d="M{mx - w / 2} {top} Q{mx} {top - 14} {mx + w / 2} {top} Q{mx + w / 2 + 26} {top + h / 2} {mx + w / 2} {top + h} '
                                  f'Q{mx} {top + h - 10} {mx - w / 2} {top + h} Q{mx - w / 2 + 26} {top + h / 2} {mx - w / 2} {top}z" fill="#fff6e4"/>'
                                  f'<path d="M{mx + w / 2 - 30} {top + 6} Q{mx + w / 2 + 4} {top + h / 2} {mx + w / 2 - 30} {top + h - 6}" stroke="#e8d8b8" stroke-width="10" fill="none"/>')
    inner = (f'<g id="{sid}">'
             f'<rect x="-120" y="-470" width="14" height="430" rx="6" fill="#8a5a34"/><rect x="100" y="-400" width="14" height="360" rx="6" fill="#8a5a34"/>'
             + sail(-113, -440, 190, 150) + sail(-113, -270, 220, 150) + sail(107, -370, 170, 130) + sail(107, -220, 190, 120)
             + f'<path d="M-113 -230 a28 28 0 1 1 0.1 0" fill="none"/><circle cx="-113" cy="-195" r="30" fill="#ff5a6a" opacity="0.85"/>'
             f'<path d="M-128 -205 l30 20 M-98 -205 l-30 20" stroke="#fff" stroke-width="6" stroke-linecap="round"/>'
             f'<g id="{fid}"><path d="M-106 -470 Q-70 -480 -40 -466 Q-60 -446 -40 -424 Q-70 -436 -106 -428z" fill="#2a2a3a"/>'
             f'<circle cx="-76" cy="-452" r="9" fill="#fff"/><path d="M-90 -436 l28 -2" stroke="#fff" stroke-width="4" stroke-linecap="round"/></g>'
             f'<path d="M-280 -60 L280 -60 L240 30 Q0 60 -240 30z" fill="#a8643a"/><path d="M-260 -60 L-280 -140 L-170 -140 L-160 -60z" fill="#a8643a"/>'
             f'<path d="M-290 -150 L-160 -150 L-160 -136 L-290 -136z" fill="#c88a5a"/><path d="M280 -60 L330 -110 L320 -60z" fill="#a8643a"/>'
             f'<rect x="-280" y="-34" width="540" height="14" fill="#ffd23a"/><path d="M-240 30 Q0 60 240 30 L250 10 Q0 40 -250 10z" fill="#7a4426"/>'
             + "".join(f'<circle cx="{px}" cy="-2" r="13" fill="#5a3a2a"/><circle cx="{px}" cy="-2" r="8" fill="{"#ffe28a" if k.night else "#3a2a2a"}"/>' for px in (-180, -100, -20, 60, 140, 210))
             + '</g>')
    waves = "".join(f'<path d="M{wx} 30 q30 -16 60 0 q30 16 60 0" stroke="#fff" stroke-width="6" fill="none" opacity="0.7" stroke-linecap="round"/>' for wx in range(-380, 380, 120))
    inner += f'<g id="{wid}"><path d="M-400 26 Q-340 10 -280 26 T-160 26 T-40 26 T80 26 T200 26 T320 26 T440 26 L440 80 L-400 80z" fill="{"#38b8e4" if k.weather in ("clear", "windy") else "#62a2c2"}"/>{waves}</g>'
    k.add("mid", G(x, y, s, inner, flip))
    loop(k, f"#{sid}", {"rotation": 3.5, "y": -10, "svgOrigin": "0 20"}, 1.8)
    loop(k, f"#{fid}", {"scaleX": 0.8, "skewY": 6, "svgOrigin": "-106 -450"}, 0.45)
    loop(k, f"#{wid}", {"x": 60}, 1.4)
    if k.night:
        k.add("lights", G(x, y, s, "".join(f'<circle cx="{px}" cy="-2" r="26" fill="#ffd86a" opacity="0.3"/>' for px in (-180, -100, -20, 60, 140, 210)), flip))


def treasure_chest(k, x, y, s=1.0, flip=False):
    lid = k.id("lid")
    gems = "".join(f'<path d="M{gx} {gy - 12} L{gx + 10} {gy} L{gx} {gy + 12} L{gx - 10} {gy}z" fill="{c}"/>' for gx, gy, c in ((-60, -128, "#ff5a8a"), (40, -134, "#5ac8ff"), (0, -146, "#7ae08a")))
    coins = "".join(f'<ellipse cx="{cx}" cy="{cy}" rx="18" ry="12" fill="#ffd23a"/><ellipse cx="{cx}" cy="{cy - 3}" rx="12" ry="7" fill="#ffe88a"/>'
                    for cx, cy in ((-80, -112), (-44, -122), (-10, -118), (26, -124), (64, -116), (90, -108), (-24, -136), (10, -140), (50, -136)))
    inner = (f'<ellipse cx="0" cy="4" rx="150" ry="18" fill="#000" opacity="0.15"/>'
             f'<g transform="translate(0 -110)"><g id="{lid}"><path d="M-120 0 L-120 -60 Q0 -140 120 -60 L120 0z" fill="#8a4a2a" transform="skewX(-12)"/>'
             f'<path d="M-120 -60 Q0 -140 120 -60" stroke="#ffc23a" stroke-width="12" fill="none" transform="skewX(-12)"/></g></g>'
             f'{coins}{gems}'
             f'<rect x="-120" y="-110" width="240" height="110" rx="12" fill="#a8603a"/><rect x="-120" y="-110" width="240" height="18" rx="6" fill="#ffc23a"/>'
             f'<rect x="-80" y="-110" width="18" height="110" fill="#ffc23a"/><rect x="62" y="-110" width="18" height="110" fill="#ffc23a"/>'
             f'<rect x="-18" y="-80" width="36" height="40" rx="6" fill="#ffd23a"/><circle cx="0" cy="-64" r="7" fill="#7a4a2a"/>'
             f'<rect x="60" y="-110" width="60" height="110" fill="#000" opacity="0.1"/>')
    k.add("props", G(x, y, s, inner, flip))
    loop(k, f"#{lid}", {"rotation": -8, "svgOrigin": "-120 0"}, 1.2)
    xx = 1920 - x if k.mirror else x
    sparkles(k, 6, (xx - 120 * s, y - 230 * s, xx + 120 * s, y - 110 * s), cols=("#fff6b0", "#ffffff"), rmin=9, rmax=16)


def crab(k, x, y, s=1.0, roam=120):
    cid, lc, rc = k.id("crb"), k.id("clL"), k.id("clR")
    inner = (f'<g id="{cid}"><ellipse cx="0" cy="4" rx="70" ry="10" fill="#000" opacity="0.14"/>'
             + "".join(f'<path d="M{sg * 40} -20 L{sg * 80} 0 M{sg * 30} -14 L{sg * 64} 4 M{sg * 20} -10 L{sg * 44} 6" stroke="#e8322c" stroke-width="8" stroke-linecap="round"/>' for sg in (-1, 1))
             + f'<g id="{lc}"><path d="M-46 -44 L-72 -80" stroke="#e8322c" stroke-width="9"/><path d="M-72 -80 Q-102 -96 -88 -116 L-74 -92 L-62 -110 Q-50 -94 -72 -80z" fill="#ff4a3a"/></g>'
             f'<g id="{rc}"><path d="M46 -44 L72 -80" stroke="#e8322c" stroke-width="9"/><path d="M72 -80 Q102 -96 88 -116 L74 -92 L62 -110 Q50 -94 72 -80z" fill="#ff4a3a"/></g>'
             f'<ellipse cx="0" cy="-34" rx="62" ry="38" fill="#ff4a3a"/><ellipse cx="-20" cy="-50" rx="20" ry="9" fill="#fff" opacity="0.3"/>'
             f'<path d="M-14 -66 L-18 -90 M14 -66 L18 -90" stroke="#e8322c" stroke-width="6"/>'
             f'<circle cx="-18" cy="-94" r="11" fill="#fff"/><circle cx="18" cy="-94" r="11" fill="#fff"/><circle cx="-16" cy="-94" r="5.5" fill="#1a1a2a"/><circle cx="20" cy="-94" r="5.5" fill="#1a1a2a"/>'
             f'<path d="M-14 -24 Q0 -14 14 -24" stroke="#8a1a14" stroke-width="4" fill="none" stroke-linecap="round"/></g>')
    k.add("props", G(x, y, s, inner))
    d = 1.6
    k.anim(lambda st, t0, t1: st.tw(f"#{cid}", {"x": roam, "duration": d, "yoyo": True, "repeat": rep(t0, t1, d), "ease": "sine.inOut"}, t0))
    loop(k, f"#{lc}", {"rotation": 18, "svgOrigin": "-46 -44"}, 0.25)
    loop(k, f"#{rc}", {"rotation": -18, "svgOrigin": "46 -44"}, 0.25, delay=0.12)


def sea_rocks(x, y, s=1.0, flip=False, wet=False):
    inner = ('<path d="M-160 0 Q-170 -80 -100 -110 Q-40 -150 20 -110 Q60 -150 110 -100 Q170 -60 150 0z" fill="#8a8aa8"/>'
             '<path d="M20 -110 Q60 -150 110 -100 Q170 -60 150 0 L60 0 Q90 -60 20 -110z" fill="#000" opacity="0.12"/>'
             '<path d="M-110 -90 Q-70 -120 -30 -110" stroke="#b8b8d0" stroke-width="10" fill="none" stroke-linecap="round"/>'
             '<path d="M-150 -20 Q-120 -40 -90 -24" stroke="#5ab870" stroke-width="10" fill="none" stroke-linecap="round"/>')
    return G(x, y, s, inner, flip)


def starfish(x, y, s=1.0, col="#ff8a5a"):
    return G(x, y, s, f'<path d="{star5(30, 0, 0, 0.45)}" fill="{col}" stroke="{col}" stroke-width="10" stroke-linejoin="round"/>'
                      f'<circle cx="-6" cy="-4" r="3" fill="#fff" opacity="0.6"/><circle cx="8" cy="2" r="3" fill="#fff" opacity="0.6"/>')


def barrel(x, y, s=1.0):
    return G(x, y, s, '<ellipse cx="0" cy="4" rx="70" ry="12" fill="#000" opacity="0.14"/><path d="M-56 0 Q-70 -70 -56 -140 L56 -140 Q70 -70 56 0z" fill="#b8763e"/>'
                      '<path d="M-60 -30 H60 M-62 -110 H62" stroke="#6a5a5a" stroke-width="10"/><path d="M20 -140 Q34 -70 20 0" stroke="#000" stroke-width="18" opacity="0.08" fill="none"/>'
                      '<ellipse cx="0" cy="-140" rx="56" ry="14" fill="#d8965e"/>')


def bottle(k, x, y, s=1.0):
    bid = k.id("bo")
    inner = (f'<g id="{bid}"><path d="M-40 -10 Q-44 -34 -20 -34 L20 -34 L34 -26 L46 -26 L46 -14 L34 -14 L20 -6 L-20 -6 Q-44 -6 -40 -10z" fill="#8ad8b0" opacity="0.9"/>'
             f'<rect x="-18" y="-28" width="30" height="16" rx="3" fill="#fff6e4"/><rect x="44" y="-28" width="10" height="16" rx="3" fill="#a8643a"/></g>')
    loop(k, f"#{bid}", {"y": -10, "rotation": 8, "svgOrigin": "0 -20"}, 1.3)
    return G(x, y, s, inner)


@bgkit.theme("pirate_cove", weathers=("clear", "cloudy", "windy", "rain"), arrangements=2)
def pirate_cove(k):
    X, fl = k.X, k.mirror
    k.sky(sun=k.time != "sunset", horizon=620)
    if k.time == "sunset" and k.weather in ("clear", "windy"):
        k.sun(X(1080) if k.arr == 0 else X(860), 600, 110, ("#fff2c0", "#ffb060", "#ff7a3a"), face=True)
    # a far little island on the horizon
    ix = X(700) if k.arr == 0 else X(1260)
    beach(k, 840, 640)
    k.add("far", f'<path d="M{ix - 160} 646 Q{ix} 590 {ix + 160} 646z" fill="#7ab86a" opacity="0.8"/>'
                 f'<path d="M{ix - 20} 620 Q{ix - 10} 570 {ix + 6} 548" stroke="#8a6a4a" stroke-width="6" fill="none"/>'
                 f'<path d="M{ix + 6} 548 q-40 -6 -60 16 M{ix + 6} 548 q40 -8 58 14 M{ix + 6} 548 q-10 -30 -40 -36 M{ix + 6} 548 q20 -30 46 -30" stroke="#4a9a4a" stroke-width="8" fill="none" stroke-linecap="round"/>')
    if k.arr == 0:      # palm + treasure chest left, ship rocking on the right
        pirate_ship(k, X(1610), 700, 0.82, flip=not fl)
        k.add("far", sea_rocks(X(1880), 700, 0.7, fl))
        k.add("props", k.tree(X(150), 880, 1.1, "palm"))
        treasure_chest(k, X(380), 975, 0.95, fl)
        k.add("props", starfish(X(560), 1030, 0.8) + starfish(X(1700), 960, 0.6, "#ffb03a"))
        crab(k, X(1580), 1000, 0.9)
        k.add("props", barrel(X(1820), 1000, 0.8))
        k.add("mid", bottle(k, X(1180), 690, 0.8))
    else:               # ship far left, rocks; palms, chest and barrel on the right, crab on the left
        pirate_ship(k, X(330), 690, 0.6, flip=fl)
        k.add("far", sea_rocks(X(620), 680, 0.55, fl) + sea_rocks(X(1660), 690, 0.6, not fl))
        k.add("props", k.tree(X(1840), 890, 1.15, "palm") + k.tree(X(1640), 860, 0.85, "palm"))
        k.add("props", barrel(X(1500), 960, 0.75))
        treasure_chest(k, X(1700), 1000, 1.05, not fl)
        crab(k, X(260), 1000, 0.85, roam=140)
        k.add("props", starfish(X(420), 940, 0.7, "#ff6a8a") + starfish(X(140), 1050, 0.8))
        k.add("mid", bottle(k, X(1060), 700, 0.7))
    if k.night:
        k.fireflies(8)


# ============================================================================================ dream night
def sleepy_moon(k, x, y, r=120, crescent=True, flip=False):
    mid, zid = k.id("sm"), k.id("zz")
    if crescent:
        body = (f'<path d="M0 {-r} A{r} {r} 0 1 0 0 {r} A{r * 0.4:.0f} {r} 0 1 1 0 {-r}z" fill="#fff2b0"/>'
                f'<path d="M{-r * 0.74:.0f} {-r * 0.08:.0f} q{r * 0.12:.0f} {r * 0.12:.0f} {r * 0.24:.0f} 0" stroke="#8a6a3a" stroke-width="{r * 0.05:.0f}" fill="none" stroke-linecap="round"/>'
                f'<path d="M{-r * 0.78:.0f} {r * 0.3:.0f} q{r * 0.14:.0f} {r * 0.14:.0f} {r * 0.28:.0f} {-r * 0.04:.0f}" stroke="#8a6a3a" stroke-width="{r * 0.045:.0f}" fill="none" stroke-linecap="round"/>'
                f'<ellipse cx="{-r * 0.84:.0f}" cy="{r * 0.12:.0f}" rx="{r * 0.09:.0f}" ry="{r * 0.055:.0f}" fill="#ff9aa8" opacity="0.6"/>'
                f'<path d="M{-r * 0.82:.0f} {-r * 0.56:.0f} Q{-r * 0.45:.0f} {-r * 1.35:.0f} {r * 0.3:.0f} {-r * 1.28:.0f} Q{r * 0.62:.0f} {-r * 1.22:.0f} {r * 0.58:.0f} {-r * 0.96:.0f} Q{r * 0.2:.0f} {-r * 1.06:.0f} {-r * 0.16:.0f} {-r * 0.9:.0f}z" fill="#6a7aff"/>'
                f'<circle cx="{r * 0.6:.0f}" cy="{-r * 0.94:.0f}" r="{r * 0.13:.0f}" fill="#ffffff"/>'
                f'<path d="M{-r * 0.84:.0f} {-r * 0.56:.0f} Q{-r * 0.5:.0f} {-r * 0.78:.0f} {-r * 0.14:.0f} {-r * 0.92:.0f}" stroke="#fff" stroke-width="{r * 0.12:.0f}" fill="none" stroke-linecap="round"/>')
    else:
        body = (f'<circle r="{r}" fill="#fff2b0"/><circle cx="{r * 0.35:.0f}" cy="{r * 0.4:.0f}" r="{r * 0.14:.0f}" fill="#f0dc98"/><circle cx="{-r * 0.5:.0f}" cy="{-r * 0.45:.0f}" r="{r * 0.1:.0f}" fill="#f0dc98"/>'
                f'<path d="M{-r * 0.45:.0f} {-r * 0.02:.0f} q{r * 0.15:.0f} {r * 0.14:.0f} {r * 0.3:.0f} 0 M{r * 0.15:.0f} {-r * 0.02:.0f} q{r * 0.15:.0f} {r * 0.14:.0f} {r * 0.3:.0f} 0" stroke="#8a6a3a" stroke-width="{r * 0.05:.0f}" fill="none" stroke-linecap="round"/>'
                f'<path d="M{-r * 0.14:.0f} {r * 0.3:.0f} Q0 {r * 0.42:.0f} {r * 0.14:.0f} {r * 0.3:.0f}" stroke="#8a6a3a" stroke-width="{r * 0.045:.0f}" fill="none" stroke-linecap="round"/>'
                f'<ellipse cx="{-r * 0.55:.0f}" cy="{r * 0.22:.0f}" rx="{r * 0.12:.0f}" ry="{r * 0.07:.0f}" fill="#ff9aa8" opacity="0.6"/><ellipse cx="{r * 0.55:.0f}" cy="{r * 0.22:.0f}" rx="{r * 0.12:.0f}" ry="{r * 0.07:.0f}" fill="#ff9aa8" opacity="0.6"/>'
                f'<path d="M{-r * 0.95:.0f} {-r * 0.3:.0f} Q{-r * 0.6:.0f} {-r * 1.3:.0f} {r * 0.5:.0f} {-r * 1.2:.0f} Q{r * 1.1:.0f} {-r * 1.2:.0f} {r * 1.25:.0f} {-r * 0.5:.0f} Q{r * 0.6:.0f} {-r * 0.9:.0f} {-r * 0.95:.0f} {-r * 0.3:.0f}z" fill="#6a7aff"/>'
                f'<circle cx="{r * 1.28:.0f}" cy="{-r * 0.44:.0f}" r="{r * 0.13:.0f}" fill="#ffffff"/>'
                f'<path d="M{-r * 0.95:.0f} {-r * 0.3:.0f} Q{r * 0.2:.0f} {-r * 0.86:.0f} {r * 1.2:.0f} {-r * 0.52:.0f}" stroke="#fff" stroke-width="{r * 0.1:.0f}" fill="none" stroke-linecap="round"/>')
    zs = "".join(f'<text id="{zid}{i}" x="{r * 0.6 + i * 10:.0f}" y="{-r * 0.2:.0f}" font-family="Rounded,Fredoka,sans-serif" font-weight="700" font-size="{40 - i * 6}" fill="#ffffff" opacity="0">z</text>' for i in range(3))
    svg = (f'<g transform="translate({x:.0f} {y:.0f}) scale({-1 if flip else 1} 1)"><circle r="{r * 2.0:.0f}" fill="#fff6c8" opacity="0.08"/><circle r="{r * 1.45:.0f}" fill="#fff6c8" opacity="0.12"/>'
           f'<g id="{mid}">{body}</g></g><g transform="translate({x:.0f} {y:.0f})">{zs}</g>')
    loop(k, f"#{mid}", {"rotation": 6, "svgOrigin": "0 0"}, 2.6)

    def zz(st, t0, t1):
        t = t0 - 1.0
        while t < t1:
            for i in range(3):
                st.tw(f"#{zid}{i}", {"x": 0, "y": 0, "opacity": 0}, t + i * 0.6, "set")
                st.tw(f"#{zid}{i}", {"x": 60 + i * 20, "y": -120, "opacity": 1, "duration": 1.0, "ease": "sine.out"}, t + i * 0.6)
                st.tw(f"#{zid}{i}", {"opacity": 0, "duration": 0.6}, t + i * 0.6 + 1.0)
            t += 3.2
    k.anim(zz)
    return svg


def hanging_star(k, x, length, r=34, col="#ffd84a"):
    hid = k.id("hs")
    face = (f'<path d="M{-r * 0.3:.0f} {-r * 0.02:.0f} q{r * 0.1:.0f} {r * 0.1:.0f} {r * 0.2:.0f} 0 M{r * 0.1:.0f} {-r * 0.02:.0f} q{r * 0.1:.0f} {r * 0.1:.0f} {r * 0.2:.0f} 0" stroke="#8a5a1a" stroke-width="3" fill="none" stroke-linecap="round"/>'
            f'<path d="M{-r * 0.1:.0f} {r * 0.22:.0f} q{r * 0.1:.0f} {r * 0.1:.0f} {r * 0.2:.0f} 0" stroke="#8a5a1a" stroke-width="3" fill="none" stroke-linecap="round"/>')
    svg = (f'<g transform="translate({x:.0f} 0)"><g id="{hid}"><path d="M0 0 V{length}" stroke="#d8d0ff" stroke-width="2" opacity="0.7"/>'
           f'<g transform="translate(0 {length + r * 0.9:.0f})"><circle r="{r * 1.6:.0f}" fill="{col}" opacity="0.15"/><path d="{star5(r, 0, 0, 0.5)}" fill="{col}" stroke="{col}" stroke-width="8" stroke-linejoin="round"/>{face}</g></g></g>')
    loop(k, f"#{hid}", {"rotation": 5 + k.rnd.uniform(0, 4), "svgOrigin": "0 0"}, 1.8 + k.rnd.random(), delay=k.rnd.random() * 2)
    return svg


def sheep_svg(body="#fffaf2", face="#5a4a6a"):
    wool = "".join(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{body}"/>' for cx, cy, r in ((-40, -70, 30), (-10, -86, 32), (24, -80, 30), (44, -62, 26), (-50, -48, 26), (0, -50, 34), (30, -46, 28)))
    return (f'<rect x="-34" y="-36" width="10" height="36" rx="5" fill="{face}"/><rect x="-14" y="-36" width="10" height="36" rx="5" fill="{face}"/>'
            f'<rect x="16" y="-36" width="10" height="36" rx="5" fill="{face}"/><rect x="34" y="-36" width="10" height="36" rx="5" fill="{face}"/>'
            f'{wool}<ellipse cx="-14" cy="-90" rx="22" ry="8" fill="#fff" opacity="0.8"/>'
            f'<ellipse cx="66" cy="-72" rx="24" ry="30" fill="{face}"/><ellipse cx="48" cy="-90" rx="14" ry="7" fill="{face}" transform="rotate(-30 48 -90)"/>'
            f'<circle cx="60" cy="-96" r="14" fill="{body}"/><circle cx="72" cy="-98" r="11" fill="{body}"/>'
            f'<path d="M62 -74 q5 5 10 0 M76 -74 q5 5 10 0" stroke="#fff" stroke-width="3" fill="none" stroke-linecap="round"/>'
            f'<ellipse cx="74" cy="-56" rx="6" ry="3" fill="#ff9aa8"/>')


def sheep_jump(k, fx, gy, s=1.0, dist=420, n=3, period=4.2, flip=False):
    """sheep walk in, hop over a little fence at fx and walk out (direction +x unless flip)"""
    fence = (f'<rect x="-50" y="-110" width="16" height="114" rx="6" fill="#c89a6a"/><rect x="34" y="-110" width="16" height="114" rx="6" fill="#c89a6a"/>'
             f'<rect x="-70" y="-96" width="140" height="16" rx="7" fill="#e0b480"/><rect x="-70" y="-50" width="140" height="16" rx="7" fill="#e0b480"/>'
             f'<ellipse cx="0" cy="4" rx="90" ry="10" fill="#000" opacity="0.15"/>')
    ids = [k.id("sh") for _ in range(n)]
    body = "#f4e2c8" if k.weather == "snow" else "#fffaf2"      # creamy wool shows up on the snow
    sheep = "".join(f'<g id="{sid}" opacity="0" transform="translate({-dist / 2:.0f} 0)">{sheep_svg(body)}</g>' for sid in ids)
    k.add("props", G(fx, gy, s, sheep + fence, flip))
    gap = period / n

    def go(st, t0, t1):
        for i, sid in enumerate(ids):
            t = t0 - period + i * gap
            while t < t1:
                st.tw(f"#{sid}", {"x": -dist / 2, "y": 0, "opacity": 0}, t, "set")
                st.tw(f"#{sid}", {"opacity": 1, "duration": 0.4}, t)
                st.tw(f"#{sid}", {"x": dist / 2, "duration": period * 0.9, "ease": "none"}, t)
                st.tw(f"#{sid}", {"y": -150, "duration": period * 0.16, "ease": "power2.out"}, t + period * 0.3)
                st.tw(f"#{sid}", {"y": 0, "duration": period * 0.16, "ease": "power2.in"}, t + period * 0.46)
                st.tw(f"#{sid}", {"opacity": 0, "duration": 0.4}, t + period * 0.9 - 0.4)
                t += period
    k.anim(go)


def cottage(k, x, y, s=1.0, flip=False):
    sm = [k.id("cs") for _ in range(3)]
    nid = k.id("nt")
    inner = (f'<rect x="96" y="-300" width="40" height="90" fill="#7a5a7a"/>'
             + "".join(f'<circle id="{c}" cx="116" cy="-310" r="{14 + j * 6}" fill="#c8c0e8" opacity="0.7"/>' for j, c in enumerate(sm))
             + f'<rect x="-150" y="-170" width="300" height="170" rx="12" fill="#8a7ab8"/><path d="M-180 -160 L0 -300 L180 -160z" fill="#5a4a8a"/>'
             f'<path d="M-180 -160 L0 -300 L180 -160" stroke="#4a3a7a" stroke-width="10" fill="none" stroke-linejoin="round"/>'
             f'<rect x="-110" y="-130" width="70" height="64" rx="10" fill="#ffd86a"/><path d="M-75 -130 v64 M-110 -98 h70" stroke="#8a7ab8" stroke-width="6"/>'
             f'<path d="M30 0 V-90 A35 35 0 0 1 100 -90 V0z" fill="#4a3a6a"/><circle cx="86" cy="-46" r="5" fill="#ffd23a"/>'
             + "".join(f'<path class="{nid}" d="M{-80 + i * 40} -150 v-40 l22 -6 v12 l-22 6" stroke="#fff6c8" stroke-width="5" fill="none"/>'
                       f'<ellipse class="{nid}b" cx="{-86 + i * 40}" cy="-150" rx="9" ry="7" fill="#fff6c8"/>' for i in range(2)))
    k.add("props", G(x, y, s, inner, flip))
    k.add("lights", G(x, y, s, '<circle cx="-75" cy="-98" r="90" fill="#ffd86a" opacity="0.2"/>', flip))

    def anim(st, t0, t1):
        for i, c in enumerate(sm):
            st.tw(f"#{c}", {"y": -120, "x": 20, "scale": 1.7, "opacity": 0, "svgOrigin": "116 -310", "duration": 2.6, "repeat": rep(t0, t1, 2.6), "ease": "none"}, t0 - i * 0.85)
        for cls in (nid, nid + "b"):
            st.tw(f".{cls}", {"opacity": 0, "y": -160, "x": 40, "duration": 2.6, "repeat": rep(t0, t1, 2.6), "stagger": 1.3, "ease": "power1.in"}, t0)
    k.anim(anim)


def owl_tree(k, x, y, s=1.0, flip=False):
    eid = k.id("ow")
    snow = k.weather == "snow"
    inner = (f'<path d="M-34 0 L-26 -260 Q0 -270 26 -260 L34 0z" fill="#5a4a6a"/><path d="M10 -250 Q80 -290 150 -280" stroke="#5a4a6a" stroke-width="22" fill="none" stroke-linecap="round"/>'
             f'<circle cx="0" cy="-360" r="150" fill="{"#e8eef8" if snow else "#2e4a7a"}"/><circle cx="-100" cy="-290" r="90" fill="{"#dfe6f2" if snow else "#28406e"}"/>'
             f'<circle cx="-40" cy="-460" r="90" fill="{"#f2f6fc" if snow else "#365a8a"}"/>'
             f'<g transform="translate(120 -284)"><ellipse cx="0" cy="-50" rx="40" ry="52" fill="#a8866a"/><ellipse cx="0" cy="-36" rx="26" ry="34" fill="#e8d0b0"/>'
             f'<path d="M-36 -90 L-30 -116 L-14 -96z M36 -90 L30 -116 L14 -96z" fill="#a8866a"/>'
             f'<circle cx="-16" cy="-74" r="15" fill="#fff8e0"/><circle cx="16" cy="-74" r="15" fill="#fff8e0"/><circle cx="-16" cy="-74" r="7" fill="#2a2a3a"/><circle cx="16" cy="-74" r="7" fill="#2a2a3a"/>'
             f'<g id="{eid}" opacity="0"><circle cx="-16" cy="-74" r="16" fill="#a8866a"/><circle cx="16" cy="-74" r="16" fill="#a8866a"/></g>'
             f'<path d="M-6 -60 L0 -50 L6 -60z" fill="#ffb03a"/><path d="M-10 0 v-6 M10 0 v-6" stroke="#ffb03a" stroke-width="5"/></g>')
    k.add("props", G(x, y, s, inner, flip))

    def blink(st, t0, t1):
        t = t0 + 0.5
        while t < t1:
            st.tw(f"#{eid}", {"opacity": 1}, t, "set")
            st.tw(f"#{eid}", {"opacity": 0}, t + 0.18, "set")
            t += 2.4
    k.anim(blink)


def dream_hills(k, cols, ys):
    for c, y in zip(cols, ys):
        k.add("far", f'<path d="{bgkit.wave_path(y, 34, 3, phase=k.rnd.uniform(0, 6))}" fill="{c}"/>')


def far_village(k, x, y, s=0.6):
    out = ""
    for i, (dx, h, c) in enumerate(((-90, 80, "#6a5aa8"), (0, 110, "#5a4a98"), (100, 90, "#7464b4"))):
        out += (f'<rect x="{dx - 40}" y="{-h}" width="80" height="{h}" fill="{c}"/><path d="M{dx - 52} {-h} L{dx} {-h - 50} L{dx + 52} {-h}z" fill="#3a2a6a"/>'
                f'<rect x="{dx - 14}" y="{-h + 20}" width="28" height="28" rx="4" fill="#ffd86a"/>')
    k.add("far", G(x, y, s, out))
    k.add("lights", G(x, y, s, "".join(f'<circle cx="{dx}" cy="{-h + 34}" r="40" fill="#ffd86a" opacity="0.2"/>' for dx, h in ((-90, 80), (0, 110), (100, 90)))))


@bgkit.theme("dream_night", times=("night",), weathers=("clear", "cloudy", "snow"), arrangements=3, kind="fantasy")
def dream_night(k):
    X, fl = k.X, k.mirror
    p = k.p
    snow = k.weather == "snow"
    k.defs_add(grad(p + "dsky", [(0, "#140f48"), (0.45, "#33287e"), (0.75, "#6a4aa8"), (1, "#d890c0")]))
    k.add("sky", f'<rect width="1920" height="1080" fill="url(#{p}dsky)"/>')
    k.stars(80, ymax=620)
    ncl = {"clear": 3, "cloudy": 6, "snow": 5}[k.weather]
    for i in range(ncl):
        cid = k.id("dc")
        k.add("sky", k.cloud(cid, k.rnd.uniform(0, 1920), k.rnd.uniform(300, 560), k.rnd.uniform(0.6, 1.1), ("#8a74c8", "#7262b4")))
        dx = k.rnd.uniform(60, 120) * (1 if i % 2 else -1)
        k.anim(lambda st, t0, t1, cid=cid, dx=dx: st.tw(f"#{cid}", {"x": dx * (t1 - t0) / 6, "duration": t1 - t0, "ease": "none"}, t0))
    if snow:
        hills = ("#c8c4ec", "#b4b0e0", "#a29ed4")
        gcols = ("#f0f0ff", "#c8ccec")
    else:
        hills = ("#5a4aa0", "#4a3e92", "#3c3a86")
        gcols = ("#3a6a9a", "#26446e")
    if k.arr == 0:      # sleepy crescent moon right, hanging stars left, sheep over the fence on the left
        k.add("sky", sleepy_moon(k, X(1560), 220, 120, True, fl))
        k.add("sky", hanging_star(k, X(220), 150) + hanging_star(k, X(420), 80, 28, "#ffe88a") + hanging_star(k, X(640), 30, 22, "#ffc8e8"))
        dream_hills(k, hills, (690, 740, 790))
        far_village(k, X(1500), 720, 0.6)
        k.ground(848, gcols, tufts=False, flowers=False)
        sheep_jump(k, X(270), 945, 1.0, 440, flip=fl)
        k.add("props", k.tree(X(1760), 900, 0.85, "round", cols=("#2e5a8a", "#284f7c", "#3a6a9a") if not snow else None))
    elif k.arr == 1:    # crescent moon left, cottage with lullaby notes left, sheep over the fence on the right
        k.add("sky", sleepy_moon(k, X(330), 200, 110, True, not fl))
        k.add("sky", hanging_star(k, X(1300), 60, 26, "#ffe88a") + hanging_star(k, X(1520), 140) + hanging_star(k, X(1740), 90, 28, "#c8e8ff"))
        dream_hills(k, hills, (700, 750, 800))
        k.ground(850, gcols, tufts=False, flowers=False)
        cottage(k, X(250), 900, 1.0, fl)
        sheep_jump(k, X(1650), 950, 0.85, 460, flip=not fl)
    else:               # big full moon high in the middle, owl tree left, sheep on a far hill right
        k.add("sky", sleepy_moon(k, X(960), 190, 105, False, fl))
        k.add("sky", hanging_star(k, X(520), 40, 24, "#ffe88a") + hanging_star(k, X(1400), 70, 26, "#ffc8e8"))
        dream_hills(k, hills, (680, 735, 785))
        far_village(k, X(700), 700, 0.45)
        k.ground(846, gcols, tufts=False, flowers=False)
        owl_tree(k, X(200), 900, 1.0, fl)
        sheep_jump(k, X(1640), 860, 0.55, 380, flip=fl)
    # glowing little flowers on the ground
    if not snow:
        for i in range(16):
            fx = k.rnd.uniform(20, 1900)
            if 540 < fx < 1380:
                fx = k.rnd.choice((k.rnd.uniform(20, 520), k.rnd.uniform(1400, 1900)))
            fy = k.rnd.uniform(880, 1060)
            gid = k.id("gfl")
            c = ("#ffd8f0", "#c8f0ff", "#fff2a0")[i % 3]
            k.add("ground", f'<g transform="translate({fx:.0f} {fy:.0f})"><path d="M0 0 v14" stroke="#4a8aa0" stroke-width="3"/>'
                            + "".join(f'<circle cx="{7 * math.cos(a):.1f}" cy="{7 * math.sin(a):.1f}" r="6" fill="{c}"/>' for a in (0, 1.26, 2.51, 3.77, 5.03))
                            + f'<circle id="{gid}" r="18" fill="{c}" opacity="0.25"/></g>')
            loop(k, f"#{gid}", {"opacity": 0.05}, 1.2 + (i % 3) * 0.3, delay=i * 0.2)
        k.fireflies(12)
    else:
        k.snowfall(60)
    sparkles(k, 10, (40, 40, 1880, 560), cols=("#ffffff", "#fff3a0", "#ffd0f0"), layer="sky", rmin=7, rmax=13)
    untint(k)
